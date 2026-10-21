"""Deterministic R1 protocol; independent analytic and quadrature references."""

import warnings
from dataclasses import asdict
from itertools import combinations
from math import pi

import numpy as np
from scipy.integrate import quad

from ._validation import ATOL, RTOL, finite_real
from ._verification import _Checks, json_value
from .geometry import Geometry, Sphere, intersect_pair
from .recursion import generate_first_generation

PROTOCOL_ID = "trinity-recursion-r1-v0.1"
PROTOCOL_DOCUMENT = "docs/Trinity_Protocolo_Recursividad_R1_v0_1.md"


def lens_quadrature(distance_over_radius):
    """Independent dimensionless cross-sections, including the coincident limit.

    QUADPACK estimates are recorded, not asserted to be rigorous error bounds.
    No result of this routine is used to construct a daughter.
    """
    t = finite_real(distance_over_radius, "distance_over_radius")
    if not 0 <= t < 2:
        raise ValueError("quadrature requires 0 <= d/r < 2")
    a = 1 - t / 2

    def area(s):
        return pi * (a - abs(s)) * (1 + abs(s) + t / 2)

    parts, messages = [], []
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        for moment in (0, 1):
            for left, right in ((-a, 0), (0, a)):
                value, error, info, *extra = quad(
                    lambda s, power=moment: s**power * area(s),
                    left,
                    right,
                    epsabs=ATOL,
                    epsrel=RTOL,
                    full_output=1,
                )
                parts.append(
                    dict(
                        moment=moment,
                        interval=(left, right),
                        value=value,
                        estimated_abs_error=error,
                        evaluations=info["neval"],
                    )
                )
                messages.extend(str(message) for message in extra)
        messages.extend(str(w.message) for w in recorded)
    volume = sum(p["value"] for p in parts if p["moment"] == 0)
    first_moment = sum(p["value"] for p in parts if p["moment"] == 1)
    volume_error = sum(p["estimated_abs_error"] for p in parts if p["moment"] == 0)
    moment_error = sum(p["estimated_abs_error"] for p in parts if p["moment"] == 1)
    if not np.isfinite(volume) or volume <= 0:
        raise ValueError("quadrature did not resolve a positive finite volume")
    centroid = first_moment / volume
    return dict(
        volume_over_r3=volume,
        first_moment_over_r4=first_moment,
        axial_centroid_over_r=centroid,
        estimated_volume_error=volume_error,
        estimated_moment_error=moment_error,
        estimated_centroid_error=(moment_error + abs(centroid) * volume_error) / volume,
        parts=parts,
        messages=messages,
        epsabs=ATOL,
        epsrel=RTOL,
        error_kind="QUADPACK estimate, not a rigorous bound",
    )


def _reference(geometry, pair, eta):
    """Reference from declared inputs, independent of the construction result."""
    by_id = {s.id: s for s in geometry.spheres}
    p, q = (by_id[k] for k in pair)
    r = p.radius
    displacement = np.asarray(q.center) - np.asarray(p.center)
    t = float(np.linalg.norm(displacement / r))
    relation = (
        "coincident" if t == 0 else "circular" if t < 2 else "tangent" if t == 2 else "separate"
    )
    volume = pi * (4 + t) * (2 - t) ** 2 / 12 if t < 2 else 0.0
    delta = 1 - t / 2 if relation == "circular" else None
    margin = (1 - eta) * delta if delta is not None else None
    status = f"inactive_{relation}"
    if relation == "circular":
        status = "generated" if margin > ATOL else "unresolved_near_boundary"
    return dict(
        parents=pair,
        relation=relation,
        distance_over_r=t,
        volume_over_r3=volume,
        fraction=volume / (4 * pi / 3),
        centroid=(np.asarray(p.center) / 2 + np.asarray(q.center) / 2).tolist(),
        slack_over_r=delta,
        radius_over_r=eta * delta if delta is not None else None,
        margin_over_r=margin,
        status=status,
    )


def _verify(result, geometry, pairs, eta, references, checks, label, quadratures):
    def equal(name, actual, expected):
        checks.equal(label + "/" + name, actual, expected)

    def close(name, actual, expected):
        checks.close(label + "/" + name, actual, expected)

    r = geometry.spheres[0].radius
    expected_pairs = tuple(sorted(tuple(sorted(p)) for p in pairs))
    equal("selected_pairs", result.selected_pairs, expected_pairs)
    equal("initial_generation", result.initial_generation.spheres, geometry.spheres)
    equal(
        "generation_indices",
        (result.initial_generation.index, result.first_generation.index),
        (0, 1),
    )
    equal(
        "units",
        (result.initial_generation.length_unit, result.first_generation.length_unit),
        (geometry.length_unit, geometry.length_unit),
    )
    close("eta", result.eta, eta)
    equal("attempt_count", len(result.attempts), len(expected_pairs))
    equal("attempt_parents", tuple(a.parents for a in result.attempts), expected_pairs)
    expected_count = sum(ref["status"] == "generated" for ref in references)
    equal("child_count", len(result.first_generation.spheres), expected_count)
    equal(
        "accepted_children",
        result.first_generation.spheres,
        tuple(a.child for a in result.attempts if a.status == "generated"),
    )
    equal("accumulated", result.accumulated, geometry.spheres + result.first_generation.spheres)
    by_id = {s.id: s for s in geometry.spheres}
    for attempt, ref in zip(result.attempts, references, strict=True):
        name = ":".join(ref["parents"])
        equal(name + "/status", attempt.status, ref["status"])
        equal(name + "/generation", attempt.generation, 1)
        equal(name + "/region", attempt.intersection.participants, ref["parents"])
        equal(name + "/relation", str(attempt.intersection.relation), ref["relation"])
        close(name + "/eta", attempt.eta, eta)
        close(name + "/distance", attempt.intersection.distance / r, ref["distance_over_r"])
        close(name + "/volume", attempt.intersection.volume / r**3, ref["volume_over_r3"])
        close(name + "/fraction", attempt.intersection.fraction, ref["fraction"])
        if ref["distance_over_r"] < 2:
            q = lens_quadrature(ref["distance_over_r"])
            quadratures[name] = q
            close(name + "/quadrature_volume", q["volume_over_r3"], ref["volume_over_r3"])
            close(name + "/quadrature_centroid", q["axial_centroid_over_r"], 0.0)
            equal(name + "/quadrature_convergence", q["messages"], [])
        if ref["relation"] != "circular":
            equal(name + "/inactive_child", attempt.child, None)
            equal(name + "/inactive_centroid", attempt.centroid, None)
            continue
        origin = np.asarray(by_id[ref["parents"][0]].center)
        close(
            name + "/centroid",
            (np.asarray(attempt.centroid) - origin) / r,
            (np.asarray(ref["centroid"]) - origin) / r,
        )
        close(name + "/slack", attempt.slack / r, ref["slack_over_r"])
        close(name + "/radius", attempt.radius / r, ref["radius_over_r"])
        close(name + "/margins", np.asarray(attempt.margins) / r, np.full(2, ref["margin_over_r"]))
        close(
            name + "/normalized_margins",
            attempt.normalized_margins,
            np.full(2, ref["margin_over_r"]),
        )
        equal(name + "/centroid_method", attempt.centroid_method, "analytic_equal_radius_midpoint")
        if ref["status"] != "generated":
            equal(name + "/unresolved_child", attempt.child, None)
            continue
        child = attempt.child
        equal(name + "/child_id", child.id, attempt.daughter_id)
        close(
            name + "/stored_center",
            (np.asarray(child.center) - origin) / r,
            (np.asarray(ref["centroid"]) - origin) / r,
        )
        close(name + "/stored_radius", child.radius / r, ref["radius_over_r"])
        checks.bound(label + "/" + name + "/positive_radius", -child.radius / r, 0)
        actual_margins = [
            1 - np.linalg.norm((np.asarray(child.center) - by_id[p].center) / r) - child.radius / r
            for p in ref["parents"]
        ]
        close(name + "/measured_margins", actual_margins, attempt.normalized_margins)
        checks.bound(label + "/" + name + "/containment", -min(actual_margins), -ATOL)
    child_pairs = list(combinations(result.first_generation.spheres, 2))
    equal("coincidence_check_count", len(result.coincidences), len(child_pairs))
    for i, (audit, (first, second)) in enumerate(
        zip(result.coincidences, child_pairs, strict=True)
    ):
        dc = float(np.linalg.norm((np.asarray(first.center) - second.center) / r))
        dr = abs(first.radius - second.radius) / r
        equal(f"coincidence/{i}/lineages", audit.daughters, (first.id, second.id))
        close(f"coincidence/{i}/center", audit.normalized_center_distance, dc)
        close(f"coincidence/{i}/radius", audit.normalized_radius_difference, dr)
        equal(f"coincidence/{i}/flag", audit.potential_coincidence, dc <= ATOL and dr <= ATOL)


def _geometry(points, *, scale=1.0, rotation=None, translation=None):
    rotation = np.eye(3) if rotation is None else rotation
    translation = np.zeros(3) if translation is None else translation
    return Geometry(
        tuple(
            Sphere(name, tuple(scale * rotation @ np.asarray(center) + translation), scale)
            for name, center in points
        ),
        length_unit="L",
    )


def run_recursion_r1_protocol() -> dict:
    """Pure execution without file writes; failures retain inputs and available results."""
    checks = _Checks()
    report = dict(
        protocol_id=PROTOCOL_ID,
        schema_version=1,
        precision="float64",
        sampling="none",
        tolerances=dict(atol=ATOL, rtol=RTOL, min_normalized_margin_exclusive=ATOL),
        eta=0.5,
        formulas=dict(
            centroid="(c1+c2)/2",
            slack="r-d/2",
            radius="eta*slack",
            volume="pi*(4*r+d)*(2*r-d)^2/12",
            margin="(1-eta)*slack",
        ),
        runs={},
        errors=[],
        baseline="pair_1/base",
        three_spheres="three/base",
    )
    cache = {}

    def run(
        label,
        geometry,
        pairs,
        *,
        expected_coincidences=0,
        base=None,
        scale=1.0,
        rotation=None,
        translation=None,
    ):
        start = len(checks.items)
        row = dict(
            geometry=asdict(geometry),
            selected_pairs=pairs,
            eta=0.5,
            completed=False,
            passed=False,
            quadrature={},
        )
        report["runs"][label] = row
        try:
            refs = [_reference(geometry, p, 0.5) for p in sorted(tuple(sorted(p)) for p in pairs)]
            row["references"] = refs
            result = generate_first_generation(geometry, pairs, eta=0.5)
            cache[label] = result
            row["result"] = asdict(result)
            _verify(result, geometry, pairs, 0.5, refs, checks, label, row["quadrature"])
            checks.equal(
                label + "/potential_coincidences",
                sum(a.potential_coincidence for a in result.coincidences),
                expected_coincidences,
            )
            if base is not None and base in cache:
                rotation = np.eye(3) if rotation is None else rotation
                translation = np.zeros(3) if translation is None else translation
                original = cache[base]
                checks.equal(
                    label + "/invariant_lineages",
                    tuple(a.daughter_id for a in result.attempts),
                    tuple(a.daughter_id for a in original.attempts),
                )
                for i, (before, after) in enumerate(
                    zip(original.attempts, result.attempts, strict=True)
                ):
                    prefix = f"{label}/transform/{i}"
                    checks.equal(prefix + "/activation", after.status, before.status)
                    checks.close(
                        prefix + "/center",
                        (np.asarray(after.centroid) - translation) / scale,
                        rotation @ np.asarray(before.centroid),
                    )
                    checks.close(prefix + "/radius", after.radius / scale, before.radius)
                    checks.close(
                        prefix + "/volume",
                        after.intersection.volume / scale**3,
                        before.intersection.volume,
                    )
                    checks.close(
                        prefix + "/fraction",
                        after.intersection.fraction,
                        before.intersection.fraction,
                    )
                    checks.close(
                        prefix + "/margins", np.asarray(after.margins) / scale, before.margins
                    )
            if label.startswith("three/"):
                exterior = intersect_pair(geometry, ("q1", "q3"))
                row["exterior_pair"] = asdict(exterior)
                checks.equal(label + "/exterior_separate", str(exterior.relation), "separate")
                checks.bound(label + "/empty_triple_certificate", -exterior.distance / scale, -2.0)
                a, b = result.first_generation.spheres
                separation = float(np.linalg.norm(np.asarray(a.center) - b.center))
                row["child_center_distance"] = separation
                row["child_surface_gap"] = separation - a.radius - b.radius
                checks.close(label + "/child_center_distance", separation / scale, 1.5)
                checks.close(label + "/child_surface_gap", row["child_surface_gap"] / scale, 1.25)
            row["completed"] = True
        except Exception as error:
            report["errors"].append(dict(run=label, type=type(error).__name__, message=str(error)))
        row["passed"] = row["completed"] and all(c["passed"] for c in checks.items[start:])

    angle = np.pi / 3
    rotation = np.array(
        [[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1]]
    )
    transforms = (
        ("base", {}),
        ("translation", dict(translation=np.array([2.0, -1.0, 3.0]))),
        ("rotation", dict(rotation=rotation)),
        ("scale", dict(scale=2.0)),
    )
    cases = [
        (f"pair_{d:g}", (("q1", (0, 0, 0)), ("q2", (d, 0, 0))), (("q1", "q2"),))
        for d in (0.5, 1.0, 1.5, 1.75)
    ]
    triple = (("q1", (-1.5, 0, 0)), ("q2", (0, 0, 0)), ("q3", (1.5, 0, 0)))
    pairs = (("q1", "q2"), ("q2", "q3"))
    cases.append(("three", triple, pairs))
    for name, points, selected in cases:
        for transform, kwargs in transforms:
            run(
                f"{name}/{transform}",
                _geometry(points, **kwargs),
                selected,
                base=f"{name}/base" if transform != "base" else None,
                **kwargs,
            )
    for name, d in (
        ("coincident", 0.0),
        ("tangent", 2.0),
        ("separate", 2.5),
        ("near_boundary", 2.0 - 1e-13),
    ):
        run(name, _geometry((("q1", (0, 0, 0)), ("q2", (d, 0, 0)))), (("q1", "q2"),))
    run("selection_only_12", _geometry(triple), (("q1", "q2"),))
    run("empty_selection", _geometry(triple), ())
    run(
        "permutation",
        _geometry(tuple(reversed(triple))),
        (("q3", "q2"), ("q2", "q1")),
        base="three/base",
    )
    duplicate_points = (
        ("a", (-0.5, 0, 0)),
        ("b", (0.5, 0, 0)),
        ("c", (0, -0.5, 0)),
        ("d", (0, 0.5, 0)),
    )
    run(
        "coincident_daughters",
        _geometry(duplicate_points),
        (("a", "b"), ("c", "d")),
        expected_coincidences=1,
    )
    report["checks"] = checks.items
    report["failed_checks"] = [c["name"] for c in checks.items if not c["passed"]]
    report["completed"] = all(r["completed"] for r in report["runs"].values())
    report["passed"] = report["completed"] and not report["failed_checks"] and not report["errors"]
    # equal checks may contain dataclasses; preserve the same structured JSON convention.
    return json_value(_plain(report))


def _plain(value):
    from dataclasses import is_dataclass

    if is_dataclass(value):
        return _plain(asdict(value))
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value
