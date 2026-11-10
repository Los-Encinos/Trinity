# Herramientas y prioridades

La capa de publicación TVS usa Quarto, Graphviz, Matplotlib, Pandas y PyVista.
El grupo `docs` incorpora Pandas y PyYAML; el extra `visualization` conserva PyVista
optativo. Véase [operación TVS](Trinity_TVS_Guia_Operacion.md). No se alteran los
exportadores históricos de los protocolos científicos.

La tabla aportada por el autor orienta la selección. El núcleo actual utiliza
NumPy/SciPy para el modelo y QuTiP como contraste independiente en pruebas.

| Herramienta | Uso en Trinity | Prioridad | Estado actual |
| --- | --- | --- | --- |
| Python + NumPy | Estados y matrices de dos y tres cúbits | Esencial | Núcleo implementado |
| SciPy | Exponenciales e integración independiente del volumen en pruebas | Esencial | En uso |
| pytest | Infraestructura, identidades y contratos | Esencial | Pruebas automatizadas |
| QuTiP | Contraste de evolución, trazas parciales y entropía | Alta | En pruebas; canales diferidos |
| Qiskit | Traducción a circuitos y medición de recursos | Alta, segunda fase | Extra `circuits`, diferido |
| PyVista | Inspección de siete esferas y generaciones interiores | Media | Extra `visualization`, diferido |
| Matplotlib | Figuras exportables para el paper | Apoyo | Instalado |
| JupyterLab + ipykernel | Instalación y recorrido explicativo del núcleo | Apoyo | Dos notebooks |
| nbclient | Ejecución automatizada de notebooks | Apoyo | Kernel limpio por notebook |
| Ruff | Revisión de estilo e importaciones | Apoyo | Instalado |
| uv | Intérprete, dependencias y bloqueo | Infraestructura | Instalado fuera de `.venv` |

Las versiones exactas resueltas están en `uv.lock`. El comando `doctor` informa
las efectivamente instaladas; no deben confundirse ambas listas. No se instala
Qiskit Aer ni un proveedor de hardware remoto. No se necesitan cuentas ni tokens.
