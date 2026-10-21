# Trinity v0.3: validación del experimento Poisson

**Corrida aceptada:** `results/poisson_v0_3_run03`, revisión operativa 3.
Se cerraron P0–P5 con 180 mediciones, seis calentamientos y seis perfiles separados,
sin fallos. La regresión completa aprobó **305 pruebas**, Ruff y formato.

La arquitectura resolvió el problema dentro de las tolerancias. **Este experimento
no demostró ventaja de Trinity frente a los controles ni cumplió el criterio
conjunto de ahorro selectivo.** El resultado negativo permite cerrar v0.3 según
el [contrato previo](../experiments/poisson_v0_3.md).

## Evidencia e identidad

- [Informe completo](../results/poisson_v0_3_run03/report.json): 193 comprobaciones
  aprobadas, incluidos P0 y las 192 ejecuciones de las tres clases de muestra.
- [Manifiesto](../results/poisson_v0_3_run03/manifest.json): `accepted=true`, P0–P5
  `verified`, revisión Git, cambios locales, entorno y hashes.
- [Regresión](../results/poisson_v0_3_run03/regression.json),
  [mediciones CSV](../results/poisson_v0_3_run03/benchmark.csv) e
  [historia de residuos](../results/poisson_v0_3_run03/history.csv).
- [Geometría](../results/poisson_v0_3_run03/geometry.json),
  [fuentes exactas](../results/poisson_v0_3_run03/sources.zip) y
  [evidencia completa](../results/poisson_v0_3_run03/evidence.zip): por muestra,
  mensajes, arrays inmutables, certificados, solución y supervisión del proceso.

SHA-256 del manifiesto:
`ed92a5dbd5f62815211b12a5accb80e9539fb0b638cd04aa8fd8ed284f73d771`.
La corrida comenzó a `2026-10-18T22:11:57.597140+00:00` y terminó a
`2026-10-18T22:26:40.610433+00:00`. El protocolo completo, incluida regresión,
auditoría externa y exportación, consumió aproximadamente 883 segundos.
Los datos completos permanecen en `results/`, excluido de Git; este informe
versionable enlaza esos archivos locales y no sustituye su conservación.

## Precisión y controles

Las seis variantes resolvieron el mismo sistema de 343 incógnitas. El peor residuo
relativo fue `9.655e-11` frente al límite `1e-10`; el peor error relativo respecto
de la referencia externa fue `2.656e-11` frente al límite `1e-8`.

El evaluador verificó **74.112 certificados** y reprodujo **20.608 rondas**,
contando mediciones, calentamientos y perfiles. Trinity fija y C-HG coincidieron
en todas sus correcciones intermedias. La verificación de cobertura y contención
incluyó aritmética racional, tres progenitoras, una hija regional explícita,
trabajo numérico real en Tier 2 y el control rotado con solapamientos preservados.
Todos los procesos aceptados terminaron sin mensajes ni actores pendientes.

La [auditoría posterior del paquete exportado](../artifacts/poisson_v0_3_validation/audit.json)
también terminó aprobada: reconstruyó las 192 ejecuciones y verificó nuevamente
los 74.112 certificados desde `evidence.zip`, además de comprobar hashes de
artefactos y fuentes. El código numérico y las pruebas actuales conservan los
hashes de la corrida; solo se añadieron enlaces a resultados en la documentación
después de su cierre.

## Tiempo y recursos

Medianas de las 30 mediciones por variante:

| Variante | Solver (ms) | Proceso completo (s) | Iteraciones | Memoria pico (MiB) |
| --- | ---: | ---: | ---: | ---: |
| CG convencional | 2.563 | 1.688 | 28 | 119.80 |
| Hipergrafo, mismo Schwarz | 963.632 | 2.775 | 128 | 128.88 |
| Trinity fija | 1038.699 | 2.870 | 128 | 130.66 |
| Trinity rotada | 1073.342 | 2.902 | 132 | 130.79 |
| Trinity completa | 1288.444 | 3.193 | 128 | 133.15 |
| Trinity selectiva | 1041.102 | 2.875 | 128 | 130.66 |

El intervalo del solver incluye admisión, verificaciones, cómputo, trazas y cierre.
El proceso completo incluye además arranque, importaciones, intercambio de admisión,
lectura y exportación. La memoria es el máximo de working set del SO, no solo
asignaciones Python. Los cuantiles y valores individuales están en el informe.

La mediana de los cocientes emparejados sitúa Trinity fija **7,7% más lenta que
C-HG** y aproximadamente **407 veces** el tiempo de CG en el intervalo del solver.
La comparación con C-HG aísla mejor el motor: comparte kernels, parches y
certificados. La comparación con CG incluye diferencias de método y auditoría;
CG no ejecuta certificados regionales ficticios. No se atribuye todo ese cociente
a la geometría. El arranque reduce mucho la diferencia al medir el proceso completo.

| Variante | Resoluciones locales | Mensajes | Bytes lógicos transmitidos | Módulos |
| --- | ---: | ---: | ---: | ---: |
| CG convencional | 0 | 0 | 0 | 1 |
| Hipergrafo | 384 | 896 | 2.319.376 | 5 |
| Trinity fija | 384 | 2.304 | 4.787.950 | 8 |
| Trinity rotada | 396 | 2.376 | 4.937.670 | 8 |
| Trinity completa | 768 | 3.846 | 5.540.848 | 11 |
| Trinity selectiva | 384 | 2.304 | 4.787.950 | 8 |

Los bytes son longitudes reales de sobres y arrays serializados por cada admisión,
incluidos reenvíos; no representan tráfico observado de una red física.

En Trinity fija, las medianas de las fracciones temporales fueron:

| Fase | Fracción del tiempo del solver |
| --- | ---: |
| Contrato | 0,15% |
| Geometría y registro | 1,64% |
| Transporte | 6,87% |
| Cálculo | 10,32% |
| Auditoría, trazas y cierre | 76,66% |
| Bucle y supervisión no atribuidos a las anteriores | 4,32% |

La auditoría domina el coste absoluto de esta implementación. El coste añadido
frente al hipergrafo aparece principalmente en geometría y rutas de mensajes;
ambos comparten la verificación numérica costosa. Esta observación orienta una
optimización posterior del verificador conservando sus garantías, sin confundirla
con una mejora ya medida en v0.3.

## Activación: resultado desfavorable bajo el criterio fijado

Frente a la activación completa, la selectiva redujo:

- Resoluciones locales: **768 a 384**, un 50%.
- Visitas a no ceros: **926.907 a 896.571**, un 3,27%.
- Mediana del tiempo del solver: **1,2884 a 1,0411 s**, un 19,20%.

El criterio exigía reducir resoluciones y visitas al menos 10%, sin empeorar el
tiempo más de 5%. **No se cumplió**, porque las visitas disminuyeron menos de 10%.
Contar resoluciones sin considerar su tamaño exageraría el ahorro: los parches
opcionales tenían 19 nodos frente a los 271 de los parches base.

La política selectiva no solicitó capacidad en ninguna medición: los residuos
seguían progresando. Los módulos opcionales de la variante completa sí realizaron
trabajo numérico certificado, pero no redujeron las 128 iteraciones necesarias.
Las pruebas forzaron estancamiento y agotamiento de presupuesto para validar
solicitud, activación y rechazo; el beneficio ante un estancamiento real permanece
abierto. No se interpreta la ausencia de solicitudes como aprendizaje.

El control rotado necesitó 132 iteraciones frente a 128 y conservó la precisión.
Esto muestra sensibilidad a la alineación espacial en este caso; no demuestra
una ventaja intrínseca de las esferas ni generaliza a otros sistemas.

## Corridas rechazadas y reproducción

Se conservaron dos corridas interrumpidas antes de la aceptada:

- [run01](../results/poisson_v0_3_run01/summary.md): 117 ejecuciones completas.
  El padre observaba el lanzador de Windows y no el intérprete real; la supervisión
  externa de memoria era incompleta.
- [run02](../results/poisson_v0_3_run02/summary.md): 29 ejecuciones terminadas,
  siete fallidas por bloqueos transitorios al leer la confirmación de arranque.
  La corrección añade reintentos acotados antes de admitir el cálculo.

Ambas conservan fuentes, regresión, muestras, errores y manifiestos de interrupción.
No aportaron mediciones a run03. Ninguna corrección cambió el método, la malla,
la política, las tolerancias ni el criterio de ahorro. Sus registros de interrupción
explicitan que la procedencia original en memoria no llegó a finalizarse.

Para verificar la corrida aceptada sin repetir mediciones:

```powershell
uv run --locked python experiments/audit_poisson_v0_3.py results/poisson_v0_3_run03
uv run --locked python experiments/audit_poisson_v0_3.py results/poisson_v0_3_run03 --replay
```

Para otra ejecución, usar `verify-poisson --stage all --output <carpeta-nueva>`.
La aceptación queda acotada a esta configuración local, serial y determinista,
una malla y un solapamiento amplio. Aprendizaje, escalabilidad, transporte
distribuido y la línea cuántica requieren evaluaciones propias.
