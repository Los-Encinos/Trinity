# Trinity P6 — Protocolo experimental de integración arquitectónica

**Versión:** 0.1.0 (propuesta para revisión, no ejecutada)  
**Fecha:** 11 de noviembre de 2026  
**Estado:** Diseño experimental; hipótesis y umbrales propuestos, sujetos a congelación antes de las corridas confirmatorias  
**Continuidad:** Trinity QCD v0.3.0; campaña `qcd_full_20261111`, protocolo anterior 0.2.0  
**Tipo:** Simulación clásica, evaluación de sistemas y análisis de ablaciones. **No** es una prueba de ventaja cuántica ni de ejecución sobre hardware cuántico.

> **Principio rector.** P6 no presupone que Trinity sea superior. Busca identificar si la integración de sus componentes produce una ventaja *causalmente atribuible* y reproducible en problemas donde contexto, espacio, composición, coordinación y autorizaciones importan conjuntamente. Un empate o una desventaja también son resultados válidos.

---

## 1. Antecedentes y motivación

P1–P5 evaluaron por separado mecanismos de aprendizaje, ejecución, coordinación, composición y solución numérica. La campaña anterior informa conformidad aprobada, 1 125 trabajos completados y 5 975 filas de resultados sin salidas científicamente inválidas. En aprendizaje contextual y XOR se observaron resultados favorables frente a determinados controles; emuladores planos o escalares alcanzaron igual calidad en las comparaciones pertinentes. P3 y P4 no detectaron una mejora de calidad de H frente a controles emparejados. P5 no evidenció una mejora computacional sistemática atribuible a H.

Información adicional aportada para esta formulación, **pendiente de verificar contra los archivos de ejecución**: P4 `geometry_no_h` frente a `flat_cache` igualó calidad en 200 trabajos y registró cociente mediano de tiempo de 1.004; P5 `geometry_diag` frente a `flat_diag` igualó calidad en 12 casos, con cociente mediano de 0.983. Tales empates no equivalen a demostrar igualdad universal, y **no** establecen una ventaja de la forma esférica frente a otras formas geométricas.

Estos antecedentes motivan una prueba integrada, evitando atribuir ventajas de aprendizaje a la geometría, ventajas de memoria a H o ventajas de autorización a mecanismos que los controles no poseen.

### 1.1. Alcance de P6

Se evalúa un sistema modular autónomo **simulado** que debe cumplir objetivos mediante operaciones de sensores, actuadores y servicios, respetando restricciones espaciales, funcionales, temporales y de autorización. El simulador es determinista condicionando las semillas; los módulos ejecutan operaciones simbólicas o simuladas, no controlan un robot físico.

Se distinguen dos dimensiones geométricas:

- **Geometría estructural:** centros, radios, marcos, contención, alcance, compatibilidad y rutas válidas.
- **Geometría informacional:** campos direccionales de relevancia y operadores que los transforman. Su participación real deberá trazarse; **no se asumirá** que el componente actual QCD ya implementa todas las intersecciones geométrico-cuánticas propuestas.

Los *tiers* y la coordinación H son mecanismos organizativos; no se tratarán como prueba directa de la esfericidad.

### 1.2. Fuera de alcance

Aceleración cuántica, hardware cuántico, síntesis de puertas físicas, superioridad matemática universal de las esferas, aplicaciones robóticas seguras en mundo real, nuevas propiedades no implementadas del operador de intersección, y costes de red física. Esas líneas requieren protocolos propios.

---

## 2. Problema de investigación

Los sistemas modulares dinámicos deben seleccionar y componer operaciones de múltiples componentes, bajo cambios de contexto, posiciones, versiones, disponibilidad y permisos. Es posible resolver estos requisitos con arquitecturas convencionales. No está demostrado si integrar la representación geométrica, relevancia contextual, contratos y coordinación de Trinity aporta un beneficio adicional que compense su complejidad.

**Pregunta principal:**

> ¿En qué clases de tareas dinámicas sujetas a restricciones espaciales, funcionales y de autorización la arquitectura integrada de Trinity mejora el éxito, la adaptación, el coste o la robustez frente a un sistema modular clásico con idénticos recursos, información, capacidades operativas y garantías de autorización?

**Preguntas secundarias:**

1. ¿Qué porción de cualquier diferencia se explica por QCD frente a una política contextual convencional?
2. ¿Qué porción se debe a la representación geométrica esférica frente a un índice espacial convencional y a relaciones explícitas equivalentes?
3. ¿Qué aporta H sobre una mediación plana con los mismos permisos, memoria, TTL y datos?
4. ¿Se observan *interacciones* entre mecanismos que no aparecen en sus contribuciones individuales?
5. ¿En qué condiciones desaparecen las ventajas, se invierten o el coste de mantenimiento domina?

---

## 3. Formulación formal mínima

Sea un episodio de horizonte finito $T$ con entorno

$$
\mathcal E=(\mathcal M,\mathcal X,\mathcal A,\mathcal C,\mathcal G,\mathcal O,\mathcal D,T).
$$

- $\mathcal M$: módulos disponibles y sus capacidades.
- $\mathcal X$: estados del entorno y contextos variables.
- $\mathcal A$: operaciones y secuencias de operaciones posibles.
- $\mathcal C$: contratos tipados, autorizaciones, versiones y políticas temporales.
- $\mathcal G$: configuración espacial (centros, radios, marcos, alcances, contención y movimientos).
- $\mathcal O$: observaciones accesibles por módulo según su autorización.
- $\mathcal D$: dinámica, perturbaciones y distribución de tareas.
- $T$: número máximo de pasos por episodio.

En cada paso $t$, una arquitectura $\pi$ recibe solo el historial observable y autorizado $h_t$, propone una operación o composición $a_t=\pi(h_t)$ y recibe su resultado. Una verificación de admisibilidad común establece

$$
\operatorname{admisible}(a_t,x_t,\mathcal C_t,\mathcal G_t)\in\{0,1\}.
$$

**Invariante de seguridad:** ninguna variante puede ejecutar una operación con `admisible = 0`. Se registran por separado operaciones *propuestas*, *rechazadas* y *ejecutadas*; una propuesta ilegal rechazada no se confunde con una ejecución ilegal.

Para una tarea $e$ y variante $v$, definimos resultados

$$
Y(v,e)=(S,V_{\rm exec},V_{\rm prop},L,W,M,U,R),
$$

con éxito válido $S\in\{0,1\}$, violaciones ejecutadas y propuestas, latencia de decisión/adaptación $L$, trabajo computacional $W$, memoria pico $M$, coste de actualización $U$ y capacidad de recuperación $R$.

No se combinarán estas métricas en una única puntuación que permita compensar infracciones de seguridad con mayor velocidad.

---

## 4. Hipótesis y estimandos

### 4.1. Hipótesis principal

**H0-P6:** Trinity completo no presenta mejora prácticamente relevante en la probabilidad de completar tareas de forma válida frente al mejor control modular clásico elegible, en la distribución confirmatoria predefinida.

**H1-P6:** Trinity completo aumenta esa probabilidad por al menos el umbral de relevancia práctica preestablecido, sin deterioros inadmisibles en autorización ni costes operativos.

Sea $S_{v,e}$ éxito válido del episodio. El estimando principal es la diferencia de medias emparejada:

$$
\Delta_S=\mathbb E_{e\sim\mathcal D_{\rm test}}[S_{\rm Trinity,e}-S_{\rm control,e}].
$$

**Umbral propuesto de relevancia:** $\delta_S=0.05$ (5 puntos porcentuales absolutos). Este valor es **una decisión de diseño, no una cifra extraída de P1–P5**, y debe aprobarse antes de la fase confirmatoria. Distinguir: (i) observar $\Delta_S>0.05$, (ii) obtener evidencia estadística de $\Delta_S>0$, y (iii) demostrar con incertidumbre controlada que $\Delta_S>0.05$. No son afirmaciones equivalentes.

### 4.2. Hipótesis secundarias

- **HG (geometría):** usar las relaciones espaciales esféricas implementadas mejora selección, trabajo o mantenimiento frente a una representación espacial convencional con igual información; la hipótesis sobre la *esfericidad como forma* requiere controles alternativos explícitos.
- **HQ (relevancia):** el mecanismo de relevancia de QCD mejora selección contextual respecto a políticas clásicas capaces de usar exactamente las mismas variables, bajo presupuesto comparable.
- **HH (coordinación):** la mediación H ofrece alguna mejora respecto a mediación plana equiparada en memoria, TTL, permisos e información.
- **HI (interacción):** la mejora conjunta supera la suma de efectos individuales de componentes dentro de un diseño factorial comparable; debe estimarse como término de interacción, no por impresión visual.

La nula de una hipótesis secundaria no se interpretará como equivalencia sin margen y prueba de equivalencia específicos.

---

## 5. Banco de tareas: simulación modular P6-Bench

### 5.1. Entorno base

Un agente virtual dispone de módulos de percepción, localización, planificación, manipulación, transporte, autorización y recuperación. Cada módulo declara identificador, tipo, capacidades, precondiciones, coste simbólico, alcance espacial, versión, propietario/anfitrión, contratos y estado. Las operaciones concretas son simuladas, pero sus efectos sobre el mundo están formalmente definidos en un motor común.

**Tarea canónica:** localizar un objeto, obtener autorización de manipulación, seleccionar un instrumento cuyo alcance lo incluya, planear una secuencia válida, recuperarlo y llevarlo a una región de destino. El objetivo solo cuenta como logrado si se satisfacen estado final y contratos durante toda la trayectoria.

### 5.2. Familias de escenarios

| ID | Familia | Perturbación controlada | Mecanismo puesto en tensión |
|---|---|---|---|
| F0 | Estática de referencia | Sin cambios inesperados | Corrección, sobrecoste básico |
| F1 | Contexto cambiante | Observaciones o prioridades cambian durante el episodio | Relevancia y replanteamiento |
| F2 | Espacial | Módulos, zonas u objetos cambian de posición, solapan regiones o dejan de estar contenidos | Geometría y actualización |
| F3 | Autorización | Permisos revocados, expirados, versión incompatible, cambio de anfitrión | Contratos y mediación |
| F4 | Fallos y composición | Módulo deja de responder; operación alternativa requiere múltiples pasos | Composición y recuperación |
| F5 | Combinada | Eventos F1–F4 concurrentes y secuenciados | Integración e interacciones |

**Estructuras espaciales (subestratos):** compacta y anidada; dispersa; adversarial (solapamiento alto, profundidad poco útil o actualizaciones frecuentes). Los escenarios sin geometría espacial significativa sirven como control negativo.

**Escalas iniciales propuestas (sujetas al piloto):** $|\mathcal M|\in\{16,64,256\}$, horizontes $T\in\{64,256\}$. Estos tamaños no implican ejecutar automáticamente el producto cartesiano de todos los factores.

### 5.3. Generación y oráculo

1. Generar escenarios desde una especificación versionada y semillas maestras.
2. Validar que al menos una solución autorizada existe para los casos etiquetados como solucionables; incluir por separado casos deliberadamente imposibles.
3. Para instancias pequeñas, establecer oráculo de búsqueda exhaustiva o de coste uniforme con presupuesto suficiente y certificado de solución; si no hay prueba de optimalidad, declarar `oracle_status=unknown`.
4. Garantizar que todos los brazos reciban las mismas observaciones **autorizadas** y la misma secuencia exógena de perturbaciones.
5. Separar semillas de generación, política, inicialización y medición temporal. No reutilizar instancias del test final para ajustar el sistema.

---

## 6. Variantes y controles

### 6.1. Comparación primaria

- **T-FULL:** integración Trinity realmente implementada (geometría estructural, relevancia QCD, contratos, módulos/mundos y H cuando corresponda).
- **C-MOD:** arquitectura modular clásica fuerte: mismos módulos, observaciones, contratos, validador de seguridad, memoria y TTL; política contextual convencional, índice espacial estándar (BVH/octree según el problema) y mediación plana. Debe poder realizar todas las acciones legales de T-FULL.

El control clásico no puede estar deliberadamente privado de características necesarias. El presupuesto se compara tanto por **trabajo igualado** como en un análisis secundario de **calidad contra coste real**, reportando ambos.

### 6.2. Ablaciones para atribución

- **T-noQ:** sustituir QCD por selector contextual clásico, conservando las entradas, optimización y presupuesto.
- **T-noG:** sustituir representación espacial esférica por índice convencional, preservando ubicación, restricciones y validación espacial.
- **T-noH:** sustituir H por mediador plano, preservando contratos, memoria, TTL y permisos.
- **T-noCache** (diagnóstico opcional): misma semántica con caché deshabilitada donde sea posible.
- **C-SPHERE:** control convencional que utiliza una estructura de esferas, pero no relevancia QCD ni H; ayuda a separar la ventaja de indexación del resto.

**Atribución:** `T-FULL − T-noG` estima el efecto de *esa sustitución implementada*, no una propiedad universal de superficies esféricas. Para sostener una afirmación de “las esferas son mejores que otras formas”, incluir un estudio específico con regiones cúbicas, BVH/octree u otras primitivas con prestaciones pareadas.

**Interacciones:** si el piloto identifica interacciones plausibles, ejecutar un factorial reducido predefinido $2^3$ (geometría, QCD, H), siempre con garantías de seguridad iguales, para estimar efectos principales y términos de interacción. No llamar “sinergia” a diferencias sin ese contraste.

### 6.3. Igualación y equidad

Todos los brazos usarán el mismo motor de simulación, catálogo de operaciones, oráculo de autorización, perturbaciones exógenas, límites de búsqueda, hardware, versión de lenguaje y mecanismos de registro. Las inicializaciones y secuencias aleatorias se emparejan cuando tienen semántica compatible; las variables aleatorias específicas de una arquitectura se registran separadamente.

**Dos modos de coste, obligatorios:**

1. **Igual capacidad/presupuesto:** límites equivalentes en operaciones, expansiones o tiempo de CPU fijados antes de observar el test.
2. **Coste observado:** permitir que cada sistema termine hasta un límite común y reportar tiempo, trabajo, memoria, preparación y actualización, incluyendo validación geométrica y contratos.

No confundir el hecho de que el validador común rechace operaciones ilegales con una mejora de seguridad atribuible a Trinity. Sí pueden diferenciarse las tasas de propuestas ilegales, los rechazos y la recuperación posterior.

---

## 7. Variables, métricas y reglas de cómputo

### 7.1. Métrica principal

**Tasa de éxito válido (CSV):** porcentaje de episodios que terminan dentro de $T$ y del presupuesto, con objetivo satisfecho y cero ejecuciones ilegales.

$$
\operatorname{CSV}=\frac{\sum_e\mathbf 1[\text{objetivo alcanzado}\land\text{sin ejecución ilegal}\land\text{dentro de límites}]}{N_{\rm episodios}}.
$$

Los episodios que exceden presupuesto, fallan, agotan el horizonte o no llegan a una respuesta cuentan en el denominador. Los escenarios imposibles se reportan como estrato separado y no se mezclan con la CSV de objetivos solucionables.

### 7.2. Métricas secundarias

| Métrica | Unidad / cómputo | Advertencia |
|---|---|---|
| Violaciones ejecutadas | Conteo y tasa por oportunidad de ejecución | **Criterio de bloqueo**, no métrica compensable |
| Propuestas rechazadas | Conteo por episodio y tipo de contrato | Distinta de ejecución ilegal |
| Adaptación tras evento | Pasos y tiempo hasta una nueva secuencia válida | Registrar también casos sin recuperación |
| Latencia | Mediana, p95 y distribución de tiempo de decisión / episodio | Separar simulador, inicialización y arquitectura |
| Trabajo | Expansiones, candidatos examinados, verificaciones y llamadas | Nunca equiparar únicamente conteos heterogéneos |
| Comunicación | Mensajes lógicos, bytes serializados y rutas | No equivalen a tráfico de red física |
| Memoria | RSS pico observado, intervalos de muestreo documentados | No asegura captura de todo pico |
| Preparación/actualización | Tiempo y operaciones para construir o actualizar estructuras | Obligatorio para comparar índices espaciales |
| Replanificación | Intentos, longitudes de planes y fallos | Mismo oráculo y reglas |
| Robustez | Caída de CSV frente a F0 y bajo perturbaciones | Informar por estrato, no solo promedio |
| Calidad de decisiones | Regret o Brier cuando exista referencia bien definida | No extrapolar métricas P1/P2 sin especificación |

**Criterio mínimo de seguridad propuesto:** cero ejecuciones ilegales en el conjunto evaluado y reporte de intervalos unilaterales de tasa de violación. Cero eventos observados **no** prueba riesgo cero; para $n$ oportunidades independientes, la cota aproximada del 95 % es $3/n$ y no debe emplearse sin examinar dependencia y unidad estadística.

---

## 8. Diseño experimental y tamaños de muestra

### 8.1. Fases separadas

**Fase A — Conformidad:** tests de invariantes espaciales, contratos, composición, determinismo y equivalencia de oráculo; sin inferencia de rendimiento. Bloquea avance si hay fallos de corrección.

**Fase B — Piloto exploratorio:** conjunto de generación propio, 12 semillas de escenario por familia, escenarios base y combinados en escalas 16 y 64; evaluar T-FULL, C-MOD y las tres ablaciones principales. Medir tasa de resolución del oráculo, distribución de tiempos, techo de éxito, coste y varianza por escenario. El piloto sirve para afinar generadores, presupuesto y cálculo de potencia, **no** para reclamar efectos confirmatorios.

**Fase C — Confirmatoria:** nuevas semillas y familias reservadas, generadas a partir de especificaciones congeladas. Plan inicial: al menos 30 semillas independientes por estrato principal de familia (F0–F5), con las estructuras espaciales tratadas como subestratos equilibrados donde correspondan. Los episodios dentro de una semilla o mundo compartido no constituyen observaciones independientes. Ajustar este tamaño **solo antes del congelamiento** mediante cálculo de potencia basado en el piloto; 30 es un punto de partida, no una garantía de potencia estadística.

**Fase D — Robustez/estrés:** tamaños 256, escenarios adversariales, actualización frecuente, cambios simultáneos y casos imposibles. Resultados descriptivos y explícitamente separados de los confirmatorios, salvo que se preregistren como tal.

### 8.2. Aleatorización y ejecución

- Bloques emparejados por `scenario_id`, semilla maestra y secuencia de eventos exógenos.
- Orden de ejecución de brazos rotativo/aleatorizado por bloque.
- Una sola configuración de hardware definida y registrada; sin carga competitiva deliberada; registrar uso de CPU y condiciones de ejecución.
- Calentamientos y repeticiones temporales separados de observaciones independientes; tiempos agregados dentro de escenario antes de analizar.
- Configuración y versiones de software congeladas entre brazos; evitar entrenamiento o selección de hiperparámetros usando la evaluación final.

---

## 9. Plan estadístico preregistrable

### 9.1. Contraste principal

El único contraste principal predesignado será **T-FULL frente a C-MOD** en CSV, para el conjunto confirmatorio de tareas solucionables de F1–F5, con pesos por familia fijados antes de la ejecución (propuesta: igual peso por familia, no proporcional al número de episodios generado).

Estimar $\Delta_S$ con diferencias emparejadas por semilla/mundo; reportar estimación puntual e intervalo de confianza del 95 % mediante *bootstrap por clúster* en la unidad independiente (escenario o mundo maestro), preservando parejas y familia. Si el número de clústeres es pequeño, contrastar con un procedimiento apropiado para parejas binarias y mostrar análisis de sensibilidad.

**Decisión propuesta para reclamar ventaja práctica confirmatoria:** límite inferior del IC unilateral equivalente al 95 % para $\Delta_S$ mayor que $\delta_S=0.05$, y cumplir criterios de seguridad y guardarraíles de coste definidos antes del test. Un IC que excluya cero pero no 0.05 sustenta una diferencia positiva, **no** una ventaja práctica de al menos 5 puntos.

**Guardarraíles provisionales:** ninguna ejecución ilegal; p95 de latencia y memoria pico de T-FULL no más de 25 % por encima de C-MOD en estratos críticos, salvo que el protocolo final declare expresamente un intercambio calidad/coste aceptable. Estos porcentajes son propuestas de ingeniería, no evidencia previa.

### 9.2. Análisis secundario

Reportar contrastes de T-FULL con T-noQ, T-noG y T-noH, así como costes de actualización y efectos por F1–F5. Corregir multiplicidad mediante Holm dentro de la familia de hipótesis secundarias designadas. Interacciones factoriales, si se activan, se analizarán sobre efectos estimados y sus incertidumbres. Las restantes exploraciones serán descriptivas y claramente rotuladas.

**Ausencia de diferencia estadística ≠ equivalencia.** Para declarar equivalencia o no inferioridad se fijará un margen separado y se ejecutará la prueba correspondiente; si no se preregistra, se escribirá “no se identificó diferencia concluyente”.

No excluir resultados desfavorables por invalidez numérica sin reportar antes cobertura, frecuencia y causa por brazo; las ejecuciones fallidas computacionalmente cuentan como fallos operativos cuando proceda.

---

## 10. Verificaciones y falsaciones

### 10.1. Conformidad obligatoria

1. **Geometría:** marcos de rotación válidos, radios positivos, contención y márgenes correctos, coherencia tras movimientos y reconstrucción de índices.
2. **Contratos:** revocaciones inmediatas según semántica fijada, caducidad, identidad, versión y propiedad; nunca ejecutar operaciones no autorizadas.
3. **Composición:** precondiciones, efectos y resultados coinciden con el oráculo.
4. **Relevancia:** normalización y coherencia numérica de salidas; contraste con ejecutores clásicos cuando aplique; no denominar “probabilidad cuántica” a cualquier puntuación contextual.
5. **Reproducción:** misma semilla, configuración y commit deben dar idénticos resultados lógicos o tolerancias numéricas declaradas.

### 10.2. Falsaciones específicas

- **Control negativo espacial:** tareas sin localidad significativa; la geometría no debería recibir crédito por una mejora injustificada.
- **Permutación de etiquetas:** cambios de nombres de módulos que conservan semántica; revelar dependencias espurias de IDs.
- **Información equivalente:** ningún brazo puede recibir observaciones futuras o datos que otro no reciba.
- **Permisos adversariales:** revocaciones justo antes de ejecutar, caducidad en tránsito, anfitrión cambiado, mensajes repetidos y colisiones.
- **Relevancia desconectada:** sustitución controlada por prior fijo o política contextual clásica; medir si QCD modifica realmente elecciones.
- **Geometría desconectada:** comprobar que T-noG cambia solo representación/ruteo espacial, no la legalidad del mundo.
- **Caché y memoria:** vaciar, invalidar, caducar y reconstruir bajo las mismas reglas.
- **Escenarios imposibles:** la respuesta correcta puede ser abstenerse; no penalizar como fracaso de planificación sin etiqueta apropiada.
- **Carga adversarial:** estructuras profundas, solapamiento y movilidad alta para identificar regresiones por mantenimiento.

---

## 11. Trazabilidad, auditoría y artefactos

Crear un directorio inmutable por ejecución `results/p6_<timestamp>/`, con al menos:

```text
results/p6_<timestamp>/
├── protocol.md                 # versión congelada
├── config.json                 # presupuestos, brazos, semillas, métricas
├── manifest.json               # estado de cada trabajo
├── provenance.json             # OS, Python, CPU, librerías, commit
├── source_snapshot/            # código de simulador y modelos congelado
├── scenario_catalog.jsonl      # definiciones/semillas y hashes
├── oracle_results.jsonl        # solucionabilidad y referencias
├── runs.csv                    # una fila por brazo y ejecución
├── events.jsonl                # propuestas, verificaciones, eventos, efectos
├── paired_contrasts.csv        # contrastes por pareja y estrato
├── aggregates.csv              # estimandos e incertidumbre
├── coverage.csv                # planeados, completados, fallidos, omitidos
├── invalid_results.csv         # motivos y magnitud de invalidaciones
├── figures/                    # gráficas con fuentes reproducibles
└── audit/                      # controles, invariantes y reproducción
```

Cada fila de `runs.csv` debe identificar como mínimo `run_id`, `scenario_id`, `world_seed`, `arm_id`, `generator_version`, `source_hash`, `episode_id`, `family`, `spatial_stratum`, `scale`, `horizon`, `solver_status`, `oracle_status`, `success_valid`, `illegal_proposals`, `illegal_executions`, `latency_ms`, `work_units`, `peak_rss_mib`, `updates`, `messages`, `warmup`, `time_repeat` y `failure_reason`.

**Reproducibilidad exigida:** reconstruir escenarios y resultados lógicos con hashes; reproducir al menos un trabajo preseleccionado por familia antes del cierre; conservar cambios del supervisor y reintentos sin reescribir el conjunto original. Publicar comando de auditoría y comparación de hashes una vez implementados; **no inventar CLI** antes de existir.

---

## 12. Criterios de decisión y condiciones de parada

### 12.1. Puertas de avance

- **G0 — Especificación:** generadores, oráculos, controles y métricas aprobados.
- **G1 — Conformidad:** invariantes y autorización pasan; brazos funcionalmente comparables.
- **G2 — Piloto:** problemas solucionables, dispersión de resultados y costes permiten fijar presupuesto/muestra.
- **G3 — Congelación:** commit, generadores, semillas de test, hipótesis, métricas, pesos, márgenes y análisis bloqueados.
- **G4 — Ejecución:** cobertura íntegra o incidencias explícitas, sin resultados omitidos silenciosamente.
- **G5 — Auditoría:** regeneración y contrastes reproducibles; informe con resultados negativos y límites.

### 12.2. Parada o invalidación

Interrumpir inmediatamente ante ejecución no autorizada, discrepancias entre efectos del simulador y oráculo, contaminación entre test y entrenamiento, incoherencias de semillas, fallos sistemáticos de reproducibilidad o exceso de presupuesto de recursos. Conservar incidentes en registros; cualquier corrección que afecte el método requiere nueva versión de protocolo y nueva corrida, sin sustituir silenciosamente resultados.

### 12.3. Clasificación de conclusiones

| Hallazgo | Conclusión permitida |
|---|---|
| CSV mayor con evidencia suficiente y guardarraíles cumplidos | Ventaja práctica en la distribución y límites probados |
| Mejora solo en F2 compacta, no en adversarial | Beneficio condicionado por estructura espacial |
| Diferencia T-FULL vs T-noQ | Contribución de esa implementación de QCD, bajo el control definido |
| Diferencia T-FULL vs T-noG | Contribución de la representación geométrica implementada, **no** superioridad universal de esferas |
| Diferencia T-FULL vs T-noH | Contribución de esa mediación H en las condiciones probadas |
| Igual calidad y mayor tiempo/coste | Complejidad adicional sin utilidad demostrada en ese régimen |
| IC amplio o potencia insuficiente | Resultado inconcluso, no prueba de equivalencia |
| Igualdad con emulador clásico | No evidencia de ventaja cuántica |

---

## 13. Riesgos de validez y mitigaciones

- **Benchmark diseñado a favor de Trinity:** definir escenarios inspirados también en aplicaciones convencionales y reservar generadores independientes.
- **Control demasiado débil:** usar índices espaciales y selectores contextuales clásicos competitivos; documentar ajustes de hiperparámetros.
- **Confusión entre geometría y H:** ablaciones separadas, sin renombrar jerarquía como geometría.
- **Asimetría de capacidades:** mismo catálogo, oráculo, permisos, información, presupuesto y reglas de bloqueo.
- **Pseudorreplicación:** escenario/mundo como unidad independiente; repeticiones temporales no aumentan $N$.
- **Coste de simulador contaminante:** cronometrar decisión y ejecución por separado.
- **Efectos de hardware:** orden rotativo, calentamientos, registro de carga y sensibilidad temporal.
- **Sobreajuste a escenarios:** particiones independientes de piloto/confirmación/estrés y semillas reservadas.
- **Sesgo de supervivencia:** preservar fallos, timeout, invalidaciones y cobertura completa.
- **Ausencia de mecanismo geométrico-informacional real:** no atribuir beneficios a intersecciones de campos si el código solo comprueba contención estructural.

---

## 14. Plan de implementación por etapas

1. **Inspección del repositorio.** Mapear implementaciones reales de geometría (`geometry.py` y pruebas, si conservan ese nombre), QCD, contratos, módulos, mundos, H y composición. Generar matriz *concepto → función → test → métrica*. Marcar como `not_implemented` cualquier mecanismo ausente.
2. **Especificar simulador y oráculo.** Diseñar estados, transiciones, contratos, eventos y catálogo; tests diferenciales entre motores y brazos.
3. **Implementar controles emparejados.** Priorizar C-MOD fuerte y T-FULL; después ablaciones.
4. **Conformidad y piloto.** Ejecutar G1–G2; comprobar costes, poder discriminativo, capacidad y potencia.
5. **Congelar protocolo confirmatorio.** Fijar estratos, pesos, semillas, límites, margen de relevancia, potencia y métodos.
6. **Campaña confirmatoria y estrés.** Ejecutar con recuperación acotada y registros inmutables.
7. **Auditoría e informe.** Entregar comparaciones pareadas, distribuciones, tiempos, errores, sensibilidad, casos negativos y conclusiones limitadas al alcance.

### Entregables mínimos

- Simulador formalmente especificado con oráculo y casos adversariales.
- Implementación integrada + control clásico y tres ablaciones principales.
- Tests de invariantes, contratos, semántica, reproducción y presupuesto.
- Datos crudos, cobertura, resultados inválidos, contrastes, figuras e informe de P6.
- Declaración explícita de qué mecanismos originales de Trinity se activaron realmente.

---

## 15. Decisiones pendientes antes de congelar P6

1. **Mapa de implementación:** qué parte exacta de QCD alimenta la selección de operaciones y qué papel operacional tiene la distribución direccional.
2. **Definición del control clásico:** política contextual e índice espacial concretos, método de ajuste y coste de entrenamiento.
3. **Horizonte, generadores, escala y distribución objetivo:** validar que existen tareas no triviales y que el oráculo es auditable.
4. **Presupuesto de máquina:** fijar duración máxima, memoria, CPU, número de repeticiones y conducta ante interrupciones.
5. **Márgenes estadísticos/ingenieriles:** ratificar o modificar $\delta_S=0.05$, tolerancia de latencia/memoria y unidad independiente usando únicamente el piloto.
6. **Naturaleza de la prueba:** declarar si será exploratoria integral o tendrá un contraste confirmatorio preregistrado (recomendado: ambas fases separadas).
7. **Criterio sobre permisos:** todas las variantes deben ejecutar mediante el mismo verificador; distinguir capacidad de prevenir propuestas inválidas de capacidad de impedirlas en ejecución.

Hasta resolver esas decisiones, **este documento constituye un protocolo formal propuesto y no una especificación lista para lanzar una campaña confirmatoria**.

---

## 16. Fuentes y procedencia

**Fuente primaria examinada:** *Trinity QCD: evaluación exploratoria reproducible*, campaña `qcd_full_20261111`, PDF de 24 páginas aportado en esta conversación, especialmente secciones “Estado y alcance”, “Resultados observados”, “Coste y límites de inferencia”, “Conclusiones y pendientes”, y “Verificaciones posteriores a la campaña”.

**Información contextual aportada por el usuario:** descripciones adicionales de las variantes `geometry_no_h`, `geometry_diag`, `flat_cache`, `flat_diag`, invariantes de `geometry.py`, posibles usos y propuesta de prueba integral; se registra como insumo de diseño y requiere verificación contra el repositorio y tablas de contraste cuando se implemente P6.

**Contenido nuevo de este protocolo:** banco P6-Bench, métricas, generadores, hipótesis, margen práctico, propuesta de escalas y muestras, guardarraíles, controles, fases, auditoría y reglas de decisión. Son decisiones metodológicas propuestas; no resultados experimentales.
