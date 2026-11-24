"""Suite schema v2; physical and simulated resource limits never alias."""

import copy
import math

from trinity.platform.config import _merge
from trinity.qcd.audit import digest

from .contracts import ExperimentSpec

SPECS = {
    "TU-P01": ExperimentSpec(
        "TU-P01",
        ("makespan",),
        ("fifo", "critical", "successors", "sid", "sid_crc", "milp"),
        (32, 1000, 10000, 100000),
        ("layered", "fork", "reconvergent"),
    ),
    "TU-P02": ExperimentSpec(
        "TU-P02",
        ("update_s", "evaluations"),
        ("full", "dirty", "memo", "sid", "sid_crc", "sid_no_reuse"),
        (1000, 10000, 100000),
        ("layered", "fork", "reconvergent"),
    ),
    "TU-P03": ExperimentSpec(
        "TU-P03",
        ("regret",),
        ("qcd", "scalar", "linear", "heuristic", "softmax"),
        (4, 16, 64, 128),
        ("additive", "interactive", "near_ties"),
    ),
    "TU-P04-A": ExperimentSpec(
        "TU-P04-A",
        ("amortized_query_s",),
        ("scan", "bvh", "compiled", "region_map"),
        (64, 256, 1024, 4096),
        ("uniform", "clustered", "boundary"),
    ),
    "TU-P04-B": ExperimentSpec(
        "TU-P04-B",
        ("route_cost", "query_s"),
        ("dijkstra", "hierarchical"),
        (64, 256, 1024, 4096),
        ("sparse", "dense"),
    ),
    "TU-P05": ExperimentSpec(
        "TU-P05",
        ("utility",),
        ("fifo", "edf", "weighted", "sid_crc", "milp"),
        (8, 32, 128),
        ("low", "medium", "high"),
    ),
    "TU-P06": ExperimentSpec(
        "TU-P06",
        ("wasted_work", "recovery_ticks"),
        ("restart", "checkpoint", "incremental", "sid", "sid_crc", "sid_no_reuse"),
        (100, 1000, 10000),
        ("mild", "intense"),
    ),
    "TU-T07": ExperimentSpec(
        "TU-T07",
        ("utility", "policy_s"),
        ("B0", "B1", "B2", "C1", "C2", "C3", "C4", "C5", "C6"),
        (50, 200, 2000, 10000),
        ("low", "high"),
    ),
}


def resolve(value):
    defaults = {
        "schema_version": 2,
        "protocol_version": "TU-0.1",
        "experiment_id": "TU-P01",
        "phase": "validate",
        "seed": 20261112,
        "sizes": [32],
        "families": ["layered"],
        "instances": 1,
        "repetitions": 3,
        "warmups": 1,
        "controls": ["fifo", "sid_crc"],
        "numeric_type": "integer",
        "physical": {
            "budget_s": 86400.0,
            "job_timeout_s": 300.0,
            "memory_bytes": 16 * 1024**3,
            "numerical_threads": 1,
            "measured_jobs": 1,
            "oracle_timeout_s": 60.0,
        },
        "simulation": {
            "processors": 4,
            "resources": 4,
            "capacity": 2,
            "horizon": 500,
            "regions": 16,
            "levels": 2,
            "queries": 100,
            "episodes": 100,
            "updates": 20,
            "change_fraction": 0.05,
            "failure_fraction": 0.15,
            "checkpoint_interval": 20,
            "query_update_ratio": 10,
            "fan_in": 2,
            "duration_max": 20,
            "alpha": 1.0,
            "beta": 1.0,
            "delta": 1.0,
            "recursion": False,
        },
        "training": {
            "train_n": 256,
            "validation_n": 64,
            "updates": 100,
            "initializations": 3,
            "learning_rate": 0.03,
            "selection_phase": False,
        },
        "preregister": None,
        "pilot_evidence": None,
        "gates": None,
        "evidence": {"replay": "one_per_condition", "trace": "full"},
    }
    config = _merge(defaults, value)
    if (
        config["evidence"]["replay"] not in ("one_per_condition", "all_instances")
        or config["evidence"]["trace"] != "full"
    ):
        raise ValueError("unsupported replay/trace policy")
    if (
        type(config["schema_version"]) is not int
        or config["schema_version"] != 2
        or config["protocol_version"] != "TU-0.1"
    ):
        raise ValueError("unsupported TU schema/protocol")
    if config["experiment_id"] not in SPECS or config["phase"] not in ("validate", "pilot", "main"):
        raise ValueError("unknown TU experiment/phase")
    spec = SPECS[config["experiment_id"]]
    if config["numeric_type"] not in ("integer", "float64"):
        raise ValueError("unsupported codec; strings require a separate contract")
    if config["numeric_type"] != "integer" and spec.id != "TU-P02":
        raise ValueError("float64 is a P02 DAG capability")
    for key in ("sizes", "families", "controls"):
        if (
            not isinstance(config[key], list)
            or not config[key]
            or len(set(config[key])) != len(config[key])
        ):
            raise ValueError(f"nonempty unique {key} required")
    if any(type(n) is not int or n < 1 for n in config["sizes"]):
        raise ValueError("positive integer sizes required")
    if set(config["controls"]) - set(spec.controls) or set(config["families"]) - set(spec.families):
        raise ValueError("unsupported experiment control/family")
    for key in ("seed", "instances", "repetitions", "warmups"):
        if type(config[key]) is not int or config[key] < (0 if key == "seed" else 1):
            raise ValueError(f"invalid {key}")
    if config["warmups"] != 1:
        raise ValueError("one independent warmup required")
    p, s, t = config["physical"], config["simulation"], config["training"]
    for group in (p, s, t):
        for key, number in group.items():
            if key in ("recursion", "selection_phase"):
                if type(number) is not bool:
                    raise ValueError("boolean switch required")
            elif (
                type(number) not in (int, float)
                or not math.isfinite(number)
                or number < 0
                or (number == 0 and key not in ("failure_fraction", "alpha", "beta", "delta"))
            ):
                raise ValueError(f"positive finite {key} required")
    integer_keys = (
        "processors",
        "resources",
        "capacity",
        "horizon",
        "regions",
        "levels",
        "queries",
        "episodes",
        "updates",
        "checkpoint_interval",
        "query_update_ratio",
        "fan_in",
        "duration_max",
    )
    if any(type(s[k]) is not int for k in integer_keys) or any(
        type(t[k]) is not int for k in ("train_n", "validation_n", "updates", "initializations")
    ):
        raise ValueError("integer simulation/training counts required")
    if (
        not 0 < s["change_fraction"] <= 1
        or not 0 <= s["failure_fraction"] <= 1
        or not 2 <= s["levels"] <= 5
    ):
        raise ValueError("fraction/level out of range")
    if (
        p["budget_s"] > 86400
        or p["memory_bytes"] > 16 * 1024**3
        or p["numerical_threads"] != 1
        or p["measured_jobs"] != 1
        or type(p["memory_bytes"]) is not int
    ):
        raise ValueError("physical resource limit exceeded")
    if max(p["job_timeout_s"], p["oracle_timeout_s"]) > 0.9 * p["budget_s"]:
        raise ValueError("job limit consumes audit reserve")
    if p["job_timeout_s"] > 300 or p["oracle_timeout_s"] > 60:
        raise ValueError("job/oracle limit exceeds protocol")
    if config["phase"] == "pilot" and config["instances"] < 5:
        raise ValueError("pilot needs at least five independent instances per condition")
    if config["phase"] == "pilot" and config["repetitions"] < 3:
        raise ValueError("pilot needs three temporal repetitions per instance")
    if config["phase"] == "main":
        if (
            config["instances"] < 30
            or config["repetitions"] < 3
            or not config["preregister"]
            or not config["pilot_evidence"]
        ):
            raise ValueError(
                "main needs 30 instances, 3 repeats, preregistration and pilot evidence"
            )
        if any(n not in spec.sizes for n in config["sizes"]):
            raise ValueError("main sizes outside protocol")
    return copy.deepcopy(config)


def condition_hash(config):
    c = resolve(config)
    return digest(
        {
            k: c[k]
            for k in (
                "experiment_id",
                "sizes",
                "families",
                "controls",
                "simulation",
                "training",
                "numeric_type",
                "evidence",
            )
        }
        | {
            "job_limits": {
                k: c["physical"][k]
                for k in (
                    "job_timeout_s",
                    "oracle_timeout_s",
                    "memory_bytes",
                    "numerical_threads",
                    "measured_jobs",
                )
            }
        }
    )
