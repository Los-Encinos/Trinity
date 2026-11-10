"""R1 sections use the real plane, not a projection of off-plane spheres."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

from trinity.viz.adapters.recursion import section, spheres


def test_sphere_coordinates_and_exact_section():
    report = {
        "baseline": "base",
        "runs": {
            "base": {
                "result": {
                    "initial_generation": {
                        "spheres": [{"id": "p", "center": [0, 0, 0.6], "radius": 1}]
                    },
                    "first_generation": {"spheres": []},
                }
            }
        },
    }
    assert spheres(report)[0][0]["center"][2] == 0.6
    fig = section(report)
    try:
        assert fig.axes[0].patches[0].radius == pytest.approx(0.8)
    finally:
        plt.close(fig)
