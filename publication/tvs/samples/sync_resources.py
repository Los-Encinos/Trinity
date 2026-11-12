"""Regenerate compatibility copies; packaged resources remain authoritative."""

import argparse
import shutil
import tempfile
from pathlib import Path

from trinity.viz.editorial import prepare_resources


def sync(*, check=False):
    publication = Path(__file__).resolve().parents[1]
    different = []
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        prepare_resources(root)
        for name in ("editorial.json", "templates", "filters", "styles"):
            source = root / name
            paths = list(source.rglob("*")) if source.is_dir() else [source]
            for path in paths:
                if not path.is_file():
                    continue
                destination = publication / path.relative_to(root)
                if not destination.exists() or destination.read_bytes() != path.read_bytes():
                    different.append(destination.relative_to(publication).as_posix())
                    if not check:
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(path, destination)
    if different:
        print(("Outdated: " if check else "Generated: ") + ", ".join(different))
    return 1 if check and different else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    raise SystemExit(sync(check=parser.parse_args().check))
