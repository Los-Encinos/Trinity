# Salidas de verificación

La [evaluación regional v0.4](../experiments/poisson_v0_4_regional.md) usa
`poisson_v0_4_regional_run02`: 1.260 mediciones, 42 calentamientos y 42 perfiles
del proceso, con fuentes congeladas e informes por intento. El manifiesto bruto
queda en estado previo a auditoría; la aceptación posterior está en
`artifacts/poisson_v0_4_regional_validation/validation.json`, ligada a su hash.
Su `evidence.zip` conserva íntegra la corrida fuera de este directorio ignorado.
Véanse [resultados, límites y reproducción](../docs/Trinity_Resultado_Escalabilidad_v0_4.md).
Los pilotos y `regional_run01` interrumpido permanecen separados.

El experimento clásico [Poisson v0.3](../experiments/poisson_v0_3.md) produce
evidencia de seis variantes, certificados numéricos, historia de residuos,
tiempos por fase, bytes y memoria del proceso:

```powershell
uv run --locked python -m trinity verify-poisson --stage all --output results/poisson_v0_3_run03
```

La corrida canónica requiere 180 muestras medidas y regresión aprobada. Conserva
por separado seis calentamientos y seis perfiles Python. `sources.zip` identifica
las fuentes exactas; `evidence.zip` incluye cada muestra y los datos del evaluador.
La respuesta de referencia se entrega solo al evaluador externo. Una corrida
custom o sin regresión no se acepta. Todas las salidas permanecen ignoradas por
Git; para conservación externa hay que copiarlas fuera de este directorio.

El protocolo [3Q v0.1](../docs/Trinity_Protocolo_3Q_v0_1.md) guarda una carpeta por
corrida con `report.json`, `manifest.json` y `summary.md`. Desde la raíz:

```powershell
uv run --locked python -m trinity verify-3q --output results/trinity_3q_v0_1_run01
```

Cambiar el nombre para cada ejecución; el comando rechaza sobrescrituras. Las
salidas se ignoran en Git. Conservar el manifiesto junto al informe y las fuentes
identificadas por sus hashes. Estos resultados verifican funcionamiento numérico;
la interpretación y los límites están en el protocolo. Las pruebas automatizadas
escriben sus propias corridas y notebooks ejecutados en directorios temporales.

Para el protocolo con preparación |00+> y nueve separaciones simétricas:

```powershell
uv run --locked python -m trinity verify-3q-entanglement --stage symmetric --output results/trinity_3q_entanglement_v0_1_run01
```

Incluye JSON, Markdown, CSV, figuras PNG/SVG y `sources.zip`. El manifiesto registra
los hashes de los artefactos y conserva la procedencia de las fuentes de la corrida.

Para la primera generación geométrica interior:

```powershell
uv run --locked python -m trinity verify-recursion-r1 --output results/trinity_recursion_r1_v0_1_run01
```

R1 registra informe, manifiesto, resumen, fuentes y figuras 3D/cortes 2D en PNG/SVG.
Seleccionar otra carpeta en ejecuciones posteriores: las corridas no se sobrescriben.

## Cierre de optimización y autonomía v0.5–v0.6

`trinity_optimization_run01` conserva la corrida de 3.264 intentos: 3.060
mediciones y 204 calentamientos/perfiles, todos correctos. La aceptación derivada
está en [validation.json](../artifacts/trinity_optimization_run01_validation.json);
el manifiesto bruto conserva su estado previo a auditoría. Los pilotos 01, 02 y
03 se mantienen como exploraciones; el primero conserva 14 fallos corregidos.

- [Informe final](../docs/Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md).
- [Evidencia completa fuera de results](../artifacts/trinity_optimization_run01_evidence.zip).
- [Hashes y CRC de la evidencia](../artifacts/trinity_optimization_run01_evidence.json).
- [Resumen y métricas](../artifacts/trinity_optimization_run01_summary.json).
- [Manifiesto de entrega](../artifacts/trinity_optimization_run01_delivery.json).
