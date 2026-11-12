# TVS 1.0: operación y verificación

La capa `trinity.viz` consume corridas aceptadas sin modificar sus archivos. Produce
figuras, tablas, HTML/PDF, hashes y un archivo ZIP de fuentes. Los verificadores
científicos anteriores conservan su interfaz y sus exportadores.

## Entorno

```powershell
uv python install 3.12.15
uv sync --locked --group docs --extra visualization
uv run --locked --group docs --extra visualization python -m trinity.viz doctor
```

Quarto y Graphviz deben estar instalados. Si `dot` no figura en PATH, configurar
`$env:TRINITY_DOT = 'C:/Program Files/Graphviz/bin/dot.exe'`. El comando doctor
registra las versiones instaladas, el intérprete y las fuentes detectadas.
PyVista se importa únicamente al generar geometría. `build` no instala programas.

## Construcción

```powershell
uv run --locked --group docs --extra visualization python -m trinity.viz build --config publication/tvs/build.yml --output output/tvs/atlas01
uv run --locked --group docs --extra visualization python -m trinity.viz validate --build output/tvs/atlas01
uv run --locked --group docs python -m trinity.viz build --config publication/tvs/demo.yml --output output/tvs/demo01
```

El destino debe ser nuevo. Las fuentes se resuelven desde la raíz declarada en
YAML; sus manifiestos tienen hashes fijados. Cambiar una corrida exige comprobar
su protocolo y actualizar conscientemente la selección. No reemplazar hashes
para ocultar un fallo de integridad. Se admiten por ahora los esquemas 3Q de
entrelazamiento y R1; los demás se rechazan explícitamente.

`--no-render` permite desarrollo sin Quarto y deja una construcción incompleta.
Código de salida: 0 para operación técnica correcta, 1 para construcción/validación
fallida, 2 para argumentos o configuración inválidos. El 0 de build no equivale
a aceptación editorial. Ante fallo consultar `build_manifest.json` y los logs.

El archivo `sources.zip` conserva los datos consumidos, sus archivos de fuentes
científicas, el subpaquete visual completo, estilos, configuración, plantilla y lock.
Para reconstruir, extraerlo en una carpeta vacía, instalar el entorno bloqueado y
ejecutar el comando con el YAML archivado y otro destino. Instalar aparte las mismas
versiones de Quarto/Graphviz y las fuentes identificadas por doctor. Los bytes de las
imágenes pueden variar entre plataformas; contrastar datos, parámetros y composición.

`samples.csv` conserva los valores originales sin redondeo editorial. El PDF muestra
cinco cifras significativas; el barrido es determinista y no lleva barras de error.
Las figuras registran parámetros, cámara, IDs y correspondencia de etiquetas abreviadas.
Los PNG se generan con resolución suficiente para 300 dpi al ancho de colocación.

## Revisión editorial explícita

`validate` comprueba archivos y archivo de fuentes. Una edición real completa requiere
además una revisión humana de HTML/PDF al tamaño final. La demo nunca se acepta como
lote real. No se registra automáticamente una identidad de revisor.

Tras revisar, crear un JSON externo con estos campos exactos:

```json
{
  "reviewer": "Nombre del revisor",
  "reviewed_at": "2026-11-09T18:00:00-06:00",
  "notes": "Observaciones de contenido, unidades, composición y legibilidad",
  "pdf_sha256": "HASH SHA256 REAL DE atlas.pdf",
  "html_sha256": "HASH SHA256 REAL DE atlas.html",
  "approved": true
}
```

Obtener hashes con `Get-FileHash -Algorithm SHA256` y convertir a minúsculas.
Importar el acta con:

```powershell
uv run --locked --group docs python -m trinity.viz review --build output/tvs/atlas01 --record ruta/al/acta.json
```

Se requiere integridad técnica y coincidencia de ambos hashes. La aceptación del
lote real exige curva 3Q, tabla, geometría R1, corte y diagrama; las familias disponibles
se identifican en el manifiesto. No modificar manualmente el estado `accepted`.

## Perfiles y límites

`base` genera carta, blanco y negro, DejaVu Serif y rótulos al tamaño de colocación.
`autoral` requiere Michelangelus, Courier Prime y TeX Gyre Heros instaladas; incorpora
el encabezado con logo del proyecto y ajustes Typst. La plantilla autoral es una base
que necesita revisión de las reglas completas de `SISTEMA_EDITORIAL_OFICIAL.md`.
La portada debe usar Michelangelus Bold para el título e Italic para el subtítulo;
Courier Prime Regular para clasificación, descripción, rótulo «Investigadores»,
especialidades y valores, y Courier Prime Bold para nombres y etiquetas con sus
dos puntos. El cuerpo usa Michelangelus Regular. La distribución y las escalas
se detallan en la [identidad editorial de TVS](../publication/tvs/IDENTIDAD_EDITORIAL.md).
La plantilla actual selecciona Michelangelus y algunos estilos interiores, pero
todavía no aplica los estilos de portada con Courier Prime.
No declara conformidad autoral si faltan fuentes o no se ha inspeccionado esa edición.
El icono obligatorio es `references/Trinity_Negro_sobre_Blanco.png`; su copia de
compilación `publication/tvs/assets/logo.png` debe ser idéntica. Se coloca en la
esquina superior derecha del encabezado, a 2,8 cm de ancho en carta y conservando
proporción, como en `Trinity_Analisis_Integral_2026-11-02_Portada_revisada.pdf`.
Aplicar la [norma de identidad editorial de TVS](../publication/tvs/IDENTIDAD_EDITORIAL.md)
en portada e interiores y comprobarla durante la revisión visual. El perfil `base`
no incorpora este encabezado y no acredita conformidad editorial.
El uso del recurso local no amplía derechos de distribución.

Rendimiento permanece diferido: las corridas locales seleccionadas en el plan no
están aceptadas. No se reconstruyen tiempos desde medianas. Campo escalar y cualquier
fase sintética deben permanecer en demo. La primera versión implementada usa monocromo
y no ofrece excepciones cromáticas configurables: se rechazan overrides de parámetros.

## Verificación del desarrollo

```powershell
uv run --locked --group docs --extra visualization pytest
uv run --locked ruff check src/trinity/viz tests/test_viz* publication/tvs/samples
uv run --locked ruff format --check src/trinity/viz tests/test_viz* publication/tvs/samples
uv build --wheel --out-dir tmp/tvs-wheel
```

El CI documental usa datos sintéticos. Otro trabajo verifica PyVista en Windows.
Las corridas reales locales no se incorporan al repositorio ni se suponen disponibles
en CI. No se ha activado el uso de `trinity.viz` dentro de los verificadores históricos;
si se hace en otra entrega, ampliar primero su recolección de recursos/subpaquetes.


## Revisión editorial r2

Cuerpo, listas y bloques formales: 11/15 pt. Aplicar la sección 24 del sistema oficial v3.2: espacios exteriores de 12 pt sin acumulación, interiores de 6 pt, diagramas proporcionados y narración sin flechas textuales. editorial.json y templates/composition.typ centralizan las medidas; el estilo de cuerpo se aplica después de los valores predeterminados de Quarto. Revisar al tamaño final y conservar la aprobación humana separada de la técnica.


### Composición r3

La norma oficial v3.3, sección 25, completa la composición de portada,
preliminares, bloques formales, tablas continuadas, bibliografía y matemáticas.
Activar filters/composition.lua y reutilizar templates/composition.typ.
Las clases tvs-preliminary, tvs-formal, tvs-references y tvs-continued tienen
estilos equivalentes en PDF y HTML. Para tvs-continued, indicar reference con
el ID de tabla. Los investigadores se presentan individualmente con su
contribución, conservando los registros históricos de las fuentes.
Comprobar el ritmo ordinario y las colisiones con fórmulas altas por separado.
