# Paper II — SID/CRC: estado, planificación y recuperación

Ficha de planificación. Contribuciones S01–S06 y evidencia [E08–E10, TU01/TU02/TU05/TU06](09_Indice_De_Evidencias.md).

## A. Identidad científica

**Título provisional:** *Versioned Incremental State and Relevance-Based Scheduling: Correctness Contracts, Recovery, and Measured Overheads*.

**Área:** sistemas incrementales, semántica de estado y planificación de DAG.

**Pregunta:** ¿qué garantías funcionales ofrece separar estado versionado, autoridad de publicación y política de prioridad, y qué trabajo/coste introduce esa separación frente a mecanismos convencionales equivalentes?

**Problema formal:** dado un DAG de operadores puros, fuentes versionadas, demanda, autoridad y época, producir salidas validadas sin mezclar revisiones ni publicar intentos obsoletos; reutilizar resultados únicamente cuando se conserva su firma y procedencia. Un planificador ordena candidatos elegibles bajo cuotas, sin adquirir autoridad por su puntuación.

**Hipótesis de trabajo:** la reutilización preserva corrección; CRC puede mejorar objetivos específicos, pero sus costes y su orden pueden anular o invertir el ahorro. La recuperación simulada no implica reinicio durable de procesos reales.

**Contribución central candidata:** diseño verificable de estado incremental y publicación regional con una evaluación que separa ahorro de trabajo, garantías y coste de planificación.

**Contribuciones secundarias:** (1) firmas completas y procedencia transitiva que impiden reutilizar por mera igualdad numérica; (2) publicación de lotes validada y deduplicación semántica; (3) campo conservativo y control de afinidad compilada; (4) contabilidad separada de recuperación lógica y tiempo real; (5) resultados negativos que delimitan el beneficio de CRC y la incrementalidad.

**Alcance:** sesiones locales, DAG y extensiones declaradas, simulación discreta TU, cargas y perturbaciones observadas. **Exclusiones:** consistencia distribuida, persistencia ACID, tolerancia bizantina, interrupción forzada de kernels, estimador CRC universal, complejidad o garantías óptimas de planificación.

## B. Formalización y contraste con implementación

| Elemento | Evidencia | Estado |
|---|---|---|
| Identidad variable/mundo/tarea, ValueRef y época | [Protocolo SID](../../docs/Trinity_Protocolo_SID_v0_1.md), líneas 18–67 | Definiciones y contratos completos para el perfil. Una nueva revisión fuente invalida procedencia aunque conserve el número. |
| Firma de reutilización | Protocolo SID, líneas 27–37; [almacén](../../src/trinity/sid/store.py) | Incluye plan, revisión de operador, parámetros, entradas y contratos; hash localiza candidatos y firma completa decide. Implementación y pruebas, no demostración mecanizada de consistencia. |
| Publicación atómica local | `SidStore._publish_batch`, líneas 231–342 | Revalida autoridad, lecturas, intento, plazo, tipos y operador antes de commit sin await. Atomicidad en el modelo local; no transacción durable ni garantía frente a fallos del proceso. |
| Campo CRC | [SID+CRC](../../docs/Trinity_SID_CRC_v0_2.md), «Campo y señales»; [Investigación §5](../../docs/Trinity_Investigacion_Estructura_Optima_v0_1.md) | $m=Ks$, $K\ge0$, $\sum_iK_{ij}=1$ implica conservación: **demostrada matemáticamente** por intercambio de sumas. Requiere no contar dos veces el trabajo lógico. |
| Contexto compilado | Investigación §5.3; [CRCPlanner.rank](../../src/trinity/crc/policy.py), líneas 17–80 | El contexto total es $Gs$, con $G=K^TK$. El contexto ajeno implementado es $(G-\operatorname{diag}(\operatorname{diag}G))s$, equivalente a restar la contribución propia en la suma regional. Identidad completa con K fijo; técnica algebraica conocida. |
| Prioridad y equidad | SID+CRC, «Uso y propiedad» y «Campo» | Relevancia/contexto dividido por coste; cada octavo despacho atiende al más antiguo admisible. La garantía presupone elegibilidad persistente y duraciones finitas. Falta teorema general de progreso bajo cambios/cancelaciones. |
| Adaptación | SID+CRC, «Adaptación» | Dos checkpoints positivos y rollback implementados. Estimador validado es precondición; fixture sintético no acredita rentabilidad aprendida. |
| Recurrencias, guardas y grupos Jacobi | SID+CRC, «Ejecución numérica» | Extensiones explícitas posteriores a SID v0.1. No leer la lista de «no implementado» del protocolo inicial como estado final de v0.2. |

El grafo local conecta `SidEngine._accept`, `SidCache.evaluate` y tests de validez con `publish_batch`. Se inspeccionó el cuerpo, no solo nombres de símbolos. El almacén y las políticas revisadas coinciden con el snapshot T07 examinado; los resultados históricos se atribuyen a sus propios archivos de fuentes.

## C. Evidencia experimental y límites

| Pregunta → experimento | Baseline, muestra y estado | Resultado | Interpretación permitida |
|---|---|---|---|
| ¿Se respetan épocas y autoridad? → canónico SID | 25 comprobaciones semánticas; programa aceptado; tests y casos adversos | Cero comprobaciones fallidas; rechazo de mezcla de revisiones, duplicados conflictivos y resultados tardíos | **Verificada funcionalmente**, no prueba formal de toda ejecución ni benchmark de ventaja. |
| ¿Cuánto cuesta SID? → malla SID | 10800 medidas, 16/64/256 operadores, cuatro DAG, cinco porcentajes, dos localidades, tres modelos; 30/celda | Ejemplo 16/chain/0%/local: medianas full 0.090683 s, incremental 0.083834 s, SID 0.227877 s | Hay sobrecoste. El incremental histórico usa SidStore y firmas iguales: buen control de transporte/organización, distinto del dirty-bit TU. Percentiles son dispersión, no IC. |
| ¿CRC es mejor política? → malla CRC | 2700 medidas; full/SID/FIFO/adaptive/CRC/graph, DAG y PDE; 30/celda; cierre aceptado | Ejemplo DAG fork16/cap1: SID 0.039923 s, CRC 0.071601 s, graph 0.080226 s | No ventaja establecida; `advantage_observed=null`. Las reglas exigen dos sesiones para recomendar una política; no se cumple por contar 30 repeticiones como sesiones. |
| ¿SID mejora calendarios? → TU-P01 | 30 instancias ×3 medidas por cada una de tres familias, 32 tareas; seis controles, todos válidos | Critical=SID: 125.1/94.933/120.07 ticks; SID+CRC: 129.7/101.43/125.7 | CRC empeora las medias frente a critical/SID. MILP certifica óptimos pequeños; no extrapolar a 1000 tareas. |
| ¿Reduce recomputación? → TU-P02 | 1000 nodos enteros, layered, 20 actualizaciones; 30 instancias ×3; full, dirty, memo, SID, SID+CRC, sin reúso | Full 21000 evaluaciones; dirty=memo=SID=SID+CRC 20373.3333. Reducción 2.9841%; SID wall 18.547 s vs full 0.62391 s | Ahorro incremental compartido, sin beneficio exclusivo de SID. Tiempo completo SID/full 29.728 como razón descriptiva de medias. |
| ¿Hay mejora bajo plazos? → TU-P05 | Ocho solicitudes, low; 30 instancias ×3; FIFO/EDF/weighted/SID+CRC/MILP | Utilidad convencional y SID+CRC 40.765; MILP 40.766 | Carga poco discriminante. No afirmar superioridad ni coordinación estratégica multiagente. |
| ¿La recuperación conserva trabajo? → TU-P06 | 100 tareas, mild; 30 instancias emparejadas limpias/perturbadas ×3; seis controles | Trabajo perdido restart 195; incremental=SID 78.8; SID+CRC 77.5667. Recuperación restart 85.5333 vs SID+CRC 18.1 ticks | Ventaja lógica frente a reinicio completo, ampliamente reproducida por incremental convencional. La diferencia CRC adicional necesita su contraste propio. |
| ¿Ese ahorro reduce segundos? → TU-P06 | Mismas instancias | Wall SID+CRC 2.1829 s vs incremental 2.1555 s | No hay reducción proporcional de tiempo real. Unidades de trabajo/ticks no son CPU. |
| ¿La adaptación CRC predice ganancia? → fixture + PDE nativa | Fixture de admisión sintético; PDE independiente de predictor CRC | Gate/rollback correctos; selectiva localizada más lenta | No demuestra que un estimador de ahorro sea útil. Separar pruebas de admisión y decisiones de residuos. |

**Incertidumbre verificable TU:**

| Contraste (variante − baseline) | Estimación | IC 95% pareado por instancia | Holm del programa |
|---|---:|---|---:|
| P02 SID − full, evaluaciones | −626.6667 | [−674.2667, −582.7992] | 0.0179982 |
| P02 SID − full, update_s | +17.65737 s | [17.46888, 17.88239] | 0.0179982 |
| P06 SID+CRC − restart, wasted_work | −117.4333 | [−145.7667, −87.0333] | 0.0059994 |
| P06 SID+CRC − restart, recovery_ticks | −67.4333 | [−77.1167, −58.2833] | 0.0059994 |

Fuente: [contrastes conservados del programa](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/program-comparisons.json). IC percentiles de 10000 remuestreos de instancias, no de actualizaciones. El cierre por alcance fue exploratorio; un p ajustado no lo convierte en confirmación.

P02 cambió 4.8% de fuentes, afectando transitivamente 84.8–100% de nodos; el ahorro pequeño tiene un mecanismo observable. En P06 se retiró realmente 1/4 de procesadores (25%, solicitado 15%) y cambió 1/25 de fuentes (4%, solicitado 5%). El anexo cuenta 54 recuperaciones para restart y 52 para SID+CRC, cero censuradas, usando la primera repetición; son eventos anidados y no pares de eventos idénticos. Los IC se calculan sobre resúmenes de instancia. No atribuir todo el efecto a SID ni ignorar estos denominadores.

## D. Antecedentes y originalidad

Consultar B05/B06 (self-adjusting computation), B07 (checkpointing), B16 (contratos) y B17 (benchmarking) en [07](07_Estado_Del_Arte_Pendiente.md). Versiones, caché, dirty bits, DAG y conservación matricial son conocidos. La novedad candidata reside en la combinación exacta de autoridad regional, procedencia y validación, y en medir su coste. No se ha confirmado originalidad de una nueva semántica incremental ni una política de planificación óptima.

La equivalencia CRC/afinidad compilada es un límite útil: si señales, K y costes coinciden, el aporte no puede atribuirse a información geométrica ausente del control. No obstante, esa identidad no garantiza igualdad de tiempo o memoria.

## E. Dictamen y preparación

**Dictamen: Redacción viable con reservas.** Hay una contribución defendible de contratos implementados y costes documentados, además de recuperación simulada favorable frente a reinicio. Debe titularse y argumentarse alrededor de esa delimitación, no de aceleración universal.

**Fortalezas:** casos adversos, huellas completas, autoridad separada de prioridad, baselines incrementales y resultados negativos. **Debilidades:** falta una prueba global de consistencia, los controles convencionales explican gran parte del ahorro, sobrecoste alto en operaciones pequeñas, recuperación sin almacenamiento durable y pocas condiciones TU.

**Revisión probable:** «¿qué garantía añade frente a Acar?», «¿por qué no usar dirty-bit?», «¿se compara contra un reinicio demasiado débil?», «¿es CRC realmente responsable del efecto?». Responder con la tabla de mecanismos y con incrementales convencionales en el cuerpo principal.

**Cuerpo:** estado/autoridad, reutilización correcta, P02 negativo, P06 con baseline incremental, P01 negativo. **Suplemento:** mallas canónicas completas, fixtures, extensiones Jacobi/guardas, logs y PDE de adaptación. El resultado de interacción T07 pertenece a IV; II lo referencia sin duplicarlo.

**Acciones previas:** reconciliar contratos por versión; formular claramente qué se verifica y qué no se demuestra; extraer de los datos existentes contrastes SID/dirty y SID+CRC/incremental en vez de limitarse a full/restart; caracterizar costes por tamaño/grano ya medido; completar comparación de semánticas con literatura. Una prueba formal nueva o una campaña durable son necesarias solo para ampliar esas afirmaciones, no para redactar el estudio funcional acotado.

**Excluir:** «exactly-once distribuido», «ACID», «óptimo», «aprendizaje CRC demostrado», «reducción de CPU igual a reducción de ticks», «SID supera a toda incrementalidad».
