# Paper I — Arquitectura geométrica y organización espacial

Ficha de planificación, no manuscrito. Evidencia identificada en [E01–E07 y TU04](09_Indice_De_Evidencias.md); contribuciones G01–G06 en la [matriz maestra](01_Matriz_Maestra_Contribuciones.md).

## A. Identidad científica

**Título provisional:** *Costs and Limits of Recursive Ball-Based Organization under Matched Computational Work*.

**Área:** arquitectura de software científico, geometría computacional y organización de métodos numéricos.

**Pregunta:** ¿qué propiedades y costes introduce organizar cooperación mediante bolas, regiones hijas y mundos, cuando los controles comparten información y trabajo numérico?

**Problema formal:** representar módulos por bolas $B(c_i,r_i)$; construir regiones admisibles; asignar tareas y canales autorizados; conservar semántica del cálculo. Comparar calidad, trabajo, tiempo y memoria con un grafo/hipergrafo o índice espacial de capacidad equivalente. El volumen de intersección no equivale a permiso de transporte.

**Hipótesis a evaluar, sin reescribir las históricas:** la estructura regional podría aportar actualización, compresión de relaciones o selección de trabajo que compense su gestión. Los experimentos examinados no demuestran esa ventaja arquitectónica general.

**Contribución central candidata:** una caracterización reproducible de las garantías geométricas y del coste de organización recursiva cuando el trabajo está controlado. La candidatura es más defendible como estudio de límites que como nuevo método rápido de Poisson.

**Contribuciones secundarias justificadas:**

1. Contrato R1 de construcción, contención, fronteras no resueltas y genealogía sin fusionar identidades coincidentes.
2. Separación explícita entre soporte superficial, volumen común y conectividad autorizada.
3. Ablaciones con correcciones numéricas idénticas que distinguen método y motor.
4. Caso de crecimiento regional nativo que ahorra módulos pero empeora trabajo y tiempo.
5. Contraste de cobertura compilada, BVH, hash espacial y búsqueda jerárquica, delimitando sus interfaces distintas.

**Alcance:** R1 de parejas iguales; plantillas finitas y crecimiento específico de los solvers; ejecución clásica local; tamaños efectivamente medidos. **Exclusiones:** construcción multiparental certificada general, complejidad asintótica, red distribuida, generaciones cuánticas, mecanismo físico del acoplamiento y optimalidad universal de la semilla.

## B. Formalización disponible

| Elemento | Fuente exacta | Estado y conclusión permitida |
|---|---|---|
| Bola/superficie, IDs, mundo, Tier y generación | [Diseño físico](../../docs/diseno_fisico.md), contratos; [QCD §2–3](../qcd/v0.3.0/formalizacion.qmd) | Definiciones completas dentro de cada perfil. No confundir Tier con generación ni instancias con bolas distintas. |
| Lente de radios iguales | [R1 §1](../../docs/Trinity_Protocolo_Recursividad_R1_v0_1.md): $V=\pi(4r+d)(2r-d)^2/12$, $0<d<2r$ | Fórmula clásica y expresión analítica disponible. La integración numérica es contraste, no prueba de error certificada. |
| Centro y radio hijo | R1 §1: $c'=(c_1+c_2)/2$, $\delta=r-d/2$, $r'=\eta\delta$, $0<\eta<1$ | Formulación completa para la pareja igual. Centroide por simetría; no algoritmo general de esfera máxima. |
| Contención | R1 §1 / Proposición 8.1 de la propuesta | **Demostrada matemáticamente:** $\|y-c_i\|\le r'+\|c'-c_i\|\le r_i$. La positividad numérica se verifica aparte. Originalidad del hecho elemental no establecida. |
| Contracción por nacimiento | [Investigación §4.5](../../docs/Trinity_Investigacion_Estructura_Optima_v0_1.md), líneas 180–194 | Derivación completa bajo $\eta\le\bar\eta<1$: $r_d\le\bar\eta^dr_0$. No acota por sí sola ramificación, memoria ni tiempo. |
| Intersección múltiple y máxima holgura | Investigación §§4.2–4.4, líneas 130–178 | Formulación SOCP y contraejemplo tetraédrico; construcción general y certificación numérica pendientes. El fallo SLSQP se conserva. |
| Asignación y organización recursiva | [Diseño de autonomía](../../docs/Trinity_Optimizacion_Autonomia_Diseno.md), contratos de [v0.4](../../experiments/poisson_v0_4_regional.md) y [v0.5–v0.6](../../experiments/trinity_optimization_v0_5_v0_6.md) | Algoritmos implementados con presupuestos; no teorema de mejora o convergencia nuevo atribuible a las esferas. |
| Acoplamiento $\theta=\lambda g$ y operadores Pauli | Diseño físico, procedencia de ecuaciones (5)–(11) | Regla de modelo e hipótesis de asociación, no ley física demostrada. Reservar el perfil cuántico histórico a contexto/anexo de III. |

## C. Matriz experimental

Las fuentes nativas y estados de aceptación están en el [índice](09_Indice_De_Evidencias.md). Las repeticiones de una misma PDE miden variación temporal, no diversidad de problemas.

| Pregunta → experimento | Baseline y unidad | Métrica y resultado favorable | Resultado desfavorable y lectura permitida |
|---|---|---|---|
| ¿La hija cumple el contrato? → R1 run02 | Fórmula independiente y cuadratura; 28 casos deterministas | 1230 comprobaciones, cero fallos; aceptación verdadera | Verificación funcional de G0→G1. No 1230 muestras científicas ni recursión general. |
| ¿La arquitectura aporta ahorro? → Poisson v0.3 run03 | CG y C-HG con Schwarz equivalente; 30 mediciones/variante, una malla 7³ | Residuo máximo 9.655e−11; soluciones válidas | Trinity fija 1.038699 s de solver frente a HG 0.963632 s y CG 0.002563 s; selectiva incumple criterio de visitas. Comparación HG aísla mejor motor; CG cambia método/garantías. |
| ¿El coste relativo decrece con tamaño? → v0.4 regional run02 | HG con mismo trabajo; 42 configuraciones, 30 medidas/celda | Igualdad binaria HG/T; T/HG fija 1.296, 1.165, 1.031, 1.003 en 7³–63³ | No ventaja bajo criterio previo. Cuatro tamaños no demuestran Big O ni escalado paralelo. |
| ¿Optimizar el motor ayuda? → v0.5 | Motor v0.4 conservado; 30 medidas/configuración | Tiempo fijo v0.5/v0.4: 0.731 en 31³ y 0.588 en 63³; memoria máxima relativa 1.012 y 1.049 | Mejora de implementación frente a versión propia. En 7³ razón 1.006; no evidencia de superioridad sobre métodos externos. |
| ¿La autonomía regional compensa transporte? → v0.6 | Control plano con mismo cálculo; hasta 63³ | Cooperación real de hijas, precisión y crecimiento completo hasta Tier 3 | Multilevel fijo T/control: 2.135, 2.215, 1.601, 1.196; no ventaja arquitectónica. Selectiva no dispara en nueve casos regionales nuevos. |
| ¿El disparo nativo es útil? → localized-bars 31³ | Fija/completa/selectiva y controles planos; 3 medidas/configuración | Selectiva crea 2 regiones durante la resolución, 14 módulos frente a 17 completos | 413 iteraciones y 14.344 s frente a 333/7.833 s fija y 273/6.833 s completa. Caso elegido por exploración; no localizar automáticamente heterogeneidad física. |
| ¿El resultado localizado persiste en repetición ampliada? → adaptación CRC | Misma PDE, 30 medidas/configuración; 192 intentos con warmup/replay | Igualdad regional/plano y disparo nativo conservados | Medianas fija/completa/selectiva 12.38294/10.55258/22.23482 s. Sesión distinta; no combinar tiempos con la serie de tres medidas. |
| ¿Hay ventaja en cobertura? → TU-P04-A, 64/uniform | Scan, BVH, compiled y region_map; 30 instancias ×3 medidas | Tiempo amortizado 169.93/36.725/19.534/6.9961 µs por consulta; respuestas correctas | Compilado solo cubre consultas declaradas; hash espacial es el más rápido en esta carga. No acredita un índice geométrico nuevo o escalabilidad. |
| ¿Ayuda la jerarquía a rutas? → TU-P04-B, 64/sparse | Dijkstra vs jerárquico; 30 instancias ×3 medidas | Coste de ruta alcanzable idéntico, 11.281; referencia Bellman–Ford | Proceso 0.50588 vs 0.52499 s; jerarquía más lenta. Alcanzabilidad 96.011% de media, no conectividad total. |

La comparación SciPy localizada adicional conserva CG 2.902097 s y LU 13.485071 s, 30 repeticiones, pero excluye carga/conversión/validación y pertenece a otra sesión: [fuente y límites](../../results/scipy_localized_20261029_run01/README.md). **No calcular un speedup de sistema con esos tiempos y los de Trinity.**

## D. Antecedentes y novedad

Contrastar con representación de sólidos (B01), corrección de subespacios/Schwarz (B02), multigrid (B03) y metodología de costes de operadores (B04); consultar [bibliografía](07_Estado_Del_Arte_Pendiente.md). La bibliografía específica de BVH/hash y jerarquías de bolas debe ampliarse antes de afirmar novedad de consultas.

Lo conocido incluye las fórmulas de lente, contención, índices y correcciones gruesas. Lo candidato es el contrato que une geometría, genealogía y trabajo, y su caracterización bajo controles equivalentes. No hay novedad confirmada de un algoritmo numérico o índice espacial. La reducción temporal de v0.5 es un resultado medido propio, no prueba de originalidad científica del mecanismo optimizado.

## E. Evaluación editorial y acciones

**Dictamen: Requiere evidencia adicional.** Existe suficiente material para un informe técnico riguroso y una contribución negativa delimitada, pero aún falta demostrar qué pregunta exclusiva sostiene un artículo geométrico independiente de II y IV. Una suma de contención elemental, implementación y benchmarks heterogéneos no constituye por sí sola esa contribución.

**Fortalezas:** controles con el mismo trabajo; conservación de resultados negativos; distinción de versiones y aceptación derivada; prueba de contención explícita; disparo regional real. **Debilidades:** propiedades matemáticas principalmente conocidas, pruebas de rendimiento seriales, pocas clases de PDE y comparaciones espaciales en un único tamaño/familia; interfaces de consulta no idénticas.

**Objeciones previsibles:** «¿Qué obliga a mantener las esferas si la información puede compilarse?», «¿dónde está la diferencia frente a Schwarz?», «¿la utilidad proviene del método numérico compartido?», «¿las comparaciones mezclan sesiones o costes?». Ninguna se resuelve contando actores, módulos o tests.

**Cuerpo principal si se mantiene I:** contrato geométrico, control emparejado, coste total y resultado localizado desfavorable. **Suplemento:** tablas extensas de fases, perfiles de versiones, pruebas de fronteras, linajes y configuraciones. TU-P04 puede ser evidencia secundaria identificada, sin volver a presentarla como nueva en IV.

**No publicar todavía:** optimalidad de la semilla, superioridad de esferas, escalabilidad general, beneficio universal del crecimiento selectivo ni correspondencia física geometría–cuántica.

**Antes de nuevos experimentos:** (1) completar contraste bibliográfico de la regla exacta; (2) reconstruir desde tablas existentes qué costes/decisiones dependen realmente de la geometría; (3) separar método, representación y transporte en una única pregunta; (4) decidir si esa respuesta es distinta de IV. Si la aportación exclusiva desaparece, fusionar geometría contractual y costes con IV, preservando las pruebas como suplemento. Solo si queda una hipótesis específica no resoluble con datos existentes se justifica diseñar nuevos casos; esta auditoría no los ejecuta.
