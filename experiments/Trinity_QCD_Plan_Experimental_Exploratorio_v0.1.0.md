# Trinity-QCD — Plan de pruebas exploratorias y evaluación comparativa

**Identificador:** TQCD-EXP-PLAN-001  
**Versión:** 0.1.0  
**Fecha:** 2026-11-10  
**Estado:** PROPUESTA PARA REVISIÓN; no constituye prerregistro aprobado ni evidencia experimental  
**Documento base:** `Trinity_QCD_Formalizacion_v0.3.0 (1).pdf`  
**Alcance:** implementación mínima reproducible, cinco familias de problemas y comparación de decisiones de diseño.

> **Propósito:** convertir la formalización Trinity-QCD v0.3.0 en un programa de pruebas pequeñas, auditables y progresivamente más exigentes. El objetivo no es demostrar de antemano que Trinity tiene ventaja, sino identificar con evidencia qué mecanismos funcionan, qué componentes causan los efectos observados, cuáles son redundantes y cuánto cuestan.

## 1. Naturaleza del plan y trazabilidad

Este documento **desarrolla un plan nuevo** a partir de la formalización y de la decisión de investigar cinco problemas concretos. No debe confundirse con un protocolo ya ejecutado. Se utilizarán las siguientes marcas:

- **[F]** Requisito o propuesta expresamente presente en la formalización v0.3.0.
- **[D]** Diseño experimental añadido en este plan; pendiente de revisión y, si corresponde, prerregistro.
- **[H]** Hipótesis empírica por contrastar; no se considera resultado.
- **[R]** Resultado matemático de referencia o condición que debe poder verificarse independientemente.

La sección 12 de la formalización distingue **E-A (conformidad), E-B (aprendizaje), E-C (memoria) y E-D (organización/recursión)**. Este plan mantiene ese orden lógico. Los cinco problemas de la sección 4 son *tareas* que atraviesan esas etapas; no sustituyen los nombres E-A–E-D.

### 1.1. Preguntas de investigación

| Código | Pregunta | Evidencia necesaria |
|---|---|---|
| P-CAP | ¿Qué clases de tareas puede resolver una implementación limitada de Trinity-QCD? | Calidad en prueba y comparación con soluciones correctas y controles relevantes |
| P-APR | ¿Aprender relevancia, pesos y/o fases mejora la generalización? | Resultados fuera de entrenamiento, costes de entrenamiento, varias unidades independientes |
| P-GEO | ¿La geometría aporta información computacional útil? | Ablaciones de anclajes y agrupaciones, con capacidad y acceso equivalentes |
| P-REG | ¿H y la memoria regional aportan algo sobre un mediador plano equivalente? | Comparaciones con señal, historial, caché y presupuesto igualados |
| P-REC | ¿La composición entre Tiers aporta eficiencia o reutilización? | Comparación con compilación plana de la misma composición y calidad |
| P-Q | ¿La coherencia cambia observables y aporta utilidad a coste comparable? | Mediciones sensibles a fase, mezcla/selección y circuito plano de igual familia |
| P-COST | ¿Cuánto cuesta el sistema completo, incluyendo fallos? | Tiempo extremo a extremo, memoria máxima y contabilidad de recursos |

### 1.2. Qué no afirmaremos

- Interferencia observada **no equivale** a ventaja computacional.
- Un circuito unitario válido **no equivale** a una implementación eficiente.
- Un óptimo analítico reproducido **no equivale** a aprendizaje logrado.
- Una mejora con información contextual **no demuestra** superioridad de H sobre un mediador plano con igual información.
- Una reducción de coste en un simulador clásico **no demuestra** ventaja en hardware cuántico.
- La equivalencia entre masa de relevancia y probabilidad de resultado final **no se presupone**; intervienen fases, operaciones, observables y posible postselección.

## 2. Estrategia general

### 2.1. Secuencia y puertas de avance

1. **E-A / Conformidad:** construir casos mínimos, derivar resultados independientes, comprobar geometría, autorizaciones, codificación, unitariedad, normalización, mediciones, relleno, gradientes y versiones. **No iniciar afirmaciones confirmatorias de aprendizaje si falla E-A.**
2. **E-B / Aprendizaje:** estudiar políticas C0–C3, entrenamiento de pesos/fases y ejecución clásica/coherente frente a controles equitativos.
3. **E-C / Memoria:** comparar presencia/ausencia de memoria H y un mediador plano con los mismos datos, TTL y coste.
4. **E-D / Organización:** someter geometría, coordinación H y recursión a tareas con dependencias, reutilización, invalidaciones y cargas no favorables a la estructura regional.
5. **Síntesis:** documentar efectos, costes, incertidumbre, fallos, límites de generalización y una decisión de continuidad por mecanismo.

**Regla operativa [D]:** comenzar con un ejecutor exacto pequeño y un emulador clásico independiente; añadir simulación por *shots* antes de considerar hardware. El backend de paseo cuántico y la extensión H cuántica serán brazos opcionales, no requisitos del núcleo.

### 2.2. Arquitectura mínima para pruebas

Componentes propuestos [D]:

- `Geometry`: bolas, superficies, marcos locales, contención, construcción R1, testigos, tolerancias.
- `WorldRegistry`: identidades, Tier, generación, genealogía, pertenencia, anfitriones, versiones.
- `OperationCatalog`: referencias tipadas, firmas, propietarios, rutas, elegibilidad, revocación.
- `Relevance`: campo `R_i(u; z,x,θ)`, integración por regiones, masas, alias, políticas C0–C3 y respaldo por masa cero.
- `Planner`: plan determinista con estado estructural congelado, semillas y versión de catálogo.
- `Executors`: selección clásica; mezcla de canales; SELECT coherente; evaluador analítico; circuito plano control.
- `Measurement`: instrumentos/POVM, salida conjunta o condicionada, *shots*, registros de fallos.
- `Trainer`: logits, fases, optimización, diferencias finitas, evaluaciones sin actualización.
- `HCoordinator`: mediación clásica, resúmenes autorizados, caché acotada, TTL, idempotencia.
- `Audit`: artefactos, trazas, mediciones, presupuestos, hashes, entornos y reporte.

**Separación exigida:** la geometría identifica/ancla relaciones; no crea automáticamente una operación. H no recibe ni almacena un estado cuántico desconocido. Los circuitos no se modifican retrospectivamente tras congelar un episodio.

## 3. Catálogo de variables y variantes

Cada comparación altera una dimensión de interés y mantiene las demás constantes, salvo diseños factoriales explícitos.

| Eje | Variantes candidatas | Qué aísla | Advertencia |
|---|---|---|---|
| Política | C0 masa; C1 softmax; C2 prior+logits; C3 uniforme/fijo | Regla de participación | Definir prior, temperatura, máscara, respaldo y exploración |
| Aprendizaje | Ninguno; logits; fases; ambos | Valor de adaptar participación/fase | Igualar actualizaciones y evaluaciones del objetivo |
| Ejecutor | Selección; mezcla; SELECT; analítico; circuito plano equivalente | Coherencia y coste | Misma familia de operaciones, entradas y observables comparables |
| Geometría G | Real certificada; anclajes permutados; agrupación no geométrica | Uso de geometría | No eliminar capacidad u operaciones del control |
| Coordinación R | H; plano equivalente; sin memoria; con memoria | Mediación y persistencia | Misma información, caché, TTL y presupuesto |
| Tier T | Plano; dos Tiers; profundidad limitada | Organización/reutilización | Mismo cómputo semántico y catálogo funcional |
| Regiones | 2 hemisferios; subdivisión de 4/8 regiones [D] | Granularidad de relevancia | Normalización angular y regla de refinamiento declaradas |
| Ruido | Exacto; shots; canal de ruido especificado [D] | Robustez de inferencias | No mezclar ruido simulado con datos físicos |
| Reutilización | Baja; alta | Coste de composición/cache | Registrar invalidaciones y tasa de acierto de caché |

**Orden de exploración [D]:** E-A primero; luego barridos unifactoriales de política y aprendizaje; después pequeñas interacciones (política × fase, memoria × contexto, geometría × agrupación, Tier × reutilización). No ejecutar el producto cartesiano completo sin una justificación de coste y potencia.

## 4. Cinco problemas de prueba

### P1 — Interferencia, selección y fase de operaciones

**Tipo:** física computacional cuántica / comprobación de mecanismos. **Etapas:** E-A, E-B (diagnóstico inicial).

**Problema:** dadas operaciones unitarias y un estado de entrada, elegir distribución de participación y fases para maximizar la probabilidad de una salida de control previamente definida.

**Instancia inicial [R/F]:** el ejemplo A1 de tres referencias: `U0=I`, `U1=X`, `U2=Ry(2β)` sobre `|0⟩`, SELECT y recombinación por Fourier inversa de orden 3. El óptimo analítico de la rama `C=0` es `2/3`; para `β=π/4`, `π*=(1/4,1/4,1/2)`. Una inversión de fase de la tercera rama puede anular el éxito de esa rama de medición. Conservar las tres etiquetas, incluidas las de peso cero.

**Objetivos:** (a) reproducir predicciones exactas; (b) validar gradientes de logits y fases; (c) distinguir interferencia de mezcla; (d) medir coste para alcanzar el óptimo.

**Brazos mínimos:** solución analítica; C0–C3; pesos fijos; aprendizaje de logits; fases fijas/aprendidas; aprendizaje conjunto; selección clásica; mezcla; SELECT; control plano de igual circuito.

**Variables de barrido:** `β`, fase relativa, temperatura `τ`, suelo de exploración `ε`, número de shots, inicialización, número de alternativas y tamaño del catálogo dentro del límite de simulación.

**Métricas:** probabilidad `P(C=0)`; *regret* `2/3−Pθ(C=0)` en la instancia analítica; error absoluto frente al oráculo; visibilidad; diferencia coherente–mezcla; evaluaciones necesarias para umbral; tiempo, memoria, puertas/operaciones controladas, shots y coste por éxito si hay postselección.

**Controles de falsación:** fase aleatorizada; medición exclusiva de datos con control descartado (no debe depender de fase en el circuito descrito); intercambio de etiquetas consistente; mezcla con mismas operaciones y pesos.

**Criterio de interpretación:** reproducir `2/3` acredita corrección del circuito, no ventaja de Trinity. La mejora frente a seleccionar una sola referencia puede ser propiedad de la construcción coherente genérica. El papel de geometría y H queda fuera de esta primera prueba.

### P2 — Clasificación contextual con aprendizaje y cambio de distribución

**Tipo:** aprendizaje supervisado / generalización. **Etapa:** E-B.

**Problema:** dada una entrada `x` con rasgos públicos, predecir una etiqueta binaria o multiclase mediante una biblioteca fija de operaciones y un campo/política de relevancia dependiente del contexto. Usar inicialmente contextos sintéticos derivados de `β` para conservar oráculos controlados; después introducir una tarea sintética adicional predefinida y no trivial [D].

**Objetivos:** verificar que el sistema aprende de datos sin acceso a etiquetas de prueba; separar efectos de pesos, fases y relevancia contextual; estudiar robustez ante cambios de distribución.

**Diseño de datos:** [F] como configuración heredada A1: **10 datasets independientes**, cada uno con **32/16/128** contextos de entrenamiento/validación/prueba, **5 inicializaciones** y hasta **500 actualizaciones**. Guardar valores generados y generador, no solo semillas. [D] Crear además un conjunto OOD separado por rangos de `β`, ruido o familia generativa; prerregistrar su distribución.

**Comparadores:** prior fijo; mejor política fija entrenada; modelo clásico de capacidad comparable sobre los mismos rasgos; mezcla/selección; SELECT; circuito plano de igual familia. Mantener iguales oportunidades de entrenamiento y evaluaciones de recompensa.

**Métricas principales:** pérdida logarítmica o Brier (seleccionar una como primaria antes del ensayo); exactitud balanceada, calibración (ECE o Brier según protocolo), regret contextual cuando exista cota analítica, calidad en OOD, diferencia contra mejor política fija, tiempo y evaluaciones por mejora útil.

**Métricas auxiliares:** divergencia KL al prior y a la política anterior; entropía de participación; dispersión entre semillas; normas de gradiente; tasa de no convergencia; coste de preparación, síntesis y mediciones.

**Criterios candidatos de A1 [F, todavía no aceptados]:** regret ≤ **0.005** y ganancia contextual ≥ **0.005** frente al mejor peso fijo, con métrica y contraste prerregistrados. Superar solamente el control `1/3` no demuestra aprendizaje contextual. No trasladar automáticamente esos umbrales a clasificación general.

**Riesgos:** sobreajuste, fuga de información entre conjuntos, diferencia de capacidad entre controles, optimización de la métrica equivocada, confundir incapacidad de *ansatz* con fracaso del optimizador.

### P3 — Cooperación regional con información parcial y memoria H

**Tipo:** sistemas distribuidos / coordinación / memoria. **Etapas:** E-C y E-D.

**Problema [D]:** varios módulos observan partes diferentes de una entrada o estado de una tarea sintética. Para emitir una decisión correcta, deben combinar señales autorizadas. Diseñar episodios con cambios de modo `q∈{0,1}`, mensajes tardíos, expiración, revocación y duplicados.

**Caso de referencia [F/R]:** el ejemplo de fase contextual con `U2=Ry(2β)(−1)^q`; una señal de `q` autorizada antes de preparar permite compensar fase. Bajo condiciones congeladas del ejemplo, la rama objetivo puede pasar de `1/3` sin señal a `2/3` con señal. **Esto prueba valor de información, no superioridad de H**.

**Brazos mínimos (comparación pareada):** H sin memoria; H con memoria; coordinador plano sin memoria; coordinador plano con memoria; referencia sin señal; referencia con señal. La versión plana recibe **las mismas señales, historial, caché y presupuesto**.

**Variantes:** TTL corto/largo; tasa de mensajes retrasados; duplicados; porcentaje de señales omitidas; longitud de bloques por modo; reinicio de memoria; fallos; políticas de invalidación; aprendizaje online **solo como protocolo separado**.

**Métricas primarias candidatas [D]:** utilidad por trayectoria nueva o precisión de decisión con coste total (elegir una antes del ensayo). Comparar la mejora incremental H+memoria frente a plano+memoria en trayectorias equivalentes.

**Métricas secundarias:** tasa de mensajes válidos/rechazados; detección de duplicados y colisiones; violaciones de frontera (objetivo: cero); antigüedad de señales utilizadas; porcentaje de abstenciones; latencia end-to-end; bytes lógicos registrados; ocupación de memoria H; aciertos de caché; cantidad de actualizaciones válidas; variabilidad por trayectoria.

**Controles de falsación:** señal barajada; señal vencida; duplicación del mismo mensaje; reinicio de H; coordenadas permutadas con permisos iguales; plan congelado durante episodio.

**Interpretación:** si H empata con plano, el resultado indica equivalencia para esa carga. Si H mejora con más información, la comparación no aísla arquitectura y debe corregirse.

### P4 — Búsqueda y composición de operaciones con dependencias

**Tipo:** planificación / síntesis de programas / recursividad. **Etapa:** E-D (benchmark T1 propuesto).

**Problema [D]:** dado un estado de entrada y un objetivo, encontrar una composición válida de operaciones versionadas de una biblioteca pequeña, sujeta a dependencias, firmas, costes, permisos y límites de profundidad.

**Ejemplo inicial:** biblioteca de puertas o transformaciones reversibles pequeñas para realizar un objetivo conocido; después bibliotecas simbólicas de funciones puras con salidas verificables. Cada instancia debe tener un evaluador externo independiente de Trinity.

**Condiciones:** bibliotecas con reutilización alta/baja; estructuras favorables y no favorables a agrupación regional; retención/retiro de servicios; invalidaciones de catálogo; dos Tiers y, posteriormente, profundidad limitada. No atribuir al propio documento una aplicación T1 definitiva: **T1 y su métrica primaria permanecen abiertos en la v0.3.0 [F]**.

**Brazos:** búsqueda plana; misma búsqueda con caché/mediador plano; organización geométrica sin H; H regional; dos Tiers con compilación plana semánticamente equivalente; variante con anclajes permutados. Igualar heurísticas y presupuesto de nodos cuando sea posible.

**Métricas candidatas:** fracción de problemas resueltos; coste del programa hallado; óptimo relativo a enumeración exhaustiva para tamaños pequeños; tiempo hasta solución; nodos expandidos; verificaciones de admisibilidad; reutilización efectiva; memoria pico; invalidaciones; coste de compilación; profundidad de circuito; tasa de fallo.

**Criterio experimental:** en los tamaños pequeños, comparar contra un oráculo de búsqueda exhaustiva. En tamaños mayores, declarar límite de cómputo y reportar problemas no resueltos, no solo los exitosos.

**Riesgo principal:** que la jerarquía parezca ventajosa únicamente porque recibe pistas o caché inaccesibles al control plano. La mejora debe sobrevivir al control equiparado.

### P5 — Ecuación de Poisson tridimensional

**Tipo:** cálculo científico / problema numérico externo a los ejemplos cuánticos. **Etapa:** E-D (extensión exploratoria independiente).

**Problema [D]:** resolver `−∇²u=f` en un dominio 3D discreto con condiciones de frontera y solución manufacturada conocidas, comparando una descomposición conforme a reglas geométricas/recursivas de Trinity contra métodos numéricos convencionales.

**Motivo:** ofrece una tarea física verificable, con errores numéricos y costes observables, y permite dialogar con la línea histórica de Poisson de Trinity. **No se infiere ventaja de esos antecedentes**.

**Instancias [D]:** solución manufacturada suave; fuente localizada; problema de escala variable; condiciones de frontera previamente definidas. Mallas pequeñas/medianas/grandes elegidas según memoria y capacidad disponibles. Precisar operador discreto, tolerancia de residual y solver antes de medir.

**Brazos:** solver convencional fiable (p. ej., CG/precondicionado o multigrid, según propiedades del operador); misma base numérica con descomposición plana; agrupación geométrica Trinity; coordinación H; multinivel limitado. Si se incorporan componentes cuánticos, tratarlos como **otro estudio** con costes de carga de datos y lectura incluidos.

**Métricas principales candidatas:** norma relativa del error contra solución manufacturada, residual relativo `||Au−b||₂/||b||₂`, tiempo total hasta una precisión objetivo y memoria máxima.

**Métricas secundarias:** iteraciones; coste de ensamblaje; número de módulos/relaciones; carga de coordinación; comunicación lógica; coste por grado de libertad; escalamiento con tamaño; sensibilidad a partición geométrica; estabilidad entre semillas.

**Condición de equidad:** comparar a **la misma precisión** y plataforma. Una reducción de tiempo con residual mucho peor no cuenta como mejora.

**Advertencia:** esta prueba evalúa utilidad numérica/organizativa; un buen resultado no constituye evidencia de aceleración cuántica.

## 5. Métricas: definiciones operacionales

Las métricas se registrarán con nombre, unidad, denominador y método. Evitar términos ambiguos como «rendimiento» sin definición.

| ID | Métrica y definición | Unidad | Aplicación |
|---|---|---|---|
| Q01 | `success_rate = successes / attempts_total` | proporción | P1, P3, P4 |
| Q02 | `abs_error = |estimate−reference|` | unidad de observable | E-A, P1 |
| Q03 | `regret = J_opt−J_observed` con óptimo válido declarado | unidades de J | P1, P2 |
| Q04 | `interference_effect = J_coherent−J_mixture` en mismo observable | unidades de J | P1 |
| Q05 | Visibilidad `V=(Pmax−Pmin)/(Pmax+Pmin)` si denominador >0 | proporción | P1 |
| Q06 | `postselection_success = accepted_shots / total_shots` | proporción | P1 |
| L01 | Pérdida logarítmica / Brier según prerregistro | adimensional | P2 |
| L02 | Exactitud y exactitud balanceada sobre prueba independiente | proporción | P2, P3 |
| L03 | Brecha de generalización `loss_test−loss_train` | unidades de pérdida | P2 |
| L04 | `gain_context = J_context−J_best_fixed` | unidades de J | P2 |
| L05 | Evaluaciones de objetivo/gradiente hasta umbral | conteo | P1, P2 |
| R01 | Latencia de coordinación por episodio | ms | P3, P4 |
| R02 | Fracción de mensajes duplicados aplicada >1 vez | proporción; objetivo 0 | P3 |
| R03 | Violaciones de permisos detectadas | conteo | P3, P4 |
| R04 | Tasa de acierto de caché | proporción | P3, P4 |
| S01 | Tiempo de pared extremo a extremo | s | todos |
| S02 | Pico de memoria residente | bytes | todos |
| S03 | Puertas, profundidad, controles, ancillas y *shots* | conteos | cuánticos |
| S04 | Intentos totales por resultado aceptado | conteo | postselección |
| S05 | Mensajes y bytes lógicos serializados | conteos/bytes | P3, P4 |
| S06 | Operaciones exploradas, compilaciones, invalidaciones | conteos | P4 |
| N01 | Residual `||Au−b||₂/||b||₂` | adimensional | P5 |
| N02 | Error relativo `||u−u_ref||₂/||u_ref||₂` | adimensional | P5 |
| N03 | Tiempo hasta cumplir **ambas** tolerancias numéricas | s | P5 |

**Para S01:** tomar tiempo desde recepción de entrada hasta resultado validado, incluyendo construcción de referencias, integración de relevancia, selección/compilación, ejecución, medición, validación, caché y fallos. Desglosar subtiempos para atribución; no sustituir el total por tiempo de núcleo.

**Para S02:** registrar tanto memoria del proceso como estimaciones teóricas; no tratarlas como equivalentes. [F] El vector complex128 genérico requiere aproximadamente `16*M*d*w` bytes por copia; las matrices de densidad escalan cuadráticamente con la dimensión.

**Para S03–S04:** incluir preparación arbitraria, SELECT controlado, deshacer cómputo auxiliar, lecturas, repeticiones fallidas y mediciones requeridas para gradientes. No atribuir automáticamente coste `O(log M)` a la preparación o SELECT.

## 6. Conformidad y auditoría matemática (E-A)

**[F] Umbrales propuestos por la formalización para casos pequeños complex128:**

- Norma de unitariedad: `||U†U−I||₂ ≤ 1e−10`.
- Error de probabilidad frente al oráculo: `≤ 1e−10`.
- Error relativo/absoluto de gradiente: `≤ 1e−6 * max(1, |g|)`.
- Son tolerancias numéricas de simulación, **no** tolerancias de hardware físico.

**Casos mínimos obligatorios:**

1. R1: hija contenida simultáneamente en ambas progenitoras y margen correcto.
2. Separación entre Tier, generación, pertenencia y contención.
3. Referencias elegibles/ineligibles, firmas incompatibles, catálogo vacío y masa cero.
4. Fases globales invariantes y fases relativas sensibles.
5. SELECT unitario con operadores unitarios compatibles.
6. Normalización de estados, POVM y sumas de probabilidades.
7. Relleno de registros de control y conservación de etiquetas de peso cero.
8. Marcadores ortogonales, idénticos y complejos.
9. Traza parcial: descartar control reproduce mezcla en el circuito correspondiente.
10. Gradientes analíticos contra diferencias finitas de varios pasos.
11. Versiones, TTL, revocación, idempotencia y abstención ante falta de elegibles.
12. Composición de dos Tiers frente a su operación plana exacta.

**Independencia:** utilizar fórmulas o matrices implementadas separadamente del ejecutor bajo prueba; evitar contrastar dos funciones que comparten el mismo error de programación.

## 7. Diseño estadístico, incertidumbre y comparaciones

### 7.1. Unidad experimental

- **P1:** instancia matemática (`β`, biblioteca/observable) o dataset de contextos, no cada shot como unidad independiente de aprendizaje.
- **P2:** dataset independiente; inicializaciones anidadas dentro del dataset.
- **P3:** trayectoria nueva o bloque independiente; episodios correlacionados dentro de trayectoria.
- **P4:** mundo/familia de catálogo o problema independiente; variantes pareadas sobre la misma instancia.
- **P5:** familia de problema/malla/condición de frontera; repeticiones temporales anidadas dentro de cada caso.

### 7.2. Procedimiento de inferencia [D]

1. Establecer resultado primario, control principal, margen mínimo relevante, presupuesto y regla de exclusión **antes** de ejecutar el ensayo confirmatorio.
2. Usar pruebas pareadas cuando dos variantes resuelven las mismas instancias.
3. Calcular diferencias por unidad independiente y estimar intervalos de confianza (IC), preferentemente mediante bootstrap a nivel de dataset/mundo/trayectoria; no remuestrear shots como si fueran datasets independientes.
4. Reportar tamaño de efecto, IC, número de unidades, fallos, datos faltantes, no convergencias y tiempo total.
5. Ajustar multiplicidad de pruebas confirmatorias sobre varias comparaciones primarias; las exploratorias se etiquetan como tales.
6. Usar un piloto separado para estimar varianza/potencia; no escoger retrospectivamente los contrastes por su significación.
7. Mantener conjuntos de entrenamiento, validación y prueba separados, y en P4 separar familias de catálogos/mundos para impedir fuga por planes memorizados.

**Regla de interpretación:** un IC que incluya beneficios y perjuicios relevantes es **inconcluso**. Un IC que descarte el beneficio mínimo definido descarta esa utilidad práctica para la carga evaluada; no prueba inutilidad universal.

### 7.3. Criterios de continuidad

**[F] Candidato A1, aún pendiente de fijación para cada tarea:** reducción de tiempo total ≥10% a calidad no inferior por más de un punto porcentual, **o** mejora de calidad a presupuesto fijo. Debe seleccionarse una condición primaria antes del estudio, no después de observar cuál favorece a Trinity.

**[D] Decisión al terminar cada fase:**

- **Continuar:** resultado reproducible y mejora práctica sobre control igualado, con coste identificado.
- **Reformular:** efecto interesante pero atribución ambigua, coste alto o robustez insuficiente.
- **Descartar variante:** falla conformidad, no converge bajo presupuesto establecido o queda dominada en las cargas evaluadas.
- **Inconcluso:** evidencia insuficiente o IC demasiado amplio; declarar qué muestra adicional sería necesaria.

## 8. Información que debe recolectarse

### 8.1. Identificación y entorno

`experiment_id`, `run_id`, `problem_id`, `phase`, fecha UTC, versión del protocolo, commit, hash de configuración, versión de dependencias, SO, CPU/GPU, backend, precisión numérica, semilla(s), fuente/versión del dataset, artefacto del oráculo.

### 8.2. Configuración de Trinity

Número de esferas/mundos/Tiers/hijas H; centros/radios/marcos; tipo de región; partición angular; catálogos y versiones; relaciones de contención/pertenencia/genealogía; máscaras de elegibilidad; rutas de autorización; política C0–C3; logits; temperatura; prior; suelo de exploración; fases; observables; política de TTL/memoria; presupuesto.

### 8.3. Ejecución, resultados y costes

Entradas y salidas; resultado esperado; observaciones crudas (*shots* o trazas); probabilidades estimadas y exactas cuando sea posible; recompensas; pérdidas; gradientes; actualizaciones; errores; número de intentos; rechazos y revocaciones; fases de tiempo; memoria; tamaño y profundidad del circuito; compilaciones; cache hits/misses; mensajes; fallos y abstenciones.

### 8.4. Tabla mínima de resultados por corrida

| Columna | Tipo | Observación |
|---|---|---|
| `run_id` | texto | Único |
| `problem_id` | enum | P1–P5 |
| `variant_id`, `control_id` | texto | Configuración y comparación |
| `independent_unit_id` | texto | Dataset/mundo/trayectoria/familia |
| `seed`, `initialization_id` | entero/texto | Replicabilidad |
| `quality_primary`, `quality_secondary` | números | Definición y unidades en metadatos |
| `wall_time_s`, `peak_rss_bytes` | números | Extremo a extremo |
| `shots_total`, `attempts_total`, `failures_total` | enteros | No omitir ceros ni fracasos |
| `gate_count`, `depth`, `ancillas` | enteros | Nulos si no procede |
| `messages_total`, `bytes_logical`, `cache_hit_rate` | números | Nulos si no procede |
| `validity_status` | enum | `pass`, `fail`, `invalid`, `abstain` |
| `artifact_hash`, `config_hash` | texto | Auditabilidad |

Guardar además **observaciones por episodio y por paso de entrenamiento**, no solo la fila agregada.

### 8.5. Estructura sugerida del repositorio [D]

```text
experiments/
  README.md
  protocol/
    Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md
    hypotheses.yaml
    metric_definitions.yaml
  configs/
    p1/  p2/  p3/  p4/  p5/
  datasets/
    manifests/          # metadatos, generadores y hashes
  oracles/
    analytic/           # referencias independientes
  src/
    geometry/ registry/ relevance/ planners/
    executors/ trainers/ mediators/ audit/
  tests/
    conformity/         # E-A
    regression/
  results/
    raw/                # inmutables por run_id
    aggregates/
    figures/
    reports/
  logs/
    failures/
```

El plan de datos deberá especificar almacenamiento de entradas y trazas cuando sean públicas o sintéticas; si se emplean datos sensibles en el futuro, ajustar anonimización y autorizaciones antes de capturarlos.

## 9. Gráficas y cómo interpretarlas

| Figura esperada | Ejes / representación | Qué debe permitir concluir (o no) |
|---|---|---|
| P1 — Curva de fase | fase relativa vs `P(C=0)`; analítico/exacto/shots | Verificar sensibilidad y visibilidad; no inferir ventaja computacional |
| P1 — Curvas de aprendizaje | evaluaciones vs regret; bandas entre unidades | Convergencia/estabilidad y coste de entrenamiento |
| P2 — Calidad vs coste | tiempo o número de evaluaciones vs pérdida de prueba | Frontera calidad–recursos entre políticas y controles |
| P2 — Generalización | train/valid/test y OOD por configuración | Detectar sobreajuste y robustez |
| P3 — Ablación de memoria | diferencia pareada H−plano, con/sin memoria y señal | Atribución a información, memoria o coordinación |
| P3 — Mensajería | latencia y mensajes por episodio; distribuciones | Cuantificar sobrecarga real lógica |
| P4 — Escalabilidad | tiempo/memoria/nodos vs tamaño y profundidad | Separar crecimiento estructural y utilidad |
| P4 — Pareados por instancia | dispersión Trinidad vs plano con diagonal igualdad | Identificar en qué cargas existe ventaja o perjuicio |
| P5 — Error vs tiempo | residual/error de solución vs tiempo, por malla | Comparación a igual precisión |
| Síntesis — Ablaciones | estimación de efecto con IC para G/R/T/Q | Qué componente parece contribuir; no confundir correlación y causalidad sin control |

**Estándar de cada figura:** título, población, número de unidades independientes, métrica y unidad, barras/bandas de incertidumbre cuando proceda, presupuesto, control, fuente de datos y aclaración explícita de simulación frente a hardware. No mostrar solo casos exitosos.

## 10. Plan operativo sugerido

| Orden | Entregable | Condición para pasar a la fase siguiente |
|---|---|---|
| 0 | Revisión del protocolo, métricas y controles | Aprobación de alcance, criterios y riesgos |
| 1 | Núcleo mínimo + oráculos independientes | Interfaces ejecutables, registros completos |
| 2 | E-A / P1 pequeño | Tolerancias de unitariedad, probabilidad y gradiente cumplidas |
| 3 | E-B / P1 entrenamiento y P2 | Datos separados, presupuestos comparables, resultados completos |
| 4 | E-C / P3 | H comparada con mediador plano equiparado |
| 5 | E-D / P4 | Casos con reuso/no reuso, retiros, cargas desfavorables |
| 6 | E-D / P5 | Precisión numérica y coste comparable al solver convencional |
| 7 | Informe integral | Reproducibilidad, IC, negativos, limitaciones y decisiones |

### 10.1. Primera entrega técnica recomendada

Comenzar por un experimento pequeño que reproduzca el caso A1 de tres referencias, sin exigir todavía construcción completa de mundos. El informe inicial deberá contener:

1. Especificación exacta del circuito y estados de entrada.
2. Derivación independiente del resultado analítico y verificación numérica.
3. Barrido de `β`, pesos y fases; resultados exactos y, por separado, resultados por shots.
4. Comparaciones con mezcla/selección y circuito plano de igual familia.
5. Verificación de gradientes y registro de todas las configuraciones.
6. Gráficas de probabilidad, fase, regret, coste y errores numéricos.
7. Conclusión delimitada: **qué se confirmó**, **qué falló**, **qué permanece sin evidencia**.

Este primer entregable funciona como banco de pruebas de calidad para los problemas posteriores. **Si no reproduce las identidades conocidas, no debe utilizarse para reclamar propiedades de aprendizaje o arquitectura.**

## 11. Riesgos y decisiones aún abiertas

| Riesgo / decisión | Respuesta prevista |
|---|---|
| Elección de política C0/C1/C2 | Comparación; no declarar ganadora antes de los datos |
| Elección del ansatz y optimizador | Piloto con presupuesto fijo; reportar fallos y sensibilidad |
| Métrica primaria de T1 | Pendiente; seleccionar antes de E-D confirmatorio |
| Geometría decorativa | Anclajes permutados y modelo sin geometría, equiparados |
| Control plano debilitado | Igualar servicios, señales, capacidad y caché |
| Exceso de combinaciones | Barridos exploratorios seguidos de contrastes priorizados |
| Estado de control descartado | Comprobar observable; no atribuir fase donde no puede observarse |
| Postselección engañosa | Contar probabilidad de éxito, fallos y coste por resultado válido |
| Fugacidad/obsolescencia de información | Congelamiento por episodio, versión, TTL e idempotencia |
| Sobrecoste de simulación | Limitar dimensiones y especificar copias de estado/densidad |
| Sobreinterpretación | Separar validez, interferencia, aprendizaje, utilidad y ventaja |
| Resultados negativos | Publicar también nulos, inconclusos y no convergencias |

## 12. Plantilla de conclusión por experimento

```markdown
### Resultado: <run_group_id>
- Pregunta e hipótesis:
- Estado: exploratorio / confirmatorio
- Unidad independiente y N:
- Datos, semillas, configuración y hash:
- Métrica primaria y dirección favorable:
- Control principal y presupuesto equiparado:
- Resultado Trinity / resultado control:
- Diferencia pareada e IC:
- Coste completo y tasa de fallo:
- Pruebas E-A aplicables:
- Ablaciones realizadas:
- Amenazas a la validez:
- Interpretación: compatible / incompatible / inconcluso
- Qué NO demuestra:
- Decisión: continuar / reformular / descartar / ampliar muestra
```

## 13. Fuentes internas y límites documentales

**Base documental inspeccionada:** *Trinity-QCD: propuesta formal consolidada v0.3.0*, 10 de noviembre de 2026. En particular:

- §§ 2–6: geometría, relaciones, referencias, relevancia, participación y SELECT.
- § 7: interferencia, observables, marcadores, postselección y límites de lecturas reducidas.
- § 8: memoria, utilidad, gradientes, entrenamiento y evaluación congelada/online.
- § 9: composición entre Tiers, H híbrida, crecimiento y refinamiento.
- § 10: ejemplos analíticos de referencia, incluidas tres alternativas y memoria contextual.
- § 12: programa de evaluación y falsación E-A–E-D, umbrales, controles, incertidumbre y criterios candidatos de continuidad.

Las **cinco tareas**, la secuencia operativa, los formatos de registro, algunas variantes y parte de las métricas son **diseños experimentales nuevos [D]** de este plan. Deben discutirse antes de declararlos protocolo confirmatorio. La formalización original declara E-B/E-C/E-D y mediciones físicas **pendientes**, no completadas.

---

**Principio rector:** el éxito de Trinity-QCD no se evaluará por la cantidad de operaciones o sofisticación de sus diagramas, sino por resultados reproducibles, atribuibles a mecanismos concretos y comparables a controles que reciban las mismas oportunidades y recursos.
