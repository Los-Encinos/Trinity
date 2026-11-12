"""Reproducible P1/P2 jobs; no experiment is run on import.

All defaults describe the full exploratory protocol.  A caller reducing any
sample count must label the resulting campaign as a reduced profile.
"""

from __future__ import annotations

import csv
import json
import time
from collections import OrderedDict
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .training import (
    ModelSpec,
    evaluate_model,
    features,
    fit_mlp,
    fit_model,
    mlp_predict,
    participation_and_jacobian,
    scalar_joint,
    stable_seed,
)


def _write_json(path, value):
    Path(path).write_text(
        json.dumps(value, indent=2, sort_keys=True, allow_nan=False), encoding="utf-8"
    )


def _write_csv(path, rows):
    if not rows:
        return
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _arms():
    """Unifactorial contrasts around C2/coherent/contextual/joint training."""
    base = {
        "policy": "C2",
        "executor": "coherent",
        "learning": "both",
        "contextual": True,
        "phase_initialization": "aligned",
    }
    arms = [("joint-C2", base)]
    arms.extend((f"policy-{p}", dict(base, policy=p)) for p in ("C0", "C1", "C3"))
    arms.extend((f"learning-{a}", dict(base, learning=a)) for a in ("fixed", "logits", "phases"))
    arms.extend((f"phase-{a}", dict(base, phase_initialization=a)) for a in ("inverted", "random"))
    arms.extend(
        (f"executor-{a}", dict(base, executor=a))
        for a in ("mixture", "selection", "flat", "scalar")
    )
    arms.extend(
        [
            ("prior-fixed", dict(base, policy="C3", learning="fixed")),
            ("best-fixed", dict(base, contextual=False)),
        ]
    )
    return arms


def individual_jobs(config=None):
    config = {} if config is None else config
    p1 = config.get("p1", config)
    p2 = config.get("p2", config)
    master_seed = int(config.get("master_seed", 20261110))
    counts = {
        "datasets": int(p2.get("datasets", 10)),
        "initializations": int(p2.get("initializations", 5)),
        "updates": int(p2.get("updates", 500)),
    }
    if any(v < 1 for v in counts.values()):
        raise ValueError("positive dataset/initialization/update counts required")
    result = []
    for i, beta in enumerate(
        np.linspace(np.pi / 12, 5 * np.pi / 12, int(p1.get("beta_points", 9)))
    ):
        result.append(
            {
                "job_id": f"p1-scan-beta-{i:02d}",
                "kind": "scan",
                "problem_id": "P1",
                "phase": "E-A",
                "beta": float(beta),
                "beta_index": i,
                "phase_points": int(p1.get("phase_points", 25)),
                "shots": list(p1.get("shots", [128, 1024, 8192])),
                "master_seed": master_seed,
            }
        )
    for problem, families in (("P1", ("beta",)), ("P2", ("beta", "xor"))):
        arms = _arms() + ([("classical-mlp", {"mlp": True})] if problem == "P2" else [])
        for family in families:
            for dataset in range(counts["datasets"]):
                for initialization in range(counts["initializations"]):
                    for name, options in arms:
                        job = {
                            "problem_id": problem,
                            "phase": "E-B",
                            "kind": "learning",
                            "family": family,
                            "dataset": dataset,
                            "initialization": initialization,
                            "variant_id": name,
                            "updates": counts["updates"],
                            "learning_rate": 0.03,
                            "train_n": 32,
                            "validation_n": 16,
                            "test_n": 128,
                            "ood_n": 128,
                            "master_seed": master_seed,
                            **options,
                        }
                        job["job_id"] = (
                            f"{problem.lower()}-{family}-d{dataset:02d}-i{initialization}-{name}"
                        )
                        job["block_id"] = (
                            f"{problem.lower()}-{family}-d{dataset:02d}-i{initialization}"
                        )
                        result.append(job)
    return result


def jobs(config=None):
    """One fresh process per paired dataset/initialization; scientific arms unchanged."""
    singles = individual_jobs(config)
    result = [job for job in singles if job["kind"] == "scan"]
    groups = OrderedDict()
    for job in singles:
        if job["kind"] == "learning":
            groups.setdefault(job["block_id"], []).append(job)
    for identifier, children in groups.items():
        first = children[0]
        offset = (first["dataset"] + first["initialization"]) % len(children)
        children = children[offset:] + children[:offset]
        result.append(
            {
                "job_id": identifier,
                "block_id": identifier,
                "kind": "batch",
                "problem_id": first["problem_id"],
                "phase": "E-B",
                "family": first["family"],
                "master_seed": first["master_seed"],
                "children": children,
            }
        )
    return result


def make_dataset(
    problem,
    family,
    dataset,
    *,
    train_n=32,
    validation_n=16,
    test_n=128,
    ood_n=128,
    master_seed=20261110,
):
    """Generate splits independently; return actual inputs, labels and probabilities."""
    values, seeds = {}, {}
    for split, n in (
        ("train", train_n),
        ("validation", validation_n),
        ("test", test_n),
        ("ood", ood_n),
    ):
        seed = stable_seed("TQCD-EXP-PLAN-001", master_seed, problem, family, dataset, split)
        seeds[split] = seed
        rng = np.random.default_rng(seed)
        if family == "beta":
            if split == "ood":
                side = rng.integers(0, 2, n)
                x = np.where(
                    side == 0,
                    rng.uniform(np.pi / 24, np.pi / 12, n),
                    rng.uniform(5 * np.pi / 12, 11 * np.pi / 24, n),
                )
            else:
                x = rng.uniform(np.pi / 12, 5 * np.pi / 12, n)
            t = (x - np.pi / 4) / (np.pi / 6)
            probability = 0.5 + 0.2 * t
        elif family == "xor":
            x = rng.uniform(-1, 1, (n, 2))
            if split == "ood":
                quadrants = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]])
                signs = quadrants[rng.choice(4, n, p=[0.4, 0.1, 0.1, 0.4])]
                x = abs(x) * signs
            probability = np.where(x[:, 0] * x[:, 1] < 0, 0.8, 0.2)
        else:
            raise ValueError("unknown data family")
        values[f"{split}_x"] = x
        if problem == "P2":
            values[f"{split}_y"] = rng.binomial(1, probability).astype(float)
            values[f"{split}_label_probability"] = probability
    return values, seeds


def classification_metrics(prediction, labels):
    p, y = np.asarray(prediction), np.asarray(labels)
    if not np.all(np.isfinite(p)) or np.min(p) < -1e-12 or np.max(p) > 1 + 1e-12:
        raise ValueError("invalid classification probability")
    # Clipping is used only to define finite log-loss at exact 0/1; Brier and
    # raw predictions retain the original exact values.
    clipped = np.clip(p, 1e-15, 1 - 1e-15)
    classes = [float(np.mean((p[y == k] >= 0.5) == bool(k))) for k in (0, 1) if np.any(y == k)]
    bins, ece = [], 0.0
    for i in range(10):
        selected = (p >= i / 10) & ((p < (i + 1) / 10) if i < 9 else (p <= 1))
        n = int(selected.sum())
        confidence = float(p[selected].mean()) if n else None
        frequency = float(y[selected].mean()) if n else None
        if n:
            ece += n / len(p) * abs(confidence - frequency)
        bins.append(
            {
                "lower": i / 10,
                "upper": (i + 1) / 10,
                "n": n,
                "predicted_mean": confidence,
                "label_mean": frequency,
            }
        )
    return {
        "brier": float(np.mean((p - y) ** 2)),
        "log_loss": float(-np.mean(y * np.log(clipped) + (1 - y) * np.log1p(-clipped))),
        "accuracy": float(np.mean((p >= 0.5) == y)),
        "balanced_accuracy": float(np.mean(classes)) if len(classes) == 2 else None,
        "ece_10_equal_width": float(ece),
        "calibration_bins": bins,
        "class_counts": [int(np.sum(y == k)) for k in (0, 1)],
        "log_clip": 1e-15,
    }


def validate_core(theta, x, spec, objective):
    from .quantum import a1_operations, execute

    h = features(x, spec.family, contextual=spec.contextual)
    raw = h @ np.asarray(theta).reshape(4, 3).T
    weights, _ = participation_and_jacobian(raw, spec)
    phases = np.column_stack((np.zeros(len(x)), raw[:, 2:]))
    prediction = evaluate_model(theta, x, spec, objective=objective)
    errors = []
    for i in range(min(8, len(x))):
        beta = float(x[i]) if spec.family == "beta" else np.pi / 4
        ops = a1_operations(beta)
        # H|0> and Ry(pi/2)|0> agree; classification only supplies |0>.
        if spec.family == "xor":
            ops = np.array(ops, copy=True)
            ops[2] = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
        joint = execute(
            ops, weights[i], phases[i], dephasing=float(spec.executor in {"mixture", "selection"})
        )
        expected = (
            joint[0].sum() if objective == "utility" else sum(joint[c, 1 - c % 2] for c in range(3))
        )
        errors.append(abs(float(expected) - prediction[i]))
    error = float(max(errors, default=0))
    if error > 1e-10:
        raise AssertionError(f"batch model disagrees with independent circuit executor: {error}")
    return error


def _learning_job(job, output):
    data, data_seeds = make_dataset(
        job["problem_id"],
        job["family"],
        job["dataset"],
        master_seed=job.get("master_seed", 20261110),
        **{k: job[k] for k in ("train_n", "validation_n", "test_n", "ood_n")},
    )
    np.savez_compressed(output / "dataset.npz", **data)
    # Shared initialization seed across matched arms; no dependence on scheduling.
    seed = stable_seed(
        "TQCD-EXP-PLAN-001",
        job.get("master_seed", 20261110),
        job["problem_id"],
        job["family"],
        job["dataset"],
        job["initialization"],
        "initialization",
    )
    objective = "utility" if job["problem_id"] == "P1" else "classification"
    spec = None
    if job.get("mlp"):
        inputs = {
            split: features(data[f"{split}_x"], job["family"])[:, 1:]
            for split in ("train", "validation", "test", "ood")
        }
        fit = fit_mlp(
            inputs["train"],
            data["train_y"],
            inputs["validation"],
            data["validation_y"],
            seed=seed,
            updates=job["updates"],
            learning_rate=job["learning_rate"],
        )

        def predict(split):
            return mlp_predict(fit["parameters"], inputs[split])

        core_error = None
    else:
        spec = ModelSpec(
            family=job["family"],
            **{k: job[k] for k in ("policy", "executor", "learning", "contextual")},
        )
        fit = fit_model(
            data["train_x"],
            data.get("train_y"),
            data["validation_x"],
            data.get("validation_y"),
            spec,
            seed=seed,
            updates=job["updates"],
            learning_rate=job["learning_rate"],
            phase_initialization=job["phase_initialization"],
            objective=objective,
        )

        def predict(split):
            return evaluate_model(fit["parameters"], data[f"{split}_x"], spec, objective=objective)

        core_error = validate_core(fit["parameters"], data["validation_x"], spec, objective)
    # No update or checkpoint selection occurs after this boundary.
    predictions = {split: predict(split) for split in ("train", "validation", "test", "ood")}
    np.savez_compressed(output / "predictions.npz", **predictions)
    np.savez_compressed(
        output / "parameters.npz",
        selected=fit["parameters"],
        final=fit["final_parameters"],
        checkpoint_steps=np.array([s for s, _ in fit["checkpoints"]]),
        checkpoint_parameters=np.stack([p for _, p in fit["checkpoints"]]),
        parameter_steps=fit["parameter_steps"],
        gradient_steps=fit["gradient_steps"],
    )
    _write_csv(output / "training.csv", fit["trace"])
    metrics = {}
    for split, pred in predictions.items():
        metrics[split] = (
            {"utility": float(pred.mean()), "regret": float(2 / 3 - pred.mean())}
            if objective == "utility"
            else classification_metrics(pred, data[f"{split}_y"])
        )
    metadata = {
        "data_seeds": data_seeds,
        "initialization_seed": seed,
        "model": asdict(spec) if spec else {"kind": "classical-mlp", "parameters": 13},
        "trainable_parameter_count": fit.get("trainable_parameter_count", 13),
        "selected_step": fit["selected_step"],
        "selection": "minimum validation loss; first tie",
        "training_objective": "negative mean P(C=0)" if objective == "utility" else "binary Brier",
        "readout": "P(C=0)" if objective == "utility" else "y=(c mod 2) XOR d",
        "test_frozen": True,
        "core_validation_max_error": core_error,
        "metrics": metrics,
        "shots": None,
        "simulation": "classical exact complex128",
    }
    if spec is not None:
        raw = (
            features(data["test_x"], spec.family, contextual=spec.contextual)
            @ fit["parameters"].reshape(4, 3).T
        )
        w, _ = participation_and_jacobian(raw, spec)
        metadata["test_mean_participation_entropy"] = float(np.mean(-np.sum(w * np.log(w), axis=1)))
        metadata["test_mean_kl_prior"] = float(
            np.mean(np.sum(w * np.log(w / [0.25, 0.25, 0.5]), axis=1))
        )
    _write_json(output / "metrics.json", metadata)
    primary = "regret" if objective == "utility" else "brier"
    return {
        "problem_id": job["problem_id"],
        "phase": "E-B",
        "variant_id": job["variant_id"],
        "control_id": "best-fixed",
        "independent_unit_id": f"{job['family']}-d{job['dataset']:02d}",
        "family": job["family"],
        "seed": seed,
        "initialization_id": job["initialization"],
        "quality_primary": metrics["test"][primary],
        "quality_primary_name": primary,
        "quality_secondary": metrics["ood"][primary],
        "quality_secondary_name": "ood_" + primary,
        "selected_step": fit["selected_step"],
        "updates": fit["updates"],
        "test_regret_threshold_met": (
            metrics["test"]["regret"] <= 0.005 if objective == "utility" else None
        ),
        "objective_evaluations": fit["objective_evaluations"],
        "gradient_evaluations": fit["gradient_evaluations"],
        "shots_total": None,
        "attempts_total": job["test_n"],
        "failures_total": 0,
        "gate_count": None,
        "depth": None,
        "ancillas": None,
        "core_validation_max_error": core_error,
        "validity_status": "pass",
        "metrics_artifact": "metrics.json",
        "predictions_artifact": "predictions.npz",
    }


def _scan_conditions(job):
    phases = np.linspace(0, 2 * np.pi, job["phase_points"])
    seen, conditions = set(), []

    def add(profile="C2", phase=0.0, tau=1.0, epsilon=0.0, m=3, dephasing=0.0):
        key = (profile, float(phase), tau, epsilon, m, dephasing)
        if key not in seen:
            seen.add(key)
            conditions.append(key)

    for profile in ("C0", "C1", "C2", "C3"):
        for phase in phases:
            add(profile, phase)
        for tau in (0.5, 1.0, 2.0):
            add(profile, tau=tau)
        for epsilon in (0.0, 0.01, 0.05):
            add(profile, epsilon=epsilon)
    for m in (4, 8):
        for phase in phases:
            add(phase=phase, m=m)
    for dephasing in (0.01, 0.05, 1.0):
        for phase in phases:
            add(phase=phase, dephasing=dephasing)
    return conditions


def _scan_job(job, output):
    from .quantum import a1_operations, execute, fourier
    from .relevance import participation

    beta = job["beta"]
    base_ops = a1_operations(beta)
    base_prior = np.array([np.cos(beta) ** 2 / 2, np.sin(beta) ** 2 / 2, 0.5])
    rows, samples, max_error, attempts = [], [], 0.0, 0
    for condition_index, (profile, phase, tau, epsilon, m, dephasing) in enumerate(
        _scan_conditions(job)
    ):
        ops = np.array([base_ops[j % 3] for j in range(m)])
        prior = np.array([base_prior[j % 3] for j in range(m)])
        prior /= prior.sum()
        # C1 can represent positive masses; endpoint zeros are approached with
        # an explicitly recorded finite log floor, never silently deleting labels.
        vals = (
            prior
            if profile == "C0"
            else (np.log(np.maximum(prior, 1e-15)) if profile == "C1" else np.zeros(m))
        )
        policy_prior = (
            np.array([0.25, 0.25, 0.5] * ((m + 2) // 3))[:m] if profile == "C3" else prior
        )
        policy_prior = policy_prior / policy_prior.sum()
        selected = participation(
            vals,
            np.ones(m, dtype=bool),
            profile=profile,
            tau=tau,
            epsilon=epsilon,
            prior=policy_prior,
        )
        w = np.asarray(selected.weights)
        phases = np.zeros(m)
        phases[2] = phase
        joint = execute(ops, w, phases, dephasing=dephasing)
        mixture = execute(ops, w, phases, dephasing=1.0)
        states = ops[:, :, 0]
        independent = (1 - dephasing) * scalar_joint(states, w, phases) + dephasing * mixture
        # Independent flat block construction, with the same logical catalogue.
        direct = np.einsum("cj,jd->cdj", fourier(m).conj().T, states).reshape(2 * m, m)
        a = np.sqrt(w) * np.exp(1j * phases)
        flat = (1 - dephasing) * abs(direct @ a).reshape(m, 2) ** 2 + dephasing * mixture
        error = float(max(np.max(abs(joint - independent)), np.max(abs(joint - flat))))
        max_error = max(max_error, error)
        bound = float(np.linalg.eigvalsh(states.conj() @ states.T).max() / m)
        p0, mix0 = float(joint[0].sum()), float(mixture[0].sum())
        row = {
            "condition": condition_index,
            "beta": beta,
            "profile": profile,
            "phase": phase,
            "tau": tau,
            "epsilon": epsilon,
            "catalogue_size": m,
            "dephasing": dephasing,
            "coherent_p0": p0,
            "mixture_p0": mix0,
            "selection_expected_p0": mix0,
            "flat_p0": float(flat[0].sum()),
            "scalar_p0": float(independent[0].sum()),
            "free_amplitude_upper_bound": bound,
            "regret_to_bound": bound - p0,
            "interference_effect": p0 - mix0,
            "data_probability_one": float(joint[:, 1].sum()),
            "independent_error": error,
            "log_floor_C1": 1e-15 if profile == "C1" else None,
            "weights": json.dumps(w.tolist()),
            "joint_probabilities": json.dumps(joint.tolist()),
        }
        rows.append(row)
        for shots in job["shots"]:
            for arm, probability in (
                ("coherent", joint),
                ("mixture", mixture),
                ("selection", mixture),
            ):
                seed = stable_seed(
                    job.get("master_seed", 20261110), job["job_id"], condition_index, shots, arm
                )
                rng = np.random.default_rng(seed)
                if arm == "selection":
                    branches = rng.choice(m, size=shots, p=w)
                    control = rng.integers(0, m, shots)
                    data = rng.random(shots) < abs(states[branches, 1]) ** 2
                    counts = np.bincount(control * 2 + data.astype(int), minlength=2 * m)
                else:
                    counts = rng.multinomial(shots, probability.ravel() / probability.sum())
                counts = counts.reshape(m, 2)
                accepted = int(counts[0].sum())
                attempts += shots
                samples.append(
                    {
                        "condition": condition_index,
                        "executor": arm,
                        "shots": shots,
                        "seed": seed,
                        "accepted": accepted,
                        "failed_postselection": shots - accepted,
                        "estimated_p0": accepted / shots,
                        "exact_p0": float(probability[0].sum()),
                        "counts": json.dumps(counts.tolist()),
                        "attempts_per_success": shots / accepted if accepted else None,
                    }
                )
    if max_error > 1e-10:
        raise AssertionError(f"P1 independent executors disagree: {max_error}")
    _write_csv(output / "exact_scan.csv", rows)
    _write_csv(output / "shots.csv", samples)
    _write_json(
        output / "design.json",
        {
            "simulation": "classical exact and sampled simulation; no hardware",
            "axes": "unifactorial about C2/tau1/epsilon0/M3/lambda0",
            "catalogue_extension": "repeat I,X,Ry cyclically; recompute spectral bound for M=4,8",
            "C0_mass": "A1 analytic mass repeated and normalized; oracle control without learning",
            "C2_prior": "A1 analytic prior; logits zero",
            "C3_prior": "fixed .25,.25,.5 cyclically",
            "shots_storage": "raw categorical counts for each independent multinomial sample",
            "max_independent_error": max_error,
            "configuration": job,
        },
    )
    return {
        "problem_id": "P1",
        "phase": "E-A",
        "variant_id": "exact-phase-and-sensitivity-scan",
        "control_id": "independent-scalar-and-flat",
        "independent_unit_id": f"beta-{job['beta_index']:02d}",
        "quality_primary": max_error,
        "quality_primary_name": "max_independent_error",
        "quality_secondary": None,
        "shots_total": attempts,
        "attempts_total": attempts,
        "failures_total": sum(s["failed_postselection"] for s in samples),
        "gate_count": None,
        "depth": None,
        "ancillas": None,
        "validity_status": "pass",
        "conditions": len(rows),
        "raw_artifact": "exact_scan.csv",
        "shots_artifact": "shots.csv",
    }


def run_job(job, output_dir):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    _write_json(output / "job.json", job)
    if job["kind"] == "batch":
        rows = []
        for child in job["children"]:
            started = time.perf_counter()
            directory = output / child["variant_id"]
            row = run_job(child, directory)
            row["wall_time_s"] = time.perf_counter() - started
            row["artifact_subdirectory"] = child["variant_id"]
            rows.append(row)
        return {
            "variant_rows": rows,
            "problem_id": job["problem_id"],
            "measurement": "paired arms in one fresh process; shared RSS",
        }
    if job["kind"] == "scan":
        return _scan_job(job, output)
    if job["kind"] == "learning":
        return _learning_job(job, output)
    raise ValueError("unknown P1/P2 job kind")
