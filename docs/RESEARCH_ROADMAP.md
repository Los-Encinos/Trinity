# Preguntas de investigación pendientes de Trinity

Base: `references/Trinity_Propuesta_v0_1_1.pdf`, portada Trinity v0.1, 14 de octubre
de 2026. Este registro conserva las preguntas abiertas para preparar v0.2.
Las condiciones de avance son requisitos documentales y matemáticos; no autorizan
por sí solas experimentos ni incorporan nuevos postulados al núcleo.

El núcleo actual implementa las ecuaciones (5)-(11), dos parejas solapadas con
generadores de la sección 7.2 y casos de prueba explícitos. La posibilidad de
representar un producto de Pauli sobre tres o más participantes es algebraica;
no equivale a tener un término geométrico triple definido.

## 1. Interacciones triples y superiores

- **Estado en v0.1:** la definición 3.2 distingue intersección superficial `I_A`
  de región volumétrica `K_A`. La sección 7.1 propone ZZZ y `g_A=V_A/V_ref,A`,
  con referencia positiva por elegir. No proporciona un algoritmo general de
  detección ni una función de acoplamiento completa para esas regiones.
- **Decisiones faltantes:** representar soluciones superficiales vacías, puntuales
  o degeneradas; decidir método y error de integración del volumen común;
  especificar `V_ref,A`, sus unidades y simetrías, y fijar la función de acoplamiento.
  El solapamiento de todas las parejas no certifica una intersección triple.
- **Validaciones necesarias:** ejemplos geométricos con solución conocida, contactos
  de volumen cero, casos degenerados, cotas de volumen, convergencia y error del
  cálculo; invariancia ante movimientos rígidos y, si la regla lo exige, escala.
  Comprobar unitariedad e independencia entre error geométrico y error algebraico.
- **Condición para implementar:** especificación matemática versionada con dominio,
  normalización y regla de acoplamiento, algoritmo con tratamiento de degeneraciones
  y tolerancias, y casos de aceptación independientes. No escoger una normalización
  solo porque facilite la programación.

## 2. Activación y redundancias

- **Estado en v0.1:** ecuación (1), `alpha(A;G)=1` implica intersección superficial
  no vacía; no exige la implicación inversa. La sección 7.1 deja abierta la selección
  de todas las subintersecciones o únicamente hiperrelaciones máximas. El software
  actual adopta, como convención acotada, parejas circulares seleccionadas explícitamente.
- **Decisiones faltantes:** criterios por cardinalidad, tratamiento de coincidencias
  y tangencias, papel del volumen cero, coexistencia de parejas y triples, presupuesto
  de operaciones y significado de redundancia. Separar equivalencia geométrica de
  equivalencia de operadores.
- **Validaciones necesarias:** cumplimiento de (1), casos con subintersecciones,
  invariancia bajo relabelado coherente, selección reproducible y efectos de las
  tolerancias. Verificar que desactivar relaciones no se presente como identidad
  matemática entre dinámicas diferentes.
- **Condición para implementar:** política explícita, versionada y justificada,
  con ejemplos positivos/negativos y costos de enumeración declarados; cualquier
  política alternativa deberá conservar su identidad en los registros.

## 3. Composición, simultaneidad y Hamiltonianos

- **Estado en v0.1:** A5 y secciones 5.3/7.2 requieren un orden declarado; se da
  el ejemplo XX12/ZZ23 y se propone un Hamiltoniano como alternativa. La versión
  actual implementa calendarios secuenciales, incluidos ambos órdenes del ejemplo.
- **Decisiones faltantes:** semántica de simultaneidad, duración, unidades de energía
  de `J_A`, valor/unidades de hbar y posibles dependencias temporales. Precisar si
  se implementará evolución exacta o una aproximación y su tolerancia.
- **Validaciones necesarias:** controles conmutativos y no conmutativos, orden
  temporal correcto, conservación de norma, consistencia dimensional, comparación
  con soluciones exactas pequeñas y convergencia de cualquier descomposición.
  Un producto de exponentiales no sustituye sin justificación a la exponencial
  de una suma no conmutativa.
- **Condición para implementar:** especificación del calendario o Hamiltoniano,
  semántica temporal, unidades y presupuesto de error, con oráculos independientes.

## 4. Recursividad geométrica y descendientes

- **Estado en v0.1:** ecuaciones (13)-(15) proponen centroide de la región común,
  holgura `delta_A` y radio `eta*delta_A`, con `0<eta<1`. La proposición 8.1
  demuestra contención bajo su desigualdad. El ejemplo `r=d=1`, `eta=1/2` da
  una hija de radio `1/4`. Es una construcción candidata, no una regla completa.
- **Decisiones faltantes:** elegir regiones progenitoras, método y error del
  centroide, selección de hijas, política de deduplicación y conservación de linajes,
  tolerancia relativa a escala y límites de profundidad y cantidad de unidades.
  Definir qué hacer cuando no hay holgura positiva o termina el crecimiento.
- **Validaciones necesarias:** contención por desigualdades con error acotado,
  reproducción del ejemplo, casos sin descendencia, duplicados provenientes de
  conjuntos distintos, determinismo e invariancias. El muestreo puede complementar,
  pero no reemplazar, la garantía de contención.
- **Condición para implementar:** regla única documentada con criterios de parada,
  error del centroide/holgura y semántica de deduplicación. Crear geometría no
  cambiará un estado cuántico sin una transferencia definida por separado.

## 5. Transferencia cuántica entre generaciones

- **Estado en v0.1:** sección 8.4 y ecuación (16) distinguen isometrías, unidades
  ampliadas y canales CPTP. Una isometría exige dimensión de salida suficiente.
  Reducir dimensión requiere un canal; no se especifica un mapa concreto ligado
  a la regla de descendencia. A7 es una condición de consistencia.
- **Decisiones faltantes:** identificar espacios de entrada/salida, orden de sus
  factores, ancillas y estados de preparación, subsistemas descartados, mapa
  explícito y tratamiento de mediciones. Definir qué información se conserva.
- **Validaciones necesarias:** `V†V=I` para isometrías; para canales, probar completa
  positividad y preservación de traza por una representación suficiente, como
  Kraus con suma `K†K=I` o Choi positiva con la traza parcial correspondiente.
  Añadir estados de referencia y sistemas auxiliares; probar positividad en unas
  pocas entradas no demuestra completa positividad.
- **Condición para implementar:** mapa concreto con dimensiones, convenciones y
  demostración o certificado verificable de CPTP/isometría. No inferir transferencia
  de información a partir de contención geométrica.

## 6. Comparación experimental y utilidad

- **Estado en v0.1:** H1-H3 y sección 9 proponen hipótesis, observables y comparadores.
  La validez algebraica del caso de dos cúbits no establece ventaja algorítmica;
  la utilidad multinivel permanece abierta. El núcleo actual ofrece pruebas de
  funcionamiento, sin ejecutar un protocolo de investigación comparativa.
- **Decisiones faltantes:** fijar pregunta contrastable, tarea, hipótesis nula,
  observable principal, aceptación/falsación, muestreo y tratamiento de incertidumbre.
  Definir comparadores de circuitos o hipergrafos con igual número de cúbits,
  familia de operadores, precisión y presupuesto; distinguir simulación clásica
  de recursos de un circuito realizable.
- **Validaciones necesarias:** equivalencia de presupuestos, controles y ablaciones,
  reproducibilidad de parámetros y semillas cuando proceda, incertidumbre y errores
  numéricos, sensibilidad y reporte de resultados negativos. Medir el costo de
  geometría, detección, composición, memoria, ancillas y profundidad que corresponda.
- **Condición para proceder:** protocolo revisado y versionado en `experiments/`,
  con metadatos de `reproducibilidad.md`, comparador implementado y verificado,
  presupuesto de recursos y criterio de evaluación declarados antes de ejecutar.

## Seguimiento

Al resolver un punto, registrar decisión, fuente, justificación, dominio, pruebas
de aceptación y versión de implementación. Mantener las alternativas descartadas
cuando documenten una limitación científica. Los parámetros de prueba del núcleo
no se convertirán por omisión en postulados ni en valores universales del modelo.
