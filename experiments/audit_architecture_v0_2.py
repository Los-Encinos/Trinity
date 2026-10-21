"""Audit and optionally preserve an existing canonical v0.2 run; never rerun it."""

import argparse
import csv
import hashlib
import io
import json
import shutil
import statistics
import zipfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def audit(run):
    files = {p.name: p.read_bytes() for p in run.iterdir() if p.is_file()}
    manifest = json.loads(files["manifest.json"])
    report = json.loads(files["report.json"])
    regression = json.loads(files["regression.json"])
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    check(
        manifest["protocol_id"] == report["protocol_id"] == "trinity-architecture-v0.2",
        "protocol identity",
    )
    check(
        all(manifest[k] is True for k in ("accepted", "complete", "artifacts_complete")),
        "manifest acceptance",
    )
    check(not manifest["errors"] and not report["errors"], "recorded errors")
    check(
        report["stage"] == "all" and report["passed"] and report["completed"],
        "canonical completed report",
    )
    check(
        len(report["checks"]) == 750
        and not report["failed_checks"]
        and all(c["passed"] is True for c in report["checks"]),
        "750 successful checks",
    )
    check(
        regression["executed"]
        and regression["passed"]
        and regression["runs"]
        and all(r["returncode"] == 0 for r in regression["runs"]),
        "regression results",
    )
    check(report["regression"] == {"executed": True, "passed": True}, "report regression")
    required = {
        "report.json",
        "regression.json",
        "summary.md",
        "sources.zip",
        "evidence.zip",
        "benchmark.csv",
    }
    check(set(manifest["artifacts_sha256"]) == required, "artifact inventory")
    for name, digest in manifest["artifacts_sha256"].items():
        check(name in files and sha256(files[name]) == digest, f"artifact hash: {name}")
    with zipfile.ZipFile(io.BytesIO(files["sources.zip"])) as archive:
        check(archive.testzip() is None, "source ZIP CRC")
        names = archive.namelist()
        check(len(names) == len(set(names)), "duplicate source entries")
        check(set(names) == set(manifest["hashes_sha256"]), "source inventory")
        for name, digest in manifest["hashes_sha256"].items():
            check(name in names and sha256(archive.read(name)) == digest, f"source hash: {name}")
    benchmark = report["runs"]["A2-benchmark"]
    rows = benchmark["rows"]
    check(
        benchmark["canonical"] and benchmark["passed"] and benchmark["equal_contracts"],
        "benchmark acceptance",
    )
    keys = [(r["size"], r["repetition"], r["model"]) for r in rows]
    expected = {
        (n, k, m)
        for n in (16, 64, 256)
        for k in range(30)
        for m in ("graph", "hierarchy", "trinity")
    }
    check(len(keys) == len(set(keys)) == 270 and set(keys) == expected, "benchmark grid")
    check(
        all(
            r["passed"]
            and r["error"] is None
            and r["all_node_values_correct"]
            and r["leaked_tasks"] == 0
            for r in rows
        ),
        "benchmark outcomes",
    )
    csv_rows = list(csv.DictReader(io.StringIO(files["benchmark.csv"].decode("utf-8"))))
    # Compare every exported value, including the JSON-encoded budget.
    rendered = [
        {
            k: json.dumps(v, sort_keys=True) if k == "budget" else "" if v is None else str(v)
            for k, v in r.items()
        }
        for r in rows
    ]
    check(csv_rows == rendered, "CSV/report correspondence")
    references = []

    def visit(value):
        if isinstance(value, dict):
            for item in value.values():
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)
        elif isinstance(value, str) and value.startswith("evidence.zip::"):
            references.append(value.split("::", 1)[1])

    visit(report)
    with zipfile.ZipFile(io.BytesIO(files["evidence.zip"])) as archive:
        check(archive.testzip() is None, "evidence ZIP CRC")
        names = archive.namelist()
        check(len(names) == len(set(names)), "duplicate evidence entries")
        check(Counter(names) == Counter(references), "report/evidence correspondence")
        for name in names:
            json.loads(archive.read(name))
    medians = {}
    for n in (16, 64, 256):
        for m in ("graph", "hierarchy", "trinity"):
            group = [r for r in rows if r["size"] == n and r["model"] == m]
            medians[f"{n}/{m}"] = statistics.median(r["seconds"] for r in group)
        check(
            len({r["contract_sha256"] for r in rows if r["size"] == n}) == 1,
            f"equal contracts: {n}",
        )
    return {
        "audit_id": "trinity-v0.2-preservation-v1",
        "audited_at": datetime.now(UTC).isoformat(),
        "original_run": str(run.resolve()),
        "recorded_at": manifest["recorded_at"],
        "passed": not errors,
        "errors": errors,
        "files_sha256": {k: sha256(v) for k, v in sorted(files.items())},
        "archived_sources": len(manifest["hashes_sha256"]),
        "evidence_records": len(names),
        "benchmark_rows": len(rows),
        "checks": len(report["checks"]),
        "median_seconds": medians,
        "trinity_over_graph": {
            str(n): medians[f"{n}/trinity"] / medians[f"{n}/graph"] for n in (16, 64, 256)
        },
        "scope": "Integrity and internal correspondence; no rerun or certificate revalidation.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--preserve-to", type=Path)
    args = parser.parse_args()
    result = audit(args.run)
    if args.preserve_to and result["passed"]:
        # Exclusive destination: originals and earlier archives are never overwritten.
        args.preserve_to.mkdir(parents=True, exist_ok=False)
        for name, digest in result["files_sha256"].items():
            target = args.preserve_to / name
            shutil.copyfile(args.run / name, target)
            if sha256(target.read_bytes()) != digest:
                raise RuntimeError(f"Source changed during preservation: {name}")
        (args.preserve_to / "audit.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
