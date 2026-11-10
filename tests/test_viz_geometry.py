"""Actual off-screen render smoke test, also used by the graphic CI job."""

import pytest
from PIL import Image

from trinity.viz.models import FigureSpec


def test_real_pyvista_render(tmp_path):
    pytest.importorskip("pyvista")
    from trinity.viz.geometry import render

    report = {
        "baseline": "base",
        "runs": {
            "base": {
                "result": {
                    "initial_generation": {
                        "spheres": [{"id": "p", "center": [0, 0, 0], "radius": 1}]
                    },
                    "first_generation": {"spheres": []},
                }
            }
        },
    }
    spec = FigureSpec("fig-tri-smoke", "recursion", "r1", "Synthetic sphere", "A sphere")
    paths, params = render(report, tmp_path, spec)
    with Image.open(paths[0]) as image:
        assert image.size == (2400, 1500)
        assert image.getextrema()[0][0] < 255
    assert params["projection"] == "parallel"
