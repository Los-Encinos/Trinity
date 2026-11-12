# Trazabilidad de la formalización 0.3.0

| Fuente | Implementación | Verificación | Evidencia |
|---|---|---|---|
| §§2–3 GEO-01/02, R1, mundos | geometry.py | test_qcd_core: geometría, contención, marcos, rutas | certificados estructurales P3/P4/P5 |
| §4 referencias y autorización | catalog.py, contracts.py | planes, permisos, fronteras, firmas y revocación | planes y mensajes |
| §5 REL-01/02, C0–C3 | relevance.py | masa, alias, máscaras, respaldo, particiones | P1 barridos, P2 políticas |
| §6 DIN-01/02, preparación/SELECT | quantum.py | oráculos independientes, padding, POVM, instrumentos, LCU | P1 exact_scan.csv y shots.csv |
| §7 INT-01/02/03 | quantum.py | marcadores complejos, fase, traza parcial | P1 fase, mezcla y lectura |
| §8 APR-01, dos relojes | training.py, coordination.py | gradientes multiescala, evaluación congelada, TTL | P1/P2 training.csv, P3 episodios |
| §9 composición y refinamiento | composition.py, quantum.py | operación plana, workspace, isometrías, contraejemplo alias | P4 programas y certificados |
| §10 A1 y memoria autorizada | learning_experiments.py, systems_experiments.py | óptimo2/3, fase inversa, H/plano | P1/P3 |
| §11 interfaces/procedencia | audit.py, campaign.py | hashes, replay, errores, archivos | sources.zip, manifest.json, raw |
| §12 E-A–E-D | campaign.py, reporting.py | puerta de conformidad y cobertura | tablas, IC y reporte |
| Plan0.1 P5, extensión clásica | poisson_experiments.py | stencil independiente, SPD, equivalencia, ordenh² | input/reference/solution, iteraciones |

Cada función mantiene su contrato en docstrings y pruebas. Los archivos anteriores
son relativos a `src/trinity/qcd`; las pruebas están en `tests/test_qcd_*.py`.
Los nombres y cantidades efectivas de tests se obtienen del JUnit de cada corrida.

## Convención de registros y cambios de orquestación

En los resultados exactos de P3/P4, `shots_total=0` registra que no se ejecutaron
shots; P1/P2/P5 usan `null` cuando el contador de shots no aplica. Esta diferencia
de serialización no representa muestreo cuántico ni una diferencia del operador
matemático. Los análisis no utilizan ese campo para estimar precisión o coste.

La campaña de 2026-11-11 conserva las fuentes científicas originales en su
archivo congelado. Tras un bloqueo temporal de reemplazo de archivos en Windows,
se añadieron reintentos acotados a la escritura del orquestador; la recuperación
del último estado completado y sus hashes está en `recovery_20261111.json`.
El cierre agrupa cinco reproducciones seleccionadas para verificar las fuentes
una sola vez; cada trabajo conserva su ejecución y comparación independiente.
Los cambios posteriores de presentación o auditoría no sustituyen observaciones
ni reentrenan los modelos de la campaña original.
