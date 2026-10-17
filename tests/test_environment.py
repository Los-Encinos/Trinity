"""Pruebas breves de infraestructura; no prueban hipótesis de Trinity."""

import json
import os
import subprocess
import sys
from pathlib import Path

import matplotlib
import nbformat
import numpy as np
import pytest
import qutip
from jupyter_client import KernelManager
from nbclient import NotebookClient
from scipy.linalg import solve

from trinity import doctor

ROOT = Path(__file__).resolve().parents[1]


def test_linear_algebra():
    matrix = np.array([[2.0, 0.0], [0.0, 4.0]])
    result = solve(matrix, np.array([4.0, 8.0]))
    np.testing.assert_allclose(result, [2.0, 2.0], rtol=0, atol=1e-12)


def test_qutip_object():
    identity = qutip.qeye(2)
    assert identity.shape == (2, 2)
    np.testing.assert_array_equal(identity.full(), np.eye(2))


def test_figure_export(tmp_path):
    matplotlib.use("Agg", force=True)
    from matplotlib import pyplot as plt

    figure, axes = plt.subplots()
    try:
        axes.plot([0, 1], [0, 1])
        output = tmp_path / "environment.png"
        figure.savefig(output)
        assert output.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    finally:
        plt.close(figure)


def test_doctor_cli():
    process = subprocess.run(
        [sys.executable, "-m", "trinity", "doctor", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=False,
        timeout=60,
    )
    assert process.returncode == 0, process.stdout + process.stderr
    report = json.loads(process.stdout)
    assert report["ok"]
    assert Path(report["executable"]).resolve() == Path(sys.executable).resolve()
    assert {item["name"] for item in report["dependencies"] if item["required"]} == set(
        doctor.REQUIRED
    )


def test_doctor_missing_required(monkeypatch):
    def missing(name):
        raise doctor.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(doctor.metadata, "version", missing)
    assert not doctor.collect_report()["ok"]


def test_doctor_missing_optional(monkeypatch):
    original = doctor.metadata.version

    def without_extras(name):
        if name in doctor.OPTIONAL:
            raise doctor.metadata.PackageNotFoundError(name)
        return original(name)

    monkeypatch.setattr(doctor.metadata, "version", without_extras)
    report = doctor.collect_report()
    assert report["ok"]
    assert all(item["status"] == "missing" for item in report["dependencies"][-2:])


@pytest.mark.parametrize("filename", ["00_environment_check.ipynb", "01_core_verification.ipynb"])
def test_notebook(tmp_path, filename):
    notebook = nbformat.read(ROOT / "notebooks" / filename, as_version=4)
    nbformat.validate(notebook)
    assert all(
        not cell.outputs and cell.execution_count is None
        for cell in notebook.cells
        if cell.cell_type == "code"
    )
    manager = KernelManager(kernel_name="python3")
    # Usar exactamente el intérprete que ejecuta pytest, sin kernels globales.
    manager.kernel_spec.argv = [
        sys.executable,
        "-m",
        "ipykernel_launcher",
        "-f",
        "{connection_file}",
    ]
    client = NotebookClient(
        notebook,
        km=manager,
        timeout=60,
        resources={"metadata": {"path": str(ROOT)}},
    )
    executed = client.execute(
        cleanup_kc=True, env={**os.environ, "TRINITY_EXPECTED_PYTHON": sys.executable}
    )
    assert all(
        cell.get("execution_count") is not None
        for cell in executed.cells
        if cell.cell_type == "code"
    )
    # Conservar la ejecución solo en el directorio temporal de pytest.
    nbformat.write(executed, tmp_path / filename)


def test_package_import_does_not_require_numerical_dependencies():
    """The diagnostic entry point must load even before dependencies are installed."""
    process = subprocess.run(
        [sys.executable, "-S", "-c", "import trinity; from trinity import doctor"],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert process.returncode == 0, process.stderr
