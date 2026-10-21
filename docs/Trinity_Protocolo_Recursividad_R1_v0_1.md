# Trinity R1 v0.1: primera generación geométrica interior

Identificador: **trinity-recursion-r1-v0.1**. Verificación determinista de una sola
aplicación de la construcción candidata de las secciones 8.2 y 8.3 de la
[propuesta Trinity](../references/Trinity_Propuesta_v0_1_1.pdf): G0 -> G1.
La creación de geometría no cambia un registro cuántico.

## 1. Procedencia y contratos matemáticos

| Elemento | Procedencia |
| --- | --- |
| Centroide volumétrico, holgura y radio eta*delta | Construcción candidata de Trinity, ecuaciones (14)-(15) |
| Contención de la bola hija | Consecuencia matemática, Proposición 8.1 |
| Centroide en el punto medio para radios iguales | Consecuencia matemática por simetría |
| Selección de parejas circulares, eta=1/2, casos y transformaciones | Elección del protocolo |
| float64, identificadores, umbrales y registro | Convención de implementación |
| Generaciones sucesivas, fusión y transferencia cuántica | Problema pendiente |

Se usa una unidad común L. Las progenitoras tienen radio común r>0. Para cada
pareja seleccionada de centros c1,c2 y distancia 0<d<2r:

\[
V=\frac{\pi(4r+d)(2r-d)^2}{12},\qquad
\mathbf m=\frac{\mathbf c_1+\mathbf c_2}{2},\qquad
\delta=r-\frac d2,\qquad r'=\eta\delta,\quad\mathbf c'=\mathbf m.
\]

La inversión respecto del punto medio conserva la lente y cambia el signo de
cada desplazamiento respecto de ese punto. El primer momento relativo se anula;
por ello su centroide coincide exactamente con m. La implementación evalúa esa
expresión en float64. "Analítico" describe la expresión, no aritmética exacta.

Para cada progenitora, registrar el margen calculado desde la hija almacenada:

\[
h_i=r_i-\|\mathbf c'-\mathbf c_i\|-r',\qquad
\min_i h_i=(1-\eta)\delta>0.
\]

Para todo punto y de la bola hija, incluida su superficie,
||y-ci|| <= ||y-c'||+||c'-ci|| <= r'+||c'-ci|| <= ri.
Esta desigualdad prueba la contención completa. El radio propuesto es eta veces
la holgura del centroide; no se resuelve un problema general de esfera inscrita máxima.

## 2. Casos y selección

Las corridas representan r=1 L y eta=1/2. Los cuatro casos de pareja usan centros
(0,0,0) y (d,0,0), con d/r en {0.5,1,1.5,1.75}. El ejemplo mínimo d/r=1 se
calcula una vez y se comparte con la caracterización.

| Caso | Centroide (L) | Volumen de lente (L³) | Holgura (L) | Radio hijo (L) | Margen mínimo (L) |
| --- | --- | --- | --- | --- | --- |
| Pareja d=1 | (1/2,0,0) | 5*pi/12 | 1/2 | 1/4 | 1/4 |
| Pareja 12 de tres esferas | (-3/4,0,0) | 11*pi/96 | 1/4 | 1/8 | 1/8 |
| Pareja 23 de tres esferas | (3/4,0,0) | 11*pi/96 | 1/4 | 1/8 | 1/8 |

El caso de tres esferas usa centros (-1.5,0,0), (0,0,0), (1.5,0,0), radios uno
y selecciona exclusivamente 12 y 23. La pareja 13 dista 3 L y está separada:
esto certifica que la intersección triple es vacía, sin un algoritmo de volumen triple.
Las dos hijas distan 3/2 L y sus superficies quedan separadas por 5/4 L.

Selección y admisibilidad son independientes. Una pareja seleccionada produce:

| Estado | Conducta |
| --- | --- |
| `generated` | Pareja circular, radio positivo y ambos márgenes/r > 1e-12; hija incorporada a G1 |
| `inactive_coincident` | d=0; volumen positivo, exclusión por la política de R1 |
| `inactive_tangent` | d=2r; volumen cero |
| `inactive_separate` | d>2r; volumen cero |
| `unresolved_near_boundary` | Pareja circular con candidato cuya contención positiva no se resuelve al umbral; candidato conservado e hija ausente de G1 |

La selección vacía genera G1 vacía. No se detectan ni activan automáticamente
otras parejas. La clasificación de fronteras reutiliza el contrato existente,
sin redondear distancias a coincidencia o tangencia.

## 3. Interfaces, generaciones y coincidencias

```python
from trinity import Geometry, Sphere, generate_first_generation, run_recursion_r1_protocol

parents = Geometry((Sphere("a", (0, 0, 0), 1), Sphere("b", (1, 0, 0), 1)), "L")
result = generate_first_generation(parents, [("a", "b")], eta=0.5)
child = result.first_generation.spheres[0]
report = run_recursion_r1_protocol()
```

El generador y el protocolo no escriben archivos. `FirstGenerationResult` conserva
`initial_generation`, `first_generation`, `selected_pairs`, `eta`, `attempts`,
`coincidences` y `tolerance`. Cada generación tiene índice, esferas y unidad;
`accumulated` devuelve una tupla para inspección que admite radios distintos.
No se convierte en `Geometry`, cuyo contrato sigue exigiendo radios iguales.

Cada intento conserva progenitoras, identificador de hija, generación, intersección
de origen (distancia, clasificación, volumen, fracción), eta, estado, centroide,
método analítico, holgura, radio candidato, márgenes dimensionales y normalizados.
La hija `child` solo existe cuando se acepta. Los inactivos no tienen candidato.

Identificadores: prefijo `g1:` seguido del JSON compacto de los dos identificadores
progenitores ordenados. Se escapan caracteres mediante JSON y se rechazan colisiones
con identificadores iniciales. El orden de esferas o parejas no altera los linajes.
No se reutilizan coordenadas como identidad. Los resultados son dataclasses inmutables
con tuplas; los identificadores originales se conservan.

Por cada pareja de hijas se registran distancia de centros/r y diferencia de radios/r.
Si ambas son <=1e-12, se marca coincidencia potencial. Todos los registros y sus
linajes permanecen presentes. Ese diagnóstico numérico no define equivalencia física,
no fusiona registros y no determina una política para generaciones posteriores.

Entradas inválidas producen ValueError: geometría incompatible, identificadores
desconocidos o repetidos, soporte distinto de dos, parejas repetidas incluso invertidas,
eta no real finita o fuera de (0,1). Sphere y Geometry validan coordenadas y radios.
Los valores no finitos o volúmenes positivos no representables producen errores;
un radio candidato que redondea a cero queda no resuelto y no se incorpora a G1.
No se desplazan centros ni se reparan radios. Solo se construye G1.

## 4. Contraste independiente y aceptación

El verificador obtiene referencias desde los parámetros declarados, antes de ejecutar
el generador. Compara además la geometría devuelta y mide los márgenes de la hija
almacenada. No usa los candidatos calculados como sus propias referencias.

Para la cuadratura, sea t=d/r, a=1-t/2 y u=s/r. Las secciones normalizadas tienen área

\[
\widetilde A(u)=\pi[1-(|u|+t/2)^2]
=\pi(a-|u|)(1+|u|+t/2),\qquad -a\le u\le a.
\]

La forma factorizada evita restar cuadrados próximos. SciPy integra el volumen y
primer momento separando los intervalos en cero, con epsabs=epsrel=1e-12.
El centroide axial numérico es momento/volumen. Se guardan los cuatro resultados
parciales, evaluaciones, estimaciones de error, estimación propagada del centroide
y mensajes de convergencia. Estas estimaciones de QUADPACK no son cotas rigurosas.
Ningún resultado de cuadratura interviene en la construcción de hijas.

Se utiliza float64 sin muestreo. Las comparaciones normalizan longitudes por r y
volúmenes por r³, con atol=rtol=1e-12. Todo margen de hija aceptada debe ser
estrictamente mayor que 1e-12*r; el radio debe ser positivo. Los mensajes de
convergencia, discrepancias, resultados no finitos y excepciones impiden aceptación.
El control esperado `unresolved_near_boundary` sí acredita el comportamiento previsto.

Hay 28 evaluaciones: cinco geometrías principales con tres transformaciones separadas
(20), cuatro fronteras/controles de resolución (d/r=0,2,2.5,2-1e-13), selección solo
12, selección vacía, permutación y coincidencia de hijas con linajes diferentes.
Las transformaciones son traslación (2r,-r,3r), rotación pi/3 sobre z y escala dos.
Se verifican activación, identidad, centros, radios, márgenes, fracciones y volúmenes.
La escala duplica radios/márgenes y multiplica volúmenes por ocho.

El control de hijas coincidentes usa parejas entre (-0.5,0,0),(0.5,0,0) y
(0,-0.5,0),(0,0.5,0), conservando las dos hijas en el origen de radio 1/4.
Las pruebas añaden eta=1/4 y 3/4, umbrales de coincidencia, entradas inválidas,
fallos deliberados de centro/radio/selección, convergencia y exportación.
La suite anterior (incluidos protocolos cuánticos y notebooks), Ruff y formato
deben aprobar. Los tests guardan figuras y corridas solo en directorios temporales.

## 5. Registro y conclusión permitida

```powershell
uv run --locked python -m trinity verify-recursion-r1 --output results/trinity_recursion_r1_v0_1_run01
```

El directorio debe ser nuevo. Para repetir, elegir otro nombre; no se sobrescriben
corridas. Código de salida: 0 aceptada, 1 fallo numérico/procedencia/artefactos,
2 argumentos inválidos o imposibilidad de crear/escribir el registro.

- `report.json`: parámetros, fórmulas, referencias, generaciones, intentos,
  coincidencias, cuadraturas y cada comprobación con resultado, tolerancia y error.
- `manifest.json`: fecha UTC, intérprete y versiones, revisión/cambios Git, comando,
  hashes SHA-256 de fuentes, pruebas, bloqueo, PDF, protocolo y artefactos.
- `sources.zip`: contenido exacto de las fuentes identificadas, incluidas las nuevas
  sin commit. Un cambio durante la corrida impide aceptación.
- `summary.md`: resultados, fallos, interpretación acotada y enlaces a evidencias.
- `pair_generation` y `three_generation`, PNG/SVG: vistas 3D ortográficas con
  ejes de igual escala y cortes z=0, generaciones diferenciadas y unidades L.

Cada excepción conserva parámetros y resultados disponibles; el resto de casos
se intenta. Fallos numéricos omiten figuras de aceptación. Un fallo al exportar
conserva el informe, marca artefactos incompletos e impide aceptación.
Para reproducir, restaurar la revisión registrada y las fuentes archivadas,
usar uv sync --locked y ejecutar con otra carpeta de salida. Rigen las tolerancias,
sin promesa de identidad binaria entre plataformas.

La conclusión permitida es conformidad de la primera aplicación geométrica con
la regla candidata y sus desigualdades. La continuidad de la recursividad, las
intersecciones múltiples generales, fusión, presupuesto de crecimiento y transferencia
cuántica siguen pendientes en el [roadmap](RESEARCH_ROADMAP.md).
