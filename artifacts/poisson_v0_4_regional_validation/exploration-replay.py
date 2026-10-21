"""Reproduce the exploratory eligibility search; not an independent problem holdout.

The original search preceded the confirmatory run. This harness records its
three coefficient fields explicitly, and writes a separate reconstruction.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import run_poisson_scaling as run
from scipy.sparse.linalg import LinearOperator, cg

from trinity.poisson_scaling import stagnated


def replay(output):
    records = []
    for case in ("high-ball", "low-wall", "high-channel"):

        def coefficients(n, contrast, selected=case):
            x, y, z = np.indices((n, n, n)) / (n + 1) + 1 / (n + 1) - 0.5
            if selected == "high-ball":
                return np.where(x * x + y * y + z * z < 0.2**2, 1e4, 1.0)
            if selected == "low-wall":
                return np.where(abs(x) < 0.04, 1e-6, 1.0)
            return np.where(y * y + z * z < 0.1**2, 1e4, 1.0)

        original = run.conductivity
        try:
            run.conductivity = coefficients
            matrix = run.operator(31, True)
        finally:
            run.conductivity = original
        exact = run.manufactured(31)
        rhs = matrix @ exact
        norm = np.linalg.norm(rhs)
        history, eligible = [(0, 1.0)], []
        count = [0]

        def callback(
            value,
            counts=count,
            recorded=history,
            right=rhs,
            system=matrix,
            scale=norm,
            marks=eligible,
        ):
            counts[0] += 1
            if counts[0] % 10 == 0:
                recorded.append((counts[0], float(np.linalg.norm(right - system @ value) / scale)))
                if stagnated(recorded):
                    marks.append(counts[0])

        value, info = cg(
            matrix,
            rhs,
            M=LinearOperator(matrix.shape, matvec=lambda v, system=matrix: v / system.diagonal()),
            rtol=5e-11,
            atol=0,
            maxiter=2000,
            callback=callback,
        )
        records.append(
            {
                "case": case,
                "n": 31,
                "iterations": count[0],
                "info": info,
                "eligible": eligible,
                "history": history,
                "relative_error": float(np.linalg.norm(value - exact) / np.linalg.norm(exact)),
            }
        )
    original_path = Path("artifacts/poisson_v0_4_stagnation_exploration.json")
    original = json.loads(original_path.read_text(encoding="utf-8"))["records"]
    comparisons = []
    for a, b in zip(original, records, strict=True):
        comparisons.append(
            all(
                a[key] == json.loads(json.dumps(b[key]))
                for key in ("case", "n", "iterations", "info", "eligible", "history")
            )
        )
    result = {
        "exploratory": True,
        "reproduces_original": all(comparisons),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "original_sha256": hashlib.sha256(original_path.read_bytes()).hexdigest(),
        "records": records,
    }
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    if not result["reproduces_original"]:
        raise ValueError("exploratory reconstruction differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    replay(parser.parse_args().output)
