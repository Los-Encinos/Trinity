"""Style isolation, installed resources and physical pixel dimensions."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from PIL import Image

from trinity.viz.export import save
from trinity.viz.models import FigureSpec
from trinity.viz.theme import use_style


def test_context_and_exports(tmp_path):
    before = dict(plt.rcParams)
    spec = FigureSpec("fig-tri-test", "synthetic", None, "Synthetic curve", "A line", 90, 70)
    with use_style():
        fig, ax = plt.subplots(layout="constrained")
        ax.plot([0, 1], [0, 1], color="#111111")
        paths = save(fig, tmp_path, spec)
    assert dict(plt.rcParams) == before
    assert "<svg" in paths[0].read_text()
    with Image.open(paths[1]) as image:
        assert image.width / (90 / 25.4) >= 300
    assert not plt.get_fignums()
