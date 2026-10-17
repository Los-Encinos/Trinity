"""Comprobaciones de instalación, sin simulaciones ni acceso a la red."""

import importlib
import platform
import sys
from importlib import metadata

EXPECTED_PYTHON = "3.12.15"
REQUIRED = (
    "numpy",
    "scipy",
    "qutip",
    "matplotlib",
    "pytest",
    "ruff",
    "jupyterlab",
    "ipykernel",
    "nbclient",
)
OPTIONAL = ("qiskit", "pyvista")


def check_dependency(name: str, *, required: bool) -> dict:
    result = {"name": name, "required": required}
    try:
        result["version"] = metadata.version(name)
    except metadata.PackageNotFoundError:
        result["status"] = "missing"
        return result
    try:
        importlib.import_module(name)
    except Exception as error:
        result.update(status="error", error=f"{type(error).__name__}: {error}")
    else:
        result["status"] = "ok"
    return result


def collect_report() -> dict:
    errors = []
    if platform.python_version() != EXPECTED_PYTHON:
        errors.append(f"Se requiere Python {EXPECTED_PYTHON}; reconstruye con uv sync --locked.")
    if sys.prefix == sys.base_prefix:
        errors.append("No se está usando un entorno virtual.")
    dependencies = [check_dependency(name, required=True) for name in REQUIRED]
    dependencies.extend(check_dependency(name, required=False) for name in OPTIONAL)
    return {
        "ok": not errors
        and all(item["status"] == "ok" for item in dependencies if item["required"]),
        "python_version": platform.python_version(),
        "expected_python": EXPECTED_PYTHON,
        "executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "errors": errors,
        "dependencies": dependencies,
    }
