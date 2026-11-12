"""Auditable, paired P3/P4 jobs. No historical experiment is silently reused."""

from __future__ import annotations

import hashlib
import math
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from .composition import (
    ProgramCache,
    compose_tiers,
    composition_geometry,
    equal,
    evaluate_program,
    execute_mediated,
    exhaustive_oracle,
    make_catalog,
    state_key,
    uniform_cost_search,
)
from .contracts import canonical_value
from .coordination import (
    FlatMediator,
    HCoordinator,
    ShareMessage,
    canonical_bytes,
    coordination_geometry,
)
from .quantum import a1_operations, execute

P3_ARMS = (
    "h_memory",
    "h_no_memory",
    "flat_memory",
    "flat_no_memory",
    "with_signal",
    "without_signal",
)
P4_ARMS = ("flat", "flat_cache", "geometry_no_h", "h_regional", "tiered", "permuted")


def _save(path: Path, value: object) -> None:
    path.write_bytes(canonical_bytes(value) + b"\n")


def jobs(config: dict) -> list[dict]:
    """Each job owns all paired arms; root may flatten ``variant_rows`` for analysis."""
    result = []
    seed = int(config.get("master_seed", config.get("seed", 20261110)))
    enabled = config.get("problems", ["P3", "P4"])
    if "P3" in enabled:
        options = config.get("p3", {})
        scenarios = [
            {"block_length": block, "ttl": ttl, "falsification": "none"}
            for block in (8, 32)
            for ttl in (2, 16)
        ]
        scenarios += [
            {"block_length": 32, "ttl": 16, "falsification": flag}
            for flag in (
                "shuffled",
                "expired",
                "reset",
                "revoke",
                "collisions",
                "permuted",
                "bypass",
            )
        ]
        if options.get("scenarios") is not None:
            scenarios = options["scenarios"]
        for trajectory in range(int(options.get("trajectories", 30))):
            for scenario in scenarios:
                name = (
                    f"b{scenario['block_length']}-ttl{scenario['ttl']}-{scenario['falsification']}"
                )
                result.append(
                    {
                        "job_id": f"p3-t{trajectory:02}-{name}",
                        "problem_id": "P3",
                        "independent_unit_id": f"trajectory-{trajectory:02}",
                        "trajectory": trajectory,
                        "seed": seed + 3000 + trajectory,
                        "episodes": int(options.get("episodes", 256)),
                        "scenario_id": name,
                        **scenario,
                    }
                )
    if "P4" in enabled:
        options = config.get("p4", {})
        baseline = {
            "depth": 4,
            "catalog_size": 8,
            "tiers": 2,
            "reuse": "high",
            "grouping": "favorable",
        }
        settings = [baseline]
        for key, values in (("depth", (2, 6)), ("catalog_size", (16, 32)), ("tiers", (1, 3))):
            settings.extend([{**baseline, key: value} for value in values])
        settings.extend(
            [
                {**baseline, "reuse": reuse, "grouping": grouping}
                for reuse, grouping in (
                    ("low", "favorable"),
                    ("high", "unfavorable"),
                    ("low", "unfavorable"),
                )
            ]
        )
        if options.get("settings") is not None:
            settings = options["settings"]
        for family in range(int(options.get("families", 10))):
            for library in options.get("libraries", ["gates", "functions"]):
                for setting in settings:
                    name = (
                        f"d{setting['depth']}-c{setting['catalog_size']}-t{setting['tiers']}"
                        f"-{setting['reuse']}-{setting['grouping']}"
                    )
                    result.append(
                        {
                            "job_id": f"p4-{library}-f{family:02}-{name}",
                            "problem_id": "P4",
                            "independent_unit_id": f"{library}-family-{family:02}",
                            "family": family,
                            "library": library,
                            "seed": seed + 4000 + family + (1000 if library == "functions" else 0),
                            "requests": int(options.get("requests", 20)),
                            "node_budget": int(
                                options.get("max_nodes", options.get("node_budget", 10_000))
                            ),
                            "scenario_id": name,
                            **setting,
                        }
                    )
    identifiers = [job["job_id"] for job in result]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Duplicate experimental job IDs")
    return result


def trajectory_inputs(job: dict) -> tuple[list[dict], list[dict]]:
    """One public input stream and one evaluator-only latent truth stream."""
    rng = np.random.default_rng(job["seed"])
    episodes, block_length, ttl = job["episodes"], job["block_length"], job["ttl"]
    blocks = math.ceil(episodes / block_length)
    truth = rng.integers(0, 2, size=blocks)
    shares = rng.integers(0, 2, size=blocks)
    shuffled = rng.permutation(truth)
    stream = [[] for _ in range(episodes)]
    public, evaluator = [], []
    flag = job["falsification"]
    for episode in range(episodes):
        block = episode // block_length
        nonce = f"trajectory-{job['trajectory']}:block-{block}"
        mode = int(shuffled[block] if flag == "shuffled" else truth[block])
        for share_index, sender in enumerate(("left", "right")):
            omitted = rng.random() < 0.2
            duplicate = rng.random() < 0.1
            delay = int(rng.choice([0, 1, 4], p=[0.7, 0.2, 0.1]))
            if omitted or episode + delay >= episodes:
                continue
            value = int(shares[block]) ^ (mode if share_index else 0)
            created = episode - ttl - 1 if flag == "expired" else episode
            route = (f"host:{sender}", "coordinator")
            if flag == "bypass" and sender == "right":
                route = ("coordinator",)
            msg = ShareMessage(
                f"{nonce}:e{episode}:{sender}",
                sender,
                "coordinator",
                share_index,
                value,
                block,
                nonce,
                0,
                created,
                created + ttl,
                route,
            )
            stream[episode + delay].append(asdict(msg))
            if duplicate:
                stream[episode + delay].append(asdict(msg))
            if flag == "collisions":
                stream[episode + delay].append(asdict(replace(msg, value=1 - value)))
        public.append(
            {
                "episode": episode,
                "context_version": block,
                "nonce": nonce,
                "catalog_version": 0,
                "coordinates": {"left": [0.5, 0, 0], "right": [-0.5, 0, 0]}
                if flag == "permuted"
                else {"left": [-0.5, 0, 0], "right": [0.5, 0, 0]},
            }
        )
        evaluator.append({"episode": episode, "mode": int(truth[block])})
    for episode, record in enumerate(public):
        record["messages"] = stream[episode]
    return public, evaluator


def _control_probability(true_mode: int, known_mode: int | None) -> float:
    phase = -np.pi * known_mode if known_mode is not None else 0.0
    joint = execute(a1_operations(np.pi / 4, mode=true_mode), [0.25, 0.25, 0.5], [0, 0, phase])
    return float(np.asarray(joint)[0].sum())


def _p3(job: dict, output: Path) -> dict:
    public, evaluator = trajectory_inputs(job)
    _save(output / "inputs.json", public)
    _save(output / "evaluator_truth.json", evaluator)
    geometry = coordination_geometry(job["falsification"] == "permuted")
    _save(output / "geometry.json", canonical_value(geometry))
    variants = []
    order = list(P3_ARMS)
    offset = job["trajectory"] % len(order)
    order = order[offset:] + order[:offset]
    for variant in order:
        started = time.perf_counter()
        mediator = None
        if variant.startswith(("h_", "flat_")):
            cls = HCoordinator if variant.startswith("h_") else FlatMediator
            mediator = cls(
                memory=variant.endswith("_memory") and "no_memory" not in variant,
                registry=coordination_geometry(job["falsification"] == "permuted"),
            )
        episodes = []
        for record, expected in zip(public, evaluator, strict=True):
            episode_start = time.perf_counter()
            index = record["episode"]
            statuses = []
            snapshot = None
            if mediator is not None:
                mediator.begin(index, record["context_version"], 0, record["nonce"])
                if job["falsification"] == "reset" and index % job["block_length"] == 4:
                    mediator.reset()
                if job["falsification"] == "revoke" and index == job["episodes"] // 2:
                    mediator.revoke("right")
                for raw in record["messages"]:
                    message = ShareMessage(**{**raw, "route": tuple(raw["route"])})
                    statuses.append(
                        {"message_id": message.message_id, "status": mediator.receive(message)}
                    )
                snapshot = mediator.freeze()
                known_mode = snapshot.mode
            elif variant == "with_signal":
                # Explicit privileged information reference, never the main matched control.
                known_mode = expected["mode"]
            else:
                known_mode = None
            utility = _control_probability(expected["mode"], known_mode)
            analytic = (2 / 3) if (known_mode or 0) == expected["mode"] else 0.0
            valid = abs(utility - analytic) <= 1e-10
            if not valid:
                utility = 0.0
            episodes.append(
                {
                    "episode": index,
                    "utility": utility,
                    "expected_utility": analytic,
                    "mode": expected["mode"],
                    "estimated_mode": known_mode,
                    "signal_available": known_mode is not None,
                    "fallback_without_signal": known_mode is None,
                    "status": "pass" if valid else "fail",
                    "messages": statuses,
                    "snapshot": asdict(snapshot) if snapshot else None,
                    "wall_time_s": time.perf_counter() - episode_start,
                    "memory_entries": len(mediator.entries) if mediator else 0,
                }
            )
        elapsed = time.perf_counter() - started
        stats = dict(mediator.stats) if mediator else {}
        failures = sum(row["status"] != "pass" for row in episodes)
        row = {
            "run_id": f"{job['job_id']}:{variant}",
            "problem_id": "P3",
            "independent_unit_id": job["independent_unit_id"],
            "variant_id": variant,
            "control_id": "flat_memory" if "no_memory" not in variant else "flat_no_memory",
            "scenario_id": job["scenario_id"],
            "seed": job["seed"],
            "structure_hash": geometry.snapshot_hash,
            "quality_primary": float(np.mean([event["utility"] for event in episodes])),
            "quality_secondary": float(np.mean([event["signal_available"] for event in episodes])),
            "wall_time_s": elapsed,
            "peak_rss_bytes": None,
            "shots_total": 0,
            "attempts_total": len(episodes),
            "failures_total": failures,
            "abstentions_total": 0,
            "validity_status": "fail" if failures else "pass",
            "messages_total": stats.get("received", 0),
            "bytes_logical": stats.get("bytes_logical", 0),
            "cache_hit_rate": stats.get("cache_hits", 0) / max(1, len(episodes)),
            "memory_peak_entries": stats.get("peak_entries", 0),
            "coordination": stats,
            "oracle_max_error": max(abs(e["utility"] - e["expected_utility"]) for e in episodes),
            "raw_artifact": f"{variant}.episodes.json",
            "measurement": "exact classical simulation; logical messages; shared-job RSS only",
        }
        _save(output / row["raw_artifact"], episodes)
        variants.append(row)
    return _finish_job(job, variants, "h_memory", output, order)


def composition_inputs(job: dict) -> list[dict]:
    rng = np.random.default_rng(job["seed"])
    base = make_catalog(job["library"], job["catalog_size"])
    ids = [ref.reference_id for ref in base]
    pool = [tuple(rng.choice(ids, size=job["depth"]).tolist()) for _ in range(4)]
    retired: list[str] = []
    requests = []
    version = 0
    for index in range(job["requests"]):
        if index > 0 and index % 5 == 0:
            active = [ref for ref in ids if ref not in retired]
            count = min(len(active), max(1, math.ceil(len(ids) * 0.1)))
            retired.extend(rng.choice(active, size=count, replace=False).tolist())
            version += 1
        if job["reuse"] == "high" and rng.random() < 0.8:
            target_program = pool[int(rng.integers(4))]
        else:
            target_program = tuple(rng.choice(ids, size=job["depth"]).tolist())
        target = evaluate_program(target_program, base, job["library"])
        requests.append(
            {
                "request": index,
                "catalog_version": version,
                "retired": tuple(retired),
                "target_program": target_program,
                "target": target,
                "target_hash": hashlib.sha256(state_key(target, job["library"])).hexdigest(),
            }
        )
    return requests


def _p4(job: dict, output: Path) -> dict:
    inputs = composition_inputs(job)
    _save(
        output / "inputs.json",
        [{key: value for key, value in request.items() if key != "target"} for request in inputs],
    )
    np.savez_compressed(
        output / "targets.npz", **{f"request_{row['request']}": row["target"] for row in inputs}
    )
    # Reference evaluation is outside treatment timing, with its separate measured cost.
    oracle_start = time.perf_counter()
    oracle_costs = {}
    if job["depth"] <= 4:
        for request in inputs:
            version = request["catalog_version"]
            if version not in oracle_costs:
                cat = make_catalog(job["library"], job["catalog_size"], version, request["retired"])
                oracle_costs[version] = exhaustive_oracle(cat, job["library"], job["depth"])
    oracle_seconds = time.perf_counter() - oracle_start
    variants = []
    order = list(P4_ARMS)
    offset = job["family"] % len(order)
    order = order[offset:] + order[:offset]
    for variant in order:
        started = time.perf_counter()
        cache = ProgramCache(64)
        records = []
        for request in inputs:
            query_start = time.perf_counter()
            catalog = make_catalog(
                job["library"], job["catalog_size"], request["catalog_version"], request["retired"]
            )
            cache.change_version(request["catalog_version"])
            registry = composition_geometry(
                catalog,
                tiers=job["tiers"],
                grouping=job["grouping"],
                seed=job["seed"],
                permuted=variant == "permuted",
            )
            key = state_key(request["target"], job["library"])
            cached = cache.get(key) if variant != "flat" else None
            if cached is not None:
                program, status, nodes, checks = cached, "solved", 0, len(cached)
            else:
                found = uniform_cost_search(
                    request["target"],
                    catalog,
                    job["library"],
                    max_depth=job["depth"],
                    node_budget=job["node_budget"],
                )
                program, status = found.references, found.status
                nodes, checks = found.nodes_expanded, found.admissibility_checks
            oracle = oracle_costs.get(request["catalog_version"], {}).get(key)
            valid, flat_equal = True, None
            messages = []
            compilation_s = 0.0
            if status == "solved":
                compile_start = time.perf_counter()
                flat_value = evaluate_program(program, catalog, job["library"])
                mediated_value, messages = execute_mediated(
                    program,
                    catalog,
                    job["library"],
                    registry,
                    regional=variant in {"h_regional", "tiered", "permuted"},
                    request=request["request"],
                )
                valid = equal(mediated_value, flat_value, job["library"])
                if variant == "tiered":
                    service = compose_tiers(program, job["tiers"])
                    recursive_value = service.execute(catalog, job["library"])
                    flat_equal = equal(flat_value, recursive_value, job["library"])
                    valid = valid and flat_equal
                compilation_s = time.perf_counter() - compile_start
                valid = valid and equal(flat_value, request["target"], job["library"])
                if job["depth"] <= 4:
                    valid = valid and oracle is not None and len(program) == oracle
                if valid and variant != "flat":
                    cache.put(key, program)
            if not valid:
                status = "invalid"
            records.append(
                {
                    "request": request["request"],
                    "status": status,
                    "program": program,
                    "program_cost": len(program) if status == "solved" else None,
                    "oracle_cost": oracle,
                    "oracle_status": "enumerated"
                    if job["depth"] <= 4
                    else "not_claimed_depth_above_four",
                    "nodes_expanded": nodes,
                    "admissibility_checks": checks,
                    "catalog_version": request["catalog_version"],
                    "retired": request["retired"],
                    "cache_hit": cached is not None,
                    "cache_entries": len(cache.entries),
                    "invalidations_cumulative": cache.invalidations,
                    "messages": messages,
                    "flat_compilation_equal": flat_equal,
                    "compilation_s": compilation_s,
                    "wall_time_s": time.perf_counter() - query_start,
                    "target_hash": request["target_hash"],
                    "structure_hash": registry.snapshot_hash,
                }
            )
            if request["request"] == 0:
                _save(output / f"{variant}.geometry.json", canonical_value(registry))
        elapsed = time.perf_counter() - started
        failures = sum(row["status"] != "solved" for row in records)
        invalid = sum(row["status"] == "invalid" for row in records)
        row = {
            "run_id": f"{job['job_id']}:{variant}",
            "problem_id": "P4",
            "independent_unit_id": job["independent_unit_id"],
            "variant_id": variant,
            "control_id": "flat_cache",
            "scenario_id": job["scenario_id"],
            "seed": job["seed"],
            "quality_primary": (len(records) - failures) / len(records),
            "quality_secondary": float(
                np.mean([r["program_cost"] for r in records if r["program_cost"] is not None])
            )
            if failures < len(records)
            else None,
            "wall_time_s": elapsed,
            "peak_rss_bytes": None,
            "shots_total": 0,
            "attempts_total": len(records),
            "failures_total": failures,
            "validity_status": "invalid" if invalid else "pass",
            "messages_total": sum(len(r["messages"]) for r in records),
            "bytes_logical": sum(m["bytes_logical"] for r in records for m in r["messages"]),
            "cache_hit_rate": cache.hits / max(1, cache.hits + cache.misses),
            "nodes_expanded": sum(r["nodes_expanded"] for r in records),
            "admissibility_checks": sum(r["admissibility_checks"] for r in records),
            "invalidations": cache.invalidations,
            "compilation_s": sum(r["compilation_s"] for r in records),
            "raw_artifact": f"{variant}.queries.json",
            "library": job["library"],
            "measurement": "serial logical mediation; identical unit-cost search; shared-job RSS",
        }
        _save(output / row["raw_artifact"], records)
        variants.append(row)
    result = _finish_job(job, variants, "h_regional", output, order)
    result["oracle_wall_time_s"] = oracle_seconds
    result["organization_limit"] = (
        "Geometry changes authorized routing/organization, not search order or semantic capacity. "
        "Certified spheres and host worlds constrain actual serialized classical service calls; "
        "this does not claim geometric pruning, unknown-state transport, or quantum acceleration."
    )
    return result


def _finish_job(job: dict, variants: list[dict], main: str, output: Path, order: list[str]) -> dict:
    main_row = next(row for row in variants if row["variant_id"] == main)
    result = {
        **main_row,
        "job_id": job["job_id"],
        "variant_rows": variants,
        "variant_order": order,
        "config": job,
    }
    _save(output / "variant_rows.json", variants)
    return result


def run_job(job: dict, output_dir: Path) -> dict:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    _save(output / "config.json", job)
    if job["problem_id"] == "P3":
        result = _p3(job, output)
    elif job["problem_id"] == "P4":
        result = _p4(job, output)
    else:
        raise ValueError(f"Unsupported systems problem: {job['problem_id']}")
    result["config_hash"] = hashlib.sha256(canonical_bytes(job)).hexdigest()
    _save(output / "result.json", result)
    return result
