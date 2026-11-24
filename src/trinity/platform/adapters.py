"""Explicit domain registry. Native contracts and validators remain authoritative."""

import asyncio
from dataclasses import asdict, dataclass, is_dataclass, replace
from typing import Protocol

import numpy as np

from trinity.qcd.audit import digest, json_value

from .config import resolve


def plain(value):
    if is_dataclass(value):
        return plain(asdict(value))
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    return json_value(value)


class DomainAdapter(Protocol):
    def execute(self, config: dict, seed: int) -> dict: ...


def symbolic(config, seed):
    from trinity.p6.campaign import default_config
    from trinity.p6.episode import execute_episode
    from trinity.p6.generators import generate
    from trinity.p6.oracle import solve, verify_witness
    from trinity.p6.policies import Planner
    from trinity.p6.simulator import Runtime

    from .scoring import ScoringService
    from .topology import SpatialTopology

    case = config["case"]
    scenario = generate("pilot", case["family"], seed, case["scale"], case["layout"])
    oracle = solve(scenario)
    if oracle.status == "solvable" and not verify_witness(scenario, oracle):
        raise ValueError("independent oracle certificate failed")
    kind = "qcd" if config["qcd"] == "predictor" else config["model"]["kind"]
    if config["qcd"] == "off" and kind == "qcd":
        kind = "heuristic"
    parameters = config["model"]["parameters"] if kind in ("qcd", "mlp") else []
    models = {kind: parameters, "control": kind}
    with ScoringService(
        kind,
        parameters,
        dependencies=config["dependencies"],
        policy=config["policy"],
        geometry=config["geometry"],
        executor=config["model"]["executor"],
    ) as scoring:
        topology = SpatialTopology(config["geometry"], scenario.origin, scenario.destination)
        runtime = Runtime(scenario, topology=topology)
        planner = Planner(
            "T-FULL",
            models,
            scoring=scoring,
            topology=topology,
            coordination=config["coordination"],
        )
        episode_config = default_config()
        episode_config["episode_timeout_s"] = config["resources"]["job_timeout_s"]
        row, events = execute_episode(
            scenario, "T-FULL", models, episode_config, "equal", runtime=runtime, planner=planner
        )
        metrics = scoring.accounting()
    return {
        "passed": row["incident"] is None,
        "logical": {
            "events": events,
            "state": asdict(runtime.state),
            "expansions": planner.expansions,
        },
        "metrics": {
            **row,
            **metrics,
            "topology_compile_s": topology.compile_seconds,
            "topology_hash": topology.snapshot.sha256,
        },
        "evidence": {"scenario": scenario.to_dict(), "oracle": asdict(oracle)},
        "oracle_status": oracle.status,
    }


def sid(config, seed):
    from trinity.sid import SidEngine
    from trinity.sid.cases import energy_case, energy_reference
    from trinity.sid.routes import Routes

    from .topology import (
        LogicalResponsibilities,
        compile_birth_template,
        compile_structure,
        declared_registry,
        declared_routes,
    )
    from .work import FullWorkProvider

    async def execute():
        case = energy_case(create_h=config["growth"] == "regional")
        registry = case.registry
        snapshot = compile_structure(registry)
        if config["geometry"] == "compiled":
            templates = tuple(
                compile_birth_template(
                    registry,
                    b.world_id,
                    b.parents,
                    b.executor_id,
                    b.authority_id,
                    "sid:" + b.operation_id,
                    b.candidate,
                )
                for b in case.bindings
                if b.candidate is not None
            )
            bindings = tuple(replace(b, candidate=None) for b in case.bindings)
            registry = declared_registry(snapshot)
            routes = declared_routes(registry, snapshot, templates=templates)
        else:
            routes = Routes(registry)
            bindings = case.bindings
        engine = (
            SidEngine(
                registry,
                routes=routes,
                selection_policy=config["policy"],
                capacity=1,
                responsibility_provider=LogicalResponsibilities(),
            )
            if config["dependencies"] == "sid"
            else None
        )
        full = FullWorkProvider(policy=config["policy"])
        logical, refs, executions, reuses = [], {}, 0, 0
        try:
            for values in (
                (2.0, 3.0, 4.0, 10.0, 0.0),
                (2.0, 3.0, 4.0, 10.0, 0.0),
                (2.0, 4.0, 4.0, 10.0, 0.0),
            ):
                sources = dict(zip(case.keys[:5], values, strict=True))
                if engine:
                    for key, value in sources.items():
                        if key not in refs or engine.store.get(refs[key]).value != value:
                            refs[key] = engine.store.source(
                                case.compiled, key, value, authorizer_id="P"
                            )
                    epoch = engine.open_epoch(
                        case.compiled,
                        tuple(refs[k] for k in case.compiled.sources),
                        outputs=case.keys[5:],
                        bindings=bindings,
                    )
                    result = await engine.wait(epoch)
                    if result.state != "COMPLETED":
                        raise ValueError(result.reason)
                    outputs = tuple(r.value for r in result.records)
                    executions += result.executions
                    reuses += result.reuses
                else:
                    outputs = await full.execute(
                        case.compiled, sources, bindings, case.keys[5:], routes=routes
                    )
                if outputs != energy_reference(*values[:4]):
                    raise ValueError("independent dimensional energy reference mismatch")
                logical.append(outputs)
        finally:
            if engine:
                await engine.close()
        return {
            "passed": True,
            "logical": logical,
            "metrics": {"executions": executions if engine else full.executions, "reuses": reuses},
            "evidence": {"topology": plain(snapshot), "plan": plain(case.compiled.plan)},
        }

    return asyncio.run(execute())


def arithmetic(config, seed):
    from trinity.engine import TrinityEngine
    from trinity.integrated_cases import arithmetic_flow, cooperative_fixture, independent_oracle

    async def execute():
        spec = arithmetic_flow(16, task_id="unified-arithmetic")
        async with TrinityEngine(cooperative_fixture()) as engine:
            engine.submit(spec)
            result = await engine.wait(spec.id)
            if (
                result.status != "completed"
                or result.value != independent_oracle(spec)[spec.output_id]
            ):
                raise ValueError("arithmetic reference mismatch")
            return {
                "passed": True,
                "logical": plain(result),
                "metrics": {"messages": len(engine.events)},
                "evidence": {"contract": plain(spec)},
            }

    return asyncio.run(execute())


def poisson(config, seed):
    from scipy.sparse import diags, eye, kron

    from trinity.poisson_scaling import stencil
    from trinity.regional_autonomy import AutonomousRegionalSolver, FlatControl
    from trinity.world_solver import SolveBudget

    case = config["case"]
    n = case["n"]
    line = diags((-np.ones(n - 1), 2 * np.ones(n), -np.ones(n - 1)), (-1, 0, 1), format="csr")
    matrix = (
        kron(kron(eye(n), eye(n)), line)
        + kron(kron(eye(n), line), eye(n))
        + kron(kron(line, eye(n)), eye(n))
    ).tocsr() * (n + 1) ** 2
    points = (np.indices((n, n, n)) + 1) / (n + 1)
    reference = np.prod(np.sin(np.pi * points), axis=0).ravel()
    rhs = matrix @ reference
    cls = AutonomousRegionalSolver if config["coordination"] == "regional" else FlatControl
    solver = cls(
        matrix,
        rhs,
        n,
        method=case["method"],
        policy=case["policy"],
        budget=SolveBudget(seconds=config["resources"]["job_timeout_s"]),
    )
    try:
        value, row = solver.solve()
        residual = float(np.linalg.norm(stencil(value, n) - rhs) / np.linalg.norm(rhs))
        error = float(np.linalg.norm(value - reference) / np.linalg.norm(reference))
        if residual > 1e-10 or error > 1e-8:
            raise ValueError("independent Poisson stencil/error validation failed")
        return {
            "passed": True,
            "logical": {
                "solution": value.tolist(),
                "activations": row["activations"],
                "work": row["work"],
            },
            "metrics": {**row, "external_residual": residual, "external_error": error},
            "evidence": {"input_hash": digest([matrix.data, matrix.indices, matrix.indptr, rhs])},
        }
    finally:
        solver.bus.pending.clear()


def qcd(config, seed):
    from trinity.qcd.quantum import a1_operations, execute, fourier

    operations = a1_operations(np.pi / 4)
    weights, phases = np.array([0.25, 0.25, 0.5]), np.array([0.0, 0.2, -0.3])
    probabilities = execute(operations, weights, phases)
    # Independent branch sum in the same fixed three-label space.
    states = np.array([u @ np.array([1.0, 0.0]) for u in operations])
    amplitudes = np.sqrt(weights) * np.exp(1j * phases)
    reference = abs(fourier(3).conj().T @ (amplitudes[:, None] * states)) ** 2
    if not np.allclose(probabilities, reference, atol=1e-10, rtol=0):
        raise ValueError("QCD independent branch-sum mismatch")
    return {
        "passed": True,
        "logical": probabilities.tolist(),
        "metrics": {"labels": 3},
        "evidence": {"weights": weights.tolist(), "phases": phases.tolist()},
    }


def physical(config, seed):
    from trinity import evaluate, two_qubit_case

    result = evaluate(two_qubit_case(distance=1))
    errors = plain(result.errors)

    def values(item):
        if isinstance(item, dict):
            return [v for child in item.values() for v in values(child)]
        return [item]

    if max(values(errors)) > 1e-10:
        raise ValueError("physical consistency tolerance exceeded")
    return {
        "passed": True,
        "logical": plain(result),
        "metrics": {},
        "evidence": {"case": "two-qubit-distance-1", "scope": "historical-geometric-contract"},
    }


def r1(config, seed):
    from trinity.protocol_recursion import run_recursion_r1_protocol

    report = run_recursion_r1_protocol()
    return {
        "passed": report["passed"],
        "logical": report,
        "metrics": {},
        "evidence": {"scope": "G0-to-G1-only"},
    }


@dataclass(frozen=True)
class NativeAdapter:
    id: str
    handler: object
    version: int = 1

    def execute(self, config, seed):
        return self.handler(config, seed)


REGISTRY = {
    name: NativeAdapter(name, handler)
    for name, handler in {
        "arithmetic": arithmetic,
        "sid": sid,
        "poisson": poisson,
        "qcd": qcd,
        "symbolic": symbolic,
        "physical": physical,
        "r1": r1,
    }.items()
}


def execute(config, seed):
    config = resolve(config)
    result = plain(REGISTRY[config["domain"]].execute(config, seed))
    result["domain"] = config["domain"]
    # Timing, UUID and CRC dispatch order are deliberately excluded from identity.
    result["logical_hash"] = digest(result["logical"])
    return result
