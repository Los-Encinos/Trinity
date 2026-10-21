"""Analytic oracles derived in the entanglement protocol, never from evaluated output."""

import numpy as np

FORMULAS = {
    "g": "(4+t)*(2-t)^2/16, t=d/r; 0<t<2",
    "angles": "alpha=lambda_A*g(x); beta=lambda_B*g(y)",
    "ket_AB": "c|00>b_minus - i*s|11>b_plus",
    "ket_BA": "(c|00>-i*s|11>) tensor b_minus",
    "b_minus": "exp(-i*beta*Z)|+>; b_plus=exp(+i*beta*Z)|+>",
    "Q": "Q1=Q2=sin(2alpha)^2; Q3_AB=T; Q3_BA=0",
    "T": "sin(2alpha)^2*sin(2beta)^2",
    "small_eigenvalue": "T/(2*(1+sqrt(1-T)))",
    "entropies": "S1=S2=H2(sin(alpha)^2); S3_AB=H2(ell); S3_BA=0",
    "negativity": "N12_AB=abs(sin(2alpha)*cos(2beta))/2; N12_BA=abs(sin(2alpha))/2",
    "other_negativities": "N13=N23=0",
    "three_tangle": "4*abs(d1^2-4*d0*d2), det(M0+z*M1)=d0+d1*z+d2*z^2",
    "three_tangle_reference": "tau_AB=T; tau_BA=0",
    "XXZ": "AB: sin(2alpha)*sin(2beta); BA: 0",
    "YXI": "AB: -sin(2alpha)*cos(2beta); BA: -sin(2alpha)",
    "XXI_YXZ": "both zero for |00+>",
    "fidelity": "(cos(alpha)^2+sin(alpha)^2*cos(2beta))^2",
    "density_distance": "norm(rho_AB-rho_BA,F)^2=2*(1-F)",
    "probabilities": "p000=p001=c^2/2; p110=p111=s^2/2; rest zero",
    "classification": "pure AB is GME iff sin(2alpha)*sin(2beta)!=0; BA separates 3|12",
}


def reference_fraction(t):
    return (4 + t) * (2 - t) ** 2 / 16


def binary_entropy(p):
    """Stable scalar binary entropy; no clipping or normalization."""
    if not 0 <= p <= 1:
        raise ValueError("binary entropy probability outside [0,1]")
    if p in (0, 1):
        return 0.0
    return float(-(p * np.log(p) + (1 - p) * np.log1p(-p)) / np.log(2))


def analytic_reference(alpha, beta, order, kind="plus"):
    """Closed forms for |00+>, |000>, and the commuting ZZI/IZZ control.

    Pauli matrices, partial traces and numerical diagnostics are not used here.
    """
    if order not in ("AB", "BA") or kind not in ("plus", "zero", "commuting"):
        raise ValueError("unknown reference order or preparation")
    effective_alpha = 0 if kind == "commuting" else alpha
    c, s = np.cos(effective_alpha), np.sin(effective_alpha)
    bm = np.array([np.exp(-1j * beta), np.exp(1j * beta)]) / np.sqrt(2)
    bp = bm.conj()
    state = np.zeros(8, dtype=np.complex128)
    if kind == "zero":
        state[0] = c * np.exp(-1j * beta)
        state[6] = -1j * s * np.exp(1j * beta if order == "AB" else -1j * beta)
    else:
        state[:2] = c * bm
        state[6:] = -1j * s * (bp if order == "AB" else bm)
        if kind == "commuting":
            state *= np.exp(-1j * alpha)
    r1 = np.diag([c**2, s**2]).astype(np.complex128)
    r12 = np.zeros((4, 4), dtype=np.complex128)
    r12[0, 0], r12[3, 3] = c**2, s**2
    k = np.cos(2 * beta) if order == "AB" else 1
    if kind == "zero":
        k = np.exp(-2j * beta) if order == "AB" else 1
    r12[0, 3] = 1j * c * s * k
    r12[3, 0] = r12[0, 3].conjugate()
    rm, rp = np.outer(bm, bm.conj()), np.outer(bp, bp.conj())
    if kind == "zero":
        r3 = np.diag([1, 0]).astype(np.complex128)
        r13 = np.kron(r1, r3)
    else:
        r3 = c**2 * rm + s**2 * (rp if order == "AB" else rm)
        r13 = np.zeros((4, 4), dtype=np.complex128)
        r13[:2, :2] = c**2 * rm
        r13[2:, 2:] = s**2 * (rp if order == "AB" else rm)
    q = float(np.sin(2 * effective_alpha) ** 2)
    t = q * np.sin(2 * beta) ** 2 if order == "AB" and kind != "zero" else 0.0
    ell = t / (2 * (1 + np.sqrt(1 - t)))
    h1, h3 = binary_entropy(float(s**2)), binary_entropy(float(ell))
    xx = float(np.sin(2 * effective_alpha) * np.sin(2 * beta)) if order == "AB" else 0.0
    yx = float(-np.sin(2 * effective_alpha) * (np.cos(2 * beta) if order == "AB" else 1))
    neg = abs(np.sin(2 * effective_alpha)) / 2
    if order == "AB" and kind != "zero":
        neg *= abs(np.cos(2 * beta))
    probabilities = np.zeros(8)
    if kind == "zero":
        probabilities[0], probabilities[6] = c**2, s**2
    else:
        probabilities[:2], probabilities[6:] = c**2 / 2, s**2 / 2
    return {
        "state": state,
        "density": np.outer(state, state.conj()),
        "reduced_densities": {"q1": r1, "q2": r1.copy(), "q3": r3},
        "pair_densities": {"q1q2": r12, "q1q3": r13, "q2q3": r13.copy()},
        "spectra": {
            "full": np.array([0.0] * 7 + [1.0]),
            "q1": np.sort([c**2, s**2]),
            "q2": np.sort([c**2, s**2]),
            "q3": np.array([ell, 1 - ell]),
            "q1q2": np.array([0, 0, ell, 1 - ell]),
            "q1q3": np.sort([0, 0, c**2, s**2]),
            "q2q3": np.sort([0, 0, c**2, s**2]),
        },
        "entropies": {"q1": h1, "q2": h1, "q3": h3, "q1q2": h3, "q1q3": h1, "q2q3": h1},
        "q_values": {"q1": q, "q2": q, "q3": float(t)},
        "negativities": {"q1q2": float(neg), "q1q3": 0.0, "q2q3": 0.0},
        "three_tangle": float(t),
        "probabilities": probabilities,
        "observables": {
            "XXZ": xx,
            "YXI": yx,
            "XXI": xx if kind == "zero" else 0.0,
            "YXZ": yx if kind == "zero" else 0.0,
        },
        "analytic_classification": (
            "fully_separable"
            if effective_alpha == 0
            else "genuinely_tripartite"
            if t > 0
            else "biseparable_12_3"
        ),
    }


def comparison_reference(alpha, beta, kind="plus"):
    if kind == "commuting":
        return {"fidelity": 1.0, "delta_XXZ": 0.0}
    fidelity = (
        1 - np.sin(2 * alpha) ** 2 * np.sin(beta) ** 2
        if kind == "zero"
        else (np.cos(alpha) ** 2 + np.sin(alpha) ** 2 * np.cos(2 * beta)) ** 2
    )
    return {"fidelity": float(fidelity), "delta_XXZ": float(np.sin(2 * alpha) * np.sin(2 * beta))}
