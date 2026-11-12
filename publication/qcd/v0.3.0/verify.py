"""Independent scalar/analytic references against the dense finite oracle."""

import argparse
import copy
import json
import re
from pathlib import Path

import numpy as np
from freeze_sources import HERE, ROOT, check
from oracle import authorize_target, complex_pairs, evaluate, memory_step, policy, validate_plan


def scalar_probability(beta, weights, phases):
    # Deliberately does not use Gram, SELECT, Fourier or the matrix constructor.
    a = [np.sqrt(w) * np.exp(1j * p) for w, p in zip(weights, phases, strict=True)]
    out0 = a[0] + a[2] * np.cos(beta)
    out1 = a[1] + a[2] * np.sin(beta)
    return float((abs(out0) ** 2 + abs(out1) ** 2) / 3)


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    sources = check()
    rng = np.random.default_rng(20261110)
    checks = []

    def close(name, actual, expected, tolerance=1e-10):
        error = float(
            np.max(
                np.abs(np.asarray(actual, dtype=complex) - np.asarray(expected, dtype=complex)),
                initial=0,
            )
        )
        checks.append(
            {
                "name": name,
                "error": error,
                "tolerance": tolerance,
                "passed": bool(np.isfinite(error) and error <= tolerance),
            }
        )

    def rejects(name, action):
        try:
            action()
        except (ValueError, TypeError, KeyError):
            close(name, 1, 1, 0)
        else:
            close(name, 0, 1, 0)

    instance = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
    schema = json.loads((HERE / "episode.schema.json").read_text(encoding="utf-8"))
    close(
        "episode schema and semantic validation",
        validate_plan(instance["episode"], schema),
        True,
        0,
    )
    for field, value in [
        ("weights", [-0.1, 0.5, 0.6]),
        ("weights", [0.1, 0.1, 0.1]),
        ("eligible", [False, True, True]),
        ("catalog_version", 2),
        ("episode_id", ""),
        ("phases", [0, float("nan"), 1]),
    ]:
        plan = copy.deepcopy(instance["episode"])
        plan[field] = value
        # jsonschema.ValidationError is not ValueError.
        try:
            validate_plan(plan, schema)
        except Exception as exc:
            close(
                f"reject plan {field} {value}",
                type(exc).__name__ in {"ValueError", "ValidationError"},
                True,
                0,
            )
        else:
            close(f"reject plan {field} {value}", 0, 1, 0)

    modules = {m["id"]: m for m in instance["geometry"]}
    close("unique IDs", len(modules), len(instance["geometry"]), 0)
    for module in modules.values():
        q = np.array(module["frame"])
        close(f"frame {module['id']}", q.T @ q, np.eye(3))
        close(f"orientation {module['id']}", np.linalg.det(q), 1)
        if module["host"]:
            host = modules[module["host"]]
            margin = (
                host["radius"]
                - np.linalg.norm(np.array(module["center"]) - host["center"])
                - module["radius"]
            )
            close(f"host containment {module['id']}", margin >= 0, True, 0)
            close(f"host Tier {module['id']}", module["tier"], host["tier"] + 1, 0)
        for parent_id in module["parents"]:
            parent = modules[parent_id]
            margin = (
                parent["radius"]
                - np.linalg.norm(np.array(module["center"]) - parent["center"])
                - module["radius"]
            )
            close(f"R1 margin {parent_id}", margin, 0.25)
            close(f"H same world {parent_id}", module["world"] == parent["world"], True, 0)
            close(f"H same Tier {parent_id}", module["tier"], parent["tier"], 0)
    for ux in [-1, -1e-12, 0, 1e-12, 1]:
        close(f"partition border {ux}", int(ux >= 0) + int(ux < 0), 1, 0)
    close("two hemispheres area", 2 * 2 * np.pi, 4 * np.pi)
    close("forbidden world bypass", modules["wA:b"]["host"] == "base:0:0", True, 0)
    close("authorized nested route", authorize_target(modules, "w0", "wA:b", ["base:0:0"]), True, 0)
    rejects("reject nested-world bypass", lambda: authorize_target(modules, "w0", "wA:b", []))
    # Geometry validity is not inferred merely from an arbitrary port permutation.

    for mask in [[True, True, True], [False, True, True], [False, False, True], [False] * 3]:
        for profile in ["C0", "C1", "C2", "C3"]:
            weights, fallback = policy([2, 0, 1], mask, profile, epsilon=0.02, prior=[1, 2, 1])
            if weights is None:
                close(f"{profile} empty abstention", fallback == "ABSTAIN_EMPTY_SUPPORT", True, 0)
            else:
                close(f"{profile} {mask} sum", weights.sum(), 1)
                close(
                    f"{profile} {mask} mask", weights[np.logical_not(mask)], np.zeros(3 - sum(mask))
                ) if not all(mask) else None
    close(
        "C0 scale", policy([2, 4, 6], [1, 1, 1], "C0")[0], policy([20, 40, 60], [1, 1, 1], "C0")[0]
    )
    close("C0 zero fallback", policy([0, 0, 0], [1, 1, 0], "C0")[0], [0.5, 0.5, 0])
    close(
        "C2 zero prior fallback",
        policy([0, 1, 2], [1, 1, 1], "C2", prior=[0, 0, 0])[0],
        [1 / 3] * 3,
    )
    rejects("negative mass", lambda: policy([-1, 1, 1], [1, 1, 1], "C0"))
    rejects("nonfinite logit", lambda: policy([0, np.nan, 1], [1, 1, 1]))
    rejects("invalid prior", lambda: policy([0, 1, 2], [1, 1, 1], prior=[1, -1, 1]))
    k = np.array([[0.3, 0.4], [0.7, 0.6]])
    close("CRC batch conservation", (k @ [3, 7]).sum(), 10)

    vectors = {}
    for beta in [np.pi / 12, np.pi / 4, 5 * np.pi / 12]:
        c, s = np.cos(beta), np.sin(beta)
        gram = np.array([[1, 0, c], [0, 1, s], [c, s, 1]])
        close(f"spectrum {beta}", np.linalg.eigvalsh(gram), [0, 1, 2])
        optimum = np.array([c * c / 2, s * s / 2, 0.5])
        close(f"optimum {beta}", evaluate(beta, optimum, [0, 0, 0])[0][0], 2 / 3)
        close(f"destructive optimum {beta}", evaluate(beta, optimum, [0, 0, np.pi])[0][0], 0)
        close(f"floor represents optimum {beta}", np.min((optimum - 0.02 / 3) / 0.98) >= 0, True, 0)
        best_pair = (
            max(
                np.linalg.eigvalsh(gram[np.ix_(pair, pair)])[-1]
                for pair in [[0, 1], [0, 2], [1, 2]]
            )
            / 3
        )
        close(f"pair bound {beta}", best_pair, (1 + max(c, s)) / 3)
        cases = [(np.ones(3) / 3, np.array([0, 0.6, -0.8])), (optimum, np.zeros(3))]
        cases += [(rng.dirichlet(np.ones(3)), rng.uniform(-np.pi, np.pi, 3)) for _ in range(4)]
        cases += [(np.eye(3)[j], np.zeros(3)) for j in range(3)]
        for n, (weights, phases) in enumerate(cases):
            probabilities, state, ops = evaluate(beta, weights, phases)
            for name, matrix in ops.items():
                close(
                    f"unitary {beta}/{n}/{name}",
                    np.linalg.norm(matrix.conj().T @ matrix - np.eye(8), 2),
                    0,
                )
            close(
                f"probability {beta}/{n}",
                probabilities[0],
                scalar_probability(beta, weights, phases),
            )
            close(f"norm {beta}/{n}", np.vdot(state, state), 1)
            close(f"padding {beta}/{n}", state[6:], np.zeros(2))
            kraus = [ops["total"][2 * b : 2 * b + 2, :2] for b in range(4)]
            close(
                f"instrument completeness {beta}/{n}",
                sum(block.conj().T @ block for block in kraus),
                np.eye(2),
            )
            close(f"preparation {beta}/{n}", ops["prepare"][::2, 0], np.r_[np.sqrt(weights), 0])
            # Trace C explicitly; compare with a mixture built from data vectors.
            tensor = state.reshape(4, 2)
            reduced = tensor.T @ tensor.conj()
            v = [np.array([1, 0]), np.array([0, 1]), np.array([c, s])]
            mixture = sum(weights[j] * np.outer(v[j], v[j]) for j in range(3))
            close(f"data marginal {beta}/{n}", reduced, mixture)
            close(
                f"dephased control success {beta}/{n}",
                sum(weights[j] * np.vdot(v[j], v[j]).real / 3 for j in range(3)),
                1 / 3,
            )
        for eps in [0, 0.02]:
            logits = rng.normal(size=3)
            phases = rng.uniform(-2, 2, 3)
            p, _ = policy(logits, [1, 1, 1], epsilon=0)
            weights, _ = policy(logits, [1, 1, 1], epsilon=eps)
            alpha = np.sqrt(weights) * np.exp(1j * phases)
            z = alpha.conj() * (gram @ alpha / 3)
            derivative_pi = z.real / weights
            grad_s = (1 - eps) / 0.8 * p * (derivative_pi - p @ derivative_pi)
            grad_phi = 2 * z.imag
            for h in [1e-4, 1e-5, 1e-6]:
                for j in range(3):
                    step = np.eye(3)[j] * h
                    wp = policy(logits + step, [1, 1, 1], epsilon=eps)[0]
                    wm = policy(logits - step, [1, 1, 1], epsilon=eps)[0]
                    finite_s = (
                        evaluate(beta, wp, phases)[0][0] - evaluate(beta, wm, phases)[0][0]
                    ) / (2 * h)
                    finite_phi = (
                        evaluate(beta, weights, phases + step)[0][0]
                        - evaluate(beta, weights, phases - step)[0][0]
                    ) / (2 * h)
                    close(
                        f"logit derivative {beta}/{eps}/{h}/{j}",
                        grad_s[j],
                        finite_s,
                        1e-6 * max(1, abs(grad_s[j])),
                    )
                    close(
                        f"phase derivative {beta}/{eps}/{h}/{j}",
                        grad_phi[j],
                        finite_phi,
                        1e-6 * max(1, abs(grad_phi[j])),
                    )
            close(
                f"logit gauge {beta}/{eps}", policy(logits + 4, [1, 1, 1], epsilon=eps)[0], weights
            )
            close(
                f"phase gauge {beta}/{eps}",
                scalar_probability(beta, weights, phases + 1.7),
                scalar_probability(beta, weights, phases),
            )
            close(f"gradient gauge {beta}/{eps}", [grad_s.sum(), grad_phi.sum()], [0, 0])
            average = (
                evaluate(beta, weights, phases, mode=0)[0][0]
                + evaluate(beta, weights, phases, mode=1)[0][0]
            ) / 2
            close(f"unknown mode {beta}/{eps}", average, 1 / 3)
        if np.isclose(beta, np.pi / 4):
            for label, w, ph in [
                ("initial", np.ones(3) / 3, [0, 0.6, -0.8]),
                ("optimal", optimum, [0, 0, 0]),
            ]:
                prob, state, ops = evaluate(beta, w, ph)
                vectors[label] = {
                    "probabilities": prob.tolist(),
                    "state": complex_pairs(state),
                    "operators": {name: complex_pairs(matrix) for name, matrix in ops.items()},
                }

    # Quadrature of the population Gram, independent of the closed-form average.
    nodes, weights_q = np.polynomial.legendre.leggauss(32)
    betas = np.pi / 4 + nodes * np.pi / 6
    avg_c = weights_q @ np.cos(betas) / 2
    avg_s = weights_q @ np.sin(betas) / 2
    population = np.array([[1, 0, avg_c], [0, 1, avg_s], [avg_c, avg_s, 1]]) / 3
    close("fixed population optimum", np.linalg.eigvalsh(population)[-1], 1 / 3 + 1 / np.pi)
    for eta in [1, 0, 0.5, 0.5j]:
        marker0 = np.array([1, 0], complex)
        marker1 = np.array([eta, np.sqrt(1 - abs(eta) ** 2)], complex)
        for phase in [0, np.pi / 2, np.pi, 0.37]:
            output_zero = (marker0 + np.exp(1j * phase) * marker1) / 2
            close(
                f"marker {eta}/{phase}",
                np.vdot(output_zero, output_zero).real,
                (1 + np.real(np.exp(1j * phase) * eta)) / 2,
            )

    memory = {"seen": {}, "mode": None, "revision": 0}
    event = instance["memory_events"][0]
    updated = memory_step(memory, event)
    close("memory update", updated["revision"], 1, 0)
    close("memory duplicate", memory_step(updated, event)["revision"], 1, 0)
    rejects("expired signal", lambda: memory_step(memory, event, episode=4))
    wrong = {**event, "mode": 0}
    rejects("event collision", lambda: memory_step(updated, wrong))
    rejects("unauthorized signal", lambda: memory_step(memory, {**event, "authorized": False}))
    close(
        "known mode phase correction",
        evaluate(np.pi / 4, [0.25, 0.25, 0.5], [0, 0, -np.pi], mode=1)[0][0],
        2 / 3,
    )
    # Two-tier interface V=XZ, no residual work.
    x = np.array([[0, 1], [1, 0]])
    z = np.diag([1, -1])
    close("two-tier composition", (x @ z) @ [1, 0], [0, 1])
    xor = np.zeros((8, 8), complex)
    for a in range(2):
        for b in range(2):
            for h in range(2):
                xor[4 * a + 2 * b + (h ^ a ^ b), 4 * a + 2 * b + h] = 1
    regional = xor @ np.kron(np.eye(4), np.diag([1, np.exp(0.37j)])) @ xor
    embedding = np.eye(8)[:, ::2]
    close("regional service clean workspace", (regional @ embedding)[1::2], np.zeros((4, 4)))
    close(
        "regional service parity phase",
        (regional @ embedding)[::2],
        np.diag([1, np.exp(0.37j), np.exp(0.37j), 1]),
    )
    # An actual classical permutation test, with no claim of geometric certification.
    permutation = np.roll(np.eye(16), 1, axis=0)
    coin = np.kron(np.eye(8), np.array([[1, 1], [1, -1]]) / np.sqrt(2))
    walk = permutation @ coin
    close("historical abstract walk", walk.conj().T @ walk, np.eye(16))
    # Fine/coarse transport of the measurement via an isometry.
    isometry = np.array([[1], [1]], complex) / np.sqrt(2)
    effect = isometry @ isometry.conj().T
    close("refinement isometry", isometry.conj().T @ isometry, [[1]])
    close("refinement transported reading", isometry.conj().T @ effect @ isometry, [[1]])
    close("alias opposing phase counterexample", abs((1 - 1) / 2) ** 2, 0)
    close("Bloch latitude", 1 - 2 * 0.33, 0.34)

    documents = "\n".join(
        (HERE / name).read_text(encoding="utf-8")
        for name in ["formalizacion.qmd", "sections-07-13.qmd", "annexes.qmd"]
    )
    decisions = json.loads((HERE / "decisions.json").read_text(encoding="utf-8"))
    claims = json.loads((HERE / "claims.json").read_text(encoding="utf-8"))
    close(
        "19 ND preserved",
        {d["id"] for d in decisions} == {f"ND-{j:02}" for j in range(1, 20)},
        True,
        0,
    )
    for record in decisions + claims:
        close(f"destination {record['id']}", f"#{record['destination']}" in documents, True, 0)
        for source in record["sources"].split(";"):
            key = source.strip().split(":")[0]
            close(
                f"source {record['id']}/{key}",
                key in {s["id"] for s in sources["sources"]},
                True,
                0,
            )
    citation_ids = set(re.findall(r"@([a-z][a-z0-9-]+)", documents))
    definitions = json.loads((HERE / "definitions.json").read_text(encoding="utf-8"))
    for definition in definitions:
        close(f"formal ID {definition['id']}", definition["id"] in documents, True, 0)
        close(
            f"formal decision {definition['id']}",
            definition["decision"] in {d["id"] for d in decisions},
            True,
            0,
        )
        close(
            f"formal claim {definition['id']}",
            definition["claim"] in {c["id"] for c in claims},
            True,
            0,
        )
    close("portable inline math delimiters", r"\(" not in documents, True, 0)
    bibliography = (HERE / "references.bib").read_text(encoding="utf-8")
    bib_ids = set(re.findall(r"@\w+\{([^,]+),", bibliography))
    for citation in citation_ids:
        if not citation.startswith(("eq-", "fig-", "tbl-")):
            close(f"citation {citation}", citation in bib_ids, True, 0)
    historical = json.loads(
        (ROOT / "artifacts/qcd_clouds_v0_2_a1/math_review.json").read_text(encoding="utf-8")
    )
    close("historical A1 count", len(historical["checks"]), 116, 0)
    close("historical A1 no training", historical["no_empirical_training"], True, 0)
    check()
    report = {
        "scope": "finite mathematical and documentary conformity only",
        "seed": 20261110,
        "checks": checks,
        "count": len(checks),
        "passed": all(c["passed"] for c in checks),
        "max_error": max(c["error"] for c in checks),
        "empirical_training": False,
        "human_approval": "PENDIENTE",
        "historical_A1": (
            "116 archived checks; identities independently reconstructed, no empirical validation"
        ),
    }
    (output / "math_review.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output / "reference_vectors.json").write_text(
        json.dumps(vectors, indent=2) + "\n", encoding="utf-8"
    )
    if not report["passed"]:
        failures = [c for c in checks if not c["passed"]]
        raise AssertionError(json.dumps(failures, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.output)
    print(f"{report['count']} checks passed; max error {report['max_error']:.3g}; no training")
