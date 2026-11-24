# Evaluación de soluciones documentadas para las discrepancias D-01–D-45 de Trinity

Fecha de inspección: 16 de noviembre de 2026. Estado: evaluación documental para revisión; no autoriza ni ejecuta cambios de implementación.

## Alcance, evidencia y criterio de decisión

Se evalúan los 45 identificadores del [contraste técnico r2](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:1>), usando su [registro trazable](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261116_verificacion/registro_discrepancias.json:1>). Esta evaluación no sustituye aquel diagnóstico: determina qué respuesta ya está documentada y hasta dónde llega. No se han ejecutado campañas, pruebas ni diagnósticos del motor. Las comprobaciones V01–V17 citadas en r2 son evidencia preexistente, no verificaciones nuevas de esta etapa.

El código actual se contrastó por inspección de símbolos y relaciones mediante el grafo, lectura de implementaciones y cotejo SHA-256: los **230 archivos Python** enumerados en el [anexo de huellas de la auditoría](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/auditoria_python_20261115/Anexo_D_Huellas.md:1>) coinciden con sus huellas. El informe r2 inspeccionado tiene SHA-256 **6ff08a3dc628cb46c6c06c28d9d159754ff00b7488680b7c8201cc043b7fa9a5**. Esta identidad permite vincular sus verificaciones al código examinado; no demuestra que todas las afirmaciones de la auditoría sean correctas. Las secciones siguientes separan esas observaciones de los contratos documentales.

La autoridad se determina por alcance y declaración explícita, no por fecha. En particular:

- La [especificación de comportamiento, condición documental y §3.2](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:15>) distingue acuerdos, propuestas y cuestiones abiertas; admite operadores deterministas iniciales sin atribuirles aprendizaje.
- La [propuesta SID, §§1 y 15](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:15>) no convierte sus reglas nuevas en acuerdos. El [plan físico SID, §§1–3](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:3>) y el [protocolo implementado](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:3>) delimitan un perfil operativo; no prometen todo el repertorio de la propuesta.
- La [errata geométrica, L7–18](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:7>) fija tres interpretaciones operativas y preserva la fuente original. No acredita aprobación editorial de sus autores.
- El [análisis de estructura óptima, L3–11](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:3>), la [reformulación QCD v0.2, L3–20](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:3>), la [ampliación A1, §12](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:439>) y la [formalización v0.3.0, «Estado de la propuesta»](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>) mantienen decisiones como propuestas. Especificación matemática, aprobación y utilidad empírica son estados distintos.
- El [protocolo TU, §§0–1](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:13>) es el referente de las pruebas; la [implementación TU, «Alcance y estado»](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:3>), la [verificación, «Límites»](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:67>) y el [programa de principales](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:3>) documentan restricciones y operación. Una restricción declarada no redefine por sí sola una métrica del protocolo.

Las clasificaciones significan:

| Clasificación | Criterio aplicado |
|---|---|
| **Resuelta documentalmente** | Existe un contrato concreto aplicable al perfil examinado, suficiente para resolver la diferencia identificada sin escoger otra semántica esencial. Puede estar implementado o seguir pendiente de implementación. No equivale a aprobación de cambios. |
| **Solución plausible** | Se recupera una única propuesta fundamentada que aborda la diferencia, pero su adopción, contratos esenciales o validación están incompletos. No se considera lista para implementación. |
| **Requiere investigación** | No se encontró una respuesta suficientemente fundamentada para el problema completo. Se identifican las preguntas o decisiones abiertas, incluidas decisiones normativas de modelo o API. No presupone que todas sean problemas científicos fundamentales. |
| **No requiere corrección** | El comportamiento del perfil examinado es deliberado, está expresamente restringido o la diferencia es interpretativa. No declara realizada la capacidad general que queda fuera de ese perfil. |

Cada D recibe **una sola clase**. En discrepancias compuestas se explicita qué parte está cerrada y cuál no; una solución parcial no cierra el conjunto. Los «pendientes» son vacíos constatados, no propuestas de solución propias. «No requiere corrección» se refiere al comportamiento bajo el contrato identificado, no a cualquier afirmación que pudiera hacerse sobre sus resultados.

## Matriz resumen

| ID | Clasificación | Respuesta o límite documental | ¿Sin decisiones esenciales nuevas? |
|---|---|---|---|
| [D-01](#d-01) | Resuelta documentalmente | Errata: 259 identidades y 229 bolas; ya coincide. | Sí, en el alcance indicado |
| [D-02](#d-02) | Resuelta documentalmente | Errata: centros 3r, bolas 4r; ya coincide. | Sí, en el alcance indicado |
| [D-03](#d-03) | Resuelta documentalmente | Errata: ecuaciones XZ para el prototipo. | Sí, en el alcance indicado |
| [D-04](#d-04) | Solución plausible | Máxima holgura SOCP propuesta; adopción y certificado abiertos. | No |
| [D-05](#d-05) | Solución plausible | partial-SWAP propuesto; contrato intergeneracional incompleto. | No |
| [D-06](#d-06) | No requiere corrección | Perfiles históricos y sin expected separados expresamente. | No procede corregir el perfil |
| [D-07](#d-07) | No requiere corrección | Tipos acotados; no contrato universal de tensor/campo. | No procede corregir el perfil |
| [D-08](#d-08) | No requiere corrección | Vistas y publicación atómica; etiquetas no equivalentes. | No procede corregir el perfil |
| [D-09](#d-09) | Solución plausible | Coste integral propuesto; estimadores y recolocación incompletos. | No |
| [D-10](#d-10) | No requiere corrección | Jacobi/guardas declarados; no SCC arbitrarias prometidas. | No procede corregir el perfil |
| [D-11](#d-11) | No requiere corrección | Control histórico compartido deliberado; TU separado. | No procede corregir el perfil |
| [D-12](#d-12) | No requiere corrección | K discreta normalizada adoptada para el perfil. | No procede corregir el perfil |
| [D-13](#d-13) | Solución plausible | Combinación U/D/G propuesta; señales y calibración abiertas. | No |
| [D-14](#d-14) | No requiere corrección | Snapshots por eventos; extensiones temporales opcionales. | No procede corregir el perfil |
| [D-15](#d-15) | Requiere investigación | Admisión definida; predictor de rentabilidad sin diseño suficiente. | No |
| [D-16](#d-16) | No requiere corrección | Control graph equivalente por construcción. | No procede corregir el perfil |
| [D-17](#d-17) | No requiere corrección | Retirada explícita del paseo como núcleo predeterminado. | No procede corregir el perfil |
| [D-18](#d-18) | Solución plausible | Dos relojes propuestos; ciclo persistente incompleto. | No |
| [D-19](#d-19) | No requiere corrección | Brier/utilidad permitidos; KL diagnóstica no obliga penalización. | No procede corregir el perfil |
| [D-20](#d-20) | Solución plausible | Resúmenes regionales propuestos; contenido/retención abiertos. | No |
| [D-21](#d-21) | No requiere corrección | Control plano con la misma función e información. | No procede corregir el perfil |
| [D-22](#d-22) | No requiere corrección | Búsqueda clásica y composición acotada declaradas. | No procede corregir el perfil |
| [D-23](#d-23) | No requiere corrección | Método diagonal/grueso y control plano explícitos. | No procede corregir el perfil |
| [D-24](#d-24) | No requiere corrección | Ramas internas e índices espaciales tienen alcance declarado. | No procede corregir el perfil |
| [D-25](#d-25) | Solución plausible | Acción reuse documentada; puente SID–dominio sin cerrar. | No |
| [D-26](#d-26) | Resuelta documentalmente | Manifiesto de revisión exacto; adaptador no lo conserva plenamente. | Sí, en el alcance indicado |
| [D-27](#d-27) | Requiere investigación | No hay ley conjunta aprobada que resuelva la precedencia. | No |
| [D-28](#d-28) | Requiere investigación | No hay diseño de aprendizaje del retorno integral J. | No |
| [D-29](#d-29) | No requiere corrección | Plantilla inicial y geometría/recursividad conjuntas declaradas. | No procede corregir el perfil |
| [D-30](#d-30) | Requiere investigación | Convención de niveles frente a profundidad sin definir. | No |
| [D-31](#d-31) | Requiere investigación | No hay formulación del óptimo global dinámico certificado. | No |
| [D-32](#d-32) | Solución plausible | Misma legalidad exigida; interfaz de factibilidad incompleta. | No |
| [D-33](#d-33) | No requiere corrección | Gate exacto conservador y escalas condicionadas a presupuesto. | No procede corregir el perfil |
| [D-34](#d-34) | No requiere corrección | Consultas finitas y reconstrucción de índices declaradas. | No procede corregir el perfil |
| [D-35](#d-35) | Requiere investigación | Falta semántica de tránsito temporal de los enlaces. | No |
| [D-36](#d-36) | Solución plausible | Trabajo afectado y censura; nivel de servicio no cerrado. | No |
| [D-37](#d-37) | Solución plausible | Validación externa propuesta; cobertura independiente parcial. | No |
| [D-38](#d-38) | Resuelta documentalmente | Fórmula por publicaciones válida/total ya definida. | Sí, en el alcance indicado |
| [D-39](#d-39) | Solución plausible | Registro por operación definido parcialmente por dominio. | No |
| [D-40](#d-40) | No requiere corrección | Ámbitos worker/supervisor/inferencia explícitos. | No procede corregir el perfil |
| [D-41](#d-41) | Resuelta documentalmente | Separación de evaluación inicial y actualizaciones ya exigida. | Sí, en el alcance indicado |
| [D-42](#d-42) | No requiere corrección | Calidad condicionada y cobertura conservadas por diseño. | No procede corregir el perfil |
| [D-43](#d-43) | No requiere corrección | Revisiones congeladas; no equivalencia automática entre cortes. | No procede corregir el perfil |
| [D-44](#d-44) | No requiere corrección | Cierre técnico separado de éxito y confirmación. | No procede corregir el perfil |
| [D-45](#d-45) | Requiere investigación | Contrato de entrada JSON del verificador indeterminado. | No |

## Arquitectura geométrica y antecedentes de ejecución

<a id="d-01"></a>

### D-01. «259 únicas» frente a 259 instancias y 229 bolas

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-01, L70](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:70>).

**Antecedente y solución documental única.** La fuente visual presenta 7×37 esferas; su lectura como objetos geométricos únicos entra en conflicto con las coincidencias. La errata **DOC-SEED-COUNT** establece exactamente **259 instancias con identidad y linaje, 229 bolas distintas**, multiplicidades 220×1, 8×4 y 1×7, sin fusionar instancias; usa tolerancia normalizada 10⁻¹². Véanse [fuente visual, §§2 y 5](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:27>), [comportamiento, §2.2, L121–127](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:121>) y [errata, L16](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:16>).

**Python actual.** [cartesian_seed y audit_seed, L18–95](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/seed.py:18>) distinguen instancias y agrupaciones geométricas; el registro de identidad no se reduce a los representantes de las agrupaciones.

**Concreción y alcance.** Sí: identidad, cuenta, multiplicidad y tolerancia están fijadas para la semilla. La resolución ya coincide con el código. No está pendiente otro algoritmo para este caso; permanece separada la eventual edición de la fuente original. El número de entidades lógicas no debe interpretarse como número de posiciones distintas.

<a id="d-02"></a>

### D-02. Envolvente literal de 3r frente a extensión de bolas de 4r

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-02, L78](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:78>).

**Antecedente y solución documental única.** La fuente da A=3r y centros con norma máxima 3r; la extensión de una bola añade su radio. **DOC-ENVELOPE** fija 3r como cota de centros y **4r como cota de las bolas completas**; la incrustación utiliza esa extensión y un margen configurable. Fuentes: [visual, parámetros y §2, L19–39](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:19>), [comportamiento, §2.2, L127](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:127>) y [errata, L17](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:17>).

**Python actual.** [audit_seed y embed_seed, L42–113](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/seed.py:42>) calculan extensión y escala de incrustación considerando centro más radio.

**Concreción y alcance.** Sí para la geometría de esta semilla. El margen es un parámetro explícito, no una semántica ausente. La implementación sigue la errata; no hay fundamento documental para volver a usar 3r como envolvente de bolas. La solución no cambia retrospectivamente la literalidad de la fuente.

<a id="d-03"></a>

### D-03. Paralelos XY en la prosa frente a XZ en las ecuaciones

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-03, L86](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:86>).

**Antecedente y solución documental única.** La prosa visual menciona XY, pero las ecuaciones mantienen y constante. **DOC-PARALLELS** decide que en el prototipo prevalezcan las ecuaciones: y=y_c+r cosφ, ρ=r sinφ, x=x_c+ρ cosθ, z=z_c+ρ sinθ; los paralelos están en XZ. Fuentes: [visual, §3](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:43>) y [errata, L18](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:18>).

**Python actual.** [latitude_point, L115–120](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/seed.py:115>) implementa esa parametrización.

**Concreción y alcance.** Sí para el prototipo: ejes y fórmulas son inequívocos. La intención gráfica original sigue pendiente de revisión editorial, como reconoce la propia errata. Esa incertidumbre no obliga a elegir ejes nuevos para implementar la resolución operativa ni prueba que el código use un sistema incorrecto.

<a id="d-04"></a>

### D-04. Construcción geométrica general propuesta frente a generador automático de parejas

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-04, L94](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:94>).

**Antecedentes y propuesta única recuperada.** [Comportamiento, §2.5, L155–165](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:155>) mantiene abierta la elección del punto interior para varias progenitoras. El [análisis de estructura óptima, §4.2, L130–149](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:130>) propone una respuesta concreta para **máxima holgura**: maximizar δ sujeto a ||c−c_i||+δ≤r_i y usar r_H=ηδ, 0<η<1. Su fundamento es la formulación SOCP y la verificación de contención. Es una recomendación de investigación, no una regla adoptada; el documento advierte que no reproduce necesariamente el centroide volumétrico original.

**Python actual.** [generate_first_generation, L67–163](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/recursion.py:67>) automatiza parejas de radios iguales. El [registro estructural, L232 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/structure.py:232>) puede validar candidatos explícitos; esa aceptación no construye el centro general.

**Concreción.** No para una implementación general sin decisiones nuevas. Faltan adopción del objetivo frente al centroide, referencia contractual para desempates, política numérica/certificado cerca de la frontera y selección de soportes. El ejemplo numérico fallido que el propio análisis conserva impide tratar un optimizador genérico como certificado.

**Cuestión abierta.** Si máxima holgura es la regla que debe sustituir al centroide y bajo qué contrato se certifican sus resultados. La propuesta matemática justifica «plausible», pero no «resuelta».

<a id="d-05"></a>

### D-05. Recursión organizativa frente a transformación cuántica entre generaciones

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-05, L102](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:102>).

**Antecedentes y propuesta única recuperada.** El [roadmap, §§4–5](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/RESEARCH_ROADMAP.md:123>) distingue recursividad geométrica de transferencia de estados. Para la transferencia coherente, la [propuesta de generaciones, sección sobre partial-SWAP, L305–350](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:305>) postula un acoplamiento partial-SWAP con ángulo dependiente del solapamiento, incorporando una ancilla de la hija. La propuesta [declara su estado pendiente, L3–29](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:3>) y diferencia existencia de un canal válido de utilidad física.

**Python actual.** [recursion.py, generate_first_generation](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/recursion.py:67>) crea geometría; [evaluation.py, L119–165](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/evaluation.py:119>) ejecuta casos cuánticos acotados. El [protocolo de arquitectura v0.2, L122–123](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_2.md:122>) no presenta sus nacimientos organizativos como generaciones cuánticas.

**Concreción.** No: disponer de un canal candidato no fija qué progenitora aporta el estado, la composición cuando varias hijas comparten progenitoras, el calendario ni la semántica global de conservación/descarte para el mecanismo completo. Esos puntos aparecen como decisiones de la propuesta; no se completan aquí.

**Cuestión abierta.** Adopción y validación de ese único mecanismo candidato para el objetivo físico pretendido, con dimensiones, orden y recursos explícitos. R1 y las pruebas de organización no lo validan.

<a id="d-06"></a>

### D-06. Antecedente con respuesta esperada frente a ejecución sin oráculo precargado

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-06, L110](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:110>).

**Decisión documentada.** Se conserva el perfil histórico como antecedente y se evalúa la computación sin respuesta precargada en un perfil separado. El [plan físico SID, §2](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:25>) identifica la limitación histórica; el [protocolo de arquitectura v0.2, L5–9 y L25–39](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_2.md:5>) exige un TaskSpec sin expected y conserva las interfaces v0.1.

**Python actual.** [TaskContract, L57–88](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/runtime.py:57>) y [WorkPlan, L16–26](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/world_tasks.py:16>) pertenecen al antecedente con expectativas; [TaskSpec, L39 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/task_spec.py:39>) define el DAG sin ese campo.

**Concreción y alcance.** La separación está especificada e implementada. No requiere corregir el perfil histórico ni atribuirle las garantías del posterior. Tampoco hay una decisión documental que obligue a reinterpretar los experimentos antiguos como computación independiente de su expectativa; la validez de una conclusión depende de cuál perfil produjo sus datos.

## SID: contratos, planificación y verificación

<a id="d-07"></a>

### D-07. Contrato general de representación frente a tipos y formas especializados

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-07, L134](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:134>).

**Restricción documentada.** La [propuesta SID, §3, L54–92](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:54>) describe una representación general. El [plan físico, §3, L35–42](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:35>) restringe expresamente el perfil inicial a escalares y difiere códecs generales; el [protocolo operativo, L3–6](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:3>) lo confirma. La [ampliación SID+CRC, L21–27](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:21>) añade NumericArray float64 inmutable con forma en el valor y contratos específicos.

**Python actual.** [VariableDefinition, L26–44](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/model.py:26>), [tipos y NumericArray, L136 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/types.py:136>) y [operadores numéricos CRC](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/numeric.py:13>) no establecen un campo shape/visibilidad universal equivalente al esquema completo de la propuesta.

**Concreción y alcance.** No requiere corrección para el perfil explícitamente restringido. La ampliación documentada ya explica el comportamiento observado; no es una solución general para tensores, campos, objetos ni visibilidad arbitraria. Esos contratos continúan fuera del alcance acreditado, como reconoce el [análisis de estructura, §8.2, L525–531](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:525>). Esta clasificación no declara implementable esa generalización.

<a id="d-08"></a>

### D-08. Máquina de estados propuesta frente a vistas operativas diferentes

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-08, L142](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:142>).

**Mecanismo documentado.** La [propuesta SID, §6.1, L157–161](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:157>) separa registros inmutables de estados de trabajo. El [protocolo operativo, L20–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:20>) concreta publicación validada en un tramo sin await, con intento y manifiesto exactos.

**Python actual.** [estados de demanda, L168 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/model.py:168>), [vistas de operación del motor, L125–174](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/engine.py:125>) y [publish_batch, L231–342](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/store.py:231>) separan esas responsabilidades; no exponen una transición duradera VALIDATING ni una traducción literal de todas las etiquetas propuestas.

**Concreción y alcance.** No requiere corrección por la sola diferencia de vocabulario o duración visible. La validación está en la operación de publicación. No se ha documentado ni demostrado una equivalencia exhaustiva de máquinas; tampoco aparece un contrato operativo que exija persistir cada etiqueta de la propuesta. Sigue sin estar definido un contrato de observabilidad que permita deducir tiempos de validación o invalidaciones contando esas etiquetas. Esa limitación interpretativa no demuestra una publicación sin validar.

<a id="d-09"></a>

### D-09. Selección adaptativa del ejecutor y coste integral frente a bindings explícitos

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-09, L150](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:150>).

**Propuesta única recuperada.** [SID, §8, L186–209](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:186>) plantea filtrar primero ejecutores admisibles y comparar después un coste total de cálculo, comunicación, espera y gestión, en unidades comunes; contempla estimaciones conservadoras iniciales y medias observadas versionadas.

**Python actual.** [ExecutionBinding y rutas, L17–84](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/routes.py:17>) fijan la colocación autorizada. [Planner.ready, L40–65](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/planner.py:40>) ordena trabajo listo; [SignalEstimator, L6–59](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/signals.py:6>) actualiza coste observado de cálculo. El [protocolo SID, L39–49](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:39>) documenta esta restricción.

**Concreción.** No para la selección adaptativa general: la fórmula y su fundamento existen, pero no cierran los modelos de espera/transporte/gestión, sus observaciones ni la actualización segura de bindings y reservas entre ejecutores. La documentación del perfil fijo no aprueba esa extensión.

**Cuestión abierta.** Especificación y validación de esos estimadores y del contrato de recolocación. No se infiere aprendizaje integral del planificador a partir de medias de cálculo.

<a id="d-10"></a>

### D-10. Ciclos y ramas generales frente a contratos explícitos limitados

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-10, L158](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:158>).

**Mecanismo documentado.** [SID, §§7.1 y 9](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:180>) exige grupos explícitos para ciclos autorizados y un contrato adicional para especializar dependencias condicionadas. La [ampliación SID+CRC, L100–115](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:100>) concreta grupos Jacobi con residuo/incremento, recurrencia por épocas y guardas que conservan la unión de entradas; la especialización fija exige recompilación cuando cambia la fuente.

**Python actual.** [groups.py, L51 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/groups.py:51>), [lower_guards, L18–65](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/guards.py:18>) y [coordinator.py, L52 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/coordinator.py:52>) implementan esos contratos y rechazan ciclos no declarados.

**Concreción y alcance.** No requiere corrección dentro de los casos declarados. No existe promesa operativa de resolver SCC arbitrarias ni de optimizar toda rama dinámicamente. El [análisis, §8.3, L533–539](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:533>) recuerda que un residuo pequeño no prueba error pequeño sin hipótesis adicionales; la aceptación de un grupo no valida cualquier sistema numérico.

<a id="d-11"></a>

### D-11. Control incremental compartido frente a validación independiente del mecanismo SID

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-11, L166](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:166>).

**Decisión documentada.** La [malla histórica SID, L14–19](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/sid_v0_1.md:14>) declara controles que comparten plan/firma y SidStore para aislar costes del motor, rutas y mensajes. No los define como implementaciones independientes de toda la semántica de caché. [TU-P02, §4.3, L265–272](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:265>) introduce comparación con dirty-bit/versiones y exige un oráculo de exactitud independiente.

**Python actual.** El [benchmark SID histórico](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid_benchmark.py:1>) usa el almacén compartido; [ConventionalCache, L1–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:1>) y [reference, L12–36](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/incremental.py:12>) proporcionan posteriormente rutas separadas para caché convencional y aritmética de referencia.

**Concreción y alcance.** No requiere corrección del control histórico para la pregunta que declaró. La comparación TU posterior no vuelve independiente aquel control ni valida retrospectivamente sus reglas compartidas. La independencia completa del entorno dinámico es otra cuestión, tratada en D-37. La igualdad de valores por oráculo y la independencia del mecanismo incremental son propiedades distintas.


## CRC: representación, señales y adaptación

<a id="d-12"></a>

### D-12. Campo espacial propuesto frente a responsabilidades discretas iniciales

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-12, L202](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:202>).

**Restricción documentada.** El [CRC original, §§3.1–3.4 y agenda P01–P03](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:124>) propone un dominio espacial cuya medida y correspondencia con tareas requieren precisión. La [ampliación SID+CRC, L54–63](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:54>) fija una realización discreta: K no negativa, normalizada por tarea y, por defecto, una región por ejecutor. La [malla CRC, L9–12](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:9>) advierte que esos DAG no tienen mapeo espacial natural y no presupone beneficio geométrico.

**Python actual.** [RegionMapper](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/mapping.py:1>) construye responsabilidades; [RelevanceField](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/field.py:19>) conserva masas regionales. No es por ello una discretización certificada de un campo físico continuo.

**Concreción y alcance.** No requiere corrección para la representación discreta declarada. Esa elección es un mecanismo operativo concreto y no una afirmación de que cualquier asignación espacial sea equivalente. La política general de mapeo permanece fuera del contrato inicial; el análisis [§5.2, L219–231](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:219>) limita la conservación e impide sumar sin distinción masas de madres e hijas que representan el mismo trabajo.

<a id="d-13"></a>

### D-13. Incertidumbre, criticidad y ganancia frente a la señal realmente usada

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-13, L210](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:210>).

**Propuesta única recuperada.** [CRC, §3.5, L205–227](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:205>) postula la combinación s=w_UÛ+w_DD̂+w_GĜ, con señales no negativas normalizadas, pesos no negativos que suman uno y coste separado. Su fundamento es integrar incertidumbre, criticidad y ganancia, no identificar relevancia con coste. Los pesos numéricos del ejemplo se declaran ilustrativos. Las [agendas P05/P06, L460–474](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:460>) exigen cerrar estimadores, normalización y calibración.

**Python actual.** [SignalEstimator, L6–59](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/signals.py:6>) usa fracción de salidas demandadas únicas o sustituye la relevancia por residual/(1+residual); transporta gain sin integrarlo en esa puntuación. [CRCPlanner.rank, L17–80](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/policy.py:17>) añade contexto y divide por coste. La elección inicial se reconoce en [SID+CRC, L65–74](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:65>).

**Concreción.** No para la combinación general: faltan diccionario operativo de U/G, tratamiento de ausencias, escalas y pesos calibrados. Que el perfil ya defina una criticidad concreta no completa esas señales.

**Cuestión abierta.** Si esta combinación produce una relevancia útil y robusta en la tarea declarada. La propuesta es plausible; ni copiar los pesos del ejemplo ni interpretar gain como beneficio calibrado está autorizado documentalmente.

<a id="d-14"></a>

### D-14. Suavizado o propagación autónoma frente a actualizaciones por eventos

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-14, L218](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:218>).

**Decisión documentada.** El [CRC original, §§3.8–3.9, L278–317](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:278>) marca normalización probabilística y evolución temporal como extensión/hipótesis. [SID+CRC, L76–84 y L135–141](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:76>) adopta snapshots por eventos con secuencia, vigencia y TTL; suavizado y selección probabilística quedan experimentales y los dominios continuos/fase se difieren.

**Python actual.** [RelevanceField.update](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/field.py:19>) actualiza el snapshot; [research.py, L16–46](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/research.py:16>) contiene experimentos separados. No existe difusión autónoma en la política predeterminada.

**Concreción y alcance.** No requiere corrección de esa política. No se encontró una decisión que obligue a activar el suavizado por defecto. Las condiciones matemáticas de una propagación estable que propone el [análisis, §5.6, L271–279](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:271>) no acreditan su utilidad ni su adopción. No se recupera de ellas una obligación de convertir CRC en dinámica continua o cuántica.

<a id="d-15"></a>

### D-15. Adaptación rentable propuesta frente a estimaciones externas y pruebas sintéticas

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-15, L226](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:226>).

**Documentación y límite de la respuesta.** El [CRC, §4.3 y P09](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:361>) exige beneficio, presupuesto y conservación/transferencia de estado. El [análisis, §5.8, L293–305](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:293>) formula una desigualdad candidata entre mejora prevista y costes de crear, transferir y mantener, con margen de incertidumbre. No define un estimador validado de esos términos para las cargas de Trinity.

**Python actual.** [AdaptationEstimate y AdaptationController, L13–162](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/adaptation.py:13>) reciben estimaciones y validaciones externas; verifican admisión, dos checkpoints positivos y condiciones de activación/rollback. [SID+CRC, L119–133](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:119>) distingue explícitamente ese mecanismo de la calidad del predictor y del ensayo PDE; [experimento CRC, L35–46](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:35>) mantiene esa separación.

**Concreción.** No hay solución suficientemente fundamentada para el problema completo de **adaptación rentable basada en estimaciones fiables**. Sí existe un contrato transaccional de admisión; no sustituye la predicción. La desigualdad por sí sola no constituye un modelo ejecutable de beneficio.

**Cuestiones abiertas.** Qué mejora operacional se predice, con qué observaciones y horizonte, cómo se cuantifica el error y cómo se valida ahorro neto frente al control plano equivalente. Pasar el ensayo sintético no responde esas preguntas. La investigación pendiente afecta utilidad y validez de la inferencia, no la mera existencia del controlador.

<a id="d-16"></a>

### D-16. CRC y control graph comparten el mismo contexto matemático

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-16, L234](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:234>).

**Decisión y fundamento documentados.** [SID+CRC, L40–45](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:40>) y [malla CRC, L17–33](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:17>) exigen un control graph con la misma K y reglas de servicio. El [análisis, §5.3, L233–245](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:233>) deriva la equivalencia de contexto con un grafo compilado.

**Python actual.** [CRCPlanner.rank, L17–80](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/crc/policy.py:17>) implementa dos representaciones del mismo cálculo: Σ_r W_ri(M_r−W_ri q_i) y (WᵀW−diag(WᵀW))q. Al expandir M_r=Σ_j W_rj q_j se obtiene la misma suma excluyendo j=i, bajo las mismas responsabilidades y señales.

**Concreción y alcance.** No requiere corrección: la equivalencia es el control documentado. No acredita identidad de redondeo bit a bit ni igualdad de coste de representación. Una diferencia de tiempos puede medir compilación/almacenamiento; no demuestra información decisoria adicional de la geometría. La discrepancia es de atribución potencial del resultado, no de ausencia de un mecanismo.

## QCD: cambios de modelo, aprendizaje, memoria y pruebas

<a id="d-17"></a>

### D-17. Paseo direccional original frente a control coherente de operaciones

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-17, L285](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:285>).

**Cambio deliberado documentado.** La [propuesta QCD original, §§3.2–3.4](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md:166>) y la [formalización v0.2, §§3.2–3.5](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md:182>) describen el paseo. El [informe ND v0.1, ND-06](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md:131>) lo desarrolla. La [reformulación ND v0.2, L3–13 y ND-06](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:3>) retira expresamente su condición de núcleo recomendado por defecto y propone control coherente de operaciones referenciadas. Esa retirada explícita, no su fecha, fundamenta el cambio de modelo.

**Python actual.** [quantum.py, L132–246](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/quantum.py:132>) prepara control, aplica SELECT y recombina; la [formalización v0.3.0, núcleo operacional](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:252>) lo distingue del paseo histórico. El [protocolo ejecutable QCD, L53–61 y L84–85](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:53>) identifica el alcance adoptado para sus pruebas.

**Concreción y alcance.** No requiere corregir SELECT para que vuelva a ser un paseo. La decisión experimental está explícita, aunque las propuestas generales y los 19 ND continúen sin aprobación científica, según [v0.3.0, L312–320](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>). No existe equivalencia automática entre ambos espacios de estado ni entre sus conclusiones.

<a id="d-18"></a>

### D-18. Ciclo persistente de aprendizaje propuesto frente a entrenamiento offline y evaluación congelada

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-18, L293](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:293>).

**Antecedente.** La [formalización QCD v0.2, §6.5, L489–507](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md:489>) ya permite entrenamiento clásico sobre simulador; no exige por sí misma un servicio online persistente. La discrepancia se refiere a la ampliación posterior del ciclo, no a una prohibición de entrenar offline.

**Propuesta única recuperada.** La [ampliación A1, §§2 y 8](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:17>) y [v0.3.0, «Dos relojes», L56–66 y «Vigencia», L113–119](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:56>) postulan el ciclo síncrono por episodios: plan y parámetros fijados durante la ventana coherente; tras medición se actualizan memoria y parámetros para el episodio siguiente; ID de lote, versión base e idempotencia impiden aplicar actualizaciones incompatibles.

**Python actual.** [fit_model, L186–271](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/training.py:186>) entrena por lotes, selecciona por validación y entrega parámetros congelados. [contracts.py, L266 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/contracts.py:266>) contiene contratos, sin constituir por sí solo un servicio online persistente. [QCD ejecutable, L84–85](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:84>) excluye entrenamiento online; [TU, L111–120](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:111>) congela modelos para evaluación.

**Concreción.** No para el ciclo persistente general. La frontera causal está fundamentada, pero faltan tarea/señal efectiva de actualización, ámbito y retención del estado, autoridad y compatibilidad entre tareas, y un protocolo online concreto. La [lista abierta A1, L439–447](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:439>) impide tratar esas decisiones como aprobadas.

**Cuestión abierta.** Cómo instanciar y evaluar ese ciclo con presupuesto y contratos completos. La evaluación congelada actual es deliberada; no equivale a haber implementado la propuesta persistente.

<a id="d-19"></a>

### D-19. Utilidad regularizada propuesta frente a KL y entropía diagnósticas

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-19, L301](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:301>).

**Decisión documentada.** [A1, §3, L94–106](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:94>) propone una utilidad regularizada. La [formalización v0.3.0, «Utilidad y pérdida», L72–86](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:72>) permite anular términos en ablaciones y usar Brier o pérdida logarítmica para clasificación. No exige penalización KL positiva en todo experimento.

**Python actual.** [loss_gradient, L164–183 y fit_model, L186–271](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/training.py:164>) optimizan Brier o utilidad según el objetivo; calculan entropía y KL para la traza sin incluirlas por ello en el gradiente de la pérdida.

**Concreción y alcance.** No requiere corrección para esos objetivos explícitos. El diseño permite esta especialización, pero medir KL no demuestra optimizarla ni imponer confianza entre políticas sucesivas. No se ha documentado una decisión que seleccione coeficientes positivos generales para las campañas examinadas; no corresponde completarlos ni inferirlos de las curvas.

<a id="d-20"></a>

### D-20. Memoria regional general frente a retención de shares y XOR

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-20, L309](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:309>).

**Propuesta única recuperada.** [A1, §5.1, L191–205](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:191>) postula memoria regional clásica de **resúmenes acotados por episodio**, con medias b⁺=(1−a)b+a·u(o), conteos separados y compatibilidad por versiones/participantes. [v0.3.0, «Memoria H y caché», L109–119](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:109>) conserva ese mecanismo y exige unidad, ámbito y retención por componente.

**Python actual.** [ClassicalMediator, L79–241](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/coordination.py:79>) retiene mensajes share autorizados, invalida por vigencia/contexto y calcula XOR de las dos contribuciones al congelar. Los [ensayos P3](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/systems_experiments.py:146>) evalúan ese contexto construido, no una memoria general de estadísticas aprendidas.

**Concreción.** No: la regla candidata de resumen está fundamentada, pero u(o), componentes, coeficiente, límites de retención y transferencia entre contextos no están cerrados para una aplicación general. [A1, L443](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:443>) los mantiene abiertos. No se confunde esa memoria propuesta con entrenar una función recurrente.

**Cuestión abierta.** Contenido y contrato de una memoria resumida útil, además de su valor frente a la misma memoria plana. El XOR con TTL es una realización acotada, no evidencia de que esos contratos generales estén completos.

<a id="d-21"></a>

### D-21. H frente a mediador plano: ausencia de intervención predictiva distinta

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-21, L317](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:317>).

**Decisión documentada.** [Plan exploratorio QCD, P3, L133–151](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:133>) exige que el plano reciba las mismas señales, historial, caché y presupuesto, y admite igualdad como resultado. [v0.3.0, episodio con memoria, L201–205](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:201>) establece que H y plano con igual función/historia producen igual distribución.

**Python actual.** [ClassicalMediator, L79–86 y L244–253](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/coordination.py:79>) conserva la misma regla de decisión para ambas variantes; cambiar la marca regional no crea otra capacidad predictiva.

**Concreción y alcance.** No requiere corrección. Introducir una diferencia para evitar igualdad contradiría el control equiparado documentado. La igualdad prueba, en esa carga, que no se ha aislado una ventaja predictiva exclusiva de H. No resuelve la utilidad regional general; el [programa E-C/E-D](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:292>) mantiene separadas memoria y organización.

<a id="d-22"></a>

### D-22. Composición de servicios y Tiers frente a búsqueda cuántica o aprendizaje conjunto

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-22, L325](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:325>).

**Restricción documentada.** [Plan QCD, P4, L153–169](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:153>) propone búsqueda de composiciones válidas con control plano de igual presupuesto; declara T1 y su métrica primaria aún abiertos. El [protocolo ejecutable, L36–39 y L59–61](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:36>) fija búsqueda clásica compartida y composición acotada para estudiar organización, mediación y reuso.

**Python actual.** [uniform_cost_search, L163–209](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/composition.py:163>), [CompositeService y compose_tiers, L243–276](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/composition.py:243>) y [execute_mediated, L400 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/composition.py:400>) componen servicios mediante búsqueda y ejecución clásicas. No son búsqueda cuántica ni entrenamiento conjunto de servicios.

**Concreción y alcance.** No requiere corrección para el experimento explícito. La [formalización, «Composición de servicios», L129–135](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:129>) distingue composición unitaria, instrumentos y parámetros compartidos, sin exigir que toda búsqueda del catálogo sea coherente. La utilidad externa T1 sigue abierta [L296–300](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:296>); no queda resuelta por llamar recursivo al empaquetado de programas.

<a id="d-23"></a>

### D-23. Poisson de QCD: geometría organizativa frente a mejora del método numérico

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-23, L333](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:333>).

**Restricción documentada.** El [plan QCD, P5, L171–189](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:171>) define una tarea numérica externa y reserva los componentes cuánticos para otro estudio. El [protocolo ejecutable, L59–64](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:59>) explicita precondicionamiento diagonal y corrección gruesa compartida con el control plano; niega implementar Schwarz o un solver cuántico en esta prueba.

**Python actual.** [poisson_experiments.py, L131 y L227 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/poisson_experiments.py:131>) organiza esas variantes. La ruta diagonal corresponde a Jacobi; la corrección gruesa se contrasta con la misma base plana. [regional_autonomy.py, L422 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/regional_autonomy.py:422>) pertenece a otra línea de solver regional y no es una sustitución automática de este contrato.

**Concreción y alcance.** No requiere corrección por no implementar Schwarz ni cómputo cuántico en P5. Las comparaciones pertinentes conservan método base y precisión; la geometría puede añadir organización y coste sin mejorar el método numérico. La evidencia de una familia no certifica superioridad de la otra ni aceleración cuántica.

<a id="d-24"></a>

### D-24. Predictores y ablaciones P6: etiquetas de ramas e índices no equivalen a los componentes conceptuales

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-24, L341](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:341>).

**Decisión documentada.** [P6, «Mecanismos y controles», L11–32](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:11>) define un predictor de tres ramas internas para puntuar candidatos y controles con BVH. La [plataforma unificada, L57–61, «Geometría y topología», L85–103 y «Modelos», L105–123](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:57>) aclara que cada proveedor recibe un score, que compilar puede conservar la información geométrica y que la variante P6 sin G sigue usando BVH.

**Python actual.** [evaluate_model, L110–161](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/qcd/training.py:110>), [políticas P6, L61 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/p6/policies.py:61>), [simulador P6, L46 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/p6/simulator.py:46>) y [topología compilada, L232 y siguientes](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/topology.py:232>) separan ramas internas, candidatos externos y filtros espaciales.

**Concreción y alcance.** No requiere corrección de ese perfil explícito. Tres ramas no significan tres proveedores ni un registro cuyo tamaño crece con todos los candidatos. «Sin G» no acredita ausencia de todo índice geométrico; «compilado» no acredita ausencia de información espacial. No hay decisión documental que autorice interpretar estas ablaciones como eliminación universal del componente conceptual.


## Trinity Unificado: integración, entorno y oráculos

<a id="d-25"></a>

### D-25. SID en P01/P06/T07: caché pura que no evita trabajo simulado

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-25, L357](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:357>).

**Solución documental única recuperada.** [TU, §9.2, L535–550](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:535>) incluye explícitamente **reuse(result, version)** como acción del entorno: una propuesta debe pasar la autoridad de legalidad antes de modificar el estado. La [puerta de integración SID, §9.5](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:594>) exige reuso con validez de versiones. El mecanismo documentado relevante es, por tanto, reutilización admitida por el dominio, no la mera cuenta de aciertos de una caché auxiliar.

**Python actual.** [SidCache.evaluate, L134–160](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:134>) reutiliza cálculo puro. En [simulate, L165–172](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/execution.py:165>) esa evaluación sigue a la finalización autoritativa del dominio. [EventWorld.admit, rama reuse, L352–371](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:352>) y [commit, L441–444](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:441>) ya disponen de una acción de dominio distinta; [Controller.propose, L63–169](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/policies.py:63>) termina proponiendo dispatch/defer en este recorrido.

**Concreción.** No está cerrado el puente entre un registro reutilizable SID y el certificado histórico aceptable por EventWorld, incluyendo identidad, manifiesto de versión y vigencia cuando no existe todavía la publicación del dominio. La existencia de ambas APIs no define ese contrato. No se presupone que un ValueRef sea un certificado de ejecución simulada.

**Cuestión abierta.** Qué evidencia autoriza la reutilización de dominio a partir del almacén SID y cómo se conserva su procedencia. El diseño de la acción es plausible; los aciertos actuales no demuestran ahorro de despachos ni trabajo simulado. El diagnóstico preexistente r2 D-25 constata precisamente esa separación.

<a id="d-26"></a>

### D-26. El adaptador TU descarta una revisión externa si el valor fuente no cambia

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-26, L367](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:367>).

**Solución documental única.** [SID, §§6–7, L134–176](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:134>) fija manifiestos de revisiones y prohíbe decidir igualdad semántica por valor sin preservar procedencia. El [protocolo SID implementado, L20–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:20>) hace la regla concreta: una actualización fuente crea una revisión nueva incluso con igual número; reuso exige firma exacta y compatibilidad transitiva con las fuentes de la época. Esta es la única solución documental retenida: **conservar la revisión fuente autoritativa y validar reuso por ese manifiesto**.

**Python actual.** [SidCache.epoch, L110–132](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:110>) crea otra referencia solo si cambia el valor; [evaluate, L134–160](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:134>) recibe version pero no lo incorpora al cálculo de identidad. En contraste, [SidStore](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/sid/store.py:1>) implementa revisiones y comprobación de manifiestos; el control [ConventionalCache, L1–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:1>) usa versiones en sus claves.

**Concreción.** Sí respecto a la semántica de revisión y admisibilidad que falta en el adaptador. No hace falta escoger una equivalencia nueva por valor: la regla operativa ya exige procedencia exacta. Los detalles mecánicos de vincular identificadores no autorizan a cambiar esa regla.

**Alcance pendiente de implementación.** Es una resolución documental, no una corrección realizada. [P02, L89–95](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/incremental.py:89>) incrementa valor y versión juntos, por lo que no activa el caso «nueva versión, mismo valor»; ese hecho limita el diagnóstico experimental y no demuestra resultados numéricos erróneos en las campañas ordinarias.

<a id="d-27"></a>

### D-27. En C4/C6, QCD reordena después de CRC

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-27, L377](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:377>).

**Documentación revisada.** [TU, §1.3, L68–80](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:68>) denomina C4 a SID+CRC+QCD, pero no fija una ley de composición de puntuaciones. La [plataforma unificada, L57–61](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:57>) ya advierte que reunir todos los scores puede degenerar el orden CRC. El [análisis editorial de TU, discusión de Controller.propose](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/editorial_audit_20261114/05_Paper_IV_Trinity_Unificado.md:52>) reconoce la composición secuencial y limita su interpretación; es análisis, no aprobación de otra regla.

**Python actual.** [Controller.propose, L101–150](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/policies.py:101>) ordena por CRC y después por score QCD, conservando la posición anterior para desempates. Con scores distintos, CRC no modifica ese segundo orden.

**Concreción.** No se encontró una solución documentada suficientemente definida para que ambos mecanismos aporten una intervención decisoria independiente. La regla actual sí está identificada, pero no hay evidencia de que deba sustituirse por una combinación concreta aprobada. La suma U/D/G de D-13 no es una regla documentada de composición CRC–QCD.

**Cuestiones abiertas.** Qué función conjunta se pretende evaluar, qué intervención corresponde a cada componente y con qué controles se identifica su efecto marginal. La interacción observada solo corresponde a la regla secuencial actual; no resuelve incompatibilidad o sinergia general de CRC y QCD. No se postula aquí otra combinación.

<a id="d-28"></a>

### D-28. El QCD de T07 usa un predictor sintético, no un modelo entrenado del objetivo J

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-28, L387](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:387>).

**Documentación revisada.** [TU, §§5.2–5.3](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:301>) define selección contextual con utilidad propia; [§9.2, L539–548](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:539>) define otro objetivo J para T07. La [verificación TU, L72–76](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:72>) declara que el modelo inicial T07 es una heurística entrenada en contexto sintético y no está validado como predictor de la utilidad integral. [A1, §12, L442–446](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:442>) conserva abiertos rasgos, tarea externa y criterio primario.

**Python actual.** [Controller.propose, L126–150](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/policies.py:126>) convierte valor y holgura temporal en dos entradas y aplica el modelo. [selection.py, generador y entrenamiento](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/selection.py:81>) pertenece a la selección contextual; el entrenamiento no se convierte por ello en optimización del retorno dinámico J.

**Concreción.** No se encontró una solución documental suficientemente fundamentada que especifique el aprendizaje de J bajo permisos, dependencias, fallos y horizonte. La advertencia sobre la heurística no es ese diseño.

**Cuestiones abiertas.** Codificación de estado/acciones, objetivo de entrenamiento, señal disponible sin futuro, asignación de crédito temporal, distribución de datos y evaluación del modelo para J. El [contrato de dos relojes y crédito diferido](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:117>) tampoco resuelve esas elecciones. No se presume que Brier o más entrenamiento sintético cierren la discrepancia.

<a id="d-29"></a>

### D-29. Recursividad de C5/C6: despliegue inicial y cambio conjunto de mecanismos

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-29, L395](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:395>).

**Restricción documentada.** [TU, «Geometría y recursividad», L92–101](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:92>) fija binary-v1, entre tres y cinco niveles para C5/C6, responsabilidades K y capacidad física inalterada; declara el cambio conjunto de geometría y recursividad y la imposibilidad de atribuir sus efectos por separado.

**Python actual.** [simulate, L173–184](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/execution.py:173>) despliega el crecimiento en tick 0; [SphericalResponsibilities, L9–61](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/organization.py:9>) genera la estructura de responsabilidades. [EventWorld.commit, L445–461](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:445>) refina etiquetas sin añadir procesadores.

**Concreción y alcance.** No requiere corrección para ese tratamiento estructural fijo. No es la política general de crecimiento rentable de D-15 ni valida generaciones cuánticas de D-05. La [regla de ablaciones TU, L672–677](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:672>) permite separar factores si pueden conmutarse independientemente; aquí el documento declara que cambian juntos. No se identifica una decisión de volverlos independientes ni se inventa tal diseño.

<a id="d-30"></a>

### D-30. Niveles configurados frente a profundidad realmente atravesada

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-30, L405](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:405>).

**Documentación revisada.** [TU, §1.4 y EST-01 del catálogo](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:82>) pide registrar dimensiones y profundidad; [implementación TU, L92–101](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:92>) habla de niveles certificados sin cerrar una correspondencia explícita entre el parámetro, envolvente contextual, raíz regional, hojas y niveles consultados.

**Python actual.** [SphericalResponsibilities.__init__/mapping, L10–61](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/organization.py:10>) construye descendientes con range(2, levels) y cuenta la raíz regional con profundidad 1. Así, la profundidad máxima regional recorrida es L−1 en esta plantilla, como también registra r2 D-30/V09. Los contadores de responsabilidades no prueban por sí solos cuántos niveles se consultaron.

**Concreción.** No se encontró una decisión que determine si L debe incluir un contexto exterior no atravesado o exigir L niveles de recorrido regional. El desfase verificable no basta para decidir cuál semántica es la correcta.

**Cuestiones abiertas.** Convención de nivel/Tier/profundidad para esta plantilla, qué entidades cuenta el parámetro y qué recorrido representa cada métrica. No se prescribe añadir o quitar un nivel; hacerlo supondría resolver aquí una decisión que no está documentada.

<a id="d-31"></a>

### D-31. B2 no implementa el óptimo global dinámico de T07-S

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-31, L415](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:415>).

**Documentación revisada.** [TU, §9.6, L608–615](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:608>) nombra MILP/CP-SAT para T07-S cuando permita certificar, y [§1.2, L60–66](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:60>) distingue oráculo de calidad de política operativa. La [implementación, L62–67](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:62>) y la [verificación, L72–76](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:72>) reconocen que el óptimo global dinámico no está implementado. El [programa de principales, L35–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:35>) tampoco lo declara cerrado.

**Python actual.** [exact_admission, L11–50](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/optimization.py:11>) enumera empaquetado en un instante con información pública y hasta 12 candidatos; [capability, L12–30](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/registry.py:12>) rechaza B2 para tamaños mayores. No optimiza la trayectoria completa de J.

**Concreción.** La mención de una familia de optimizadores no constituye una formulación dinámica implementable. No se localizó un contrato completo que integre fuentes/versiones, invalidez, recuperación, rutas, reuso y horizonte con certificado de optimalidad global.

**Cuestiones abiertas.** Modelo global certificado, alcance de la información del oráculo frente a una política no anticipativa y definición del referente bajo eventos dinámicos. Los modelos estáticos de otras pruebas no responden automáticamente esas preguntas. Se conserva «requiere investigación» porque falta la formulación esencial, no solo ejecutar un solver conocido.

<a id="d-32"></a>

### D-32. Incluso como referencia local, B2 omite restricciones de admisibilidad

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-32, L423](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:423>).

**Solución documental única recuperada.** [TU, §1.2, L60–66](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:60>) exige **mismas reglas de legalidad para todos los controles**; [§9.2, L535–550](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:535>) exige que la autoridad de dominio verifique permisos, precedencias, capacidades, versiones y rutas. La solución documental pertinente es hacer que la referencia local busque sobre el mismo conjunto de acciones admisibles del dominio.

**Python actual.** [exact_admission, L11–50](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/optimization.py:11>) filtra permitted, recursos y rutas, pero omite conflict y no dispone de toda la semántica de grants. [observe, L248–286](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:248>) expone conflicto con trabajo en ejecución; [admit, L325–411](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:325>) aplica restricciones adicionales. Que commit rechace una propuesta inválida protege la ejecución, pero no vuelve exacta la selección local.

**Concreción.** Parcial. El principio de legalidad y varias restricciones son concretos; falta cerrar el contrato observable que permite al enumerador evaluar todas las restricciones y la compatibilidad de un conjunto de admisiones hipotéticas. No se supone acceso a estado privado ni a un futuro que otros controles no reciben.

**Cuestión abierta.** Interfaz de factibilidad completa para esa referencia local y criterio certificado del conjunto que enumera. No se considera implementable por el mero hecho de que exista un gate. Este problema es distinto del óptimo global de D-31; r2 V04 activa el defecto local, sin demostrar que se active en los T07 ordinarios bloqueados por tamaño.

<a id="d-33"></a>

### D-33. Óptimos estáticos y gates conservadores frente al soporte real de escalas

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-33, L433](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:433>).

**Restricción documentada.** [TU, §1.4, L84–93](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:84>) declara las escalas iniciales como parámetros de piloto y no promesa de soporte. La [implementación TU, tabla de pruebas y L62–67](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:51>) fija un límite de 250000 para el modelo exacto y distingue soporte del resto de controles. El [programa, L29–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:29>) condiciona escalado y nuevos modelos a recursos y evidencia.

**Python actual.** [capability, L12–30](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/registry.py:12>) calcula una cota conservadora size×horizon antes de intentar el MILP, aunque otra fase pueda reducir el horizonte factible. Puede declarar UNSUPPORTED sin agotar todas las formulaciones posibles.

**Concreción y alcance.** No requiere corrección del gate conservador: es una política de presupuesto explícita, no un certificado de imposibilidad matemática. Tampoco garantiza que todo problema rechazado cupiera tras otra formulación. La cobertura resultante delimita comparaciones y gaps; lo no ejecutado no equivale a peor solución ni a coste cero. No se recupera una autorización para ampliar límites.

<a id="d-34"></a>

### D-34. P04-A compilado conoce el conjunto de consultas; las actualizaciones reconstruyen índices

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-34, L441](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:441>).

**Restricción y mecanismo documentados.** [TU, §6, especialmente L375–400](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:375>) plantea regímenes de consulta/actualización y exige coste amortizado. La [implementación, P04-A, L58–59](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:58>) distingue consultas finitas compiladas de puntos nuevos. La [verificación, L78–81](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:78>) declara reconstrucción de índices, sin acreditar mantenimiento incremental de BVH.

**Python actual.** [QuerySnapshot y compile_queries, L44–68](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/spatial.py:44>) materializan respuestas para consultas conocidas; [coverage, L121–213](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/spatial.py:121>) reconstruye los índices ante actualizaciones. Los índices BVH/grid para consultas nuevas son otros recorridos.

**Concreción y alcance.** No requiere corrección para el benchmark acotado que conoce el conjunto compilado y mide reconstrucción. No representa una consulta arbitraria nueva ni una actualización incremental. El [contrato de costes amortizados, §10.3](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:662>) permite evaluar el régimen medido; no ofrece por sí solo un algoritmo incremental aprobado. La clasificación no extrapola resultados del conjunto conocido a un servicio online general.

<a id="d-35"></a>

### D-35. Coste de ruta frente a latencia de comunicación simulada

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-35, L449](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:449>).

**Documentación revisada.** [TU, §9.2, L528–548](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:528>) define costes de comunicación en J; [§9.4, L592](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:592>) contempla latencia de enlace baja/alta. No especifica una conversión de peso de arco a ticks de tránsito, un calendario de entregas ni contención de enlaces.

**Python actual.** [EventWorld.commit, L413–440](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:413>) termina la tarea en now+duration y suma route_cost a comunicación. [simulate, L251–266](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/execution.py:251>) utiliza ese coste en el objetivo. El diagnóstico r2 V10 mantiene el mismo final al variar el peso de ruta, aunque cambia J.

**Concreción.** No existe una solución documental suficientemente cerrada para el comportamiento temporal de red. El coste de comunicación actual sí está definido; reinterpretarlo automáticamente como demora introduciría otro modelo.

**Cuestiones abiertas.** Significado temporal y unidades del peso de enlace, cuándo se inicia/completa una transferencia, cómo afecta disponibilidad/dependencias y si hay ocupación de enlaces. No se propone aquí ninguna dinámica. La ausencia limita conclusiones sobre latencia/makespan, sin invalidar por sí misma el eje de coste simulado declarado.

<a id="d-36"></a>

### D-36. Recuperación: primera tarea afectada y media condicionada

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-36, L459](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:459>).

**Mecanismo documental único recuperado.** [P06, §8.2, L475–507](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:475>) define recuperación hasta un nivel de servicio predefinido y tasa antes de plazo. La [implementación TU, L79–84](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:79>) concreta que debe finalizar trabajo afectado y que las observaciones censuradas se conservan; la media se declara condicional a recuperación observada. Este mecanismo de seguimiento de trabajo afectado con censura es la respuesta documental recuperada.

**Python actual.** [EventWorld.complete, L136–172](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:136>) cierra un evento cuando publica una tarea afectada; [execution.py, L233–246 y L325–371](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/execution.py:233>) agrega esa duración y conserva censura. No exige restaurar todo el conjunto afectado ni la capacidad anterior. r2 V06/V17 confirma el alcance estrecho, no una restauración completa.

**Concreción.** No para la definición general de servicio de P06. La documentación operacional no fija el umbral/conjunto suficiente ni un plazo de recuperación independiente que equipare «finalizar trabajo afectado» con restablecer servicio. Registrar censura y una media condicional no cierra esa semántica.

**Cuestión abierta.** Nivel de servicio y población de eventos recuperables que representan ROB-04 y T_recup. La propuesta es plausible por su vínculo con trabajo afectado, pero no implementable como recuperación general sin esas decisiones. La media actual solo describe recuperaciones observadas bajo su marcador específico.

<a id="d-37"></a>

### D-37. Independencia de validación incompleta: replay del mismo dominio y verificador parcial

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-37, L469](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:469>).

**Solución documental única recuperada.** [TU, §0, L23–29 y §1.2, L60–66](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:23>) establece evaluación externa independiente de políticas; [P02, L247–272](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:247>) exige recomputación independiente por versión y [P04, §6.2](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:363>) exige rutas válidas. El mecanismo respaldado es **validación externa del resultado y de su testigo contra el contrato de la instancia**, separada de la decisión del controlador. El [protocolo SID, L27–33](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:27>) ofrece un antecedente operativo concreto de validador independiente antes de publicar, aunque no sustituye el validador dinámico TU.

**Python actual.** [validate_trace, L480–505](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:480>) reproduce otro EventWorld con la misma semántica; [validate_schedule, L15–65](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/execution.py:15>) añade verificación independiente parcial de intervalos/recursos. [P04-B, L253–269](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/spatial.py:253>) compara coste con Bellman–Ford pero su indicador valid no comprueba todo el camino retornado.

**Concreción.** Parcial. Hay oráculos y condiciones verificables para subproblemas, pero no un contrato completo del validador independiente que reconstruya toda la semántica dinámica de valores, fuentes, grants, incompatibilidades, rutas y certificados sin reutilizar la misma regla cuya corrección evalúa. No se confunde independencia respecto a políticas con independencia respecto al motor.

**Cuestión abierta.** Cobertura semántica e interfaz de ese validador completo. r2 V07 muestra que la conjunción de verificadores rechaza una publicación inventada; V14 demuestra un hueco del testigo de ruta por inyección. No se afirma que toda falsificación pase ni que el router produzca espontáneamente caminos ilegales. La solución documental es plausible, pero la implementación parcial no cierra la independencia exigida.


## Métricas, análisis, versiones y reproducibilidad

<a id="d-38"></a>

### D-38. COR-02 no calcula la tasa de publicaciones válidas definida en el estándar

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-38, L479](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:479>).

**Solución documental única.** El [estándar TU, §2.1, COR-02, L106](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:106>) fija inequívocamente **100×resultados publicados que pasan el validador / resultados publicados**, con denominador explícito. El [catálogo de métricas](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/metrics.json:1>) conserva esa identidad. La [convención de ausencias, L175](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:175>) y la [implementación TU, L174–180](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:174>) impiden inventar cero cuando no hay medida/denominador aplicable.

**Python actual.** [base_metrics, L65–71](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/metrics.py:65>) usa un booleano global correct para emitir 0 o 100, aunque adjunta published como denominador. No recibe el numerador de publicaciones individualmente validadas. r2 V08 verifica esa diferencia de interfaz y fórmula.

**Concreción.** Sí para la definición de la métrica: unidad, numerador y denominador ya están establecidos. El significado de «pasa el validador» remite al contrato aplicable; no permite inferir el numerador desde una corrección global. La independencia o completitud del validador sigue siendo D-37 y no queda resuelta por esta fórmula.

**Alcance pendiente de implementación.** Se ha localizado una desviación directa respecto de un estándar concreto, sin corregirla. Cuando todas las publicaciones son válidas, ambas fórmulas dan 100; no se deduce que esos valores históricos concretos sean falsos. La diferencia afecta sensibilidad y significado general del indicador.

<a id="d-39"></a>

### D-39. Catálogo de 41 códigos frente a cobertura efectiva de métricas

**Clasificación: Solución plausible.**

**Referencia del diagnóstico:** [r2, D-39, L489](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:489>).

**Solución documental única recuperada.** [TU, catálogo y aplicabilidad mínima, L97–175](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:97>) y [registro por ejecución, §11](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:695>) postulan un registro de métricas **por operación/fase comparable, con unidad, denominador, método y aplicabilidad explícitos**. La [implementación, L174–196](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:174>) mantiene 41 códigos y ausencias justificadas; no equipara tener una fila a haberla medido.

**Python actual.** [Metrics.finish y base_metrics, L39–101](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/metrics.py:39>) rellenan ausencias y, cuando existe policy, publican su p95; no publican por ello todas las medianas/p99 de cada operación. [P02, L119–176](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/incremental.py:119>) expresa CAL-04 como conjuntos coincidentes/no coincidentes; [P03, L214–260](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/selection.py:214>) distingue regret acumulado y primario medio. La representación UNAVAILABLE es conforme, la cobertura de magnitudes es parcial.

**Concreción.** Parcial: algunas definiciones son exactas —como COR-02 o los percentiles de observaciones individuales—, pero el registro completo por dominio no cierra todas las poblaciones, fuentes de error por operación, denominadores y condiciones de aplicabilidad necesarias para 41 medidas efectivas. No se puede convertir automáticamente cada fila ausente en un valor.

**Cuestión abierta.** Especificación operacional de las medidas todavía no instrumentadas para cada dominio. Esta clase no rebaja la precisión de los contratos ya cerrados; evita declarar implementable todo el catálogo a partir de ellos. No se propone un nuevo esquema ni otra métrica.

<a id="d-40"></a>

### D-40. «Tiempo total» y costes QCD/escalar dependen del ámbito medido

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-40, L497](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:497>).

**Decisión documentada.** [REN-01/REC, L109–117](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:109>) y [§10.3, L662–670](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:662>) exigen distinguir costes de política, simulador/oráculo y preparación. La [implementación TU, L145–160](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:145>) declara worker, supervisor, fases, muestreo de recursos y alcance del replay; [métricas y análisis, L174–196](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:174>) conserva esos ámbitos.

**Python actual.** [base_metrics, L65–101](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/metrics.py:65>) define REN-01 como tiempo del worker excluyendo el oráculo temporizado aparte; [selection.py, L148–208](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/selection.py:148>) ejecuta comprobación común de paridad antes de las decisiones. [supervisor.py](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/supervisor.py:13>) mide el proceso desde otro ámbito. Las latencias inclusivas y las fases exclusivas de [Metrics](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/metrics.py:22>) no son sumandos intercambiables.

**Concreción y alcance.** No requiere corrección por mantener esos ámbitos distintos y declarados. Inferencia aislada, worker y supervisor responden preguntas diferentes; la paridad común no desaparece de REN-01 porque no figure en policy_s. La limitación es interpretativa: una razón de tiempos totales no identifica coste puro de inferencia, y RSS/CPU muestreados no son máximos continuos exactos. No se documenta una única cifra que deba sustituir a todas.

<a id="d-41"></a>

### D-41. P02: `update_s` incluye la evaluación inicial

**Clasificación: Resuelta documentalmente.**

**Referencia del diagnóstico:** [r2, D-41, L505](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:505>).

**Solución documental única.** [P02, §4.2, L247–263](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:247>) distingue la evaluación sobre X inicial de la secuencia U=(u₁,…,u_T); [§4.4, L280–289](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:280>) fija tiempo real de actualización válida y evaluaciones por episodio. [REN-01, L109](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:109>) exige separar setup/actualización, y [§10.3, L662–670](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:662>) distingue construcción y modificaciones. La solución ya documentada es **contabilizar separadamente la evaluación inicial y las actualizaciones de U**, manteniendo el coste completo visible.

**Python actual.** [evaluate, L83–119](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/incremental.py:83>) envuelve también index=0 en la fase update; [L169–181](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/incremental.py:169>) devuelve su suma y evaluaciones acumuladas como primarios. No es un coste exclusivo de cambios ni una latencia media por actualización.

**Concreción.** Sí para resolver esta mezcla de poblaciones: el episodio inicial y los episodios de U son identificables sin escoger un modelo nuevo. El contrato permite distinguir sus costes y conservar el total. Esta conclusión no inventa una media ni prescribe otra normalización estadística; una futura elección de estimador primario distinto tendría que identificarse expresamente.

**Alcance pendiente de implementación.** El agregado actual puede compararse como coste conjunto bajo igual secuencia, pero no sustituye a la separación requerida. La resolución documental no modifica ni recalcula los resultados históricos.

<a id="d-42"></a>

### D-42. Calidad condicionada a celdas completas frente a éxito sobre todos los intentos

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-42, L513](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:513>).

**Decisión documentada.** [TU, §10.2, L655–660](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:655>) exige publicar factibilidad/éxito y calidad condicionada, sin excluir silenciosamente los fallos. El [programa de principales, L41–45](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:41>) mantiene todos los estados/cobertura y exige homogeneidad para inferencia y escalado.

**Python actual.** [aggregate, L94–195](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/analysis.py:94>) conserva intentos y estados, y solo incorpora unidades con repeticiones completas, corrección y hash lógico consistente; [analyze, L358–389](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/analysis.py:358>) añade success_rate_attempted. Ese denominador cuenta instancias intentadas y el numerador celdas completas con éxito, no repeticiones individuales exitosas.

**Concreción y alcance.** No requiere corrección por calcular calidad condicionada y conservar la cobertura: ambas son partes del diseño. No se ha documentado equivalencia entre ese estimando, una tasa bruta por repetición y rendimiento incondicional. Su interpretación exige el denominador real; una media de unidades completas no representa automáticamente todos los intentos. No se atribuye un sesgo cuantificado a las campañas sin reanalizarlas ni se prescribe otro tratamiento de fallos.

<a id="d-43"></a>

### D-43. Cambios entre cortes: modelo, generador, cuota e instrumentación

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-43, L521](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:521>).

**Decisión documentada.** [TU, §10.5, L679–691](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:679>) exige congelar generador, fuentes, restricciones, semillas, versiones y controles. El [programa, L25–37](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:25>) delimita familias y nuevos pilotos. Las [revisiones de pilotos, L61–75](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Pilotos_20261113_v002.md:61>) y la [nota del compilador, L198–206](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:198>) registran cambios y preservación de cortes previos.

**Python actual.** [selection.py, L15–28 y L81–101](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/selection.py:15>), [cuotas de SidCache, L40–104](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/cache.py:40>) y el compilador actual corresponden al corte presente. El [anexo de diferencias Python](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/auditoria_python_20261115/Anexo_C_Diferencias_Python.md:1>) identifica cambios entre snapshots; el cotejo de 230 huellas de esta etapa no elimina esas diferencias históricas.

**Concreción y alcance.** No requiere corrección por existir revisiones deliberadas. El mecanismo documentado es congelación y procedencia por corte, no homogeneizar retrospectivamente los resultados. No está justificado mezclar near_ties, regret, cuotas o instrumentación de cortes distintos solo porque compartan etiqueta TU-0.1/main. Tampoco toda diferencia de versión constituye por sí sola una infracción del diseño.

<a id="d-44"></a>

### D-44. Cierre técnico y conformidad frente a confirmación científica

**Clasificación: No requiere corrección.**

**Referencia del diagnóstico:** [r2, D-44, L531](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:531>).

**Decisión documentada.** [TU, premisas y criterios de campaña](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:13>) separa corrección de utilidad; [§10.2, L659–660](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:659>) admite éxito menor a 100% sin violaciones. El [programa, L41–45](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:41>) distingue estados de cierre, bloqueo y reporte. [QCD ejecutable, L66–69](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:66>) declara que éxito técnico no exige ventaja experimental, y [formalización v0.3.0, L312–328](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>) conserva revisión humana y aprobación separadas de conformidad técnica.

**Python actual.** [gates.py](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/gates.py:31>), [campaign.py](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/campaign.py:1>) y [analysis.py, unidades y éxito](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/analysis.py:94>) mantienen estados operativos y resultados de objetivo diferenciados. r2 D-44/V16 documenta una muestra T07 con correct verdadero y success falso; aquí no se reejecuta ni se vuelve a certificar esa campaña.

**Concreción y alcance.** No requiere corrección por conservar ambos ejes. CLOSED, COMPLETED_VALID, replay aprobado o conformidad no significan hipótesis confirmada ni superioridad. Tampoco un objetivo incompleto implica automáticamente una violación de legalidad. Esta es una distinción explícita del diseño, no un mecanismo científico pendiente de completar mediante etiquetas.

<a id="d-45"></a>

### D-45. Una traza con checkpoint cambia de verificabilidad después de serializarse a JSON

**Clasificación: Requiere investigación.**

**Referencia del diagnóstico:** [r2, D-45, L541](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/output/contraste_diseno_20261115/Contraste_Diseno_Implementacion_Trinity.md:541>).

**Documentación revisada y límite normativo.** [TU, §§10.2 y 11](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:655>) exige trazabilidad/replay; la [implementación, L158–161](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:158>) concreta reejecución de la primera repetición medida por condición, o cobertura ampliada. No establece que validate_trace deba admitir directamente cualquier representación JSON de la traza nativa.

**Python actual.** [invalidate, L174–185](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:174>) compara directamente el manifiesto; [reset, L467–477](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:467>) conserva la forma de los registros restaurados. [validate_trace, L480–505](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/domain.py:480>) reconstruye algunas tuplas del payload, pero no define una decodificación completa de registros checkpoint. Las verificaciones preexistentes r2 V13/V16 muestran la diferencia nativo/JSON. [campaign.replay, L536–588](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/src/trinity/platform/tu/campaign.py:536>) sigue otro recorrido: reejecuta el worker congelado y compara logical_hash.

**Concreción.** No se encontró una solución documental concreta para la frontera JSON de esa API. El replay CLI documentado no constituye una solución a la aceptación directa de la traza archivada; tampoco su éxito refuta la diferencia reproducida. Los contratos de serialización de otros componentes no se trasladan automáticamente a EventWorld.

**Cuestiones abiertas.** Si esa API debe consumir trazas archivadas, cuál es su esquema de entrada y representación semántica canónica, qué tipos reconstruye y qué compatibilidad promete. El estatus normativo indeterminado impide clasificarla como «no requiere corrección»: no hay evidencia suficiente de que sea una restricción aceptada. No se inventa aquí un decodificador ni se atribuye un fallo al checkpoint original o al replay CLI.

## Síntesis por impacto sobre fidelidad y validez experimental

La prioridad siguiente evalúa el alcance de las conclusiones posibles; no es un plan de implementación ni introduce soluciones.

1. **Semántica de evidencia y métricas.** D-26 y D-38 tienen reglas documentales concretas, pero el adaptador/métrica actual no expresa plenamente esas reglas. D-37 deja incompleta la independencia semántica de validación; D-36 deja sin cerrar el servicio cuya recuperación se pretende medir. D-45 afecta portabilidad de la verificación de checkpoint, con contrato de API aún indeterminado. Estas diferencias comprometen qué significa «vigente», «válido» o «recuperado», con las condiciones de activación y límites descritos en sus secciones.
2. **Atribución de integración y utilidad.** D-25 no convierte aciertos de cálculo puro en ahorro de trabajo simulado; D-27 no tiene una composición aprobada que preserve intervención independiente de ambos rankings; D-28 carece de un diseño completo para aprender J. D-31/D-32 limitan el referente de optimalidad. D-15 permanece abierto en el estimador de rentabilidad. Las restricciones deliberadas D-16, D-21, D-22, D-23, D-24 y D-29 impiden atribuir efectos generales a geometría, coherencia, organización o recursividad a partir del nombre de una variante.
3. **Medición, cobertura y comparabilidad.** D-41 ya tiene una separación documental suficiente; D-39 aún no cierra la cobertura operacional completa. D-30 y D-35 necesitan decisiones sobre significado de profundidad y tiempo de comunicación. D-33, D-34, D-40 y D-42–D-44 son restricciones o distinciones documentadas: respetarlas conserva el alcance local de las comparaciones; ignorarlas cambia el estimando, población o versión sobre la que se concluye.
4. **Ampliaciones del diseño.** D-04, D-05, D-09, D-13, D-18 y D-20 tienen propuestas identificables y fundamentadas, pero no contratos generales completos/adoptados. D-01–D-03 están cerradas operativamente mediante errata. Las restricciones de tipos, estados, ciclos y controles de D-06–D-08 y D-10–D-12 no prueban por sí mismas un error del perfil implementado. El estado «plausible» no certifica utilidad y el estado «sin corrección» no acredita capacidades excluidas.

## Balance cuantitativo final

| Clasificación | Cantidad | Discrepancias |
|---|---:|---|
| Resuelta documentalmente | **6** | D-01, D-02, D-03, D-26, D-38, D-41 |
| Solución plausible | **11** | D-04, D-05, D-09, D-13, D-18, D-20, D-25, D-32, D-36, D-37, D-39 |
| Requiere investigación | **7** | D-15, D-27, D-28, D-30, D-31, D-35, D-45 |
| No requiere corrección | **21** | D-06, D-07, D-08, D-10, D-11, D-12, D-14, D-16, D-17, D-19, D-21, D-22, D-23, D-24, D-29, D-33, D-34, D-40, D-42, D-43, D-44 |
| **Total** | **45** | Cada identificador aparece en una sola categoría. |

Las seis resoluciones son de contrato documental; D-01–D-03 ya coinciden con el prototipo y D-26/D-38/D-41 conservan diferencias de implementación descritas. Las 11 propuestas plausibles y los siete casos de investigación no se consideran listos para implementación sin cerrar lo señalado. Los 21 casos sin corrección conservan las restricciones de perfil detalladas en cada sección. Estas cantidades clasifican las discrepancias evaluadas, no cuentan funcionalidades completas, hipótesis confirmadas ni cambios aprobados.

