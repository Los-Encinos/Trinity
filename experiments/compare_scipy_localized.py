"""Solve the saved Trinity localized-bars system using SciPy alone."""
import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import scipy
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import cg, splu

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/sid_crc_v0_2_program_run01/crc-canonical/native-adaptation"
CASE = SOURCE / "n31-localized-bars"
OUTPUT = Path(sys.argv[1])
OUTPUT.mkdir(parents=True, exist_ok=False)
manifest = json.loads((SOURCE / "manifest.json").read_text())
hashes = {}
for name in ("input.npz", "reference.npy", "contract.json"):
    digest = hashlib.sha256((CASE / name).read_bytes()).hexdigest()
    assert digest == manifest["artifacts_sha256"][f"n31-localized-bars/{name}"]
    hashes[name] = digest
with np.load(CASE / "input.npz") as saved:
    b = saved["rhs"].copy()
    A = csr_matrix((saved["data"], saved["indices"], saved["indptr"]), shape=(b.size, b.size))
reference = np.load(CASE / "reference.npy")
assert np.array_equal(A @ reference, b)
np.savez(OUTPUT / "input.npz", data=A.data, indices=A.indices, indptr=A.indptr, rhs=b)
Acsc = A.tocsc()
records = []
for repetition in range(-1, 30):
    methods = ("cg", "splu") if repetition % 2 else ("splu", "cg")
    for method in methods:
        count = [0]
        def callback(x):
            count[0] += 1
        start = perf_counter()
        if method == "cg":
            x, info = cg(A, b, x0=np.zeros_like(b), rtol=5e-13, atol=0, maxiter=100000, callback=callback)
            setup = 0.0
        else:
            factor = splu(Acsc)
            setup = perf_counter() - start
            x = factor.solve(b)
            info = 0
        seconds = perf_counter() - start
        residual = float(np.linalg.norm(A @ x - b) / np.linalg.norm(b))
        error = float(np.linalg.norm(x-reference) / np.linalg.norm(reference))
        assert info == 0 and residual < 1e-10 and error < 1e-8
        records.append(dict(method=method, repetition=repetition, seconds=seconds,
                            factor_seconds=setup, iterations=count[0] if method == "cg" else None,
                            residual=residual, relative_error=error))
        np.save(OUTPUT / f"solution_{method}.npy", x)
    print(f"repetition {repetition} passed", flush=True)
summary = {}
for method in ("cg", "splu"):
    rows = [r for r in records if r["method"] == method and r["repetition"] >= 0]
    summary[method] = {"seconds_median": float(np.median([r["seconds"] for r in rows])),
                       "seconds_p05_p95": np.percentile([r["seconds"] for r in rows], [5,95]).tolist(),
                       "residual_max": max(r["residual"] for r in rows),
                       "relative_error_max": max(r["relative_error"] for r in rows),
                       "iterations": rows[0]["iterations"]}
comparisons = {}
for policy in ("fixed", "full", "selective"):
    path = CASE / f"R-multilevel-{policy}_0/solution.npy"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == manifest["artifacts_sha256"][str(path.relative_to(SOURCE)).replace('\\','/')]
    native = np.load(path)
    comparisons[policy] = float(np.linalg.norm(np.load(OUTPUT / "solution_cg.npy")-native)/np.linalg.norm(native))
result = dict(scipy=scipy.__version__, numpy=np.__version__, source=str(CASE), hashes=hashes,
              shape=A.shape, nnz=A.nnz, threads=1, repetitions=30, warmups=1,
              tolerance=5e-13, summary=summary, native_relative_differences=comparisons,
              timing_scope="CG solve; LU factorization+solve. Excludes input loading, CSR/CSC conversion, verification and process startup.",
              records=records)
(OUTPUT / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
import run_trinity_optimization as study
for method in ("cg", "splu"):
    x = np.load(OUTPUT / f"solution_{method}.npy")
    independent = float(np.linalg.norm(study.external_stencil(x,31,"localized-bars")-b)/np.linalg.norm(b))
    assert independent < 1e-10
    summary[method]["independent_stencil_residual"] = independent
(OUTPUT / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
lines = ["# SciPy: mismo sistema Poisson de Trinity", "",
         "Caso localized-bars, 31³ = 29 791 incógnitas, 202 771 elementos no nulos.",
         "Ecuación: −∇·(κ∇u)=f en (−0.5,0.5)³; u=0 en la frontera; h=1/32.",
         "κ=10⁴ dentro de la esfera de centro (−0.25,0,0), radio 0.25, donde los índices base cero de y y z cumplen ambos índice módulo 4 < 2; κ=1 fuera. Se conserva exactamente la matriz CSR y el RHS originales, con medias armónicas en caras.",
         "La referencia manufacturada es sin(πX)sin(2πY)sin(3πZ), con (X,Y,Z)=(x,y,z)+0.5; f discreto = A u_ref, sin sustituirlo por una fórmula continua.",
         "", "30 repeticiones, un calentamiento por método, un hilo BLAS/OpenMP, float64; CG parte de cero, sin precondicionador, rtol=5e−13, atol=0.",
         "", "| Método | Mediana (s) | p05–p95 (s) | Residuo máximo | Error relativo máximo | Iteraciones |",
         "|---|---:|---:|---:|---:|---:|"]
for method, s in summary.items():
    lo, hi = s['seconds_p05_p95']
    lines.append(f"| {method} | {s['seconds_median']:.6f} | {lo:.6f}–{hi:.6f} | {s['residual_max']:.3e} | {s['relative_error_max']:.3e} | {s['iterations']} |")
lines += ["", "Tiempos de resolución: LU incluye factorización nueva en cada repetición. Se excluyen carga, conversión CSR/CSC y validación. No son tiempos completos del sistema Trinity: este incluye coordinación, certificación y trazas. Las mediciones históricas de Trinity pertenecen a otra sesión.",
          "", "Se verificaron hashes originales, A u_ref=b, residuo con stencil independiente y diferencias con las tres soluciones R de Trinity. Detalles y tiempos individuales en results.json.", "", "![Solución y error](solution.png)"]
(OUTPUT / "README.md").write_text('\n'.join(lines), encoding="utf-8")
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
x = np.load(OUTPUT / "solution_cg.npy").reshape(31,31,31)
ref = reference.reshape(31,31,31)
fig, axes = plt.subplots(1,3,figsize=(12,3.8), constrained_layout=True)
for ax, data, title in zip(axes, (ref[:,:,15], x[:,:,15], (x-ref)[:,:,15]),
                            ('Referencia, z=0.5','SciPy CG, z=0.5','Diferencia CG − referencia')):
    im = ax.imshow(data.T, origin='lower', extent=(1/32,31/32,1/32,31/32), cmap='coolwarm')
    ax.set(title=title,xlabel='x',ylabel='y')
    fig.colorbar(im,ax=ax,shrink=.75)
fig.savefig(OUTPUT / 'solution.png',dpi=180)
plt.close(fig)
print(json.dumps(summary, indent=2))
