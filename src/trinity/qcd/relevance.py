"""Angular relevance, conservative allocation, and the C0-C3 policies."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from scipy.integrate import quad

from .contracts import ParticipationDistribution, QCDValidationError, real_array


def _nonnegative(values: object, name: str) -> np.ndarray:
    array = real_array(values)
    if not np.all(np.isfinite(array)) or np.any(array < 0):
        raise QCDValidationError(f"{name} must be finite and nonnegative")
    return array


def _normalized(values: np.ndarray) -> np.ndarray:
    # Scaling prevents overflow when valid masses are close to float64's limit.
    scaled = values / np.max(values)
    return scaled / scaled.sum()


def participation(
    values: object,
    eligible: object,
    profile: str = "C1",
    tau: float = 1.0,
    epsilon: float = 0.0,
    prior: object | None = None,
) -> ParticipationDistribution:
    """Retain all catalog labels; ineligible alternatives have exactly zero weight.

    C0 consumes masses; C1/C2 consume logits; C3 uses the supplied fixed prior,
    or uniform participation. Zero prior uses the explicit uniform fallback.
    """
    scores = real_array(values)
    mask_raw = np.asarray(eligible)
    if scores.ndim != 1 or mask_raw.shape != scores.shape:
        raise QCDValidationError("scores and eligibility must be matching vectors")
    if not np.all(np.isfinite(scores)) or not np.all((mask_raw == 0) | (mask_raw == 1)):
        raise QCDValidationError("invalid scores or eligibility")
    if profile not in {"C0", "C1", "C2", "C3"}:
        raise QCDValidationError("unknown participation profile")
    if not np.isfinite(tau) or tau <= 0 or not np.isfinite(epsilon) or not 0 <= epsilon < 1:
        raise QCDValidationError("tau > 0 and 0 <= epsilon < 1 required")
    if profile == "C0" and np.any(scores < 0):
        raise QCDValidationError("negative relevance mass")
    mask = mask_raw.astype(bool)
    mu = np.ones(scores.shape) if prior is None else _nonnegative(prior, "prior")
    if mu.shape != scores.shape:
        raise QCDValidationError("prior shape mismatch")
    weights = np.zeros(scores.shape)
    if not mask.any():
        return ParticipationDistribution(weights, mask, profile, abstain=True)
    uniform = np.full(int(mask.sum()), 1 / int(mask.sum()))
    fallback = None
    chosen_prior = mu[mask]
    prior_zero = not np.any(chosen_prior)
    prior_weights = uniform if prior_zero else _normalized(chosen_prior)
    if profile == "C0":
        chosen = scores[mask]
        if not np.any(chosen):
            base = uniform
            fallback = "zero_eligible_mass_uniform"
        else:
            base = _normalized(chosen)
    elif profile == "C3":
        base = prior_weights
        if prior_zero:
            fallback = "zero_eligible_prior_uniform"
    elif profile == "C2" and prior_zero:
        base = uniform
        fallback = "zero_eligible_prior_uniform"
    else:
        # Subtract before division to avoid overflow for enormous finite logits.
        local = scores[mask]
        support = chosen_prior > 0 if profile == "C2" else np.ones(local.shape, bool)
        logits = np.full(local.shape, -np.inf)
        with np.errstate(over="ignore", under="ignore", divide="ignore"):
            logits[support] = (local[support] - local[support].max()) / tau
            if profile == "C2":
                logits[support] += np.log(chosen_prior[support])
            logits -= logits.max()
            exp = np.exp(logits)
        base = exp / exp.sum()
    weights[mask] = (1 - epsilon) * base + epsilon * prior_weights
    if epsilon > 0 and prior_zero and fallback is None:
        fallback = "zero_exploration_prior_uniform"
    return ParticipationDistribution(weights, mask, profile, fallback=fallback)


def angular_masses(mean_density: object, solid_angles: object) -> np.ndarray:
    """Convert density per steradian to mass exactly once."""
    density = _nonnegative(mean_density, "density")
    areas = _nonnegative(solid_angles, "solid angles")
    if density.shape != areas.shape or density.ndim != 1 or np.any(areas <= 0):
        raise QCDValidationError("densities and positive areas must be matching vectors")
    if not np.isclose(areas.sum(), 4 * np.pi, rtol=0, atol=1e-10):
        raise QCDValidationError("regions must cover angular area 4*pi")
    masses = density * areas
    if not np.all(np.isfinite(masses)):
        raise QCDValidationError("mass overflow")
    return masses


def integrate_hemispheres(
    field: Callable[[np.ndarray], float], tolerance: float = 1e-10
) -> np.ndarray:
    """Integrate in (u_x, azimuth), where dOmega = d(u_x) d(azimuth)."""
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise QCDValidationError("positive integration tolerance required")

    def latitude(x: float) -> float:
        def integrand(angle: float) -> float:
            radius = np.sqrt(max(0.0, 1 - x * x))
            value = float(field(np.array([x, radius * np.cos(angle), radius * np.sin(angle)])))
            if not np.isfinite(value) or value < 0:
                raise QCDValidationError("field must be finite and nonnegative")
            return value

        return quad(integrand, 0, 2 * np.pi, epsabs=tolerance, epsrel=tolerance)[0]

    return np.array(
        [quad(latitude, a, b, epsabs=tolerance, epsrel=tolerance)[0] for a, b in [(0, 1), (-1, 0)]]
    )


def allocate_masses(masses: object, allocation: object) -> np.ndarray:
    """allocation[reference, region] is column-stochastic, including aliases."""
    mass = _nonnegative(masses, "masses")
    matrix = _nonnegative(allocation, "allocation")
    if mass.ndim != 1 or matrix.ndim != 2 or matrix.shape[1] != len(mass):
        raise QCDValidationError("allocation shape mismatch")
    if not np.allclose(matrix.sum(axis=0), 1, rtol=0, atol=1e-12):
        raise QCDValidationError("each region's allocation must sum to one")
    output = matrix @ mass
    if not np.all(np.isfinite(output)):
        raise QCDValidationError("allocated mass overflow")
    return output


def split_alias(mass: float, fractions: object) -> np.ndarray:
    fractions = real_array(fractions)
    if fractions.ndim != 1:
        raise QCDValidationError("alias fractions must be a vector")
    return allocate_masses([mass], fractions.reshape(-1, 1))


def tangential_gradient(direction: object, ambient_gradient: object) -> np.ndarray:
    direction = real_array(direction)
    gradient = real_array(ambient_gradient)
    if direction.shape != (3,) or gradient.shape != (3,):
        raise QCDValidationError("spatial gradient requires 3-vectors")
    if not np.all(np.isfinite(direction)) or not np.all(np.isfinite(gradient)):
        raise QCDValidationError("non-finite spatial gradient")
    if abs(np.linalg.norm(direction) - 1) > 1e-12:
        raise QCDValidationError("direction must be unit length")
    return gradient - direction * np.dot(direction, gradient)
