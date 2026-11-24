"""Contextual candidate experiment, using unchanged coherent/scalar QCD kernels."""

from dataclasses import asdict, replace
from time import perf_counter

import numpy as np

from trinity.qcd.audit import stable_seed
from trinity.qcd.training import ModelSpec, evaluate_model, fit_model

from .metrics import Measurements, base_metrics
from .policies import fit_linear, linear_scores


def dataset(family, seed, n):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, (n, 2))
    if family == "additive":
        logits = 1.5 * x[:, 0] - 0.8 * x[:, 1]
    elif family == "interactive":
        logits = 3 * x[:, 0] * x[:, 1] + 0.3 * x[:, 0]
    elif family == "near_ties":
        logits = 0.008 * (x[:, 0] - x[:, 1])
    else:
        raise ValueError("unknown contextual family")
    probability = 1 / (1 + np.exp(-logits))
    return x, probability, rng.binomial(1, probability).astype(float)


def train_models(config, family):
    t = config["training"]
    seed = config["seed"]
    experiment = config["experiment_id"]
    x, _, y = dataset(
        family, stable_seed(experiment, family, "training", master=seed), t["train_n"]
    )
    vx, _, vy = dataset(
        family, stable_seed(experiment, family, "validation", master=seed), t["validation_n"]
    )
    spec = ModelSpec(family="xor", executor="coherent")
    fits = []
    for i in range(t["initializations"]):
        fitted = fit_model(
            x,
            y,
            vx,
            vy,
            spec,
            seed=stable_seed(experiment, family, "initialization", i, master=seed),
            updates=t["updates"],
            learning_rate=t["learning_rate"],
        )
        error = float(np.mean((evaluate_model(fitted["parameters"], vx, spec) - vy) ** 2))
        fits.append((error, i, fitted))
    _, selected, best = min(fits, key=lambda item: (item[0], item[1]))
    linear = fit_linear(x, y, vx, vy, updates=t["updates"], rate=t["learning_rate"])
    probabilities = linear_scores(linear["parameters"], vx)
    logits = np.log(
        np.clip(probabilities, 1e-12, 1 - 1e-12) / (1 - np.clip(probabilities, 1e-12, 1 - 1e-12))
    )
    temperature = min(
        (0.5, 1.0, 2.0), key=lambda tau: float(np.mean((1 / (1 + np.exp(-logits / tau)) - vy) ** 2))
    )
    return {
        "qcd_parameters": best["parameters"].tolist(),
        "linear_parameters": linear["parameters"],
        "temperature": temperature,
        "selected_initialization": selected,
        "spec": asdict(spec),
        "qcd_training": best,
        "linear_training": linear,
        "train_x": x.tolist(),
        "train_y": y.tolist(),
        "validation_x": vx.tolist(),
        "validation_y": vy.tolist(),
        "selection": "validation only; no test/instance observations",
        "encoder_version": "tu-context-2-v1",
    }


def prepare(family, seed, size, episodes):
    x, probability, _ = dataset(family, seed, episodes * size)
    rng = np.random.default_rng(stable_seed("environment", seed))
    reward = rng.uniform(5, 20, len(x))
    cost = rng.uniform(0, 5, len(x))
    if family == "near_ties":
        # Nearby probabilities alone would not ensure nearby utilities with variable rewards.
        reward.fill(10.0)
        cost.fill(2.0)
    valid = rng.random(len(x)) > 0.1
    valid.reshape(episodes, size)[:, 0] = True
    return {
        "features": x.tolist(),
        "reward": reward.tolist(),
        "cost": cost.tolist(),
        "valid": valid.tolist(),
    }, {
        "true_probabilities": probability.tolist(),
        "outcomes": (rng.random(len(x)) < probability).tolist(),
    }


def candidate_scores(features, model, control):
    x = np.asarray(features, dtype=float)
    if x.ndim != 2 or x.shape[1] != 2 or not np.isfinite(x).all() or (abs(x) > 1).any():
        raise ValueError("tu-context-2-v1 requires finite normalized Nx2 features")
    if len(x) == 0:
        return np.empty(0)
    if control in ("qcd", "scalar"):
        parameters = np.asarray(model["qcd_parameters"], dtype=float)
        if parameters.shape != (12,) or not np.isfinite(parameters).all():
            raise ValueError("QCD model requires 12 finite parameters")
        result = evaluate_model(
            model["qcd_parameters"],
            x,
            replace(
                ModelSpec(**model["spec"]), executor="scalar" if control == "scalar" else "coherent"
            ),
        )
        if not np.isfinite(result).all() or (result < -1e-12).any() or (result > 1 + 1e-12).any():
            raise ValueError("QCD probabilities must be finite and normalized")
        return result
    if control == "heuristic":
        return np.clip(0.5 + 0.15 * (x[:, 0] - x[:, 1]), 0, 1)
    if control not in ("linear", "softmax"):
        raise ValueError("unknown scoring control")
    p = linear_scores(model["linear_parameters"], x)
    if control == "softmax":
        z = np.log(np.clip(p, 1e-12, 1 - 1e-12) / (1 - np.clip(p, 1e-12, 1 - 1e-12)))
        p = 1 / (1 + np.exp(-z / model["temperature"]))
    return p


def select(ids, scores, rewards, costs, valid):
    n = len(ids)
    if len(set(ids)) != n or any(len(v) != n for v in (scores, rewards, costs, valid)):
        raise ValueError("candidate identity/dimension contract")
    if not all(np.isfinite(v).all() for v in (scores, rewards, costs)):
        raise ValueError("nonfinite candidate score")
    support = [i for i in range(n) if valid[i]]
    return (
        min(support, key=lambda i: (-(scores[i] * rewards[i] - costs[i]), ids[i]))
        if support
        else None
    )


def evaluate(config, family, size, seed, control, model, *, instance=None):
    m = Measurements()
    started = perf_counter()
    episodes = config["simulation"]["episodes"]
    with m.phase("setup"):
        public, private = (
            prepare(family, seed, size, episodes)
            if instance is None
            else (instance.public, instance.evaluator)
        )
        x = np.array(public["features"])
        probability = np.array(private["true_probabilities"])
        reward = np.array(public["reward"])
        cost = np.array(public["cost"])
        valid = np.array(public["valid"])
        outcome = np.array(private["outcomes"])
    with m.phase("oracle"):
        utility = (probability * reward - cost).reshape(episodes, size)
        legal = valid.reshape(episodes, size)
        best = np.max(np.where(legal, utility, -np.inf), axis=1)
    with m.phase("conformity"):
        coherent = candidate_scores(x, model, "qcd")
        scalar = candidate_scores(x, model, "scalar")
        error = float(np.max(abs(coherent - scalar)))
        if error > 1e-10:
            raise ValueError("coherent/scalar semantic parity failed")
    predicted = []
    chosen = []
    realized = []
    for episode in range(episodes):
        a = episode * size
        b = a + size
        with m.phase("policy"):
            features = x[a:b]
            with m.phase("inference"):
                p = candidate_scores(features, model, control)
            action = select(
                [f"candidate-{i:06}" for i in range(size)], p, reward[a:b], cost[a:b], valid[a:b]
            )
        predicted.extend(p.tolist())
        chosen.append(action)
        realized.append(float(outcome[a + action] * reward[a + action] - cost[a + action]))
    selected = np.array(chosen)
    observed = utility[np.arange(episodes), selected]
    regret = float(np.sum(best - observed))
    success = True
    seconds = perf_counter() - started - m.wall.get("oracle", 0.0)
    m.counts = {
        "candidate_predictions": len(x),
        "coherent_parity_predictions": len(x),
        "scalar_parity_predictions": len(x),
    }
    base_metrics(
        m,
        correct=True,
        success=success,
        published=episodes,
        violations=0,
        size=size,
        seconds=seconds,
    )
    m.put(
        "CAL-04",
        error,
        "absolute probability error",
        method="coherent vs independent scalar branch sum",
    )
    phase_b = config["training"]["selection_phase"]
    if phase_b:
        m.put("CAL-01", float(observed.sum()), "expected utility")
        m.put("CAL-03", regret, "expected utility", denominator=episodes)
    m.put("EST-04", len(x), "candidates")
    m.counts = {
        "candidate_predictions": len(x),
        "coherent_parity_predictions": len(x),
        "scalar_parity_predictions": len(x),
    }
    return {
        "metrics": m.finish(),
        "measurements": {
            "wall_s": m.wall,
            "cpu_s": m.cpu,
            "latency_s": m.latencies,
            "counts": m.counts,
        },
        "success": True,
        "correct": True,
        "logical": {
            "scores": predicted,
            "choices": chosen if phase_b else [],
            "expected_utility": float(observed.sum()) if phase_b else None,
            "regret": regret / episodes if phase_b else None,
            "regret_accumulated": regret if phase_b else None,
        },
        "trace": [
            {"episode": i, "action": a, "realized_reward": realized[i]}
            for i, a in enumerate(chosen)
        ]
        if phase_b
        else [],
        "evaluator": {
            "true_probabilities": probability.tolist(),
            "reward": reward.tolist(),
            "cost": cost.tolist(),
            "valid": valid.tolist(),
            "outcomes": outcome.tolist(),
        },
        "functional_equivalence_error": error,
        "phase": "B" if phase_b else "A",
        "primary": {
            "regret": regret / episodes if phase_b else None,
            "functional_equivalence_error": error,
        },
    }
