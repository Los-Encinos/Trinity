# Preguntas de investigación pendientes de Trinity

La [evaluación clásica v0.4](Trinity_Resultado_Escalabilidad_v0_4.md) cerró costes
y refinamiento hasta 63³ con una revisión dispersa: 1.344 intentos sin fallos,
326 pruebas y reconstrucción de las 42 combinaciones de caso y variante.
La corrección gruesa aporta una mejora numérica compartida con el hipergrafo;
la recursión no demuestra ventaja bajo el criterio fijado. La activación ante
estancamiento se comprobó en una inclusión conductora, con un operador global.
Siguen abiertas la utilidad del crecimiento geométrico regional, la eliminación
de reducciones globales y la generalización a clases independientes de problemas.

La [corrida Poisson v0.3 aceptada](Trinity_Resultado_Poisson_v0_3.md) cerró P0–P5:
305 pruebas y 180 mediciones aprobadas. No cumplió el criterio conjunto de ahorro
selectivo ni demostró ventaja frente a los controles. La auditoría domina el coste
de esa implementación; v0.4 separa sus costes con kernels nuevos.

Los contratos [v0.3](../experiments/poisson_v0_3.md) y
[v0.4 regional](../experiments/poisson_v0_4_regional.md) delimitan ambas revisiones.
El siguiente avance necesita una política espacial que reduzca trabajo o comunicación
frente a igual capacidad plana, conservando precisión, garantías y presupuestos.
La [evidencia completa de v0.2](Trinity_Evidencia_v0_2.md) ya fue identificada,
auditada y copiada fuera de `results/`, con hashes y fuentes históricas conservados.
Ese cierre documental no acredita utilidad numérica ni propiedades cuánticas.

La [arquitectura integrada v0.2](Trinity_Protocolo_Arquitectura_v0_2.md) añade
problemas sin respuestas precargadas, los once mensajes por buzón, crecimiento
durante tareas, relaciones de sesión y mediación de la envolvente. Su
[matriz](Trinity_Matriz_Trazabilidad_v0_2.md) separa reglas acordadas, propuestas y
decisiones experimentales. La aceptación depende de una corrida, no de este texto.

La ruta clásica experimental H1-H5 está implementada en el
[protocolo de arquitectura](Trinity_Protocolo_Arquitectura_v0_1.md), con
[trazabilidad](Trinity_Matriz_Trazabilidad_v0_1.md). Valida candidatos explícitos,
mundos, actores locales y contratos enteros. No cierra las preguntas cuánticas ni
los generadores geométricos generales listados a continuación; el cierre de cada
hito depende del manifiesto y la evidencia de una corrida aceptada.

Base: `references/Trinity_Propuesta_v0_1_1.pdf`, portada Trinity v0.1, 14 de octubre
de 2026. Este registro conserva las preguntas abiertas para preparar v0.2.
Las condiciones de avance son requisitos documentales y matemáticos; no autorizan
por sí solas experimentos ni incorporan nuevos postulados al núcleo.

El núcleo actual implementa las ecuaciones (5)-(11), dos parejas solapadas con
generadores de la sección 7.2 y casos de prueba explícitos. La posibilidad de
representar un producto de Pauli sobre tres o más participantes es algebraica;
no equivale a tener un término geométrico triple definido.

El [protocolo de verificación 3Q v0.1](Trinity_Protocolo_3Q_v0_1.md) especifica
dos parejas circulares y una pareja exterior separada. Comprueba el efecto del
orden y que el tercer cúbit permanece separable para la preparación elegida;
no resuelve interacciones triples ni participación de los tres cúbits con otra
preparación. Esas extensiones requieren predicciones y controles propios.

El protocolo independiente [de entrelazamiento 3Q](Trinity_Protocolo_3Q_Entanglement_v0_1.md)
cierra la preparación |00+>: AB es genuinamente tripartito en su dominio geométrico
y BA permanece separable en 3|12. Incluye nueve separaciones simétricas y diagnósticos
de particiones y parejas. Esto no define interacciones geométricas triples.

### Extensión pendiente: barrido asimétrico

- **Estado:** solo el punto (x,y)=(0.8,1.6) se utiliza en pruebas de referencias.
- **Definición preparada:** centros (-rx,0,0), (0,0,0), (ry,0,0), con 0<x,y<2 y
  x+y>2; malla x=k/10, y=l/10, k,l=1,...,19, k+l>=21 (171 configuraciones).
- **Validaciones necesarias:** referencias con ángulos distintos, controles de
  invariancia y análisis de resolución numérica en toda la malla.
- **Condición para ejecutar:** una entrega posterior que declare sus salidas y
  comparación, preserve la identidad de la malla y apruebe las validaciones.
  No se incluye en el comando actual de barrido simétrico.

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

Propuesta de continuidad: [generaciones sucesivas y transformación cuántica](Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md).
Define una frontera generacional, semillas cuadradas con recurrencia analítica,
paradas distintas de extinción y dos modelos de registro cuántico. Contrasta
correlaciones XX/ZZ con intercambio parcial para estudiar transferencia coherente.
Es una propuesta pendiente de implementación; no amplía el alcance aceptado de R1.

- **Avance R1:** el [protocolo de primera generación](Trinity_Protocolo_Recursividad_R1_v0_1.md)
  implementa una aplicación para parejas de radios iguales, centroide analítico,
  contención, selección explícita y trazabilidad G0/G1. Audita coincidencias sin
  fusionar linajes y contrasta volumen/centroide por cuadratura. Las hijas se
  almacenan fuera de la geometría del registro cuántico. La política circular y
  eta=1/2 son elecciones de R1; no habilitan una generación sucesiva.
- **Estado en v0.1:** ecuaciones (13)-(15) proponen centroide de la región común,
  holgura `delta_A` y radio `eta*delta_A`, con `0<eta<1`. La proposición 8.1
  demuestra contención bajo su desigualdad. El ejemplo `r=d=1`, `eta=1/2` da
  una hija de radio `1/4`. Es una construcción candidata, no una regla completa.
- **Decisiones faltantes:** elegir regiones progenitoras, método y error del
  centroide, selección de hijas, política de deduplicación y conservación de linajes,
  tolerancia relativa a escala y límites de profundidad y cantidad de unidades.
  Definir qué hacer cuando no hay holgura positiva o termina el crecimiento.
  Para avanzar desde R1 debe precisarse si G2 usa solo G1, la geometría acumulada
  o parejas entre generaciones, y qué presupuesto limita la enumeración.
  Los centroides generales requieren control de error propio; una estimación de
  cuadratura no proporciona por sí sola una cota rigurosa de contención.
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

## Cierre clásico v0.5–v0.6 — 2026-10-19

La [corrida validada de optimización y autonomía regional](Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md)
conserva las evidencias anteriores y cierra el protocolo con 350 pruebas, 3.264
intentos correctos y replay de las 102 configuraciones. La optimización v0.5
reduce aproximadamente un 27%/41% el tiempo en 31³/63³, con máximos relativos
de memoria dentro de 1.05 y equivalencia binaria de resultados y ledger.

La v0.6 añade solucionadores propios, cooperación de hijas, vectores particionados
y crecimiento geométrico hasta Tier 3. No demuestra ventaja frente al control
numéricamente equivalente. Ninguno de sus nueve casos activa crecimiento
selectivo por estancamiento nativo; esa utilidad permanece sin demostrar.
El siguiente criterio de investigación sigue siendo reducir trabajo o comunicación
total con igual precisión, no añadir actores o profundidad por sí mismos.
Las hipótesis cuánticas conservan sus protocolos independientes.
