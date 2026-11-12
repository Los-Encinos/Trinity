# Trinity-QCD v0.3.0: edición consolidada

Propuesta para revisión científica, 10 de noviembre de 2026.
El núcleo son referencias operacionales, nubes de relevancia y mediación H.
Los documentos anteriores y los motores existentes permanecen intactos.

## Contenido

- Fuente maestra: formalizacion.qmd; incluye sections-07-13.qmd y annexes.qmd.
- Trazabilidad: source_inventory.json (27 recursos), claims.json (28 afirmaciones)
  y decisions.json (ND-01–ND-19); definitions.json enlaza los 15 objetos formales.
- Intercambio finito: examples.json, contracts.json y episode.schema.json.
- Matemáticas reproducibles: oracle.py (matrices) y verify.py (referencias
  escalares/analíticas independientes).
- Composición: _quarto.yml, tvs-qcd.typ, styles.scss, numeric.csl y references.bib.
- Construcción: build.py. No usa el validador 3Q/R1 como aceptación QCD.

## Reconstrucción en Windows

Desde la raíz del repositorio, con Python 3.12 y el lock:

~~~powershell
uv sync --locked --extra visualization
uv run --locked --extra visualization python publication/qcd/v0.3.0/freeze_sources.py
uv run --locked --extra visualization python publication/qcd/v0.3.0/verify.py --output tmp/qcd030-review
uv run --locked --extra visualization python publication/qcd/v0.3.0/build.py --output output/qcd/v0.3.0/run-nuevo
uv run --locked python publication/qcd/v0.3.0/audit.py output/qcd/v0.3.0/run-nuevo
~~~

La configuración raíz incluye los grupos docs y notebooks por defecto; este último
aporta jsonschema al entorno bloqueado. Se requieren Quarto con Typst, Graphviz
y kpsewhich de una distribución TeX. Si dot no está en PATH, configurar TRINITY_DOT.
El script también reconoce la instalación Windows estándar de Graphviz.

Se exigen los cuatro estilos originales de Michelangelus instalados en las fuentes
locales del usuario, TeX Gyre Heros y TeX Gyre Termes Math. Courier Prime Regular/Bold
y su licencia OFL se descargan desde Google Fonts a tmp/qcd030-fonts y se contrastan
con hashes fijados. No se instalan ni sustituyen fuentes del sistema.
Michelangelus no se redistribuye; la construcción registra sus hashes.

El destino de build debe ser nuevo. Un fallo deja su diagnóstico y no convierte
la corrida en aceptada. freeze_sources.py solo congela si el inventario no existe;
en esta edición ya existe y cualquier cambio de fuente se rechaza.

## Artefactos generados

La raíz de la corrida contiene HTML con gráficos embebidos, PDF,
build_manifest.json y sources.zip. MathJax puede requerir conexión para tipografía
matemática en el navegador; el PDF es la salida autónoma de lectura.
La carpeta publication conserva fuentes consumidas, figuras SVG/PDF/PNG y CSV,
matrices de referencia, informe matemático y tablas de trazabilidad.

Para reconstruir fuera del repositorio, extraer sources.zip en una carpeta vacía,
instalar las herramientas y las fuentes originales, sincronizar uv.lock y ejecutar
el mismo comando con otro destino. El archivo contiene también los JSON históricos
A1 requeridos por el inventario. No se necesita el adjunto histórico externo citado
indirectamente por RF. Las diferencias de render entre plataformas no deben
confundirse con cambios en datos o ecuaciones.

## Verificación y límites

verify.py no entrena modelos ni ejecuta ensayos confirmatorios. Compara circuitos
densos codificados con referencias escalares, espectros, cuadraturas y derivadas;
incluye casos negativos de contratos y controles documentales. El informe distingue
tolerancias por comprobación. El mayor error puede pertenecer a diferencias finitas
con tolerancia 1e-6; no debe compararse sin contexto con el umbral unitario 1e-10.

Se requiere inspección visual de portada, ecuaciones, figuras y tablas multipágina.
Los estados human_scientific_approval y human_editorial_approval permanecen
PENDIENTE hasta revisión de una persona identificada. La inspección asistida no
firma ni inventa esa aprobación. No se hereda una aceptación del pipeline TVS.

Para comprobar el código auxiliar:

~~~powershell
uv run --locked ruff check publication/qcd/v0.3.0
uv run --locked ruff format --check publication/qcd/v0.3.0
~~~

El PDF/HTML y sus hashes identifican una edición concreta. Cambios posteriores
exigen una nueva corrida. Toda interpretación de utilidad, ventaja cuántica o
generalización arquitectónica sigue pendiente de experimentación.


## Revisión editorial r2

El cuerpo usa 11/15 pt. Los recursos de composition.typ y editorial.json proceden
de TVS y se aplican después de Quarto. La colocación de diagramas y sus rótulos
efectivos se registra en figures/placement.json. El constructor rechaza flechas
narrativas; mantiene intacta la notación matemática y el código DOT.
source_inventory.r1.json conserva el inventario previo. editorial_changes.json
identifica los cambios autorizados de fuentes editoriales; el corpus científico
se verifica sin modificar sus hashes. La edición anterior edicion08 se conserva.


## Revisión editorial r3

researchers.json conserva las atribuciones proporcionadas para esta edición.
PDF y HTML las leen de la misma fuente. El filtro TVS genera bloques formales,
preliminares y bibliografía con estilos acotados; las tablas extensas usan un
rótulo de continuación en una fila completa. La matriz de Gram se compone fuera
de línea y C3 conserva su cardinalidad sin delimitadores de columna accidentales.
source_inventory.r2.json y editorial_changes.r2.json preservan la revisión anterior.
La edición publicada se genera en un destino nuevo; las corridas previas no cambian.


## Migración editorial r4

Esta entrega consume el mismo núcleo empaquetado que TVS. `publication.json`
contiene la portada y opciones de navegación; las atribuciones se leen de
`researchers.json`. El constructor elimina únicamente la portada duplicada de
la copia de trabajo y aplica componentes compartidos a HTML/PDF. El contenido
científico y su verificador permanecen independientes.

`source_inventory.json` conserva sus bytes y hashes originales. Los cambios
editoriales autorizados se describen en `edition_overrides.json`; cada entrada
identifica el hash anterior, el nuevo y una copia verificable del archivo anterior
en `editorial-history/r3/`. No se permiten excepciones para fuentes científicas.
El constructor verifica esta cadena antes y después de componer y conserva ambos
estados en el archivo de reconstrucción. `edition_inputs` registra los archivos
de entrada y `edition_sources` sus copias preparadas.

`editorial-report.json` conserva los controles de Pandoc; el manifiesto y audit
comprueban sus hashes y los recursos utilizados. Los fallos dejan un manifiesto
con diagnóstico en un destino nuevo, sin sobrescribir ediciones anteriores.
La aprobación científica y editorial humana permanece PENDIENTE.
