# Registro de verificación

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
