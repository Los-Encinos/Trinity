# TRINITY
## Estándar de representación científica y visualización — TVS 1.0

**Estado:** Versión de adopción inicial · **Fecha:** 6 de noviembre de 2026  
**Ámbito:** Figuras, gráficas, diagramas, geometría tridimensional y tablas de la línea de investigación Trinity.  
**Relación editorial:** Complemento visual del sistema editorial de Trinity; no modifica por sí mismo la maquetación general de sus documentos.  
**Aprobación:** Propuesta técnica lista para revisión del equipo de investigación; no constituye una norma de una revista externa.

---

### 1. Declaración editorial

> **Claridad antes que cromatismo.** Trinity adopta una identidad monocromática intencional, centrada en estructura, contraste, geometría y espacio negativo. El color solo se incorpora cuando transmite una dimensión científica cuya interpretación empeoraría de forma material en monocromo.

Esta es una decisión de presentación, no una afirmación de superioridad universal del blanco y negro. La inteligibilidad, la fidelidad y las normas del medio de publicación prevalecen sobre la identidad visual.

### 2. Principios normativos

1. **Fidelidad:** ninguna técnica visual podrá ocultar resultados, sugerir comparaciones injustificadas o alterar la interpretación de las magnitudes.
2. **Univocidad:** cada color, tono, trazo, textura, tamaño o símbolo debe tener significado identificable en la figura o en su leyenda.
3. **Reproducibilidad:** toda figura empírica debe rastrearse hasta fuentes de datos, script, parámetros, versión, semilla si aplica y fecha.
4. **Independencia cromática por defecto:** la figura debe ser interpretable en escala de grises, salvo excepción razonada y documentada.
5. **Legibilidad al tamaño final:** la evaluación se realiza en la composición impresa, no solo ampliada en pantalla.
6. **Simplicidad estructural:** ante la saturación visual se simplifica o divide la representación antes de aumentar colores.
7. **Honestidad técnica:** distinguir datos reales, datos sintéticos, ejemplos conceptuales y representaciones ilustrativas.

### 3. Paleta oficial de trabajo

| Token | HEX | Función normativa |
|---|---|---|
| `ink` | `#111111` | Texto, ejes, contorno principal, serie prioritaria |
| `graphite` | `#444444` | Serie secundaria, conexiones y etiquetas secundarias |
| `slate` | `#777777` | Serie terciaria, trazos suplementarios |
| `silver` | `#AFAFAF` | Regiones auxiliares y rejillas especiales |
| `grid` | `#D9D9D9` | Líneas guía tenues, separadores |
| `wash` | `#F2F2F2` | Zonas de soporte, no fondos grandes obligatorios |
| `paper` | `#FFFFFF` | Fondo de todas las figuras impresas |

No se aprueba verde ni índigo como acento de marca del sistema de figuras. El logotipo oficial permanece en blanco y negro; **no se repite dentro de cada gráfico**. Su uso corresponde a la composición del documento, cubierta o encabezado cuando aplique.

**Color excepcional de datos — no paleta corporativa:**

- Datos **cíclicos** (fase angular): `twilight` de Matplotlib, con límites explícitos (por ejemplo `[-π, π]`), barra de color y una segunda vista cuando sea útil.
- Datos **secuenciales** cuando una escala gris impida discriminar regiones relevantes: `cividis` o una alternativa evaluada perceptualmente, con barra de color.
- Datos **divergentes** alrededor de un centro: preferentemente dos vistas monocromáticas o contornos de signo; si resulta insuficiente, mapa divergente con centro numérico indicado.

Toda excepción cromática debe anotar: *variable codificada, por qué falla el monocromo, paleta, rango, normalización y comprobación de accesibilidad*. Queda descartado `jet` como opción predeterminada.

### 4. Tipografía y geometría de las figuras

| Parámetro | Valor inicial | Observación |
|---|---|---|
| Fuente en gráficas | `DejaVu Serif` | Disponible ampliamente; reemplazar por serif editorial instalada y comprobada si fuera conveniente |
| Etiquetas de eje | 9 pt | Nunca inferiores a 7 pt al tamaño final |
| Marcas y leyenda | 8 pt | Ajustar según legibilidad real |
| Trazo principal | 1.6 pt | Color `ink` |
| Trazo secundario | 1.2–1.4 pt | Gris + patrón o marcador diferente |
| Ejes | 0.8 pt | Preferir izquierda e inferior cuando sea adecuado |
| Rejilla | 0.45 pt | `grid`, solamente si facilita lectura |
| Marcadores | 3–5 pt | Círculo, cuadrado y triángulo; evitar redundancias ornamentales |
| Fondo | Blanco | Sin sombras, brillos ni degradados decorativos |
| Columna simple | **85–90 mm** | Objetivo provisional, adaptable a la revista |
| Ancho completo | **170–180 mm** | Objetivo provisional, adaptable a la revista |
| Rasterización | ≥300 dpi al tamaño de colocación | Para 3D y otros contenidos no vectoriales |

Los tamaños de columna son **perfiles internos de diseño**, no exigencias universales de IEEE ni de otras editoriales. La publicación de destino manda. Pies de figura y numeración corresponden a Quarto; se evitan títulos largos dentro del área de datos.

### 5. Catálogo cerrado de motores

| Categoría | Motor único | Archivo fuente | Salida preferida |
|---|---|---|---|
| Diagrama de componentes / dependencias | **Graphviz (DOT)** | `.dot` | `.svg` en archivo final; Quarto `{dot}` para prototipos rápidos |
| Gráfica cuantitativa 2D, campos escalares y estadísticas | **Matplotlib** | `.py`, `.csv` | `.svg` y copia `.png` cuando haga falta |
| Geometría 3D, mallas y superficies | **PyVista** | `.py`, malla/datos | `.png` de alta resolución + fuente |
| Tablas de datos | **Pandas + tablas nativas de Quarto** | `.csv`, `.py` o `.qmd` | Tabla con `tbl-` y pie de tabla |
| Ecuaciones | **Matemáticas nativas de Quarto** | `.qmd` | Render nativo con `eq-` |
| Fotografías / recursos externos | **Quarto** | Original con licencia y atribución | Imagen nativa con texto alternativo |

`NumPy` es dependencia numérica, no un motor visual. No incorporar Mermaid, Plotnine, Plotly u otro motor sin registrar limitación concreta y decisión técnica aprobada. El objetivo es reducir decisiones ambiguas del agente, no prohibir mejoras futuras.

**Nota sobre Graphviz:** Quarto soporta directamente bloques `{dot}`, pero normalmente utiliza PNG al producir salidas impresas. Para diagramas que deban conservar trazos vectoriales se recomienda generar SVG mediante el comando de Graphviz `dot -Tsvg` e insertar el recurso en Quarto. Esto **no agrega otra biblioteca de visualización**.

### 6. Reglas por familia de figura

#### 6.1. Curvas y comparaciones
- Máximo recomendado: **cuatro series distinguibles** por panel. Más series requieren pequeños múltiplos, tabla complementaria, reducción justificada o separación por familias.
- Diferenciar series por **tono + patrón de línea + marcador**; no depender solo de tonos vecinos.
- Ejes con unidad; etiquetar directamente las curvas cuando elimine ambigüedad.
- Barras parten de cero salvo justificación explícita; en gráficos de líneas puede utilizarse un intervalo de eje acotado sin ocultar esa decisión.
- Reportar claramente media/mediana, número de repeticiones y método de dispersión/intervalo cuando aplique.

#### 6.2. Campos escalares y topología
- Empezar por escala `Greys` o `Greys_r` monotónica con leyenda, dominio y unidades.
- Añadir isolíneas si mejoran lectura; no dibujar más de las que puedan distinguirse.
- Informar normalización, saturación de extremos y el significado de blancos/negros.
- Para fase y amplitud complejas, priorizar paneles separados (módulo/fase); si se usa paleta de fase, debe ser **cíclica**, con límites y leyenda.

#### 6.3. Diagramas Graphviz
- Fondo blanco, nodos con contorno `ink` y relleno blanco; líneas `graphite`.
- Agrupar módulos mediante clústeres de borde fino, **solo** si esas agrupaciones tienen significado real.
- No atribuir capacidad operacional a módulos aún conceptuales; etiquetar “propuesto”, “experimental” o “implementado” según evidencia.
- No confundir jerarquía gráfica (posición) con jerarquía científica (relación).

#### 6.4. Figuras tridimensionales PyVista
- Fondo blanco, iluminación sobria; cámara, proyección, escala y recorte registrados.
- Transparencia y sombras son ayudas de profundidad, no datos cuantitativos por defecto.
- Dar vistas complementarias (ortogonales, cortes o niveles) cuando una proyección oculta elementos críticos.
- Acompañar con ejes o escala física cuando exista magnitud espacial; no insinuar tamaño físico para una construcción abstracta.
- Color volumétrico solo con la excepción definida en el §3; en campos y mallas conservar barra de color si codifica una magnitud.

#### 6.5. Tablas
- Sin fondos de color decorativos ni cuadrícula completa; preferir separadores horizontales mínimos.
- Encabezados claros, cifras alineadas, unidades en título/columna y precisión significativa consistente.
- Decir si son valores ilustrativos, crudos, agregados o estimados.
- Un cuadro demasiado ancho se divide o se desplaza a material complementario.

### 7. Nombres, semántica y trazabilidad

- Figura: `fig-tri-<estudio>-<descripcion>` en Quarto; nombre de archivo `fig_tri_<estudio>_<descripcion>_vNN.svg`.
- Tabla: `tbl-tri-<estudio>-<descripcion>`; ecuación `eq-tri-<descripcion>`.
- Cada figura experimental tendrá un registro en `figure_manifest.csv` con ID, tipo, ruta, código generador, dataset, versión, parámetros/semilla y naturaleza de los datos.
- El texto alternativo describe **qué se representa y la tendencia relevante**, no solo “gráfica”. La leyenda/caption describe variables, método, unidades y contexto suficiente.
- El código puede regenerar el archivo. Si requiere manipulación posterior, se versiona la intervención o se vuelve al script.

### 8. Comprobación editorial: aceptación y rechazo

**Revisión de contenido** — ¿La figura responde a una pregunta científica? ¿Los valores y unidades corresponden con su fuente? ¿Las escalas o interpolaciones pueden inducir una lectura incorrecta? ¿Se explicitan incertidumbres y convenciones?

**Revisión visual** — ¿Es legible a 90 mm? ¿Las series son distinguibles sin color? ¿Las tramas, contornos y transparencias no se solapan de manera destructiva? ¿La leyenda es suficiente? ¿Hay espacio negativo?

**Revisión técnica** — ¿El archivo abre sin recursos remotos? ¿Reproduce su código? ¿Contiene ID/caption/alt text? ¿Está documentado cualquier uso excepcional del color? ¿Funciona en el PDF destino?

**Criterios de rechazo directo:** datos sin procedencia presentados como resultados; visualización que oculta deliberadamente comparadores; gráfico de barras con eje truncado sin advertencia; curva estadística sin aclarar estadístico; 3D que oculte las relaciones imprescindibles; uso de color que solo decore sin función; texto ilegible a tamaño final.

### 9. Pruebas de aceptación realizadas y límites

Los laboratorios visuales anteriores orientaron la decisión: (i) amplitud + fase necesita representación cromática o paneles independientes; (ii) la red 3D muy densa requiere vistas/cortes y no simplemente color; (iii) ocho series superpuestas necesitan separación estructural. **Fueron pruebas exploratorias con datos sintéticos**, no un estudio perceptual formal ni una prueba con lectores de tamaño muestral establecido. No se declara rendimiento medido de interpretación.

### 10. Implementación mínima en Quarto

- Quarto administra texto, referencias `fig-` y `tbl-`, ecuaciones y exportación. En este paquete la salida PDF usa **el formato Typst incluido en Quarto**, sin requerir instalación independiente.
- Matplotlib usa `styles/trinity.mplstyle`.
- Graphviz usa `diagrams/arquitectura.dot` y exportación a SVG con `scripts/build_diagram.py`.
- PyVista usa `scripts/build_geometry.py` para un ejemplo de esfera e intersección geométrica **ilustrativo**.
- Pandas sirve para lecturas y tablas reproducibles; no se adoptan frameworks secundarios de tablas.
- `AGENTS.md` contiene las reglas operativas para sistemas de IA, junto con un catálogo cerrado.

### 11. Prioridades de implementación

1. Adoptar paleta y estilo `.mplstyle`, junto con las normas de legibilidad y archivos.
2. Incorporar generadores y referencias en documentos Quarto.
3. Verificar en papel o PDF al tamaño previsto, no solo en pantalla.
4. Validar al menos una muestra real de cada familia con datos de Trinity y registrar excepciones.
5. Revisión de la versión 1.0 tras los primeros documentos de investigación reales.

### Referencias técnicas

- Quarto — Python: https://quarto.org/docs/computations/python
- Quarto — Diagramas DOT: https://quarto.org/docs/authoring/diagrams.html
- Quarto — Figuras y referencias: https://quarto.org/docs/authoring/figures-and-layout.html
- Quarto — Typst integrado: https://quarto.org/docs/output-formats/typst.html
- Matplotlib — Estilos: https://matplotlib.org/stable/users/explain/customizing.html
- Matplotlib — Selección de mapas de color: https://matplotlib.org/stable/users/explain/colors/colormaps.html
- PyVista — Capturas: https://docs.pyvista.org/api/plotting/_autosummary/pyvista.Plotter.screenshot.html

**Fin de la especificación TVS 1.0.**
