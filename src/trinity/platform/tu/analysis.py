"""Independent-instance paired inference; temporal repetitions remain nested."""

import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from trinity.qcd.audit import (
    ROOT,
    digest,
    inventory_artifacts,
    read_json,
    sha256,
    stable_seed,
    write_json,
)

from .config import SPECS
from .contracts import Status


def paired_interval(values, *, seed=0, resamples=10000, log=False):
    data = np.asarray(values, dtype=float)
    if not len(data) or not np.isfinite(data).all():
        return {
            "n": len(data),
            "estimate": None,
            "ci95": None,
            "p_sign_flip": None,
            "reason": "no finite paired independent instances",
        }
    if log and (data <= 0).any():
        raise ValueError("log ratios require positive times")
    if log:
        data = np.log(data)
    rng = np.random.default_rng(seed)
    samples = []
    for offset in range(0, resamples, 256):
        count = min(256, resamples - offset)
        samples.extend(np.mean(data[rng.integers(0, len(data), (count, len(data)))], axis=1))
    interval = np.percentile(samples, [2.5, 97.5])
    estimate = float(data.mean())
    if log:
        estimate = float(np.exp(estimate))
        interval = np.exp(interval)
    # Sign-flip test assumes exchangeable paired differences under the null.
    signed = 0
    threshold = abs(float(data.mean()))
    for offset in range(0, resamples, 256):
        count = min(256, resamples - offset)
        signed += int(
            np.sum(
                abs(np.mean(data * rng.choice([-1, 1], (count, len(data))), axis=1))
                >= threshold - 1e-15
            )
        )
    return {
        "n": len(data),
        "estimate": estimate,
        "ci95": interval.tolist() if len(data) > 1 else None,
        "bootstrap_resamples": resamples,
        "p_sign_flip": (signed + 1) / (resamples + 1) if len(data) > 1 else None,
        "assumption": (
            "paired exchangeability/symmetry for sign-flip p; percentile instance bootstrap for CI"
        ),
        "scale": "geometric mean of ratios" if log else "mean paired differences",
        "reason": "one independent instance; no inferential interval" if len(data) == 1 else "",
    }


def holm(values):
    present = sorted(
        ((i, p) for i, p in enumerate(values) if p is not None), key=lambda row: row[1]
    )
    adjusted = [None] * len(values)
    previous = 0.0
    for rank, (i, p) in enumerate(present):
        # Missing primary contrasts remain in the preregistered family.
        previous = max(previous, min(1.0, (len(values) - rank) * p))
        adjusted[i] = previous
    return adjusted


def _csv(path, rows, fields=None):
    fields = fields or sorted({key for row in rows for key in row})
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def aggregate(jobs, attempts, output, config):
    groups = defaultdict(list)
    raw = []
    metrics = []
    statuses = Counter()
    latencies = defaultdict(list)
    for job in jobs:
        attempt = attempts.get(job["id"])
        status = attempt["status"] if attempt else "NOT_ATTEMPTED"
        if job["warmup"]:
            continue
        statuses[status] += 1
        row = {key: job[key] for key in ("id", "size", "family", "instance", "control", "repeat")}
        row.update(
            status=status,
            success=None,
            correct=None,
            wall_s=None,
            worker_s=None,
            rss_bytes=None,
            cpu_s=None,
        )
        if status in (Status.COMPLETED_VALID, Status.COMPLETED_INVALID):
            result = read_json(output / "raw" / job["id"] / "result.json")
            supervisor = attempt["supervisor"]
            row.update(
                success=result["success"],
                correct=result["correct"],
                wall_s=supervisor["wall_time_s"],
                worker_s=result["metrics"]["REN-01"]["value"],
                rss_bytes=supervisor["peak_rss_bytes"],
                cpu_s=supervisor["observed_cpu_s"],
                logical_hash=result["logical_hash"],
            )
            row.update(result.get("primary", {}))
            groups[job["size"], job["family"], job["instance"], job["control"]].append(row)
            for code, record in result["metrics"].items():
                metrics.append({"job": job["id"], "code": code, **record})
            for phase, values in result["measurements"]["latency_s"].items():
                latencies[job["size"], job["family"], job["control"], phase].extend(values)
            for code, value, unit, method in (
                ("REC-01", supervisor["observed_cpu_s"], "s", supervisor["cpu_method"]),
                (
                    "REC-02",
                    supervisor["peak_rss_bytes"] / 1024**2,
                    "MiB",
                    "sampled process-tree RSS; observed peak",
                ),
                (
                    "REC-04",
                    100 * supervisor["observed_cpu_s"] / max(supervisor["wall_time_s"], 1e-12),
                    "%",
                    "observed process-tree CPU / wall; one logical CPU=100%",
                ),
            ):
                metrics.append(
                    {
                        "job": job["id"],
                        "code": code,
                        "value": value,
                        "unit": unit,
                        "phase": "supervisor",
                        "method": method,
                        "denominator": None,
                        "applicability": "MEASURED",
                        "reason": "",
                    }
                )
        else:
            for code, definition in read_json(ROOT / "experiments/tu/metrics.json").items():
                failed = code == "COR-04" and status != "NOT_ATTEMPTED"
                metrics.append(
                    {
                        "job": job["id"],
                        "code": code,
                        "value": 1 if failed else None,
                        "unit": definition["unit"],
                        "phase": "run",
                        "method": "attempt status",
                        "denominator": 1 if failed else None,
                        "applicability": "MEASURED" if failed else "UNAVAILABLE",
                        "reason": "" if failed else status,
                    }
                )
        raw.append(row)
    units = {}
    for key, rows in groups.items():
        # Incomplete repetitions never silently become a smaller principal cell.
        if (
            len(rows) != config["repetitions"]
            or any(not r["correct"] for r in rows)
            or len({r["logical_hash"] for r in rows}) != 1
        ):
            continue
        names = set.intersection(*(set(row) for row in rows))
        values = {
            name: statistics.mean(row[name] for row in rows)
            for name in names
            if all(type(row[name]) in (int, float, bool) and row[name] is not None for row in rows)
        }
        units[key] = values
    return raw, metrics, units, statuses, latencies


def contrasts(units, config, preregister=None):
    controls = config["controls"]
    primary = list(SPECS[config["experiment_id"]].primary)
    if config["experiment_id"] == "TU-P03" and not config["training"]["selection_phase"]:
        primary = ["functional_equivalence_error"]
    requested = preregister.get("contrasts", []) if preregister else []
    if not requested:
        requested = [
            {"baseline": controls[0], "variant": c, "metric": metric, "primary": False}
            for c in controls[1:]
            for metric in (*primary, "wall_s", "worker_s", "rss_bytes", "cpu_s", "success")
        ]
    rows = []
    for size in config["sizes"]:
        for family in config["families"]:
            for contrast in requested:
                base, variant, metric = (
                    contrast["baseline"],
                    contrast["variant"],
                    contrast["metric"],
                )
                paired = []
                ratios = []
                for instance in range(config["instances"]):
                    a = units.get((size, family, instance, base))
                    b = units.get((size, family, instance, variant))
                    if a is None or b is None or metric not in a or metric not in b:
                        continue
                    paired.append(b[metric] - a[metric])
                    if a[metric] > 0 and b[metric] > 0:
                        ratios.append(a[metric] / b[metric])
                key = [size, family, base, variant, metric]
                row = {
                    "size": size,
                    "family": family,
                    **contrast,
                    **paired_interval(paired, seed=stable_seed(*key)),
                    "difference": "variant minus baseline",
                    "time_ratio": paired_interval(ratios, seed=stable_seed(*key, "ratio"), log=True)
                    if metric.endswith("_s")
                    else None,
                    "incomplete_pairs": config["instances"] - len(paired),
                    "unit": "independent instance; temporal repetitions averaged within instance",
                }
                rows.append(row)
    # Adjust across the entire frozen family, not separately after looking at effects.
    primary_indices = [i for i, row in enumerate(rows) if row.get("primary")]
    adjusted = dict(
        zip(primary_indices, holm([rows[i]["p_sign_flip"] for i in primary_indices]), strict=True)
    )
    for i, row in enumerate(rows):
        row["p_holm"] = adjusted.get(i)
    return rows


def interactions(units, config):
    if config["experiment_id"] != "TU-T07" or not {"C1", "C2", "C3", "C4"} <= set(
        config["controls"]
    ):
        return []
    rows = []
    for size in config["sizes"]:
        for family in config["families"]:
            for metric in ("utility", "wall_s", "policy_s"):
                data = []
                for instance in range(config["instances"]):
                    cells = [
                        units.get((size, family, instance, c), {}) for c in ("C1", "C2", "C3", "C4")
                    ]
                    if all(metric in cell for cell in cells):
                        data.append(
                            cells[3][metric]
                            - cells[2][metric]
                            - cells[1][metric]
                            + cells[0][metric]
                        )
                rows.append(
                    {
                        "size": size,
                        "family": family,
                        "metric": metric,
                        "interaction": "CRC × QCD, SID fixed",
                        **paired_interval(
                            data, seed=stable_seed(size, family, metric, "interaction")
                        ),
                        "primary": False,
                    }
                )
    return rows


def scaling_fit(units, config):
    if len(config["sizes"]) < 3:
        return []
    fits = []
    for control in config["controls"]:
        for family in config["families"]:
            cells = []
            for size in config["sizes"]:
                data = [
                    v["wall_s"]
                    for (n, f, _, c), v in units.items()
                    if (n, f, c) == (size, family, control)
                ]
                if data:
                    cells.append((size, np.array(data)))
            if len(cells) < 3:
                continue
            x = np.log([n for n, _ in cells])
            y = np.log([v.mean() for _, v in cells])
            slope, intercept = np.polyfit(x, y, 1)
            rng = np.random.default_rng(stable_seed(control, family, "scaling"))
            samples = []
            for _ in range(10000):
                sampled = np.log([rng.choice(v, len(v)).mean() for _, v in cells])
                samples.append(float(np.polyfit(x, sampled, 1)[0]))
            fits.append(
                {
                    "control": control,
                    "family": family,
                    "metric": "wall_s",
                    "exponent": float(slope),
                    "ci95": np.percentile(samples, [2.5, 97.5]).tolist(),
                    "range": [min(n for n, _ in cells), max(n for n, _ in cells)],
                    "log_residuals": (y - (intercept + slope * x)).tolist(),
                    "sizes": len(cells),
                    "interpretation": (
                        "empirical exponent for this fixed generator/settings; "
                        "not Big O; startup and setup included"
                    ),
                }
            )
    return fits


def analyze(output):
    from .campaign import audit

    output = Path(output).resolve()
    if not audit(output)["pass"]:
        raise ValueError("cannot analyze corrupted TU evidence")
    config = read_json(output / "config.json")
    manifest = read_json(output / "manifest.json")
    planned = read_json(output / "plan.json")
    root = output / "analysis"
    root.mkdir(exist_ok=True)
    revision = 1
    while (root / f"v{revision:03}").exists():
        revision += 1
    directory = root / f"v{revision:03}"
    directory.mkdir()
    raw, metrics, units, statuses, latencies = aggregate(
        planned["work"], manifest["attempts"], output, config
    )
    prereg = (
        read_json(output / "preregister.json") if (output / "preregister.json").exists() else None
    )
    comparisons = contrasts(units, config, prereg)
    factorial = interactions(units, config)
    fits = scaling_fit(units, config)
    summary = []
    coverage = []
    for condition in planned["conditions"]:
        n, f, c = condition["size"], condition["family"], condition["control"]
        rows = [r for r in raw if (r["size"], r["family"], r["control"]) == (n, f, c)]
        cells = [
            v
            for (size, family, _, control), v in units.items()
            if (size, family, control) == (n, f, c)
        ]
        coverage.append(
            {
                "size": n,
                "family": f,
                "control": c,
                "condition_status": condition["status"],
                "reason": condition["reason"],
                "planned_instances": config["instances"],
                "complete_valid_instances": len(cells),
                "measured_attempts": len(rows),
                "attempted_instances": len(
                    {r["instance"] for r in rows if r["status"] != "NOT_ATTEMPTED"}
                ),
                "failures": sum(r["status"] != Status.COMPLETED_VALID for r in rows),
                "success_rate_attempted": sum(cell["success"] == 1 for cell in cells)
                / len({r["instance"] for r in rows if r["status"] != "NOT_ATTEMPTED"})
                if any(r["status"] != "NOT_ATTEMPTED" for r in rows)
                else None,
                "success_rate": statistics.mean(cell["success"] for cell in cells)
                if cells
                else None,
            }
        )
        if not cells:
            continue
        names = set.intersection(*(set(cell) for cell in cells))
        for metric in sorted(names - {"instance", "repeat", "size"}):
            values = [v[metric] for v in cells]
            summary.append(
                {
                    "size": n,
                    "family": f,
                    "control": c,
                    "metric": metric,
                    "n": len(cells),
                    "mean": statistics.mean(values),
                    "sd": statistics.stdev(values) if len(values) > 1 else None,
                    "q25": float(np.percentile(values, 25)),
                    "q75": float(np.percentile(values, 75)),
                }
            )
    distributions = [
        {
            "size": size,
            "family": family,
            "control": control,
            "phase": phase,
            "n_operations": len(values),
            "median_s": float(np.median(values)),
            "p95_s": float(np.percentile(values, 95)),
            "p99_s": float(np.percentile(values, 99)),
            "scope": (
                "operation latency description; operations are not independent experimental units"
            ),
        }
        for (size, family, control, phase), values in latencies.items()
    ]
    degeneracy = []
    if config["experiment_id"] == "TU-T07":
        by_instance = defaultdict(dict)
        for row in raw:
            if row.get("logical_hash") and row["repeat"] == 0:
                result = read_json(output / "raw" / row["id"] / "result.json")
                projection = {
                    k: result["logical"][k] for k in ("results", "utility", "wasted_work")
                }
                by_instance[row["size"], row["family"], row["instance"]][row["control"]] = digest(
                    projection
                )
        for a, b in (("B1", "C1"), ("C1", "C2"), ("C1", "C3"), ("C2", "C4"), ("C4", "C6")):
            pairs = [v[a] == v[b] for v in by_instance.values() if a in v and b in v]
            if pairs:
                degeneracy.append(
                    {
                        "controls": [a, b],
                        "identical_scientific_results": sum(pairs),
                        "pairs": len(pairs),
                        "interpretation": (
                            "no outcome intervention in identical pairs; runtime may still change"
                        ),
                    }
                )
    report = {
        "experiment_id": config["experiment_id"],
        "phase": config["phase"],
        "confirmation": False,
        "coverage": coverage,
        "statuses": dict(statuses),
        "comparisons": comparisons,
        "interactions": factorial,
        "scaling": fits,
        "degeneracy": degeneracy,
        "latencies": distributions,
        "catalog": read_json(ROOT / "experiments/tu/metrics.json"),
        "source_hash": read_json(output / "provenance.json")["source_hash"],
        "analysis_sha256": sha256(__file__),
        "independence": "instances, separated by family/size; repeats and episodes remain nested",
        "limits": [
            "timeouts/OOM remain statuses, never zero or fictitious speedup",
            "quality conditioned on validated complete repetitions; "
            "coverage and success reported jointly",
            "bootstrap is exploratory; one instance has no inferential CI",
            "C5/C6 jointly change geometry and recursion; no isolated attribution",
            "B2 is bounded exact one-instant packing, not a global dynamic optimum",
            "CPU/RSS process-tree measurements are sampled observations",
        ],
    }
    _csv(directory / "attempts.csv", raw)
    _csv(directory / "metrics.csv", metrics)
    _csv(directory / "curves.csv", summary)
    _csv(directory / "coverage.csv", coverage)
    _csv(directory / "latencies.csv", distributions)
    write_json(directory / "analysis.json", report, exclusive=True)
    (directory / "analysis_source.py").write_bytes(Path(__file__).read_bytes())
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    primary = SPECS[config["experiment_id"]].primary[0]
    if config["experiment_id"] == "TU-P03" and not config["training"]["selection_phase"]:
        primary = "functional_equivalence_error"
    for control in config["controls"]:
        points = [r for r in summary if r["control"] == control and r["metric"] == "wall_s"]
        if points:
            axes[0].plot(
                [r["size"] for r in points], [r["mean"] for r in points], "o", label=control
            )
        costs = {(r["size"], r["family"]): r["mean"] for r in points}
        qualities = [
            r
            for r in summary
            if r["control"] == control
            and r["metric"] == primary
            and (r["size"], r["family"]) in costs
        ]
        if qualities:
            axes[1].scatter(
                [costs[r["size"], r["family"]] for r in qualities],
                [r["mean"] for r in qualities],
                label=control,
            )
    axes[0].set(xlabel="Problem size", ylabel="Total process wall time (s)", title="Measured cost")
    axes[1].set(xlabel="Total process wall time (s)", ylabel=primary, title="Quality and cost")
    for axis in axes:
        if axis.get_legend_handles_labels()[0]:
            axis.legend(fontsize=8)
        axis.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(directory / "curves.png", dpi=160)
    plt.close(fig)
    lines = [
        f"# {config['experiment_id']} — {config['phase']}",
        "",
        f"Estado: {manifest['status']}. Confirmación: no.",
        "",
        "| Tamaño | Familia | Control | Instancias completas | Fallos | Éxito |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for row in coverage:
        lines.append(
            f"| {row['size']} | {row['family']} | {row['control']} | "
            f"{row['complete_valid_instances']}/{row['planned_instances']} | "
            f"{row['failures']} | {row['success_rate']} |"
        )
    lines.extend(
        [
            "",
            "Las repeticiones se agregan dentro de cada instancia. "
            "Los IC y contrastes están en analysis.json; "
            "las observaciones y métricas conservan CSV fuente.",
            "",
            "![Calidad y coste](curves.png)",
            "",
            *report["limits"],
        ]
    )
    (directory / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    inventory_artifacts(output)
    write_json(output / "audit.json", audit(output))
    return {
        "pass": True,
        "analysis": str(directory),
        "complete_valid_instance_cells": len(units),
        "confirmation": False,
    }
