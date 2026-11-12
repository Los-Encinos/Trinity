"""Explicit command line stages: plan, verify, run, analyze, report, reproduce."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main():
    from .audit import read_json, write_json
    from .campaign import describe, load_config, reproduce, run, verify, worker

    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    planning = sub.add_parser("plan")
    planning.add_argument("--config")
    planning.add_argument("--output")
    verification = sub.add_parser("verify")
    verification.add_argument("--output", required=True)
    execution = sub.add_parser("run")
    execution.add_argument("--config")
    execution.add_argument("--output", required=True)
    execution.add_argument("--resume", action="store_true")
    for action in ("analyze", "report", "audit"):
        p = sub.add_parser(action)
        p.add_argument("--run", required=True)
    replay = sub.add_parser("reproduce")
    replay.add_argument("--run", required=True)
    replay.add_argument("--output", required=True)
    replay.add_argument("--job")
    child = sub.add_parser("_worker", help=argparse.SUPPRESS)
    child.add_argument("--job", required=True)
    child.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "_worker":
        return worker(args.job, args.output)
    if args.command == "plan":
        result = describe(load_config(args.config))
        if args.output:
            write_json(args.output, result, exclusive=True)
        print(json.dumps({k: v for k, v in result.items() if k != "jobs"}, indent=2))
        return 0
    if args.command == "verify":
        result = verify(args.output)
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1
    if args.command == "run":
        config = (
            read_json(Path(args.output) / "config.json")
            if args.resume and args.config is None
            else load_config(args.config)
        )
        result = run(config, args.output, resume=args.resume)
        print(
            json.dumps(
                {k: result.get(k) for k in ("status", "coverage_counts", "spent_s")}, indent=2
            )
        )
        return 0 if result["status"] == "complete" else 2
    if args.command == "reproduce":
        result = reproduce(args.run, args.output, args.job)
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1
    if args.command == "audit":
        from .audit import verify_artifacts

        result = verify_artifacts(args.run)
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1
    from .reporting import analyze, report

    result = analyze(args.run) if args.command == "analyze" else report(args.run)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
