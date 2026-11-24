# Índice de evidencias de la auditoría editorial

Revisión: 14–15 de noviembre de 2026 (America/Mexico_City). Corte científico TU: 2026-11-14T17:29:47.947030Z. El nombre del directorio conserva la fecha del corte. Este índice se inició antes de redactar las matrices y se amplió con los contrastes de procedencia. La auditoría no ejecutó campañas, entrenamiento, solvers ni regresiones.

## Regla de procedencia

Los identificadores E y TU que se definen aquí conectan las afirmaciones de los otros nueve documentos con fuentes concretas. Un documento de propuesta no acredita implementación; un test no acredita ventaja; un manifiesto aceptado acredita el contrato de esa campaña, no originalidad. El árbol contiene cambios previos y archivos sin versionar. Las fuentes congeladas de cada campaña prevalecen sobre el HEAD `6a37ad15990efbdc40d40ea8dc40c9b2a42a5ee1`.

## Inventario inicial

| ID | Fuente | Qué se examina |
|---|---|---|
| E01 | [Diseño físico](../../docs/diseno_fisico.md) | Correspondencia geométrica, operadores 2Q/3Q, hipótesis de acoplamiento y límites. |
| E02 | [Protocolo R1](../../docs/Trinity_Protocolo_Recursividad_R1_v0_1.md) | Fórmula de lente, centroide, holgura y prueba de contención; 28 casos deterministas. |
| E03 | [Investigación de estructura](../../docs/Trinity_Investigacion_Estructura_Optima_v0_1.md) | §§4–5: SOCP, contraejemplos, contracción, conservación y afinidad compilada. |
| E04 | [Poisson v0.3](../../docs/Trinity_Resultado_Poisson_v0_3.md) | Resultado negativo, criterio selectivo y control con mismo trabajo. |
| E05 | [Poisson v0.4](../../docs/Trinity_Resultado_Escalabilidad_v0_4.md) | Escalado serial, estancamiento y aceptación derivada. |
| E06 | [Poisson v0.5–v0.6](../../docs/Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md) | Optimización interna, autonomía regional y ausencia de ventaja frente al plano. |
| E07 | [Poisson localizado](../../docs/Trinity_Resultado_Poisson_Localizado.md) | Crecimiento nativo selectivo desfavorable. |
| E08 | [SID](../../docs/Trinity_Protocolo_SID_v0_1.md) | Épocas, procedencia, autoridad, publicación y rutas. |
| E09 | [SID+CRC](../../docs/Trinity_SID_CRC_v0_2.md) | Campo conservativo, ranking, costes, adaptación y límites. |
| E10 | [Programa SID/CRC](../../results/sid_crc_v0_2_program_run01/program.json) | Estado canónico histórico y campañas nativas. |
| E11 | [Formalización QCD](../qcd/v0.3.0/formalizacion.qmd) | GEO, REL, DIN; definiciones frente a propuestas. |
| E12 | [Interferencia y aprendizaje](../qcd/v0.3.0/sections-07-13.qmd) y [anexo D](../qcd/v0.3.0/annexes.qmd) | INT-01–03, EJ-01, óptimo A1 y refinamiento condicionado. |
| E13 | [Campaña QCD](../../results/qcd_full_20261111/analysis/report.md) | P1–P5, resultados positivos, negativos y controles escalares. |
| E14 | [P6 histórico](../../results/p6_full_20261111_run05/report.md) | Techo del piloto y confirmación no ejecutada. |
| E15 | [Plataforma unificada](../../docs/Trinity_Plataforma_Unificada_v0_1.md) | Capacidades por dominio y ablación con información equivalente. |
| E16 | [Protocolo TU](../../experiments/tu/protocol.md) | Definiciones, hipótesis y contrastes previos. |
| E17 | [Implementación TU](../../docs/Trinity_TU_Implementacion_v0_1.md) | Separación política/dominio/validación y alcance de simulación. |
| E18 | [Catálogo de edición TU](../tu/results_20261114_v001/catalog.json) | Once bundles, hashes de fuentes y PDF de referencia. |
| E19 | [Informe TU PDF](../../output/pdf/Trinity_TU_Resultados_20261114_v007/Trinity_TU_Resultados_Al_Corte_v1.pdf) y [fuente QMD](../../output/pdf/Trinity_TU_Resultados_20261114_v007/report.qmd) | Referencia central contrastada con CSV y bundles nativos. |
| E20 | [Registro del programa](../../results/tu_main_program_20261113_v001/registry.json) | CLOSED_BY_SCOPE, 143 condiciones y corte no confirmatorio. |

## Evidencia nativa y alcance por línea

### E01–E03 — Fundamentos geométricos y cuánticos históricos

| Registro | Ubicación y selector auditable | Estado, unidad y resultado | Límite / afirmaciones asociadas |
|---|---|---|---|
| R1 aceptada | [run02/summary.md](../../results/trinity_recursion_r1_v0_1_run02/summary.md), [manifest.json](../../results/trinity_recursion_r1_v0_1_run02/manifest.json), [report.json](../../results/trinity_recursion_r1_v0_1_run02/report.json) | `accepted=true`, 28 casos, 1230 checks, cero fallos; pareja d=1: radio hijo/margen 0.25 | G01/G02. Casos deterministas, no muestra poblacional. Se leyó resumen y manifiesto; no se rehízo cuadratura. |
| Semilla/estructura | [Investigación](../../docs/Trinity_Investigacion_Estructura_Optima_v0_1.md), §§4–5 y 13; [artefacto](../../artifacts/trinity_structure_research_v0_1.json) | 259 instancias, 229 bolas, extensión 4r; K conserva masa 9 en ejemplo; testigo de pérdida de información | G02/S02. Derivaciones revisadas directamente; números del estudio histórico, no nueva ejecución. |
| Contención/contracción | R1 §1 e Investigación líneas 180–194 | Prueba triangular y cota condicional de radios | G01; demostración disponible no equivale a originalidad ni cota de número de módulos. |
| Contraejemplo múltiple | Investigación líneas 151–166 | Tetraedro lado 1.66: holgura ternas +0.04159855; cuatro −0.01653824 | No usar intersecciones de parejas/ternas como certificado general. |
| 3Q de entrelazamiento | [summary.md](../../results/trinity_3q_entanglement_v0_1_run01/summary.md), [manifest](../../results/trinity_3q_entanglement_v0_1_run01/manifest.json), [sweep.csv](../../results/trinity_3q_entanglement_v0_1_run01/sweep.csv) | `accepted=true`, 82 evaluaciones/9794 checks; AB tripartito y BA factorizado para preparación/familia declaradas | Contexto Q01, no aprendizaje ni hardware. El report de matrices de ~15 MB no se cargó completo; se leyó el resumen y el contrato. |
| Procedencia de acoplamiento | [Diseño físico](../../docs/diseno_fisico.md), «Procedencia» y «Casos»; [PDF original](../../references/Trinity_Propuesta_v0_1_1.pdf) | La asociación geometría→operador es hipótesis; cálculo de circuitos verificable | No se atribuye mecanismo físico a las esferas. La fuente original está disponible; las derivaciones operativas auditadas están en los protocolos posteriores. |

### E04–E07 — Poisson y organización regional

| Campaña / fuente nativa | Métricas y denominadores | Estado y control | Limitaciones / IDs |
|---|---|---|---|
| [v0.3 run03/report](../../results/poisson_v0_3_run03/report.json), [benchmark.csv](../../results/poisson_v0_3_run03/benchmark.csv), [manifest](../../results/poisson_v0_3_run03/manifest.json), [auditoría preservada](../../artifacts/poisson_v0_3_validation/audit.json) | 180 medidas =6 variantes×30; 6 warmups+6 perfiles; 343 incógnitas. Fija solver 1.038699 s vs HG 0.963632; visitas selectiva −3.27% | Manifest aceptado; seis controles/capacidades; criterio conjunto selectivo incumplido | G03. Informe leído, estado nativo comprobado; no replay nuevo de 74112 certificados. run01/run02 rechazadas no se mezclan. |
| [v0.4 validación derivada](../../artifacts/poisson_v0_4_regional_validation/validation.json), [resumen CSV](../../artifacts/poisson_v0_4_regional_validation/summary.csv), [manifest bruto](../../results/poisson_v0_4_regional_run02/manifest.json) | 1344 intentos/1260 medidas, 42 configuraciones; HG/T mismo trabajo. T/HG fijo 1.296/1.165/1.031/1.003 | Derivado `accepted=true`, enlaza hash bruto; 42 replays deterministas conservados | G03. Manifiesto bruto anterior a auditoría no debe corregirse. Medidas repetidas de pocas PDE; no ley asintótica. |
| [v0.5–v0.6 validación](../../artifacts/trinity_optimization_run01_validation.json), [summary.json](../../artifacts/trinity_optimization_run01_summary.json), [CSV](../../artifacts/trinity_optimization_run01_summary.csv), [manifest](../../results/trinity_optimization_run01/manifest.json) | 3264 intentos, 3060 medidas, 102 configuraciones. V0.5 fijo razones 0.731/0.588 (31³/63³); RSS relativo 1.012/1.049 | Aceptación derivada verdadera, 0 fallos; baseline versión v0.4 y planos equivalentes | G03/G04. `accepted=false` bruto es estado previo. No confundir mejora interna con ventaja arquitectónica. |
| [Localized summary](../../experiments/evidence/poisson_localized_v1/summary.json), [rows](../../experiments/evidence/poisson_localized_v1/rows.json), [manifest](../../experiments/evidence/poisson_localized_v1/manifest.json) | 30 intentos, seis configuraciones×(warmup+3 medidas+replay). Fija/full/selectiva 333/273/413 iteraciones; 7.8329055/6.8334835/14.344 s | Verificación conservada: equivalencia plana, crecimiento parcial nativo y determinismo verdaderos | G05. Una PDE 31³ elegida exploratoriamente. Menos módulos no implica menos visitas o tiempo. |
| [Adaptación nativa CRC](../../results/sid_crc_v0_2_program_run01/crc-canonical/native-adaptation/summary.json) y [manifest](../../results/sid_crc_v0_2_program_run01/crc-canonical/native-adaptation/manifest.json) | 30 medidas/configuración; 192 intentos; mismas iteraciones 333/273/413; medianas 12.38294/10.55258/22.23482 s | Fixture de coste CRC separado; equivalencia con planos conservada | G05/S06. Sesión ampliada, no nuevos problemas independientes ni predictor CRC entrenado. |
| [Comparación SciPy](../../results/scipy_localized_20261029_run01/results.json), [README](../../results/scipy_localized_20261029_run01/README.md) | 30 repeticiones de misma matriz 29791×29791; CG 2.902097 s; LU 13.485071 s | Referencia externa con residuos válidos; LU incluye factorización | Contexto G03/G05. Tiempo solver excluye carga/conversión/validación; no comparable como end-to-end con Trinity de otra sesión. |

### E08–E10 — SID/CRC

| Registro | Métrica, n y estado | Baseline y límite | IDs |
|---|---|---|---|
| [SID summary](../../results/sid_crc_v0_2_program_run01/sid-canonical/summary.md), [benchmark](../../results/sid_crc_v0_2_program_run01/sid-canonical/benchmark.csv), [manifest](../../results/sid_crc_v0_2_program_run01/sid-canonical/manifest.json) | Canónico aceptado; 25 checks sin fallo; 10800 medidas leídas, cero `passed=false` | Full/incremental/SID; [diseño](../../experiments/sid_v0_1.md): 3 tamaños×4 formas×5 cambios×2 localidades×3 modelos×30. Incremental usa SidStore y firmas iguales. | S01/S03 |
| [CRC summary](../../results/sid_crc_v0_2_program_run01/crc-canonical/summary.md), [report](../../results/sid_crc_v0_2_program_run01/crc-canonical/report.json), [benchmark](../../results/sid_crc_v0_2_program_run01/crc-canonical/benchmark.csv) | 2700 medidas, cero fallos; correctitud/evaluación/regresión verdaderas; ventaja `null` | Seis modelos, 30/celda, DAG+Poisson, [contrato](../../experiments/crc_v0_2.md). CPU/fases solapables, RSS de vida del proceso | S02/S03/S04/S06 |
| [Programa](../../results/sid_crc_v0_2_program_run01/program.json) | `status=complete`, `accepted=true`; crc-behavior, sid-canonical, crc-canonical pasaron | No cambio de política por defecto; una sesión no son 30 sesiones | S01–S06 |
| [SidStore](../../src/trinity/sid/store.py), líneas 224–342; [CRCPlanner](../../src/trinity/crc/policy.py), líneas 17–80 | Inspección de publicación y ranking; grafo confirma callers desde engine/cache/tests | Guardas locales y firmas completas; no prueba formal total ni durabilidad | S01/S02; código actual no sustituye snapshots históricos |

Las semillas compartidas entre controles/condiciones no convierten 10800 filas en 10800 workloads independientes. Los CSV canónicos se verificaron para conteo/estados; no se generaron IC nuevos de todas sus celdas.

### E11–E13 — Formalización y campaña QCD

| Registro | Selector / resultado | Unidad, control, estado y límite |
|---|---|---|
| [Formalización](../qcd/v0.3.0/formalizacion.qmd), líneas 179–280; [secciones 7–13](../qcd/v0.3.0/sections-07-13.qmd), líneas 1–48 y 169–197; [anexo D](../qcd/v0.3.0/annexes.qmd), líneas 85–124 | REL-02, DIN-01/02, INT-01/02/03, EJ-01; derivaciones inspeccionadas | Q01/Q02. Demostraciones en modelos finitos y refinamiento condicional; no originalidad automáticamente. |
| [Manifest QCD](../../results/qcd_full_20261111/manifest.json), [summary](../../results/qcd_full_20261111/analysis/summary.json), [coverage](../../results/qcd_full_20261111/analysis/coverage.csv) | `complete`, 1125 jobs: P1=59, P2=100, P3=330, P4=200, P5=436; 5975 filas, cero inválidas | Jobs agrupan brazos/inicializaciones; no equivalen a n estadístico. Simulación clásica. |
| [runs.csv](../../results/qcd_full_20261111/analysis/runs.csv), [aggregates](../../results/qcd_full_20261111/analysis/aggregates.csv), [paired_contrasts](../../results/qcd_full_20261111/analysis/paired_contrasts.csv) | P1 beta joint-C2 regret 0.0000576611895 vs fijo 0.0149995383; P2 beta Brier 0.2484343056 vs 0.2436951752; XOR 0.2362978993 vs 0.2533953290 | Q03/Q04. n=10 datasets/familia, cinco inicializaciones anidadas; 11 medias relevantes reagregadas por dataset en esta auditoría. IC nativos exploratorios sin multiplicidad. |
| [Informe QCD §§P3/P4](../../results/qcd_full_20261111/analysis/report.md) y mismos CSV | P3 memoria 0.656163 vs 0.473003 sin memoria en b32/TTL16; H/plano calidad igual 11/11 estratos; P4 igual 20/20 | Q05. n=30 trayectorias de 256 episodios; P4 n=10 familias/biblioteca, 20 solicitudes anidadas. Se revisaron tablas/contrastes, no todas las trazas. |
| Informe QCD §P5 y [protocolo](../../experiments/qcd/README.md) | n63 localized Jacobi 3.03267 s, flat_coarse 5.35467, h_coarse 6.36882 | G03/contexto Q. Cinco tiempos de una PDE; precondicionamiento/corrección clásicos, no solver cuántico. |
| [Trazabilidad QCD](../../experiments/qcd/traceability.md), [recovery](../../results/qcd_full_20261111/recovery_20261111.json) | Congelación de fuentes y recuperación del orquestador por bloqueo Windows | No reentrenamiento retrospectivo; cambios de presentación no sustituyen observaciones. |

### E14/E21 — Integración histórica previa a TU

**E14:** [P6 run05/report.md](../../results/p6_full_20261111_run05/report.md), [analysis.json](../../results/p6_full_20261111_run05/analysis.json), [power_gate](../../results/p6_full_20261111_run05/power_gate.json), [independent_review](../../results/p6_full_20261111_run05/audit/independent_review.json). Estado `exploratory_complete`, no confirmatorio, 4320 jobs piloto +360 estrés y 18720 filas con warmups/repeticiones. Los contrastes de piloto F1–F5 usan 60 mundos (12/familia), no 18720 réplicas. Todos los casos solucionables llegaron a éxito 1; puerta `pilot_ceiling_or_floor`. 360 reejecuciones preseleccionadas históricas coincidieron. QCD cambió 708/936 propuestas; T-noG/T-noH conservaron hashes en 936 pares. El monitor ambiental quedó parcial; cada supervisor preservó su muestreo. Q04/U03. No se reejecutó esa revisión; los planes de ~113 MB y eventos de ~204 MB no se cargaron.

**E21:** [Verificación de unificación](../../docs/Trinity_Unificacion_Verificacion_v0_1.md), [manifest factorial](../../results/platform_factorial_v0_1_run01/manifest.json), [catálogo pequeño](../../experiments/platform/evidence.json). `exploratory_complete`, 16 variantes factoriales, dos mundos, 32 mediciones+32 warmups, 32 replays, 16 pares de topología/esferas con igual hash lógico y 720 reutilizaciones. U01/U02. Techo de éxito, modelos de conformidad sin entrenamiento; no prueba poblacional con n=2. Correcciones posteriores y 66 pruebas dirigidas no sustituyen la regresión de 673 del snapshot original.

## E15–E20 — Informe central y programa TU

El PDF central **sí está disponible**. Se extrajo su texto con `pdftotext -layout`, se contrastó con su QMD y se inspeccionó visualmente el montaje conservado de páginas 13–18. No se modificó ni recompuso el PDF. SHA-256 verificado:

`6ddcc55ebbd97b020ff4593415e9258dcba5e485c708fb9b87f0dfa89eca0575`.

La edición es `TU-results-cut-20261114-v001`, build 7; su ruta termina en `Trinity_TU_Resultados_20261114_v007`. No confundir versión del título PDF con número de build. Catálogo: aprobación científica/editorial humanas pendientes y `accepted=false`; eso no invalida los estados técnicos `COMPLETED` de las campañas. Respaldo externo `NOT_VERIFIED`.

### Mapa exacto de las once principales

Raíz común [campaigns](../../results/tu_main_program_20261113_v001/campaigns). Cada enlace de la tabla apunta al `analysis/v001/analysis.json` nativo; dentro del mismo bundle están `manifest.json`, `config.json`, `preregister.json`, `source.json`, `audit.json`, `replay/replay.json` y `analysis/v001/attempts.csv`. Los IDs completos evitan ambigüedad con pilotos/revisiones.

| Alias | ID/archivo nativo | Tamaño/familia | Controles admitidos | Intentos totales / medidas | Afirmaciones |
|---|---|---|---:|---:|---|
| TU01-L | [TU-P01-32-layered-e45fe2b9c7](../../results/tu_main_program_20261113_v001/campaigns/TU-P01-32-layered-e45fe2b9c7/main/analysis/v001/analysis.json) |32/layered|6|720/540|S04|
| TU01-F | [TU-P01-32-fork-9cbd86928b](../../results/tu_main_program_20261113_v001/campaigns/TU-P01-32-fork-9cbd86928b/main/analysis/v001/analysis.json) |32/fork|6|720/540|S04|
| TU01-R | [TU-P01-32-reconvergent-0e592b5e85](../../results/tu_main_program_20261113_v001/campaigns/TU-P01-32-reconvergent-0e592b5e85/main/analysis/v001/analysis.json) |32/reconvergent|6|720/540|S04|
| TU02 | [TU-P02-1000-layered-7592de4856](../../results/tu_main_program_20261113_v001/campaigns/TU-P02-1000-layered-7592de4856/main/analysis/v001/analysis.json) |1000/layered, integer|6|720/540|S03|
| TU03-A | [TU-P03-4-additive-f853b8c7bb](../../results/tu_main_program_20261113_v001/campaigns/TU-P03-4-additive-f853b8c7bb/main/analysis/v001/analysis.json) |4/additive|5|600/450|Q04|
| TU03-B | [TU-P03-B-4-additive-70b91e9eea](../../results/tu_main_program_20261113_v001/campaigns/TU-P03-B-4-additive-70b91e9eea/main/analysis/v001/analysis.json) |4/additive|5|600/450|Q03/Q04|
| TU04-A | [TU-P04-A-64-uniform-6314f09492](../../results/tu_main_program_20261113_v001/campaigns/TU-P04-A-64-uniform-6314f09492/main/analysis/v001/analysis.json) |64/uniform|4|480/360|G06|
| TU04-B | [TU-P04-B-64-sparse-f7cd7bb50e](../../results/tu_main_program_20261113_v001/campaigns/TU-P04-B-64-sparse-f7cd7bb50e/main/analysis/v001/analysis.json) |64/sparse|2|240/180|G06|
| TU05 | [TU-P05-8-low-3fa45e8b80](../../results/tu_main_program_20261113_v001/campaigns/TU-P05-8-low-3fa45e8b80/main/analysis/v001/analysis.json) |8/low|5|600/450|S04|
| TU06 | [TU-P06-100-mild-fe25ca0335](../../results/tu_main_program_20261113_v001/campaigns/TU-P06-100-mild-fe25ca0335/main/analysis/v001/analysis.json) |100/mild|6|720/540|S05|
| TU07 | [TU-T07-50-low-6459ffb6ec](../../results/tu_main_program_20261113_v001/campaigns/TU-T07-50-low-6459ffb6ec/main/analysis/v001/analysis.json) |50 base+12 llegadas/low|8|960/720|U03/U04|

**Denominador común:** 30 instancias por condición/control, tres repeticiones medidas y un calentamiento. Todas las once principales tienen `COMPLETED`, intentos `COMPLETED_VALID`, auditoría y replay aprobados en sus registros. El replay es `one_per_condition`, primera repetición medida de una instancia/control: **59 trabajos seleccionados**, no 5310 ni 7080 reejecutados. Esta auditoría leyó esos registros; no lanzó replay. A/B de QCD pueden compartir escenarios. La suma de las instancias entre condiciones no debe presentarse automáticamente como mundos independientes.

Fuentes ejecutadas del catálogo: P02 `d13693a337cab79c376408a9070c191f66bd032d7d035c66012624eb80131588`; P01 `920109f666dc32e5ddb116302af2fcce8f5b6287238f66683a463d7df9cc3207`; restantes `2b495292755047dde0a701116e2e34e45568f33e9ef837f317997adef847b5b7`. No usar el HEAD único para atribuir todas esas observaciones.

### Selectores de cifras centrales

| Afirmación | Fuente y clave de selección | Valor / control / n | Limitación |
|---|---|---|---|
| Ahorro P02 | [summary.csv](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/summary.csv), condition TU02, metric `evaluations` | full 21000; dirty/memo/SID/SID+CRC 20373.3333; n=30 | 20 updates anidados; ahorro 2.9841%, no speedup |
| Coste P02 | Mismo CSV, `wall_s`, control sid/full |18.547/0.62391 s; razón descriptiva 29.728| Tiempo proceso, distinto de `update_s` y de CPU |
| QCD TU | Mismo CSV, TU03-B, `regret` | qcd=scalar 0.031105; linear 0.93522; heuristic 0.21631; softmax 0.58978; n=30 | Modelo/entrenamiento distintos; no ventaja cuántica |
| Cobertura | Mismo CSV, TU04-A, `amortized_query_s` | scan 169.93; bvh 36.725; compiled 19.534; region_map 6.9961 µs; n=30 | Incluye construcción/mantenimiento, excluye oráculo; tabla compilada no es índice universal |
| Recuperación | Mismo CSV TU06, `wasted_work`, `recovery_ticks`, `wall_s`; [censura](../../output/pdf/Trinity_TU_Resultados_20261114_v007/tables/censura.qmd) |195→77.5667 trabajo; 85.5333→18.1 ticks restart→SID+CRC; n=30 | Eventos recuperados 54/52, 0 censurados en primera repetición; otras poblaciones/niveles de fallo no medidos |
| Éxito T07 | [coverage](../../results/tu_main_program_20261113_v001/campaigns/TU-T07-50-low-6459ffb6ec/main/analysis/v001/coverage.csv), `success_rate` |0 en cada uno de ocho brazos, n=30 escenarios/brazo| Validez contractual sí; objetivo global no |
| Utilidad T07 | Summary, TU07 `utility`/`policy_s` |C2 134.3 y 14.305 ms; C6 124.83 y 98.363 ms| Utilidad al horizonte, no condicionada a resolver |
| Interacción T07 | Análisis nativo TU07, `interactions`, metric utility |−20.8750701654; IC [−31.1172681,−11.2549043]; n=30 | Exploratoria `primary=false`; ranking secuencial; 22 negativas/8 positivas en recomposición ligera |
| Multiplicidad | [program-comparisons.json](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/program-comparisons.json), `program_p_holm` | C6−B0 utilidad pHolm=1; C2−B0 0.0127987| Familia original incluye contrastes sin datos; no corregir solo las once condiciones |
| Actividad | [14-intervencion.csv](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/14-intervencion.csv) | C6 medias: 223.6 inferencias, 19358 predicados geométricos, 4 crecimientos; primera repetición/instancia| Conteos anidados; no incremento gratuito de capacidad física |

### Estado del programa, cierre y conservación

- [Registry](../../results/tu_main_program_20261113_v001/registry.json): `CLOSED_BY_SCOPE`, 143 filas. [Report-scope](../../results/tu_main_program_20261113_v001/scope-closure/report-scope.json) y [closure](../../results/tu_main_program_20261113_v001/scope-closure/closure.json) conservan la decisión. El catálogo clasifica 11 principales, 1 piloto complementario y 131 sin ejecución. La parada fue posterior a observar disponibilidad, no confirmatoria preregistrada.
- Piloto complementario `TU-P01-1000-layered-62d9205c13`: 100 intentos válidos, 5 instancias y cinco controles admitidos, tres medidas+warmup; 9262.9550899 s de manifiesto. No añadirlo a principales ni usarlo para afirmar escalabilidad.
- [Pilotos v002](../../docs/Trinity_TU_Pilotos_20261113_v002.md): 940 intentos iniciales, 933 válidos y 7 TIMEOUT MILP; no se borran por éxito de las principales posteriores. El ajuste del horizonte MILP fue una revisión documentada con nuevas fuentes/pilotos, no imputación retrospectiva de óptimos.
- [Software verification](../../results/tu_main_program_20261113_v001/software-verification.json) y [JUnit](../../results/tu_main_program_20261113_v001/verification/junit.xml): regresión histórica de 740 tests, ligada al snapshot. Esta auditoría no ejecutó pytest ni suma esos tests al n experimental.
- [Programa principal](../../docs/Trinity_TU_Programa_Principales_v0_1.md): IC de 10000 remuestreos por instancia, cocientes en escala log, Holm por familia original; exponentes requieren tamaños comparables y no se denominan Big O.

## Verificaciones realizadas en esta auditoría

Código reproducible de lectura: [verificar_evidencia.py](verificaciones/verificar_evidencia.py). Salidas: [auditoria_ligera.json](verificaciones/auditoria_ligera.json), [617 medias verificadas](verificaciones/tu_medias_verificadas.csv), [hashes de insumos](verificaciones/hashes_insumos.json). La comprobación de enlaces, tablas e integridad final queda en [validacion_documental.json](verificaciones/validacion_documental.json), generada por [validar_documentos.py](verificaciones/validar_documentos.py).

1. Reagregación independiente de 5310 filas de CSV nativos: media de tres repeticiones dentro de cada instancia, seguida de media entre 30 instancias. Coinciden las 617 medias/denominadores del resumen editorial, tolerancia relativa 1e−10 y absoluta 1e−12. No se ejecutó el generador original de informes.
2. Contraste de 59 registros crudos, uno por control admitido/condición, siempre instancia 0/repetición 0: job, primary metrics disponibles, correct/success, hash lógico y tiempo del supervisor. Todos coinciden con el CSV. B2 unsupported se mantiene excluido del muestreo, sin tratarlo como fallo.
3. Conteo de 7080 intentos nativos, 1770 warmups por diferencia y 5310 medidas; auditoría/replay históricos conformes con alcance explícito.
4. Reconstrucción de tiempos: manifiestos 10.5726700952 h; runners 10.6112928446 h, estos últimos coinciden con el informe. Fronteras distintas, no una inconsistencia. No se suman ambos.
5. Reagregación streaming de 11 medias P1/P2 QCD por dataset y verificación de conteos canónicos SID 10800/CRC 2700 sin fallos.
6. Recomposición de diferencia de diferencias T07 desde celdas de instancia: −20.8750701654; 22 negativas, 8 positivas. IC y p se citan del análisis nativo; no se simularon datos ni se rehízo una campaña.
7. Comparación byte a byte de cuatro archivos vivos con snapshot T07: `platform/tu/policies.py`, `selection.py`, `analysis.py` y `sid/store.py`; coinciden. La interpretación del ranking secuencial no depende de atribuir código futuro a resultados pasados.
8. Hash del PDF coincide con catálogo. Los insumos registrados conservaron sus hashes durante la verificación. Se verifica presencia de enlaces de los documentos nuevos al cierre.

**Alcance honesto:** revisión de todas las líneas científicas y campañas relevantes localizadas, con lectura selectiva orientada por manifiestos, protocolos y resúmenes. No es una revalidación byte a byte de todos los archivos grandes, una ejecución de todas las pruebas, una demostración formal del software ni una certificación externa de reproducibilidad. Archivos ZIP voluminosos, matrices completas, eventos masivos y snapshots duplicados se consultaron por índices/metadatos salvo comprobaciones concretas. Las 59 muestras crudas no sustituyen una auditoría exhaustiva de todos los intentos; el informe conserva además auditorías históricas no reejecutadas.

## Evolución y discrepancias documentales que deben preservarse

| Etapa | Evidencia fechada / revisión | Consecuencia para el manuscrito |
|---|---|---|
| Núcleo verificable inicial | Git 05ae8bb, 17 oct 2026; diseño físico | Modelo geométrico 2Q/3Q separado del motor clásico |
| Costes regionales | Git 4c1c2ea, 20 oct 2026; E04–E07 | Cambios de kernels y fronteras temporales impiden ratios ingenuos entre versiones/sesiones |
| SID y CRC | Git f296e4f y 5b1a125; protocolos v0.1/v0.2 | La lista inicial de extensiones pendientes queda históricamente correcta; v0.2 incorpora algunas |
| Formalización QCD y campaña | Git 9ff1053/763042f; formalización 0.3.0 y protocolo 0.2.0 | Versiones de documento, paquete y campaña son distintas |
| P6 | Git 7c03567; E14 | Confirmación bloqueada por techo, no por falta de archivos |
| Unificación y TU | Documentación 12–14 nov; archivos sin versionar en árbol observado | HEAD 6a37ad1 no captura fuentes TU; usar hashes/snapshots por campaña |
| Informe al corte | Catálogo build 7 y cierre por alcance | Aceptación editorial humana pendiente no equivale a campaña fallida; ejecución completa de 11 no equivale al programa de 143 condiciones |

La bibliografía externa y sus límites de acceso se conservan en [07](07_Estado_Del_Arte_Pendiente.md). Todo vacío de evidencia debe quedar identificado como tal; una referencia pendiente no se presenta como literatura ya revisada.
