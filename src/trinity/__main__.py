"""Interfaz de diagnóstico: python -m trinity doctor."""

import argparse
import json

from trinity.doctor import collect_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Diagnóstico del entorno de Trinity")
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Verificar el entorno y sus dependencias")
    doctor.add_argument("--json", action="store_true", help="Emitir el informe como JSON")
    args = parser.parse_args()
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
