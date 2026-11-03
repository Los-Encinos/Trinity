"""Run canonical SID then CRC serially, with live progress and exact source pins.

This is a long-running local experiment, not a scheduler or a background service.
No reduced grids, skipped regressions or automatic policy promotion are used.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sources():
    entries = (
        subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    paths = sorted(
        set(
            p
            for p in entries
            if p
            and Path(p).suffix in {".py", ".md", ".toml", ".lock"}
            and not p.startswith(
                (".tgrep/", "results/", "output/", "tmp/", "artifacts/", "experiments/evidence/")
            )
        )
    )
    return {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}


def run(output):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    environment = dict(os.environ)
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        environment[name] = "1"
    original = sources()
    manifest = {
        "started_at": datetime.now(UTC).isoformat(),
        "pid": os.getpid(),
        "python": sys.executable,
        "sources": original,
        "status": "running",
        "accepted": False,
        "stages": [],
    }
    write(output / "program.json", manifest)
    stages = (
        ("crc-behavior", "verify-crc", "behavior"),
        ("sid-canonical", "verify-sid", "all"),
        ("crc-canonical", "verify-crc", "all"),
    )
    for name, command, stage in stages:
        arguments = [
            sys.executable,
            "-m",
            "trinity",
            command,
            "--stage",
            stage,
            "--output",
            str(output / name),
        ]
        entry = {"name": name, "command": arguments, "status": "running"}
        manifest["stages"].append(entry)
        write(output / "program.json", manifest)
        print(json.dumps(entry), flush=True)
        with (output / (name + ".log")).open("w", encoding="utf-8") as log:
            process = subprocess.Popen(
                arguments, cwd=ROOT, env=environment, stdout=log, stderr=subprocess.STDOUT
            )
            entry["pid"] = process.pid
            write(output / "program.json", manifest)
            try:
                code = process.wait()
            except BaseException:
                process.terminate()
                process.wait()
                entry["status"] = "interrupted"
                manifest["status"] = "interrupted"
                write(output / "program.json", manifest)
                raise
        stable = sources() == original
        entry.update(
            returncode=code,
            sources_stable=stable,
            status="passed" if code == 0 and stable else "failed",
        )
        if code or not stable:
            manifest["status"] = "failed"
            write(output / "program.json", manifest)
            return 1
        write(output / "program.json", manifest)
    manifest.update(
        status="complete",
        accepted=True,
        finished_at=datetime.now(UTC).isoformat(),
        advantage_observed=None,
        default_policy_changed=False,
    )
    write(output / "program.json", manifest)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(run(args.output))
