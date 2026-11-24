"""Versioned registered capabilities; no arbitrary imports from configurations."""

from dataclasses import asdict

from trinity.qcd.audit import digest

from .config import SPECS, resolve
from .contracts import Status
from .generators import generate


def capability(config, size, control):
    experiment = config["experiment_id"]
    s = config["simulation"]
    if control == "milp":
        # A deterministic upper bound; large exact models do not consume attempts.
        horizon = s["horizon"] if experiment == "TU-P05" else size * s["duration_max"]
        if size * horizon > 250000:
            return Status.UNSUPPORTED, "time-indexed MILP variable bound exceeds 250000"
    if control == "B2" and size > 12:
        return (
            Status.UNSUPPORTED,
            "exact observable one-step admission enumerator limited to 12 tasks",
        )
    if control in ("C5", "C6") and (not s["recursion"] or s["levels"] < 3):
        return (
            Status.BLOCKED_BY_IMPLEMENTATION,
            "requires enabled certified binary responsibility template and at least three levels",
        )
    return None, ""


def describe(value):
    config = resolve(value)
    conditions = []
    for size in config["sizes"]:
        for family in config["families"]:
            for control in config["controls"]:
                status, reason = capability(config, size, control)
                conditions.append(
                    {
                        "size": size,
                        "family": family,
                        "control": control,
                        "status": str(status) if status else "ADMITTED",
                        "reason": reason,
                        "independent_instances": config["instances"],
                        "measured_repetitions": config["repetitions"],
                        "jobs": 0
                        if status
                        else config["instances"] * (config["warmups"] + config["repetitions"]),
                    }
                )
    jobs = sum(row["jobs"] for row in conditions)
    return {
        "protocol": config["protocol_version"],
        "experiment": asdict(SPECS[config["experiment_id"]]),
        "config_hash": digest(config),
        "conditions": conditions,
        "measured_jobs": sum(
            row["jobs"] * config["repetitions"] // (1 + config["repetitions"]) for row in conditions
        ),
        "isolated_jobs_including_warmups": jobs,
        "physical": config["physical"],
        "operating_budget_s": 0.9 * config["physical"]["budget_s"],
        "audit_reserve_s": 0.1 * config["physical"]["budget_s"],
        "worst_case_job_budget_s": jobs * config["physical"]["job_timeout_s"],
        "physical_simulated_capacity_separate": True,
        "campaign_executed": False,
        "resolved": config,
    }


class RegisteredAdapter:
    def __init__(self, experiment_id):
        if experiment_id not in SPECS:
            raise ValueError("unregistered experiment")
        self.spec = SPECS[experiment_id]

    def generate(self, size, family, seed, configuration):
        from .contracts import InstanceBundle

        if self.spec.id == "TU-P03":
            from .selection import prepare

            public, private = prepare(family, seed, size, configuration["simulation"]["episodes"])
            return InstanceBundle(self.spec.id, f"{family}:{size}:{seed}", seed, public, private)
        if self.spec.id.startswith("TU-P04"):
            from .spatial import prepare_coverage, prepare_routes

            public = (prepare_coverage if self.spec.id.endswith("A") else prepare_routes)(
                configuration, size, family, seed
            )
            return InstanceBundle(self.spec.id, f"{family}:{size}:{seed}", seed, public, {})
        return generate(self.spec.id, size, family, seed, configuration["simulation"])

    def execute(self, instance, configuration, *, control, size, family, model=None):
        status, reason = capability(configuration, size, control)
        if status:
            return {"status": status, "reason": reason}
        experiment = self.spec.id
        if experiment == "TU-P02":
            from .incremental import evaluate

            result = evaluate(
                instance,
                control,
                configuration["simulation"],
                numeric_type=configuration["numeric_type"],
                max_history_bytes=configuration["physical"]["memory_bytes"] // 4,
            )
        elif experiment == "TU-P03":
            from .selection import evaluate

            if model is None:
                raise ValueError("frozen trained model required")
            result = evaluate(
                configuration,
                family,
                size,
                instance.seed_environment,
                control,
                model,
                instance=instance,
            )
        elif experiment.startswith("TU-P04"):
            from .spatial import coverage, routes

            result = (coverage if experiment.endswith("A") else routes)(
                configuration, size, family, instance.seed_environment, control, instance=instance
            )
        else:
            from .execution import simulate

            predictor = None
            if control in ("C3", "C4", "C6"):
                if model is None:
                    raise ValueError("frozen T07 encoder/model required")
                from trinity.qcd.training import ModelSpec, evaluate_model

                def predictor(x):
                    return evaluate_model(model["qcd_parameters"], x, ModelSpec(**model["spec"]))

            result = simulate(instance, control, configuration, model=predictor)
            if experiment == "TU-P06" and "correct" in result:
                clean = simulate(instance, control, configuration, clean=True)
                result["clean_pair"] = clean
                result["logical"]["clean"] = clean["logical"]
                denominator = clean["primary"]["makespan"]
                from dataclasses import asdict

                from .contracts import MetricRecord

                if denominator and result["primary"]["makespan"] is not None:
                    result["metrics"]["ROB-03"] = asdict(
                        MetricRecord(
                            100 * (result["primary"]["makespan"] - denominator) / denominator,
                            "%",
                            "run",
                            "paired clean/perturbed makespan",
                        )
                    )
                result["correct"] = result["correct"] and clean["correct"]
        if "status" not in result:
            result["status"] = (
                Status.COMPLETED_VALID if result["correct"] else Status.COMPLETED_INVALID
            )
        if "logical" in result:
            result["logical_hash"] = digest(result["logical"])
        return result


ADAPTERS = {name: RegisteredAdapter(name) for name in SPECS}
