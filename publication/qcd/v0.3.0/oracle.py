"""Dense finite circuit implementation. Not a production QCD engine."""

import numpy as np


def policy(values, eligible, profile="C1", tau=0.8, epsilon=0, prior=None):
    values = np.asarray(values, dtype=float)
    mask = np.asarray(eligible, dtype=bool)
    if values.shape != mask.shape or values.ndim != 1 or not np.isfinite(values).all():
        raise ValueError("NONFINITE_OR_SHAPE")
    if not np.isfinite(tau) or tau <= 0 or not 0 <= epsilon < 1:
        raise ValueError("INVALID_TEMPERATURE_OR_FLOOR")
    if profile not in {"C0", "C1", "C2", "C3"}:
        raise ValueError("UNKNOWN_PROFILE")
    if not mask.any():
        return None, "ABSTAIN_EMPTY_SUPPORT"
    if prior is None:
        prior = np.ones_like(values)
    prior = np.asarray(prior, dtype=float)
    if prior.shape != values.shape or not np.isfinite(prior).all() or (prior < 0).any():
        raise ValueError("INVALID_PRIOR")
    uniform = mask / mask.sum()
    fallback = None
    if profile == "C0":
        if (values < 0).any():
            raise ValueError("NEGATIVE_MASS")
        weight = np.where(mask, values, 0)
    elif profile == "C3":
        weight = uniform
    else:
        support = mask & ((prior > 0) if profile == "C2" else True)
        if not support.any():
            return uniform, "UNIFORM_ZERO_PRIOR"
        logits = values / tau
        if profile == "C2":
            logits = logits.copy()
            logits[support] += np.log(prior[support])
        weight = np.zeros_like(values)
        weight[support] = np.exp(logits[support] - logits[support].max())
    if weight.sum() == 0:
        weight = uniform
        fallback = "UNIFORM_ZERO_MASS"
    base = weight / weight.sum()
    # The finite profile uses a uniform eligible floor; C2 prior affects base only.
    return (1 - epsilon) * base + epsilon * uniform, fallback


def givens(a, b, angle):
    result = np.eye(4, dtype=complex)
    c, s = np.cos(angle / 2), np.sin(angle / 2)
    result[a, a] = result[b, b] = c
    result[a, b], result[b, a] = -s, s
    return result


def circuit(beta, weights, phases, mode=0):
    weights = np.asarray(weights, dtype=float)
    phases = np.asarray(phases, dtype=float)
    if weights.shape != (3,) or phases.shape != (3,):
        raise ValueError("SHAPE")
    if not np.isfinite(weights).all() or not np.isfinite(phases).all():
        raise ValueError("NONFINITE")
    if (weights < 0).any() or abs(weights.sum() - 1) > 1e-12:
        raise ValueError("INVALID_DISTRIBUTION")
    if not np.isfinite(beta) or mode not in (0, 1):
        raise ValueError("INVALID_OPERATION")
    g1 = 2 * np.arcsin(np.sqrt(weights[1]))
    g2 = (
        0
        if weights[0] + weights[2] == 0
        else 2 * np.arctan2(np.sqrt(weights[2]), np.sqrt(weights[0]))
    )
    prep = givens(0, 2, g2) @ givens(0, 1, g1)
    phase = np.diag(np.r_[np.exp(1j * phases), 1])
    fourier = np.eye(4, dtype=complex)
    fourier[:3, :3] = np.exp(2j * np.pi * np.outer(np.arange(3), np.arange(3)) / 3) / np.sqrt(3)
    identity = np.eye(2)
    x = np.array([[0, 1], [1, 0]])
    ry = (-1) ** mode * np.array([[np.cos(beta), -np.sin(beta)], [np.sin(beta), np.cos(beta)]])
    select = np.zeros((8, 8), dtype=complex)
    for index, operation in enumerate([identity, x, ry, identity]):
        select[2 * index : 2 * index + 2, 2 * index : 2 * index + 2] = operation
    prepare = np.kron(prep, identity)
    diagonal = np.kron(phase, identity)
    recombine = np.kron(fourier.conj().T, identity)
    total = recombine @ select @ diagonal @ prepare
    return {
        "prepare": prepare,
        "phase": diagonal,
        "select": select,
        "recombine": recombine,
        "total": total,
    }


def evaluate(beta, weights, phases, mode=0, data=None):
    operators = circuit(beta, weights, phases, mode)
    if data is None:
        data = np.array([1, 0], dtype=complex)
    initial = np.kron(np.array([1, 0, 0, 0]), data)
    state = operators["total"] @ initial
    probabilities = np.sum(abs(state.reshape(4, 2)) ** 2, axis=1)
    return probabilities, state, operators


def validate_plan(plan, schema, catalog_version=1, parameter_version=1):
    import jsonschema

    jsonschema.validate(plan, schema)
    if plan["catalog_version"] != catalog_version or plan["parameter_version"] != parameter_version:
        raise ValueError("STALE_VERSION")
    weights = np.asarray(plan["weights"])
    if not np.isfinite(weights).all() or not np.isfinite(plan["phases"]).all():
        raise ValueError("NONFINITE")
    if abs(weights.sum() - 1) > 1e-12:
        raise ValueError("NONNORMALIZED")
    if any(w > 0 and not e for w, e in zip(weights, plan["eligible"], strict=True)):
        raise ValueError("UNAUTHORIZED")
    data = np.array([complex(*pair) for pair in plan["data_state"]])
    if abs(np.vdot(data, data) - 1) > 1e-12:
        raise ValueError("INVALID_DATA_STATE")
    return True


def memory_step(memory, event, episode=1):
    """Small executable reference for one authorized mode signal, not a service."""
    if event["catalog_version"] != 1:
        raise ValueError("STALE_VERSION")
    if not event["authorized"] or event["expires_episode"] < episode:
        raise ValueError("UNAUTHORIZED_OR_EXPIRED")
    key = event["event_id"]
    if key in memory["seen"]:
        if memory["seen"][key] != event:
            raise ValueError("EVENT_COLLISION")
        return memory
    result = {
        "seen": dict(memory["seen"]),
        "mode": event["mode"],
        "revision": memory["revision"] + 1,
    }
    result["seen"][key] = dict(event)
    return result


def authorize_target(modules, requester_world, target_id, route):
    """Validate the immediate host chain when entering a nested world."""
    required = []
    cursor = modules[target_id]
    while cursor["world"] != requester_world:
        host = cursor["host"]
        if host is None or host in required:
            raise ValueError("UNAUTHORIZED_WORLD")
        required.append(host)
        cursor = modules[host]
    if list(reversed(required)) != route:
        raise ValueError("WORLD_BOUNDARY_BYPASS")
    return True


def complex_pairs(array):
    array = np.asarray(array)
    return np.stack([array.real, array.imag], axis=-1).tolist()
