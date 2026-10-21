# Registro de verificación

## Primera generación geométrica R1: 2026-10-17

Corrida de entrega: **trinity_recursion_r1_v0_1_run02**, iniciada
**2026-10-17T22:39:36+00:00** (UTC), equivalente a 16:39:36 en
America/Mexico_City. Especificación:
[Trinity_Protocolo_Recursividad_R1_v0_1.md](Trinity_Protocolo_Recursividad_R1_v0_1.md).

| Comprobación | Resultado observado |
| --- | --- |
| `uv run --locked pytest -q` | 168 passed, 45.89 s; incluidos los protocolos anteriores y notebooks |
| Suite nueva R1 | 49 passed, 12.55 s |
| CLI tras el ajuste visual final | 1 passed, 7.87 s; exportación, hashes y rechazo de sobrescritura |
| `uv run --locked ruff check .` | All checks passed |
| `uv run --locked ruff format --check .` | 43 files already formatted |
| Corrida R1 | PASS; 28 evaluaciones, 1230 comprobaciones, cero fallos |
| Mayor error normalizado de referencias | 3.3306690738754696e-16 |
| Integridad | 7 artefactos y 33 fuentes con hashes coincidentes; ZIP válido |

El ejemplo d/r=1 genera una hija de radio 1/4 L y margen mínimo 1/4 L.
La configuración de tres esferas genera dos hijas en (-3/4,0,0) y (3/4,0,0),
ambas de radio 1/8 L y margen 1/8 L; su separación superficial es 5/4 L.
Se verificaron selección, fronteras, resolución numérica, transformaciones,
permutación, conservación de linajes coincidentes y cuadratura independiente.

La primera corrida `run01` pasó las comprobaciones numéricas. Su revisión visual
detectó superposición entre leyenda y pie. Se corrigió la disposición, se revisaron
ambas figuras PNG y se repitió la prueba de exportación. La corrida `run02` conserva
el mismo informe numérico y las figuras corregidas; `run01` permanece sin sobrescribir.

Los archivos de entrega están en `results/trinity_recursion_r1_v0_1_run02/`:
informe, manifiesto, resumen, fuentes y dos figuras en PNG/SVG. El manifiesto
registra la revisión `05ae8bbc03e94507880270e9b6531be54eb523c8`, los cambios
pendientes, el intérprete, las versiones y los hashes. Esta nota se añadió
después de la corrida; no forma parte de su archivo de fuentes. La conclusión
se limita a una aplicación verificable de la construcción geométrica candidata.

## Protocolo 3Q v0.1: 2026-10-17

Corrida iniciada: **2026-10-17T06:31:08.894934+00:00** (UTC), equivalente a
00:31:08 del 17 de octubre en America/Mexico_City. Protocolo:
[Trinity_Protocolo_3Q_v0_1.md](Trinity_Protocolo_3Q_v0_1.md).

| Comprobación | Resultado observado |
| --- | --- |
| `uv run --locked pytest -q` | 75 passed, 23.04 s; incluye ambos notebooks desde kernel limpio |
| `uv run --locked ruff check .` | All checks passed |
| `uv run --locked ruff format --check .` | 29 files already formatted |
| `uv run --locked python -m trinity verify-3q --output results/trinity_3q_v0_1_run01` | PASS; 14 evaluaciones, 905 comprobaciones, cero fallos |
| Procedencia de la corrida | Completa; doctor OK, revisión y cambios pendientes registrados |

Resultados de la configuración nueva, a/r=1.5:

| Cantidad | Valor calculado |
| --- | ---: |
| XXI, AB | 0.018111967102280066 |
| XXI, BA | -5.409316373742785e-19 |
| Delta_X (AB menos BA) | 0.018111967102280066 |
| YXZ, AB | -0.1333563787374492 |
| YXZ, BA | -0.13458070850712622 |
| Fidelidad | 0.9999176144160754 |
| Distancia de Frobenius al cuadrado entre densidades | 0.00016477116784949637 |
| Mayor error absoluto entre referencias comparadas | 4.440892098500626e-16 |
| Mayor error de unitariedad, normalización, hermiticidad o traza | 6.292635762379801e-16 |
| Menor autovalor de las densidades verificadas | -1.734723475976807e-18 |

Se verificaron probabilidades y entropías coincidentes entre órdenes, rho3=|0><0|
y la factorización rho=rho12 tensor |0><0|. Los controles de acoplamiento nulo,
generadores conmutativos, traslación, rotación y escala concordaron con sus
predicciones. Se conserva el caso anterior a=r. Las pruebas nuevas comprueban
además que errores deliberados de signo o geometría no pasan el verificador,
que se registran fallos y que una corrida existente no se sobrescribe.

Los registros locales están en `results/trinity_3q_v0_1_run01/`: `report.json`,
`manifest.json` y `summary.md`, ignorados por Git. El manifiesto identifica la
revisión `05ae8bbc03e94507880270e9b6531be54eb523c8` y los cambios pendientes al
iniciar la corrida; incluye hashes de las fuentes nuevas sin commit. Esta nota
se añadió después de la ejecución. Los hashes del bloqueo y del PDF coinciden
con el registro original. No se agregaron dependencias ni se alteraron los
notebooks fuente. La conclusión se limita a conformidad numérica con este protocolo.

## Entrelazamiento dependiente del orden 3Q: 2026-10-17

Corrida iniciada: **2026-10-17T18:13:24+00:00** (UTC), equivalente a
12:13:24 en America/Mexico_City. Protocolo:
[Trinity_Protocolo_3Q_Entanglement_v0_1.md](Trinity_Protocolo_3Q_Entanglement_v0_1.md).

| Comprobación | Resultado observado |
| --- | --- |
| `uv run --locked pytest -q` | 119 passed, 53.11 s; suite completa, incluidos protocolos y artefactos temporales |
| `uv run --locked ruff check .` | All checks passed |
| `uv run --locked ruff format --check .` | 37 files already formatted |
| `git diff --check` | Sin errores de espacios; Git avisó que normalizará CRLF en `docs/verificacion.md` |
| `uv run --locked python -m trinity verify-3q-entanglement --stage symmetric --output results/trinity_3q_entanglement_v0_1_run01` | PASS; 82 evaluaciones, 9794 comprobaciones, cero fallos |
| Procedencia y artefactos | Completos; doctor OK, fuentes archivadas, 3 figuras PNG y 3 SVG |

Para la configuración central `x=y=1.5`, `|00+>`, `lambda_A=lambda_B=pi/4`,
se obtuvo `Delta_XXZ=0.018111967102280063` y fidelidad `0.9999172396702287`.
El barrido simétrico cubre nueve puntos desde 1.1 hasta 1.9. En todos ellos,
AB coincide con la predicción analítica de entrelazamiento genuinamente tripartito;
BA coincide con la factorización analítica 12|3. El diagnóstico numérico de BA
permanece `unresolved_near_biseparability` porque la clasificación numérica respeta
su umbral y no afirma separabilidad exacta a partir de autovalores cercanos a cero.

La corrida conserva `report.json`, `manifest.json`, `summary.md`, `sweep.csv`,
`sources.zip` y las figuras en `results/trinity_3q_entanglement_v0_1_run01/`.
El manifiesto registra revisión `05ae8bbc03e94507880270e9b6531be54eb523c8`,
estado Git con cambios pendientes, intérprete CPython 3.12.15, versiones,
comando de reproducción y hashes de fuentes y artefactos. Esta entrada se añadió
después de la corrida; la nota no forma parte de las fuentes archivadas en ella.
La conclusión se limita a conformidad del código con este protocolo y sus elecciones.

## Núcleo verificable: 2026-10-17

Fecha de registro: **2026-10-17T00:11:57-06:00** (America/Mexico_City).
Entorno verificado: `.venv`, CPython 3.12.15, Windows x86-64; mismas dependencias
bloqueadas de la entrega inicial. El registro de infraestructura del 16 de octubre
se conserva debajo como historial y no describe el alcance actual del código.

| Comprobación | Resultado observado |
| --- | --- |
| `uv run --locked pytest -q` | 62 passed, 19.43 s |
| `uv run --locked ruff check .` | All checks passed |
| `uv run --locked ruff format --check .` | 25 files already formatted |
| `uv run --locked python -m trinity doctor` | OK; extras Qiskit/PyVista ausentes y opcionales |
| Notebook de instalación | Ejecutado desde kernel limpio por pytest |
| Notebook del núcleo | Ejecutado desde kernel limpio por pytest; seis celdas de código |
| Presentación del notebook del núcleo | HTML temporal inspeccionado visualmente: tablas, matrices y controles legibles |

La suite incluye 53 casos del núcleo y nueve de infraestructura/notebooks. Contrasta
las ecuaciones (5)-(11), volumen por integración de discos, evolución y trazas
parciales con QuTiP, ambos órdenes XX12/ZZ23, controles conmutativos, límites,
invariancias, validaciones y el orden de factores tensoriales. Las aserciones de
entropía usan tolerancia absoluta `1e-10` con tolerancia relativa cero.

En el caso de tres cúbits se obtuvo aproximadamente `0.2222148834901989` para
la esperanza de XXI al aplicar A y después B; el orden inverso dio cero dentro
de `1e-12`. La distancia de Frobenius entre densidades finales fue aproximadamente
`0.16198411183045164`. Son resultados de verificación de un caso fijo, no un
protocolo de comparación científica.

Los notebooks fuente permanecen sin salidas ni contadores. Las ejecuciones y la
vista HTML se guardaron únicamente bajo el directorio temporal de pytest; la vista
local temporal fue cerrada. No se agregaron dependencias. Se verificaron sin cambios
los hashes de `uv.lock` y del PDF indicados en el registro original.

El árbol de trabajo continúa sin commit de esta entrega. No se repitió la
reconstrucción de `.venv-rebuild`: esa verificación corresponde al registro inicial.

## Registro original de infraestructura

Fecha de registro: **2026-10-16T23:45:20-06:00** (America/Mexico_City).

Plataforma: `Windows-11-10.0.26200-SP0`, `AMD64`.
CPython: **3.12.15**. uv: **0.13.1**.
Paquete local: `trinity-research` **0.1.0**, instalación editable.

## Resultados observados

| Comprobación | Entorno inicial `.venv` | Entorno nuevo `.venv-rebuild` |
| --- | --- | --- |
| `uv sync --locked` | Correcto, 105 paquetes instalados | Correcto, 105 paquetes instalados |
| `uv run --locked python -m trinity doctor` | OK, obligatorias disponibles | OK, obligatorias disponibles |
| `uv run --locked pytest` | 7 passed, 16.35 s | 7 passed, 15.48 s |
| `uv run --locked ruff check .` | Sin problemas | Sin problemas |
| `uv run --locked ruff format --check .` | Correcto | Correcto |

En la segunda columna de reconstrucción se estableció
`UV_PROJECT_ENVIRONMENT=.venv-rebuild` antes de ejecutar los mismos comandos.
Se creó ese directorio desde cero sin modificar `.venv` ni el bloqueo, aprovechando
la caché de paquetes. Ambos entornos se conservan localmente, ignorados por Git.
Esto verifica reconstrucción del entorno en la misma máquina, no certificación
multiplataforma ni una instalación sin acceso a la caché.

Las siete pruebas comprueban álgebra matricial elemental, instancia básica de
QuTiP, exportación PNG temporal, diagnóstico por CLI, detección de dependencias
obligatorias ausentes, ausencia permitida de extras y ejecución del notebook.
El notebook exige el mismo intérprete que pytest y su kernel se cierra al terminar.
No se ejecutó ninguna simulación ni se validaron hipótesis de Trinity.

Comprobaciones adicionales:

- `uv pip check --python .venv/Scripts/python.exe`: 105 paquetes compatibles.
- `uv run --locked jupyter kernelspec list --json`: kernel `python3` del propio
  `.venv/share/jupyter/kernels/python3`, sin registro global de kernels.
- `uv sync --locked --all-extras --dry-run`: correcto; propone instalar 15 paquetes,
  sin instalarlos. Qiskit **2.6.0** y PyVista **0.49.1** resueltos.
- `uv sync --locked --python <ruta del Python administrado>`: correcto; alternativa
  verificada para la incidencia de enlaces documentada en `entorno.md`.
- PDF copiado: hash idéntico al registro `references/SHA256SUMS`.
- Grafo de código indexado, excluyendo ambos entornos virtuales y cachés.

## Versiones obligatorias instaladas

| Distribución | Versión |
| --- | --- |
| numpy | 2.5.4 |
| scipy | 1.18.1 |
| qutip | 5.3.1 |
| matplotlib | 3.11.2 |
| pytest | 9.1.1 |
| ruff | 0.17.1 |
| jupyterlab | 4.6.4 |
| ipykernel | 7.4.0 |
| nbclient | 0.11.0 |

Las versiones transitivas y las de los extras se conservan en `uv.lock`.
Qiskit y PyVista no están instalados; no se comprobó su ejecución ni renderizado.
El notebook fuente permanece sin salidas y sin contadores de ejecución.

## Identificación de los materiales

- SHA-256 de `uv.lock`: `8705367f8bb545587f41838bcd6ee30123d44dbc9e34bdc81f6d88791eb449fb`.
- SHA-256 del PDF: `69dd9de5e51c5396834f21bab2dcfd02fb1c3bb0b87755e8fb43aabed6de0a53`.
- Revisión Git previa: `d658dd748570158bd0205bfec5366e9cc77bf5df`.
- La infraestructura de esta entrega está en el árbol de trabajo, todavía sin commit.
  La revisión anterior no identifica estos archivos nuevos; su revisión definitiva
  se obtendrá cuando el autor registre la entrega en Git.

## Incidencia y límites

`uv python install` descargó el intérprete pero devolvió un error al gestionar su
junction de versión menor en Windows. Recrear ese enlace no eliminó el error.
La instalación y reconstrucción por `uv sync --locked` funcionaron y el uso explícito
del intérprete también. Véase la alternativa en `entorno.md`; no se sustituyó Python
3.14.4 global ni se modificaron perfiles de PowerShell.

No se inició un servidor Jupyter persistente, no se publicó un remoto y no se
instalaron compiladores, controladores GPU, proveedores de nube ni credenciales.
