"""Small, auditable differentiable models for the exploratory QCD protocol.

The exact batch evaluator is independent of the circuit executor.  Its four
affine outputs are two logits and two relative phases; reference zero anchors
both gauges.  Training never accepts a test set.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
from scipy.special import expit, softmax


def stable_seed(*parts: object) -> int:
    """Order-independent experiment addressing, never Python's salted hash."""
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "big")


def features(x: np.ndarray, family: str, *, contextual: bool = True) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if family == "beta":
        t = (x.reshape(-1) - np.pi / 4) / (np.pi / 6)
        result = np.column_stack((np.ones(len(t)), t, t * t))
    elif family == "xor":
        result = np.column_stack((np.ones(len(x)), x))
    else:
        raise ValueError("unknown data family")
    if not contextual:
        result[:, 1:] = 0
    return result


def branch_states(x: np.ndarray, family: str) -> np.ndarray:
    n = len(x)
    states = np.zeros((n, 3, 2), dtype=np.complex128)
    states[:, 0, 0] = states[:, 1, 1] = 1
    beta = np.asarray(x).reshape(-1) if family == "beta" else np.full(n, np.pi / 4)
    states[:, 2, 0], states[:, 2, 1] = np.cos(beta), np.sin(beta)
    return states


@dataclass(frozen=True)
class ModelSpec:
    family: str = "beta"
    policy: str = "C2"
    executor: str = "coherent"
    learning: str = "both"
    contextual: bool = True
    tau: float = 1.0
    epsilon: float = 0.0

    def __post_init__(self):
        if self.family not in {"beta", "xor"} or self.policy not in {"C0", "C1", "C2", "C3"}:
            raise ValueError("unknown family or policy")
        if self.executor not in {"coherent", "flat", "scalar", "mixture", "selection"}:
            raise ValueError("unknown executor")
        if self.learning not in {"fixed", "logits", "phases", "both"}:
            raise ValueError("unknown trainable block")
        if not self.tau > 0 or not 0 <= self.epsilon < 1:
            raise ValueError("invalid temperature or exploration floor")


def participation_and_jacobian(raw: np.ndarray, spec: ModelSpec):
    """Return weights and d(weights)/d(two anchored affine logits)."""
    prior = np.array([0.25, 0.25, 0.5])
    z = np.column_stack((np.zeros(len(raw)), raw[:, :2]))
    jac = np.zeros((len(z), 3, 2))
    if spec.policy == "C3":
        base = np.broadcast_to(prior, z.shape).copy()
    elif spec.policy == "C0":
        # R is piecewise constant on equal angular regions.  These softplus
        # masses are strictly positive; their normalization is exactly C0.
        a = z + np.log(np.expm1(prior))
        mass = np.logaddexp(0, a)
        total = mass.sum(axis=1, keepdims=True)
        base = mass / total
        for k in range(2):
            jac[:, :, k] = -base * (expit(a[:, k + 1]) / total[:, 0])[:, None]
            jac[:, k + 1, k] += expit(a[:, k + 1]) / total[:, 0]
    else:
        base = softmax(z / spec.tau + (np.log(prior) if spec.policy == "C2" else 0), axis=1)
        for k in range(2):
            jac[:, :, k] = -base * base[:, k + 1, None] / spec.tau
            jac[:, k + 1, k] += base[:, k + 1] / spec.tau
    return (1 - spec.epsilon) * base + spec.epsilon * prior, (1 - spec.epsilon) * jac


def scalar_joint(states, weights, phases):
    """Independent scalar branch sum, without the batch contraction."""
    m, d = states.shape
    out = np.zeros((m, d), dtype=float)
    for c in range(m):
        for k in range(d):
            value = 0j
            for j in range(m):
                value += (
                    np.sqrt(weights[j])
                    * np.exp(1j * phases[j])
                    * np.exp(-2j * np.pi * c * j / m)
                    * states[j, k]
                    / np.sqrt(m)
                )
            out[c, k] = abs(value) ** 2
    return out


def evaluate_model(theta, x, spec: ModelSpec, *, objective="classification", jacobian=False):
    """Exact marginal and optionally its 12-parameter analytic derivative."""
    theta = np.asarray(theta, dtype=float).reshape(4, 3)
    h = features(x, spec.family, contextual=spec.contextual)
    raw = h @ theta.T
    weights, dw = participation_and_jacobian(raw, spec)
    phases = np.column_stack((np.zeros(len(x)), raw[:, 2:]))
    states = branch_states(x, spec.family)
    m = 3
    f = np.exp(-2j * np.pi * np.outer(np.arange(m), np.arange(m)) / m) / np.sqrt(m)
    a = np.sqrt(weights) * np.exp(1j * phases)
    mask = np.zeros((m, 2))
    if objective == "utility":
        mask[0] = 1
    elif objective == "classification":
        for c in range(m):
            mask[c, 1 - (c % 2)] = 1
    else:
        raise ValueError("unknown objective")
    if spec.executor in {"mixture", "selection"}:
        branch_payoff = np.einsum("cd,cj,njd->nj", mask, abs(f) ** 2, abs(states) ** 2)
        prediction = np.sum(weights * branch_payoff, axis=1)
        draw = np.zeros((len(x), 4))
        draw[:, :2] = np.einsum("nj,njk->nk", branch_payoff, dw)
    else:
        # The flat arm constructs the direct block operator rather than reusing
        # the branch contraction.  This also checks semantic circuit equality.
        if spec.executor == "flat":
            block = np.einsum("cj,njd->ncdj", f, states).reshape(len(x), 6, 3)
            psi = (block @ a[:, :, None]).reshape(len(x), 3, 2)
        else:
            psi = np.einsum("cj,nj,njd->ncd", f, a, states)
        joint = abs(psi) ** 2
        if spec.executor == "scalar":
            joint = np.zeros((len(x), 3, 2))
            for c in range(3):
                for d in range(2):
                    value = np.zeros(len(x), dtype=np.complex128)
                    for j in range(3):
                        value += a[:, j] * states[:, j, d] * f[c, j]
                    joint[:, c, d] = abs(value) ** 2
        prediction = np.einsum("ncd,cd->n", joint, mask)
        draw = np.zeros((len(x), 4))
        if jacobian:
            da = np.zeros((len(x), 3, 4), dtype=np.complex128)
            da[:, :, :2] = np.exp(1j * phases)[:, :, None] * dw / (2 * np.sqrt(weights))[:, :, None]
            da[:, 1, 2], da[:, 2, 3] = 1j * a[:, 1], 1j * a[:, 2]
            dpsi = np.einsum("cj,njk,njd->ncdk", f, da, states)
            draw = 2 * np.real(np.einsum("ncd,ncdk,cd->nk", psi.conj(), dpsi, mask))
    if not jacobian:
        return prediction
    return prediction, np.einsum("nk,nh->nkh", draw, h).reshape(len(x), 12)


def loss_gradient(theta, x, y, spec, *, objective="classification"):
    prediction, derivative = evaluate_model(theta, x, spec, objective=objective, jacobian=True)
    if objective == "utility":
        return float(-prediction.mean()), -derivative.mean(axis=0)
    residual = prediction - np.asarray(y)
    return float(np.mean(residual * residual)), np.mean(2 * residual[:, None] * derivative, axis=0)


def initial_parameters(seed, phase_initialization="aligned"):
    rng = np.random.default_rng(seed)
    theta = rng.normal(0, 0.1, (4, 3))
    if phase_initialization in {"aligned", "inverted"}:
        theta[2:] = 0
        if phase_initialization == "inverted":
            theta[3, 0] = np.pi
    elif phase_initialization == "random":
        theta[2:, 0] = rng.uniform(-np.pi, np.pi, 2)
    else:
        raise ValueError("unknown phase initialization")
    return theta.ravel()


def fit_model(
    train_x,
    train_y,
    validation_x,
    validation_y,
    spec,
    *,
    seed,
    updates=500,
    learning_rate=0.03,
    phase_initialization="aligned",
    objective="classification",
):
    """Full-batch Adam, validation every ten updates, no test-set access."""
    theta = initial_parameters(seed, phase_initialization)
    mask = np.zeros((4, 3))
    if spec.learning in {"logits", "both"} and spec.policy != "C3":
        mask[:2] = 1
    if spec.learning in {"phases", "both"}:
        mask[2:] = 1
    if not spec.contextual:
        mask[:, 1:] = 0
    mask = mask.ravel()
    first, second = np.zeros(12), np.zeros(12)
    best, best_loss, best_step = theta.copy(), float("inf"), 0
    trace, checkpoints, parameter_steps, gradient_steps = [], [], [], []
    h = features(train_x, spec.family, contextual=spec.contextual)
    previous_weights = None
    for step in range(updates + 1):
        loss, grad = loss_gradient(theta, train_x, train_y, spec, objective=objective)
        parameter_steps.append(theta.copy())
        gradient_steps.append(grad.copy())
        weights, _ = participation_and_jacobian(h @ theta.reshape(4, 3).T, spec)
        entropy = float(np.mean(-np.sum(weights * np.log(weights), axis=1)))
        kl_prior = float(np.mean(np.sum(weights * np.log(weights / [0.25, 0.25, 0.5]), axis=1)))
        kl_previous = (
            0.0
            if previous_weights is None
            else float(np.mean(np.sum(weights * np.log(weights / previous_weights), axis=1)))
        )
        previous_weights = weights
        val_loss = None
        if step % 10 == 0 or step == updates:
            pred = evaluate_model(theta, validation_x, spec, objective=objective)
            val_loss = float(
                -pred.mean() if objective == "utility" else np.mean((pred - validation_y) ** 2)
            )
            checkpoints.append((step, theta.copy()))
            if val_loss < best_loss:
                best, best_loss, best_step = theta.copy(), val_loss, step
        trace.append(
            {
                "step": step,
                "train_loss": loss,
                "validation_loss": val_loss,
                "gradient_norm": float(np.linalg.norm(grad)),
                "participation_entropy": entropy,
                "kl_to_prior": kl_prior,
                "kl_to_previous": kl_previous,
                "objective_evaluations": step + 1 + len(checkpoints),
                "gradient_evaluations": step + 1,
            }
        )
        if step == updates:
            break
        grad *= mask
        first = 0.9 * first + 0.1 * grad
        second = 0.999 * second + 0.001 * grad * grad
        theta -= (
            learning_rate
            * (first / (1 - 0.9 ** (step + 1)))
            / (np.sqrt(second / (1 - 0.999 ** (step + 1))) + 1e-8)
        )
    return {
        "parameters": best,
        "final_parameters": theta,
        "selected_step": best_step,
        "trace": trace,
        "checkpoints": checkpoints,
        "parameter_steps": np.stack(parameter_steps),
        "gradient_steps": np.stack(gradient_steps),
        "objective_evaluations": updates + 1 + len(checkpoints),
        "gradient_evaluations": updates + 1,
        "updates": updates,
        "trainable_parameter_count": int(mask.sum()),
    }


def mlp_predict(theta, x, *, jacobian=False):
    """Classical 2→3 tanh→1 sigmoid, exactly 13 learned parameters."""
    theta = np.asarray(theta)
    hidden = np.tanh(np.asarray(x) @ theta[:6].reshape(2, 3) + theta[6:9])
    pred = expit(hidden @ theta[9:12] + theta[12])
    if not jacobian:
        return pred
    factor = pred * (1 - pred)
    dh = factor[:, None] * theta[9:12] * (1 - hidden * hidden)
    d = np.column_stack(
        (np.einsum("ni,nj->nij", x, dh).reshape(len(x), 6), dh, factor[:, None] * hidden, factor)
    )
    return pred, d


def fit_mlp(train_x, train_y, validation_x, validation_y, *, seed, updates=500, learning_rate=0.03):
    theta = np.random.default_rng(seed).normal(0, 0.1, 13)
    first, second = np.zeros(13), np.zeros(13)
    best, best_loss, best_step = theta.copy(), float("inf"), 0
    trace, checkpoints, parameter_steps, gradient_steps = [], [], [], []
    for step in range(updates + 1):
        pred, derivative = mlp_predict(theta, train_x, jacobian=True)
        residual = pred - train_y
        loss = float(np.mean(residual * residual))
        grad = np.mean(2 * residual[:, None] * derivative, axis=0)
        parameter_steps.append(theta.copy())
        gradient_steps.append(grad.copy())
        val_loss = None
        if step % 10 == 0 or step == updates:
            val_loss = float(np.mean((mlp_predict(theta, validation_x) - validation_y) ** 2))
            checkpoints.append((step, theta.copy()))
            if val_loss < best_loss:
                best, best_loss, best_step = theta.copy(), val_loss, step
        trace.append(
            {
                "step": step,
                "train_loss": loss,
                "validation_loss": val_loss,
                "gradient_norm": float(np.linalg.norm(grad)),
                "objective_evaluations": step + 1 + len(checkpoints),
                "gradient_evaluations": step + 1,
            }
        )
        if step == updates:
            break
        first, second = 0.9 * first + 0.1 * grad, 0.999 * second + 0.001 * grad * grad
        theta -= (
            learning_rate
            * first
            / (1 - 0.9 ** (step + 1))
            / (np.sqrt(second / (1 - 0.999 ** (step + 1))) + 1e-8)
        )
    return {
        "parameters": best,
        "final_parameters": theta,
        "selected_step": best_step,
        "trace": trace,
        "checkpoints": checkpoints,
        "parameter_steps": np.stack(parameter_steps),
        "gradient_steps": np.stack(gradient_steps),
        "objective_evaluations": updates + 1 + len(checkpoints),
        "gradient_evaluations": updates + 1,
        "updates": updates,
    }
