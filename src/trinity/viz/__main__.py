"""TVS CLI. Build never installs dependencies or runs scientific solvers."""

import argparse
import json
from pathlib import Path

from .lint import lint_publication
from .manifest import record_review, validate
from .pipeline import build, doctor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    lint = sub.add_parser("lint", help="Check assembled publication using the Pandoc AST")
    lint.add_argument("--publication", type=Path, required=True)
    create = sub.add_parser("build")
    create.add_argument("--config", type=Path, required=True)
    create.add_argument("--output", type=Path, required=True)
    create.add_argument("--no-render", action="store_true", help="Development only, never accepted")
    check = sub.add_parser("validate")
    check.add_argument("--build", type=Path, required=True)
    review = sub.add_parser("review", help="Import an explicit human editorial review")
    review.add_argument("--build", type=Path, required=True)
    review.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            result = doctor()
            code = 0
        elif args.command == "lint":
            result = lint_publication(args.publication)
            code = 0 if result["passed"] else 1
        elif args.command == "validate":
            result = validate(args.build)
            code = 0 if result["valid"] else 1
        elif args.command == "review":
            result = record_review(args.build, args.record)
            code = 0
        else:
            data = build(args.config, args.output, render=not args.no_render)
            result = {
                k: data[k] for k in ("accepted", "render_passed", "editorial_reviewed", "errors")
            }
            code = 0 if not data["errors"] else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        result, code = {"error": str(error)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
