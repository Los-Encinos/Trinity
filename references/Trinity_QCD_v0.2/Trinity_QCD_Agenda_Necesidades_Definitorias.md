# Trinity-QCD — Agenda de necesidades definitorias

**Línea de investigación:** Dinámica cuántica de concentración direccional (QCD)  
**Naturaleza:** Agenda de preguntas, decisiones y contratos pendientes; **no** especificación aprobada ni informe de resultados.  
**Documento de referencia:** *Trinity-QCD: Dinámica cuántica de concentración direccional. Formalización de una arquitectura de aprendizaje sobre geometría esférica recursiva*, v0.2.0, 24 de octubre de 2026.  
**Edición de esta agenda:** 6 de noviembre de 2026.  
**Estado global:** Abierta / en investigación.

---

## 0. Propósito y criterio de cierre

La v0.2.0 ya plantea un modelo de paseo cuántico discreto variacional, el espacio de Hilbert, la concentración como observable, las condiciones de unitariedad, hipótesis H1–H5 y una secuencia experimental E0–E6. **Esta agenda no redefine tales fundamentos.** Identifica las decisiones adicionales que hacen falta para obtener una implementación **inequívoca, verificable, reproducible y fiel a la geometría de Trinity**.

Cada necesidad debe cerrarse con cuatro evidencias:

1. **Definición:** respuesta matemática o semántica, con alcance y supuestos expresos.
2. **Contrato:** representación, entradas, salidas, invariantes y tratamiento de casos límite.
3. **Ejemplo:** caso mínimo resuelto de manera verificable.
4. **Prueba:** criterio objetivo para aceptar, rechazar o revisar la definición.

**Etiquetas de estado:** `PENDIENTE` · `EN ESTUDIO` · `PROPUESTA` · `APROBADA` · `VALIDADA` · `BLOQUEADA`. Ningún punto marcado como pendiente debe considerarse una decisión tomada. Las opciones indicadas son candidatas de investigación, no soluciones impuestas.

**Prioridades:** **P0** bloquea el prototipo fiel a Trinity; **P1** bloquea aprendizaje/evaluación o una implementación robusta; **P2** es extensión o profundización posterior.

---

## 1. Identidad geométrica y correspondencia operacional — P0

### ND-01. Instancia geométrica canónica de Trinity

**Pregunta central:** ¿Qué conjunto concreto de esferas, intersecciones, relaciones de linaje y Tiers se utilizará para construir y verificar QCD?

**Definir:**
- Versión exacta de la especificación geométrica de Trinity que se importa (sin sustituirla por una conectividad arbitraria).
- Identificadores de esferas, centros $c_i$, radios $r_i$, marcos orientados $Q_i\in SO(3)$ y unidades/tolerancias geométricas.
- Tipos de relación admitida: intersección, vecindad, contención, linaje, referencia jerárquica, u otros definidos por Trinity.
- Si el prototipo de cuatro esferas descrito en E1 puede instanciarse cumpliendo la geometría base; si no, qué modificación del tamaño mínimo es necesaria y por qué.
- Política para geometrías degeneradas, tangencias, coincidencias y enlaces inexistentes.

**Criterio de cierre:** un tercero reconstruye exactamente la misma instancia y verifica que todos sus enlaces provienen de reglas reconocidas de Trinity.

**Entregables:** `geometry_contract.json`, esquema versionado y pruebas de reconstrucción y consistencia.

**Procedencia:** D1, §3.5, §6.1, E0–E1, §12.

### ND-02. Semántica de dirección, punto y región

**Pregunta central:** ¿Qué representa operacionalmente una dirección local y qué precisión geométrica se pierde al agruparla en una región?

**Definir:**
- Diferencia entre dirección $u\in S^2$, punto superficial $\nu_i(u)=c_i+r_iQ_iu$ y celda discreta $\Omega_{i,k}$.
- Regla de partición: cobertura, disyunción (incluidas fronteras), índices estables, áreas/pesos y orientación.
- Alternativas a estudiar: partición igual-área, partición vinculada a intersecciones o partición adaptativa; decidir según reproducibilidad y significado operacional.
- Si cada esfera tendrá igual $K_i$ o una cantidad dependiente de su geometría.
- Cómo se transforman regiones/direcciones entre marcos locales y qué se conserva al cambiar resolución.

**Criterio de cierre:** cada dirección se asigna de modo determinista a una única región; las fronteras tienen una política explícita; se justifica qué significa el refinamiento.

**Entregables:** `partition_spec.md`, generador determinista y pruebas de cobertura, fronteras y estabilidad.

**Procedencia:** D1–D4, §3.1–3.2, §3.5, DD-02.

### ND-03. Regla constructiva de referencia entre esferas

**Pregunta central:** ¿Cómo se calcula una referencia operacional desde la geometría, en vez de declararla manualmente?

**Definir:**
- Entrada y salida de la referencia $\mathfrak R_i(u)$ o su versión discreta $\mathcal R(i,k)$.
- Significado de la dirección de llegada $v$ en el marco de destino; correspondencia entre superficie, intersección y/o enlace admitido.
- Resolución explícita de cero, una o múltiples referencias candidatas; distinción entre geometría parcial y elección por puerto/control.
- Preservación del tipo de enlace y de la justificación geométrica de cada candidato.
- Diferencia entre referencia direccional, candidato de transición y operación cuántica: **no deben confundirse**.

**Criterio de cierre:** los candidatos se obtienen por algoritmo reproducible, son trazables hasta la geometría y ningún enlace aparece por conveniencia computacional.

**Entregables:** `reference_mapping_spec.md`, tabla de correspondencias y pruebas de trazabilidad/casos límite.

**Procedencia:** D2, §3.5, §6.2, E0, DD-01/DD-04.

### ND-04. Significado operacional de intersecciones y Tiers

**Pregunta central:** ¿Qué consecuencias computacionales tienen los distintos tipos de relación geométrica?

**Definir:**
- Qué permite o prohíbe operacionalmente cada relación: intersección, vecindad, madre–hija, etc.
- Si las relaciones jerárquicas actúan solo como restricciones de conectividad o habilitan controles/transformaciones específicos.
- Si existe herencia de parámetros, operadores o restricciones entre Tiers y bajo qué reglas.
- Qué parte de esta semántica pertenece a la geometría Trinity y cuál es una **hipótesis nueva de QCD**.

**Criterio de cierre:** dos enlaces de tipos distintos tienen semánticas documentadas y comprobables; la recursividad no queda reducida a una etiqueta gráfica.

**Entregables:** catálogo de tipos de enlace, tabla de capacidades operacionales y ejemplos por Tier.

**Procedencia:** §6.1–6.2, §11 DD-04, §12. **Extensión propuesta:** formalización de la acción recursiva sobre operadores.

---

## 2. Construcción de la dinámica cuántica — P0

### ND-05. Base de estados, registros y convenciones

**Pregunta central:** ¿Cuál es exactamente el orden de la base y qué información representa cada registro?

**Definir:**
- Configuración $(i,k,c,d)$, orden total de la base y codificación de índices enteros.
- Significado, dimensión y alcance de los registros de ruta $\mathcal H_R$, moneda $\mathcal H_C$ y datos $\mathcal H_D$.
- Tratamiento de $K_i$ heterogéneos y monedas con grados de salida diferentes.
- Estados de relleno si $D_{\mathrm{log}}$ no es potencia de dos; preservación del subespacio válido.
- Convención de fases, bases de medición, aritmética compleja y precisión numérica.

**Criterio de cierre:** cualquier amplitud tiene un índice inequívoco y los registros/estados válidos pueden enumerarse sin ambigüedad.

**Entregables:** `hilbert_contract.md`, enumerador de base y pruebas de ida/vuelta índice–configuración.

**Procedencia:** §3.2, §3.5–3.6, E1.

### ND-06. Puertos y desplazamiento reversible $S_G$

**Pregunta central:** ¿Cómo pasar de referencias geométricas posiblemente parciales o múltiples a una permutación total y biyectiva?

**Definir:**
- Catálogo $(i,k,c)\mapsto(j,k',c')$ y política de puertos inversos.
- Puertos sin salida: espera, reflexión o ampliación explícita de estados; restricciones de cada alternativa.
- Conservación de modos ortogonales cuando caminos diferentes alcanzan la misma esfera; prohibir colapsos muchos-a-uno de estados de base.
- Algoritmo para verificar biyectividad y construir $S_G^{-1}$.
- Si alguna geometría no admite la construcción elegida, condición de rechazo o cambio de modelo.

**Criterio de cierre:** la tabla es total, biyectiva y fiel al contrato geométrico; la matriz asociada satisface $S_G^\dagger S_G=I$.

**Entregables:** `port_table.json`, generador de permutación, validador de biyectividad y pruebas inversas.

**Procedencia:** §3.3, §3.5, proposición 1, E1, DD-04.

### ND-07. Catálogo de monedas y operadores locales $C_t$

**Pregunta central:** ¿Qué familias concretas de transformaciones pueden aplicarse en cada esfera/región y qué parámetros admiten?

**Definir:**
- Familia mínima de matrices unitarias, dimensiones, orden de aplicación y condiciones de control.
- Dependencia explícita de $\theta$, entrada $x$, esfera, región, tipo de enlace y, si procede, Tier.
- Restricciones para operaciones sobre moneda y datos y para mezcla entre regiones; declarar cuándo se necesita un bloque mayor.
- Cuándo basta un régimen cerrado unitario y qué extensión requeriría un canal CPTP.
- Matriz completa y caso numérico del prototipo; convenciones de composición temporal.

**Criterio de cierre:** cada $C_{ik,t}$ está definido computacionalmente y cumple $C_{ik,t}^\dagger C_{ik,t}=I$.

**Entregables:** `operator_catalog.md`, matrices/circuitos de referencia y pruebas de unitariedad.

**Procedencia:** D2–D3, §3.3–3.5, §6.4–6.5, DD-04.

### ND-08. Protocolo de preparación, evolución y lectura

**Pregunta central:** ¿Cómo se ejecuta una instancia de principio a fin sin incorporar mediciones o controles implícitos?

**Definir:**
- Codificador/preparación $E(x)$ y estado inicial $|\Psi_0(x)\rangle$.
- Secuencia temporal de $C_t$ y $S_G$, número de pasos, dependencia de parámetros y condición de terminación.
- Si las concentraciones son únicamente observables finales o si se introduce una variante con medición y realimentación explícitas.
- Proyectores $\Pi_y$ o POVM, variables de salida y política para esferas sin ocupación $P(i)=0$.
- Diferencias entre simulación exacta, muestreo por *shots* y eventual ejecución física.

**Criterio de cierre:** existe un protocolo cerrado e inequívoco: `preparar → evolucionar → medir → reportar`, con invariantes comprobables.

**Entregables:** `execution_protocol.md`, caso extremo a extremo y especificación de salidas.

**Procedencia:** §3.6, §6.5–6.6, E1–E3, DD-05–DD-07.

### ND-09. Interferencia, rutas y registro de historia

**Pregunta central:** ¿Bajo qué condiciones dos rutas operacionales contribuyen a un resultado indistinguible?

**Definir:**
- Qué grado de libertad distingue rutas y cuál las recombina unitariamente.
- Ubicación de los puertos complementarios (como $D/E$ en §5) dentro de la instancia geométrica real.
- Si se almacenan registros de historia, cómo afectan la coherencia y qué observable se marginaliza.
- Convenciones de fase y conjugación para marcadores de camino $\eta=\langle h_B|h_C\rangle$; revisar algebraicamente el término cruzado para marcadores complejos.
- Pruebas con fases $0,\pi/2,\pi$, rutas indistinguibles, parcialmente distinguibles y ortogonales.

**Criterio de cierre:** el simulador reproduce las curvas analíticas y la supresión de interferencia al introducir información distinguible de camino.

**Entregables:** `interference_reference.md`, pruebas analíticas y numéricas, tabla de casos esperados.

**Procedencia:** §3.4, §5–5.1, E2. **Revisión sugerida:** convención para $\eta$ complejo.

---

## 3. Recursividad y especificidad de Trinity — P0/P1

### ND-10. Operadores y composición entre Tiers — P1

**Pregunta central:** ¿Cómo interviene la estructura recursiva en la evolución, más allá de determinar qué aristas son válidas?

**Definir:**
- Regla de composición de transformaciones de niveles superiores e inferiores.
- Posibles controles jerárquicos, condiciones de herencia y alcance de los estados compartidos.
- Si la construcción es global, por bloques, por niveles o una combinación; demostrar validez del operador completo.
- Qué se conserva al añadir/eliminar un Tier y cómo se miden sus costes.
- Hipótesis nula: la jerarquía solo afecta el catálogo de transiciones; hipótesis alternativa: altera familias de operadores o su parametrización.

**Criterio de cierre:** dos configuraciones con distinto linaje pueden producir operadores distintos **por una regla formalizada**, y dicha regla respeta los invariantes cuánticos.

**Entregables:** `tier_dynamics_spec.md`, ejemplo mínimo de dos niveles y pruebas de composición.

**Procedencia:** §6.1, §12, H4. **Necesidad ampliada, no definida en v0.2.0.**

### ND-11. Hipótesis de contribución geométrica propia — P0 científico

**Pregunta central:** ¿Qué efecto verificable se atribuye específicamente a la geometría esférica recursiva de Trinity?

**Definir:**
- Propiedad candidata: expresividad, facilidad de aprendizaje, robustez, interferencia controlable, localización de operaciones o coste computacional.
- Mecanismo concreto que conectaría geometría/recursividad con ese efecto.
- Qué parte se puede explicar igualmente por un paseo cuántico genérico sobre una conectividad distinta.
- Controles geométricos que preserven, en la medida posible, tamaño, grado, recursos y cantidad de parámetros.
- Qué resultado refutaría la aportación geométrica en la tarea elegida.

**Criterio de cierre:** H4 se traduce en una hipótesis contrastable con métricas, controles y umbrales de decisión especificados antes de ejecutar.

**Entregables:** `geometry_contribution_hypothesis.md` y protocolo de ablación.

**Procedencia:** H4–H5, E5–E6, L8.

---

## 4. Aprendizaje y significado de la concentración — P1

### ND-12. Entrada informacional y parámetros entrenables

**Pregunta central:** ¿Qué cambia al introducir información $x$, y qué componentes se permiten aprender?

**Definir:**
- Forma y dominio de $x$; normalización, codificación y repetición de características.
- Si $x$ modifica preparación, ángulos de operadores o ambas cosas; impedir dependencia no lineal oculta del estado desconocido.
- Vector $\theta$, número de parámetros, inicialización, límites, compartición entre esferas/Tiers y criterio de actualización.
- Qué aspectos permanecen fijos: geometría, enlaces, particiones y reglas de validez del operador.

**Criterio de cierre:** dados $x$ y $\theta$ se reconstruye siempre el mismo circuito u operador.

**Entregables:** `encoding_and_parameters.md`, entradas de prueba y pruebas de determinismo.

**Procedencia:** D3, §6.5, E3–E4, DD-05/DD-08.

### ND-13. Objetivo computacional y criterio de utilidad

**Pregunta central:** ¿Qué significa exactamente que una concentración sea *favorable* para la tarea?

**Definir:**
- Tarea inicial concreta (por ejemplo, clasificación binaria sintética con dependencia entre módulos), su razón de elección y sus reglas de generación.
- Etiquetas $y$, interpretación de salida, proyectores/observables y pérdida $\mathcal L(\theta)$.
- Relación entre probabilidad observada y calidad de respuesta; evitar equiparar máxima concentración con utilidad por definición.
- Datos de entrenamiento/validación/prueba, controles de fuga y criterios de generalización.
- Criterios mínimos de mejora sobre una referencia trivial y cuándo concluir que no aprende.

**Criterio de cierre:** un tercero genera el mismo conjunto de datos, reproduce las salidas esperadas y calcula la misma métrica.

**Entregables:** `task_definition.md`, generador de datos y conjunto de evaluación congelado.

**Procedencia:** D4, §6.5, H3, E4, L2.

### ND-14. Estrategia de entrenamiento y gradientes

**Pregunta central:** ¿Cómo se optimiza $\theta$ y cómo se verifica la corrección de sus derivadas?

**Definir:**
- Optimizador, tasa de aprendizaje, calendario, número máximo de pasos, inicialización y semillas.
- Método de gradiente por puerta (por ejemplo, *parameter-shift* cuando aplique), variables compartidas y regla de la cadena de la pérdida.
- Tratamiento de $\varepsilon$ en el logaritmo, gradientes numéricos de verificación, convergencia y fallos.
- Efecto de profundidad y tamaño sobre la magnitud/varianza de gradientes; criterios para investigar problemas de entrenabilidad.
- Procedimiento de selección de hiperparámetros sin consultar el conjunto final de prueba.

**Criterio de cierre:** gradientes analíticos y diferencias finitas concuerdan en casos pequeños, y el entrenamiento se puede repetir con semillas congeladas.

**Entregables:** `training_protocol.md`, pruebas de gradiente e historial por ejecución.

**Procedencia:** §6.5, H3, E4, §8.1, L7.

---

## 5. Ingeniería, observabilidad y evaluación — P1/P2

### ND-15. Contrato de implementación y artefactos — P1

**Pregunta central:** ¿Qué módulos intercambian qué datos, y cómo se detecta una implementación incompatible?

**Definir:**
- Interfaces separadas para geometría, referencias/puertos, operador, evolución, observables, entrenamiento y experimentación.
- Esquemas versionados y serialización de complejos, matrices, índices y configuraciones.
- Errores esperados ante datos inválidos, geometría no realizable o violaciones de unitariedad.
- Implementación canónica pequeña, sin optimizaciones, que actúe como oráculo independiente para los motores posteriores.
- Versionado de contrato, semillas, plataformas, dependencias y huellas de artefactos.

**Criterio de cierre:** dos implementaciones independientes reciben los mismos archivos y producen los mismos resultados dentro de las tolerancias definidas.

**Entregables:** `interfaces.md`, esquemas de entrada/salida y paquete de pruebas de conformidad.

**Procedencia:** §3.5, §8.1, §12. **Extensión de ingeniería propuesta.**

### ND-16. Protocolo de visualización e interpretación — P1

**Pregunta central:** ¿Qué puede mostrar legítimamente el visualizador y cómo distinguir información simulada de magnitudes medidas?

**Definir:**
- Vistas para $P(i)$, $P(i,k)$ y $P(k\mid i)$, con tratamiento explícito de $P(i)=0$.
- Representación de direcciones, puertos, fases relativas y transiciones en la geometría real.
- Diferencias entre amplitudes de simulador, probabilidades exactas e intervalos por *shots*.
- Advertencias contra interpretar una ruta dibujada como trayectoria observada o una esfera geométrica como esfera de Bloch.
- Salidas estructuradas para comparar estados, pasos y configuraciones.

**Criterio de cierre:** una figura se puede reconstruir desde los resultados versionados y su leyenda indica exactamente qué magnitud representa.

**Entregables:** `observability_spec.md`, esquema de resultados y prototipo de vistas.

**Procedencia:** §3.6, §4, §6.6, E1–E3, L1/L4.

### ND-17. Coste computacional y ruta a hardware — P1

**Pregunta central:** ¿Cuál es el coste real de ejecutar QCD, no solo su dimensión lógica?

**Definir:**
- Medidas separadas de amplitudes, memoria, tiempo y operaciones en simulación clásica.
- Costo de síntesis de $S_G$ y monedas: cúbits lógicos/auxiliares, puertas de uno/dos cúbits, profundidad, conectividad y relleno.
- Preparación de estado, repeticiones, *shots*, gradientes, mediciones y ruido cuando correspondan.
- Política para comparar a calidad fija y presupuesto fijo; límites prácticos de escalamiento.
- Condiciones mínimas para justificar hardware después de E1–E5.

**Criterio de cierre:** cada comparación incluye coste de preparación, ejecución, medición y entrenamiento; el conteo de cúbits de representación no se presenta como coste completo.

**Entregables:** `cost_model.md`, reporte de perfilado y protocolo de compilación cuando aplique.

**Procedencia:** §3.6, E5–E6, §8.1, L5–L7.

### ND-18. Banco experimental, controles y falsación — P1

**Pregunta central:** ¿Qué evidencia permitirá decir que QCD funciona, aprende y aporta algo propio?

**Definir:**
- Familias de controles de E5: paseo clásico, red neuronal clásica, modelo clásico complejo, topología cuántica alternativa y QCD sin fases aprendibles.
- Equivalencias y diferencias inevitables de conectividad, parámetros, recursos y acceso a datos.
- Métricas primarias/secundarias, incertidumbre, número de semillas y exclusiones decididas antes de observar resultados.
- Registro de resultados negativos, no convergencias y posibles explicaciones alternativas.
- Reglas *continuar / reformular / conservar modelo clásico* alineadas con E6.

**Criterio de cierre:** protocolo preregistrable, resultados reproducibles y conclusiones limitadas a la hipótesis realmente contrastada.

**Entregables:** `experiment_protocol.md`, configuraciones de referencia y plantilla de resultados.

**Procedencia:** H1–H5, E0–E6, §8.1, §9–10.

### ND-19. Refinamiento y límite continuo — P2

**Pregunta central:** ¿Qué resultados deberían permanecer estables al cambiar la resolución angular o aumentar esferas y Tiers?

**Definir:**
- Familia explícita de particiones y operadores indexados por resolución; no basta incrementar $K_i$.
- Observables comparables entre mallas, medidas de discrepancia y condiciones de convergencia apropiadas.
- Qué parámetros se transfieren o reentrenan al refinar.
- Si se pretende una aproximación a la idealización en $L^2(S^2,\mathbb C)$ o solo una familia discreta útil.

**Criterio de cierre:** comportamiento ante refinamiento documentado; no se afirma un límite continuo sin evidencia formal o numérica apropiada.

**Entregables:** `refinement_study.md` y experimentos multirresolución.

**Procedencia:** §3.1, §3.5. **Extensión posterior al prototipo.**

---

## 6. Matriz de decisiones y dependencias

| ID | Necesidad | Prioridad | Depende de | Estado inicial |
|---|---|---|---|---|
| ND-01 | Geometría canónica | P0 | Especificación base de Trinity | PENDIENTE |
| ND-02 | Dirección y discretización | P0 | ND-01 | PENDIENTE |
| ND-03 | Referencia geométrica | P0 | ND-01, ND-02 | PENDIENTE |
| ND-04 | Semántica de enlaces y Tiers | P0 | ND-01, ND-03 | PENDIENTE |
| ND-05 | Base y registros | P0 | ND-02, ND-04 | PENDIENTE |
| ND-06 | Puertos y desplazamiento | P0 | ND-03, ND-05 | PENDIENTE |
| ND-07 | Operadores locales | P0 | ND-04, ND-05, ND-06 | PENDIENTE |
| ND-08 | Protocolo de ejecución | P0 | ND-05–ND-07 | PENDIENTE |
| ND-09 | Interferencia y camino | P0 | ND-06–ND-08 | PENDIENTE |
| ND-10 | Composición entre Tiers | P1 | ND-04, ND-07, ND-09 | PENDIENTE |
| ND-11 | Aporte geométrico propio | P0 científico | ND-04, ND-09; para contrastar ND-18 | PENDIENTE |
| ND-12 | Entrada y parámetros | P1 | ND-07, ND-08 | PENDIENTE |
| ND-13 | Tarea y utilidad | P1 | ND-08, ND-12 | PENDIENTE |
| ND-14 | Entrenamiento y gradientes | P1 | ND-12, ND-13 | PENDIENTE |
| ND-15 | Interfaces y conformidad | P1 | ND-01–ND-09 | PENDIENTE |
| ND-16 | Observabilidad | P1 | ND-08, ND-09 | PENDIENTE |
| ND-17 | Coste y hardware | P1 | ND-07, ND-08, ND-15 | PENDIENTE |
| ND-18 | Controles y falsación | P1 | ND-11, ND-13, ND-14, ND-17 | PENDIENTE |
| ND-19 | Refinamiento | P2 | ND-02, ND-07, ND-08 | PENDIENTE |

**Nota:** Las dependencias describen un orden de trabajo sugerido. Algunas preguntas pueden investigarse en paralelo; no representan resultados ya obtenidos.

## 7. Ruta mínima para cerrar definiciones antes de programar

### Fase A — Congelar el significado de la geometría

**Cerrar:** ND-01 → ND-02 → ND-03 → ND-04.  
**Hito A:** instancia reproducible, partición y referencias justificadas geométricamente.

### Fase B — Especificar un motor cuántico completo de tamaño pequeño

**Cerrar:** ND-05 → ND-06 → ND-07 → ND-08 → ND-09.  
**Hito B:** un ejemplo íntegramente numérico de la instancia real: base ordenada, $|\Psi_0\rangle$, $C_t$, $S_G$, $U_t$, resultados observables y pruebas. En E1 la v0.2.0 propone $N=4$, $K_i=2$, $q=2$, $d_D=1$, o 16 amplitudes, **sujeto a validar que esa geometría existe y satisface el contrato**.

### Fase C — Determinar qué tiene de propio Trinity

**Cerrar provisionalmente:** ND-11 (hipótesis y predicción); abrir ND-10 si la recursividad produce una regla operacional adicional.  
**Hito C:** definición falsable de la contribución geométrica, distinta de reproducir interferencia cuántica conocida.

### Fase D — Completar aprendizaje y evaluación

**Cerrar:** ND-12 → ND-13 → ND-14 → ND-18; desarrollar ND-15–ND-17 en paralelo.  
**Hito D:** problema sintético entrenable, controles comparables y resultados reproducibles.

### Fase E — Escalamiento y extensiones

**Explorar:** ND-10 a mayor escala, ND-19 y hardware solo si los resultados previos justifican esos costes.  
**Hito E:** evaluación del valor de la recursividad y la discretización a distintas escalas, sin anticipar ventajas.

---

## 8. Plantilla para registrar cada decisión

Copiar el siguiente bloque por cada ND:

```markdown
### Registro de decisión: ND-XX
- Estado: PENDIENTE / EN ESTUDIO / PROPUESTA / APROBADA / VALIDADA / BLOQUEADA
- Responsables:
- Fecha y versión:
- Pregunta que se responde:
- Definiciones de la v0.2.0 que se preservan:
- Alternativas consideradas:
- Decisión propuesta y justificación:
- Formalización matemática:
- Entradas, salidas y casos límite:
- Invariantes exigidos:
- Ejemplo numérico mínimo:
- Pruebas de aceptación y criterios de rechazo:
- Efecto sobre otros ND:
- Riesgos y cuestiones abiertas:
- Enlaces a código, configuraciones y resultados:
```

## 9. Preguntas de revisión científica antes de declarar QCD implementado

- ¿La implementación utiliza **referencias generadas a partir de la geometría efectiva de Trinity** o únicamente enlaces elegidos a mano?
- ¿Podemos reconstruir, sin decisiones ocultas, la misma base, los mismos operadores y las mismas mediciones?
- ¿Se demuestra unitariedad del operador completo y no solamente conservación de norma de un único estado?
- ¿Los caminos se recombinan mediante operaciones físicamente válidas, sin fusionar estados ortogonales irreversiblemente?
- ¿Distinguimos concentración probabilística, fase relativa y utilidad de un resultado?
- ¿La recursividad modifica de manera formal y contrastable operaciones o resultados, o solo organiza los nombres de los módulos?
- ¿Qué observación rechazaría cada hipótesis H1–H5?
- ¿Se han incluido costes completos y controles clásicos/cuánticos pertinentes antes de sugerir una ventaja?

**Declaración de alcance:** cerrar las definiciones anteriores permite construir y evaluar una prueba de concepto QCD. **No** acredita, por sí solo, ventaja cuántica, superioridad de Trinity, realización física de sus esferas ni comportamiento neuronal biológico.

---

## 10. Correspondencia con decisiones pendientes de la v0.2.0

| Decisión original | Desarrollo en esta agenda |
|---|---|
| DD-01 — referencia en esfera destino | ND-02, ND-03 |
| DD-02 — región o punto | ND-02, ND-19 |
| DD-03 — interpretación de «0.33» | ND-05, ND-08, ND-16; conservar distinción entre coordenada, densidad y probabilidad |
| DD-04 — transformaciones admitidas | ND-04, ND-06, ND-07 |
| DD-05 — codificación de información | ND-08, ND-12 |
| DD-06 — dónde existe coherencia | ND-05, ND-08, ND-09 |
| DD-07 — lectura de respuesta | ND-08, ND-13, ND-16 |
| DD-08 — objeto de aprendizaje | ND-12–ND-14 |
| DD-09 — significado de «neurona» | ND-04, ND-10, ND-11; no identificar automáticamente esfera y cúbit |
| DD-10 — criterio de ventaja real | ND-11, ND-17, ND-18 |

**Referencia de trazabilidad principal:** *Trinity-QCD, formalización v0.2.0*, especialmente D1–D5 (§2), modelo (§3), interferencia (§5), arquitectura (§6), hipótesis H1–H5 (§7), etapas E0–E6 (§8), límites (§10) y decisiones DD-01–DD-10 (§11).
