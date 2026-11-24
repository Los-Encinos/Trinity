"""Content-checked evidence and preregistration gates before starting workers."""

import hashlib
import json
from pathlib import Path

from trinity.qcd.audit import digest

from .config import SPECS, condition_hash


def checked_file(reference):
    if (
        not isinstance(reference, dict)
        or not {"path", "sha256"} <= set(reference)
        or set(reference) - {"path", "sha256", "logical_hash"}
    ):
        raise ValueError("evidence requires exactly path and sha256")
    path = Path(reference["path"])
    if not path.is_file():
        raise ValueError("missing evidence file")
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != reference["sha256"]:
        raise ValueError("evidence hash mismatch")
    value = json.loads(payload.decode("utf-8"))
    if reference.get("logical_hash") and digest(value) != reference["logical_hash"]:
        raise ValueError("logical instance hash mismatch")
    return value


def check(config):
    evidence = {}
    if config["phase"] == "main":
        prereg = checked_file(config["preregister"])
        pilot = checked_file(config["pilot_evidence"])
        expected = condition_hash(config)
        if prereg.get("condition_hash") != expected or pilot.get("condition_hash") != expected:
            raise ValueError("main differs from frozen pilot/preregistered conditions")
        if (
            pilot.get("phase") != "pilot"
            or not pilot.get("complete")
            or pilot.get("independent_instances", 0) < 5
        ):
            raise ValueError("incomplete pilot cannot unlock main")
        projection = (
            pilot.get("projected_main_operating_s", float("inf"))
            * config["instances"]
            / pilot.get("projection_main_instances", 30)
            * (1 + config["repetitions"])
            / (1 + pilot.get("projection_main_repetitions", 3))
        )
        if projection > 0.9 * config["physical"]["budget_s"]:
            raise ValueError("full main matrix does not fit projected operating budget")
        if pilot.get("peak_rss_bytes", float("inf")) > config["physical"]["memory_bytes"]:
            raise ValueError("pilot exceeds memory budget")
        if not prereg.get("primary_metrics") or not isinstance(prereg.get("contrasts"), list):
            raise ValueError("main requires frozen primary metrics and explicit contrasts")
        if len(config["controls"]) > 1 and not prereg["contrasts"]:
            raise ValueError("main requires at least one frozen contrast")
        required = set(SPECS[config["experiment_id"]].primary)
        if config["experiment_id"] == "TU-P03" and not config["training"]["selection_phase"]:
            required = {"functional_equivalence_error"}
        allowed = required | {
            "wall_s",
            "worker_s",
            "cpu_s",
            "rss_bytes",
            "success",
            "makespan",
            "last_completion_tick",
            "recovery_censored",
        }
        if (
            not required <= set(prereg["primary_metrics"])
            or set(prereg["primary_metrics"]) - allowed
        ):
            raise ValueError("preregistered primary metrics do not match the experiment")
        for contrast in prereg["contrasts"]:
            if (
                set(contrast) != {"baseline", "variant", "metric", "primary"}
                or contrast["baseline"] not in config["controls"]
                or contrast["variant"] not in config["controls"]
                or type(contrast["primary"]) is not bool
                or contrast["metric"] not in allowed
                or contrast["baseline"] == contrast["variant"]
                or (contrast["primary"] and contrast["metric"] not in prereg["primary_metrics"])
            ):
                raise ValueError("invalid frozen contrast")
        declared = prereg.get("resolved_conditions")
        expected_conditions = {
            k: config[k]
            for k in (
                "sizes",
                "families",
                "controls",
                "simulation",
                "training",
                "numeric_type",
                "evidence",
            )
        }
        if declared != expected_conditions:
            raise ValueError(
                "preregistration omits resolved generators, weights or model parameters"
            )
        if prereg.get("generator_version") != "tu-generator-v1":
            raise ValueError("generator version not frozen")
        evidence.update(preregister=prereg, pilot=pilot)
    supplied = config.get("gates") or {}
    if not isinstance(supplied, dict):
        raise ValueError("gates must map identifiers to hashed evidence")
    for key, reference in supplied.items():
        evidence[key] = checked_file(reference)
    large = (
        config["experiment_id"] in ("TU-P01", "TU-P02")
        and max(config["sizes"]) >= 100000
        or config["experiment_id"] == "TU-T07"
        and max(config["sizes"]) >= 10000
    )
    if large and config["phase"] == "pilot":
        proof = evidence.get("scale", {})
        if (
            not proof.get("pass")
            or proof.get("approved_max_size", 0) < max(config["sizes"])
            or proof.get("projected_operating_s", float("inf"))
            > 0.9 * config["physical"]["budget_s"]
        ):
            raise ValueError("XL pilot requires a prior measured scaling/feasibility gate")
    if (
        config["experiment_id"] == "TU-P03"
        and config["training"]["selection_phase"]
        and config["phase"] != "validate"
    ):
        proof = evidence.get("P03-A", {})
        if (
            not proof.get("pass")
            or proof.get("max_error", float("inf")) > 1e-10
            or proof.get("model_contract") != "tu-context-2-v1"
        ):
            raise ValueError("P03-B requires P03-A coherent/scalar parity evidence")
    if (
        config["experiment_id"] == "TU-T07"
        and max(config["sizes"]) >= 200
        and config["phase"] != "validate"
    ):
        proof = evidence.get("T07-S", {})
        if not all(proof.get(key) for key in ("pass", "contracts", "replay", "B1", "S_pass")):
            raise ValueError("T07-M/L/XL require contracts, replay and B1 in T07-S")
        for experiment in (
            "TU-P01",
            "TU-P02",
            "TU-P03",
            "TU-P04-A",
            "TU-P04-B",
            "TU-P05",
            "TU-P06",
        ):
            if not evidence.get(experiment, {}).get("pass"):
                raise ValueError(f"T07 requires verified {experiment}")
    return {"pass": True, "evidence_hash": digest(evidence)}
