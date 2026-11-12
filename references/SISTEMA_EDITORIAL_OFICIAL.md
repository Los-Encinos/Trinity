# Sistema editorial de autor

**Versión:** 3.3
**Fecha de revisión:** 10 de noviembre de 2026
**Estado:** especificación adoptada  
**Referencia visual elegida:** «Michelangelus autoral», con la negrita original de la familia.  

## 1. Propósito e identidad

Construir una identidad reconocible para ensayos, notas conceptuales, informes, formalizaciones y monografías de autor. La página debe transmitir contundencia, claridad y continuidad de lectura mediante negro intenso, títulos con presencia, márgenes deliberados y una tipografía consistente.

**Regla maestra: el negro sostiene tanto el contenido como la estructura; el blanco establece las distancias entre ambos.**

La inspiración de alto contraste asociada por el autor a Chicago se interpreta como una intención visual. Este sistema no afirma reproducir una escuela gráfica concreta ni equivale a adoptar el estilo bibliográfico Chicago.

La variante adoptada es Michelangelus autoral. Se descartan los ensayos de engrosamiento artificial realizados durante la exploración: no se aplican contornos, sombras, resplandores, duplicaciones ni negrita simulada. La contundencia se obtiene con la negrita diseñada para la fuente, la escala y la composición.

## 2. Prioridad de las reglas

1. Preservar la legibilidad y el significado del contenido.
2. Resolver jerarquía mediante tamaño, peso, posición y espacio.
3. Aplicar de forma consistente los estilos definidos en este sistema.
4. Ajustar la composición local cuando lo exijan una tabla, una fórmula o una página difícil.

Los valores siguientes son el punto de partida operativo para una página carta de una columna. Las excepciones se aplican a una clase de elemento o a una variante completa, no como retoques arbitrarios página por página. Las exigencias de una publicación o institución prevalecen en la versión destinada a ese receptor.

## 3. Color y contraste

| Recurso | Valor de referencia | Aplicación |
|---|---|---|
| Negro editorial | `#050505` en pantalla | Texto, títulos, subtítulos, clasificación, citas, notas, folios y reglas |
| Blanco | `#FFFFFF` | Papel y fondo de todos los bloques |
| Gris auxiliar | `#596168` | Uso excepcional en datos accesorios o relaciones secundarias de diagramas |

La versión base es completamente negra sobre blanco. El gris deja de ser un componente obligatorio de identidad. No se aplica por defecto al subtítulo, al tipo de trabajo, a la bibliografía, a los enlaces ni al encabezado o pie. Tampoco se utilizan fondos grises para definiciones o frases clave.

En producción impresa, configurar texto y reglas con negro de una sola tinta, normalmente K=100 %, según el flujo de impresión. El valor RGB de pantalla no debe convertirse automáticamente en negro compuesto para texto pequeño.

La información secundaria se distingue por menor tamaño, peso regular o posición. Ninguna distinción imprescindible depende solo de un cambio de tono.

## 4. Familias tipográficas

- **Principal:** Michelangelus Regular.
- **Títulos y énfasis fuerte:** Michelangelus Bold original.
- **Cursiva:** Michelangelus Italic original.
- **Negrita cursiva:** Michelangelus Bold Italic, solo en usos semánticos puntuales.
- **Auxiliar:** TeX Gyre Heros Regular y Bold para clasificación, navegación y metadatos. Arial es una alternativa de implementación si se usa de forma consistente en todo el documento.
- **Auxiliar de portada:** Courier Prime Regular y Bold originales. Esta regla sustituye cualquier elección previa de Inter para los elementos auxiliares de la portada; la navegación interior conserva su familia auxiliar.
- **Código y direcciones técnicas:** una sola monoespaciada neutral, por ejemplo Latin Modern Mono.

Michelangelus se usa a escala 1.00. No se heredan las escalas 0.98 y 0.94 del sistema anterior sin una razón óptica. No se comprimen ni se expanden las letras para hacerlas caber. No se simulan versalitas reduciendo mayúsculas: si no hay una variante tipográfica adecuada, usar caja normal.

Las fórmulas requieren una fuente matemática específica; no se supone que Michelangelus sea una familia matemática completa. TeX Gyre Termes Math es una candidata de acompañamiento para evaluar con los símbolos reales del documento.

**Fuente oficial y estilos disponibles:** [Microsoft Typography: Michelangelus](https://learn.microsoft.com/en-us/typography/font-list/michelangelus). Usar los archivos originales distribuidos por Microsoft.

Courier Prime se conserva con su licencia OFL; los archivos Regular y Bold pueden obtenerse del [repositorio de Google Fonts](https://github.com/google/fonts/tree/main/ofl/courierprime). Usar los pesos originales, sin simular negrita.

## 5. Escala tipográfica

La notación **11/15 pt** significa tamaño de letra de 11 puntos y distancia entre líneas base de 14 puntos. Se usa interlineado explícito; no se acumula un factor adicional como 1.14 encima de estos valores.

| Elemento | Familia y estilo | Tamaño/interlineado |
|---|---|---:|
| Título de portada | Michelangelus Bold | 38/42 pt |
| Título de portada excepcionalmente largo | Michelangelus Bold | 32/36 pt como primera alternativa |
| Subtítulo de portada | Michelangelus Italic | 15/19 pt |
| Clasificación de portada | Courier Prime Regular; mayúsculas breves | 9.5/12 pt |
| Descripción breve de portada | Courier Prime Regular | 9/12 pt |
| Nombres de investigadores en portada | Courier Prime Bold | 11/15 pt |
| Líneas de investigación y rótulo «Investigadores» | Courier Prime Regular | 11/15 pt |
| Etiquetas de datos de portada | Courier Prime Bold | 9/12 pt |
| Valores de datos de portada | Courier Prime Regular | 9/12 pt |
| Título en apertura integrada | Michelangelus Bold | 30/34 pt |
| Título de capítulo | Michelangelus Bold | 26/30 pt |
| Sección principal | Michelangelus Bold | 17/21 pt |
| Subsección | Michelangelus Bold | 13/17 pt |
| Tercer nivel | Michelangelus Bold Italic | 11/14 pt |
| Cuerpo | Michelangelus Regular | 11/15 pt |
| Cita extensa | Michelangelus Regular | 10.5/13.5 pt |
| Frase clave | Michelangelus Bold | 12/15 pt |
| Tabla | Michelangelus Regular; cabecera Bold | 10/12.5 pt |
| Título o pie de tabla/figura | Michelangelus Regular; etiqueta Bold | 9.5/12 pt |
| Nota al pie o nota de fuente | Michelangelus Regular | 9/11.5 pt |
| Encabezado y folio | Sans regular | 8.5/11 pt |

El título de portada debe tener entre una y tres líneas cuando sea posible. Resolver títulos largos ajustando sus cortes y el ancho disponible antes de reducir tamaño. Evitar una preposición aislada o una última línea de una sola palabra débil. No partir palabras con guion en títulos.

En documentos para lectura predominantemente digital puede adoptarse cuerpo 12/15 pt, reajustando el ancho de línea y revisando los demás estilos como conjunto.

## 6. Página, márgenes y alineación

- Papel carta: 21.59 × 27.94 cm.
- Una columna.
- Márgenes de referencia: superior 2.3 cm; inferior 2.4 cm; izquierdo y derecho 2.6 cm.
- Área de texto resultante: 16.39 × 23.24 cm; encabezados y pies se alojan en los márgenes, sin invadirla.
- Para encuadernación, aumentar el margen interior según el volumen y revisar el ancho útil. No encoger el cuerpo para compensarlo.

La portada, los títulos y los bloques de metadatos se alinean a la izquierda. El cuerpo se justifica con partición silábica en español y ajuste tipográfico cuando la aplicación lo permita. Si la justificación produce huecos notorios que no pueden corregirse, utilizar alineación izquierda de forma consistente.

Buscar aproximadamente 60–85 caracteres por línea de prosa. Comprobarlo con el texto real: si la medida resulta demasiado larga, estrechar la columna antes de bajar el tamaño. Este criterio puede justificar márgenes laterales mayores que los de referencia.

## 7. Ritmo vertical y reglas de acumulación

Se emplean pasos de **3 pt** para los espacios entre elementos: 3, 6, 9, 12, 18, 24, 30 y 36 pt. El interlineado del cuerpo es independiente de esta escala. No se exige que todas las líneas de una página coincidan con una retícula rígida.

Los espacios anteriores y posteriores son propiedades de estilo. No se crean mediante párrafos vacíos, filas vacías, tabulaciones ni sucesiones de saltos manuales.

**Entre dos bloques contiguos se toma el mayor de los dos espacios previstos, no su suma.** Por ejemplo, una cita con 12 pt posteriores seguida de una sección con 24 pt anteriores deja 24 pt de separación. Si la aplicación suma los espacios, resolver la unión con un estilo contextual o una regla de composición.

Al inicio de una página se elimina el espacio anterior de secciones y bloques ordinarios. Se conservan los espacios deliberados de portada y apertura de capítulo. Al final de página no se fuerza un espacio posterior que genere una página vacía.

| Elemento | Antes | Después | Condición adicional |
|---|---:|---:|---|
| Párrafo ordinario | 0 pt | 0 pt | Sangría de primera línea de 0.5 cm |
| Sección principal | 24 pt | 9 pt | Conservar con al menos 3 líneas de texto |
| Subsección | 18 pt | 6 pt | Conservar con al menos 2 líneas de texto |
| Tercer nivel | 12 pt | 3 pt | Conservar con al menos 2 líneas de texto |
| Cita extensa | 12 pt | 12 pt | Sangría lateral de 0.75 cm |
| Epígrafe | 12 pt desde el título | 18 pt hasta el cuerpo | Bloque corto de apertura |
| Frase clave | 18 pt | 18 pt | Sin fondo; máximo orientativo de 3 líneas |
| Definición, principio o resultado | 12 pt | 12 pt | Etiqueta integrada; cuerpo regular |
| Lista | 9 pt | 9 pt | 3 pt entre ítems breves |
| Tabla completa con título y notas | 12 pt | 12 pt | Separaciones internas en sección 13 |
| Figura completa con pie y fuente | 12 pt | 12 pt | Separaciones internas en sección 14 |
| Fórmula independiente | 9 pt | 9 pt | 6 pt entre líneas de una derivación si hace falta |
| Bloque de código | 12 pt | 12 pt | Sin fondo; respetar indentación del código |
| Entrada bibliográfica | 0 pt | 3 pt | Sangría francesa de 0.5 cm |

Los espacios de tabla y figura se refieren al conjunto completo, desde su primer elemento hasta su última nota, no a cada pieza por separado.

## 8. Portada y apertura integrada

### 8.1. Portada independiente

La portada comparte la alineación izquierda del cuerpo y utiliza su ancho útil. Su fuerza procede de la escala del título y de un bloque de información claro.

**Texto auxiliar y datos.** La clasificación, la descripción breve (por ejemplo, «Arquitectura y evidencia experimental»), el rótulo «Investigadores» y las especialidades se componen en Courier Prime Regular. Los nombres de investigadores se componen en Courier Prime Bold. En datos con etiqueta y valor, solo la etiqueta y sus dos puntos van en Courier Prime Bold: **Fecha de corte:** seguida de la fecha en Courier Prime Regular. Se aplica la misma lógica a «Árbol inspeccionado:» y otros datos equivalentes. No se extiende la negrita al valor ni a párrafos completos. Se mantienen Michelangelus Bold para el título y Michelangelus Italic para el subtítulo.

**Identidad en encabezado.** El logotipo se coloca arriba a la derecha con un ancho de referencia de 2,8 cm en página carta, conservando proporción y el mismo tamaño y posición en portada, preliminares, aperturas y páginas interiores. La clasificación y la descripción breve de portada ocupan la esquina superior izquierda, alineadas como bloque con el logotipo. Una regla negra de 0,35 pt debajo del conjunto separa el encabezado del contenido. Se reserva una altura de encabezado de 50 pt, con 12 pt de separación al cuerpo y margen superior de 3,1 cm para esta variante.

Secuencia de referencia, medida dentro del área de texto:

1. Clasificación del documento en la parte superior.
2. 12 pt de separación y una regla negra de 0.5 pt, opcional.
3. 48 pt hasta el bloque del título; si no hay regla, medir desde la clasificación.
4. Título en 38/42 pt.
5. 12 pt hasta el subtítulo; si no existe, eliminar también su espacio.
6. 30 pt hasta el nombre del autor.
7. 6 pt entre el autor y el contacto, cuando se incluya.
8. Lugar y fecha en un bloque inferior, con espacio flexible por encima y 3 pt entre sus líneas.

No repetir etiquetas evidentes cuando el dato se entiende por su posición y forma. Se permiten etiquetas precisas como «Fecha de corte:» siguiendo la regla de peso tipográfico anterior. No encerrar el título entre dos reglas por defecto. La portada conserva el encabezado de identidad con logotipo y separador, sin folio visible, y queda fuera de la numeración arábiga del cuerpo.

### 8.2. Apertura integrada

Para notas breves, se permite que título y comienzo del texto compartan la primera página, como en la muestra elegida. No es obligatorio gastar una página en una portada completa.

Usar clasificación 9.5/12 pt, 24 pt hasta el título 30/34 pt, 9 pt hasta el subtítulo y 18 pt hasta el autor. Desde el último metadato hasta el comienzo del contenido dejar 24 pt. Si se utiliza una regla de 0.5 pt en esta transición, repartir el espacio en 12 pt a cada lado.

Conservar el encabezado de identidad con logotipo y separador en esta primera página; puede omitirse el título abreviado de navegación. El folio puede aparecer. La apertura no debe reducir el primer tramo de contenido a unas pocas líneas: si no cabe un inicio sustancial, elegir portada independiente.

## 9. Párrafos, énfasis y continuidad

- Sangría ordinaria: 0.5 cm. Espacio antes y después: 0 pt.
- Primer párrafo tras un título: sin sangría.
- Después de una cita, tabla, figura o fórmula: sin sangría si continúa la misma unidad argumental; con sangría si inicia un párrafo nuevo. No añadir una línea vacía para expresar esta diferencia.
- Cursiva para títulos de obras, términos o énfasis semántico; negrita para definiciones y contrastes puntuales.
- Evitar párrafos completos en negrita y acumulaciones de énfasis en una misma línea.
- No usar espacios repetidos ni tabulaciones para justificar, alinear o sangrar.
- Revisar viudas, huérfanas, líneas finales demasiado cortas y secuencias visibles de guiones. Evitar más de dos líneas consecutivas terminadas con partición cuando sea posible.

La última línea de un párrafo justificado se alinea a la izquierda. No expandirla a todo el ancho. La ausencia de guionado en una aplicación no justifica introducir saltos manuales en cada línea.

## 10. Citas, epígrafes y frases clave

### 10.1. Cita breve

Integrada en el párrafo, con comillas «latinas» como primer nivel y “dobles” dentro de ellas. Mantiene el tamaño y el interlineado del cuerpo. No lleva cursiva solo por ser una cita. La referencia bibliográfica sigue el método elegido para el documento.

### 10.2. Cita extensa o blockquote

Una cita que ocuparía aproximadamente cinco líneas o más puede separarse del párrafo. Es una decisión de composición, subordinada al estilo de citación exigido cuando exista.

- Michelangelus Regular 10.5/13.5 pt, negro.
- Sangría izquierda y derecha: 0.75 cm.
- 12 pt antes y 12 pt después del conjunto.
- Sin fondo, borde, barra lateral ni comillas exteriores redundantes.
- Primer párrafo sin sangría; siguientes con sangría de 0.4 cm y 0 pt entre párrafos.
- Referencia integrada al final o en línea propia, separada 6 pt y alineada a la izquierda dentro del bloque.

Mantener unida una cita corta si cabe sin crear un vacío desproporcionado. Una cita de más de unas ocho líneas puede dividirse: dejar al menos dos líneas en cada página y conservar la atribución con las últimas líneas. No enviar una cita larga entera a la página siguiente si ocupa buena parte de una página.

### 10.3. Epígrafe

Usar 10.5/13.5 pt, preferentemente regular; la cursiva es opcional cuando cumple una función expresiva. Limitar el ancho aproximadamente a dos tercios de la columna, alineado a la izquierda. Dejar 6 pt hasta la atribución y 18 pt hasta el texto posterior. El epígrafe y su atribución permanecen juntos.

### 10.4. Frase clave del autor

Usar Michelangelus Bold 12/15 pt, sin comillas cuando sea una formulación propia. Dejar 18 pt antes y después. Limitar a una proposición breve, idealmente de una a tres líneas; si es más extensa, tratarla como prosa.

Puede precederse por una regla negra de 0.5 pt y 1.2 cm de longitud, con 6 pt hasta el texto. La regla es opcional y se usa con el mismo criterio en todo el documento. No duplicar literalmente una frase del cuerpo como recurso recurrente de relleno.

## 11. Definiciones y bloques formales

Categorías admitidas: Definición, Principio, Proposición, Observación, Resultado y Nota.

Componer el bloque en 11/15 pt, sobre blanco y sin marco. Integrar la etiqueta en negrita al comienzo: **Definición 1. Continuidad.** El contenido posterior se mantiene regular. Dejar 12 pt antes y después, sin sangría en el primer párrafo.

Si una etiqueta debe ocupar una línea independiente, dejar 3 pt hasta el texto. Numerar solamente cuando se necesiten referencias cruzadas. No crear un color ni una ornamentación diferentes para cada categoría.

Bloques breves: conservar unidos cuando sea razonable. Bloques extensos: permitir corte entre párrafos, conservar etiqueta con el inicio y al menos dos líneas en cada fragmento. No convertirlos en cajas indivisibles de una página completa.

## 12. Listas

Usarlas para enumeraciones reales, procedimientos o criterios paralelos. Mantener la prosa continua cuando las relaciones sean argumentativas.

- Cuerpo 11/15 pt.
- 9 pt antes y después de la lista.
- 3 pt entre ítems breves; 6 pt cuando contienen varios párrafos.
- Sangría del texto del ítem: 0.6 cm desde el margen de columna; marcador aproximadamente en 0.2 cm.
- Continuaciones alineadas con el texto del ítem, no con la viñeta.
- Máximo habitual de dos niveles; segundo nivel a 1.2 cm.

Conservar la frase introductoria con el primer ítem. Un ítem corto permanece unido; uno largo puede dividirse con un mínimo de dos líneas a cada lado del salto. No mantener una lista larga completa a costa de media página vacía.

## 13. Tablas

### 13.1. Construcción

Texto negro sobre blanco. Cabeceras en negrita, sin mayúsculas prolongadas. Cuerpo 10/12.5 pt; reducir a 9/11.5 pt solo en casos justificados. Si sigue sin caber, reorganizar columnas, dividir la tabla o usar una página apaisada.

Evitar cuadrícula completa y líneas verticales. Como base: regla superior e inferior de 0.6 pt y regla bajo cabecera de 0.4 pt. No trazar una línea por fila; separar agrupaciones mediante 6 pt adicionales o una regla puntual cuando sea necesaria.

- Separación horizontal entre columnas: 12 pt como referencia, equivalente a 6 pt por lado interior de celda.
- En tablas densas puede reducirse a 8 pt entre columnas.
- Espacio vertical mínimo de celda: 3 pt arriba y abajo, además del interlineado del contenido.
- Alineación superior de celdas multilínea; texto a la izquierda; números a la derecha o por separador decimal.
- Indicar unidades en cabecera y mantener la precisión numérica consistente.

### 13.2. Espacios del conjunto

Orden: **título → tabla → notas o fuente**.

- 12 pt desde el párrafo anterior hasta el título de tabla.
- Título 9.5/12 pt: etiqueta y número en negrita; descripción en regular.
- 6 pt desde el título hasta la regla superior.
- 6 pt desde el borde inferior de la tabla hasta las notas.
- Notas 9/11.5 pt; 3 pt entre notas distintas.
- 12 pt desde la última nota hasta el texto siguiente; si no hay notas, desde la tabla.

Mencionar la tabla en el texto antes de su aparición o en el pasaje inmediatamente relacionado. Numerar solo cuando se necesite identificarla o remitir a ella.

### 13.3. Tablas entre páginas

Mantener título, cabecera y al menos dos filas de datos juntos. Evitar dividir una fila ordinaria entre páginas. Si una sola fila excede una página, reestructurar su contenido o permitir un corte explícitamente controlado.

En tablas multipágina, repetir la cabecera en cada página y añadir «Tabla N (continuación)». Colocar las notas generales al final; repetir una aclaración únicamente si es imprescindible para leer un fragmento. No reducir toda la tabla para forzarla a una sola página.

## 14. Figuras y diagramas

Fondo blanco, trazos negros, rótulos legibles y ausencia de efectos decorativos. Usar diferencias de trazo, forma o etiquetas antes de depender de grises. El gris auxiliar puede expresar una relación secundaria si conserva legibilidad en impresión.

Orden: **figura → pie → fuente**.

- 12 pt entre prosa y comienzo de la figura.
- 6 pt entre figura y pie.
- Pie 9.5/12 pt: etiqueta en negrita y explicación en regular.
- 3 pt entre pie y fuente independiente; fuente 9/11.5 pt.
- 12 pt entre el último elemento y la prosa posterior.

Mantener figura y pie juntos. No separar el pie de la imagen por un salto de página. Revisar rótulos al tamaño final de reproducción; procurar al menos 9 pt. Las figuras grandes pueden ocupar una página propia.

## 15. Fórmulas y código

Las fórmulas independientes se centran en el ancho de texto; la numeración, cuando sea necesaria, se alinea a la derecha. Dejar 9 pt antes y después. Una fórmula breve puede permanecer en línea si no altera el interlineado.

Conservar la frase introductoria con la fórmula cuando sea posible. Dividir una derivación extensa en una relación matemática natural, sin aislar el número de ecuación ni una condición de validez. La puntuación forma parte de la oración que contiene la expresión.

El código usa monoespaciada de aproximadamente 9.5/12 pt, negro y fondo blanco, con 12 pt antes y después. Mantener la indentación original y evitar cortes que cambien el significado. Los bloques largos pueden dividirse entre líneas completas. No introducir color salvo que cumpla una función analítica necesaria.

## 16. Encabezados, folios y notas al pie

### 16.1. Navegación de página

Encabezado izquierdo: título abreviado en la familia auxiliar regular, 8.5/11 pt, negro. Derecho: logotipo de 2,8 cm de ancho, proporcional y uniforme. En portada, el bloque izquierdo contiene la clasificación y descripción breve en Courier Prime Regular; en aperturas de capítulo puede omitirse el título abreviado.

- Reservar 50 pt de altura para el encabezado con logotipo; comprobar que no invade el cuerpo.
- Separar su zona del cuerpo mediante 12 pt (`headsep` en LaTeX).
- Regla de encabezado: 0,35 pt, negra, debajo del conjunto de identidad. No repetir una regla decorativa en el pie.
- Folio en el borde exterior; a la derecha en documentos a una cara.
- Distancia de referencia entre el límite inferior del área de texto y la línea base del pie: 18 pt (`footskip` en LaTeX).
- Usar número de página simple. «Página X de Y» se reserva para documentos que necesiten control de integridad.

Conservar el logotipo y el separador en portada y aperturas de capítulo, con la misma posición y dimensiones que en las demás páginas. Suprimir solo el título abreviado cuando corresponda. El cuerpo comienza en página 1. En monografías pueden numerarse los preliminares por separado; decidirlo antes de maquetar.

### 16.2. Notas al pie

Michelangelus Regular 9/11.5 pt, negro. Separar el área de notas del cuerpo por un espacio total de referencia de 12 pt, incluyendo la regla y sus separaciones. Regla negra de 0.4 pt, de aproximadamente un cuarto del ancho de columna; dejar unos 4 pt entre regla y primera nota.

Dejar 3 pt adicionales entre notas; 0 pt entre párrafos de una misma nota. Usar sangría francesa de 0.35 cm para alinear el texto tras la llamada. Las llamadas se componen en superíndice conforme al estilo de citación adoptado.

Procurar que llamada y nota comiencen en la misma página. Una nota larga puede continuar en la siguiente; evitar que una nota absorba la mayor parte de la página cuando su contenido pueda incorporarse al cuerpo o a un apéndice.

## 17. Saltos de página y conservación de bloques

### 17.1. Saltos deliberados

- Después de una portada independiente.
- Al iniciar un capítulo de monografía.
- Antes de un apéndice principal.
- Antes de bibliografía cuando sea una sección extensa o corresponda a una monografía; en notas breves puede continuar en la misma página.

Las secciones y subsecciones ordinarias no empiezan página por obligación. En documentos digitales o a una cara, los capítulos empiezan en la siguiente página disponible. Solo se fuerza página impar cuando la edición encuadernada lo requiere expresamente. Una página en blanco de cortesía no lleva encabezado ni folio visible.

### 17.2. Condiciones de corte

- Al menos dos líneas del mismo párrafo a cada lado de un salto; preferir tres cuando la composición lo permita.
- Sección principal acompañada por al menos tres líneas de prosa; subsección y tercer nivel por dos.
- Nunca dejar un título aislado al pie de una página.
- Evitar terminar una página únicamente con la frase que anuncia una lista, cita, tabla o fórmula.
- Conservar atribución con el final de la cita; pie con figura; título y cabecera con el inicio de tabla.
- Mantener juntas las frases clave breves.
- Permitir que citas, listas y bloques formales extensos se dividan de forma controlada.

La regla de conservación no debe crear vacíos excesivos. Si provoca un hueco mayor que aproximadamente un tercio del área de texto, revisar el tamaño del bloque, su posibilidad de división y la ubicación de figuras antes de aceptar el salto.

### 17.3. Orden para resolver una página difícil

1. Eliminar saltos manuales y espacios vacíos accidentales.
2. Revisar estilos de conservación que abarcan demasiado texto.
3. Reubicar una figura o tabla dentro de la sección, manteniendo su relación con la primera mención.
4. Permitir cortes naturales de bloques largos.
5. Ajustar los espacios entre bloques hasta ±3 pt si hace falta, manteniendo una pauta consistente.
6. Si persiste el problema, modificar la composición del bloque o aceptar un final de página más corto.

No alterar el interlineado del cuerpo en una sola página, comprimir letras ni reducir fuentes localmente para hacer caber una línea. Preferir un borde inferior ligeramente irregular a espacios verticales muy estirados. Los saltos manuales se introducen al final de la edición y se revisan después de cambios sustanciales.

## 18. Enlaces, referencias y bibliografía

Enlaces en negro. En lectura digital, usar un subrayado fino o una identificación inequívoca como DOI o URL; no depender del color gris para indicar que algo es clicable. Mantener los enlaces activos al exportar.

Bibliografía en 10.5/13.5 pt, con sangría francesa de 0.5 cm y 3 pt entre entradas. Conservar cada entrada corta cuando sea posible; permitir cortes controlados en entradas largas, evitando dejar una línea sola. No separar manualmente DOI y URL con espacios que invaliden el enlace.

Elegir un único estilo de citas —por ejemplo, autor-fecha o notas y bibliografía— y aplicarlo de forma consistente. La identidad visual de este sistema no fija por sí misma un estándar bibliográfico.

## 19. Variantes por tipo de documento

| Tipo | Apertura | Organización y densidad |
|---|---|---|
| Nota conceptual breve | Integrada, por defecto | Pocas secciones; una o dos definiciones cuando sean necesarias |
| Ensayo | Integrada o portada, según extensión | Prosa continua, títulos selectivos, citas y frases clave contenidas |
| Informe técnico | Portada cuando ayude a identificar el documento | Secciones numeradas; tablas, fórmulas y referencias cruzadas |
| Monografía | Portada independiente | Capítulos en página nueva, margen interior adaptado, navegación por pares e impares |

La identidad permanece en la tipografía, el negro, la alineación y la jerarquía. No se exige idéntica densidad ni una portada completa a todos los textos.

### Formatos externos e IEEE

La versión autoral de referencia es de una columna y utiliza Michelangelus. Un trabajo destinado a una conferencia o revista debe usar la plantilla oficial vigente de ese destino; no se considera que sustituir la fuente y añadir una portada garantice conformidad con IEEE.

Si se necesita una cubierta autoral para circulación independiente, producirla como pieza separada y unirla únicamente a esa edición de lectura. La edición de envío conserva la estructura exigida por el receptor. Se retira la antigua plantilla híbrida `IEEEtran` con portada manual como referencia general de este sistema.

## 20. Implementación en procesadores de texto

Crear estilos con nombre para: cuerpo; primer párrafo; título; subtítulo; secciones 1–3; cita extensa; atribución; frase clave; bloque formal; lista; tabla; título de tabla; pie de figura; nota; bibliografía; encabezado y folio.

Aplicar tamaño e interlineado explícitos, sangrías y espacios de párrafo desde los estilos. En títulos activar «conservar con el siguiente»; en cuerpo activar control de viudas y huérfanas. En bloques cortos activar «conservar líneas juntas» cuando corresponda. No activarlo indiscriminadamente en todo el cuerpo.

En tablas, repetir filas de cabecera y desactivar la división de filas ordinarias entre páginas. Usar propiedades de celda para el relleno. Las distancias exteriores pertenecen al conjunto con título y notas: revisar las uniones para que no se sumen de manera accidental.

Para una portada independiente usar salto de página o de sección según lo que exija la numeración. Para capítulos usar «salto de página anterior» en el estilo correspondiente. No llenar páginas con retornos. Si el interlineado exacto recorta símbolos altos, adaptar el estilo de fórmula o nota afectado; no aceptar caracteres cortados.

Exportar PDF con fuentes incrustadas según sus permisos, enlaces activos y estructura de títulos. Comprobar el resultado exportado, además del archivo editable.

## 21. Base de implementación en XeLaTeX o LuaLaTeX

El siguiente **fragmento de preámbulo** fija la tipografía, los márgenes y la jerarquía básica. Requiere una distribución TeX con los paquetes indicados y una carpeta `fonts/` junto al documento con los cuatro archivos originales de Michelangelus. No utiliza pdfLaTeX.

No es una plantilla completa ni implementa por sí solo todas las reglas de este documento: los entornos de citas, tablas, notas, portadas y conservación de bloques deben configurarse conforme a las secciones anteriores. No se ha realizado una compilación de este fragmento como documento independiente.

```latex
\documentclass[11pt,letterpaper,onecolumn]{article}
\usepackage[letterpaper,top=3.1cm,bottom=2.4cm,
  left=2.6cm,right=2.6cm,headheight=50pt,
  headsep=12pt,footskip=18pt]{geometry}
\usepackage{fontspec}
\usepackage[spanish]{babel}
\usepackage{xcolor}
\usepackage{microtype}
\usepackage{titlesec}
\usepackage{needspace}
\usepackage{booktabs,longtable}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage[hidelinks]{hyperref}

\setmainfont{Michelangelus-Regular.ttf}[
  Path=fonts/,
  BoldFont=Michelangelus-Bold.ttf,
  ItalicFont=Michelangelus-Italic.ttf,
  BoldItalicFont=Michelangelus-BoldItalic.ttf,
  Scale=1.0]
\setsansfont{TeX Gyre Heros}
\setmonofont{Latin Modern Mono}

% Negro de una sola tinta para la salida impresa.
\definecolor{negroeditorial}{gray}{0}
\AtBeginDocument{\color{negroeditorial}}
\renewcommand{\baselinestretch}{1}
\makeatletter
\renewcommand\normalsize{%
  \@setfontsize\normalsize{11}{15}%
  \abovedisplayskip=9pt
  \belowdisplayskip=9pt
  \abovedisplayshortskip=9pt
  \belowdisplayshortskip=9pt}
\makeatother
\AtBeginDocument{\normalsize}

\setlength{\parindent}{0.5cm}
\setlength{\parskip}{0pt}
\setlength{\emergencystretch}{1em}
\raggedbottom
\clubpenalty=10000
\widowpenalty=10000
\displaywidowpenalty=10000

\titleformat{\section}
  {\fontsize{17}{21}\selectfont\bfseries}
  {\thesection.}{0.5em}{}
\titleformat{\subsection}
  {\fontsize{13}{17}\selectfont\bfseries}
  {\thesubsection.}{0.5em}{}
\titleformat{\subsubsection}
  {\fontsize{11}{14}\selectfont\bfseries\itshape}
  {\thesubsubsection.}{0.5em}{}
\titlespacing*{\section}{0pt}{24pt}{9pt}
\titlespacing*{\subsection}{0pt}{18pt}{6pt}
\titlespacing*{\subsubsection}{0pt}{12pt}{3pt}

\setlist{topsep=9pt,itemsep=3pt,parsep=0pt,
  partopsep=0pt,leftmargin=0.6cm}
\setlength{\textfloatsep}{12pt}
\setlength{\intextsep}{12pt}
\setlength{\floatsep}{12pt}
\setlength{\tabcolsep}{6pt}
\setlength{\heavyrulewidth}{0.6pt}
\setlength{\lightrulewidth}{0.4pt}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\sffamily\fontsize{8.5}{11}\selectfont
  Título abreviado}
\fancyhead[R]{\sffamily\fontsize{8.5}{11}\selectfont Ensayo}
\fancyfoot[R]{\sffamily\fontsize{8.5}{11}\selectfont\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}
```

En el desarrollo de la plantilla completa:

- Usar espacios descartables y `\addvspace` en las uniones de bloques; comprobar las interacciones con listas, títulos y flotantes. Los ajustes anteriores no garantizan automáticamente la regla del máximo en todas las uniones.
- Aplicar `\Needspace` o reservas equivalentes para títulos y bloques breves. Calcular el espacio con el título real, especialmente si tiene dos líneas.
- Usar `\clearpage` para inicios deliberados que deban descargar figuras y tablas pendientes; no al final de cada sección.
- Usar `longtable` para tablas multipágina; no encerrarlas en un flotante `table`.
- Configurar captions y notas con los tamaños y separaciones de este sistema, evitando contabilizar dos veces los 12 pt exteriores.
- Configurar citas y definiciones como entornos que puedan dividirse, en lugar de encerrar todo en `minipage`.
- Los 6 pt de `\tabcolsep` resuelven relleno horizontal; el relleno vertical de 3 pt por lado exige configuración adicional de filas. No sustituirlo ciegamente por un factor de interlineado.
- El modo `hidelinks` conserva enlaces activos pero no subrayados: en la edición digital añadir una indicación visible cuando el enlace no sea inequívoco por su texto.
- Definir la fuente y los tamaños matemáticos cuando el documento incluya fórmulas.

## 22. Control editorial antes de publicar

- [ ] Se usa la variante Michelangelus autoral y sus estilos originales, sin engrosamiento artificial.
- [ ] La portada usa Courier Prime Regular en textos auxiliares y valores, y Courier Prime Bold en nombres y etiquetas.
- [ ] El logotipo conserva tamaño y posición en todas las páginas; el separador fino mantiene distancia suficiente al cuerpo.
- [ ] Títulos, subtítulos, clasificación y cuerpo mantienen negro sobre blanco.
- [ ] El gris, si aparece, tiene una función concreta y excepcional.
- [ ] La portada o apertura integrada corresponde a la extensión y al uso del texto.
- [ ] La jerarquía funciona sin cajas de fondo, sombras ni reglas repetidas.
- [ ] El cuerpo conserva tamaño, interlineado y sangría consistentes.
- [ ] Los espacios se aplican mediante estilos, y las uniones de bloques no duplican distancias.
- [ ] Las citas se distinguen de las frases propias del autor y sus atribuciones permanecen vinculadas.
- [ ] Los títulos quedan acompañados por suficientes líneas de contenido.
- [ ] No hay viudas, huérfanas, títulos aislados ni páginas vacías accidentales.
- [ ] Tablas y figuras conservan títulos, pies, notas y unidades legibles.
- [ ] Las tablas multipágina repiten cabeceras y no rompen filas sin justificación.
- [ ] Las fórmulas no cambian el ritmo del cuerpo ni presentan símbolos ausentes.
- [ ] Las notas, referencias cruzadas, enlaces, numeración y bibliografía son coherentes.
- [ ] El PDF conserva las fuentes, los caracteres españoles y los enlaces.
- [ ] Se ha revisado una página densa, una apertura, una cita larga y una tabla al tamaño final.
- [ ] La impresión de prueba conserva trazos finos, jerarquía y contraste.

## 23. Criterio de evolución

Una modificación debe mejorar lectura, jerarquía, identidad o adecuación al contenido. Comparar siempre con la referencia elegida usando el mismo texto y tamaño de página.

La dirección adoptada es **Michelangelus original, negro profundo, títulos con presencia y espacios medidos**. El sistema debe sostener tanto una página de apertura como varias páginas de lectura continua; la contundencia de la primera no justifica sobrecargar las siguientes.


## 24. Revisión editorial 3.2: legibilidad, escala y narración

El cuerpo, las listas y los bloques formales usan 11/15 pt. El cambio afecta la
distancia efectiva entre líneas base, sin aplicar un multiplicador adicional.
Las escalas específicas de tablas, pies, bibliografía y portada se conservan.

Los 12 pt exteriores pertenecen al conjunto completo de figura o tabla, pie y
fuente; los 6 pt interiores separan imagen y pie o título y tabla. Los espacios
contiguos se resuelven por el mayor, sin acumularlos. Las composiciones deben
comprobar encabezados, rótulos y notas: no se admiten solapamientos, recortes ni
correcciones mediante desplazamientos negativos. Una tabla larga puede dividirse,
con cabecera repetida y rótulo de continuación; no debe empujar su introducción
a una página casi vacía.

Los diagramas se dimensionan por información y legibilidad, sin ampliar todos al
ancho de columna. Un esquema simple tiene como referencia 110–140 mm de ancho,
55 mm de altura gráfica y unos 75 mm incluyendo pie y fuente. Se preservan
proporciones y rótulos de al menos 9 pt efectivos como objetivo de aceptación.
Recomponer etiquetas y conexiones precede a aumentar superficie. Para diagramas
generales se utiliza inicialmente un máximo de 140 × 70 mm; dimensiones mayores
requieren justificación editorial registrada. El número de nodos por sí solo
no determina la complejidad. Las gráficas cuantitativas y la geometría 3D
conservan dimensiones justificadas por sus detalles.

En prosa, tablas, pies y textos alternativos se describen las relaciones mediante
oraciones o pasos numerados. No se utilizan flechas textuales, ASCII o Unicode
como sustituto de una explicación. La notación matemática de aplicaciones,
implicaciones o evolución se conserva cuando tiene significado formal definido.
Las flechas de diagramas y lenguajes técnicos son legítimas. Un control automático
señala casos narrativos para revisión, sin reemplazarlos mecánicamente.

Esta revisión conserva la identidad autoral, fuentes originales, logo, márgenes
y monocromo. TVS 1.0 incorpora estos criterios como revisión editorial r2,
sin modificar los protocolos científicos ni su esquema de resultados.


## 25. Componentes de composición y revisión editorial r3

La portada agrupa título y subtítulo en una sola unidad. Aplicar las métricas
38/42 y 15/19 pt en bloques explícitos, con 12 pt entre ambos; no obtener estas
distancias acumulando separaciones de párrafos. Cada investigador tiene un
bloque equivalente, con nombre en Courier Prime Bold 11/15 pt y contribución
en Regular 11/15 pt. Conservar la asociación individual y la atribución de las
fuentes; la portada no sustituye sus registros históricos de autoría.

El resumen presenta la síntesis científica. Convenciones epistemológicas y guía
de lectura forman una unidad preliminar separada, con rótulo propio. En estos
bloques, todos los párrafos comienzan sin sangría y se separan 6 pt. El cuerpo
ordinario conserva su sangría de 0,5 cm y el interlineado 11/15 pt.

Reutilizar los componentes de templates/composition.typ y filters/composition.lua.
Las etiquetas formales se reconocen al principio de un párrafo en negrita:
Definición, Proposición, Demostración, Principio, Resultado, Observación y Nota.
El bloque usa 12 pt exteriores, primer párrafo sin sangría y texto regular tras
la etiqueta. No aplicar una caja indivisible a demostraciones extensas.

Las tablas textuales usan alineación izquierda y superior; conservar las
alineaciones numéricas explícitas. La continuación ocupa una fila de ancho
completo antes de las cabeceras repetidas. No insertar el rótulo en la columna
de identificadores. La clase tvs-continued recibe reference con el ID de tabla.
Revisar también los delimitadores Markdown: una barra de cardinalidad no puede
convertirse en separador de columnas.

La clase tvs-references aplica 10,5/13,5 pt, texto a la izquierda, columna de
rótulos de 0,5 cm y 3 pt adicionales entre entradas. La regla debe alcanzar las
entradas producidas por citeproc; no basta con seleccionar bibliography cuando
el exportador genera bloques. Los bloques independientes requieren restituir
el leading entre sus líneas base antes de sumar los 3 pt de separación.
Conservar entradas cortas unidas y permitir tratamiento específico de entradas
que excedan una página. La nota metodológica de consulta pertenece a procedencia.

Las matrices y expresiones de varias filas se componen fuera de línea, con
9 pt exteriores y relación narrativa explícita. Una prueba de interlineado
con texto sencillo no acredita ausencia de colisiones matemáticas. La revisión
incluye fórmulas altas, párrafos posteriores, entradas bibliográficas y una
continuación de tabla. Registrar hashes del PDF y HTML realmente inspeccionados.
