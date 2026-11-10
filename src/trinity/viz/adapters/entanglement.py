"""Preserve analytic references and deterministic calculated samples."""

import numpy as np
import pandas as pd

from trinity._entanglement_reference import analytic_reference, reference_fraction
from trinity.entanglement_record import sweep_rows


def rows(report):
    frame = pd.DataFrame(sweep_rows(report))
    if frame.empty or not frame["passed"].all():
        raise ValueError("No valid sweep samples")
    return frame


def plot(report, spec):
    import matplotlib.pyplot as plt

    frame = rows(report)
    fig, axes = plt.subplots(1, 2, layout="constrained")
    x = np.linspace(frame.x.min(), frame.x.max(), 201)
    for order, color, style, marker in [("AB", "#111111", "-", "o"), ("BA", "#444444", "--", "s")]:
        points = frame[frame.order == order]
        references = [
            analytic_reference(
                np.pi / 4 * reference_fraction(v), np.pi / 4 * reference_fraction(v), order
            )
            for v in x
        ]
        for ax, column, values in [
            (axes[0], "S_q3", [r["entropies"]["q3"] for r in references]),
            (axes[1], "three_tangle", [r["three_tangle"] for r in references]),
        ]:
            ax.plot(x, values, color=color, ls=style, label=f"{order}: analítica")
            ax.plot(
                points.x,
                points[column],
                ls="none",
                marker=marker,
                color=color,
                markerfacecolor="white",
                label=f"{order}: cálculo",
            )
    for ax, label, threshold in zip(
        axes, ["S₃ (bits)", "3-tangle (sin unidad)"], [1e-10, 1e-12], strict=True
    ):
        ax.set(xlabel="Separación d/r", ylabel=label, yscale="symlog")
        ax.set_yscale("symlog", linthresh=threshold)
        ax.set_title(f"symlog: ±{threshold:g}", fontsize=9)
        ax.grid(axis="y")
    axes[0].legend(fontsize=9, loc="upper right")
    return fig
