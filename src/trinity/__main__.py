"""Diagnóstico y ejecución de protocolos reproducibles de Trinity."""

import argparse
import json
import sys
from pathlib import Path

from trinity.doctor import collect_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Diagnóstico y verificación de Trinity")
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Verificar el entorno y sus dependencias")
    doctor.add_argument("--json", action="store_true", help="Emitir el informe como JSON")
    verify = commands.add_parser(
        "verify-3q", help="Ejecutar el protocolo trinity-3q-v0.1 y sus controles"
    )
    verify.add_argument(
        "--output", type=Path, required=True, help="Directorio nuevo para registrar la ejecución"
    )
    entanglement = commands.add_parser(
        "verify-3q-entanglement", help="Verificar entrelazamiento 3Q y barrido simétrico"
    )
    entanglement.add_argument("--stage", choices=("fixed", "symmetric"), default="fixed")
    entanglement.add_argument("--output", type=Path, required=True)
    recursion = commands.add_parser(
        "verify-recursion-r1", help="Verificar primera generación geométrica R1"
    )
    recursion.add_argument("--output", type=Path, required=True)
    architecture = commands.add_parser(
        "verify-architecture", help="Verificar estructura, actores, tareas y crecimiento H1-H5"
    )
    architecture.add_argument("--stage", choices=("h1", "behavior", "all"), default="behavior")
    architecture.add_argument("--output", type=Path, required=True)
    architecture.add_argument("--repetitions", type=int, default=30)
    architecture.add_argument("--sizes", type=int, nargs="+", default=[16, 64, 256])
    architecture.add_argument(
        "--skip-regression",
        action="store_true",
        help="Solo desarrollo: registra resultados pero no cierra hitos ni acepta la corrida",
    )
    integrated = commands.add_parser(
        "verify-architecture-v2",
        help="Verificar tareas sin oráculo, mensajes y crecimiento integrado",
    )
    integrated.add_argument("--stage", choices=("behavior", "all"), default="behavior")
    integrated.add_argument("--output", type=Path, required=True)
    integrated.add_argument("--repetitions", type=int, default=30)
    integrated.add_argument("--sizes", type=int, nargs="+", default=[16, 64, 256])
    integrated.add_argument(
        "--skip-regression", action="store_true", help="Desarrollo: nunca acepta la corrida"
    )
    sid = commands.add_parser("verify-sid", help="Verificar variables y épocas SID v0.1")
    sid.add_argument("--stage", choices=("behavior", "all"), default="behavior")
    sid.add_argument("--output", type=Path, required=True)
    sid.add_argument("--repetitions", type=int, default=30)
    sid.add_argument("--sizes", type=int, nargs="+", default=[16, 64, 256])
    sid.add_argument(
        "--skip-regression", action="store_true", help="Desarrollo: nunca acepta la corrida"
    )
    crc = commands.add_parser(
        "verify-crc", help="Verificar SID + campo de relevancia computacional"
    )
    crc.add_argument(
        "--stage", choices=("behavior", "benchmark", "adaptation", "all"), default="behavior"
    )
    crc.add_argument("--output", type=Path, required=True)
    crc.add_argument("--sizes", type=int, nargs="+", default=[16, 64, 256])
    crc.add_argument("--numeric-sizes", type=int, nargs="+", default=[3, 5, 7])
    crc.add_argument("--repetitions", type=int, default=30)
    crc.add_argument(
        "--skip-regression", action="store_true", help="Desarrollo: no acepta la corrida"
    )
    crc.add_argument(
        "--skip-native", action="store_true", help="Desarrollo: omite la comparación PDE nativa"
    )
    poisson = commands.add_parser(
        "verify-poisson", help="Validar el experimento numérico Poisson v0.3"
    )
    poisson.add_argument("--output", type=Path, required=True)
    poisson.add_argument("--stage", choices=("fixed", "all"), default="all")
    poisson.add_argument("--repetitions", type=int, default=30)
    poisson.add_argument(
        "--skip-regression", action="store_true", help="Desarrollo: nunca acepta la corrida"
    )
    args = parser.parse_args()
    if args.command == "verify-crc":
        import os

        for name in (
            "OMP_NUM_THREADS",
            "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS",
            "NUMEXPR_NUM_THREADS",
        ):
            os.environ[name] = "1"
        from .crc_record import execute_crc_protocol

        try:
            outcome = execute_crc_protocol(
                args.output,
                [sys.executable, "-m", "trinity", *sys.argv[1:]],
                stage=args.stage,
                sizes=tuple(args.sizes),
                numeric_sizes=tuple(args.numeric_sizes),
                repetitions=args.repetitions,
                regression=not args.skip_regression,
                native=not args.skip_native,
            )
        except (OSError, ValueError) as error:
            parser.error(f"No se pudo registrar CRC: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=False))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-sid":
        from .sid_record import execute_sid_protocol

        if (
            args.repetitions < 1
            or any(n < 2 for n in args.sizes)
            or len(set(args.sizes)) != len(args.sizes)
        ):
            parser.error("Repeticiones positivas y tamaños únicos >=2 requeridos")
        try:
            outcome = execute_sid_protocol(
                args.output,
                [sys.executable, "-m", "trinity", *sys.argv[1:]],
                stage=args.stage,
                sizes=tuple(args.sizes),
                repetitions=args.repetitions,
                regression=not args.skip_regression,
            )
        except (OSError, ValueError) as error:
            parser.error(f"No se pudo crear el registro SID: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-poisson":
        from .poisson_record import execute_poisson_protocol

        if args.repetitions < 1:
            parser.error("Se requieren repeticiones positivas")
        try:
            outcome = execute_poisson_protocol(
                args.output,
                [sys.executable, "-m", "trinity", *sys.argv[1:]],
                repetitions=args.repetitions,
                stage=args.stage,
                regression=not args.skip_regression,
            )
        except (OSError, ValueError) as error:
            parser.error(f"No se pudo ejecutar el registro Poisson: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-architecture-v2":
        from .integrated_record import execute_integrated_protocol

        if (
            args.repetitions < 1
            or any(n < 2 for n in args.sizes)
            or len(set(args.sizes)) != len(args.sizes)
        ):
            parser.error("Repeticiones positivas y tamaños únicos >=2 requeridos")
        try:
            outcome = execute_integrated_protocol(
                args.output,
                [sys.executable, "-m", "trinity", *sys.argv[1:]],
                stage=args.stage,
                sizes=tuple(args.sizes),
                repetitions=args.repetitions,
                regression=not args.skip_regression,
            )
        except OSError as error:
            parser.error(f"No se pudo crear el registro: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-architecture":
        from .architecture_record import execute_architecture_protocol

        if (
            args.repetitions < 1
            or any(n < 2 for n in args.sizes)
            or len(set(args.sizes)) != len(args.sizes)
        ):
            parser.error("Repeticiones positivas y tamaños únicos >=2 requeridos")
        try:
            outcome = execute_architecture_protocol(
                args.output,
                [sys.executable, "-m", "trinity", *sys.argv[1:]],
                stage=args.stage,
                sizes=tuple(args.sizes),
                repetitions=args.repetitions,
                regression=not args.skip_regression,
            )
        except OSError as error:
            parser.error(f"No se pudo crear el registro: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-recursion-r1":
        from .recursion_record import execute_recursion_r1_protocol

        try:
            outcome = execute_recursion_r1_protocol(
                args.output, [sys.executable, "-m", "trinity", *sys.argv[1:]]
            )
        except OSError as error:
            parser.error(f"No se pudo crear el registro: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-3q-entanglement":
        from .entanglement_record import execute_entanglement_protocol

        try:
            outcome = execute_entanglement_protocol(
                args.output, [sys.executable, "-m", "trinity", *sys.argv[1:]], stage=args.stage
            )
        except OSError as error:
            parser.error(f"No se pudo crear el registro: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    if args.command == "verify-3q":
        from .protocol_record import execute_protocol_3q

        try:
            outcome = execute_protocol_3q(
                args.output, [sys.executable, "-m", "trinity", *sys.argv[1:]]
            )
        except OSError as error:
            parser.error(f"No se pudo crear el registro: {error}")
        print(json.dumps(outcome, indent=2, ensure_ascii=True))
        return 0 if outcome["passed"] else 1
    report = collect_report()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Trinity: {'OK' if report['ok'] else 'ERROR'}")
        print(f"Python: {report['python_version']} (esperado: {report['expected_python']})")
        print(f"Intérprete: {report['executable']}")
        print(f"Entorno: {report['prefix']}")
        print(f"Plataforma: {report['platform']}")
        for error in report["errors"]:
            print(f"ERROR: {error}")
        for dependency in report["dependencies"]:
            role = "obligatoria" if dependency["required"] else "opcional"
            detail = dependency.get("error") or dependency.get("version") or "no instalado"
            print(f"{dependency['name']} ({role}): {dependency['status']} - {detail}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
