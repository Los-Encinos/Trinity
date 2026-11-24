"""Versioned Trinity experiments: plan, validate, pilot, run, analyze, audit and replay."""

import argparse
import json
from pathlib import Path


def main():
    # Limits must precede importing NumPy through campaign/domain modules.
    import os

    for key in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[key] = "1"
    from trinity.qcd.audit import read_json

    from .campaign import analyze, audit, plan, replay, run, worker

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    program_parser = commands.add_parser("program")
    program_parser.add_argument("operation", choices=("init", "run", "status", "analyze", "report"))
    program_parser.add_argument("--program", required=True)
    program_parser.add_argument("--launch-index")
    planning = commands.add_parser("plan")
    planning.add_argument("--config", required=True)
    execution = commands.add_parser("run")
    execution.add_argument("--config")
    execution.add_argument("--output", required=True)
    execution.add_argument("--resume", action="store_true")
    for name in ("validate", "pilot"):
        command = commands.add_parser(name)
        command.add_argument("--config", required=True)
        command.add_argument("--output", required=name == "pilot")
        if name == "pilot":
            command.add_argument("--resume", action="store_true")
    for name in ("analyze", "audit"):
        commands.add_parser(name).add_argument("--run", required=True)
    reproduction = commands.add_parser("replay")
    reproduction.add_argument("--run", required=True)
    reproduction.add_argument("--output", required=True)
    child = commands.add_parser("_worker", help=argparse.SUPPRESS)
    child.add_argument("--job", required=True)
    child.add_argument("--output", required=True)
    tu_child = commands.add_parser("_tu_worker", help=argparse.SUPPRESS)
    tu_child.add_argument("--job", required=True)
    tu_child.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "program":
        from .tu import program

        if args.operation == "init":
            if not args.launch_index:
                parser.error("program init requires --launch-index")
            result = program.initialize(args.program, args.launch_index)
        elif args.operation == "run":
            result = program.execute(args.program)
        elif args.operation == "analyze":
            result = program.analyze(args.program)
        elif args.operation == "report":
            result = {"publication": program.report(args.program)}
        else:
            result = program.status(args.program)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    if args.command == "_tu_worker":
        from .tu.campaign import worker as tu_worker

        return tu_worker(args.job, args.output)
    if args.command == "_worker":
        return worker(args.job, args.output)
    configuration = read_json(args.config) if getattr(args, "config", None) else None
    saved = None
    if getattr(args, "run", None):
        saved = read_json(Path(args.run) / "config.json")
    elif args.command == "run" and args.resume:
        saved = read_json(Path(args.output) / "config.json")
    if (configuration or saved or {}).get("schema_version") == 2:
        from .tu import campaign as tu

        if args.command == "plan":
            result = tu.plan(configuration)
        elif args.command == "validate":
            result = tu.validate(configuration, args.output)
        elif args.command in ("run", "pilot"):
            if args.command == "pilot" and configuration.get("phase") != "pilot":
                parser.error("pilot requires phase=pilot")
            if args.command == "run" and configuration and configuration.get("phase") == "pilot":
                parser.error("use pilot for phase=pilot")
            result = tu.run(configuration, args.output, resume=getattr(args, "resume", False))
        elif args.command == "analyze":
            result = tu.analyze(args.run)
        elif args.command == "audit":
            result = tu.audit(args.run)
        else:
            result = tu.replay(args.run, args.output)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("pass", result.get("technical_complete", True)) else 1
    if args.command in ("validate", "pilot"):
        parser.error("validate/pilot require TU schema_version=2")
    if args.command == "plan":
        result = plan(read_json(args.config))
    elif args.command == "run":
        if not args.config and not args.resume:
            parser.error("run requires --config unless --resume is specified")
        result = run(
            read_json(args.config) if args.config else None, args.output, resume=args.resume
        )
    elif args.command == "analyze":
        result = analyze(args.run)
    elif args.command == "audit":
        result = audit(args.run)
    else:
        result = replay(args.run, args.output)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("pass", result.get("technical_complete", True)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
