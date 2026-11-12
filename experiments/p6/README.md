# Ejecutar P6

Desde la raíz con el entorno bloqueado del proyecto:

```powershell
uv run --locked python -m trinity.p6 plan --config experiments/p6/full.json
uv run --locked python -m trinity.p6 run --config experiments/p6/smoke.json --output results/p6_smoke
uv run --locked python -m trinity.p6 run --config experiments/p6/full.json --output results/p6_full_20261111
uv run --locked python -m trinity.p6 run --output results/p6_full_20261111 --resume
uv run --locked python -m trinity.p6 analyze --run results/p6_full_20261111
uv run --locked python -m trinity.p6 report --run results/p6_full_20261111
uv run --locked python -m trinity.p6 audit --run results/p6_full_20261111
uv run --locked python -m trinity.p6 reproduce --run results/p6_full_20261111 --output results/p6_replay
```

Cada salida debe ser nueva. `--resume` continúa exclusivamente trabajos no
intentados usando las fuentes archivadas; nunca sustituye observaciones fallidas.
Un perfil smoke nunca produce evidencia confirmatoria. El perfil full ejecuta
confirmación únicamente si el piloto satisface potencia, capacidad y presupuesto.

El [protocolo ejecutable](protocol.md) fija las decisiones; los [mecanismos](traceability.md)
separan lo reutilizado de lo nuevo. `manifest.json` determina el estado efectivo.
La campaña conserva los resultados crudos de calentamientos y repeticiones,
catálogos, soluciones certificadas, modelos, inferencia y eventos por episodio.
`report.md`, `analysis.json` y los CSV son derivados reconstruibles.
