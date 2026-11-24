# Trinity TU-0.1 — pilotos y preparación de principales, revisión 2

**Cierre actualizado:** la regresión completa aprobó 721 pruebas tras corregir
una carrera del verificador histórico. Los pilotos iniciales suman 940 intentos
(incluidos 235 calentamientos): 933 válidos y siete TIMEOUT del MILP de P01.
Ocho configuraciones principales quedan preparadas; no se ejecutó ninguna.
La cobertura sigue limitada al primer tamaño/familia de cada perfil.


Se ejecutaron los perfiles piloto iniciales existentes y P03-B después de A. Cada condición tiene cinco instancias, tres repeticiones medidas y un calentamiento separado. Los controles comparten instancias; sus repeticiones no se cuentan como nuevas unidades independientes.

La cobertura se limita al primer tamaño y familia de cada perfil. Las restantes familias y escalas siguen pendientes de pilotos propios; no se extrapolan resultados ni exponentes de escalabilidad.

Replay comprueba la primera repetición medida de una instancia por condición/control, según `one_per_condition`; no repite cada intento. En P01 sólo incluye resultados válidos. Auditoría de integridad y cobertura experimental son dimensiones diferentes.

## Estado experimental

| Piloto | Tamaño/familia | Estados de intentos (incluye calentamiento) | Auditoría | Replay | Principal preparada |
|---|---|---|---|---|---|
| TU-P03 | [4]/['additive'] | {'COMPLETED_VALID': 100} | True | True | True |
| TU-P03-B | [4]/['additive'] | {'COMPLETED_VALID': 100} | True | True | True |
| TU-P04-A | [64]/['uniform'] | {'COMPLETED_VALID': 80} | True | True | True |
| TU-P04-B | [64]/['sparse'] | {'COMPLETED_VALID': 40} | True | True | True |
| TU-P05 | [8]/['low'] | {'COMPLETED_VALID': 100} | True | True | True |
| TU-P06 | [100]/['mild'] | {'COMPLETED_VALID': 120} | True | True | True |
| TU-T07 | [50]/['low'] | {'COMPLETED_VALID': 160} | True | True | True |
| TU-P01 | [32]/['layered'] | {'COMPLETED_VALID': 113, 'TIMEOUT': 7} | True | True | False |
| TU-P02 | [1000]/['layered'] | {'COMPLETED_VALID': 120} | True | True | True |

## Principales y presupuestos

No se ejecutaron campañas principales. Las configuraciones preparadas conservan controles, modelos, pesos y contrastes fijados antes de observar los pilotos; requieren 30 instancias y tres repeticiones.

| Piloto | Preparada | Proyección oficial, h | Sensibilidad por sobrecoste cuadrático, h |
|---|---|---:|---:|
| TU-P03 | True | 1.35 | 5.37 |
| TU-P03-B | True | 1.71 | 6.19 |
| TU-P04-A | True | 1.10 | 4.43 |
| TU-P04-B | True | 0.38 | 1.84 |
| TU-P05 | True | 1.46 | 5.42 |
| TU-P06 | True | 1.86 | 6.67 |
| TU-T07 | True | 2.29 | 8.98 |
| TU-P01 | False | 3.76 | 8.48 |
| TU-P02 | True | 5.41 | 12.30 |

Las proyecciones son estimaciones de viabilidad, no garantías. El segundo escenario conserva el coste observado de gestión y explora su crecimiento cuadrático al multiplicar por seis los intentos. Los límites efectivos siguen siendo 24 h/16 GiB, con reserva de auditoría. Las principales deben lanzarse desde las fuentes congeladas del piloto para conservar su identidad aunque este informe cambie la documentación del árbol vivo.

## Resultados, límites y siguientes pasos

- P01: los 120 intentos incluyen siete TIMEOUT del MILP. Sólo dos de las cinco instancias tienen las tres repeticiones MILP válidas; su media condicionada no se compara como si tuviera la misma cobertura que los otros controles. Se mantiene el límite de 60 s y la principal pendiente, sin retirar el control ni imputar un óptimo.
- P03-A: la diferencia numérica media coherente/escalar fue 3.77e-16, por debajo de 1e-10. En P03-B ambos obtuvieron el mismo regret medio por episodio (0.01998), frente a 1.01468 lineal, 0.22039 heurístico y 0.68490 softmax, en esta familia aditiva y tamaño cuatro. El coste completo por trabajo está dominado por el arranque del proceso; se muestra también el tiempo interno.
- P03: separar equivalencia coherente/escalar de comparación de modelos. El modelo lineal usa un entrenamiento distinto al QCD; una diferencia de regret no prueba ventaja de representación ni hardware cuántico.
- P04: distinguir tabla compilada de consultas declaradas, hash general, BVH y escaneo. Construcción y reconstrucciones están medidas; este piloto no establece escalabilidad con un solo tamaño. En P04-A/64 módulos, el coste operativo amortizado por consulta fue 367 µs para escaneo, 111 µs para BVH, 40 µs para la tabla compilada y 19 µs para region_map. Estos tiempos incluyen preparación/mantenimiento operativo y excluyen el oráculo independiente; el tiempo total del proceso figura aparte. En P04-B ambos controles conservaron el mismo coste medio de ruta (11.408).
- P05: revisar el techo de utilidad de la carga inicial antes de ampliar a congestión alta; los controles que empatan no acreditan intervención causal. Las medias fueron 34.594 para los cuatro controles operativos y 34.600 para MILP: esta carga discrimina poco.
- P06: publicar trabajo desperdiciado y recuperación por separado. Los tiempos son condicionales a recuperación observada; los registros censurados siguen disponibles. En la carga leve de 100 nodos, SID+CRC obtuvo W=115.2 y recuperación=18.6 unidades simuladas; el incremental convencional obtuvo 124.6 y 28.3; reinicio completo, 182.4 y 90.3. No hubo censura en estas instancias.
- T07: B2 continúa no soportado por encima de 12 tareas y no hay óptimo global dinámico. Las comparaciones con B0/B1 y C1–C6 admitidos son válidas, sin brecha contra un óptimo desconocido. En S50/carga baja, C2 obtuvo utilidad media 94.798, B0 91.082 y C6 90.844. C6 tuvo mayor coste de política (0.186 s frente a 0.012 s de B0); no fue la mejor configuración. Geometría y recursividad cambian conjuntamente en algunos brazos y no permiten atribución aislada. El modelo contextual T07 predice una prioridad sintética; no está validado como predictor de utilidad real.
- Priorizar nuevos pilotos en las familias y escalas anunciadas, mejorar la calibración del control lineal en una revisión separada y medir el coste de archivo/arranque antes de extrapolar costes.

## Modificaciones y conservación

Se corrigió `src/trinity/platform/tu/registry.py`: una evaluación anticipada en `setdefault` intentaba leer `correct` aun cuando el solver ya había devuelto un estado tipado. Ahora se preserva ese estado. Tres pruebas de regresión cubren TIMEOUT, OOM y UNSUPPORTED; pasaron 91 pruebas TU/plataforma y Ruff. Además, SidCache acepta una cuota explícita sin cambiar su valor histórico de 256 MiB; P02 deriva la cuota lógica de un cuarto de su presupuesto físico (4 GiB). El supervisor mantiene el límite global de 16 GiB. La instancia bloqueada pasó con 43.2 s y 151 MiB RSS, y pasaron 63 pruebas TU/SID posteriores. El núcleo QCD y el protocolo científico no se modificaron.

La corrida de desarrollo anterior se interrumpió al detectar el defecto. Sus resultados, manifiesto anterior a la cancelación y causa operativa están en `results/tu_pilots_20261113_run01/`. No se mezclan con los pilotos de la revisión corregida. La primera corrida P02 de run03 se interrumpió por history budget exhausted; su manifiesto anterior a la cancelación y sus seis fallos SID están conservados. La revisión de cuota se ejecutó completa en run04.

El catálogo de 41 métricas se conserva por trabajo; RSS/CPU se complementan con el supervisor. RSS es un pico observado por muestreo, no un máximo continuo garantizado; CPU del árbol de procesos es una cota inferior observada y conserva cobertura e intervalos de muestreo. Métricas comparativas e intervalos viven en el análisis, no se imputan a cada trabajo como cero. Los IC son exploratorios sobre cinco instancias; no hay confirmación.

Los bundles están conservados localmente. No se ha verificado un respaldo externo.

## TU-P03

Cobertura científica: 5 instancias por condición; tamaños [4], familias ['additive'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P03/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P03/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P03/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| qcd | cpu_s | 0.76875 | 5 |
| qcd | functional_equivalence_error | 3.77476e-16 | 5 |
| qcd | rss_bytes | 6.97115e+07 | 5 |
| qcd | wall_s | 1.97612 | 5 |
| qcd | worker_s | 0.0252888 | 5 |
| scalar | cpu_s | 0.7875 | 5 |
| scalar | functional_equivalence_error | 3.77476e-16 | 5 |
| scalar | rss_bytes | 6.97532e+07 | 5 |
| scalar | wall_s | 1.95261 | 5 |
| scalar | worker_s | 0.0328042 | 5 |
| linear | cpu_s | 0.777083 | 5 |
| linear | functional_equivalence_error | 3.77476e-16 | 5 |
| linear | rss_bytes | 6.9742e+07 | 5 |
| linear | wall_s | 2.20493 | 5 |
| linear | worker_s | 0.0136279 | 5 |
| heuristic | cpu_s | 0.7625 | 5 |
| heuristic | functional_equivalence_error | 3.77476e-16 | 5 |
| heuristic | rss_bytes | 6.96732e+07 | 5 |
| heuristic | wall_s | 2.05088 | 5 |
| heuristic | worker_s | 0.00741406 | 5 |
| softmax | cpu_s | 0.764583 | 5 |
| softmax | functional_equivalence_error | 3.77476e-16 | 5 |
| softmax | rss_bytes | 6.97139e+07 | 5 |
| softmax | wall_s | 2.06646 | 5 |
| softmax | worker_s | 0.0129679 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P03-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P03-B

Cobertura científica: 5 instancias por condición; tamaños [4], familias ['additive'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P03-B/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P03-B/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P03-B/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| qcd | cpu_s | 0.889583 | 5 |
| qcd | regret | 0.0199766 | 5 |
| qcd | rss_bytes | 6.98403e+07 | 5 |
| qcd | wall_s | 2.39624 | 5 |
| qcd | worker_s | 0.0428202 | 5 |
| scalar | cpu_s | 0.84375 | 5 |
| scalar | regret | 0.0199766 | 5 |
| scalar | rss_bytes | 7.51032e+07 | 5 |
| scalar | wall_s | 2.42243 | 5 |
| scalar | worker_s | 0.0388359 | 5 |
| linear | cpu_s | 0.834375 | 5 |
| linear | regret | 1.01468 | 5 |
| linear | rss_bytes | 6.98013e+07 | 5 |
| linear | wall_s | 2.3541 | 5 |
| linear | worker_s | 0.0145068 | 5 |
| heuristic | cpu_s | 0.872917 | 5 |
| heuristic | regret | 0.220395 | 5 |
| heuristic | rss_bytes | 6.97956e+07 | 5 |
| heuristic | wall_s | 2.70552 | 5 |
| heuristic | worker_s | 0.0226324 | 5 |
| softmax | cpu_s | 0.848958 | 5 |
| softmax | regret | 0.684901 | 5 |
| softmax | rss_bytes | 6.98152e+07 | 5 |
| softmax | wall_s | 2.23115 | 5 |
| softmax | worker_s | 0.0128282 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P03-B-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P04-A

Cobertura científica: 5 instancias por condición; tamaños [64], familias ['uniform'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P04-A/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P04-A/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P04-A/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| scan | amortized_query_s | 0.000367414 | 5 |
| scan | cpu_s | 1.19583 | 5 |
| scan | rss_bytes | 4.15102e+07 | 5 |
| scan | wall_s | 2.12205 | 5 |
| scan | worker_s | 1.10224 | 5 |
| bvh | amortized_query_s | 0.000110748 | 5 |
| bvh | cpu_s | 0.578125 | 5 |
| bvh | rss_bytes | 4.16244e+07 | 5 |
| bvh | wall_s | 1.61277 | 5 |
| bvh | worker_s | 0.332245 | 5 |
| compiled | amortized_query_s | 3.99309e-05 | 5 |
| compiled | cpu_s | 0.491667 | 5 |
| compiled | rss_bytes | 4.14592e+07 | 5 |
| compiled | wall_s | 1.18292 | 5 |
| compiled | worker_s | 0.119793 | 5 |
| region_map | amortized_query_s | 1.87612e-05 | 5 |
| region_map | cpu_s | 0.428125 | 5 |
| region_map | rss_bytes | 4.16408e+07 | 5 |
| region_map | wall_s | 1.165 | 5 |
| region_map | worker_s | 0.0562836 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P04-A-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P04-B

Cobertura científica: 5 instancias por condición; tamaños [64], familias ['sparse'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P04-B/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P04-B/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P04-B/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| dijkstra | cpu_s | 0.621875 | 5 |
| dijkstra | query_s | 0.0422778 | 5 |
| dijkstra | route_cost | 11.4081 | 5 |
| dijkstra | rss_bytes | 4.13565e+07 | 5 |
| dijkstra | wall_s | 1.19383 | 5 |
| dijkstra | worker_s | 0.256016 | 5 |
| hierarchical | cpu_s | 0.634375 | 5 |
| hierarchical | query_s | 0.0629668 | 5 |
| hierarchical | route_cost | 11.4081 | 5 |
| hierarchical | rss_bytes | 4.15635e+07 | 5 |
| hierarchical | wall_s | 1.22016 | 5 |
| hierarchical | worker_s | 0.28173 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P04-B-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P05

Cobertura científica: 5 instancias por condición; tamaños [8], familias ['low'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P05/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P05/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P05/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| fifo | cpu_s | 1.03021 | 5 |
| fifo | recovery_censored | 0 | 5 |
| fifo | rss_bytes | 8.34656e+07 | 5 |
| fifo | utility | 34.594 | 5 |
| fifo | wall_s | 2.54825 | 5 |
| fifo | worker_s | 0.0619664 | 5 |
| edf | cpu_s | 1.05937 | 5 |
| edf | recovery_censored | 0 | 5 |
| edf | rss_bytes | 8.34505e+07 | 5 |
| edf | utility | 34.594 | 5 |
| edf | wall_s | 2.58019 | 5 |
| edf | worker_s | 0.0553878 | 5 |
| weighted | cpu_s | 1.01042 | 5 |
| weighted | recovery_censored | 0 | 5 |
| weighted | rss_bytes | 8.33495e+07 | 5 |
| weighted | utility | 34.594 | 5 |
| weighted | wall_s | 2.50688 | 5 |
| weighted | worker_s | 0.0610007 | 5 |
| sid_crc | cpu_s | 1.03854 | 5 |
| sid_crc | recovery_censored | 0 | 5 |
| sid_crc | rss_bytes | 8.3453e+07 | 5 |
| sid_crc | utility | 34.594 | 5 |
| sid_crc | wall_s | 2.56592 | 5 |
| sid_crc | worker_s | 0.0695497 | 5 |
| milp | cpu_s | 1.55104 | 5 |
| milp | recovery_censored | 0 | 5 |
| milp | rss_bytes | 1.04766e+08 | 5 |
| milp | utility | 34.6 | 5 |
| milp | wall_s | 3.3352 | 5 |
| milp | worker_s | 0.595159 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P05-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P06

Cobertura científica: 5 instancias por condición; tamaños [100], familias ['mild'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P06/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P06/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P06/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| restart | cpu_s | 2.64792 | 5 |
| restart | recovery_censored | 0 | 5 |
| restart | recovery_ticks | 90.3 | 5 |
| restart | rss_bytes | 8.60837e+07 | 5 |
| restart | wall_s | 4.11917 | 5 |
| restart | wasted_work | 182.4 | 5 |
| restart | worker_s | 0.890792 | 5 |
| checkpoint | cpu_s | 2.84687 | 5 |
| checkpoint | recovery_censored | 0 | 5 |
| checkpoint | recovery_ticks | 33.4 | 5 |
| checkpoint | rss_bytes | 8.62508e+07 | 5 |
| checkpoint | wall_s | 4.29302 | 5 |
| checkpoint | wasted_work | 163.6 | 5 |
| checkpoint | worker_s | 0.990411 | 5 |
| incremental | cpu_s | 2.74167 | 5 |
| incremental | recovery_censored | 0 | 5 |
| incremental | recovery_ticks | 28.3 | 5 |
| incremental | rss_bytes | 8.60889e+07 | 5 |
| incremental | wall_s | 4.27399 | 5 |
| incremental | wasted_work | 124.6 | 5 |
| incremental | worker_s | 0.912235 | 5 |
| sid | cpu_s | 2.75937 | 5 |
| sid | recovery_censored | 0 | 5 |
| sid | recovery_ticks | 28.3 | 5 |
| sid | rss_bytes | 8.72677e+07 | 5 |
| sid | wall_s | 4.23119 | 5 |
| sid | wasted_work | 124.6 | 5 |
| sid | worker_s | 0.929561 | 5 |
| sid_crc | cpu_s | 2.80729 | 5 |
| sid_crc | recovery_censored | 0 | 5 |
| sid_crc | recovery_ticks | 18.6 | 5 |
| sid_crc | rss_bytes | 8.73095e+07 | 5 |
| sid_crc | wall_s | 4.27349 | 5 |
| sid_crc | wasted_work | 115.2 | 5 |
| sid_crc | worker_s | 0.976465 | 5 |
| sid_no_reuse | cpu_s | 2.73958 | 5 |
| sid_no_reuse | recovery_censored | 0 | 5 |
| sid_no_reuse | recovery_ticks | 28.3 | 5 |
| sid_no_reuse | rss_bytes | 8.72896e+07 | 5 |
| sid_no_reuse | wall_s | 4.24101 | 5 |
| sid_no_reuse | wasted_work | 124.6 | 5 |
| sid_no_reuse | worker_s | 0.913735 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P06-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-T07

Cobertura científica: 5 instancias por condición; tamaños [50], familias ['low'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-T07/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-T07/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-T07/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| B0 | cpu_s | 1.24479 | 5 |
| B0 | policy_s | 0.0119536 | 5 |
| B0 | recovery_censored | 0 | 5 |
| B0 | rss_bytes | 8.45106e+07 | 5 |
| B0 | utility | 91.0819 | 5 |
| B0 | wall_s | 2.69182 | 5 |
| B0 | worker_s | 0.290506 | 5 |
| B1 | cpu_s | 1.23646 | 5 |
| B1 | policy_s | 0.0104796 | 5 |
| B1 | recovery_censored | 0 | 5 |
| B1 | rss_bytes | 8.44855e+07 | 5 |
| B1 | utility | 84.6667 | 5 |
| B1 | wall_s | 2.66784 | 5 |
| B1 | worker_s | 0.25462 | 5 |
| C1 | cpu_s | 1.34271 | 5 |
| C1 | policy_s | 0.0167343 | 5 |
| C1 | recovery_censored | 0 | 5 |
| C1 | rss_bytes | 8.49363e+07 | 5 |
| C1 | utility | 84.6667 | 5 |
| C1 | wall_s | 3.12148 | 5 |
| C1 | worker_s | 0.408102 | 5 |
| C2 | cpu_s | 1.3125 | 5 |
| C2 | policy_s | 0.0298574 | 5 |
| C2 | recovery_censored | 0 | 5 |
| C2 | rss_bytes | 8.50761e+07 | 5 |
| C2 | utility | 94.7976 | 5 |
| C2 | wall_s | 2.8478 | 5 |
| C2 | worker_s | 0.401422 | 5 |
| C3 | cpu_s | 1.27604 | 5 |
| C3 | policy_s | 0.0295006 | 5 |
| C3 | recovery_censored | 0 | 5 |
| C3 | rss_bytes | 8.53956e+07 | 5 |
| C3 | utility | 88.0234 | 5 |
| C3 | wall_s | 2.69024 | 5 |
| C3 | worker_s | 0.31197 | 5 |
| C4 | cpu_s | 1.29167 | 5 |
| C4 | policy_s | 0.040911 | 5 |
| C4 | recovery_censored | 0 | 5 |
| C4 | rss_bytes | 8.54606e+07 | 5 |
| C4 | utility | 93.747 | 5 |
| C4 | wall_s | 2.71786 | 5 |
| C4 | worker_s | 0.342853 | 5 |
| C5 | cpu_s | 1.40729 | 5 |
| C5 | policy_s | 0.150505 | 5 |
| C5 | recovery_censored | 0 | 5 |
| C5 | rss_bytes | 8.57235e+07 | 5 |
| C5 | utility | 92.297 | 5 |
| C5 | wall_s | 2.88262 | 5 |
| C5 | worker_s | 0.458896 | 5 |
| C6 | cpu_s | 1.42708 | 5 |
| C6 | policy_s | 0.186312 | 5 |
| C6 | recovery_censored | 0 | 5 |
| C6 | rss_bytes | 8.59354e+07 | 5 |
| C6 | utility | 90.8436 | 5 |
| C6 | wall_s | 2.96035 | 5 |
| C6 | worker_s | 0.514476 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-T07-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P01

Cobertura científica: 5 instancias por condición; tamaños [32], familias ['layered'].

[Manifiesto](../results/tu_pilots_20261113_run03/TU-P01/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run03/TU-P01/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run03/TU-P01/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| fifo | cpu_s | 1.11458 | 5 |
| fifo | makespan | 128.4 | 5 |
| fifo | recovery_censored | 0 | 5 |
| fifo | rss_bytes | 8.3628e+07 | 5 |
| fifo | wall_s | 2.86787 | 5 |
| fifo | worker_s | 0.121266 | 5 |
| critical | cpu_s | 1.16667 | 5 |
| critical | makespan | 123.4 | 5 |
| critical | recovery_censored | 0 | 5 |
| critical | rss_bytes | 8.36728e+07 | 5 |
| critical | wall_s | 3.21791 | 5 |
| critical | worker_s | 0.167853 | 5 |
| successors | cpu_s | 1.03958 | 5 |
| successors | makespan | 126.6 | 5 |
| successors | recovery_censored | 0 | 5 |
| successors | rss_bytes | 8.36144e+07 | 5 |
| successors | wall_s | 2.72141 | 5 |
| successors | worker_s | 0.0958184 | 5 |
| sid | cpu_s | 1.08333 | 5 |
| sid | makespan | 123.4 | 5 |
| sid | recovery_censored | 0 | 5 |
| sid | rss_bytes | 8.38055e+07 | 5 |
| sid | wall_s | 2.72059 | 5 |
| sid | worker_s | 0.110013 | 5 |
| sid_crc | cpu_s | 1.13958 | 5 |
| sid_crc | makespan | 126.6 | 5 |
| sid_crc | recovery_censored | 0 | 5 |
| sid_crc | rss_bytes | 8.38921e+07 | 5 |
| sid_crc | wall_s | 2.82527 | 5 |
| sid_crc | worker_s | 0.160188 | 5 |
| milp | cpu_s | 27.7188 | 2 |
| milp | makespan | 118 | 2 |
| milp | recovery_censored | 0 | 2 |
| milp | rss_bytes | 6.38259e+08 | 2 |
| milp | wall_s | 32.9489 | 2 |
| milp | worker_s | 30.1734 | 2 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P01-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.

## TU-P02

Cobertura científica: 5 instancias por condición; tamaños [1000], familias ['layered'].

[Manifiesto](../results/tu_pilots_20261113_run04/TU-P02/manifest.json) · [Auditoría](../results/tu_pilots_20261113_run04/TU-P02/audit.json) · [Análisis y CSV fuente](../results/tu_pilots_20261113_run04/TU-P02/analysis/v001/report.md)

| Control | Métrica | Media entre instancias | n |
|---|---|---:|---:|
| full | cpu_s | 0.729167 | 5 |
| full | evaluations | 21000 | 5 |
| full | rss_bytes | 5.90979e+07 | 5 |
| full | update_s | 0.132597 | 5 |
| full | wall_s | 1.53082 | 5 |
| full | worker_s | 0.151215 | 5 |
| dirty | cpu_s | 0.722917 | 5 |
| dirty | evaluations | 20457.6 | 5 |
| dirty | rss_bytes | 5.8753e+07 | 5 |
| dirty | update_s | 0.105934 | 5 |
| dirty | wall_s | 1.56198 | 5 |
| dirty | worker_s | 0.121427 | 5 |
| memo | cpu_s | 0.766667 | 5 |
| memo | evaluations | 20457.6 | 5 |
| memo | rss_bytes | 5.87683e+07 | 5 |
| memo | update_s | 0.11218 | 5 |
| memo | wall_s | 1.50367 | 5 |
| memo | worker_s | 0.126899 | 5 |
| sid | cpu_s | 30.5042 | 5 |
| sid | evaluations | 20457.6 | 5 |
| sid | rss_bytes | 1.58295e+08 | 5 |
| sid | update_s | 32.5177 | 5 |
| sid | wall_s | 34.1117 | 5 |
| sid | worker_s | 32.5876 | 5 |
| sid_crc | cpu_s | 32.5229 | 5 |
| sid_crc | evaluations | 20457.6 | 5 |
| sid_crc | rss_bytes | 1.58544e+08 | 5 |
| sid_crc | update_s | 34.7382 | 5 |
| sid_crc | wall_s | 36.2948 | 5 |
| sid_crc | worker_s | 34.8144 | 5 |
| sid_no_reuse | cpu_s | 30.7115 | 5 |
| sid_no_reuse | evaluations | 21000 | 5 |
| sid_no_reuse | rss_bytes | 1.60099e+08 | 5 |
| sid_no_reuse | update_s | 33.6078 | 5 |
| sid_no_reuse | wall_s | 35.2648 | 5 |
| sid_no_reuse | worker_s | 33.6891 | 5 |

Fallos preservados: [detalle](../results/tu_pilots_20261113_run03/TU-P02-failures.json). Los valores ausentes y las recuperaciones censuradas conservan sus estados.


## Cierre de compatibilidad, conservación y fuentes

La [regresión completa final](../results/tu_pilots_regression_20261113_run03/regression.json)
aprobó **721 pruebas** desde fuentes congeladas, con un hilo numérico y 16 GiB.
[Log](../results/tu_pilots_regression_20261113_run03/regression/stdout.log).
Ruff pasó y los 210 archivos comprobados cumplen formato.

La revisión previa conserva su estado original y no se sobrescribe:
[informe v001](Trinity_TU_Pilotos_20261113.md).
El primer intento completo de software llegó al límite de 900 s sin terminar;
el siguiente terminó con 719 aprobadas y un fallo `TimeoutError` en `A2-cancel`.
Su diagnóstico aislado pasó. Después se reprodujo la causa de forma determinista:
cuando una tarea caducaba antes de la entrega, el verificador esperaba una señal
de transporte que ya no podía producirse.

`src/trinity/protocol_integrated.py` espera ahora la señal sólo en las ramas de
cancelación explícita. La rama de caducidad espera directamente al runner,
conserva la comprobación de expiración autónoma sin cliente de resultado y los
plazos científicos originales (40 ms y cinco segundos). No cambia el motor,
la autoridad, la aritmética ni los formatos históricos. Se añadió una prueba
que fuerza caducidad antes de entrega. El mismo fixture, con el mismo límite
externo de un segundo, se bloqueó antes del arreglo y pasó después en 0.293 s:
[antes](../results/tu_pilots_20261113_run03/legacy_deadline_before.json) ·
[después](../results/tu_pilots_20261113_run03/legacy_deadline_after.json).

El test de CLI excedió su margen de 30 s al archivar fuentes/evidencia. Su
margen operativo se amplió a 120 s; no se modificaron los plazos de los
escenarios ni los límites experimentales de 300 s por trabajo y 60 s de oráculo.
Los fallos y los diagnósticos anteriores permanecen conservados.
[Registro del timeout de CLI](../results/tu_pilots_20261113_run03/legacy_cli_timeout/incident.json).

Los archivos de implementación modificados en esta fase son
`platform/tu/registry.py`, `platform/tu/cache.py`, `platform/tu/incremental.py`,
`protocol_integrated.py`, `tests/test_tu.py` y `tests/test_integrated_protocol.py`.
La corrección final afecta al verificador histórico, que no importan los workers
TU. Los pilotos y las principales conservan sus fuentes propias anteriores;
no se atribuyen sus resultados al nuevo hash de regresión ni se cambian sus bundles.

Se verificó que los 16 archivos Python del núcleo QCD no cambiaron y que el
protocolo conserva su hash original:
[conservación](../results/tu_pilots_20261113_run03/preservation.json).
La restauración exacta de una caché de pytest modificada por el diagnóstico
aislado quedó registrada y se verificó contra el inventario previo:
[incidente](../results/tu_pilots_20261113_run03/cache_restoration.json).

## Principales listas para revisión

Cada configuración requiere 30 instancias y tres repeticiones, mantiene los
modelos congelados y sus hashes reales de piloto/preregistración. Las ocho
preregistraciones coinciden byte a byte con los diseños guardados antes de sus
pilotos. `plan` se verificó desde sus snapshots y la nueva congelación reprodujo
exactamente sus hashes de fuentes. P01 sigue pendiente por cobertura MILP.

| Configuración | JSON |
|---|---|
| TU-P03 | [Configuración](../results/tu_pilots_20261113_run03/TU-P03-main.json) |
| TU-P03-B | [Configuración](../results/tu_pilots_20261113_run03/TU-P03-B-main.json) |
| TU-P04-A | [Configuración](../results/tu_pilots_20261113_run03/TU-P04-A-main.json) |
| TU-P04-B | [Configuración](../results/tu_pilots_20261113_run03/TU-P04-B-main.json) |
| TU-P05 | [Configuración](../results/tu_pilots_20261113_run03/TU-P05-main.json) |
| TU-P06 | [Configuración](../results/tu_pilots_20261113_run03/TU-P06-main.json) |
| TU-T07 | [Configuración](../results/tu_pilots_20261113_run03/TU-T07-main.json) |
| TU-P02 | [Configuración](../results/tu_pilots_20261113_run04/TU-P02-main.json) |

La proyección oficial acumulada es 15.56 h en serie; el escenario de sensibilidad por archivo suma 51.20 h. El límite de 24 h/16 GiB es por campaña. Ninguna proyección es una garantía.

[Índice de lanzamiento y hashes](../results/tu_pilots_20261113_run03/main_launches.json).
Contiene cwd, PYTHONPATH, intérprete y argumentos exactos de un futuro `run`.
Sólo se ejecutó `plan`; no hay campaña principal iniciada.

P02 cerró los seis controles con 120 intentos válidos. En 1000 nodos y 20
actualizaciones, full y SID sin reutilización ejecutaron 21000 evaluaciones de
media, frente a 20457.6 en dirty, memo, SID y SID+CRC. El tiempo completo medio
fue 1.53 s (full), 34.11 s (SID) y 36.29 s (SID+CRC): reutilización correcta,
con sobrecoste elevado en esta carga. No se extrapola a otros patrones de actualización.

Prioridades: nuevos pilotos documentados para resolver cobertura MILP; familias
y escalas aún no medidas; cambios más localizados P02 y congestión P05;
calibración de un control lineal más fuerte en una revisión separada; medición
de crecimiento de archivo/trazas antes de escalar. B2 global dinámico sigue
fuera de lo implementado y no se calcula una brecha contra un óptimo desconocido.
La simulación QCD conserva amplitudes/fases, sin evidencia de ventaja cuántica.
