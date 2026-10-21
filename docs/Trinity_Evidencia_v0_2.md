# Referencia conservada: arquitectura v0.2

Auditoría de integridad: 18 de octubre de 2026. Resultado: **aprobada**.
No es una repetición del experimento ni una nueva validación de sus certificados.

## Identidad y conservación

Corrida original: `results/architecture_v0_2_20261018_run01`.
Protocolo `trinity-architecture-v0.2`, etapa `all`.
Inicio registrado: `2026-10-18T07:56:44.922549+00:00`.
Final registrado: `2026-10-18T07:58:27.725800+00:00`.

Los archivos completos estaban en el repositorio local, aunque no acompañaban
al resumen citado. Se conservaron copias byte a byte en
[`artifacts/baselines/architecture_v0_2_20261018_run01`](../artifacts/baselines/architecture_v0_2_20261018_run01/).
Esta carpeta queda fuera de la exclusión Git de `results/`; aún requiere incluirse
en una revisión/backup para conservación externa. No se creó commit ni etiqueta.

| Archivo conservado | SHA-256 |
| --- | --- |
| [manifest.json](../artifacts/baselines/architecture_v0_2_20261018_run01/manifest.json) | `a7dd91c83ce9fb5ce3010aef9a9c03831b2968845edda7c4314d385333ed9d77` |
| [report.json](../artifacts/baselines/architecture_v0_2_20261018_run01/report.json) | `ae4dbf7de6cbeafa02af93f6146c1bc76a4bd074d5471581bc98c2373064f749` |
| [regression.json](../artifacts/baselines/architecture_v0_2_20261018_run01/regression.json) | `3ec17733c31398c640ea063f125202ebd8e40ff3f1e4a4d1e32b854023dd0ce2` |
| [summary.md](../artifacts/baselines/architecture_v0_2_20261018_run01/summary.md) | `535875312f71f1ab14e8e37354d48586482d6962a5e9f3c490f4b81077df473a` |
| [sources.zip](../artifacts/baselines/architecture_v0_2_20261018_run01/sources.zip) | `254a033321639a0821ec5e4d5b2a553e01f82864a5790ca9fa5b22b5a772a819` |
| [evidence.zip](../artifacts/baselines/architecture_v0_2_20261018_run01/evidence.zip) | `3d7f11aafa986df162be559c6694fbea75d279f61f32d5aa171f77c40c692dc4` |
| [benchmark.csv](../artifacts/baselines/architecture_v0_2_20261018_run01/benchmark.csv) | `a4d6d51fe65df570c497122e226e389edbeb218b472760876eedff37138a9f39` |

El [registro de auditoría](../artifacts/baselines/architecture_v0_2_20261018_run01/audit.json)
incluye estos hashes, incluso el del manifiesto que no puede contener su propio
hash. Son identificadores de integridad, no firmas de autenticidad externa.

## Comprobaciones realizadas

- Los seis hashes de artefactos coinciden con el manifiesto original.
- Las 68 entradas de `sources.zip` coinciden exactamente con el inventario y los
  hashes de fuentes del manifiesto; los dos ZIP superan la comprobación CRC.
- Los 308 registros JSON de `evidence.zip` corresponden, uno por uno, a los
  enlaces del informe, sin entradas duplicadas ni referencias sin archivo.
- Las 750 comprobaciones figuran aprobadas, sin errores ni fallos registrados.
- La regresión archivada contiene `295 passed`, Ruff y formato con salida cero;
  el indicador de regresión del informe coincide. No se volvieron a ejecutar esas
  pruebas para atribuir sus resultados a la corrida histórica.
- Las 270 filas cubren exactamente tres tamaños, tres modelos y 30 repeticiones;
  cada fila del CSV coincide con el informe, incluidos presupuesto y evidencia.
- Los contratos tienen el mismo hash entre modelos para cada tamaño; no hay
  fallos, valores intermedios incorrectos ni tareas filtradas declaradas en esas filas.
- La copia conservada coincide byte a byte con los siete archivos originales.

Se comprobó integridad y correspondencia interna de registros; no se reejecutaron
operaciones ni se verificaron otra vez todos los certificados desde sus entradas.
Las fuentes archivadas son la referencia histórica, aunque el árbol de trabajo
actual cambie. `sources.zip` contiene las fuentes seleccionadas por el manifiesto,
no una copia completa del entorno Python instalado.

## Coste observado en esa corrida

Medianas recalculadas desde las filas del informe, en milisegundos:

| Entradas | Grafo | Trinity | Trinity/grafo |
| ---: | ---: | ---: | ---: |
| 16 | 2.03475 | 24.84050 | 12.2081 |
| 64 | 5.93580 | 92.78820 | 15.6320 |
| 256 | 21.26575 | 575.92325 | 27.0822 |

Coinciden con el resumen citado a su precisión publicada. Esta carga aritmética
es más costosa en Trinity en los tres tamaños. No establece complejidad
asintótica ni permite predecir el resultado de Poisson.

Los tres modelos ejecutaron operadores y certificados equivalentes, según el
[contrato archivado](../artifacts/baselines/architecture_v0_2_20261018_run01/sources.zip)
y `experiments/architecture_flow_v0_2.md`. La traza y su volumen difieren por
arquitectura y forman parte del tiempo. Se mide memoria Python con `tracemalloc`,
no el máximo residente del proceso. El nuevo perfil por fases/bytes/memoria
del SO aún no está implementado; no se ha inferido a partir de estos totales.

## Repetir solo la auditoría

Desde la raíz, sin ejecutar de nuevo el benchmark ni modificar la corrida:

```powershell
uv run --locked python experiments/audit_architecture_v0_2.py results/architecture_v0_2_20261018_run01
```

Para preservar otra copia, añadir `--preserve-to <carpeta-nueva>`; el destino
existente se rechaza. La herramienta retorna 0 si pasa y 1 si detecta discrepancias;
un archivo ilegible o esquema inválido falla con excepción y no crea una copia
aceptada. La auditoría no modifica el manifiesto original para hacerlo coincidir.

La siguiente especificación está en
[Poisson v0.3](../experiments/poisson_v0_3.md). Aprobar esta auditoría cierra la
identificación y conservación local de v0.2, no los hitos numéricos de v0.3.

## Verificación de esta preparación

El auditor pasó Ruff y formato. Se comprobó que detecta un CSV alterado y una
fuente alterada dentro del ZIP, incluso al recalcular el hash exterior del ZIP
en una copia temporal del manifiesto. Los originales no se modificaron.

Para el contrato Poisson se verificaron con aritmética racional cobertura,
contención de los nodos y tamaños/intersecciones tras la rotación. También se
contrastaron el stencil y el ensamblaje por Kronecker, positividad mediante
Cholesky y tolerancias de la referencia mediante CG y solución directa. Son
prechequeos de consistencia de la especificación; no son una comparación de
Trinity ni cierran P1–P5. Se comprobaron los enlaces locales de ambos documentos.
