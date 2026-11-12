"""Finish reporting and representative frozen-source replay after a running campaign.

This helper never schedules additional scientific configurations or retries failed
experiments. It is restartable: each replay has its own immutable directory.
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

import psutil

from trinity.qcd.audit import inventory_artifacts, read_json, utc_now, write_json
from trinity.qcd.campaign import reproduce
from trinity.qcd.reporting import report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    root = Path(args.run).resolve()
    while True:
        path = root / "manifest.json"
        if path.is_file():
            manifest = read_json(path)
            if manifest["status"] != "running":
                # The runner seals its inventory after setting terminal status.
                try:
                    runner = psutil.Process(manifest["runner_pid"])
                    command = runner.cmdline()
                    alive = "trinity.qcd" in command and "run" in command
                except (psutil.NoSuchProcess, psutil.AccessDenied, KeyError):
                    alive = False
                if not alive:
                    break
        time.sleep(10)
    print("Campaign and artifact inventory ended; replaying frozen sources", flush=True)
    selected = [
        "p1-scan-beta-04",
        "p2-xor-d00-i0",
        "p3-t00-b32-ttl16-none",
        "p4-gates-f00-d2-c8-t2-high-favorable",
        "p5-n63-localized-r0-h_coarse",
    ]
    reproduction = []
    available = []
    for job in selected:
        if manifest["jobs"].get(job, {}).get("status") != "completed":
            reproduction.append({"job": job, "status": "not_available_for_replay"})
            continue
        available.append(job)
    target = root.parent / (root.name + "_replay") / "selected"
    if available:
        record = target / "reproduction.json"
        result = read_json(record) if record.exists() else reproduce(root, target, available)
        for comparison in result["results"]:
            passed = comparison.get("pass_numeric", False)
            reproduction.append(
                {
                    "job": comparison["job_id"],
                    "result": {
                        "pass": passed,
                        "comparison": comparison,
                        "record": str(record),
                    },
                }
            )
            print(f"Replay {comparison['job_id']}: {passed}", flush=True)
    verification = root / "final_checks"
    verification.mkdir(exist_ok=True)
    with (verification / "regression.log").open("w", encoding="utf-8") as stream:
        regression = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                f"--junitxml={verification / 'junit.xml'}",
            ],
            stdout=stream,
            stderr=subprocess.STDOUT,
            check=False,
        )
    write_json(
        verification / "completion.json",
        {
            "created_utc": utc_now(),
            "reports": {},
            "reproduction": reproduction,
            "regression_exit_code": regression.returncode,
            "replay_scope": "one preselected completed job from each problem; not every job",
        },
    )
    print("Generating report with completed validation evidence", flush=True)
    delivered = report(root)
    completion = read_json(verification / "completion.json")
    completion["reports"] = delivered
    write_json(verification / "completion.json", completion)
    inventory_artifacts(root)
    print("Final checks saved", flush=True)


if __name__ == "__main__":
    main()
