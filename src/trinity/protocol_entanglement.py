"""Versioned deterministic entanglement protocol and gated symmetric sweep.

Parameters are protocol choices; numerical agreement does not establish a physical
geometric mechanism. Analytical classifications and numerical resolution are separate.
"""

import traceback
from dataclasses import asdict, replace

import numpy as np
import qutip
from scipy.linalg import expm

from ._entanglement_reference import (
    FORMULAS,
    analytic_reference,
    comparison_reference,
    reference_fraction,
)
from ._validation import ATOL, ENTROPY_ATOL, RTOL
from ._verification import _Checks, json_value
from .cases import three_qubit_entanglement_case, three_qubit_protocol_case
from .entanglement import diagnose_three_qubit_state
from .evaluation import evaluate
from .geometry import Geometry, Sphere, intersect_pair
from .operations import commutator

PROTOCOL_ID = "trinity-3q-entanglement-v0.1"
SYMMETRIC_POINTS = tuple(k / 10 for k in range(11, 20))
ORDERS = (("A", "B"), ("B", "A"))


def _configuration(case):
    return {
        "geometry": asdict(case.geometry),
        "register": case.geometry.ids,
        "terms": [asdict(t) for t in case.terms],
        "schedule": case.schedule,
        "initial_state": case.initial_state,
        "observables": dict(case.observables),
        "activation": "explicit selection of circular pairs 12,23; 13 separated",
    }


def _qutip_operators(kind):
    first = qutip.sigmaz() if kind == "commuting" else qutip.sigmax()
    p = qutip.tensor(first, first, qutip.qeye(2))
    q = qutip.tensor(qutip.qeye(2), qutip.sigmaz(), qutip.sigmaz())
    return p, q


def _check_geometry(checks, label, case, x, y, scale):
    descriptions = {}
    selected = sorted(sorted(t.support) for t in case.terms)
    checks.equal(f"{label}/selection", selected, [["q1", "q2"], ["q2", "q3"]])
    checks.equal(f"{label}/units", case.geometry.length_unit, "L")
    for sphere in case.geometry.spheres:
        checks.close(f"{label}/radius/{sphere.id}", sphere.radius, scale)
    for pair, distance, active in (
        (("q1", "q2"), x, True),
        (("q2", "q3"), y, True),
        (("q1", "q3"), x + y, False),
    ):
        key = "".join(pair)
        descriptor = intersect_pair(case.geometry, pair)
        fraction = reference_fraction(distance) if active else 0
        descriptions[key] = asdict(descriptor)
        actual_active = sorted(pair) in selected and str(descriptor.relation) == "circular"
        descriptions[key]["active"] = actual_active
        checks.close(f"{label}/distance/{key}", descriptor.distance, scale * distance)
        checks.equal(
            f"{label}/relation/{key}",
            str(descriptor.relation),
            "circular" if active else "separate",
        )
        checks.equal(f"{label}/activation/{key}", actual_active, active)
        checks.close(f"{label}/fraction/{key}", descriptor.fraction, fraction)
        checks.close(
            f"{label}/volume/{key}", descriptor.volume, 4 * np.pi * scale**3 * fraction / 3
        )
    return descriptions


def _check_consistency(checks, label, result, diagnostic):
    checks.bound(f"{label}/unitarity/composition", result.errors.composition_unitarity, ATOL)
    for name, value in result.errors.operation_unitarity.items():
        checks.bound(f"{label}/unitarity/{name}", value, ATOL)
    for name in ("normalization", "purity"):
        checks.bound(f"{label}/{name}", diagnostic.errors[name], ATOL)
    for group in ("hermiticity", "trace", "q_imaginary"):
        for name, value in diagnostic.errors[group].items():
            checks.bound(f"{label}/{group}/{name}", value, ATOL)
    for name, value in diagnostic.errors["min_eigenvalue"].items():
        checks.bound(f"{label}/positivity/{name}", value, -ATOL, lower=True)


def _verify(checks, label, case, result, diagnostic, reference, alpha, beta, order, kind):
    checks.equal(f"{label}/register", result.register, ("q1", "q2", "q3"))
    checks.equal(f"{label}/schedule", result.schedule, tuple(order))
    checks.close(f"{label}/angle/A", result.angles["A"], alpha)
    checks.close(f"{label}/angle/B", result.angles["B"], beta)
    checks.close(f"{label}/analytic/state", result.final_state, reference["state"])
    checks.close(f"{label}/analytic/density", result.final_density, reference["density"])
    checks.close(f"{label}/probabilities", abs(result.final_state) ** 2, reference["probabilities"])
    for group in ("reduced_densities", "pair_densities", "spectra", "q_values", "negativities"):
        for name, expected in reference[group].items():
            checks.close(f"{label}/{group}/{name}", getattr(diagnostic, group)[name], expected)
    for name, expected in reference["entropies"].items():
        checks.close(
            f"{label}/entropy/{name}",
            diagnostic.entropies[name],
            expected,
            atol=ENTROPY_ATOL,
            rtol=0,
        )
        if name in result.entropies:
            checks.close(
                f"{label}/evaluation_entropy/{name}",
                result.entropies[name],
                expected,
                atol=ENTROPY_ATOL,
                rtol=0,
            )
    for name, expected in reference["observables"].items():
        checks.close(f"{label}/observable/{name}", result.observables[name], expected)
    for name, expected in reference["reduced_densities"].items():
        checks.close(f"{label}/evaluation_reduced/{name}", result.reduced_densities[name], expected)
    checks.close(f"{label}/three_tangle", diagnostic.three_tangle, reference["three_tangle"])
    expected_status = (
        "gme_resolved"
        if all(reference["spectra"][q].min() > ATOL for q in ("q1", "q2", "q3"))
        else "unresolved_near_biseparability"
    )
    checks.equal(f"{label}/numerical_gme_status", diagnostic.numerical_gme_status, expected_status)
    if reference["analytic_classification"] != "genuinely_tripartite":
        checks.close(
            f"{label}/factorization/12_3",
            result.final_density,
            np.kron(diagnostic.pair_densities["q1q2"], diagnostic.reduced_densities["q3"]),
        )
    if reference["analytic_classification"] == "fully_separable":
        r = diagnostic.reduced_densities
        checks.close(
            f"{label}/factorization/full",
            result.final_density,
            np.kron(np.kron(r["q1"], r["q2"]), r["q3"]),
        )
    p, q = _qutip_operators(kind)
    identity = np.eye(8)
    for name, generator, theta in (("A", p.full(), alpha), ("B", q.full(), beta)):
        checks.close(f"{label}/generator/{name}", result.generators[name], generator)
        checks.close(
            f"{label}/involution/{name}",
            result.generators[name] @ result.generators[name],
            identity,
        )
        checks.close(
            f"{label}/exponential/{name}",
            result.operators[name],
            np.cos(theta) * identity - 1j * np.sin(theta) * generator,
        )
    pc, qc = result.generators["A"], result.generators["B"]
    checks.close(
        f"{label}/generator_algebra", pc @ qc, qc @ pc if kind == "commuting" else -qc @ pc
    )
    checks.close(
        f"{label}/unitary_commutator",
        commutator(result.operators["A"], result.operators["B"]),
        -np.sin(alpha) * np.sin(beta) * commutator(pc, qc),
    )
    # Matched-angle evolution constructs its own matrices, without a geometric call.
    initial = np.zeros(8, dtype=np.complex128)
    initial[0] = 1 if kind == "zero" else 1 / np.sqrt(2)
    if kind != "zero":
        initial[1] = 1 / np.sqrt(2)
    checks.close(f"{label}/preparation", case.initial_state, initial)
    a, b = expm(-1j * alpha * p.full()), expm(-1j * beta * q.full())
    operator = b @ a if order == "AB" else a @ b
    checks.close(f"{label}/matched_angles/operator", result.total_operator, operator)
    checks.close(f"{label}/matched_angles/state", result.final_state, operator @ initial)
    third = (
        qutip.basis(2, 0)
        if kind == "zero"
        else (qutip.basis(2, 0) + qutip.basis(2, 1)) / np.sqrt(2)
    )
    initial_q = qutip.tensor(qutip.basis(2, 0), qutip.basis(2, 0), third)
    aq, bq = (-1j * alpha * p).expm(), (-1j * beta * q).expm()
    oracle = (bq * aq if order == "AB" else aq * bq) * initial_q
    checks.close(f"{label}/qutip/state", result.final_state, oracle.full().ravel())
    for name, indices in (
        ("q1", [0]),
        ("q2", [1]),
        ("q3", [2]),
        ("q1q2", [0, 1]),
        ("q1q3", [0, 2]),
        ("q2q3", [1, 2]),
    ):
        reduced = oracle.ptrace(indices)
        actual = (diagnostic.reduced_densities if len(indices) == 1 else diagnostic.pair_densities)[
            name
        ]
        checks.close(f"{label}/qutip/reduced/{name}", actual, reduced.full())
        if len(indices) == 2:
            eigenvalues = qutip.partial_transpose(reduced, [0, 1]).eigenenergies()
            checks.close(
                f"{label}/qutip/negativity/{name}",
                diagnostic.negativities[name],
                float(-eigenvalues[eigenvalues < 0].sum()),
            )
    _check_consistency(checks, label, result, diagnostic)


def _run_case(
    report, checks, label, case, *, x, y, alpha, beta, order, kind="plus", scale=1, original=None
):
    start = len(checks.items)
    record = {
        "configuration": _configuration(case),
        "parameters": {
            "x": x,
            "y": y,
            "scale": scale,
            "reference_alpha": alpha,
            "reference_beta": beta,
            "order": order,
            "kind": kind,
        },
        "completed": False,
        "passed": False,
    }
    report["runs"][label] = record
    try:
        record["reference"] = analytic_reference(alpha, beta, order, kind)
        record["pairs"] = _check_geometry(checks, label, case, x, y, scale)
        result = evaluate(case)
        record["result"] = asdict(result)
        diagnostic = diagnose_three_qubit_state(result.final_state)
        record["diagnostics"] = asdict(diagnostic)
        _verify(
            checks, label, case, result, diagnostic, record["reference"], alpha, beta, order, kind
        )
        if kind == "zero":
            previous = evaluate(three_qubit_protocol_case(tuple(order)))
            checks.close(
                f"{label}/previous_protocol/state", result.final_state, previous.final_state
            )
            for name in ("XXI", "YXZ"):
                checks.close(
                    f"{label}/previous_protocol/{name}",
                    result.observables[name],
                    previous.observables[name],
                )
        if original is not None:
            checks.close(f"{label}/invariant/state", result.final_state, original.final_state)
            checks.close(
                f"{label}/invariant/operator", result.total_operator, original.total_operator
            )
            for term in ("A", "B"):
                checks.close(
                    f"{label}/volume_scaling/{term}",
                    result.intersections[term].volume,
                    original.intersections[term].volume * scale**3,
                )
        record["completed"] = True
        record["passed"] = all(c["passed"] for c in checks.items[start:])
        return result
    except Exception as error:
        report["errors"].append(
            {
                "run": label,
                "type": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc(),
            }
        )
        return None


def _compare(report, checks, label, outcomes, alpha, beta, kind):
    if any(r is None for r in outcomes):
        return None
    ab, ba = outcomes
    actual = {
        "fidelity": float(abs(np.vdot(ab.final_state, ba.final_state)) ** 2),
        "delta_XXZ": ab.observables["XXZ"] - ba.observables["XXZ"],
        "density_distance_squared": float(np.linalg.norm(ab.final_density - ba.final_density) ** 2),
    }
    expected = comparison_reference(alpha, beta, kind)
    for key, value in expected.items():
        checks.close(f"{label}/comparison/{key}", actual[key], value)
    checks.close(
        f"{label}/comparison/density_distance",
        actual["density_distance_squared"],
        2 * (1 - actual["fidelity"]),
    )
    checks.close(
        f"{label}/comparison/probabilities", abs(ab.final_state) ** 2, abs(ba.final_state) ** 2
    )
    if kind == "commuting" or alpha == 0 or beta == 0:
        checks.close(f"{label}/comparison/equal_states", ab.final_state, ba.final_state)
        checks.close(f"{label}/comparison/equal_operators", ab.total_operator, ba.total_operator)
    comparison = {"actual": actual, "reference": expected}
    report["comparisons"][label] = comparison
    return comparison


def _run_pair(
    report, checks, label, case, *, x, y, alpha, beta, kind="plus", scale=1, originals=None
):
    outcomes = [
        _run_case(
            report,
            checks,
            f"{label}/{''.join(order)}",
            replace(case, schedule=order),
            x=x,
            y=y,
            alpha=alpha,
            beta=beta,
            order="".join(order),
            kind=kind,
            scale=scale,
            original=None if originals is None else originals[i],
        )
        for i, order in enumerate(ORDERS)
    ]
    _compare(report, checks, label, outcomes, alpha, beta, kind)
    return outcomes


def _transforms(report, checks, label, case, x, y, alpha, beta, originals):
    phi = np.pi / 3
    rotation = np.array([[np.cos(phi), -np.sin(phi), 0], [np.sin(phi), np.cos(phi), 0], [0, 0, 1]])
    for name, matrix, shift, scale in (
        ("translation", np.eye(3), np.array([2, -1, 3]), 1),
        ("rotation", rotation, np.zeros(3), 1),
        ("scale", 2 * np.eye(3), np.zeros(3), 2),
    ):
        geometry = Geometry(
            tuple(
                Sphere(s.id, matrix @ np.array(s.center) + shift, scale * s.radius)
                for s in case.geometry.spheres
            ),
            length_unit="L",
        )
        _run_pair(
            report,
            checks,
            f"{label}/{name}",
            replace(case, geometry=geometry),
            x=x,
            y=y,
            alpha=alpha,
            beta=beta,
            scale=scale,
            originals=originals,
        )


def _point(report, checks, label, x):
    start, errors_before = len(checks.items), len(report["errors"])
    point = {
        "x": x,
        "y": x,
        "runs": {order: f"{label}/{order}" for order in ("AB", "BA")},
        "comparison": label,
        "passed": False,
    }
    report["points"].append(point)
    try:
        case = three_qubit_entanglement_case(x=x, y=x)
        theta = np.pi / 4 * reference_fraction(x)
        outcomes = _run_pair(report, checks, label, case, x=x, y=x, alpha=theta, beta=theta)
        _transforms(report, checks, label, case, x, x, theta, theta, outcomes)
        point["passed"] = len(report["errors"]) == errors_before and all(
            c["passed"] for c in checks.items[start:]
        )
    except Exception as error:
        report["errors"].append(
            {
                "run": label,
                "type": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc(),
            }
        )


def run_entanglement_protocol(*, stage="fixed") -> dict:
    """No I/O. Gate the sweep on fixed-case success; preserve failures and continue points."""
    if stage not in ("fixed", "symmetric"):
        raise ValueError("stage must be fixed or symmetric")
    checks = _Checks()
    report = {
        "schema_version": 1,
        "protocol_id": PROTOCOL_ID,
        "requested_stage": stage,
        "stages": {
            "fixed": "pending",
            "symmetric": "not_requested" if stage == "fixed" else "pending",
        },
        "precision": {"geometry": "float64", "quantum": "complex128"},
        "tolerances": {
            "atol": ATOL,
            "rtol": RTOL,
            "entropy_atol": ENTROPY_ATOL,
            "entropy_rtol": 0,
            "strict_consistency_limit": ATOL,
            "gme_eigenvalue_threshold": ATOL,
        },
        "formulas": FORMULAS.copy(),
        "sampling": "none",
        "runs": {},
        "points": [],
        "comparisons": {},
        "checks": checks.items,
        "errors": [],
        "completed": False,
        "passed": False,
    }
    _point(report, checks, "baseline", 1.5)
    try:
        base = three_qubit_entanglement_case()
        theta = 11 * np.pi / 512
        zero = np.zeros(8, dtype=np.complex128)
        zero[0] = 1
        _run_pair(
            report,
            checks,
            "control_000",
            replace(base, initial_state=zero),
            x=1.5,
            y=1.5,
            alpha=theta,
            beta=theta,
            kind="zero",
        )
        for disabled in (("A",), ("B",), ("A", "B")):
            case = replace(
                base,
                terms=tuple(
                    replace(t, strength=0) if t.name in disabled else t for t in base.terms
                ),
            )
            _run_pair(
                report,
                checks,
                "zero_" + "".join(disabled),
                case,
                x=1.5,
                y=1.5,
                alpha=0 if "A" in disabled else theta,
                beta=0 if "B" in disabled else theta,
            )
        commuting = replace(base, terms=(replace(base.terms[0], paulis="ZZ"), base.terms[1]))
        _run_pair(
            report,
            checks,
            "commuting",
            commuting,
            x=1.5,
            y=1.5,
            alpha=theta,
            beta=theta,
            kind="commuting",
        )
    except Exception as error:
        report["errors"].append(
            {
                "run": "fixed",
                "type": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc(),
            }
        )
    fixed_passed = (
        not report["errors"] and bool(checks.items) and all(c["passed"] for c in checks.items)
    )
    report["stages"]["fixed"] = (
        "passed" if fixed_passed else "incomplete" if report["errors"] else "failed"
    )
    if stage == "symmetric":
        if not fixed_passed:
            report["stages"]["symmetric"] = "blocked"
        else:
            for x in SYMMETRIC_POINTS:
                if x != 1.5:
                    _point(report, checks, f"symmetric/{x:.1f}", x)
            report["points"].sort(key=lambda p: p["x"])
            report["stages"]["symmetric"] = (
                "incomplete"
                if report["errors"]
                else "passed"
                if all(p["passed"] for p in report["points"])
                else "failed"
            )
    report["failed_checks"] = [c["name"] for c in checks.items if not c["passed"]]
    report["completed"] = not report["errors"] and report["stages"]["symmetric"] != "blocked"
    report["passed"] = report["completed"] and not report["failed_checks"]
    return json_value(report)
