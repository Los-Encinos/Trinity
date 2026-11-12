"""Disjoint P6 training with the existing QCD/MLP optimizers."""

from __future__ import annotations

import time
from dataclasses import asdict, replace

import numpy as np

from trinity.qcd.audit import digest, stable_seed, write_json
from trinity.qcd.training import ModelSpec, evaluate_model, fit_mlp, fit_model, mlp_predict

from .episode import execute_episode
from .generators import scenarios
from .models import TaskState
from .oracle import encode, feature_pair, reference_effect, static_distance
from .simulator import Runtime


def dataset(split: str, seeds: int, master: int) -> tuple[np.ndarray, np.ndarray, list[dict]]:
    records = []
    for scenario in scenarios(split, seeds, master=master):
        runtime = Runtime(scenario)
        distances = {}
        # Enumerate meaningful prefixes plus the prepared alternative. No future events.
        prefixes = [
            TaskState(),
            TaskState(located=True),
            TaskState(located=True, authorized=True),
            TaskState(located=True, authorized=True, prepared=True),
            TaskState(located=True, authorized=True, holding=True),
            TaskState(located=True, authorized=True, holding=True, transported=True),
        ]
        for state in prefixes:
            obs = replace(runtime.observe(0), state=state)
            for p in obs.providers:
                effect = reference_effect(encode(state), p, obs)
                if effect is not None and effect not in distances:
                    distances[effect] = static_distance(obs, effect)
                distance = distances.get(effect)
                # Every provider is scored before a common legal mask in the teacher dataset.
                label = float(distance is not None)
                x = feature_pair(obs, p)
                records.append(
                    {
                        "scenario_id": scenario.scenario_id,
                        "split": split,
                        "independent_unit_id": scenario.independent_unit_id,
                        "provider": p.semantic_id,
                        "state": asdict(state),
                        "x": x,
                        "y": label,
                    }
                )
    if not records:
        raise ValueError("training and validation cannot be empty")
    return np.array([r["x"] for r in records]), np.array([r["y"] for r in records]), records


def train(config: dict, output) -> dict:
    from pathlib import Path

    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    tx, ty, training = dataset("train", config["train_seeds"], config["master_seed"])
    vx, vy, validation = dataset("validation", config["validation_seeds"], config["master_seed"])
    write_json(
        output / "datasets.json", {"train": training, "validation": validation}, exclusive=True
    )
    spec = ModelSpec(family="xor", executor="coherent")
    fitted = {}
    traces = []
    for kind in ("qcd", "mlp"):
        candidates = []
        for initialization in range(config["initializations"]):
            seed = stable_seed("p6-training", initialization, master=config["master_seed"])
            kwargs = dict(seed=seed, updates=config["training_updates"], learning_rate=0.03)
            result = (
                fit_model(tx, ty, vx, vy, spec, **kwargs)
                if kind == "qcd"
                else fit_mlp(tx, ty, vx, vy, **kwargs)
            )
            parameters = result["parameters"]
            pred = (
                evaluate_model(parameters, vx, spec)
                if kind == "qcd"
                else mlp_predict(parameters, vx)
            )
            loss = float(np.mean((pred - vy) ** 2))
            candidates.append((loss, initialization, parameters.tolist()))
            traces.append(
                {
                    "model": kind,
                    "initialization": initialization,
                    "seed": seed,
                    "validation_brier": loss,
                    "training": result,
                }
            )
        fitted[kind] = min(candidates)[2]
    selection = []
    for control in ("heuristic", "mlp"):
        successes = []
        duration = 0.0
        for scenario in scenarios(
            "validation", config["validation_seeds"], master=config["master_seed"]
        ):
            record, _ = execute_episode(
                scenario, "C-MOD", fitted | {"control": control}, config, "equal"
            )
            successes.append(record["success_valid"])
            duration += record["episode_s"]
        selection.append(
            {"control": control, "success_valid": float(np.mean(successes)), "episode_s": duration}
        )
    chosen = min(selection, key=lambda r: (-r["success_valid"], r["episode_s"]))["control"]
    result = {
        **fitted,
        "control": chosen,
        "selection": selection,
        "train_hash": digest(training),
        "validation_hash": digest(validation),
        "model_spec": asdict(spec),
        "elapsed_s": time.perf_counter() - started,
    }
    write_json(output / "training_trace.json", traces, exclusive=True)
    write_json(output / "models.json", result, exclusive=True)
    return result
