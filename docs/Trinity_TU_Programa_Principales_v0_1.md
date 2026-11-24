# TU-0.1: programa principal versionado

El coordinador `trinity.platform program` añade registro, cola serial, puertas verificables y análisis agregado. Los motores, formatos y comandos históricos permanecen disponibles. La definición de programa se congela antes de sus principales; el registro de estados evoluciona sin reescribir esa definición.

## Preparación y ejecución

```powershell
uv run --locked python -m trinity.platform program init --program DIRECTORIO_NUEVO --launch-index results/tu_pilots_20261113_run03/main_launches.json
uv run --locked python -m trinity.platform program run --program DIRECTORIO_NUEVO
uv run --locked python -m trinity.platform program status --program DIRECTORIO_NUEVO
```

`init` no inicia experimentos. Conserva la definición, prerregistros y snapshot del nuevo motor. Las ocho principales importadas mantienen configuración y snapshot originales; sus 4920 intentos incluyen 1230 calentamientos y 3690 repeticiones medidas. Una estimación de duración no acredita ejecución.

Las revisiones de prevuelo sin intentos científicos se conservan y pueden sustituirse explícitamente antes del lanzamiento. El catálogo identifica el registro efectivo. La matriz hereda la semilla maestra de cada plantilla: conserva los casos de recalibración de P01 y los modelos dentro de cada serie; las particiones de entrenamiento, validación, piloto y principal siguen separadas por su dirección científica.

Para fijar también el código del coordinador al reanudar, usar el mismo intérprete y anteponer `PROGRAM/engine/source_snapshot/src` a `PYTHONPATH`, con directorio de trabajo `PROGRAM/engine/source_snapshot`. `PROGRAM` debe ser una ruta absoluta. El snapshot de cada principal importada se selecciona por su índice, independientemente del directorio del coordinador.

El programa usa un bloqueo por directorio. Ejecutar una sola cola de campañas en la máquina; el bloqueo impide dos coordinadores simultáneos sobre el mismo registro. La capacidad física sigue siendo un proceso medido y un hilo numérico. La capacidad simulada se declara en cada configuración.

`run` reanuda una cola interrumpida y sólo admite trabajos científicos no intentados. No reintenta TIMEOUT, OOM, cancelaciones ni errores científicos. Las filas cerradas completas, parciales, bloqueadas o con piloto incompleto no vuelven a ejecutarse. Repetir una condición cerrada requiere una campaña/revisión nueva con motivo explícito.

## Condiciones y puertas

La matriz incluye las familias y tamaños del programa aprobado, P02 entero y float64 separados, P03-A/B hasta 128 candidatos y las sensibilidades de un factor. El fan-in no se varía en la familia de bifurcación, cuyo contrato sólo produce una dependencia parental. P06 usa veinte procesadores y veinte recursos de capacidad uno en su serie de fracciones, conservados entre controles.

Una condición importada se ejecuta una sola vez. Si una referencia de sensibilidad coincide con una condición antigua pero necesita compartir el motor nuevo con sus otros niveles, se registra como revisión `recalibrated`, con piloto propio y contraste exploratorio. Las curvas y ajustes no mezclan hashes de fuentes.

Cada principal exige piloto completo de la condición exacta, hashes de artefactos y modelos, prerregistro y proyección operativa dentro de 21,6 h. El prevuelo archiva el `plan` del motor efectivo y comprueba reserva de almacenamiento: 2 GiB más doce veces el bundle piloto para una principal. Es una reserva de ingeniería, no una predicción de consumo.

Una escala requiere cerrar la anterior en su familia, fase y tipo numérico. XL y 128 candidatos requieren además una proyección conservadora de tiempo y memoria desde evidencia medida. La extrapolación cuadrática de admisión es una precaución; no es un resultado de complejidad ni un ajuste experimental.

P03-B exige evidencia de equivalencia coherente/escalar de A. El nuevo registro de 128 candidatos no modifica el núcleo QCD: se prueban dimensiones, permutaciones y soporte legal con tolerancia `1e-10`. Los modelos se congelan dentro de cada campaña y principal/piloto usan particiones de semillas distintas.

T07-M y superiores requieren contratos verificados de los dominios, T07-S completo, intentos B1 válidos y replay conforme. Un piloto P01 con MILP incompleto puede acreditar su conformidad funcional; no acredita cobertura de su principal. B2 sigue limitado a admisión instantánea pequeña.

P01 emplea un calendario factible como cota superior del horizonte MILP y ventanas por precedencias. Esto reduce variables sin cambiar tareas, recursos, precedencias, objetivo ni el límite de 60 s. La modificación se valida contra el óptimo manual 13 y enumeración independiente de problemas pequeños, y necesita nuevos pilotos.

## Evidencia y análisis

`registry.json` registra transiciones, tiempos, CPU del coordinador, fuentes, intentos y motivos. El espacio y los tiempos de etapas incompletas se contabilizan también. Los incidentes del supervisor exterior distinguen TIMEOUT y OOM sin reescribir intentos científicos. `status` incorpora contadores del manifiesto disponible. Cada fila conserva configuraciones, prevuelos, supervisión, stdout/stderr, auditoría, replay y análisis. Los cierres parciales se mantienen explícitos. Un fallo de exportación agregado conserva el estado científico y produce `CLOSED_REPORTING_BLOCKED` si impide el informe final.

El análisis agregado crea una revisión nueva con cobertura, controles, recursos de todos los estados, procesos supervisados, métricas, observaciones, fracciones realizadas y contrastes. Holm se aplica por experimento sobre toda la familia primaria declarada, incluidos contrastes sin datos; las sensibilidades permanecen exploratorias. Los IC por campaña usan 10000 remuestreos pareados sobre instancias.

Los exponentes empíricos requieren al menos tres tamaños con igual familia, configuración, modelo, tipo numérico y hash de fuentes. Sus IC remuestrean instancias dentro de cada tamaño, conservando las repeticiones anidadas. Se archivan rango y residuos. No se denominan Big O.

Las fracciones de fallo de P06 se obtienen de la agenda archivada; P02 conserva cambios y nodos realmente afectados por época. P04-A actualiza módulos y P04-B elimina una fracción de enlaces dirigidos restantes, con sus denominadores. Estas fracciones espaciales se reconstruyen mediante la regla determinista del operador y la entrada congelada.

```powershell
uv run --locked python -m trinity.platform program analyze --program PROGRAM
uv run --locked python -m trinity.platform program report --program PROGRAM
```

El informe se compone con recursos autorales TVS r4, fuentes originales, logo canónico, Matplotlib, Pandas, Quarto y PyVista para una entrada espacial realmente ejecutada. Conserva CSV e inventario editorial. El cierre automático genera PDF y HTML; la inspección visual y las aprobaciones humanas se registran aparte. No presenta un estado pendiente como escala evaluada.

Los bundles completos permanecen locales e identificados por contenido. La inclusión de índices pequeños en Git no equivale a un respaldo externo de resultados; los directorios `results/` y `output/` continúan ignorados.
