"""Check a preserved Poisson run; --replay independently replays every archived sample."""

import argparse
import io
import json
import zipfile
from pathlib import Path

import numpy as np

from trinity.poisson_record import read_evidence
from trinity.poisson_spec import NumericArray, NumericBudget, PoissonTask, digest
from trinity.poisson_verify import audit_evidence, evaluate_solution


def audit_run(path, *, replay=False):
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    errors = []
    for name, expected in manifest["artifacts_sha256"].items():
        if digest((path / name).read_bytes()) != expected:
            errors.append(f"artifact hash mismatch: {name}")
    with zipfile.ZipFile(path / "sources.zip") as archive:
        if set(archive.namelist()) != set(manifest["hashes_sha256"]):
            errors.append("source inventory mismatch")
        for name, expected in manifest["hashes_sha256"].items():
            if digest(archive.read(name)) != expected:
                errors.append(f"source hash mismatch: {name}")
    report = json.loads((path / "report.json").read_text(encoding="utf-8"))
    regression = json.loads((path / "regression.json").read_text(encoding="utf-8"))
    if (
        not manifest["accepted"]
        or not report["passed"]
        or not report["canonical"]
        or not regression["executed"]
        or not regression["passed"]
        or not regression["runs"]
        or any(r["returncode"] != 0 for r in regression["runs"])
    ):
        errors.append("run was not canonically accepted with full regression")
    rows = report["rows"]
    measured = [r for r in rows if r["sample_kind"] == "measured"]
    if len(measured) != 180 or len(rows) != 192 or not all(r["passed"] for r in rows):
        errors.append("incomplete sample schedule")
    if not all(c["passed"] for c in report["checks"]):
        errors.append("failed protocol checks")
    if any(
        r.get("supervised_pid") != r["environment"]["pid"] or not r["supervisor_peak_rss_bytes"]
        for r in rows
    ):
        errors.append("real interpreter was not supervised")
    count = certificates = 0
    with zipfile.ZipFile(path / "evidence.zip") as archive:
        if archive.testzip() is not None:
            errors.append("evidence ZIP CRC")
        if replay and not errors:
            config = json.loads(archive.read("input/contract.json"))
            with np.load(io.BytesIO(archive.read("input/problem.npz")), allow_pickle=False) as data:
                base = {k: data[k].copy() for k in data.files}
            exact = np.load(io.BytesIO(archive.read("evaluator/reference.npy")), allow_pickle=False)
            for row in rows:
                name = "rotated" if row["model"] == "T-rotada" else "patches"
                task = PoissonTask(
                    "poisson",
                    NumericArray.pack(base["data"]),
                    tuple(map(int, base["indices"])),
                    tuple(map(int, base["indptr"])),
                    NumericArray.pack(base["rhs"]),
                    tuple((k, tuple(v)) for k, v in config[name]),
                    NumericBudget(**config["budget"]),
                )
                prefix = f"samples/{row['sample_id']}/"
                value = np.load(
                    io.BytesIO(archive.read(prefix + "solution.npy")), allow_pickle=False
                )
                evidence = read_evidence(io.BytesIO(archive.read(prefix + "evidence.zip")))
                checked = audit_evidence(task, row, value, evidence)
                if not evaluate_solution(value, base["rhs"], exact)["passed"]:
                    errors.append(f"external evaluation failed: {row['sample_id']}")
                certificates += checked["certificates_verified"]
                count += 1
                if count % 30 == 0:
                    print(f"Replayed {count}/{len(rows)} samples", flush=True)
    return {
        "passed": not errors,
        "errors": errors,
        "replayed_samples": count,
        "verified_certificates": certificates,
        "manifest_sha256": digest((path / "manifest.json").read_bytes()),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    result = audit_run(args.run, replay=args.replay)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
