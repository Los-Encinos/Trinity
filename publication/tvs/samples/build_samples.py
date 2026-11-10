"""Synthetic infrastructure fixture; never scientific evidence."""

from pathlib import Path

from trinity.viz.pipeline import build

if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1] / "demo.yml", Path("output/tvs/demo"))
