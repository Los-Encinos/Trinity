"""Packaged TVS style, scoped to a plotting context."""

from contextlib import contextmanager
from importlib.resources import as_file, files


@contextmanager
def use_style():
    import matplotlib.pyplot as plt

    with as_file(files("trinity.viz.resources") / "trinity.mplstyle") as path:
        with (
            plt.style.context(str(path)),
            plt.rc_context(
                {
                    "font.size": 9,
                    "xtick.labelsize": 9,
                    "ytick.labelsize": 9,
                    "legend.fontsize": 9,
                    "svg.hashsalt": "trinity-tvs-1.0",
                }
            ),
        ):
            yield
