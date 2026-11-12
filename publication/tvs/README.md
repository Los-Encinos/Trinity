# TVS 1.0

## Revisión editorial r2

La norma oficial v3.2 fija cuerpo, listas y bloques formales en 11/15 pt.
editorial.json concentra las medidas; templates/composition.typ las aplica
después de los valores predeterminados de Quarto. styles/composition.css es su
salida HTML generada por trinity.viz.editorial.write_css.

Los diagramas conservan proporciones y registran ancho/alto efectivos y tamaño
de rótulos. En el YAML existente, los campos opcionales layout y justification
son editoriales: layout admite auto, simple o complex. Simple limita la altura
a 55 mm; auto parte de 140 × 70 mm. Complex permite las dimensiones declaradas
solo con una justification no vacía. Un aviso de rótulos menores de 9 pt exige
recomposición o revisión explícita; reducir el tamaño no basta para aceptar.
Las dimensiones y protocolos de las demás familias científicas se conservan.

El control narrative_arrows señala flechas en prosa, tablas, pies y textos
alternativos; excluye código y notación matemática. No reescribe texto.
Las pruebas de tests/test_viz_editorial.py incluyen una medición del PDF para
comprobar 15 pt reales entre líneas, además de límites físicos y casos de narración.
La muestra editorial-sample.qmd y la publicación QCD sirven para inspección de
composición; los manifiestos distinguen aprobación técnica y humana.

La [identidad editorial](IDENTIDAD_EDITORIAL.md) exige el icono oficial
`Trinity_Negro_sobre_Blanco.png` en la esquina superior derecha del encabezado,
como en la portada de referencia. Incluye medidas, procedencia y revisión visual.

Construir desde la raíz del repositorio. Véase `docs/Trinity_TVS_Guia_Operacion.md`.
`build.yml` fija las corridas locales y sus hashes; `demo.yml` no necesita resultados locales.
El diagrama representa `read_source`, adaptadores y `pipeline.build` de `src/trinity/viz/`.
El perfil base permite verificación técnica; el autoral exige tipografías originales instaladas.


### Composición r3

La norma oficial v3.3, sección 25, completa la composición de portada,
preliminares, bloques formales, tablas continuadas, bibliografía y matemáticas.
Activar filters/composition.lua y reutilizar templates/composition.typ.
Las clases tvs-preliminary, tvs-formal, tvs-references y tvs-continued tienen
estilos equivalentes en PDF y HTML. Para tvs-continued, indicar reference con
el ID de tabla. Los investigadores se presentan individualmente con su
contribución, conservando los registros históricos de las fuentes.
Comprobar el ritmo ordinario y las colisiones con fórmulas altas por separado.

Las tablas cortas que caben completas pueden usar keep="true" en tvs-continued; no aplicarlo a tablas extensas. La cabecera y el cuerpo se mantienen como una unidad sin reducir la fuente.


## Núcleo compartido r4

TVS y QCD preparan recursos desde `trinity.viz.resources/editorial`, sin rutas
implícitas al repositorio. `editorial.json` es la fuente de medidas y estilos;
`publication.json` aporta contenido y navegación. Las carpetas editoriales de
este proyecto son copias generadas de compatibilidad. Para sincronizarlas:
`python publication/tvs/samples/sync_resources.py` (usar `--check` en CI).

El comando `lint --publication RUTA` analiza el documento ensamblado mediante
Pandoc. La muestra integral incluye portada larga, bloques extensos, matrices,
tabla continuada y bibliografía. Construirla con
`python publication/tvs/samples/build_editorial_sample.py --output DESTINO_NUEVO`.
Agregar `--profile autoral` solo con las fuentes originales disponibles.

Los manifiestos registran recursos, controles y revisión humana por separado.
Véase la guía de operación para reconocimiento explícito de advertencias,
compatibilidad histórica y límites de distribución tipográfica.
