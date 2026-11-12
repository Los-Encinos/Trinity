"""P6 plan, verify, run, analyze, report, audit and frozen-source reproduce."""

import argparse
import json
from pathlib import Path


def main():
    from trinity.qcd.audit import inventory_artifacts, read_json, write_json

    from .campaign import audit, describe, load_config, reproduce, run, verify, worker

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("plan")
    p.add_argument("--config")
    p.add_argument("--output")
    p = commands.add_parser("verify")
    p.add_argument("--output", required=True)
    p = commands.add_parser("run")
    p.add_argument("--config")
    p.add_argument("--output", required=True)
    p.add_argument("--resume", action="store_true")
    for command in ("analyze", "report", "audit"):
        p = commands.add_parser(command)
        p.add_argument("--run", required=True)
    p = commands.add_parser("reproduce")
    p.add_argument("--run", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--job")
    p = commands.add_parser("_worker", help=argparse.SUPPRESS)
    p.add_argument("--job", required=True)
    p.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "_worker":
        return worker(args.job, args.output)
    if args.command == "plan":
        result = describe(load_config(args.config))
        if args.output:
            write_json(args.output, result, exclusive=True)
    elif args.command == "verify":
        result = verify(Path(args.output).resolve())
    elif args.command == "run":
        config = (
            read_json(Path(args.output) / "config.json")
            if args.resume and not args.config
            else load_config(args.config)
        )
        result = run(config, args.output, resume=args.resume)
        result = {k: result.get(k) for k in ("status", "spent_s", "power_gate")}
    elif args.command == "reproduce":
        result = reproduce(args.run, args.output, args.job)
    elif args.command == "audit":
        result = audit(args.run)
    else:
        from .analysis import analyze
        from .reporting import report

        result = analyze(args.run) if args.command == "analyze" else report(args.run)
        inventory_artifacts(args.run)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if result.get("pass") is False or result.get("status", "").startswith("blocked"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
