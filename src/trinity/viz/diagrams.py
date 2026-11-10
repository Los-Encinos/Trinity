"""Graphviz subprocess with explicit executable and failure diagnostics."""

import os
import shutil
import subprocess


def dot_executable():
    return os.environ.get("TRINITY_DOT") or shutil.which("dot")


def render(source, output):
    executable = dot_executable()
    if not executable:
        raise RuntimeError("Graphviz dot missing: add to PATH or set TRINITY_DOT")
    subprocess.run(
        [executable, "-Tsvg", str(source), "-o", str(output)],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return [output]
