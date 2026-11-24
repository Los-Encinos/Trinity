"""Freeze and verify software before scientific campaigns; creates a fresh bundle."""

import argparse
from pathlib import Path

from trinity.p6.campaign import verify
from trinity.platform.tu.campaign import _freeze
from trinity.qcd.audit import sha256, write_json


def main(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    provenance = _freeze(output)
    result = verify(output / "regression", snapshot=output / "source_snapshot", timeout_s=3600)
    receipt = {
        "source_hash": provenance["source_hash"],
        "regression": result,
        "junit_sha256": sha256(output / "regression/junit.xml"),
        "scientific_campaigns_launched": 0,
    }
    write_json(output / "verification.json", receipt, exclusive=True)
    print(receipt)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    raise SystemExit(main(parser.parse_args().output))
