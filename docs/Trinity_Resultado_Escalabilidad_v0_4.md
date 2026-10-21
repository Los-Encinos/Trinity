# Trinity v0.4: costes y escalabilidad regional

Estado: comparación validada dentro de este protocolo. La aceptación no exige ventaja.

Se ejecutaron 1.344 intentos: 1.260 mediciones, 42 calentamientos y 42 perfiles en procesos
nuevos, con un hilo y límites 512 MiB/300 s. No hubo fallos. Las fuentes permanecieron
estables y el replay reconstruyó 42 ejecuciones deterministas y verificó salida y ledger
de los 1.344 intentos. Las parejas HG/T tienen resultados binariamente iguales y trabajo idéntico.

## Resultado principal

La organización recursiva no demuestra ventaja en estos casos. El beneficio de una corrección
gruesa pertenece al método numérico compartido con el hipergrafo. Estos resultados no permiten
concluir que no exista otra clase donde la recursión compense su coste.
La ablación mantiene el mismo trabajo numérico en ambos motores: mide el coste
de organizarlo. No incorpora una política geométrica que suprima operaciones o
reducciones globales respecto del control plano; esa hipótesis más amplia sigue abierta.

## Refinamiento uniforme

Medianas del solver completo en segundos; factores, coordinación y garantías incluidas.
El arranque/exportación está en process_seconds del artefacto y se conserva por separado.

| Malla | HG fija | T fija | HG completa | T completa | T/HG fija, mediana emparejada |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7³ | 0.010796 | 0.013967 | 0.008971 | 0.011010 | 1.296 |
| 15³ | 0.033558 | 0.039163 | 0.020179 | 0.023266 | 1.165 |
| 31³ | 0.353840 | 0.365211 | 0.164061 | 0.168491 | 1.031 |
| 63³ | 9.056417 | 9.126448 | 3.898120 | 3.966347 | 1.003 |

No se ajusta una ley asintótica con cuatro tamaños. Es escalado serial del algoritmo y
sus colas locales; los bytes lógicos no son tráfico medido de una red distribuida.

## Separación de costes

Medianas por fase de T fija, en milisegundos. Son fases exclusivas: no se obtiene la
mediana total sumando medianas. Setup, trazas, validación final y other se conservan aparte.

| Malla | Numérico | Coordinación | Certificación | Trazas | Otros + setup + final |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7³ | 1.495 | 3.056 | 4.054 | 0.214 | 5.144 |
| 15³ | 6.390 | 6.595 | 14.311 | 2.244 | 9.623 |
| 31³ | 93.151 | 47.615 | 147.128 | 42.817 | 33.991 |
| 63³ | 2990.494 | 482.829 | 4071.304 | 955.463 | 622.264 |

La columna residual agrupa setup, final y other por muestra antes de calcular la mediana;
sus distribuciones individuales están en validation.json. T-final mide una
ablación real de certificación durante ejecución: no se estima restando tiempos.

La v0.3 tenía auditoría y cálculo mezclados. Su desglose histórico se conserva en
el preflight; esta revisión cambia kernels y buffers, por lo que sus tiempos no se
presentan como una aceleración directa de v0.3.

## Estancamiento y capacidad

| Problema | Fija: iteraciones | Selectiva | Completa | Activación selectiva | Selectiva/fija: tiempo |
| --- | ---: | ---: | ---: | --- | ---: |
| 15³, inclusión aislante | 65 | 65 | 31 | Ninguna | 0.993 |
| 31³, inclusión aislante | 130 | 130 | 56 | Ninguna | 1.004 |
| 31³, inclusión conductora | 160 | 132 | 65 | Iteración 70 | 0.878 |

En la inclusión conductora, selectiva reduce un 12.2% el tiempo emparejado frente a fija.
Activar la capacidad desde el inicio resulta más rápido que esperar al episodio de estancamiento.
Este beneficio numérico también está disponible para el hipergrafo equivalente.

La inclusión conductora fue elegida tras una exploración explícita de tres heterogeneidades
para habilitar estancamiento nativo. Las 30 repeticiones confirman costes de ese problema;
no son validación independiente de una clase general. La capacidad es un operador grueso
global, no crecimiento de actores geométricos. Se informa separadamente si reduce tiempo,
iteraciones, visitas ponderadas o comunicación; esos criterios no son intercambiables.

## Límites y siguiente decisión

El precondicionador regional diagonal es deliberadamente barato. Esta revisión valida
mensajería recursiva, activación de capacidad y corrección numérica a las escalas indicadas;
no extrapola su resultado a Schwarz exacto, profundidad creciente ni ejecución paralela.
Las visitas ponderadas excluyen relleno/solve triangular, que se registra en contadores
propios. No se presentan como FLOPs. La certificación final permanece siempre activa.

El criterio de utilidad exige mejora >=10% y memoria <=1.05 del control equivalente
en dos tamaños consecutivos, además de menor trabajo o comunicación total. No se cumple.
Antes de aumentar profundidad conviene buscar una tarea que reduzca realmente operaciones
o reducciones globales mediante cooperación regional, y compararla con igual capacidad plana.

## Comprobaciones de cierre

- Regresión final: 326 pruebas aprobadas; Ruff y formato aprobados.
- Integridad: 9.432 hashes de artefactos y fuentes congeladas verificadas.
- Error relativo máximo: 1.719e-10; tolerancia 1e-8.
- Residuo relativo máximo: 4.940e-11; tolerancia 1e-10.
- Máximo del proceso observado: 147.719 MiB; presupuesto 512 MiB.
- Comparaciones por repetición; p05/p95 describen dispersión, no intervalos de confianza.

Estas conclusiones corresponden al experimento clásico local. Las hipótesis cuánticas
conservan sus protocolos independientes.

## Evidencia reproducible

- [Contrato regional](../experiments/poisson_v0_4_regional.md)
- [Costes históricos y viabilidad](../results/poisson_v0_4_preflight_run01/report.json)
- [Pruebas y controles](../artifacts/poisson_v0_4_checks.json)
- [Equipo y alcance local](../artifacts/poisson_v0_4_hardware.json)
- [Manifiesto de medición](../results/poisson_v0_4_regional_run02/manifest.json)
- [Informe bruto](../results/poisson_v0_4_regional_run02/report.json)
- [Cierre y distribuciones](../artifacts/poisson_v0_4_regional_validation/validation.json)
- [Resumen CSV](../artifacts/poisson_v0_4_regional_validation/summary.csv)
- [Evidencia completa conservada](../artifacts/poisson_v0_4_regional_validation/evidence.zip)
- [Replay de todos los intentos](../artifacts/poisson_v0_4_regional_run02_replay.json)
- [Exploración de estancamiento](../artifacts/poisson_v0_4_stagnation_exploration.json)

El manifiesto bruto se conserva con su estado previo a auditoría; el cierre derivado
enlaza su hash y suministra la aceptación posterior, sin reescribir las mediciones.
