"""Derived realization and scaling; never changes instances or domain decisions."""

from collections import defaultdict

import numpy as np

from trinity.qcd.audit import digest, stable_seed


def realization(config, bundle, result=None):
    """Describe actual denominators, including finite-size rounding of sensitivities."""
    s, p = config["simulation"], bundle["public"]
    tasks, events = p.get("tasks", []), bundle.get("events", [])
    rows = []

    def put(factor, requested, applied, denominator, unit, epoch=None):
        rows.append(
            {
                "factor": factor,
                "requested": requested,
                "applied": applied,
                "denominator": denominator,
                "unit": unit,
                "epoch": epoch,
            }
        )

    if tasks:
        put(
            "fan_in_mean",
            s["fan_in"],
            sum(len(t["deps"]) for t in tasks) / len(tasks),
            len(tasks),
            "dependencies/task",
        )
        put(
            "duration_max",
            s["duration_max"],
            max(t["duration"] for t in tasks),
            len(tasks),
            "simulated ticks",
        )
    if config["experiment_id"] == "TU-P06":
        failed = {e["target"] for e in events if e["kind"] == "fail"}
        put(
            "failure_fraction",
            s["failure_fraction"],
            len(failed) / s["processors"],
            s["processors"],
            "processors",
        )
        for e in events:
            if e["kind"] == "source":
                put(
                    "change_fraction",
                    s["change_fraction"],
                    len(e["sources"]) / len(p["sources"]),
                    len(p["sources"]),
                    "sources",
                    e["tick"],
                )
    if config["experiment_id"] == "TU-P02" and result:
        for epoch in result["logical"]["epochs"]:
            if not epoch["index"]:
                continue
            put(
                "change_fraction",
                s["change_fraction"],
                len(epoch["changed_sources"]) / len(p["sources"]),
                len(p["sources"]),
                "sources",
                epoch["index"],
            )
            put(
                "affected_fraction",
                None,
                len(epoch["affected"]) / len(tasks),
                len(tasks),
                "DAG nodes",
                epoch["index"],
            )
    if config["experiment_id"] == "TU-P04-A":
        n = len(p["modules"])
        put(
            "change_fraction",
            s["change_fraction"],
            max(1, int(n * s["change_fraction"])) / n,
            n,
            "modules per update",
        )
    if config["experiment_id"] == "TU-P04-B":
        n = len(p["graph"])
        for epoch in (1, 2):
            removed = max(1, int(n * s["change_fraction"])) if n else 0
            put(
                "change_fraction",
                s["change_fraction"],
                removed / n if n else None,
                n,
                "remaining directed links per update",
                epoch,
            )
            n -= removed
    return rows


def scaling(observations, definitions, states, *, resamples=10000):
    """Independent-instance bootstrap within sizes; sources and generator strata never pool."""
    definitions = {r["id"]: r for r in definitions}
    repeats = defaultdict(list)
    groups = defaultdict(dict)
    for item in observations:
        row = definitions[item["condition"]]
        if (
            row["kind"] != "base"
            or states[row["id"]]["status"] != "MAIN_COMPLETE"
            or item["status"] != "COMPLETED_VALID"
            or not item.get("wall_s")
        ):
            continue
        key = (row["id"], item["control"], item["instance"])
        repeats[key].append(float(item["wall_s"]))
    for (ident, control, _instance), values in repeats.items():
        row = definitions[ident]
        c, state = row["config"], states[ident]
        if len(values) != c["repetitions"]:
            continue
        stratum = digest(
            {
                k: c[k]
                for k in (
                    "experiment_id",
                    "families",
                    "training",
                    "numeric_type",
                    "simulation",
                    "physical",
                )
            }
            | {"source_hash": state.get("source_hash"), "control": control}
        )
        group = groups[stratum]
        group.setdefault(
            "metadata",
            {
                "experiment": c["experiment_id"],
                "control": control,
                "family": c["families"][0],
                "numeric_type": c["numeric_type"],
                "selection_phase": c["training"]["selection_phase"],
                "source_hash": state.get("source_hash"),
                "stratum": stratum,
            },
        )
        group.setdefault("sizes", {}).setdefault(c["sizes"][0], []).append(float(np.mean(values)))
    fits = []
    for group in groups.values():
        cells = sorted(group["sizes"].items())
        if len(cells) < 3:
            fits.append(
                {
                    **group["metadata"],
                    "exponent": None,
                    "reason": "fewer than three homogeneous measured scales",
                }
            )
            continue
        x = np.log([size for size, _ in cells])
        xcenter = x - x.mean()
        means = np.array([np.mean(values) for _, values in cells])
        y = np.log(means)
        slope = float(xcenter @ y / (xcenter @ xcenter))
        intercept = float(y.mean() - slope * x.mean())
        rng = np.random.default_rng(stable_seed(group["metadata"]["stratum"], "scaling"))
        bootstrap = np.zeros(resamples)
        for weight, (_, values) in zip(xcenter / (xcenter @ xcenter), cells, strict=True):
            values = np.array(values)
            # Independent worlds across sizes; only temporal repeats have been averaged.
            boot = np.log(
                np.mean(values[rng.integers(0, len(values), (resamples, len(values)))], axis=1)
            )
            bootstrap += weight * boot
        fits.append(
            {
                **group["metadata"],
                "exponent": slope,
                "ci95": np.percentile(bootstrap, [2.5, 97.5]).tolist(),
                "intercept": intercept,
                "range": [cells[0][0], cells[-1][0]],
                "sizes": [size for size, _ in cells],
                "independent_n": [len(v) for _, v in cells],
                "residuals_log": (y - intercept - slope * x).tolist(),
                "bootstrap_resamples": resamples,
                "interpretation": "empirical exponent over this finite range; not Big O",
            }
        )
    return fits
