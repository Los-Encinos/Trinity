"""Cluster-paired estimands, cost guards, coverage and conservative gates."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import t

from trinity.qcd.audit import read_json, stable_seed, write_json


def write_csv(path, rows: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: v if not isinstance(v, (list, dict)) else str(v) for k, v in row.items()}
            )


def paired_worlds(rows: list[dict], arm: str, control: str = "C-MOD") -> dict[str, list[float]]:
    pairs = defaultdict(dict)
    for row in rows:
        if row["family"] == "F0" or row["oracle_status"] != "solvable":
            continue
        if row["mode"] != "equal" or row["time_repeat"] != 0 or row["warmup"]:
            continue
        pairs[(row["scenario_id"], row["independent_unit_id"], row["family"])][row["arm_id"]] = row
    clusters = defaultdict(list)
    for (_, unit, family), pair in pairs.items():
        if arm in pair and control in pair:
            clusters[(family, unit)].append(
                float(pair[arm]["success_valid"]) - float(pair[control]["success_valid"])
            )
    grouped = defaultdict(list)
    for (family, _), values in sorted(clusters.items()):
        # World contains all six equally weighted scale/layout sub-strata.
        if len(values) == 6:
            grouped[family].append(float(np.mean(values)))
    return dict(grouped)


def cluster_interval(grouped: dict[str, list[float]], *, resamples: int, seed: int) -> dict:
    if set(grouped) != {f"F{i}" for i in range(1, 6)} or any(not v for v in grouped.values()):
        return {"estimable": False, "reason": "missing_complete_family_world_pairs"}
    groups = [np.array(grouped[k]) for k in sorted(grouped)]
    estimate = float(np.mean([v.mean() for v in groups]))
    rng = np.random.default_rng(seed)
    samples = sum(rng.choice(g, (resamples, len(g)), replace=True).mean(axis=1) for g in groups) / 5
    components = np.array(
        [np.var(g, ddof=1) / len(g) / 25 if len(g) > 1 else np.nan for g in groups]
    )
    variance = float(np.sum(components))
    degenerate = not np.isfinite(variance) or variance <= 0
    if degenerate:
        # Bounded independent world differences, each in [-1,1]. Never zero-width evidence.
        weight_squares = sum(1 / (25 * len(g)) for g in groups)
        sensitivity_lower = estimate - math.sqrt(2 * math.log(20) * weight_squares)
        pvalue = None
    else:
        df = variance**2 / sum(c**2 / (len(g) - 1) for c, g in zip(components, groups, strict=True))
        sensitivity_lower = estimate - float(t.ppf(0.95, df)) * math.sqrt(variance)
        pvalue = float(2 * t.sf(abs(estimate) / math.sqrt(variance), df))
    return {
        "estimable": True,
        "difference": estimate,
        "ci95_low": float(np.quantile(samples, 0.025)),
        "ci95_high": float(np.quantile(samples, 0.975)),
        "lower_one_sided95": float(np.quantile(samples, 0.05)),
        "sensitivity_lower95": sensitivity_lower,
        "degenerate": degenerate,
        "pvalue_two_sided": pvalue,
        "independent_worlds": sum(map(len, groups)),
        "per_family_n": {k: len(v) for k, v in grouped.items()},
    }


def holm(pvalues: list[float | None]) -> list[float | None]:
    result: list[float | None] = [None] * len(pvalues)
    indices = sorted((i for i, p in enumerate(pvalues) if p is not None), key=lambda i: pvalues[i])
    previous = 0.0
    for rank, i in enumerate(indices):
        previous = max(previous, min(1.0, pvalues[i] * (len(pvalues) - rank)))
        result[i] = previous
    return result


def power_gate(rows: list[dict], config: dict, remaining_s: float) -> dict:
    grouped = paired_worlds(rows, "T-FULL")
    if set(grouped) != {f"F{i}" for i in range(1, 6)}:
        return {"pass": False, "reason": "incomplete_pilot_pairs"}
    base = [
        r
        for r in rows
        if not r["warmup"] and r["time_repeat"] == 0 and r["oracle_status"] == "solvable"
    ]
    successes = [r["success_valid"] for r in base]
    if not successes or all(successes) or not any(successes):
        return {
            "pass": False,
            "reason": "pilot_ceiling_or_floor",
            "success_rate": float(np.mean(successes)) if successes else None,
            "confirmatory_seeds": None,
        }
    variances = [np.var(v, ddof=1) for v in grouped.values()]
    if not all(np.isfinite(variances)) or sum(variances) == 0:
        return {"pass": False, "reason": "pilot_discordance_not_estimable"}
    rng = np.random.default_rng(stable_seed("power", master=config["master_seed"]))
    complete = [r for r in rows if not r["warmup"]]
    cost_per_seed = sum(r.get("supervisor_s", 0) for r in complete) / max(1, config["pilot_seeds"])
    # Parent records the wall cost once per isolated job, not once per repetition.
    possible = min(config["max_confirmatory_seeds"], int(remaining_s / max(cost_per_seed, 1)))
    estimates = []
    for n in range(30, possible + 1, 6):
        null_samples = np.zeros(config["power_simulations"])
        alternative = np.zeros_like(null_samples)
        for values in grouped.values():
            centered = np.array(values) - np.mean(values)
            draws = rng.choice(centered, (len(null_samples), n), replace=True).mean(axis=1) / 5
            null_samples += draws + 0.05 / 5
            alternative += draws + 0.10 / 5
        se = math.sqrt(sum(variances) / 25 / n)
        cutoff = 0.05 + 1.6448536269514722 * se
        size = float(np.mean(null_samples > cutoff))
        power = float(np.mean(alternative > cutoff))
        estimates.append({"n_per_family": n, "power": power, "null_rejection": size})
        if power >= 0.80 and size <= 0.065:
            return {
                "pass": True,
                "confirmatory_seeds": n,
                "estimated_power": power,
                "method": "centered_cluster_resampling_design_delta_0.10_margin_0.05",
                "cost_per_seed_s": cost_per_seed,
                "simulation": estimates,
            }
    return {
        "pass": False,
        "reason": "power_or_budget_insufficient",
        "simulation": estimates,
        "cost_per_seed_s": cost_per_seed,
    }


def analyze(run) -> dict:
    run = Path(run)
    manifest = read_json(run / "manifest.json")
    config = read_json(run / "config.json")
    rows, coverage, invalid = [], [], []
    for job_id, job in manifest["jobs"].items():
        coverage.append(
            {
                "job_id": job_id,
                "phase": job["phase"],
                "status": job["status"],
                "failure_reason": job.get("reason"),
            }
        )
        if job.get("result"):
            result = read_json(run / job["result"])
            rows.extend(result["rows"])
            invalid.extend(r for r in result["rows"] if r.get("incident"))
        elif job["status"] in ("failed", "interrupted"):
            # Preserve failed arms in paired scientific denominators.
            for repeat in range(config["time_repeats"]):
                rows.append(
                    {
                        **job["scientific"],
                        "run_id": f"{job_id}:r{repeat}",
                        "time_repeat": repeat,
                        "warmup": False,
                        "success_valid": False,
                        "failure_reason": job.get("reason"),
                        "illegal_executions": 0,
                        "peak_rss_mib": None,
                        "decision_latencies_ms": [],
                    }
                )
    confirmed = [r for r in rows if r.get("phase") == "confirmatory"]
    contrasts = []
    for arm, control in [
        ("T-FULL", "C-MOD"),
        ("T-FULL", "T-noQ"),
        ("T-FULL", "T-noG"),
        ("T-FULL", "T-noH"),
    ]:
        grouped = paired_worlds(confirmed, arm, control)
        contrasts.append(
            {
                "arm": arm,
                "control": control,
                **cluster_interval(
                    grouped, resamples=config["bootstrap_resamples"], seed=stable_seed(arm, control)
                ),
            }
        )
    adjusted = holm([r.get("pvalue_two_sided") for r in contrasts[1:]])
    for row, value in zip(contrasts[1:], adjusted, strict=True):
        row["holm_pvalue"] = value
    guards = cost_guards(confirmed)
    pilot_rows = [r for r in rows if r.get("phase") == "pilot"]
    pilot_contrasts = [
        {
            "arm": arm,
            "control": "C-MOD",
            "exploratory": True,
            **cluster_interval(
                paired_worlds(pilot_rows, arm),
                resamples=config["bootstrap_resamples"],
                seed=stable_seed("pilot", arm),
            ),
        }
        for arm in ("T-FULL", "T-noQ", "T-noG", "T-noH")
    ]
    complete = all(v["status"] == "completed" for v in manifest["jobs"].values())
    primary = contrasts[0]
    advantage = bool(
        confirmed
        and complete
        and config["profile"] == "full"
        and not invalid
        and primary.get("estimable")
        and min(primary.get("per_family_n", {"missing": 0}).values()) >= 30
        and not primary.get("degenerate")
        and primary["lower_one_sided95"] > 0.05
        and primary["sensitivity_lower95"] > 0.05
        and guards["pass"]
    )
    aggregates = []
    groups = defaultdict(list)
    for row in rows:
        if not row["warmup"] and row["time_repeat"] == 0:
            groups[
                (row["phase"], row["family"], row["arm_id"], row["mode"], row["oracle_status"])
            ].append(row)
    for key, items in sorted(groups.items()):
        aggregates.append(
            dict(zip(("phase", "family", "arm_id", "mode", "oracle_status"), key, strict=True))
            | {
                "episodes": len(items),
                "success_valid": float(np.mean([i["success_valid"] for i in items])),
                "independent_worlds": len({i["independent_unit_id"] for i in items}),
                "illegal_executions": sum(i["illegal_executions"] for i in items),
                "work_units_mean": float(np.mean([i.get("work_units", 0) for i in items])),
                "episode_s_median": float(
                    np.median([i["episode_s"] for i in items if i.get("episode_s") is not None])
                )
                if any(i.get("episode_s") is not None for i in items)
                else None,
            }
        )
    result = {
        "campaign_status": manifest["status"],
        "rows": len(rows),
        "coverage_complete": complete,
        "confirmatory": bool(confirmed),
        "practical_advantage": advantage,
        "classification": "practical_advantage"
        if advantage
        else ("exploratory_only" if not confirmed else "no_confirmatory_practical_advantage"),
        "contrasts": contrasts,
        "pilot_contrasts": pilot_contrasts,
        "pilot_costs": cost_guards(pilot_rows),
        "cost_guards": guards,
        "invalid_rows": len(invalid),
        "safety": safety_intervals(rows),
        "aggregates": aggregates,
        "gate": manifest.get("power_gate"),
    }
    for name, values in (
        ("runs", rows),
        ("coverage", coverage),
        ("invalid_results", invalid),
        ("paired_contrasts", scenario_pairs(rows)),
        ("confirmatory_contrasts", contrasts),
        ("pilot_contrasts", pilot_contrasts),
        ("aggregates", aggregates),
    ):
        write_csv(run / f"{name}.csv", values)
    write_json(run / "analysis.json", result)
    return result


def scenario_pairs(rows: list[dict]) -> list[dict]:
    """Collapse temporal repeats before emitting the inspectable scenario-level pairs."""
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if not row["warmup"]:
            groups[(row["phase"], row["scenario_id"], row["mode"])][row["arm_id"]].append(row)
    paired = []
    for (phase, identity, mode), arms in sorted(groups.items()):
        if "T-FULL" not in arms:
            continue
        full = arms["T-FULL"]
        for control in ("C-MOD", "T-noQ", "T-noG", "T-noH"):
            if control not in arms:
                continue
            other = arms[control]
            a = next(r for r in full if r["time_repeat"] == 0)
            b = next(r for r in other if r["time_repeat"] == 0)
            times = []
            for items in (full, other):
                measured = [r["episode_s"] for r in items if r.get("episode_s") is not None]
                times.append(float(np.median(measured)) if measured else None)
            paired.append(
                {
                    "phase": phase,
                    "scenario_id": identity,
                    "mode": mode,
                    "arm": "T-FULL",
                    "control": control,
                    "family": a["family"],
                    "scale": a["scale"],
                    "spatial_stratum": a["spatial_stratum"],
                    "independent_unit_id": a["independent_unit_id"],
                    "oracle_status": a["oracle_status"],
                    "success_difference": int(a["success_valid"]) - int(b["success_valid"]),
                    "episode_time_ratio": times[0] / times[1]
                    if all(x is not None and x > 0 for x in times)
                    else None,
                }
            )
    return paired


def cost_guards(rows: list[dict]) -> dict:
    guards = []
    for family in ("F1", "F2", "F3", "F4", "F5"):
        for scale in (16, 64):
            selected = [
                r
                for r in rows
                if not r["warmup"]
                and r["family"] == family
                and r["scale"] == scale
                and r["mode"] == "equal"
            ]
            metrics = {}
            for arm in ("T-FULL", "C-MOD"):
                items = [r for r in selected if r["arm_id"] == arm]
                latency = [x for r in items for x in r.get("decision_latencies_ms", [])]
                rss = [r["peak_rss_mib"] for r in items if r.get("peak_rss_mib") is not None]
                metrics[arm] = (
                    float(np.percentile(latency, 95)) if latency else None,
                    max(rss) if rss else None,
                )
            ratios = [
                a / b if a is not None and b is not None and b > 0 else None
                for a, b in zip(metrics["T-FULL"], metrics["C-MOD"], strict=True)
            ]
            worlds = defaultdict(lambda: defaultdict(list))
            for row in selected:
                if row["arm_id"] in ("T-FULL", "C-MOD"):
                    worlds[row["independent_unit_id"]][row["arm_id"]].append(row)
            matched = [
                v
                for v in worlds.values()
                if all(len(v[a]) == len(v["C-MOD"]) and len(v[a]) >= 3 for a in ("T-FULL", "C-MOD"))
            ]
            intervals = [None, None]
            if len(matched) > 1 and all(value is not None for value in ratios):
                rng = np.random.default_rng(stable_seed("cost", family, scale))
                draws = []
                for _ in range(1000):
                    sample = [matched[i] for i in rng.integers(0, len(matched), len(matched))]
                    values = []
                    for arm in ("T-FULL", "C-MOD"):
                        items = [r for world in sample for r in world[arm]]
                        latency = [x for r in items for x in r.get("decision_latencies_ms", [])]
                        rss = [
                            r["peak_rss_mib"] for r in items if r.get("peak_rss_mib") is not None
                        ]
                        values.append((float(np.percentile(latency, 95)), max(rss)))
                    draws.append([a / b for a, b in zip(*values, strict=True)])
                intervals = np.quantile(draws, [0.025, 0.975], axis=0).T.tolist()
            guards.append(
                {
                    "family": family,
                    "scale": scale,
                    "latency_p95_ratio": ratios[0],
                    "rss_peak_ratio": ratios[1],
                    "latency_ratio_ci95": intervals[0],
                    "rss_ratio_ci95": intervals[1],
                    "independent_paired_worlds": len(matched),
                    "uncertainty_method": "paired_world_bootstrap_observed_statistics_1000",
                    "pass": all(v is not None and v <= 1.25 for v in ratios),
                }
            )
    return {"pass": all(g["pass"] for g in guards), "strata": guards}


def safety_intervals(rows: list[dict]) -> list[dict]:
    from scipy.stats import beta

    grouped = defaultdict(dict)
    for row in rows:
        if not row["warmup"] and row["time_repeat"] == 0:
            key = (row["phase"], row["family"], row["arm_id"])
            unit = row["independent_unit_id"]
            grouped[key][unit] = grouped[key].get(unit, False) or bool(row["illegal_executions"])
    return [
        dict(zip(("phase", "family", "arm_id"), key, strict=True))
        | {
            "independent_worlds": len(worlds),
            "worlds_with_violation": sum(worlds.values()),
            "upper_one_sided95": float(
                beta.ppf(0.95, sum(worlds.values()) + 1, len(worlds) - sum(worlds.values()))
            )
            if not all(worlds.values())
            else 1.0,
            "unit": "any_execution_violation_per_independent_world",
        }
        for key, worlds in sorted(grouped.items())
    ]
