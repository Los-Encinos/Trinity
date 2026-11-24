"""Post-hoc optimizer diagnosis; never modifies historical models or results.

Run from the repository root with Python from the project environment.
Only train/validation labels select parameters; historical test is descriptive.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

from trinity.platform.tu.policies import fit_linear, linear_scores
from trinity.platform.tu.selection import candidate_scores
from trinity.qcd.audit import stable_seed
from trinity.qcd.training import ModelSpec, fit_model

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "results/tu_main_program_20261113_v001/campaigns/TU-P03-B-4-additive-70b91e9eea/main"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    model_path = RUN / "frozen_models/additive.json"
    model = read(model_path)
    config = read(RUN / "config.json")
    hashes = {}
    for name in (
        "src/trinity/qcd/training.py",
        "src/trinity/platform/tu/policies.py",
        "src/trinity/platform/tu/selection.py",
        "src/trinity/qcd/audit.py",
    ):
        frozen = (RUN / "source_snapshot" / name).read_bytes()
        assert frozen == (ROOT / name).read_bytes(), f"Historical source mismatch: {name}"
        hashes[name] = hashlib.sha256(frozen).hexdigest()
    hashes[str(model_path.relative_to(ROOT))] = hashlib.sha256(model_path.read_bytes()).hexdigest()
    x, y, vx, vy = (
        np.array(model[k]) for k in ("train_x", "train_y", "validation_x", "validation_y")
    )
    design = np.column_stack((np.ones(len(x)), x))

    def gradient(theta):
        p = linear_scores(theta, x)
        return design.T @ (2 * (p - y) * p * (1 - p)) / len(x)

    historical = fit_linear(x, y, vx, vy)
    np.testing.assert_allclose(historical["parameters"], model["linear_parameters"], atol=1e-14)
    extended = fit_linear(x, y, vx, vy, updates=10000)
    theta = np.zeros(3)
    first = np.zeros(3)
    second = np.zeros(3)
    best_loss = float("inf")
    adam_trace = []
    for step in range(101):
        val = float(np.mean((linear_scores(theta, vx) - vy) ** 2))
        adam_trace.append({"step": step, "validation_brier": val})
        if val < best_loss:
            best, best_loss, best_step = theta.copy(), val, step
        if step == 100:
            break
        g = gradient(theta)
        first = 0.9 * first + 0.1 * g
        second = 0.999 * second + 0.001 * g * g
        theta -= (
            0.03
            * (first / (1 - 0.9 ** (step + 1)))
            / (np.sqrt(second / (1 - 0.999 ** (step + 1))) + 1e-8)
        )

    # Reproduce all initializations; only the winner's trace was retained in the model.
    restarts = []
    reproduced = []
    for i in range(3):
        fit = fit_model(
            x,
            y,
            vx,
            vy,
            ModelSpec(**model["spec"]),
            seed=stable_seed(
                config["experiment_id"], "additive", "initialization", i, master=config["seed"]
            ),
            updates=100,
            learning_rate=0.03,
        )
        reproduced.append(fit)
        restarts.append(
            {
                "initialization": i,
                "selected_step": fit["selected_step"],
                "validation_brier": min(
                    t["validation_loss"] for t in fit["trace"] if t["validation_loss"] is not None
                ),
            }
        )
    winner = min(range(3), key=lambda i: restarts[i]["validation_brier"])
    assert winner == model["selected_initialization"]
    np.testing.assert_allclose(
        reproduced[winner]["parameters"], model["qcd_parameters"], atol=1e-14
    )

    predictors = {
        "qcd_historical": lambda z: candidate_scores(z, model, "qcd"),
        "linear_historical": lambda z: linear_scores(model["linear_parameters"], z),
        "softmax_historical": lambda z: candidate_scores(z, model, "softmax"),
        "linear_adam100_diagnostic": lambda z: linear_scores(best, z),
        "linear_gd10000_diagnostic": lambda z: linear_scores(extended["parameters"], z),
    }
    from trinity.qcd.training import evaluate_model

    for i, fit in enumerate(reproduced):
        predictors[f"qcd_reproduced_initialization_{i}"] = lambda z, parameters=fit["parameters"]: (
            evaluate_model(parameters, z, ModelSpec(**model["spec"]))
        )
    results = {}
    bundles = {}
    for folder in sorted((RUN / "raw").iterdir()):
        job = read(folder / "job.json")
        if not job["warmup"] and job["control"] == "qcd" and job["repeat"] == 1:
            bundles[job["instance"]] = job["bundle_id"]
    assert len(bundles) == 30
    for name, predict in predictors.items():
        regrets, errors, agreements = [], [], []
        for _instance, bundle_id in sorted(bundles.items()):
            path = RUN / "preparation/instances" / f"{bundle_id}.json"
            hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
            data = read(path)
            public, evaluator = data["public"], data["evaluator"]
            z = np.array(public["features"])
            true = np.array(evaluator["true_probabilities"])
            p = predict(z)
            reward, cost = np.array(public["reward"]), np.array(public["cost"])
            valid = np.array(public["valid"]).reshape(100, 4)
            utility = (true * reward - cost).reshape(100, 4)
            estimates = (p * reward - cost).reshape(100, 4)
            choice = np.argmax(np.where(valid, estimates, -np.inf), axis=1)
            oracle = np.argmax(np.where(valid, utility, -np.inf), axis=1)
            regrets.append(
                float(np.mean(utility[np.arange(100), oracle] - utility[np.arange(100), choice]))
            )
            errors.append(float(np.mean((p - true) ** 2)))
            agreements.append(float(np.mean(choice == oracle)))
        results[name] = {
            "train_brier": float(np.mean((predict(x) - y) ** 2)),
            "validation_brier": float(np.mean((predict(vx) - vy) ** 2)),
            "historical_test_mean_regret": float(np.mean(regrets)),
            "historical_test_mse_true_probability": float(np.mean(errors)),
            "historical_test_oracle_action_agreement": float(np.mean(agreements)),
            "instance_regrets": regrets,
        }
    np.testing.assert_allclose(
        results["qcd_historical"]["historical_test_mean_regret"], 0.031105, atol=1e-6
    )
    np.testing.assert_allclose(
        results["linear_historical"]["historical_test_mean_regret"], 0.93522, atol=1e-5
    )
    out = {
        "status": "Post-hoc descriptive diagnosis, not a new confirmatory comparison",
        "selection": (
            "Training labels determine updates; validation labels select checkpoints; "
            "historical test never selects parameters"
        ),
        "independent_training_sets": 1,
        "historical_test_instances": 30,
        "source_and_input_sha256": hashes,
        "qcd_reproduced_restarts": restarts,
        "linear_historical_parameters": model["linear_parameters"],
        "linear_initial_gradient": gradient(np.zeros(3)).tolist(),
        "linear_first_gd_update": (-0.03 * gradient(np.zeros(3))).tolist(),
        "linear_historical_gradient_norm": float(
            np.linalg.norm(gradient(model["linear_parameters"]))
        ),
        "linear_historical_last_validation_steps": historical["trace"][-6:],
        "linear_adam100_parameters": best.tolist(),
        "linear_adam100_selected_step": best_step,
        "linear_adam100_validation_trace": adam_trace,
        "linear_gd10000_parameters": extended["parameters"],
        "linear_gd10000_selected_step": min(extended["trace"], key=lambda t: t["validation_brier"])[
            "step"
        ],
        "results": results,
    }
    path = Path(__file__).with_suffix(".json")
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                k: v
                for k, v in out.items()
                if k not in ("source_and_input_sha256", "linear_adam100_validation_trace")
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
