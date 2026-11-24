# trinity-architecture-v0.2

Etapa: all.
Aceptada: True; regresión: True.
Comprobaciones: 750; fallidas: 0.

| Hito | Estado |
| --- | --- |
| legacy-H1-H4 | verified |
| A2-primary | verified |
| A2-order | verified |
| A2-relations | verified |
| A2-cancel | verified |
| A2-rollback | verified |
| A2-faults | verified |
| A2-forgeries | verified |
| A2-depth | verified |
| A2-benchmark | verified |

El motor recibió problemas y operandos sin respuestas esperadas. Las referencias
se calcularon fuera del motor; cada operación produjo un certificado independiente.

Conformidad con la errata: True.
La conformidad literal de las fuentes originales sigue siendo false; se conservan
las discrepancias de 259/229, 3r/4r y XY/XZ. La mediación de la envolvente es una
política experimental explícita; no crea progenitura ficticia.

## Flujos aritméticos

Malla canónica: True; contratos iguales: True.
Tiempos incluyen preparación, validación, trazas y cierre. Memoria Python, no RSS.
Cada arquitectura ejecuta el mismo DAG; los mensajes son admisiones reales en colas.

| N | Modelo | Fallos | Mediana (s) | p05 (s) | p95 (s) | Mensajes |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 16 | graph | 0 | 0.00203475 | 0.00191646 | 0.00224026 | 20 |
| 16 | hierarchy | 0 | 0.00258505 | 0.00239575 | 0.00280717 | 40 |
| 16 | trinity | 0 | 0.0248405 | 0.0235578 | 0.0267195 | 118 |
| 64 | graph | 0 | 0.0059358 | 0.0057457 | 0.00673145 | 68 |
| 64 | hierarchy | 0 | 0.0072971 | 0.00695767 | 0.0079723 | 136 |
| 64 | trinity | 0 | 0.0927882 | 0.0903559 | 0.145765 | 430 |
| 256 | graph | 0 | 0.0212657 | 0.0209232 | 0.0321347 | 260 |
| 256 | hierarchy | 0 | 0.025783 | 0.0250539 | 0.0330766 | 520 |
| 256 | trinity | 0 | 0.575923 | 0.562466 | 0.700405 | 1678 |

## Límites

- local deterministic arithmetic; no learned decomposition
- automatic geometry restricted to R1-compatible pairs
- session memory and logical permissions, not process isolation
- no quantum transfer, distributed transport or utility advantage claim

El cierre se refiere a esta arquitectura local y sus políticas versionadas.
Permanecen pendientes aprendizaje, centroides generales, R2/QG1, persistencia
tras reinicio, transporte distribuido y fidelidad del renderer visual.

[Comprobaciones](report.json) · [Regresión](regression.json) ·
[Mensajes, certificados y estados](evidence.zip) · [Fuentes exactas](sources.zip) ·
[Procedencia y hashes](manifest.json)
