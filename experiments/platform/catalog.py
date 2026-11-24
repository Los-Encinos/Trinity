"""Preserve an audited local bundle and refresh the small versioned evidence catalog."""

import argparse
import zipfile
from pathlib import Path

from trinity.platform.campaign import audit
from trinity.qcd.audit import ROOT, read_json, sha256, utc_now, write_json


def preserve(run, store):
    run, store = Path(run).resolve(), Path(store).resolve()
    if store.is_relative_to(run):
        raise ValueError("bundle store must be outside the run")
    review = audit(run)
    if not review["pass"] or not review["technical_complete"]:
        raise ValueError("only audited complete evidence can be preserved")
    store.mkdir(parents=True, exist_ok=True)
    temporary = store / "bundle.pending.zip"
    with zipfile.ZipFile(temporary, "x", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(run.rglob("*")):
            if path.is_file() and "source_snapshot" not in path.relative_to(run).parts:
                archive.write(path, path.relative_to(run).as_posix())
    digest = sha256(temporary)
    target = store / f"{digest}.zip"
    if target.exists():
        if sha256(target) != digest:
            raise ValueError("bundle identity conflict")
        temporary.unlink()
    else:
        temporary.rename(target)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise ValueError("bundle CRC check failed")
    return {
        "path": target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else str(target),
        "sha256": digest,
        "bytes": target.stat().st_size,
        "external_backup_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--store", default="artifacts/platform-v0.1")
    args = parser.parse_args()
    bundle = preserve(args.run, args.store)
    historical = []
    for name, path, interpretation in (
        (
            "architecture-v0.2",
            "artifacts/baselines/architecture_v0_2_20261018_run01/audit.json",
            "integrity audited; no general advantage",
        ),
        (
            "sid-crc-v0.2",
            "results/sid_crc_v0_2_program_run01/program.json",
            "canonical completion; advantage not established",
        ),
        (
            "qcd-P1-P5",
            "results/qcd_full_20261111/manifest.json",
            "exploratory complete; snapshot-specific",
        ),
        (
            "p6",
            "results/p6_full_20261111_run05/manifest.json",
            "exploratory ceiling; no confirmation",
        ),
        (
            "poisson-localized",
            "experiments/evidence/poisson_localized_v1/manifest.json",
            "native growth; unfavorable selective result",
        ),
    ):
        source = ROOT / path
        historical.append(
            {
                "id": name,
                "manifest": path,
                "sha256": sha256(source) if source.exists() else None,
                "available_locally": source.exists(),
                "interpretation": interpretation,
            }
        )
    run = Path(args.run).resolve()
    catalog = {
        "schema_version": 1,
        "created_utc": utc_now(),
        "historical": historical,
        "unification": {
            "run": run.relative_to(ROOT).as_posix(),
            "source_hash": read_json(run / "provenance.json")["source_hash"],
            "manifest_sha256": sha256(run / "manifest.json"),
            "status": read_json(run / "manifest.json")["status"],
            "bundle": bundle,
        },
        "claims": {
            "implementation": "functional integration",
            "evidence": "exploratory",
            "authoral_acceptance_inferred": False,
            "advantage": None,
        },
    }
    write_json(ROOT / "experiments/platform/evidence.json", catalog)
    print(bundle["path"])


if __name__ == "__main__":
    main()
