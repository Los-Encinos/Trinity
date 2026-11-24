"""Discrete-event adapters. Policy decisions never establish legality."""

import copy
from time import perf_counter

from .cache import ConventionalCache, SidCache
from .contracts import Proposal
from .domain import EventWorld, validate_trace
from .metrics import Measurements, base_metrics, measured_payload
from .optimization import exact_admission, solve_schedule
from .policies import Controller
from .routing import shortest_path


def validate_schedule(public, trace, *, require_all=False):
    """Independent interval/certificate checks, without the event gate or SID."""
    tasks = {t["id"]: t for t in public["tasks"]}
    intervals = []
    published = {}
    violations = []
    for row in trace:
        if row["kind"] == "dispatch":
            name = row["task"]
            t = tasks[name]
            start = row["tick"]
            end = row["end"]
            if not row["permitted"]:
                violations.append("permission")
            if end - start != t["duration"] or start < t["release"]:
                violations.append("interval")
            if any(p not in published or published[p] > start for p in t["deps"]):
                violations.append("precedence")
            # Failed/cancelled intervals are shortened using the observed event trace.
            for event in trace:
                if event["kind"] == "event" and start < event["tick"] < end:
                    e = event["event"]
                    if (e["kind"] == "fail" and e["target"] == row["processor"]) or (
                        e["kind"] == "cancel" and e["target"] == name
                    ):
                        end = event["tick"]
                        break
                if event["kind"] == "reset" and start <= event["tick"] < end:
                    end = event["tick"]
                    break
            intervals.append((start, end, row["processor"], tuple(row["demand"])))
        elif row["kind"] == "publish":
            published[row["record"]["task"]] = row["tick"]
        elif row["kind"] == "invalidate":
            for name in row["tasks"]:
                published.pop(name, None)
        elif row["kind"] == "reset":
            published = {k: v["tick"] for k, v in row["checkpoint"].items()}
        elif row["kind"] == "reuse":
            published[row["task"]] = row["tick"]
    endpoints = sorted({x for a, b, _, _ in intervals for x in (a, b)})
    for tick in endpoints:
        active = [r for r in intervals if r[0] <= tick < r[1]]
        if len({r[2] for r in active}) != len(active):
            violations.append("processor")
        for k, capacity in enumerate(public["capacities"]):
            if sum(r[3][k] for r in active) > capacity:
                violations.append("capacity")
    if require_all and set(published) != set(tasks):
        violations.append("omitted_tasks_or_deadlock")
    return {"pass": not violations, "violations": violations, "completed": len(published)}


def _cache_epoch(cache, world):
    cache.epoch(world.sources)
    for name in world.order:
        if name in world.results:
            task = world.tasks[name]
            value = cache.evaluate(
                name, task.deps, world.sources[task.source], world.versions[task.source]
            )
            if value != world.results[name]["value"]:
                raise ValueError("cache/domain mismatch")


def simulate(bundle, control, config, *, model=None, clean=False):
    m = Measurements()
    started = perf_counter()
    experiment = bundle.experiment_id
    with m.phase("setup"):
        public = copy.deepcopy(bundle.public)
        # P01 has no finite admission horizon; run until completion or a proven bound.
        if experiment == "TU-P01":
            public["horizon"] = max(t["release"] for t in public["tasks"]) + sum(
                t["duration"] for t in public["tasks"]
            )
        world = EventWorld(public, () if clean else bundle.events)

        def timed_model(x):
            with m.phase("inference"):
                return model(x)

        controller = Controller(control, model=timed_model if model is not None else None)
        sid = control.startswith("sid") or control in ("C1", "C2", "C3", "C4", "C5", "C6")
        tasks = tuple(world.tasks.values())
        cache = (
            SidCache(tasks, reuse=control != "sid_no_reuse")
            if sid
            else ConventionalCache("full" if control == "restart" else "dirty")
        )
        _cache_epoch(cache, world)
        source_state = dict(world.versions)
        synced = set(world.results)
        checkpoint = {}
        geometry = None
        if control in ("C5", "C6"):
            from .organization import SphericalResponsibilities

            geometry = SphericalResponsibilities({t.region for t in tasks}, world.levels)
    optimal = None
    scheduled = None
    if control == "milp":
        if world.events:
            return {
                "status": "UNSUPPORTED",
                "reason": "offline MILP is not an oracle for an observable dynamic world",
            }
        with m.phase("policy_optimizer"):
            optimal = solve_schedule(
                tasks,
                world.capacities,
                len(world.processors),
                maximize=experiment == "TU-P05",
                timeout=config["physical"]["oracle_timeout_s"],
                horizon=public["horizon"] if experiment == "TU-P05" else None,
                incompatibilities=public.get("incompatibilities", ()),
            )
        if not optimal.get("optimal"):
            return {
                "status": "UNSUPPORTED" if optimal["status"] == "UNSUPPORTED" else "TIMEOUT",
                "reason": "exact reference not certified",
                "solver": optimal,
            }
        scheduled = optimal["schedule"]
    try:
        for tick in range(world.horizon + 1):
            world.now = tick
            with m.phase("simulation"):
                world.complete()
                before_events = len(world.trace)
                world.apply_events()
                perturbed = any(
                    row["kind"] == "event" and row["event"]["kind"] in ("fail", "source")
                    for row in world.trace[before_events:]
                )
                if perturbed and control in ("restart", "checkpoint"):
                    with m.phase("checkpoint_restore"):
                        world.reset(checkpoint if control == "checkpoint" else None)
                if (
                    control == "checkpoint"
                    and tick % config["simulation"]["checkpoint_interval"] == 0
                ):
                    with m.phase("checkpoint_copy"):
                        checkpoint = copy.deepcopy(world.results)
                if world.versions != source_state or (
                    perturbed and control in ("restart", "checkpoint")
                ):
                    _cache_epoch(cache, world)
                    source_state = dict(world.versions)
                    synced = set(world.results)
                # Pure cache publication follows authoritative domain completion.
                for name in world.order:
                    if name in world.results and name not in synced:
                        task = world.tasks[name]
                        cache.evaluate(
                            name, task.deps, world.sources[task.source], world.versions[task.source]
                        )
                        synced.add(name)
            if control in ("C5", "C6") and tick == 0:
                with m.phase("geometry"):
                    for region in sorted({t.region for t in tasks}):
                        for _ in range(2, world.levels):
                            world.commit(
                                Proposal(
                                    "grow",
                                    processor=region,
                                    revision=world.revision,
                                    payload=("binary-v1",),
                                )
                            )
            for _ in range(len(world.processors)):
                observation = world.observe()
                if not any(up for _, _, up in observation.processors):
                    break
                with m.phase("policy"):
                    if control == "B2":
                        proposal = exact_admission(observation, world.graph)
                    elif scheduled is not None:
                        ready = [
                            t
                            for t in observation.ready
                            if scheduled.get(t["id"]) == tick and t["permitted"]
                        ]
                        proposal = Proposal("defer", revision=world.revision)
                        if ready:
                            for t in ready:
                                for pid, region, up in observation.processors:
                                    path, cost, _ = shortest_path(world.graph, t["region"], region)
                                    if up and cost is not None:
                                        proposal = Proposal(
                                            "dispatch", t["id"], pid, world.revision, path
                                        )
                                        break
                                if proposal.kind != "defer":
                                    break
                    else:
                        hierarchy = None
                        if geometry:
                            with m.phase("geometry"):
                                hierarchy = geometry.mapping(observation.catalog)
                        proposal = controller.propose(observation, world.graph, hierarchy=hierarchy)
                if proposal.kind == "defer":
                    break
                with m.phase("admission"):
                    world.commit(proposal)
            if experiment == "TU-P01" and len(world.results) == len(tasks):
                break
        with m.phase("validation"):
            replay = validate_trace(public, world.events, world.trace)
            independent = validate_schedule(public, world.trace, require_all=experiment == "TU-P01")
            correct = replay and independent["pass"]
    finally:
        if hasattr(cache, "close"):
            cache.close()
    completed = len(world.results)
    world.executed_work += sum(world.now - run["start"] for run in world.running.values())
    world.wasted = world.executed_work - sum(world.tasks[i].duration for i in world.results)
    required = set()
    for name in world.order:
        task = world.tasks[name]
        if (
            task.permitted
            and task.id not in world.cancelled
            and task.release <= world.horizon
            and set(task.deps) <= required
        ):
            required.add(name)
    success = required <= world.results.keys()
    last = max((r["tick"] for r in world.results.values()), default=0)
    for pending in world.pending_recovery:
        world.recovery.append(
            {
                "event_tick": pending["tick"],
                "duration": world.horizon - pending["tick"],
                "censored": True,
            }
        )
    recoveries = [r["duration"] for r in world.recovery if not r["censored"]]
    utility = sum(world.tasks[i].value for i in world.results)
    late = sum(max(0, r["tick"] - world.tasks[i].deadline) for i, r in world.results.items())
    objective = (
        utility
        - config["simulation"]["alpha"]
        * world.executed_work
        / max(1, sum(t.duration for t in tasks))
        - config["simulation"]["beta"] * world.communication / max(1, len(tasks))
        - config["simulation"]["delta"] * late / max(1, world.horizon)
    )
    if experiment == "TU-P05":
        objective = utility - late / max(1, world.horizon)
    if experiment == "TU-P06":
        objective = world.wasted
    m.counts = {
        "pure_evaluations": cache.evaluations,
        "pure_reuses": cache.hits,
        "proposals": controller.decisions,
        "route_expansions": controller.route_expansions,
        "candidates": controller.candidates,
        "valid_publications": sum(r["kind"] == "publish" for r in world.trace),
        "preventive_rejections": world.rejected,
        "qcd_predictions": controller.scored,
        "geometric_predicates": geometry.checks if geometry else 0,
    }
    messages = [
        row["proposal"]
        for row in world.trace
        if row["kind"] == "proposal"
        and row["reason"] is None
        and row["proposal"]["kind"] in ("dispatch", "recompute", "route")
        and len(row["proposal"]["payload"]) > 1
    ]
    m.counts["logical_messages"] = len(messages)
    m.counts["logical_bytes"] = sum((len(row["payload"]) - 1) * 64 for row in messages)
    seconds = perf_counter() - started - m.wall.get("oracle", 0.0)
    base_metrics(
        m,
        correct=correct,
        success=success,
        published=completed,
        violations=len(independent["violations"]),
        size=len(tasks),
        seconds=seconds,
    )
    m.put(
        "CAL-01",
        last if experiment == "TU-P01" else objective,
        "simulated ticks"
        if experiment == "TU-P01"
        else "simulated work"
        if experiment == "TU-P06"
        else "weighted utility",
    )
    m.put("EST-04", controller.candidates, "candidates")
    m.put(
        "EST-06",
        len(messages),
        "logical messages",
        method=(
            "one per committed nonlocal dispatch/route; 64-byte packet per hop in typed counters"
        ),
    )
    m.put(
        "EST-07",
        100 * cache.hits / max(1, cache.hits + cache.misses),
        "%",
        denominator=cache.hits + cache.misses,
    )
    if world.growth:
        m.put("EST-01", len(set(world.responsibilities.values())), "active responsibility leaves")
        m.put("EST-02", geometry.max_depth, "queried levels")
    if world.recovery:
        m.put(
            "ROB-04",
            100 * len(recoveries) / len(world.recovery),
            "%",
            denominator=len(world.recovery),
        )
    if optimal and optimal.get("optimal") and experiment == "TU-P01":
        m.put(
            "CAL-02",
            100 * (last - optimal["objective"]) / max(abs(optimal["objective"]), 1e-12),
            "%",
        )
    return {
        "success": success,
        "correct": correct,
        "metrics": m.finish(),
        "measurements": measured_payload(m),
        "logical": {
            "results": world.results,
            "wasted_work": world.wasted,
            "recovery": world.recovery,
            "orders": controller.orders,
            "qcd_orders": controller.qcd_orders,
            "responsibilities": world.responsibilities,
            "utility": objective,
        },
        "trace": world.trace,
        "solver": optimal,
        "validation": independent,
        "primary": {
            "makespan": last if success else None,
            "utility": objective,
            "wasted_work": world.wasted,
            "recovery_ticks": sum(recoveries) / len(recoveries) if recoveries else None,
            "policy_s": sum(m.latencies.get("policy", ()))
            + sum(m.latencies.get("policy_optimizer", ())),
            "recovery_censored": sum(r["censored"] for r in world.recovery),
            "last_completion_tick": last,
        },
        "dimensions": {
            "nodes": len(tasks),
            "processors": len(world.processors),
            "resources": len(world.capacities),
            "regions": len({t.region for t in tasks}),
            "events": len(world.events),
        },
        "objective_contract": {
            "definition": (
                "P01 Cmax; P05 completed value - tardiness/horizon; P06 wasted work; "
                "T07 value - alpha*executed_work/declared_work - beta*route_cost/tasks "
                "- delta*tardiness/horizon"
            ),
            "weights": {k: config["simulation"][k] for k in ("alpha", "beta", "delta")},
            "executed_work": world.executed_work,
            "normalizations": {
                "declared_work": sum(t.duration for t in tasks),
                "tasks": len(tasks),
                "horizon": world.horizon,
            },
            "recovery_mean": (
                "conditional on observed recovery; right-censored records retained individually"
            ),
        },
        "mechanisms": {
            "sid": sid,
            "crc": control in ("sid_crc", "C2", "C4", "C5", "C6"),
            "qcd": controller.model is not None,
            "recursion": bool(world.growth),
            "crc_orders": controller.orders,
            "incremental_effect": "pure cache; physical admission/publication remains in domain",
        },
    }
