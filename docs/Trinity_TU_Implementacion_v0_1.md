# Trinity unificado — implementación experimental TU-0.1

## Alcance y estado

La suite registra TU-P01, P02, P03, P04-A, P04-B, P05, P06 y T07. P04 tiene
dos adaptadores; sigue siendo una de las siete pruebas del protocolo. Esta
entrega implementa ejecución, controles, validación, instrumentación y replay.
La conformidad de software no constituye una campaña científica ni demuestra
ventaja de SID, CRC, QCD o geometría.

La fuente científica está conservada sin modificaciones en
`experiments/tu/protocol.md`; su SHA-256 es
`2e5d5a2b0a9a031fea126a9cd71de98277943da40cee8ec262dd6df89363f4b3`.
`experiments/tu/source.json` conserva la ubicación del documento original.
La tabla de 41 métricas está en `experiments/tu/metrics.json`.

No se ejecutaron pilotos ni principales para esta entrega. Las escalas grandes
necesitan evidencia de viabilidad; la principal necesita además una matriz,
generadores, pesos, modelo y contrastes congelados. Las plantillas no incorporan
hashes ficticios para superar esas puertas.

## Módulos y decisiones

Los contratos históricos mantienen el esquema 1 y su ruta de ejecución.
`python -m trinity.platform` detecta el esquema 2 y deriva a la suite TU.
El registro es estático: una configuración no puede importar plugins arbitrarios.

| Módulo en `src/trinity/platform/tu/` | Responsabilidad |
|---|---|
| `contracts.py` | Especificaciones, bundles, observaciones, propuestas, métricas y estados separados |
| `config.py`, `registry.py`, `gates.py` | Resolución estricta, capacidades por experimento y evidencia identificada por hash |
| `generators.py` | DAGs, solicitudes, agenda privada y semillas independientes del orden de controles |
| `domain.py` | Entorno independiente; recursos, permisos, versiones, eventos y publicación |
| `execution.py` | Adaptadores RCPSP, contratos, recuperación y T07; comprobación adicional de intervalos |
| `cache.py`, `incremental.py` | SID real y controles completo, dirty-bit y memoización; oráculo separado |
| `policies.py` | Propuestas convencionales y ordenación mediante el campo y planificador CRC existentes |
| `selection.py` | Encoder de dos características, aprendizaje congelado y ejecutores QCD/coherente y escalar |
| `spatial.py`, `routing.py`, `organization.py` | Cobertura, compilación, hash espacial, rutas ponderadas y plantillas esféricas finitas |
| `optimization.py` | MILP temporal de casos pequeños y enumeración acotada de admisiones instantáneas |
| `metrics.py`, `campaign.py`, `analysis.py`, `validation.py` | Medición, supervisor, conservación, análisis pareado y casos manuales |

También cambian `platform/__main__.py`, `platform/supervisor.py` y
`sid/compiler.py`. El núcleo QCD no se modifica.

El simulador y sus validadores no importan las políticas. Sólo el controlador
recibe observaciones públicas; ni la agenda futura ni las probabilidades privadas
de P03 forman parte de ellas. Los cálculos puros de SID no autorizan efectos.
Una admisión verifica otra vez las dependencias, capacidad, permisos y rutas.
Una publicación verifica las fuentes actuales.

## Comportamiento por prueba

| Prueba | Implementación y controles | Límite declarado |
|---|---|---|
| P01 | RCPSP discreto, FIFO, ruta crítica, sucesores inmediatos/duración, SID y CRC; MILP temporal | El MILP rechaza modelos con más de 250 000 variables temporales estimadas |
| P02 | Suma modular entera o promedio puro float64; full, dirty-bit, memo, SID, SID+CRC y sin reutilización | No admite cadenas; float64 usa tolerancia absoluta/relativa `1e-12` |
| P03 | Tres familias contextuales; entrenamiento/validación separados; QCD, escalar, lineal, heurístico y temperatura calibrada | Fase B requiere evidencia de A; el modelo tiene dos características y tres ramas internas, independientes de los candidatos |
| P04-A | Escaneo/BVH existentes, hash espacial y conjunto compilado; movimiento y cambio de anfitrión | La tabla compilada responde sólo las consultas declaradas; el hash y BVH sí responden consultas nuevas |
| P04-B | Grafo dinámico no negativo, Dijkstra y superposición jerárquica de fronteras con caminos locales | Bellman–Ford independiente y enumeración pequeña; no se incorpora A* |
| P05 | Llegadas, plazos, varios recursos, permisos, incompatibilidades; FIFO, EDF, valor/duración, CRC y MILP | Una revocación conserva la admisión capturada; una cancelación explícita aborta |
| P06 | Fallo/restauración de procesadores simulados y fuentes; restart, checkpoint, incremental, SID y CRC | No reinicia procesos reales ni promete recuperación durable |
| T07 | Entorno nuevo, B0/B1, versiones, rutas, recursos, acciones y C1–C6 admitidos | B2 disponible es enumeración exacta de una admisión instantánea hasta 12 tareas; no es óptimo global dinámico |

El B2 instantáneo se etiqueta como referencia local. **No satisface un oráculo
MILP del horizonte dinámico completo de T07-S**, y no habilita gaps respecto de
ese óptimo. Para T07-S/M con más de 12 tareas queda `UNSUPPORTED` antes de iniciar
workers. Las cotas globales y ese oráculo completo permanecen pendientes.

Los intervalos de ejecución son `[inicio, fin)`. En cada instante se completan
trabajos, se aplican eventos, se actualiza validez, se observa y se proponen
admisiones. Los desempates científicos usan identidades. No hay `sleep` para
representar duraciones, ni una admisión privilegiada cada ocho despachos.

`route` exige un mensaje contractual, extremos, permiso y snapshot vigentes.
`request`/`release` reservan/liberan el vector de recursos de una solicitud.
`reuse` exige certificado y hash de versiones, procedencia válida y permiso
actual. La reutilización no puede publicar una tarea que aún se esté ejecutando.

En P06, `W` se obtiene del trabajo total ejecutado menos el que contribuye a los
resultados finales válidos; incluye tareas interrumpidas, resultados invalidados
y progreso sin publicar al cierre. La recuperación exige finalizar trabajo
afectado; no se satisface por una finalización cualquiera. Las observaciones
censuradas se conservan. La media publicada es condicional a recuperación
observada; no se presenta como media incondicional de todos los eventos.

La utilidad T07 conserva cuatro términos declarados: valor válido, trabajo
simulado, comunicación y tardanza. Pesos y normalizaciones aparecen en cada
resultado. El tiempo CPU y de pared del software se presentan aparte.

## Geometría y recursividad

C5/C6 requieren activar recursividad y al menos tres niveles. El catálogo finito
`binary-v1` construye esferas contenidas con hasta cinco niveles y consulta
anclas semánticas para obtener K no negativa y normalizada. Esas responsabilidades
intervienen en CRC. Los nacimientos no añaden procesadores ni recursos.

Esta organización es estructural y experimental. No amplía R1, no altera sus
restricciones físicas y no implementa generaciones cuánticas. C5/C6 cambian
geometría y recursividad juntas; su contraste no permite atribuir por separado
ambos efectos. Si no cambia el resultado de una decisión, el analizador registra
la ausencia de intervención observada.

## Conservación de QCD

La inferencia utiliza `trinity.qcd.training.evaluate_model` con amplitudes
complejas, fases relativas y recombinación coherente. El control escalar suma las
mismas ramas con los mismos parámetros. La conformidad comprueba igualdad
numérica con tolerancia `1e-10` y un cambio de fase que altera la probabilidad.
No se sustituyó este camino por una mezcla probabilística.

Se ajustan QCD y el control lineal sobre entrenamiento; la validación elige
parámetros y temperatura. Piloto, principal y calentamiento tienen semillas
distintas de entrenamiento/validación. La principal reutiliza los modelos
congelados del piloto. Los candidatos se puntúan por lote y no crean un plan SID
por catálogo, por lo que no heredan el límite de 256 planes de P6.

El control `softmax` de esta entrega calibra la temperatura del logit binario
del modelo lineal; la acción común maximiza utilidad estimada sobre soporte
válido. Es una comparación entre modelos distinta de la comparación entre
ejecutores QCD/escalar. La simulación clásica no demuestra ventaja cuántica.

## Ejecución y presupuestos

Ejemplos desde la raíz del repositorio:

```powershell
uv run --locked python -m trinity.platform plan --config experiments/tu/configs/tu-p01-validate.json
uv run --locked python -m trinity.platform validate --config experiments/tu/configs/tu-p01-validate.json --output results/tu_p01_conformance_run01
uv run --locked python -m trinity.platform pilot --config experiments/tu/configs/tu-p01-pilot.json --output results/tu_p01_pilot_run01
uv run --locked python -m trinity.platform run --config ruta/principal_resuelta.json --output results/tu_p01_main_run01
uv run --locked python -m trinity.platform analyze --run results/tu_p01_main_run01
uv run --locked python -m trinity.platform audit --run results/tu_p01_main_run01
uv run --locked python -m trinity.platform replay --run results/tu_p01_main_run01 --output results/tu_p01_replay_run01
```

`validate` ejecuta los casos deterministas de aceptación. Con `--output` usa
fuentes congeladas y un proceso aislado; sin él ejecuta la conformidad local.
`run` con un perfil `phase=validate` sirve para comprobar toda la tubería con una
matriz reducida; su resultado sigue siendo evidencia de validación.

Cada salida debe ser nueva. La reanudación mediante `run --resume --output ...`
sólo intenta trabajos sin intento previo y exige configuración/fuentes/artefactos
compatibles. No reintenta timeouts, OOM, errores ni cancelaciones.

Cada campaña admite hasta 24 horas y 16 GiB, con un 10 % de reserva para auditoría
y replay. Un proceso medido y un hilo numérico son los valores físicos; los
procesadores simulados son independientes. Trabajos de hasta 300 s y MILP de
hasta 60 s. El supervisor muestrea el árbol de procesos cada 25 ms: RSS es pico
observado y CPU es la suma de los últimos contadores observados por PID y fecha
de creación, una cota inferior si un proceso termina entre muestras. Se publican
cobertura, huecos de muestreo y límites efectivos.

El worker reserva del límite de memoria el RSS observado del coordinador; éste
conserva además sus contadores de CPU y pico de RSS por separado. El MILP fija un
hilo y desactiva paralelismo en HiGHS. Su preparación y optimización forman parte
del coste operativo del control; no se excluyen como evaluación externa.

El replay predeterminado reconstruye la primera repetición medida de una
instancia por condición; `evidence.replay=all_instances` amplía esa cobertura.
Su proyección excluye relojes reales y UUID. Los resultados crudos no se
sobrescriben; cada análisis usa un directorio nuevo `analysis/vNNN`.

El piloto exige cinco instancias por condición. La principal exige 30 y tres
repeticiones, hashes de piloto y preregistración, condiciones idénticas y fuentes
idénticas al piloto. El documento de preregistración incluye condiciones
resueltas y contrastes. Debe guardarse fuera del árbol de fuentes congeladas,
por ejemplo dentro del bundle ignorado de resultados, para no modificar las
fuentes al cerrar la preregistración después del piloto.

Las configuraciones `*-main.template.json` permanecen cerradas hasta incorporar
evidencia real. `plan` enumera condiciones bloqueadas y presupuestos; no reduce
la principal a menos de 30 instancias ni cambia la matriz durante el análisis.

## Métricas y análisis

Cada adaptador devuelve los 41 códigos, con valor, unidad, fase, método,
denominador y aplicabilidad. Una magnitud no medida queda nula y con motivo.
Los registros del supervisor complementan los del worker; nunca se usa un cero
para simular una medida ausente. El vector de tamaño y los contadores por tipo
se conservan además del resumen escalar.

El analizador agrega repeticiones dentro de cada instancia; conserva fallos y
cobertura y realiza 10 000 remuestreos pareados entre instancias. Las razones
temporales usan escala logarítmica. Los contrastes primarios congelados reciben
Holm sobre su familia; el test de cambios de signo explicita su supuesto de
intercambiabilidad/simetría. Una sola instancia no produce IC inferencial.

Sólo se calculan interacciones con las cuatro celdas compatibles. Los exponentes
empíricos requieren al menos tres tamaños con generador y parámetros comunes;
se publican rango, residuos e incertidumbre y no se llaman Big O. Los archivos
incluyen intentos, cobertura, métricas, latencias, curvas CSV, PNG y análisis JSON.

Los intervalos son exploratorios. No se declara confirmación automática ni se
promociona una política a predeterminada. El techo, la falta de intervención,
la cobertura incompleta y la ausencia de un óptimo certificado limitan las
conclusiones y permanecen en el informe.

## Compilador SID y compatibilidad

`sid-kahn-layers-v2` reemplaza los barridos repetidos por indegrees y adyacencias,
conservando exactamente el orden lexicográfico dentro de las capas históricas.
No cambia el fingerprint, códec ni formato SID. Una prueba compara explícitamente
con el algoritmo anterior. Los probes de 500/1 000/2 000 nodos están versionados
en `experiments/tu/compiler_probe_before.json` y `compiler_probe_after.json`.
Son comprobaciones de ingeniería únicas, con calentamiento distinto en el primer
punto; no una campaña pareada ni evidencia confirmatoria de rendimiento.

Las pruebas de esta entrega están en `tests/test_tu.py`. La regresión histórica
y los contratos anteriores siguen siendo necesarios. Los bundles locales no
constituyen por sí solos respaldo externo: éste no se ha creado ni verificado.
