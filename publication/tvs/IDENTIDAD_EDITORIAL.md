# Identidad editorial de TVS

## Tipografía obligatoria

La distribución de fuentes sigue las secciones 4, 5 y 8.1 del
[`SISTEMA_EDITORIAL_OFICIAL.md`](../../references/SISTEMA_EDITORIAL_OFICIAL.md)
y la portada del PDF de referencia indicado abajo. El nombre de la familia es
**Michelangelus**. Usar los estilos originales de ambas familias, sin negrita
simulada, contornos, sombras ni deformación de las letras.

| Elemento | Familia y estilo | Tamaño/interlineado |
| --- | --- | --- |
| Título de portada | Michelangelus Bold | 38/42 pt |
| Subtítulo de portada | Michelangelus Italic | 15/19 pt |
| Clasificación de portada | Courier Prime Regular | 9.5/12 pt |
| Descripción breve de portada | Courier Prime Regular | 9/12 pt |
| Rótulo «Investigadores» y líneas de investigación | Courier Prime Regular | 11/15 pt |
| Nombres de investigadores | Courier Prime Bold | 11/15 pt |
| Etiquetas de datos de portada, incluidos los dos puntos | Courier Prime Bold | 9/12 pt |
| Valores de datos de portada | Courier Prime Regular | 9/12 pt |
| Cuerpo | Michelangelus Regular | 11/15 pt |

Por ejemplo, en «Fecha de corte: 2 de noviembre de 2026», solo «Fecha de corte:»
va en Courier Prime Bold; la fecha va en Courier Prime Regular. Aplicar lo mismo
a «Árbol inspeccionado:» y sus valores. No extender la negrita al valor ni a un
párrafo completo. Courier Prime sustituye la elección anterior de Inter para
los auxiliares de portada.

La navegación interior conserva TeX Gyre Heros Regular/Bold según su función;
encabezado y folio usan sans regular a 8.5/11 pt. Los títulos interiores y sus
escalas siguen la sección 5 del sistema oficial. Las fórmulas necesitan una
fuente matemática apropiada; no asumir cobertura matemática de Michelangelus.

El título de portada excepcionalmente largo puede usar 32/36 pt después de
revisar cortes y ancho. El título de apertura integrada usa 30/34 pt. Conservar
Michelangelus a escala 1.00 y negro editorial sobre blanco.

### Estado de la plantilla

La revisión r4 aplica la portada y la escala interior mediante los recursos
empaquetados de `trinity.viz`. Los componentes comparten medidas de `editorial.json`
y contenidos de `publication.json`. El perfil autoral comprueba los estilos
originales y la fuente matemática. La selección del perfil no sustituye la
inspección visual ni la aprobación humana de la edición.

## Logotipo obligatorio

Los documentos editoriales de Trinity deben usar el icono oficial
[`Trinity_Negro_sobre_Blanco.png`](../../references/Trinity_Negro_sobre_Blanco.png)
en la esquina superior derecha del encabezado, alineado con el margen derecho
del área de texto. Se conserva el recurso completo, incluida la palabra Trinity,
con su proporción original y fondo blanco; no se recorta, deforma, recolorea ni
se sustituye por otro símbolo.

La referencia visual es
[`Trinity_Analisis_Integral_2026-11-02_Portada_revisada.pdf`](../../output/pdf/trinity_2026_11_02/Trinity_Analisis_Integral_2026-11-02_Portada_revisada.pdf).
El PDF es una referencia local de composición, no una dependencia de compilación.
Esta regla concreta para TVS las secciones 8.1 y 16.1 del
[`SISTEMA_EDITORIAL_OFICIAL.md`](../../references/SISTEMA_EDITORIAL_OFICIAL.md).

## Colocación en PDF

- En página carta, usar un ancho de 2,8 cm y altura proporcional.
- Mantener el mismo tamaño y posición en portada, preliminares, aperturas y
  páginas interiores, sin invadir el título, los metadatos ni el cuerpo.
- Colocar una regla negra de 0,35 pt debajo del conjunto del encabezado.
- Reservar 50 pt para el encabezado y 12 pt de separación al cuerpo, con margen
  superior de 3,1 cm en la variante con identidad y márgenes laterales de 2,6 cm.
- En portada, disponer la clasificación y descripción breve a la izquierda del
  logotipo, como en el PDF de referencia. Conservar el encabezado en portada sin
  mostrar folio.

## Recurso de compilación y revisión

[`assets/logo.png`](assets/logo.png) es la copia de compilación del PNG canónico;
debe conservar exactamente sus bytes. Su procedencia se registra en
[`assets/SOURCE.md`](assets/SOURCE.md). El componente
[`templates/identity.typ`](templates/identity.typ) utiliza esta copia a 2,8 cm,
alineada a la derecha y con separador de 0,35 pt.

El perfil `base` es una salida de verificación técnica y no aplica actualmente
el encabezado autoral. Para una entrega editorial, usar el perfil `autoral` y
comprobar visualmente esta regla al tamaño final. El uso del perfil por sí solo
no acredita conformidad: revisar también la reserva del encabezado, la portada
y la continuidad de posición entre páginas. Véase la
[guía de operación](../../docs/Trinity_TVS_Guia_Operacion.md).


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


### Recursos compartidos r4

La implementación canónica reside en `src/trinity/viz/resources/editorial/`.
Las plantillas, filtros y estilos de esta carpeta son copias de compatibilidad;
ambos constructores consumen el paquete y registran sus hashes. PDF conserva
las medidas físicas; HTML comparte identidad y contenido con lectura adaptable.
La norma oficial vigente y sus requisitos de inspección se conservan.
