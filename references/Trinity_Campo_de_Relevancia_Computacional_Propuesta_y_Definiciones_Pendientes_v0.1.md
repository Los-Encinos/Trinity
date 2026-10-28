# Trinity — Campo de Relevancia Computacional (CRC)

**Propuesta formal preliminar y agenda de definiciones pendientes**  
**Versión:** 0.1 (borrador de investigación)  
**Fecha:** 23 de octubre de 2026  
**Proyecto:** Trinity — Arquitectura geométrico-computacional recursiva  
**Estado:** hipótesis de diseño; **no** constituye una especificación implementada, una demostración de eficiencia ni una formulación física cuántica.

> **Alcance documental.** Este documento formaliza la propuesta de Campo de Relevancia Computacional y sus 15 definiciones abiertas. Se apoya en los conceptos tratados sobre Trinity (esferas, intersecciones, recursión, organización por dependencias y SID), pero **no presupone que se haya verificado su compatibilidad exhaustiva** con las versiones vigentes de la especificación geométrica, del comportamiento recursivo o del código. Toda decisión que pudiera alterar un invariante existente requiere conciliación explícita con esos documentos.

---

## Resumen

Se propone asociar al dominio geométrico o lógico de Trinity un **campo no negativo de relevancia computacional**, capaz de representar la distribución de importancia estimada del trabajo y su evolución durante la ejecución. Este campo podría informar a un planificador sobre qué regiones requieren mayor atención, qué tareas conviene atender entre las ya habilitadas y, en una fase posterior, dónde se justifica un refinamiento o una asignación regional adicional de capacidad.

La hipótesis central no es que «la esfera calcule» ni que su geometría implique automáticamente una ventaja. Es que una **correspondencia explícita entre tareas, información y regiones**, combinada con indicadores operativos y reglas de decisión verificables, podría aprovechar una organización esférica recursiva para distribuir trabajo de forma adaptativa.

El documento establece un núcleo matemático provisional, las restricciones de integración con el sistema de dependencias, un diseño experimental y **15 preguntas de investigación** cuya resolución es necesaria antes de afirmar que la propuesta está formalizada en sentido operativo.

### Estatus epistemológico

Se usarán las siguientes etiquetas:

- **[DEFINICIÓN PROPUESTA]**: convención matemática coherente que puede adoptarse, pendiente de aprobación arquitectónica.
- **[HIPÓTESIS]**: mecanismo o beneficio posible que requiere contraste.
- **[PENDIENTE]**: decisión sin una respuesta suficiente.
- **[REQUISITO]**: condición que debería satisfacer cualquier implementación correcta.
- **[CRITERIO EXPERIMENTAL]**: prueba propuesta para validar una afirmación.

---

## 1. Motivación, objetivo y límites

### 1.1 Problema motivador

En numerosos problemas, el valor del trabajo no se distribuye uniformemente: unas tareas desbloquean otras, ciertos subdominios mantienen errores elevados, algunas regiones prometen grandes mejoras y otras requieren operaciones de poco beneficio marginal. Una distribución idéntica de recursos entre todas las regiones puede resultar poco apropiada.

Trinity ya contempla una organización recursiva y relaciones entre unidades. La propuesta consiste en estudiar si esa organización puede **incorporar un estado de relevancia dependiente del problema**, en vez de utilizar únicamente información estática de estructura o prioridades locales aisladas.

### 1.2 Objetivo general

Definir y evaluar un mecanismo para **estimar, representar, actualizar y utilizar relevancia computacional regional** dentro de Trinity sin comprometer la corrección de las dependencias y sin presuponer una mejora frente a planificadores convencionales.

### 1.3 Objetivos específicos

1. Definir el dominio y la medida sobre los que existe el campo.
2. Construir una correspondencia verificable entre entidades computacionales y regiones.
3. Especificar indicadores medibles que alimenten la relevancia.
4. Diseñar agregación no ambigua en presencia de intersecciones y jerarquías.
5. Separar **relevancia descriptiva**, **elegibilidad de ejecución** y **prioridad de planificación**.
6. Evaluar el coste propio del campo y su efecto neto en problemas reproducibles.
7. Investigar, en una fase posterior, extensiones probabilísticas o complejas cuando exista una necesidad concreta.

### 1.4 Fuera de alcance en v0.1

- Afirmar ventajas de rendimiento, escalabilidad o complejidad sin benchmarks controlados.
- Interpretar una intensidad de color como temperatura física o amplitud cuántica.
- Inferir propiedades cuánticas exclusivamente a partir de la forma esférica.
- Modificar reglas geométricas existentes sin verificar invariantes.
- Usar el CRC para ejecutar tareas cuyas dependencias no han sido satisfechas.
- Presentar una elección preliminar de pesos o umbrales como óptima o universal.

---

## 2. Modelo conceptual

Se distinguen cinco objetos:

| Objeto | Responsabilidad | No debe confundirse con |
|---|---|---|
| **Problema** | Define tareas, datos, restricciones y función objetivo o condición de solución. | Geometría por sí misma. |
| **Geometría de Trinity** | Organiza esferas, intersecciones, instancias, relaciones y niveles recursivos. | Valor computacional intrínseco de una región. |
| **Correspondencia tarea–región** | Indica qué información o trabajo se asocia con qué lugares geométricos. | Una asignación automática y universal. |
| **Campo CRC** | Describe una relevancia estimada, variable en el tiempo. | Elegibilidad de ejecución o probabilidad cuántica. |
| **Planificador y SID** | SID determina qué puede ejecutarse correctamente; el planificador escoge entre opciones elegibles y asigna recursos. | La magnitud de relevancia considerada de forma aislada. |

**Cadena funcional propuesta:**

```text
Problema y estado de ejecución
             │
             ▼
Tareas, dependencias y datos observables
             │
             ├──────────────► SID ───────► Tareas elegibles
             │                                  │
             ▼                                  │
Correspondencia con regiones geométricas       │
             │                                  │
             ▼                                  │
Estimadores / señales de relevancia             │
             │                                  │
             ▼                                  │
Campo de relevancia R(·, t)                     │
             │                                  │
             ▼                                  ▼
Agregación y política de planificación ─────► Selección admisible
                                                │
                                                ▼
                                       Ejecución y observación
                                                │
                                                └──► Actualización
```

El campo **informa** la decisión, pero no sustituye las restricciones del problema ni las garantías de ejecución.

---

## 3. Núcleo matemático propuesto

### 3.1 Notación

| Símbolo | Significado |
|---|---|
| \(\mathcal T\) | Conjunto de tareas o unidades computacionales identificables. |
| \(G_D=(\mathcal T,E_D)\) | Grafo de dependencias entre tareas, conforme a la semántica de SID. |
| \(\mathcal S\) | Conjunto de entidades/instancias esféricas reconocidas por Trinity. |
| \(S^2\) | Superficie de la esfera unitaria: \(\{x\in\mathbb R^3:\|x\|=1\}\). |
| \(B^3\) | Bola unitaria: \(\{x\in\mathbb R^3:\|x\|\leq1\}\). |
| \(\Omega\) | Dominio elegido para representar relevancia. **Pendiente de decisión.** |
| \(\mu\) | Medida sobre \(\Omega\) (área, volumen o pesos discretos). |
| \(t\) | Tiempo lógico de ejecución o índice de actualización. |
| \(R(p,t)\) | Relevancia estimada en \(p\in\Omega\), en el instante \(t\). |
| \(U,D,G,C\) | Incertidumbre, criticidad por dependencias, ganancia estimada y coste. |
| \(a_i(p)\) | Responsabilidad atribuida a una región o esfera \(i\) en \(p\). |
| \(M_i(t)\) | Relevancia agregada asociada a la región \(i\). |
| \(\mathcal E(t)\) | Conjunto de tareas elegibles según las dependencias. |

> **Nota de nomenclatura:** \(G\) es una señal de ganancia; \(G_D\) es el grafo de dependencias. Son objetos diferentes.

### 3.2 Dominio geométrico [PENDIENTE]

La idea inicial sobre superficie se expresa como:

\[
R:S^2\times\mathbb T\longrightarrow\mathbb R_{\geq0},
\qquad (p,t)\mapsto R(p,t).
\]

Sin embargo, la superficie no es la única posibilidad legítima:

1. **Superficie:** \(\Omega=S^2\); apropiada si la localización angular es lo relevante.
2. **Volumen:** \(\Omega=B^3\); apropiado si los datos y las intersecciones ocupan regiones volumétricas.
3. **Discreto:** \(\Omega=V\), un conjunto finito de regiones, celdas o unidades con pesos; apropiado para un primer prototipo verificable.
4. **Híbrido:** regiones discretas con una interpolación continua para visualización o integración, siempre distinguiendo la señal medida de su representación gráfica.

Para una esfera concreta de centro \(c_i\in\mathbb R^3\) y radio \(r_i>0\), la transformación local a global puede escribirse:

\[
F_i(u)=c_i+r_i u,
\quad u\in S^2\ \text{o}\ B^3.
\]

Esto **no redefine** la construcción geométrica de Trinity: únicamente proporciona coordenadas locales si la especificación vigente las permite.

**Recomendación para un MVP:** empezar con un dominio **discreto finito** derivado de entidades que Trinity ya identifica y conservar la opción de superficie o volumen como extensión. Así se evita inventar una parametrización física del problema antes de demostrar que existe.

### 3.3 Campo escalar no negativo [DEFINICIÓN PROPUESTA]

\[
R:\Omega\times\mathbb T\to\mathbb R_{\geq0}.
\]

Interpretación: \(R(p,t)\) es una **puntuación de relevancia estimada**, no la cantidad de operaciones realizadas, una temperatura ni la probabilidad física de una solución.

Requisitos mínimos:

- \(R(p,t)\geq0\).
- El significado de \(R=0\) debe establecerse: «no se estima relevancia» **no equivale** necesariamente a «no existe relevancia».
- Los valores deben ser comparables **solo si** comparten método de medición, normalización y ventana temporal.
- Para integración global, el campo ha de ser medible y su integral finita en los casos de interés.
- La precisión del estimador y la frescura de sus datos deben registrarse separadamente cuando importen.

### 3.4 Correspondencia entre tareas y geometría [PENDIENTE CRÍTICO]

Una función simple \(\mu_{\mathcal T}:\mathcal T\to\mathcal R\) asignaría tareas a regiones, pero puede resultar demasiado restrictiva. Una tarea puede participar en varias regiones y varias tareas pueden compartir una intersección.

Una construcción más flexible utiliza un **núcleo de asignación** no negativo \(K_j(p)\) para cada tarea \(j\in\mathcal T\), con:

\[
K_j(p)\geq0,
\qquad \int_{\Omega}K_j(p)\,d\mu(p)=1.
\]

Si \(s_j(t)\geq0\) es una puntuación externa a la geometría para la tarea \(j\), un campo candidato es:

\[
\boxed{
R(p,t)=\sum_{j\in\mathcal T}s_j(t)K_j(p).
}
\]

Esta fórmula es un **modelo propuesto**, no una identidad necesaria. Hace explícito de dónde procede la relevancia: **de las tareas y sus observaciones**, distribuida mediante \(K_j\).

Consecuencias:

- \(\int_\Omega R\,d\mu=\sum_j s_j\), si las condiciones de integrabilidad y normalización se satisfacen.
- Una tarea no adquiere más relevancia únicamente porque su geometría se represente varias veces.
- Si una tarea se asigna a un punto sin área/volumen, no debe usarse una densidad ordinaria como si un punto aislado tuviera medida positiva: se necesita un dominio discreto, una medida puntual o un núcleo de extensión espacial.
- La misma información no debe multiplicarse accidentalmente al agregar instancias recursivas o intersecciones.

**Pregunta estructural:** ¿existe una correspondencia semántica natural entre el problema y las regiones, o la geometría solo redistribuye espacialmente prioridades que ya podrían mantenerse sobre un grafo ordinario? Esta diferencia deberá comprobarse.

### 3.5 Indicadores operativos de relevancia [DEFINICIÓN PROPUESTA]

Se consideran tres señales no negativas y, cuando proceda, normalizadas:

- \(U_j(t)\): incertidumbre, error o dificultad no resuelta atribuida a la tarea \(j\).
- \(D_j(t)\): criticidad o influencia de la tarea sobre dependencias posteriores.
- \(G_j(t)\): ganancia o reducción de error esperada si se procesa la tarea.

Una puntuación inicial sería:

\[
\boxed{
s_j(t)=w_U\widehat U_j(t)+w_D\widehat D_j(t)+w_G\widehat G_j(t)
}
\]

sujeta, por ejemplo, a \(w_k\geq0\) y \(w_U+w_D+w_G=1\), y a una definición reproducible para cada variable normalizada.

El coste \(C_j(t)\) se mantiene **separado** de la relevancia: algo importante puede ser caro, y algo barato no tiene por qué ser importante.

Los pesos \((0.40,0.35,0.25)\) pueden emplearse **solo como ejemplo de configuración**, nunca como resultado calibrado ni como recomendación universal.

**Controles exigibles:** datos ausentes, escalas incompatibles, valores espurios, cambios de unidad y sesgos hacia tareas con más métricas disponibles.

### 3.6 Agregación e intersecciones [DEFINICIÓN PROPUESTA]

Si las regiones geométricas se superponen, integrar directamente la relevancia de cada esfera y luego sumar puede **contar varias veces** la misma contribución.

Una solución matemática posible consiste en definir funciones de responsabilidad \(a_i(p)\) tales que:

\[
a_i(p)\geq0,
\qquad\sum_i a_i(p)=1
\quad\text{(en el dominio cubierto)}.
\]

Entonces:

\[
\boxed{
M_i(t)=\int_\Omega a_i(p)R(p,t)\,d\mu(p).
}
\]

Con ello se obtiene la conservación:

\[
\sum_i M_i(t)=\int_\Omega R(p,t)\,d\mu(p),
\]

si la partición y la cobertura cumplen las condiciones indicadas.

**Distinción indispensable:** que dos entidades esféricas tengan la misma posición geométrica no obliga a considerarlas la misma **instancia computacional**. La identidad de instancia, el identificador geométrico único, el linaje y la propiedad de una tarea deben modelarse por separado. Tampoco toda superposición geométrica implica que exista una dependencia computacional.

**Alternativa para el MVP:** una partición discreta de responsabilidades sin solapamiento contable. Las intersecciones físicas pueden conservarse como metadatos o relaciones adicionales sin duplicar la masa de relevancia.

### 3.7 Coordenadas e integración [DEFINICIÓN MATEMÁTICA]

En la superficie de la esfera unitaria, con \(\theta\in[0,\pi]\) y \(\phi\in[0,2\pi)\):

\[
p(\theta,\phi)=
(\sin\theta\cos\phi,\ \sin\theta\sin\phi,\ \cos\theta),
\]

\[
dA=\sin\theta\,d\theta\,d\phi.
\]

Para radio \(r\), el elemento de área incorpora el factor \(r^2\). En un volumen esférico se emplea el elemento apropiado \(r^2\sin\theta\,dr\,d\theta\,d\phi\) cuando \(r\) representa la coordenada radial.

**Advertencia:** una imagen rectangular de latitud–longitud no conserva áreas; integrar sumando píxeles sin su peso geométrico puede producir sesgos, especialmente cerca de los polos.

### 3.8 Normalización e interpretación probabilística [EXTENSIÓN OPCIONAL]

Cuando \(0<Z(t)<\infty\), con

\[
Z(t)=\int_\Omega R(p,t)\,d\mu(p),
\]

se puede definir:

\[
\rho(p,t)=\frac{R(p,t)}{Z(t)},
\qquad
P_R(A,t)=\int_A\rho(p,t)\,d\mu(p).
\]

\(P_R(A,t)\) sería una **masa probabilística inducida por una política de selección de regiones**, salvo que otra semántica esté formalmente justificada. No mide, por sí sola, la probabilidad de obtener una respuesta correcta ni representa una medición cuántica.

Si \(Z(t)=0\), la política debe establecer expresamente un comportamiento de respaldo: distribución uniforme entre tareas elegibles, prioridad convencional o ausencia de actualización; **no** dividir entre cero.

### 3.9 Evolución temporal [HIPÓTESIS DE IMPLEMENTACIÓN]

Una regla candidata de suavizado es:

\[
\boxed{
R_{t+1}(p)=(1-\lambda)R_t(p)+\lambda\widehat R_{t+1}(p),
\qquad 0<\lambda\leq1.
}
\]

Aquí \(\widehat R_{t+1}\) es una estimación construida a partir de nuevas observaciones.

Esta actualización **no es una ley física**. Es una política informática de filtrado y requiere:

- Marcar la versión de los datos y del grafo de dependencias observados.
- Decidir si se actualiza por evento, período o combinación de ambos.
- Controlar retrasos, caducidad de métricas y conflictos entre observadores.
- Evitar oscilaciones constantes de asignación mediante histéresis o ventanas temporales.
- Establecer cómo se retira relevancia cuando una tarea concluye o deja de existir.

---

## 4. Del campo al comportamiento computacional

### 4.1 Relevancia, elegibilidad y prioridad

Son tres preguntas diferentes:

1. **Relevancia:** ¿qué trabajo parece valioso y dónde se concentra?
2. **Elegibilidad (SID):** ¿qué tareas están habilitadas por las dependencias y demás restricciones?
3. **Prioridad de planificación:** entre las elegibles, ¿qué trabajo conviene ejecutar ahora con la capacidad disponible?

**[REQUISITO]** El CRC nunca debe modificar por sí mismo el conjunto de tareas habilitadas por SID.

Sea:

\[
\mathcal E(t)=\{j\in\mathcal T: \text{SID declara a }j\text{ elegible en }t\}.
\]

Un planificador solo puede seleccionar tareas de \(\mathcal E(t)\), y además respetará memoria, procesadores, exclusividad y políticas de equidad.

### 4.2 Política candidata de priorización [HIPÓTESIS]

Una política sencilla de evaluación regional puede construir \(M_i\), identificar las regiones de mayor masa de relevancia y ordenar **solo las tareas elegibles asociadas**. Otra opción es una puntuación por tarea:

\[
Q_j(t)=\frac{s_j(t)+\eta\,H_j(t)}{\varepsilon+\widehat C_j(t)}
+\gamma\,A_j(t),
\qquad j\in\mathcal E(t),
\]

con:

- \(s_j\): relevancia propia estimada de la tarea.
- \(H_j\): información contextual de la región, definida de forma que se documente y controle el posible **doble conteo** de \(s_j\).
- \(\widehat C_j\): coste previsto en una escala compatible.
- \(A_j\): mecanismo de envejecimiento o equidad.
- \(\eta,\gamma,\varepsilon\): parámetros de política, pendientes de calibración.

Esta expresión **no está adoptada**. Es una familia de políticas para investigar. Como \(H_j\) podría derivarse de las mismas señales que \(s_j\), el experimento debe medir si la geometría incorpora información nueva o simplemente reetiqueta una prioridad convencional.

### 4.3 Adaptación recursiva [HIPÓTESIS DE FASE POSTERIOR]

Si una concentración de relevancia persiste y su ganancia esperada excede el coste de adaptación, Trinity podría:

- Aumentar capacidad de ejecución asignada a una región.
- Incrementar la resolución de cálculo dentro de una región si el problema lo admite.
- Activar o explotar niveles recursivos ya compatibles con la especificación geométrica.
- Reducir prioridad, capacidad o refinamiento cuando cese la necesidad.

**[REQUISITO]** El CRC **no tiene autoridad** para inventar esferas o relaciones fuera de las reglas geométricas existentes. El refinamiento debe tener presupuesto, límite de profundidad, condición de cierre y una estrategia para transferir o conservar estado.

### 4.4 Agregación multinivel

Se necesitan dos operadores cuya semántica no debe mezclarse:

- **Restricción/agregación** \(\mathcal A\): desde contribuciones regionales hijas hacia una magnitud asociada a la madre.
- **Prolongación/distribución** \(\mathcal P\): desde información o recursos de la madre hacia sus hijas.

Las relaciones pueden escribirse esquemáticamente como:

\[
R_{\text{madre}}=\mathcal A(R_{h_1},\ldots,R_{h_k}),
\qquad
\{R_{h_i}\}=\mathcal P(R_{\text{madre}}),
\]

pero **no** se presupone que ambos operadores sean inversos ni que la relevancia se conserve automáticamente. La conservación, si se exige, debe formularse con la medida, los pesos y el alcance de la jerarquía adecuados.

### 4.5 Relación con SID y otras restricciones

En la integración propuesta:

- SID mantiene la **fuente de verdad** sobre productores, dependencias, orden válido y rechazo de ciclos prohibidos.
- El CRC consume un estado/snapshot de SID y propone un orden o reparto entre tareas válidas.
- Una tarea bloqueada puede tener relevancia alta sin ser ejecutable.
- Las decisiones del CRC quedan registradas para reproducir ejecuciones y auditar resultados.
- La propagación de relevancia **no crea** nuevas aristas de dependencia salvo una decisión formal de otro subsistema autorizado.
- Debe comprobarse que la retroalimentación de relevancia no produzca ciclos de actualización interminables.

---

## 5. Ejemplo sintético de funcionamiento

Supongamos tres regiones con masas de relevancia normalizadas:

| Región | Masa \(M_i/Z\) | Situación hipotética |
|---|---:|---|
| A | 0.20 | Trabajo de baja urgencia. |
| B | 0.65 | Trabajo importante con dependencias posteriores. |
| C | 0.15 | Trabajo secundario. |

Si B tiene tareas **elegibles** y existe capacidad libre, el planificador podría favorecerlas. Si B está bloqueada, no puede ejecutarlas: deberá escoger tareas elegibles de A/C o tareas predecesoras que permitan desbloquear B, conforme a una regla definida.

Si una nueva observación reduce la incertidumbre en B, las señales cambian, el campo se actualiza y la prioridad puede desplazarse hacia otras regiones.

**Este ejemplo demuestra solamente la semántica pretendida**, no un beneficio de rendimiento, corrección adicional ni una característica ya implementada.

---

## 6. Definiciones pendientes — agenda formal de investigación

A continuación se registran **15 decisiones abiertas**. Cada una tiene una pregunta formulada para investigación, una decisión exigible, un producto verificable y un estado inicial. Las prioridades distinguen bloqueos de implementación de extensiones opcionales.

### Área A — Representación matemática y geométrica

#### CRC-P01. Dominio espacial y medida

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿qué dominio medible \((\Omega,\mu)\) representa adecuadamente las entidades computacionales de Trinity: superficie, volumen, dominio discreto o combinación explícita?
- **Decisiones necesarias:** dimensión; sistema de coordenadas; medida; granularidad; transformación local/global; tratamiento de fronteras y niveles recursivos.
- **Producto requerido:** especificación formal de \(\Omega\), \(\mu\) y sus transformaciones.
- **Aceptación:** cálculo reproducible de masas regionales sin depender de la resolución de visualización ni introducir sesgos geométricos no deseados.

#### CRC-P02. Correspondencia entre trabajo y geometría

- **Estado:** [PENDIENTE] · **Prioridad:** **bloqueante principal**.
- **Pregunta de investigación:** ¿cómo representar un problema computacional arbitrario como tareas, datos y relaciones asociados a regiones sin perder semántica ni introducir correspondencias artificiales que no aporten información?
- **Decisiones necesarias:** identidad de tarea; identidad geométrica; asignaciones uno-a-uno, uno-a-varios y varios-a-uno; ubicación de datos; kernels o celdas; relación con dependencias.
- **Producto requerido:** contrato de mapeo \(K_j\) o equivalente discreto y al menos dos ejemplos de problema con semántica diferente.
- **Aceptación:** trazabilidad de cada contribución del campo hasta una tarea/dato y preservación de unicidad contable ante duplicados o múltiples instancias.

#### CRC-P03. Agregación, intersecciones y linajes

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿cómo repartir y agregar relevancia en esferas solapadas y jerarquías recursivas sin duplicar contribuciones y sin confundir instancia con esfera geométrica única?
- **Decisiones necesarias:** partición de responsabilidad; tratamiento de intersecciones; reducción madre–hijas; propagación; identidad y linaje.
- **Producto requerido:** reglas de agregación y casos de prueba para superposición, coincidencia geométrica y múltiples niveles.
- **Aceptación:** invariantes de conservación contable o reglas alternativas explícitas, comprobadas con casos adversarios.

### Área B — Semántica de relevancia

#### CRC-P04. Definición operacional de relevancia

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿qué propiedad medible resume \(R\), qué diferencia a una región relevante de una costosa y qué implica un valor nulo?
- **Decisiones necesarias:** interpretación; escala; horizonte temporal; comparabilidad; significado de ausencia de datos.
- **Producto requerido:** definición operacional con contraejemplos.
- **Aceptación:** expertos o pruebas automatizadas clasifican coherentemente situaciones con alta criticidad, alta carga, alto error y baja utilidad.

#### CRC-P05. Señales y estimadores observables

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿qué señales disponibles permiten estimar incertidumbre, criticidad y beneficio esperado con un coste menor que la ganancia potencial de utilizarlas?
- **Decisiones necesarias:** fuentes; periodicidad; sesgo; errores; ausencia de métricas; costes de instrumentación.
- **Producto requerido:** diccionario de variables con fórmula, unidad/escala, procedencia y criterio de calidad.
- **Aceptación:** valores reproducibles en pruebas deterministas y cuantificación del coste del estimador.

#### CRC-P06. Composición, pesos y calibración

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿qué combinación de indicadores produce una relevancia útil y robusta sin favorecer artificialmente problemas o regiones por cambios de escala?
- **Decisiones necesarias:** normalización; agregación lineal o no lineal; parámetros; calibración; actualización de pesos; análisis de sensibilidad.
- **Producto requerido:** función \(s_j\) versionada, con rangos y manejo de valores extremos.
- **Aceptación:** pruebas de sensibilidad y ablación de cada indicador, comparadas con políticas convencionales.

### Área C — Dinámica y organización

#### CRC-P07. Reglas de evolución temporal

- **Estado:** [PENDIENTE] · **Prioridad:** alta.
- **Pregunta de investigación:** ¿cómo actualizar \(R\) ante eventos, resultados y cambios topológicos sin oscilaciones, valores obsoletos o condiciones de carrera?
- **Decisiones necesarias:** tiempos lógicos; lotes/eventos; \(\lambda\); caducidad; consistencia de snapshots; estabilidad e histéresis.
- **Producto requerido:** máquina de estados o contrato de actualización con pruebas de concurrencia.
- **Aceptación:** convergencia o acotación bajo escenarios definidos y ausencia de actualización infinita sin eventos nuevos.

#### CRC-P08. Política de asignación de recursos

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante para la ejecución adaptativa.
- **Pregunta de investigación:** ¿cómo traducir relevancia regional en decisiones que respeten elegibilidad, costes, disponibilidad y equidad?
- **Decisiones necesarias:** puntuación por tarea; presupuesto de CPU/GPU/memoria; tareas bloqueadas; desempates; prevención de inanición; política de respaldo.
- **Producto requerido:** algoritmo de planificación y contrato con SID.
- **Aceptación:** ninguna tarea ejecutada sin autorización; resultados equivalentes; pruebas de ausencia de inanición según las hipótesis del planificador.

#### CRC-P09. Adaptación recursiva y resolución

- **Estado:** [PENDIENTE] · **Prioridad:** posterior al MVP de planificación.
- **Pregunta de investigación:** ¿cuándo el incremento localizado de resolución o capacidad compensa el coste de reorganizar la jerarquía recursiva?
- **Decisiones necesarias:** umbrales; límites; presupuesto; estados transferibles; condiciones para crear/activar/desactivar unidades autorizadas.
- **Producto requerido:** política de adaptación compatible con la geometría existente.
- **Aceptación:** corrección conservada y beneficio medible frente a geometría fija, neto de reorganización.

#### CRC-P10. Propagación y comunicación entre regiones

- **Estado:** [PENDIENTE] · **Prioridad:** alta.
- **Pregunta de investigación:** ¿qué información sobre relevancia debe propagarse entre regiones, a través de qué relaciones, con qué dirección y con qué garantías de terminación?
- **Decisiones necesarias:** mensajes/eventos; latencia; reglas entre dependencias vs intersecciones; deduplicación; consistencia; límites de propagación.
- **Producto requerido:** protocolo de actualización y comunicación, sin interferir con los mensajes vigentes de Trinity.
- **Aceptación:** no aparición de ciclos artificiales, contabilización correcta y trazas reproducibles de actualización.

### Área D — Extensiones probabilísticas y complejas

#### CRC-P11. Normalización y distribución probabilística

- **Estado:** [PENDIENTE] · **Prioridad:** opcional, posterior a la semántica básica.
- **Pregunta de investigación:** ¿para qué decisiones aporta valor una distribución normalizada de relevancia frente a puntuaciones no probabilísticas?
- **Decisiones necesarias:** significado de la probabilidad; tratamiento de \(Z=0\); muestreo; calibración y cobertura; interacción con dependencia/elegibilidad.
- **Producto requerido:** modelo probabilístico con interpretación operacional clara.
- **Aceptación:** muestras y decisiones consistentes con la distribución declarada, más evidencia de valor frente a selección determinista.

#### CRC-P12. Campo complejo y posible relación cuántica

- **Estado:** [PENDIENTE] · **Prioridad:** exploratoria.
- **Pregunta de investigación:** ¿hay una variable computacional con fase y amplitud cuya representación en \(\mathbb C\) mejore la descripción o los algoritmos frente a un campo real?
- **Decisiones necesarias:** significado de fase; operadores; condiciones de evolución; vínculo, si lo hay, con espacios de Hilbert, normalización y observables.
- **Producto requerido:** formulación separada con ejemplo donde la fase tenga una función verificable.
- **Aceptación:** demostración matemática o experimental de utilidad. **La semejanza con la esfera de Bloch no basta** para afirmar comportamiento cuántico.

### Área E — Garantías y evidencia

#### CRC-P13. Invariantes y corrección

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante.
- **Pregunta de investigación:** ¿qué invariantes de Trinity y SID deben permanecer intactos bajo cualquier decisión guiada por CRC?
- **Decisiones necesarias:** unicidad de productores; orden/dependencias; identidad/linajes; no duplicación; recuperación; determinismo y registro de decisiones.
- **Producto requerido:** matriz de invariantes y pruebas de regresión, propiedad y escenarios adversarios.
- **Aceptación:** cero violaciones de invariantes en la batería definida y equivalencia de resultados dentro de tolerancias documentadas.

#### CRC-P14. Complejidad, sobrecarga y escalabilidad

- **Estado:** [PENDIENTE] · **Prioridad:** alta.
- **Pregunta de investigación:** ¿cuál es el coste total de crear, mantener, integrar, consultar y comunicar el campo al escalar tareas, regiones y niveles?
- **Decisiones necesarias:** estructuras de datos; resolución; complejidad; memoria; frecuencia de actualización; comunicación; cachés.
- **Producto requerido:** modelo de costes más mediciones instrumentadas.
- **Aceptación:** descomposición medible del tiempo total y de memoria; identificación del umbral donde el CRC deja de compensar.

#### CRC-P15. Diseño experimental y controles

- **Estado:** [PENDIENTE] · **Prioridad:** bloqueante para cualquier afirmación de ventaja.
- **Pregunta de investigación:** ¿en qué familias de problemas y bajo qué presupuestos produce el CRC una mejora atribuible a la representación geométrica y no solo a una heurística de prioridad convencional?
- **Decisiones necesarias:** baselines; métricas; aleatoriedad; tamaños; igualdad de recursos; repetición; tolerancias; análisis de sensibilidad y ablaciones.
- **Producto requerido:** protocolo preregistrado de benchmarks y reporte reproducible.
- **Aceptación:** comparación de resultados correctos y de costes netos con controles equivalentes, incluyendo una versión **adaptativa no geométrica**.

---

## 7. Registro resumido de decisiones

| ID | Aspecto | Prioridad sugerida | Fase | Estado inicial |
|---|---|---|---|---|
| P01 | Dominio espacial y medida | Bloqueante | I | Pendiente |
| P02 | Correspondencia tarea–región | Bloqueante principal | I | Pendiente |
| P03 | Intersecciones y agregación | Bloqueante | I | Pendiente |
| P04 | Significado de relevancia | Bloqueante | I | Pendiente |
| P05 | Indicadores observables | Bloqueante | I | Pendiente |
| P06 | Composición y calibración | Bloqueante | I | Pendiente |
| P07 | Actualización temporal | Alta | II | Pendiente |
| P08 | Planificador y recursos | Bloqueante | II | Pendiente |
| P09 | Adaptación recursiva | Posterior | III–IV | Pendiente |
| P10 | Propagación y comunicación | Alta | II | Pendiente |
| P11 | Semántica probabilística | Opcional | IV | Pendiente |
| P12 | Extensión compleja | Exploratoria | IV | Pendiente |
| P13 | Invariantes y corrección | Bloqueante | II | Pendiente |
| P14 | Costes y escalabilidad | Alta | III | Pendiente |
| P15 | Controles y validación | Bloqueante | III | Pendiente |

**Convención:** «pendiente» no significa que no exista trabajo relacionado en Trinity, sino que estas decisiones **no han quedado resueltas ni conciliadas formalmente dentro de la propuesta CRC v0.1**.

---

## 8. Programa experimental propuesto

### E0 — Línea base y contratos

Definir un problema reproducible; enumerar tareas, dependencias, resultados esperados y semántica geométrica; registrar costes de ejecución sin CRC.

**Salida:** baseline verificable e invariantes de corrección.

### E1 — Campo sintético estático

Generar campos conocidos (uniforme, máximo único, varios máximos, fronteras e intersecciones) y comprobar su integración.

**Salida:** tests de normalización, conservación y estabilidad numérica.

### E2 — Señales vinculadas a tareas reales

Obtener \(s_j\) de señales observables, construir el campo y comprobar su rastreabilidad.

**Salida:** cadena auditable tarea → señal → posición → relevancia.

### E3 — Actualización dinámica

Introducir tareas concluidas, cambios de error, bloqueos y retrasos de información.

**Salida:** medición de latencia de actualización, oscilación y coste.

### E4 — Selección con dependencias

Aplicar la política a una colección de tareas listas definida por SID, incluyendo prioridades altas bloqueadas.

**Salida:** pruebas de elegibilidad, equidad y equivalencia de resultados.

### E5 — Comparaciones controladas

Con el mismo problema, recursos, tolerancias y conjunto de tareas:

1. Planificación uniforme o FIFO.
2. Planificación convencional basada en prioridades o criticidad.
3. Planificación adaptativa **sin geometría** utilizando las mismas señales.
4. Planificación CRC sobre Trinity con igual acceso a las señales.

**Salida:** evidencia que separe el beneficio de la heurística del beneficio atribuible a la estructura geométrica.

### E6 — Geometría fija frente a refinamiento

Solo después de E0–E5, comparar organización con geometría fija y adaptación recursiva legítima.

**Salida:** costo neto de refinamiento, frecuencia óptima y condiciones en las que no conviene refinar.

### E7 — Extensión probabilística o compleja (opcional)

Evaluar si el muestreo por relevancia, los armónicos esféricos o un campo complejo resuelven una necesidad demostrada por E0–E6.

**Salida:** evaluación autónoma; no se considera condición de éxito del CRC clásico.

### Métricas mínimas

- Tiempo total extremo a extremo: \(T_{\mathrm{total}}=T_{\mathrm{ejecución}}+T_{\mathrm{CRC}}+T_{\mathrm{comunicación}}+T_{\mathrm{reorganización}}\), con categorías no solapadas según la instrumentación.
- Tiempo de pared y CPU, latencia de planificación y número de actualizaciones.
- Memoria pico y memoria incremental atribuible al CRC.
- Calidad de resultado, residual/error y porcentaje de pruebas correctas.
- Utilización de recursos, paralelismo efectivo, espera por dependencias y equidad.
- Variabilidad entre ejecuciones y escalamiento con \(|\mathcal T|\), regiones y niveles.

Para un caso con tiempos comparables y resultados correctos:

\[
\mathrm{Ganancia\ neta}=\frac{T_{\mathrm{control}}-T_{\mathrm{CRC}}}{T_{\mathrm{control}}}.
\]

**Regla de interpretación:** una mejora por sí sola no basta si se obtiene mediante más recursos, tolerancias menos exigentes, datos distintos o un control artificialmente débil. También se deben comunicar resultados nulos o desfavorables.

---

## 9. Riesgos conocidos y mitigaciones propuestas

| Riesgo | Consecuencia | Mitigación a validar |
|---|---|---|
| Mapeo geométrico arbitrario | El campo solo representa prioridades preexistentes con sobrecarga adicional. | Comparar contra versión adaptativa no geométrica. |
| Doble conteo en intersecciones | Prioridades infladas y falsa conservación. | Partición de responsabilidad e identidad única de tareas. |
| Señales mal calibradas | Regiones prioritarias equivocadas. | Ablaciones, normalización y análisis de sensibilidad. |
| Actualizaciones excesivas | Sobrecarga y oscilaciones. | Periodicidad configurable, histéresis y presupuestos. |
| Tareas relevantes pero bloqueadas | Espera inútil o violación de dependencias. | Elegibilidad exclusivamente gobernada por SID. |
| Inanición de regiones de baja relevancia | Falta de progreso global. | Política explícita de equidad y pruebas de progreso. |
| Crecimiento recursivo excesivo | Aumento de memoria/comunicación. | Límites, estimación de beneficio marginal y reversibilidad. |
| Confundir CRC con un estado cuántico | Conclusiones físicas inválidas. | Separar rigurosamente campo real, campo complejo y modelo cuántico. |
| Optimizar solo tiempo de cómputo útil | Ignorar coste de planificar y mantener el campo. | Medir costo extremo a extremo. |

---

## 10. Arquitectura mínima del prototipo

**Implementación recomendada para comenzar: geometría existente + dominio discreto + señales clásicas + planificación sobre tareas elegibles.**

Componentes lógicos (no se prescribe lenguaje de programación):

```text
WorkRegistry
  - task_id, dependency_ids, state, cost_estimate

GeometryRegistry
  - sphere_instance_id, geometry_id, parent/lineage, memberships

RegionMapper
  - map(task_id) -> distribución de responsabilidad / región

SignalEstimator
  - estimate(task_id, snapshot) -> {U, D, G, C, calidad}

RelevanceField
  - rebuild_or_update(snapshot) -> valores regionales
  - aggregate(region_id) -> masa de relevancia

CRCPlanner
  - rank(eligible_tasks, field, resources) -> plan admisible

ExecutionLedger / SID
  - fuente de verdad de elegibilidad, dependencias y resultados

MetricsRecorder
  - coste CRC, tiempo total, memoria, decisiones y resultados
```

Pseudocódigo orientativo:

```python
while work_remains:
    snapshot = execution_state.snapshot()
    eligible = sid.get_eligible_tasks(snapshot)

    observations = estimate_signals(snapshot)
    field = crc.update(observations, mapping, geometry_snapshot)
    regional_mass = crc.aggregate(field)

    plan = planner.select(
        eligible_tasks=eligible,
        relevance=regional_mass,
        costs=observations.costs,
        resources=snapshot.available_resources,
    )

    assert set(plan.tasks).issubset(set(eligible))
    execute_and_record(plan)
```

**Nota:** el pseudocódigo no implementa concurrencia, atomicidad ni recuperación; sirve para fijar responsabilidades y orden lógico. Un prototipo real debe validar elegibilidad al momento efectivo de despacho cuando existan cambios concurrentes.

---

## 11. Plan de formalización y puertas de avance

### Fase I — Fundamentos (P01–P06)

**Meta:** una interpretación inequívoca de los datos sobre la geometría y un campo reproducible.

**Puerta de avance:** para cada tarea puede explicarse por qué aparece su contribución en determinada región y cómo se cuenta exactamente una vez.

### Fase II — Comportamiento e invariantes (P07, P08, P10, P13)

**Meta:** actualizaciones determinables y un planificador que respete SID.

**Puerta de avance:** no se modifican las garantías existentes; las pruebas de elegibilidad y de recuperación permanecen correctas.

### Fase III — Evaluación clásica (P14, P15; P09 en una segunda iteración)

**Meta:** conocer la ganancia neta —positiva, nula o negativa— en problemas de referencia.

**Puerta de avance:** comparadores equivalentes, medición integral de costes, reproducibilidad y registro de resultados adversos.

### Fase IV — Extensiones matemáticas (P11, P12)

**Meta:** estudiar normalización probabilística, representaciones espectrales y campos complejos solamente cuando exista una razón operacional clara.

**Puerta de avance:** un caso de uso que no quede explicado adecuadamente por el modelo clásico más simple.

---

## 12. Hipótesis falsables

**H1 — Priorización útil.** Para determinadas familias de problemas con relevancia espacial o dependencias no uniformes, una política CRC reduce tiempo total de ejecución frente a una planificación uniforme bajo recursos equivalentes.

**H2 — Valor geométrico incremental.** La utilización de la organización esférica recursiva aporta una mejora medible frente a una política adaptativa no geométrica que dispone de las mismas señales y recursos.

**H3 — Relevancia conservable.** Es posible agregar contribuciones en intersecciones y jerarquías sin duplicación contable y manteniendo la semántica de instancias y linajes.

**H4 — Compatibilidad de corrección.** Una política CRC puede alterar el orden de tareas elegibles sin violar las invariantes de SID ni alterar el resultado matemático permitido por el problema.

**H5 — Adaptación rentable.** Bajo condiciones identificables, el refinamiento/regulación regional produce una mejora superior al coste de reorganización.

**Condición de falsación útil:** si H2 falla de manera reproducible, ello indicaría que el beneficio de prioridad adaptativa, de existir, **no puede atribuirse a la geometría esférica** en los experimentos realizados. El resultado seguiría siendo informativo para Trinity.

---

## 13. Decisiones inmediatas recomendadas

La siguiente ronda de trabajo debería cerrar, en este orden:

1. **P02 + P01:** escoger un problema de prueba y precisar el mapeo tarea → región y el dominio medible.
2. **P04 + P05:** definir qué es relevancia para ese problema y cómo observarla con datos reales.
3. **P03:** establecer responsabilidad y conservación cuando las esferas se superponen.
4. **P06:** fijar un estimador sencillo y medible, con una baseline equivalente no geométrica.
5. **P13 + P08:** especificar la interfaz de solo lectura de SID y el comportamiento del planificador.
6. Solo después: estudiar actualizaciones complejas, refinamiento multinivel y extensiones probabilísticas.

### Pregunta fundacional

> **¿Cómo representar sobre la estructura geométrica recursiva de Trinity la distribución de relevancia de un problema computacional de modo que cada contribución tenga origen identificable, significado medible y efecto admisible sobre la asignación de recursos?**

Esta pregunta une la geometría con los datos, sin suponer que una distribución espacial bonita sea una representación correcta del problema.

---

## 14. Criterios de revisión documental

Para convertir esta **propuesta 0.1** en una **especificación adoptada**, hace falta:

- [ ] Contrastar definiciones geométricas con la especificación base vigente de Trinity.
- [ ] Revisar identidades, linajes, unicidad y límites recursivos contra su implementación actual.
- [ ] Contrastar la interfaz propuesta con la semántica real de SID y sus invariantes.
- [ ] Resolver los aspectos P01–P06 y P13 para el primer caso de prueba.
- [ ] Describir el caso de uso y el esquema de datos de prueba sin ambigüedades.
- [ ] Establecer el baseline no geométrico antes de medir mejoras.
- [ ] Documentar versión del código, hardware, seeds, tolerancias y metodología.
- [ ] Aprobar o rechazar formalmente cada hipótesis tras obtener evidencia.

### Posibles temas de investigación relacionados

Campos escalares sobre variedades; teoría de la medida; integración sobre superficies; particiones de la unidad; métodos adaptativos de refinamiento; estimadores de error; planificación de tareas en grafos de dependencias; análisis de camino crítico; teoría de decisión bajo incertidumbre; modelos de coste y scheduling; armónicos esféricos; computación cuántica sobre espacios de Hilbert (**solo como extensión conceptualmente separada**).

---

## Cierre

El **Campo de Relevancia Computacional** se plantea como una capa de interpretación y decisión dentro de Trinity. Su valor potencial reside en traducir propiedades observables del problema a una distribución regional y utilizar esa distribución para orientar el trabajo sin perder corrección.

La aportación que debe investigarse **no** es simplemente visualizar prioridades sobre esferas. Es demostrar si las relaciones geométricas, las intersecciones y la recursión pueden aportar una organización útil **más allá** de una política adaptativa convencional con la misma información.

**Estado final de esta versión:** propuesta formal preliminar con definiciones matemáticas candidatas, restricciones de integración, agenda de 15 cuestiones pendientes y protocolo de validación. **Sin resultados de rendimiento atribuidos al CRC.**
