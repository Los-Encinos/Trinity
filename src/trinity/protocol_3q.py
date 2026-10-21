"""Verificación determinista trinity-3q-v0.1, sin muestreo ni reparación de estados.

Fuente matemática y parámetros: docs/Trinity_Protocolo_3Q_v0_1.md.
Los oráculos usan ángulos analíticos independientes del acoplamiento calculado.
QuTiP construye sus propios productos tensoriales y exponenciales.
"""

import traceback
from dataclasses import asdict, replace

import numpy as np
import qutip

from ._validation import ATOL, ENTROPY_ATOL, RTOL
from ._verification import _Checks, json_value
from .cases import three_qubit_protocol_case
from .evaluation import evaluate
from .geometry import Geometry, Sphere, intersect_pair
from .operations import commutator, partial_trace

PROTOCOL_ID = "trinity-3q-v0.1"
THETA = 11 * np.pi / 512
FORMULAS = {
    "volume": "pi*(4*r+d)*(2*r-d)^2/12; baseline=11*pi*r^3/96",
    "fraction": "V/(4*pi*r^3/3); baseline=11/128",
    "angle": "lambda*g; baseline=11*pi/512",
    "ket_AB": "cos(theta_A)*exp(-i*theta_B)|000> - i*sin(theta_A)*exp(i*theta_B)|110>",
    "ket_BA": "exp(-i*theta_B)*(cos(theta_A)|000> - i*sin(theta_A)|110>)",
    "XXI_AB": "sin(2*theta_A)*sin(2*theta_B)",
    "XXI_BA": "0",
    "YXZ_AB": "-sin(2*theta_A)*cos(2*theta_B)",
    "YXZ_BA": "-sin(2*theta_A)",
    "fidelity": "1 - sin(2*theta_A)^2*sin(theta_B)^2",
    "probabilities": "p000=cos(theta_A)^2; p110=sin(theta_A)^2; others=0",
    "entropies": "S1=S2=H2(sin(theta_A)^2); S3=0",
    "spectator": "rho=rho12 tensor |0><0|; rho3=|0><0|",
    "density_distance_squared": "norm(rho_AB-rho_BA, Frobenius)^2=2*(1-F)",
    "unitary": "U_j=cos(theta_j)*I-i*sin(theta_j)*P_j",
    "unitary_commutator": "[U_A,U_B]=-sin(theta_A)*sin(theta_B)*[P_A,P_B]",
}


def _configuration(case):
    return {
        "geometry": asdict(case.geometry),
        "register": case.geometry.ids,
        "terms": [asdict(term) for term in case.terms],
        "schedule": case.schedule,
        "initial_state": case.initial_state,
        "observables": dict(case.observables),
        "activation": "selected pair in {12,23} AND 0 < d < 2r; all other subsets inactive",
    }


def _consistency(checks, label, result):
    checks.bound(f"{label}/unitarity/composition", result.errors.composition_unitarity, ATOL)
    checks.bound(f"{label}/normalization", result.errors.normalization, ATOL)
    for group in ("operation_unitarity", "hermiticity", "trace"):
        for name, error in getattr(result.errors, group).items():
            checks.bound(f"{label}/{group}/{name}", error, ATOL)
    densities = {
        "full": result.final_density,
        **result.reduced_densities,
        "q1q2": partial_trace(result.final_density, (0, 1)),
    }
    for name, rho in densities.items():
        checks.bound(
            f"{label}/min_eigenvalue/{name}", np.linalg.eigvalsh(rho).min(), -ATOL, lower=True
        )
        checks.bound(
            f"{label}/density_hermiticity/{name}", np.linalg.norm(rho - rho.conj().T), ATOL
        )
        checks.bound(f"{label}/density_trace/{name}", abs(np.trace(rho) - 1), ATOL)


def _geometry(checks, label, case, scale=1):
    descriptions = {}
    for pair, distance, relation, fraction, volume in [
        (("q1", "q2"), 1.5 * scale, "circular", 11 / 128, 11 * np.pi * scale**3 / 96),
        (("q2", "q3"), 1.5 * scale, "circular", 11 / 128, 11 * np.pi * scale**3 / 96),
        (("q1", "q3"), 3 * scale, "separate", 0, 0),
    ]:
        intersection = intersect_pair(case.geometry, pair)
        key = "-".join(pair)
        descriptions[key] = asdict(intersection)
        checks.close(f"{label}/distance/{key}", intersection.distance, distance)
        checks.equal(f"{label}/relation/{key}", str(intersection.relation), relation)
        checks.close(f"{label}/fraction/{key}", intersection.fraction, fraction)
        checks.close(f"{label}/volume/{key}", intersection.volume, volume)
    selected = sorted(sorted(term.support) for term in case.terms)
    checks.equal(f"{label}/selection", selected, [["q1", "q2"], ["q2", "q3"]])
    for term in case.terms:
        checks.equal(
            f"{label}/activation/{term.name}",
            str(intersect_pair(case.geometry, term.support).relation),
            "circular",
        )
    # The separated pair proves the common triple intersection is empty.
    return descriptions


def _analytic_reference(theta_a, theta_b, order):
    c, s = np.cos(theta_a), np.sin(theta_a)
    ket = np.zeros(8, dtype=np.complex128)
    ket[0] = c * np.exp(-1j * theta_b)
    ket[6] = -1j * s * np.exp(1j * theta_b if order == "AB" else -1j * theta_b)
    probabilities = np.zeros(8)
    probabilities[0], probabilities[6] = c**2, s**2
    positive = np.array([c**2, s**2])
    positive = positive[positive > 0]
    h = float(-np.sum(positive * np.log2(positive)))
    return {
        "state": ket,
        "density": np.outer(ket, ket.conj()),
        "probabilities": probabilities,
        "entropies": {"q1": h, "q2": h, "q3": 0.0},
        "observables": {
            "XXI": float(np.sin(2 * theta_a) * np.sin(2 * theta_b)) if order == "AB" else 0.0,
            "YXZ": float(-np.sin(2 * theta_a) * (np.cos(2 * theta_b) if order == "AB" else 1)),
        },
    }


def _qutip_reference(theta_a, theta_b, order):
    p = qutip.tensor(qutip.sigmax(), qutip.sigmax(), qutip.qeye(2))
    q = qutip.tensor(qutip.qeye(2), qutip.sigmaz(), qutip.sigmaz())
    a, b = (-1j * theta_a * p).expm(), (-1j * theta_b * q).expm()
    initial = qutip.tensor([qutip.basis(2, 0)] * 3)
    return (b * a if order == "AB" else a * b) * initial


def _verify_case(checks, label, case, result, theta_a, theta_b):
    order = "".join(case.schedule)
    reference = _analytic_reference(theta_a, theta_b, order)
    checks.close(f"{label}/angle/A", result.angles["A"], theta_a)
    checks.close(f"{label}/angle/B", result.angles["B"], theta_b)
    checks.close(f"{label}/analytic/state", result.final_state, reference["state"])
    checks.close(f"{label}/analytic/density", result.final_density, reference["density"])
    checks.close(f"{label}/probabilities", abs(result.final_state) ** 2, reference["probabilities"])
    for name, expected in reference["observables"].items():
        checks.close(f"{label}/observable/{name}", result.observables[name], expected)
    for name, expected in reference["entropies"].items():
        checks.close(
            f"{label}/entropy/{name}", result.entropies[name], expected, atol=ENTROPY_ATOL, rtol=0
        )
    zero = np.diag([1.0, 0.0])
    rho12 = partial_trace(result.final_density, (0, 1))
    checks.close(f"{label}/spectator/rho3", result.reduced_densities["q3"], zero)
    checks.close(f"{label}/spectator/factorization", result.final_density, np.kron(rho12, zero))
    identity = np.eye(8)
    p, q = result.generators["A"], result.generators["B"]
    checks.close(f"{label}/anticommutation", p @ q, -q @ p)
    for name, theta in (("A", theta_a), ("B", theta_b)):
        generator = result.generators[name]
        checks.close(f"{label}/involution/{name}", generator @ generator, identity)
        checks.close(
            f"{label}/exponential/{name}",
            result.operators[name],
            np.cos(theta) * identity - 1j * np.sin(theta) * generator,
        )
    checks.close(
        f"{label}/commutator",
        commutator(result.operators["A"], result.operators["B"]),
        -np.sin(theta_a) * np.sin(theta_b) * commutator(p, q),
    )
    oracle = _qutip_reference(theta_a, theta_b, order)
    checks.close(f"{label}/qutip/state", result.final_state, oracle.full().ravel())
    for i, name in enumerate(result.register):
        checks.close(
            f"{label}/qutip/reduced/{name}", result.reduced_densities[name], oracle.ptrace(i).full()
        )
    checks.close(f"{label}/qutip/rho12", rho12, oracle.ptrace([0, 1]).full())
    _consistency(checks, label, result)
    return reference


def _evaluate_record(checks, report, label, case, *, angles=None, scale=1):
    result = evaluate(case)
    record = {
        "configuration": _configuration(case),
        "result": asdict(result),
        "pairs": _geometry(checks, label, case, scale),
        "probabilities": abs(result.final_state) ** 2,
        "rho12": partial_trace(result.final_density, (0, 1)),
    }
    report["runs"][label] = record
    if angles is not None:
        record["reference"] = _verify_case(checks, label, case, result, *angles)
    else:
        _consistency(checks, label, result)
    return result


def run_protocol_3q() -> dict:
    """Run the fixed protocol and every control; return measured values and checks.

    No I/O. Failed comparisons accumulate. An exception records a traceback and
    marks the run incomplete, preserving all results collected up to that point.
    """
    checks = _Checks()
    report = {
        "schema_version": 1,
        "protocol_id": PROTOCOL_ID,
        "completed": False,
        "passed": False,
        "formulas": FORMULAS.copy(),
        "precision": {"geometry": "float64", "quantum": "complex128"},
        "tolerances": {
            "atol": ATOL,
            "rtol": RTOL,
            "entropy_atol": ENTROPY_ATOL,
            "entropy_rtol": 0,
            "consistency_strict_limit": ATOL,
        },
        "sampling": "none",
        "runs": {},
        "checks": checks.items,
        "errors": [],
    }
    try:
        base = three_qubit_protocol_case()
        ab = _evaluate_record(checks, report, "baseline/AB", base, angles=(THETA, THETA))
        ba = _evaluate_record(
            checks, report, "baseline/BA", replace(base, schedule=("B", "A")), angles=(THETA, THETA)
        )
        fidelity = float(abs(np.vdot(ab.final_state, ba.final_state)) ** 2)
        delta = ab.observables["XXI"] - ba.observables["XXI"]
        distance_squared = float(np.linalg.norm(ab.final_density - ba.final_density) ** 2)
        expected_fidelity = float(1 - np.sin(2 * THETA) ** 2 * np.sin(THETA) ** 2)
        report["comparison"] = {
            "fidelity": fidelity,
            "delta_X": delta,
            "density_distance_squared": distance_squared,
        }
        checks.close("comparison/fidelity", fidelity, expected_fidelity)
        checks.close("comparison/delta_X", delta, np.sin(2 * THETA) ** 2)
        checks.close("comparison/density_distance_identity", distance_squared, 2 * (1 - fidelity))
        checks.close(
            "comparison/equal_probabilities", abs(ab.final_state) ** 2, abs(ba.final_state) ** 2
        )
        checks.close(
            "comparison/equal_entropies",
            list(ab.entropies.values()),
            list(ba.entropies.values()),
            atol=ENTROPY_ATOL,
            rtol=0,
        )
        for disabled in ("A", "B"):
            control = replace(
                base,
                terms=tuple(
                    replace(t, strength=0) if t.name == disabled else t for t in base.terms
                ),
            )
            angles = (0, THETA) if disabled == "A" else (THETA, 0)
            outcomes = [
                _evaluate_record(
                    checks,
                    report,
                    f"zero_{disabled}/{''.join(order)}",
                    replace(control, schedule=order),
                    angles=angles,
                )
                for order in (("A", "B"), ("B", "A"))
            ]
            checks.close(
                f"zero_{disabled}/equal_states", outcomes[0].final_state, outcomes[1].final_state
            )
            checks.close(
                f"zero_{disabled}/equal_operators",
                outcomes[0].total_operator,
                outcomes[1].total_operator,
            )
        commuting = replace(base, terms=(replace(base.terms[0], paulis="ZZ"), base.terms[1]))
        commuting_results = []
        for order in (("A", "B"), ("B", "A")):
            label = f"commuting/{''.join(order)}"
            result = _evaluate_record(checks, report, label, replace(commuting, schedule=order))
            checks.close(
                f"{label}/generators", commutator(*result.generators.values()), np.zeros((8, 8))
            )
            checks.close(
                f"{label}/operators", commutator(*result.operators.values()), np.zeros((8, 8))
            )
            checks.close(
                f"{label}/state", result.final_state, np.exp(-2j * THETA) * base.initial_state
            )
            commuting_results.append(result)
        checks.close(
            "commuting/equal_operators",
            commuting_results[0].total_operator,
            commuting_results[1].total_operator,
        )
        checks.close(
            "commuting/equal_states",
            commuting_results[0].final_state,
            commuting_results[1].final_state,
        )
        phi = np.pi / 3
        rotation = np.array(
            [[np.cos(phi), -np.sin(phi), 0], [np.sin(phi), np.cos(phi), 0], [0, 0, 1]]
        )
        for name, matrix, shift, scale in (
            ("translation", np.eye(3), np.array([2.0, -1.0, 3.0]), 1),
            ("rotation", rotation, np.zeros(3), 1),
            ("scale", 2 * np.eye(3), np.zeros(3), 2),
        ):
            geometry = Geometry(
                tuple(
                    Sphere(s.id, matrix @ np.array(s.center) + shift, scale * s.radius)
                    for s in base.geometry.spheres
                ),
                length_unit=base.geometry.length_unit,
            )
            for order, original in ((("A", "B"), ab), (("B", "A"), ba)):
                label = f"{name}/{''.join(order)}"
                result = _evaluate_record(
                    checks,
                    report,
                    label,
                    replace(base, geometry=geometry, schedule=order),
                    angles=(THETA, THETA),
                    scale=scale,
                )
                checks.close(f"{label}/invariant_state", result.final_state, original.final_state)
                checks.close(
                    f"{label}/invariant_operator", result.total_operator, original.total_operator
                )
                for term in ("A", "B"):
                    checks.close(
                        f"{label}/volume_scaling/{term}",
                        result.intersections[term].volume,
                        original.intersections[term].volume * scale**3,
                    )
        report["completed"] = True
    except Exception as error:
        report["errors"].append(
            {
                "type": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc(),
            }
        )
    report["passed"] = (
        report["completed"] and bool(checks.items) and all(c["passed"] for c in checks.items)
    )
    report["failed_checks"] = [c["name"] for c in checks.items if not c["passed"]]
    return json_value(report)
