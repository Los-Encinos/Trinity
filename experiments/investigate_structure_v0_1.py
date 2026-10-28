"""Small reproducible mathematical probes; not a performance or learning benchmark.

Run from the repository root:
    uv run --locked python experiments/investigate_structure_v0_1.py
"""

from __future__ import annotations

import hashlib
import json
import platform
from itertools import combinations
from math import pi, sqrt
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import minimize

from trinity import evaluate, three_qubit_case, two_qubit_case
from trinity.seed import audit_seed

ROOT = Path(__file__).resolve().parents[1]


def inscribed_probe(centers, radii, expected):
    """SLSQP check against known analytic cases, not a certified SOCP solver."""
    centers = np.asarray(centers, dtype=float)
    radii = np.asarray(radii, dtype=float)
    start = np.r_[centers.mean(axis=0), 0.0]
    result = minimize(
        lambda z: -z[3],
        start,
        method="SLSQP",
        constraints={
            "type": "ineq",
            "fun": lambda z: radii - np.linalg.norm(centers - z[:3], axis=1) - z[3],
        },
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    # Allow negative slack here to detect an empty common intersection.
    slack = float(np.min(radii - np.linalg.norm(centers - result.x[:3], axis=1)))
    return {
        "solver_success": bool(result.success),
        "center": result.x[:3].tolist(),
        "radius_variable": float(result.x[3]),
        "measured_slack": slack,
        "analytic_optimum": expected,
        "analytic_error": abs(slack - expected),
        "constraint_violation": float(max(0.0, result.x[3] - slack)),
    }


def geometry_probes():
    seed = audit_seed()
    a = 1.66
    tetra = (
        a
        / (2 * sqrt(2))
        * np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=float)
    )
    triple_expected = 1 - a / sqrt(3)
    triples = [
        inscribed_probe(tetra[list(t)], np.ones(3), triple_expected)
        for t in combinations(range(4), 3)
    ]
    whole = inscribed_probe(tetra, np.ones(4), 1 - a * sqrt(6) / 4)
    unequal = inscribed_probe([[0, 0, 0], [0.8, 0, 0]], [2, 0.1], 0.1)
    midpoint_slack = min(2 - 0.4, 0.1 - 0.4)
    # Four primary modules and four regional daughters: an admissible 8-cycle.
    centers = {"A": (-0.5, 0.5, 0), "B": (0.5, 0.5, 0), "D": (0.5, -0.5, 0), "C": (-0.5, -0.5, 0)}
    edges = [("A", "B"), ("B", "D"), ("D", "C"), ("C", "A")]
    margins = []
    for u, v in edges:
        midpoint = (np.array(centers[u]) + centers[v]) / 2
        for parent in (u, v):
            margins.append(1 - np.linalg.norm(midpoint - centers[parent]) - 0.25)
    return {
        "seed": {
            k: seed[k]
            for k in (
                "instances",
                "distinct_balls",
                "multiplicities",
                "center_extent_over_r",
                "ball_extent_over_r",
            )
        },
        "tetrahedron_side": a,
        "all_triples_positive_slack": min(t["measured_slack"] for t in triples),
        "tetrahedron_no_common_point": whole,
        "triple_solver_checks": triples,
        "unequal_contained_balls": unequal,
        "unequal_analytic_witness": {
            "center": [0.8, 0, 0],
            "maximum_inscribed_radius": 0.1,
            "daughter_radius_at_eta_half": 0.05,
            "minimum_daughter_margin": 0.05,
            "interpretation": "Analytic containment; numerical optimizer failure is retained above",
        },
        "unequal_arithmetic_midpoint_slack": midpoint_slack,
        "incidence_cycle_minimum_daughter_margin": float(min(margins)),
        "incidence_cycle_primary_envelope_required": 1 + sqrt(0.5),
    }


def field_probes():
    # Columns allocate each task exactly once across regional cells.
    mapping = np.array([[1, 0.5, 0], [0, 0.5, 1]], dtype=float)
    scores = np.array([2, 4, 3], dtype=float)
    field = mapping @ scores
    # Responsibility of three overlapping reporting regions at two cells.
    responsibility = np.array([[0.6, 0], [0.4, 0.25], [0, 0.75]])
    masses = responsibility @ field
    context = mapping.T @ field
    graph_context = (mapping.T @ mapping) @ scores
    return {
        "mapping": mapping.tolist(),
        "scores": scores.tolist(),
        "field": field.tolist(),
        "regional_masses": masses.tolist(),
        "task_mass": float(scores.sum()),
        "field_mass": float(field.sum()),
        "regional_mass": float(masses.sum()),
        "geometric_context": context.tolist(),
        "compiled_graph_context": graph_context.tolist(),
        "context_equivalence_error": float(np.max(np.abs(context - graph_context))),
        "coarse_field_loss_of_information": {
            "task_vector_1": [1, 0, 1],
            "task_vector_2": [0, 2, 0],
            "same_field": (mapping @ np.array([1, 0, 1])).tolist(),
        },
    }


def walk_probes():
    # The daughters mediate A-B, B-D, D-C and C-A; no peer shortcut.
    links = [
        ("A", "HAB"),
        ("HAB", "B"),
        ("B", "HBD"),
        ("HBD", "D"),
        ("D", "HCD"),
        ("HCD", "C"),
        ("C", "HAC"),
        ("HAC", "A"),
    ]
    darts = [(u, v) for u, v in links] + [(v, u) for u, v in links]
    n = len(darts)
    index = {d: i for i, d in enumerate(darts)}
    local = {}
    for i, (u, _) in enumerate(darts):
        local.setdefault(u, []).append(i)
    # Fix the basis of the two interference ports explicitly.
    local["A"] = [index["A", "HAB"], index["A", "HAC"]]
    local["D"] = [index["D", "HBD"], index["D", "HCD"]]
    hadamard = np.array([[1, 1], [1, -1]]) / sqrt(2)
    swap = np.array([[0, 1], [1, 0]])
    coin = np.zeros((n, n), dtype=complex)
    readout = np.eye(n, dtype=complex)
    readout[np.ix_(local["D"], local["D"])] = hadamard
    for u, ids in local.items():
        coin[np.ix_(ids, ids)] = hadamard if u in ("A", "D") else swap
    shift = np.zeros((n, n), dtype=complex)
    for j, (u, v) in enumerate(darts):
        shift[index[v, u], j] = 1
    unitary = shift @ coin
    cases = []
    for phase in (0.0, pi / 2, pi):
        state = np.zeros(n, dtype=complex)
        state[local["A"][0]] = 1
        norm_errors = []
        for t in range(4):
            if t == 1:
                state[local["HAC"]] *= np.exp(1j * phase)
            state = unitary @ state
            norm_errors.append(abs(float(np.vdot(state, state).real) - 1))
        arrival = float(np.sum(np.abs(state[local["D"]]) ** 2))
        state = readout @ state
        probability = np.abs(state[local["D"]]) ** 2
        cases.append(
            {
                "phase": phase,
                "arrival_probability_D": arrival,
                "readout_probabilities": probability.tolist(),
                "analytic_probability_port_0": float(np.cos(phase / 2) ** 2),
                "analytic_error": abs(float(probability[0]) - np.cos(phase / 2) ** 2),
                "max_norm_error": max(norm_errors),
            }
        )
    # Orthogonal path tags prevent cross terms after tracing the tags out.
    tagged = np.zeros((n, 2), dtype=complex)
    tagged[local["D"][0], 0] = 1 / sqrt(2)
    tagged[local["D"][1], 1] = 1 / sqrt(2)
    tagged = readout @ tagged
    tagged_probabilities = np.sum(np.abs(tagged[local["D"]]) ** 2, axis=1)
    return {
        "vertices": len(local),
        "undirected_edges": len(links),
        "dimension": n,
        "shift_involution_error": float(np.linalg.norm(shift @ shift - np.eye(n))),
        "unitarity_error": float(np.linalg.norm(unitary.conj().T @ unitary - np.eye(n))),
        "cases": cases,
        "orthogonal_path_tag_readout": tagged_probabilities.tolist(),
        "interpretation": "Finite complex linear algebra; no learning/hardware advantage tested",
    }


def main():
    inputs = list((ROOT / "references").iterdir()) + [
        ROOT / "src/trinity/seed.py",
        ROOT / "src/trinity/sid/engine.py",
        ROOT / "src/trinity/sid/planner.py",
        ROOT / "src/trinity/sid/compiler.py",
        ROOT / "src/trinity/sid/routes.py",
        ROOT / "src/trinity/structure.py",
        ROOT / "src/trinity/recursion.py",
        ROOT / "src/trinity/operations.py",
        ROOT / "docs/RESEARCH_ROADMAP.md",
        ROOT / "docs/Trinity_Protocolo_SID_v0_1.md",
        ROOT / "docs/Trinity_Resultado_Escalabilidad_v0_4.md",
        ROOT / "docs/Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md",
        ROOT / "docs/Trinity_Investigacion_Estructura_Optima_v0_1.md",
        ROOT / "results/sid_v0_1_behavior_run03/manifest.json",
        ROOT / "results/sid_v0_1_all_dev_run02/manifest.json",
        Path(__file__).resolve(),
    ]
    two = evaluate(two_qubit_case(distance=1))
    forward = evaluate(three_qubit_case(("A", "B")))
    reverse = evaluate(three_qubit_case(("B", "A")))
    result = {
        "scope": "Mathematical probes on current working tree, 2026-10-24; not a benchmark",
        "runtime": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
        "source_sha256": {
            p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(inputs)
            if p.is_file()
        },
        "geometry": geometry_probes(),
        "field": field_probes(),
        "walk": walk_probes(),
        "existing_quantum_model": {
            "two_qubit_entropy_at_d_over_r_1": two.entropies["q1"],
            "XXI_forward": forward.observables["XXI"],
            "XXI_reverse": reverse.observables["XXI"],
        },
    }
    out = ROOT / "artifacts/trinity_structure_research_v0_1.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out)
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "source_sha256"}, ensure_ascii=False, indent=2
        )
    )


if __name__ == "__main__":
    main()
