"""Time-indexed MILP controls; certificates and incumbents are distinguished."""

import warnings
from time import perf_counter

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


def exact_admission(observation, graph):
    """Exact *one-instant* packing under public information, not a global optimum."""
    from .contracts import Proposal
    from .routing import shortest_path

    tasks = [t for t in observation.ready if t["permitted"]]
    if len(tasks) > 12:
        raise ValueError("exact admission node bound")
    best = (-1.0, ())
    chosen = []

    def visit(index, available, processors, selection, value):
        nonlocal best, chosen
        key = tuple((t["id"], pid) for t, pid, _ in selection)
        if value > best[0] or (value == best[0] and key < best[1]):
            best = (value, key)
            chosen = list(selection)
        if index == len(tasks):
            return
        visit(index + 1, available, processors, selection, value)
        task = tasks[index]
        if any(d > a for d, a in zip(task["demand"], available, strict=True)):
            return
        for pid, region, up in processors:
            path, cost, _ = shortest_path(graph, task["region"], region)
            if not up or cost is None:
                continue
            visit(
                index + 1,
                tuple(a - d for a, d in zip(available, task["demand"], strict=True)),
                [p for p in processors if p[0] != pid],
                selection + [(task, pid, path)],
                value + task["value"],
            )

    visit(0, observation.resources, list(observation.processors), [], 0.0)
    if not chosen:
        return Proposal("defer", revision=observation.revision)
    task, pid, path = chosen[0]
    return Proposal("dispatch", task["id"], pid, observation.revision, path)


def solve_schedule(
    tasks,
    capacities,
    processors,
    *,
    maximize=False,
    timeout=60.0,
    horizon=None,
    incompatibilities=(),
):
    started = perf_counter()
    n = len(tasks)
    if maximize and any(t.deps for t in tasks):
        raise ValueError("optional-request MILP requires independent task contracts")
    horizon = horizon or max(t.release for t in tasks) + sum(t.duration for t in tasks)
    if n * horizon > 250000:
        return {"status": "UNSUPPORTED", "reason": "MILP variable budget", "optimal": False}
    earliest = {}
    latest = {}
    if not maximize:
        # A feasible list schedule supplies an upper bound, never an alleged optimum.
        todo = {t.id: t for t in tasks}
        durations = {t.id: t.duration for t in tasks}
        finished, running, order = {}, [], []
        clock = 0
        while todo or running:
            if perf_counter() - started >= timeout:
                return {
                    "status": "TIMEOUT",
                    "optimal": False,
                    "reason": "oracle upper-bound construction deadline",
                }
            for end, task in list(running):
                if end <= clock:
                    finished[task.id] = end
                    running.remove((end, task))
            available = [c - sum(t.demand[k] for _, t in running) for k, c in enumerate(capacities)]
            for key, task in sorted(list(todo.items())):
                if (
                    task.permitted
                    and len(running) < processors
                    and task.release <= clock
                    and all(p in finished for p in task.deps)
                    and all(d <= a for d, a in zip(task.demand, available, strict=True))
                    and not any(
                        {task.id, t.id} == {a, b} for _, t in running for a, b in incompatibilities
                    )
                ):
                    running.append((clock + task.duration, task))
                    available = [a - d for a, d in zip(available, task.demand, strict=True)]
                    order.append(task)
                    del todo[key]
            future = [e for e, _ in running] + [
                t.release for t in todo.values() if t.release > clock
            ]
            if not future:
                break
            clock = min(future)
        if not todo and len(finished) == n:
            horizon = min(horizon, max(finished.values()))
            for task in order:
                earliest[task.id] = max(
                    task.release,
                    max(
                        (earliest[p] + durations[p] for p in task.deps),
                        default=0,
                    ),
                )
            children = {t.id: [] for t in tasks}
            for task in tasks:
                for parent in task.deps:
                    children[parent].append(task.id)
            for task in reversed(order):
                latest[task.id] = (
                    min((latest[c] for c in children[task.id]), default=horizon)
                    - durations[task.id]
                )
    # Avoid constructing an unbounded reference model; report capability explicitly.
    if n * horizon > 250000:
        return {"status": "UNSUPPORTED", "reason": "MILP variable budget", "optimal": False}
    slots = [
        (i, t)
        for i, task in enumerate(tasks)
        for t in range(
            earliest.get(task.id, task.release), latest.get(task.id, horizon - task.duration) + 1
        )
        if task.permitted
    ]
    if not slots:
        return {"status": "INFEASIBLE", "optimal": False}
    by_task = {i: [] for i in range(n)}
    for j, (i, t) in enumerate(slots):
        by_task[i].append((j, t))
    size = len(slots) + 1
    z = size - 1
    objective = np.zeros(size)
    if maximize:
        for j, (i, t) in enumerate(slots):
            objective[j] = -tasks[i].value + max(
                0, t + tasks[i].duration - tasks[i].deadline
            ) / max(1, horizon)
    else:
        objective[z] = 1
    rows = []
    columns = []
    data = []
    lower = []
    upper = []

    def constraint(entries, lo, hi):
        row = len(lower)
        for col, value in entries:
            rows.append(row)
            columns.append(col)
            data.append(value)
        lower.append(lo)
        upper.append(hi)

    ids = {t.id: i for i, t in enumerate(tasks)}
    for i, task in enumerate(tasks):
        constraint(((j, 1) for j, _ in by_task[i]), 0 if maximize else 1, 1)
        if not maximize:
            constraint([(j, t + task.duration) for j, t in by_task[i]] + [(z, -1)], -np.inf, 0)
        for parent in task.deps:
            p = ids[parent]
            constraint(
                [(j, t) for j, t in by_task[i]] + [(j, -t) for j, t in by_task[p]],
                tasks[p].duration,
                np.inf,
            )
    for tick in range(horizon):
        if perf_counter() - started >= timeout:
            return {
                "status": "TIMEOUT",
                "optimal": False,
                "reason": "oracle model construction deadline",
            }
        active = [(j, i) for j, (i, t) in enumerate(slots) if t <= tick < t + tasks[i].duration]
        constraint(((j, 1) for j, _ in active), -np.inf, processors)
        for a, b in incompatibilities:
            constraint(((j, 1) for j, i in active if tasks[i].id in (a, b)), -np.inf, 1)
        for resource, capacity in enumerate(capacities):
            entries = [
                (j, tasks[i].demand[resource]) for j, i in active if tasks[i].demand[resource]
            ]
            if entries:
                constraint(entries, -np.inf, capacity)
    matrix = coo_matrix((data, (rows, columns)), shape=(len(lower), size)).tocsc()
    bound = np.ones(size)
    bound[z] = horizon
    options = {
        "time_limit": max(0.001, float(timeout) - (perf_counter() - started)),
        "mip_rel_gap": 0.0,
        "threads": 1,
        "parallel": False,
        "random_seed": 0,
    }
    # SciPy forwards these documented HiGHS options verbatim to the locked backend.
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message="Unrecognized options detected:.*", category=RuntimeWarning
        )
        result = milp(
            objective,
            integrality=np.r_[np.ones(z), 0],
            bounds=Bounds(np.zeros(size), bound),
            constraints=LinearConstraint(matrix, np.array(lower), np.array(upper)),
            options=options,
        )
    schedule = {
        tasks[i].id: t
        for j, (i, t) in enumerate(slots)
        if result.x is not None and result.x[j] > 0.5
    }
    return {
        "status": int(result.status),
        "optimal": result.status == 0,
        "objective": float(result.fun) if result.fun is not None else None,
        "bound": float(result.mip_dual_bound)
        if getattr(result, "mip_dual_bound", None) is not None
        else None,
        "gap": float(result.mip_gap) if getattr(result, "mip_gap", None) is not None else None,
        "schedule": schedule,
        "variables": size,
        "message": result.message,
        "solver_options": options,
    }
