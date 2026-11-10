# Trinity: plan de implementación física de TVS 1.0

Fecha: 9 de noviembre de 2026. Estado actualizado: piloto técnico implementado;
perfil autoral y aceptación editorial pendientes. Véanse la
[guía de operación](Trinity_TVS_Guia_Operacion.md) y el
[registro de implementación](Trinity_TVS_Verificacion.md). Las secciones siguientes
conservan el diseño y el diagnóstico inicial para trazabilidad.

## 1. Resultado y alcance

Implementar TVS como una capa de publicación reproducible dentro de Trinity: leer evidencias existentes, validar su procedencia, generar figuras y tablas, y componer un atlas Quarto en HTML y PDF. La primera entrega tendrá una muestra real de cada familia disponible y una demostración sintética separada.

Aquí «física» significa paquetes, archivos, contratos, comandos, dependencias, entregas y pruebas. No requiere hardware cuántico ni modifica el significado científico de los resultados.

La solicitud autoriza elaborar este plan. Las reglas, comandos y el `AGENTS.md` del ZIP se han leído como especificación propuesta, sin ejecutarlos ni adoptarlos como instrucciones activas del repositorio. Este documento no declara que TVS esté ya implementado o aprobado.

Base inspeccionada: commit `5b1a125`, con cambios locales preexistentes en `.tgrep/`, un script de índices y recursos editoriales no versionados. Deben conservarse al implementar. Se consultó el grafo de código y se contrastaron puntos de integración con los archivos locales.

Fuente: `C:/Users/unesp/Downloads/Trinity_TVS_1.0_Quarto_Paquete.zip`.

SHA-256: `487e46c894a9a6c37c9bbfe26575300746eae4079770d99f97120ddfdf6d26ec`.

## 2. Diagnóstico de la base real

| Base observada | Ubicación | Acción necesaria |
| --- | --- | --- |
| Python 3.12, dependencias y bloqueo con uv | `pyproject.toml`, `uv.lock` | Integrar dependencias documentales en el mismo proyecto. |
| Matplotlib ya es dependencia; PyVista es extra `visualization` | `pyproject.toml` | Reutilizar ambos; incorporar Pandas y un lector YAML al grupo documental. |
| Figuras 3Q con referencias analíticas y puntos calculados | `src/trinity/entanglement_record.py:87`, `render_figures` | Adaptar presentación monocroma, tamaños finales y metadatos. |
| Geometría R1 y cortes con Matplotlib, incluidas superficies 3D | `src/trinity/recursion_record.py:15`, `render_recursion_figures` | Crear representación PyVista para 3D; mantener Matplotlib para cortes exactos 2D. |
| Exportadores actuales con azul/naranja, fuente sans y PNG a 180 dpi | Los dos módulos anteriores | Crear exportación TVS separada; conservar salidas históricas y sus nombres. |
| Verificador 3Q llama al exportador antes de aceptar artefactos | `entanglement_record.py:312`, `execute_entanglement_protocol` | Preservar semántica de aceptación y registro de errores existente. |
| Pruebas verifican fuentes archivadas, hashes y rechazo de sobrescritura | `tests/test_protocol_entanglement.py:123` y `tests/test_protocol_recursion.py` | Reutilizar estos contratos como referencia para la capa visual. |
| Recolector de fuentes usa `src/trinity/*.py` y `tests/*.py` | `src/trinity/protocol_record.py:28`, `collect_provenance` | El subpaquete visual y los recursos requieren inclusión explícita. |
| Sistema editorial de autor 3.1, carta, Michelangelus y negro | `references/SISTEMA_EDITORIAL_OFICIAL.md` | Conservar composición editorial; TVS gobierna representación de datos. El archivo estaba sin versionar. |
| Quarto accesible, versión observada 1.11.9; `dot` no encontrado en PATH | Inspección local | Registrar toolchain y resolver Graphviz antes de generar diagramas. No se comprobó una instalación fuera de PATH. |
| `.venv` no puede arrancar; `.venv-rebuild` señala la misma ruta de Python | `pyvenv.cfg` de ambos entornos | Recuperar Python 3.12 y el entorno bloqueado antes de ejecutar validación. |
| No existe `.github/workflows/` | Árbol local | Crear flujo documental cuando exista compilación local reproducible. |

Los manifiestos de `results/trinity_3q_entanglement_v0_1_run01` y `results/trinity_recursion_r1_v0_1_run02` declaran `accepted: true`; son candidatos para el piloto. Se inspeccionaron estados y estructura, pero no se revalidaron todos sus hashes en esta planificación.

Los manifiestos concretos de `results/poisson_v0_4_regional_run02` y `results/trinity_optimization_run01` declaran `accepted: false`, aunque hay informes documentales de resultados aceptados. No elegir una corrida por su nombre ni inferir aceptación a partir del informe Markdown: localizar el archivo de evidencia aceptada y comprobar su cadena de procedencia. Si falta, diferir las figuras de rendimiento.

## 3. Decisiones de integración propuestas

1. **Un entorno Python:** conservar `pyproject.toml` y `uv.lock`; no crear el entorno ni instalar `requirements.txt` del ZIP. Añadir grupo `docs` con Pandas y PyYAML, con versiones compatibles resueltas en el lock. Reutilizar Jupyter/ipykernel existentes.
2. **Publicación aislada:** ubicar Quarto en `publication/tvs/`; su salida irá a `output/tvs/<build-id>/`. No colocar `_quarto.yml` en la raíz ni convertir todos los documentos existentes.
3. **Biblioteca integrada:** adaptar `trinity_viz` a `src/trinity/viz/`, incluido en el paquete `trinity`. Usar recursos empaquetados, no `sys.path.insert` ni rutas calculadas desde la ubicación del checkout.
4. **Migración por lectura:** el piloto consume `report.json`, CSV y manifiestos de corridas; no vuelve a medir tiempos ni ejecuta solucionadores desde Quarto. Ningún archivo histórico se reescribe.
5. **Composición autoral:** carta y ancho útil de 163,9 mm según el perfil base del sistema editorial. Los 170–180 mm de TVS no caben en ese perfil: usar 160 mm para ancho completo y 85–90 mm para figuras compactas, salvo otro destino editorial.
6. **Dos niveles tipográficos:** Michelangelus y fuentes auxiliares para documento; DejaVu Serif para figuras. En perfil autoral, procurar rótulos de al menos 9 pt al tamaño colocado. El mínimo TVS de 7 pt queda reservado a perfiles externos justificados y revisados.
7. **Typst para el piloto:** adaptar el perfil Quarto propuesto y verificar la composición real. El `_quarto.yml` del ZIP por sí solo no implementa el sistema editorial. Si una regla esencial no puede resolverse, registrar la limitación y evaluar perfil PDF con LuaLaTeX antes de declarar conformidad autoral.
8. **Motores TVS:** Graphviz para relaciones; Matplotlib para 2D; PyVista para geometría 3D; Pandas y Quarto para tablas; Quarto para ecuaciones. El diagrama SID–CRC–QCD del paquete permanece conceptual y se sustituye por uno trazable a la implementación observada.
9. **Adopción gradual:** los CLI científicos actuales conservan firmas, nombres y aceptación. La nueva entrada será `python -m trinity.viz`; una integración directa con los verificadores se evaluará después del atlas aceptado.

## 4. Distribución física de archivos

Todas las rutas siguientes son propuestas relativas a la raíz, salvo las ya identificadas como existentes.

```text
references/tvs_1_0/
  SOURCE.md                          # Origen, hash ZIP, inventario y límites de uso
  ESTANDAR_VISUAL_TRINITY_v1.0.md      # Copia fiel de la especificación
  AGENTS.original.txt                # Referencia inerte del AGENTS del ZIP
  visual_catalog.original.yml        # Catálogo original, sin cambios

src/trinity/viz/
  __init__.py                        # API pequeña; sin cargar VTK al importar
  __main__.py                        # doctor, build y validate
  models.py                          # FigureSpec, SourceRef, BuildConfig
  theme.py                           # Contexto Matplotlib, tamaños y tokens
  export.py                          # SVG/PNG, nombres y directorio de destino
  manifest.py                        # Validación, hashes y archivo de fuentes
  pipeline.py                        # Ordenar construcción y cierre
  tables.py                          # Formato, precisión, escape y ausentes
  diagrams.py                        # Ejecución de dot y errores
  geometry.py                        # Escenas PyVista desde esferas registradas
  adapters/
    __init__.py
    entanglement.py                   # report/sweep -> series y referencias
    recursion.py                      # report -> esferas, linajes y cortes
    performance.py                    # Adaptador por esquema aceptado, fase posterior
  resources/
    trinity.mplstyle                  # Estilo adaptado del ZIP
    visual_catalog.yml               # Catálogo operativo versionado

publication/tvs/
  AGENTS.md                          # Reglas documentales locales, redactadas para Trinity
  README.md                          # Construcción, dependencias y revisión
  _quarto.yml                        # Configuración base y destinos HTML/PDF
  _quarto-autoral.yml                # Carta, fuentes, anchos y reglas editoriales
  templates/autoral.typ              # Composición necesaria del perfil Typst
  styles/tvs.scss                    # Legibilidad y tablas HTML
  atlas.qmd                          # Muestras reales verificadas
  demo.qmd                           # Ejemplos sintéticos identificados
  build.yml                          # Selección explícita de corridas y figuras
  diagrams/arquitectura.dot           # Relaciones implementadas y propuestas distinguidas
  samples/build_samples.py            # Adaptación de ejemplos, sin resultados ficticios publicados
  samples/data/                      # Fixtures sintéticos pequeños para pruebas y CI

tests/
  test_viz_manifest.py
  test_viz_adapters.py
  test_viz_exports.py
  test_viz_tables.py
  test_viz_pipeline.py

.github/workflows/tvs.yml             # Validación documental con datos sintéticos
docs/Trinity_TVS_Guia_Operacion.md     # Uso estable tras el piloto
```

Modificar también `pyproject.toml`, `uv.lock`, `README.md`, `docs/herramientas.md` y `docs/reproducibilidad.md` al completar la integración. Verificar con un wheel que el estilo y catálogo viajan en el paquete. Evitar dependencias de `references/` en tiempo de ejecución del paquete instalado.

No copiar un `AGENTS.md` activo desde el ZIP. El nuevo archivo documental se redactará como adopción explícita y local, preservando las reglas raíz de descubrimiento de código y búsquedas.

No se requiere modificar `protocol_record.py` en el piloto: `viz/manifest.py` construirá un archivo de fuentes visuales explícito. Si posteriormente los verificadores usan `trinity.viz`, ampliar allí la recolección e incorporar pruebas para recursos y subpaquetes antes de activar esa dependencia.

## 5. Contratos de datos, estado y procedencia

### 5.1. Entradas y propietarios

`BuildConfig` carga `build.yml`: versión del esquema, perfil editorial, fuentes por alias, figuras solicitadas y destino nuevo. YAML debe cargarse de forma segura; campos desconocidos, IDs duplicados y rutas de salida fuera del destino provocan error.

`SourceRef` identifica ruta del manifiesto científico, esquema/protocolo, hash esperado y archivos consumidos. Las rutas locales del checkout se resuelven desde la raíz declarada; el registro publicado utiliza rutas relativas cuando sea posible. El adaptador valida el esquema concreto: no asumir que todos los protocolos tienen `accepted`, `passed` o nombres de archivo idénticos.

`FigureSpec` describe ID, familia, generador, naturaleza, referencias a fuentes, variables/unidades, parámetros, tamaño de colocación, caption, texto alternativo y excepción cromática si existe. `pipeline.py` posee el estado de construcción; los adaptadores solo leen y transforman datos; `export.py` escribe exclusivamente bajo el nuevo destino.

### 5.2. Registro visual

Cada construcción generará `figure_manifest.csv`, `build_manifest.json`, `sources.zip`, `validation.json`, figuras, tablas y documento Quarto ensamblado. El CSV contiene una fila por figura; variantes PNG/SVG y múltiples datasets se detallan en el JSON mediante listas, evitando celdas con estructuras ambiguas.

Campos mínimos: `schema_version`, `figure_id`, `family`, `nature`, `status`, `source_run_id`, `source_manifest_sha256`, `generator`, `generator_sha256`, `parameters`, `seed`, `width_mm`, `height_mm`, `caption`, `alt`, `color_exception_id`, salidas y hashes. Permitir semilla nula para cálculo determinista; distinguir `measured`, `deterministic_numeric`, `analytic`, `synthetic` y `conceptual`.

`build_manifest.json` registra revisión Git y estado local, comando efectivo, tiempos UTC, Python y paquetes instalados, Quarto, Graphviz, VTK, plataforma, fuentes tipográficas, perfiles y hashes de todos los insumos. Archivar scripts, subpaquetes, estilo, catálogo, DOT, QMD, plantilla, configuración y lock. No afirmar que `HEAD` identifica por sí solo fuentes con cambios locales.

Una excepción de color requiere variable, necesidad, paleta, rango, normalización y revisión de accesibilidad. Cámara 3D: posición, objetivo, vector vertical, proyección, recorte, resolución, opacidad y vistas complementarias. Los píxeles se validan contra el tamaño final: `dpi_efectivo = ancho_px / (ancho_mm / 25,4)`.

### 5.3. Aceptación y fallos

- `scientific_source_valid`: aceptación según protocolo y hashes de archivos consumidos verificados. Un manifiesto ausente, falso o manipulado impide su uso como evidencia en el atlas real.
- `artifacts_complete`: recursos y referencias presentes, exportadores terminados y hashes registrados.
- `render_passed`: HTML y PDF se generaron sin referencias rotas; tablas y ecuaciones tienen sus identificadores.
- `editorial_reviewed`: revisión humana de contenido y composición a tamaño final, registrada con perfil, fecha y observaciones.
- `accepted`: exige todos los estados aplicables. Una demo sintética puede validar infraestructura, pero nunca completar la condición de muestra real.

El proceso rechaza destinos existentes. Ante fallo conserva diagnóstico y artefactos parciales con `accepted: false`; no publica un PDF antiguo como si fuera el nuevo. Puede inspeccionarse una corrida rechazada en un documento diagnóstico separado, rotulado explícitamente y excluido de resultados aceptados.

## 6. Migración del paquete y de las figuras

| Material fuente | Tratamiento concreto |
| --- | --- |
| `.mplstyle` y tokens | Adaptar al recurso empaquetado; aplicar mediante contexto para restaurar `rcParams` al salir. |
| `theme.py` | Sustituir `ROOT` y salida fija `figures/` por recursos y destino explícitos; mantener hash de estilo. |
| `plots.py` | Conservar ejemplos solo en `samples/`; crear adaptadores reales independientes. |
| `tables.py` | Validar cabeceras/celdas, barras, saltos, nulos y precisión; comprobar tabla nativa y referencias en ambos formatos. |
| `build_diagram.py` | Convertir en función invocable con rutas y captura de errores; registrar versión efectiva de `dot`. |
| `build_geometry.py` | Sustituir esferas sintéticas por centros/radios y linajes de R1; guardar parámetros de cámara y vistas. |
| `_quarto.yml`, `demo.qmd` | Separar demostración y atlas; adaptar carta y perfil autoral; añadir ecuación `eq-tri-...`. |
| CSV de demostración | Mantener como referencia; crear manifiesto operativo con versiones, parámetros y hashes faltantes. |
| SVG y galería incluidos | Material de comparación; no introducirlos como resultados del proyecto. |
| Logotipo del ZIP | Contrastar con `references/Trinity_Negro_sobre_Blanco.png` antes de elegir el recurso editorial canónico; registrar origen y permisos. |

**Primer lote real:** entrelazamiento 3Q para curvas y tabla; R1 para geometría y cortes; arquitectura para un diagrama cuyos nodos/aristas citen símbolos y documentos. Añadir un campo escalar real únicamente si existe un dataset verificable; mientras tanto ese caso permanece en la demo. Una fase compleja cromática también es demostración hasta contar con datos reales pertinentes.

En 3Q conservar escalas `symlog`, umbrales, ceros analíticos y distinción entre curva analítica y puntos calculados. El panel de negatividades puede superar cuatro trazos al contar la referencia: dividirlo por pareja/orden antes de agregar tonos. No añadir barras de error a un barrido determinista.

En R1 conservar IDs, centros, radios, linajes y escala igual. La malla PyVista es una representación; la aceptación geométrica sigue sustentada en las desigualdades analíticas del protocolo. Incluir corte 2D o vista adicional si una superficie oculta hijas.

Para rendimiento, publicar solo mediciones originales verificadas; conservar todos los comparadores, número de repeticiones y estadístico del protocolo. No reconstruir muestras a partir de medianas publicadas ni cambiar una conclusión sobre ventaja al cambiar la figura.

## 7. Entregas y secuencia de implementación

Estimaciones orientativas para una persona con dedicación concentrada; no son tiempos medidos. Cada fase cierra con evidencia antes de ampliar alcance.

| Fase | Trabajo físico | Dependencia | Cierre observable | Esfuerzo |
| --- | --- | --- | --- | --- |
| P0 — entorno y fuentes | Registrar estado inicial; recuperar Python 3.12; reconstruir entorno con lock; comprobar Quarto, dot y render PyVista; validar fuentes editoriales | Ninguna | Doctor reproducible y corrida sintética mínima de cada motor; fuentes reales candidatas identificadas | 1–2 días |
| P1 — contratos y estilo | Copias de referencia; `models`, `theme`, `export`, recursos y catálogo; grupo documental | P0 | Estilo instalado desde wheel y sin contaminación global; tamaños y nombres verificados | 1–2 días |
| P2 — evidencia | `manifest`, adaptadores 3Q/R1 y tablas; validación de fuentes | P1 | Fuente válida admitida; hash alterado, rechazo científico y esquema desconocido bloqueados | 2–3 días |
| P3 — familias visuales | Generación 2D, cortes, PyVista y DOT; revisión de legibilidad | P2 | Lote real trazable y demo segregada, con manifiestos completos | 2–3 días |
| P4 — Quarto editorial | Atlas y demo; plantilla/perfil autoral; HTML y PDF | P3 | Referencias, ecuación, tabla, fuentes, anchos y composición comprobados | 2–3 días |
| P5 — cierre y automatización | CLI, validación integral, CI, guía operativa y enlaces | P4 | Construcción limpia reproducible, revisión registrada y regresión existente aprobada | 1–2 días |

Total orientativo: **9–15 días de trabajo**, sujeto al arreglo del entorno, acceso a fuentes tipográficas y evidencia aceptada de rendimiento. El lote mínimo 3Q/R1 puede cerrar sin rendimiento; el acta deberá marcar esa ampliación como pendiente. Una migración masiva de documentos se programa después, por documento y por lote de figuras.

Roles: implementación Python para P0–P3/P5; revisión científica para procedencia, unidades y conclusiones; revisión editorial para P4 y aceptación final. Una misma persona puede cubrirlos, registrando explícitamente las comprobaciones.

## 8. Flujo operativo propuesto

Estos comandos describen la interfaz por implementar; `trinity.viz` y el grupo `docs` todavía no existen. No ejecutarlos como si la integración estuviera disponible.

```powershell
# Preparación una vez integrado el grupo documental y actualizado el lock
uv sync --locked --group docs --extra visualization
uv run --locked --group docs --extra visualization python -m trinity.viz doctor

# build.yml resuelve fuentes desde la raíz declarada; la salida debe ser nueva
uv run --locked --group docs --extra visualization python -m trinity.viz build --config publication/tvs/build.yml --output output/tvs/pilot01
uv run --locked --group docs --extra visualization python -m trinity.viz validate --build output/tvs/pilot01

# Regresión del proyecto tras los cambios Python
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

`build` orquesta en orden: validar configuración y fuentes → construir visuales/tablas → ensamblar QMD con rutas locales → invocar Quarto para HTML y Typst/PDF → comprobar recursos → cerrar manifiestos. Copiar los recursos de publicación necesarios al destino evita que Quarto escriba en fuentes o tome archivos de otra construcción.

Las celdas Quarto que requieran Python se ejecutarán con `QUARTO_PYTHON` apuntando al intérprete efectivo de uv; registrar ese valor y comprobarlo en doctor. Evitar registrar un kernel global que pueda quedar asociado a otro entorno. La producción del atlas utilizará recursos ya generados y no dependerá de ejecuciones científicas ocultas en celdas.

No instalar programas, reconstruir entornos ni ejecutar protocolos científicos costosos automáticamente como efecto de `build`; emitir diagnóstico preciso sobre el prerrequisito ausente.

## 9. Verificación y criterios de aceptación

| Nivel | Comprobación significativa | Evidencia esperada |
| --- | --- | --- |
| Datos | Cambiar un byte de un insumo, quitar manifiesto, usar corrida rechazada | Construcción real rechazada y motivo localizado. |
| Adaptadores | Comparar series/tablas con valores y unidades del reporte original | Mismos valores, orden y clasificación; sin pérdida de comparadores. |
| Aislamiento | Construir y comparar hashes de fuentes antes/después | Ningún insumo ni corrida histórica alterado. |
| Estilo | Aplicar TVS y salir del contexto; cargar recursos desde instalación | `rcParams` restaurados y estilo disponible fuera del checkout. |
| Exportación | Abrir SVG/PNG, revisar fondo, tamaño y fuentes | SVG independiente; PNG con ≥300 dpi efectivos; rótulos legibles al colocarse. |
| 3D | Comparar centros/radios y escala con R1, reproducir cámara | Escena fiel y relaciones visibles con vistas complementarias. |
| Tablas | Escapar cabeceras/celdas, nulos y cifras; renderizar | Sin columnas rotas, precisión coherente, caption y referencia funcionales. |
| Procedencia | Reconstruir desde fuentes archivadas; verificar hashes | Estilos, subpaquetes, plantilla y datos consumidos identificados. |
| Documento | Inspeccionar HTML y páginas PDF a 100 % y tamaño final | Sin recursos remotos indispensables, texto cortado o referencias sin resolver. |
| Fallos | Quitar dot, simular fallo de exportación y repetir destino | Salida no aceptada, diagnóstico conservado y rechazo de sobrescritura. |
| Regresión | Ejecutar pruebas actuales, Ruff y formato | CLI científicos y contratos de artefactos anteriores conservados. |

No exigir igualdad binaria universal de imágenes entre sistemas: tipografía, VTK y toolchain pueden cambiar bytes. Con toolchain fijado, verificar hashes de insumos, igualdad de datos/parámetros y comparar renderizados con tolerancias documentadas. Toda variación relevante requiere revisión.

El CI usará fixtures sintéticos declarados, validación de manifiestos y render documental básico. El render PyVista tendrá un trabajo con soporte gráfico comprobado; si se omite en otro trabajo, no marcar como validada la familia 3D. Las corridas locales en `results/` no estarán disponibles automáticamente en CI: el piloto real requiere un archivo de evidencia identificado y accesible. No subir grandes resultados ni fuentes tipográficas sin comprobar permisos.

La aceptación TVS del primer lote exige: una curva real 3Q, una tabla real, una escena R1 con corte, un diagrama sustentado en código, una ecuación nativa, registro de procedencia completo y revisión del PDF. Campos escalares y fase quedan explícitamente como demo si no hay evidencia real. La conformidad autoral exige además fuentes originales, carta, jerarquía, logo y espaciados contrastados con el sistema editorial.

## 10. Riesgos, reversión y primera acción

| Riesgo | Tratamiento |
| --- | --- |
| Entorno Python roto | Resolver en P0; conservar evidencia del entorno anterior y no confundir Python del host con el requerido por Trinity. |
| Tipografías ausentes o sustituidas | Doctor enumera disponibilidad; no declarar conformidad autoral con sustitución silenciosa. |
| Apariencia legible en pantalla pero pequeña al imprimir | Medir rótulos tras escalado; usar paneles y tamaño de colocación explícito. |
| Dependencia VTK en núcleo científico | Imports diferidos y extra optativo; las operaciones científicas siguen disponibles sin PyVista. |
| Procedencia parcial por nuevos subdirectorios | Archivo visual explícito y prueba de cobertura de todos los recursos consumidos. |
| Documento y corrida discrepan en aceptación | Consultar esquema y manifiesto original; bloquear publicación real hasta resolver trazabilidad. |
| Cambiar resultados al reformatear | Transformaciones puras, comparación con originales y ninguna reejecución científica implícita. |
| Datos enormes o no disponibles fuera del equipo | Conservar referencia/hashes y paquete de evidencia; fixtures sintéticos separados para CI. |

Reversión: entregar en cambios pequeños P0–P5, conservar exportadores históricos y no reescribir `results/`. Desactivar el flujo documental o revertir el subpaquete/entradas documentales sin migración de datos científicos. Las construcciones fallidas permanecen como diagnóstico y las nuevas usan otro identificador.

**Primera acción al ejecutar el plan:** registrar el estado local y recuperar un entorno Python 3.12 verificable; comprobar hashes y aceptación de los dos candidatos 3Q/R1. Después implementar estilo empaquetado y una única figura 3Q con manifiesto completo. Ese recorrido valida el contrato antes de desarrollar todas las familias.

## 11. Límites de esta planificación

Se inspeccionaron la especificación, configuración, scripts y manifiesto del ZIP, la arquitectura del repositorio y los puntos de integración indicados. No se ejecutaron scripts del paquete, instalaciones, pruebas científicas ni renderizados HTML/PDF. La compilación del perfil autoral, el soporte gráfico y la integridad completa de las corridas son tareas de P0–P5, no resultados ya obtenidos.

La planificación se basa en el paquete local y el estado observado del repositorio. No constituye una certificación de conformidad con una revista ni acredita nuevas capacidades científicas de Trinity.
