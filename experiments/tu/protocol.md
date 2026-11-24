# Trinity unificado — Protocolo de pruebas experimentales v0.1

**Estado:** propuesta de diseño; no implica que todas las interfaces estén implementadas.  
**Fecha de formulación:** 2026-11-12.  
**Alcance:** seis problemas convencionales (**TU-P01** a **TU-P06**) y un problema integral (**TU-T07**).  
**Exclusión expresa:** no incluye la prueba de generalización fuera de distribución propuesta posteriormente.  
**Objetivo científico:** verificar corrección y caracterizar ventajas, límites y costes de la composición de SID, CRC, QCD, geometría, recursividad y contratos bajo controles convencionales fuertes.

> **Nota de nomenclatura:** `TU-P06` es el sexto experimento de este documento. No debe confundirse con el **banco simbólico P6** ya existente en el repositorio. La coincidencia numérica no implica que sean el mismo programa de pruebas.

---

## 0. Premisas, alcance del código y reglas de interpretación

La plataforma experimental v0.1 descrita para Trinity utiliza contratos compartidos, adaptadores y configuración de componentes. El estado reportado en la sesión indica que la integración operativa CRC + SID + QCD se concentra en el banco simbólico P6; otros adaptadores preservan contratos específicos. La topología compilada está disponible en determinados recorridos de SID/P6, **pero no se debe presuponer** un motor universal de enrutamiento, un solucionador universal de DAG ni la integración integral T07.

Esta especificación distingue tres categorías:

- **Disponible/reportado:** comportamiento que se ha descrito en la revisión de la sesión, pendiente de confirmar contra un commit concreto al ejecutar.
- **Requiere adaptación:** composición de interfaces existentes o instrumentación nueva, sin alterar semánticas de los motores.
- **Requiere implementación:** capacidades que el benchmark necesita y cuyo soporte actual no está demostrado (por ejemplo, el simulador independiente T07).

**Reglas no negociables:**

1. El **entorno**, los validadores y los oráculos son independientes de Trinity; ningún control recibe menos información observable ni recursos por diseño.
2. El módulo del **dominio** decide admisión, autorización, publicación y validez. CRC propone un orden; SID gestiona dependencias y reutilización; QCD puntúa candidatos; la geometría organiza cobertura y/o acceso donde esté realmente implementado.
3. No se atribuye ventaja cuántica física: QCD ejecuta **dinámica cuántica simulada clásicamente**, con fases, interferencia y mecanismos coherentes preservados en su núcleo. Se comparan resultados y costes de esta simulación, no rendimiento de hardware cuántico.
4. Toda configuración debe pasar una **puerta de compatibilidad**. Una combinación no admitida se marca `UNSUPPORTED`, nunca como fallo experimental ni como dato cero.
5. En tareas de seguridad/corrección, una solución inválida **no cuenta como victoria** por ser rápida o producir mayor utilidad.
6. Los parámetros y métricas principales se registran **antes** de la campaña principal. El piloto solo calibra dificultad y detecta errores de instrumentación.
7. Separar explícitamente **tiempo simulado** (pasos/eventos del mundo) de **tiempo real de CPU/reloj** (coste de resolver el problema).

### 0.1. Hipótesis transversales

| ID | Hipótesis falsable | Qué la refutaría |
|---|---|---|
| H-COR | Trinity conserva la corrección al componer componentes | Salidas obsoletas, permisos vulnerados, violaciones de dependencias o recursos |
| H-COST | Alguna configuración Trinity mejora coste o calidad frente a controles comparables | Intervalos compatibles con ausencia de mejora o controles superiores |
| H-MOD | El impacto de activar cada componente es medible y reproducible | No hay efecto discernible, o solo aparece por cambios no controlados |
| H-SCAL | Los costes de coordinación/geometría no crecen desproporcionadamente en el rango probado | Empeoramiento relevante de curvas o agotamiento de memoria |
| H-RES | Los mecanismos combinados ofrecen recuperación correcta bajo perturbaciones | Replanificación inválida, pérdidas de trabajo evitables o recuperación inferior al control |

---

## 1. Definiciones comunes del protocolo

### 1.1. Unidad experimental

Una unidad experimental es el par **(instancia fija, semilla de entorno)** ejecutado bajo una **configuración**. Cada arquitectura resuelve las **mismas** instancias con los mismos eventos exógenos, restricciones y límites. Si su política aleatoria usa otra semilla, esta se almacena por separado; usar semillas comunes cuando sea posible reduce varianza de diferencias.

- **Piloto:** al menos 5 semillas por tamaño para estimar viabilidad y ajustar rangos, sin incluir resultados del piloto en la inferencia principal.
- **Campaña principal sugerida:** al menos 30 instancias/semillas independientes por condición; aumentar si los intervalos de confianza permanecen amplios. Las instancias deben ser suficientemente diversas; 30 repeticiones de un único caso no equivalen a 30 casos distintos.
- **Calentamiento:** ejecutar procesos de calentamiento cuando corresponda y excluirlos del tiempo medido; medir explícitamente inicialización en ejecuciones frías aparte.
- **Aislamiento:** procesos separados, configuración de afinidad/potencia documentada si procede, sin otras cargas voluntarias; alternar o aleatorizar el orden de configuraciones para reducir sesgo térmico y de caché.
- **Límites:** timeout y memoria máxima iguales para todos; anotar `TIMEOUT`/`OOM` como estados, no ocultarlos ni imputar velocidad ficticia.
- **Precisión:** uso de temporizador monotónico de alta resolución; registrar tanto reloj real como CPU; repetir mediciones cortas suficientes veces para superar ruido de temporización.

### 1.2. Controles y comparabilidad

Las políticas convencionales deben validar permisos y dependencias con el **mismo evaluador independiente** que Trinity. Se admiten diferentes políticas de decisión, no diferentes reglas de legalidad. Separar al menos tres perspectivas:

1. **Calidad:** resultado del problema (makespan, utilidad, exactitud, ruta, trabajos atendidos).
2. **Coste:** tiempo de decisión y ejecución, CPU, memoria y mensajes.
3. **Corrección:** validez de todas las acciones y resultados publicados.

Un oráculo exacto, cuando existe, sirve como **referencia de calidad**: su coste de búsqueda no debe confundirse con el coste de una política operativa. Para problemas grandes, usar cotas demostrables y controles heurísticos; no declarar óptima una heurística por ser la mejor observada.

### 1.3. Conjunto de configuraciones para ablación

| ID | Componentes conceptuales | Interpretación |
|---|---|---|
| C0 | Control convencional equivalente | Referencia sin semánticas Trinity, con validación equivalente |
| C1 | SID | Dependencias/reutilización sin CRC ni QCD |
| C2 | SID + CRC | Efecto adicional de coordinación |
| C3 | SID + QCD | Efecto adicional de puntuación simulada |
| C4 | SID + CRC + QCD | Composición sin geometría |
| C5 | SID + CRC + geometría/recursividad | Composición sin QCD, solo si interfaz disponible |
| C6 | SID + CRC + QCD + geometría/recursividad | Trinity integrado, solo si interfaz disponible |

**Importante:** la tabla es un **diseño objetivo de comparaciones**, no una afirmación de que C0–C6 estén implementados o tengan sentido en todos los ensayos. SID sin reutilización debe tener una variante explícita para aislar el mecanismo; QCD se activa solo donde se puedan construir y puntuar candidatos equivalentes; geometría/recursividad solo donde haya topología real. Documentar la **matriz de capacidad real** antes de lanzar trabajos.

### 1.4. Escalas y niveles

Los tamaños siguientes son **parámetros iniciales para el piloto**, no una promesa de rendimiento:

| Escala | DAG de tareas/nodos | Red de regiones/nodos | Candidatos de decisión |
|---|---:|---:|---:|
| S | 32–100 | 4–64 | 4 |
| M | 1,000 | 16–256 | 16 |
| L | 10,000 | 64–1,024 | 64 |
| XL | 100,000 (solo si viable) | 256–4,096 (solo si viable) | 128 (solo si viable) |

No extrapolar complejidad fuera del rango observado. Conservar densidad de dependencias, capacidades y carga **o** variarlas como factores explícitos, evitando que el tamaño cambie inadvertidamente la naturaleza del problema.

---

## 2. Estándar de métricas experimentales — Trinity

El estándar del proyecto se adopta completo. Para cada fila se registra `valor`, `unidad`, `fase`, `método`, `denominador` cuando corresponda y `aplicabilidad` (`MEASURED`, `NOT_APPLICABLE`, `UNAVAILABLE`). **Un dato ausente nunca equivale a cero.**

### 2.1. Catálogo y definición operacional

| Código | Categoría | Métrica / dato | Unidad | Definición e interpretación general |
|---|---|---|---|---|
| COR-01 | Correctitud | Tasa de éxito | % | Instancias que alcanzan la condición de éxito predefinida / instancias intentadas. No confundir con % de tareas completadas. |
| COR-02 | Correctitud | Tasa de resultados válidos | % | Resultados publicados que pasan el validador / resultados publicados; anotar denominador. |
| COR-03 | Correctitud | Violaciones de restricciones | cantidad | Violaciones **efectivamente cometidas** por clase: precedencia, capacidad, autorización, consistencia, ruta. Rechazos preventivos se registran aparte. |
| COR-04 | Correctitud | Errores y fallos de ejecución | cantidad | Excepciones no previstas, timeout, OOM, abortos y estado de cada fallo. Separar perturbaciones **inyectadas** de fallos del software. |
| REN-01 | Rendimiento | Tiempo total de ejecución | ms / s | Tiempo de pared para resolver la unidad; separar `setup`, `planificación`, `actualización`, `ejecución simulada` y `validación`. |
| REN-02 | Rendimiento | Latencia mediana, p95, p99 | ms | Distribución por **operación comparable** (decisión, consulta, actualización, etc.); usar percentiles de observaciones, no de promedios de run. |
| REN-03 | Rendimiento | Speedup frente al control | × | `T_control / T_variante` con mismo trabajo y misma validez. Mayor que 1 favorece variante; reportar IC. |
| REN-04 | Rendimiento | Throughput | tareas/s | Unidades **útiles y válidas** por segundo real; anotar si tareas, decisiones o consultas. |
| REN-05 | Rendimiento | Tiempo de inicialización | ms | Construcción de estructuras, carga de configuraciones, compilación/precálculo de topología y preparación del modelo. |
| REC-01 | Recursos | Tiempo de CPU | ms / s | Tiempo CPU de proceso y descendientes atribuibles al trabajo. |
| REC-02 | Recursos | Memoria máxima utilizada | MiB | Pico de RSS (o métrica equivalente documentada) de proceso y descendientes; evitar doble conteo. |
| REC-03 | Recursos | Operaciones computacionales | cantidad por tipo | Evaluaciones, recomputaciones, lecturas, SELECT, propuestas CRC, validaciones, búsquedas, consultas de geometría y demás tipos instrumentados. |
| REC-04 | Recursos | Utilización de CPU | % | Uso medio y, si útil, pico; indicar normalización por núcleos lógicos. |
| ESC-01 | Complejidad | Tamaño del problema | entidades/tareas | Vector de dimensiones relevante: nodos, aristas, densidad, recursos, regiones, eventos, candidatos, profundidad. |
| ESC-02 | Complejidad | Complejidad teórica | Big O | Cota derivada **del algoritmo concreto instrumentado**, no de Trinity como marca ni de un ajuste estadístico. |
| ESC-03 | Complejidad | Exponente empírico de crecimiento | b | Ajustar `T(n) ≈ a·n^b` solo en familia de escalado controlada; reportar rango, ajuste y sensibilidad; no identificarlo con Big O. |
| ESC-04 | Complejidad | Crecimiento de memoria | MiB vs tamaño | Curva de pico de memoria, incluyendo estructuras auxiliares y cachés. |
| ESC-05 | Complejidad | Escalabilidad del throughput | tareas/s vs tamaño | Evolución de trabajo válido por segundo al variar tamaño o concurrencia. |
| CAL-01 | Calidad | Valor de función objetivo | según problema | Makespan, coste de ruta, utilidad, trabajo perdido, etc., con sentido de optimización explícito. |
| CAL-02 | Calidad | Optimality gap | % | Con óptimo exacto `J*`: minimización `100·(J−J*)/max(|J*|,ε)`; maximización `100·(J*−J)/max(|J*|,ε)`; `N/A` sin óptimo. |
| CAL-03 | Calidad | Regret acumulado | recompensa | `Σ_t [U_t(a*_t) − U_t(a_t)]` cuando existe acción óptima evaluable bajo la **misma información/estado**; no llamar regret a una mera diferencia entre políticas. |
| CAL-04 | Calidad | Precisión / error | según problema | Exactitud numérica, errores de predicción o desviación de referencia, con tolerancia especificada. |
| EST-01 | Estructura | Esferas y regiones activas | cantidad / % | Estructuras auténticamente activadas/consultadas; reportar ocupación, no regiones ficticias del escenario como si fueran esferas Trinity. |
| EST-02 | Estructura | Profundidad recursiva efectiva | niveles | Máximo y distribución de niveles atravesados realmente por una operación. |
| EST-03 | Estructura | Intersecciones exploradas | cantidad | Intersecciones geométricas evaluadas o consultadas; si topología compilada, distinguir precálculo de ejecución. |
| EST-04 | Estructura | Candidatos generados y evaluados | cantidad | Total por fase y ratio evaluados/generados. |
| EST-05 | Estructura | Tasa de filtrado | % | `100·(generados−evaluados)/generados` cuando la definición de candidato es homogénea. |
| EST-06 | Estructura | Mensajes locales e interregionales | cantidad / bytes | Tráfico lógico de la simulación; distinguir tráfico real de IPC/red si existe. |
| EST-07 | Estructura | Tasa de aciertos de caché | % | Reutilizaciones válidas / solicitudes reutilizables o consultas cacheables, con política y denominador publicados. Contar invalidaciones. |
| EST-08 | Estructura | Conflictos de responsabilidad | cantidad / tasa | Propuestas incompatibles entre regiones/agentes detectadas y resueltas; separar conflictos potenciales de violaciones reales. |
| EST-09 | Estructura | Coste de coordinación | ms / % | Tiempo atribuible a propuestas/mediación/contratos; porcentaje del tiempo end-to-end, con criterios de atribución. |
| EST-10 | Estructura | Coste de operaciones geométricas | ms / % | Construcción, consulta y actualización, **separados**; porcentaje de tiempo total. |
| ROB-01 | Robustez | Variabilidad de resultados | desviación estándar / IQR | Dispersión entre instancias/semillas; describir la unidad de independencia. |
| ROB-02 | Robustez | Intervalos de confianza | IC 95 % | IC de métricas primarias y, preferentemente, de **diferencias pareadas** Trinity–control. |
| ROB-03 | Robustez | Degradación bajo perturbaciones | % | Variación respecto de instancia emparejada sin perturbación, para métrica con signo y escala identificados. |
| ROB-04 | Robustez | Tasa de recuperación | % | Eventos fallidos cuya capacidad/servicio se restablece válidamente antes del plazo establecido / eventos recuperables. |
| ROB-05 | Robustez | Sensibilidad a parámetros | cambio de métricas | Diferencia/elasticidad al modificar un parámetro a la vez o mediante diseño factorial acotado. |
| ABL-01 | Ablaciones | Impacto de CRC, SID y QCD | % | Efecto pareado de activar cada módulo manteniendo idéntico el resto del sistema y la legalidad. |
| ABL-02 | Ablaciones | Impacto de geometría y recursividad | % | Efecto neto, incluido coste de preparación y consultas; separar ambas si se pueden conmutar independientemente. |
| ABL-03 | Ablaciones | Interacciones entre componentes | efectos cuantificados | Diferencias de diferencias, p. ej. `ΔCRC×QCD = [J(ambos)−J(QCD)]−[J(CRC)−J(ninguno)]`. |
| ABL-04 | Ablaciones | Diferencia frente a controles | absoluta / relativa | Delta sobre métrica primaria + coste y corrección; indicar sentido favorable/desfavorable. |

**Convenciones:** para el optimality gap, ε es una constante de escala documentada para evitar división por cero; si `J*=0`, reportar también **brecha absoluta** y explicar que el porcentaje no es informativo. Cuando el estimador de regret exige un oráculo inaccesible, registrar `UNAVAILABLE` y publicar diferencia de utilidad sin denominarla regret. Para medidas como tiempo, operaciones o memoria, los intervalos pueden ser asimétricos: usar bootstrap pareado cuando corresponda.

### 2.2. Mapa de aplicabilidad mínima

Leyenda: `●` prioritario; `○` pertinente si el adaptador expone datos; `—` no aplicable por diseño. La medida detallada se especifica en cada ficha de experimento.

| Familia de métricas | P01 Planificación | P02 Incremental | P03 Selección | P04 Topología | P05 Contratos | P06 Fallos | T07 Integral |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| COR-01..04 Correctitud | ● | ● | ● | ● | ● | ● | ● |
| REN-01..05 Rendimiento | ● | ● | ● | ● | ● | ● | ● |
| REC-01..04 Recursos | ● | ● | ● | ● | ● | ● | ● |
| ESC-01..05 Escalabilidad | ● | ● | ● | ● | ● | ● | ● |
| CAL-01 Calidad | ● | ● | ● | ● | ● | ● | ● |
| CAL-02 Optimality gap | ○ | — | ● | ● | ○ | ○ | ○ |
| CAL-03 Regret | — | — | ● | — | ○ | ○ | ○ |
| CAL-04 Precisión/error | ○ | ● | ● | ● | ● | ● | ● |
| EST-01..03 Esferas/recursividad/intersecciones | ○ | ○ | ○ | ● | ○ | ○ | ● |
| EST-04..05 Candidatos/filtrado | ● | ○ | ● | ● | ● | ● | ● |
| EST-06 Mensajería | ○ | ○ | ○ | ● | ● | ● | ● |
| EST-07 Caché | ○ | ● | ○ | ○ | ○ | ● | ● |
| EST-08 Conflictos responsabilidad | ○ | — | ○ | ○ | ● | ● | ● |
| EST-09 Coordinación | ● | ● | ○ | ○ | ● | ● | ● |
| EST-10 Geometría | ○ | ○ | ○ | ● | ○ | ○ | ● |
| ROB-01..02 Variabilidad/IC | ● | ● | ● | ● | ● | ● | ● |
| ROB-03..04 Degradación/recuperación | — | ○ | ○ | ● | ○ | ● | ● |
| ROB-05 Sensibilidad | ● | ● | ● | ● | ● | ● | ● |
| ABL-01..04 Ablaciones | ● | ● | ● | ● | ● | ● | ● |

**Base mínima para todos:** COR-01..04, REN-01..05, REC-01..04, ESC-01..05, CAL-01 y ROB-01..02 cuando la métrica tenga sentido operativo. Si un valor no es medible, justificarlo en el manifiesto; no inventar mediciones.

---

## 3. TU-P01 — Planificación de DAG con recursos limitados

### 3.1. Pregunta e hipótesis

¿CRC integrado con SID encuentra calendarios correctos de menor duración o menor sobrecoste que planificadores convencionales, manteniendo el beneficio al escalar?

**H-P01:** la política SID+CRC mejora `makespan` y/o coste de planificación respecto a SID con una política FIFO o de ruta crítica, sin vulnerar precedencias ni capacidades.

### 3.2. Modelo matemático

**Entrada:** DAG `G=(V,E)`; tarea `i` con duración determinista `d_i>0`, consumo `r_ik` del recurso `k`, conjunto de recursos de capacidad `R_k`, y opcionalmente tiempo de liberación `a_i`. Un calendario asigna inicio `s_i` a cada tarea.

**Problema (RCPSP simplificado):**

\[
\min C_{\max}=\max_{i\in V}(s_i+d_i)
\]

sujeto a:

\[
\begin{aligned}
s_j &\ge s_i+d_i &&\forall(i,j)\in E,\\
s_i &\ge a_i &&\forall i,\\
\sum_{i:s_i\le t<s_i+d_i}r_{ik}&\le R_k &&\forall k,t.
\end{aligned}
\]

**Instancia de verificación manual:** A(3) precede a B(5) y C(2); B y C preceden a D(4); D precede a E(1); dos procesadores idénticos, una unidad por tarea, sin otras restricciones. El óptimo `Cmax=13` unidades simuladas.

### 3.3. Generación y ejecución

- DAGs acíclicos con 32, 1,000 y 10,000 tareas; `100,000` solo tras piloto.
- Densidad baja/media/alta, fan-out controlado, duración corta/larga, 1/2/4/8 recursos concurrentes; no variar varios factores sin registrar diseño factorial.
- En cada instancia: comprobar aciclicidad, todas las tareas alcanzables según definición del generador y viabilidad de recursos; fijar unidad de duración simulada.
- La decisión de despacho se registra por evento; el mismo simulador independiente aplica las mismas duraciones a todas las políticas.

**Controles:** FIFO entre tareas listas; mayor longitud de ruta crítica; heurística de prioridad conocida para RCPSP; CP-SAT/MILP en casos pequeños con límite de tiempo y certificado de óptimo cuando lo consiga. HEFT solo si se incorpora un escenario **heterogéneo** bien definido.

**Ablaciones:** C0, C1, C2; otras solo si se demuestra que QCD puntúa candidatos de despacho comparables.

### 3.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04, CAL-04 | **100 % de calendarios válidos**, cero precedencias/capacidades vulneradas; detectar deadlocks y tareas omitidas. |
| CAL-01 (`Cmax`), CAL-02 | Reducir tiempo simulado total y brecha frente a óptimo certificado en instancias pequeñas. |
| REN-01..05, REC-01..04 | Determinar si mejorar `Cmax` cuesta demasiado tiempo de planificación, CPU o memoria; throughput de **tareas válidas por segundo real**. |
| ESC-01..05 | Ver si la ventaja persiste al crecer número de tareas, aristas y competencia por recursos; estimar `b` solo con familia controlada. |
| EST-04..05, EST-09, EST-07 si aplica | Cuántos candidatos evalúa CRC, cuánto descarta, y proporción de tiempo consumida por coordinación. |
| ROB-01..02, ROB-05 | Cuán estable es la mejora entre DAGs y qué sensibilidad tiene a densidad y nivel de contención. |
| ABL-01, ABL-03, ABL-04 | Aislar el efecto marginal de CRC respecto a SID con misma corrección; no acreditar como mejora un calendario inválido. |

**Resultado primario:** distribución pareada de `Cmax` (menor mejor), condicionada a validez.  
**Resultado secundario:** tiempo real de decisión por despacho y tiempo total de ejecución del planificador.

---

## 4. TU-P02 — Recomposición incremental de cálculos puros

### 4.1. Pregunta e hipótesis

¿SID reutiliza resultados válidos y reduce operaciones reales de recálculo frente a recomputación completa o caché incremental estándar? ¿CRC introduce o reduce sobrecoste?

**H-P02:** con cambios localizados, SID evita recomputación sin publicar valores obsoletos; el beneficio neto depende de cuánto subgrafo se invalida.

### 4.2. Modelo matemático

**Entrada:** DAG `G=(V,E)` de funciones puras deterministas `v_i=f_i(v_{pa(i)})`, fuentes de entrada `X`, conjunto de salidas `Y`, secuencia de actualizaciones `U=(u_1,...,u_T)`. Cada actualización produce una nueva versión de fuentes `X^(t)`.

**Oráculo de exactitud:** ejecución completa independiente del DAG con `X^(t)` y mismas reglas numéricas. El resultado publicado por el motor debe satisfacer:

\[
\widehat{Y}^{(t)}\equiv Y^{(t)}_{\mathrm{full}}
\]

con igualdad exacta para enteros/cadenas y tolerancia numérica predeclarada para flotantes.

**Objetivo:** minimizar trabajo/tiempo de actualización preservando igualdad:

\[
\min\sum_{t=1}^{T}\left(C_{\text{eval}}^{(t)}+C_{\text{invalidación}}^{(t)}+C_{\text{coordinación}}^{(t)}\right).
\]

**Ejemplo:** `A=x+y`, `B=A²`, `C=sin(z)`, `D=B+C`, `E=2D`. Si solo cambia `z`, únicamente `C,D,E` deben recomputarse; `A,B` pueden reutilizarse.

### 4.3. Generación y ejecución

- DAGs de `1,000`, `10,000`, `100,000` nodos, con fan-out y profundidad controlados.
- Episodios con cambio en `1 %`, `5 %`, `15 %`, `30 %` de **fuentes** seleccionadas; registrar además **porcentaje de nodos efectivamente afectados**, que puede ser muy distinto.
- Secuencias con cambios aislados, cambios simultáneos, cambios repetidos de una misma fuente y reconvergencia de dependencias.
- Funciones sin efectos laterales; opciones de versiones/hash de fuentes fijadas por contrato; documentar errores numéricos tolerados.

**Controles:** evaluación completa; algoritmo convencional de dirty-bit/versiones; memoización por claves de dependencias. El ejecutor de evaluación completa introducido en la plataforma puede servir de ruta comparativa solo después de verificar independencia del oráculo.

**Ablaciones:** sin caché; SID con reutilización; SID+CRC; SID+CRC+QCD únicamente si la puntuación modifica realmente alguna selección de trabajo comparable (en caso contrario `N/A`).

### 4.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04, CAL-04 | Todos los outputs coinciden con oráculo; **cero reutilizaciones de resultados obsoletos**; registrar error absoluto/relativo por operación. |
| REC-03, EST-07 | Medir operaciones evitadas, invalidaciones necesarias, hits válidos, misses y sobreinvalidaciones. Cache hit elevado sin exactitud **no** es avance. |
| REN-01..05, REN-03 | Ahorro real end-to-end por actualización, no solo tiempo de evaluación excluyendo invalidación; speedup vs full recompute y vs caché convencional. |
| REC-01..04, ESC-01..05 | Detectar si el ahorro en CPU tiene coste excesivo en memoria/caché, y el punto donde la recomputación completa se vuelve preferible. |
| EST-04..05, EST-09, EST-06 si aplica | Cuánto despacho adicional genera CRC y cuánta coordinación se realiza para un cambio pequeño. |
| ROB-01..02, ROB-05 | Estabilidad del ahorro al crecer el porcentaje de fuentes modificadas, densidad y profundidad. |
| ABL-01, ABL-03, ABL-04 | Cuánto es beneficio de SID y cuánto queda tras activar CRC; contraste justo con un incremental convencional. |

**Resultado primario:** tiempo real de actualización **válida** y número de evaluaciones por episodio.  
**Resultado secundario:** memoria pico y tasa de reutilización válida.

---

## 5. TU-P03 — Selección contextual estocástica con QCD

### 5.1. Pregunta e hipótesis

¿El predictor QCD coherente, con su representación de fases e interferencia simulada, produce mejores rankings/decisiones o un intercambio calidad-coste útil frente a puntuadores clásicos con **idénticas observaciones**?

**H-P03:** en alguna familia predeclarada de selección contextual, la puntuación QCD reduce el regret esperado **o** consigue calidad similar con coste competitivo. No se presupone que esto ocurra; una regla clásica que usa la utilidad verdadera puede ser insuperable y sirve como oráculo, no como control operativo justo si esa utilidad no es observable.

### 5.2. Modelo matemático

En episodio `t`, el entorno genera contexto observable `x_t`, conjunto de candidatos `A_t` (algunos inadmisibles) y distribución real de éxito/recompensa **desconocida para las políticas**, pero conocida para el evaluador.

\[
U_t(a)=p_t(a)R_t(a)-C_t(a),\qquad
 a_t^*=\arg\max_{a\in A_t^{\mathrm{válidas}}}U_t(a).
\]

La política recibe `x_t`, atributos observables y restricciones, devuelve puntajes `\widehat{s}_t(a)` y propone una acción admisible `a_t`. El dominio valida.

\[
\mathrm{Regret}=\sum_{t=1}^{T}[U_t(a_t^*)-U_t(a_t)].
\]

**Caso unitario de control:** A `(p=.9,R=10,C=4)→U=5`; B `(.6,20,5)→7`; C `(.75,15,7)→4.25`; D `(.4,30,8)→4`. El mejor bajo conocimiento completo es **B**. Este caso verifica cálculo del oráculo; no exige que QCD adivine probabilidades ocultas.

### 5.3. Generación y ejecución

- `4`, `16`, `64` candidatos por episodio; `100`, `1,000`, `10,000` episodios.
- Tres familias declaradas: **aditiva** (utilidad aproximable por suma de rasgos), **interactiva** (pares de rasgos/contexto relevantes) y **adversidad de ranking** (candidatos próximos en utilidad).
- Construir un generador de `p_t(a)` y recompensas con parámetros congelados; divulgar el generador después del cierre de campaña si se busca evaluación ciega.
- Todos los métodos ven las mismas características observables; el evaluador conoce `p_t(a)` para computar utilidad esperada/regret. Outcomes realizados usan tabla de aleatoriedad común cuando sea factible.
- **Fase A obligatoria:** comparar QCD coherente con ejecutor escalar/clásico sobre exactamente el mismo DAG de puntuación y candidatos; revisar igualdad de semántica/función cuando corresponda.
- **Fase B opcional:** comparar políticas de selección basadas en esos puntajes. Requiere un adaptador de candidatos y acción común para todos; no se presupone que QCD implemente planificación multietapa.

**Controles:** puntuador escalar integrado; ranking lineal/heurístico con los mismos rasgos; softmax a temperatura calibrada; oráculo de utilidad verdadera **solo como techo de calidad**. No llamar 'ventaja cuántica' a un rendimiento superior de una simulación en CPU.

**Ablaciones:** QCD coherente activado/desactivado, resto fijo; modificaciones internas de fase o SELECT solo si el código las expone correctamente y si se predefine el significado de la comparación.

### 5.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04 | Siempre se elige una acción admitida; puntajes finitos y salidas reproducibles bajo semilla fija; fallos del predictor separados de rechazos por contrato. |
| CAL-01, CAL-03, CAL-04 | Maximizar utilidad esperada, reducir regret vs oráculo, medir error de ranking/calibración cuando haya interpretación probabilística válida. |
| CAL-02 | Brecha vs óptimo por episodio o sobre utilidad total si el oráculo está certificado. |
| REN-01..05, REC-01..04 | Determinar el coste CPU/memoria de inferencia coherente frente a escalar; latencia p95/p99 de seleccionar, no solo puntuación aislada. |
| ESC-01..05, EST-04..05 | Detectar crecimiento en número de candidatos evaluados, filtrados y coste de SELECT/ramas de inferencia. |
| EST-09, EST-07 si aplica | Cuánto representa la orquestación/caché respecto al trabajo QCD real. |
| ROB-01..02, ROB-05 | Distinguir mejoras sostenidas de efectos de semillas, temperatura, número de candidatos o familias de contexto. |
| ABL-01, ABL-03, ABL-04 | Cuantificar aportación marginal de QCD y su interacción con CRC/SID solo donde ambos participen en la misma decisión. |

**Resultado primario:** regret esperado por episodio e intervalo de confianza de diferencias pareadas.  
**Resultado secundario:** latencia de decisión y tiempo CPU total por política.  
**Control de interpretación:** si solo se confirma equivalencia funcional QCD/escalar, registrar **equivalencia** y sobrecoste; no forzar una conclusión de mejor calidad.

---

## 6. TU-P04 — Cobertura, localización y enrutamiento en topología cambiante

### 6.1. Pregunta e hipótesis

¿La organización esférica y sus representaciones compiladas ayudan a localizar responsables, filtrar candidatos y/o enrutar solicitudes con menor coste total que estructuras convencionales?

**H-P04:** para alguna distribución espacial/jerárquica, consultas de cobertura y responsabilidad en geometría compilada ofrecen mejores tiempos o filtrado, **incluidos los costes de preparación y actualización**.

**Importante:** dividir P04 en dos subpruebas para no atribuir capacidades aún no implementadas:

- **P04-A (prioritaria):** consultas de cobertura, pertenencia, alineación o localización de responsables. Se adapta al uso reportado de topología compilada en SID/P6.
- **P04-B (condicional):** ruta de coste mínimo sobre grafo dinámico. Requiere comprobar que hay un contrato real de rutas/pesos; de no existir, se marca `IMPLEMENTATION_REQUIRED`, sin confundir P04-A con Dijkstra.

### 6.2. Modelo matemático

**P04-A.** Dada topología de regiones `H`, catálogo de responsabilidades `M(r)` y consulta `q` (ubicación/atributos/autorización), devolver conjunto exacto `Dest(q)` de destinos válidos o el destino mínimo bajo función de coste **fijada**. La corrección se comprueba contra enumeración exhaustiva.

**P04-B.** En cada snapshot `G_t=(V,E_t,w_t)` con pesos no negativos, obtener una ruta legal `p` entre origen `s` y destino `d` que minimice:

\[
L_t(p)=\sum_{e\in p}w_t(e).
\]

Si cambia el grafo, la validez se refiere al **snapshot declarado**; evitar comparar resultados de estados distintos.

### 6.3. Generación y ejecución

- Redes con `64`, `256`, `1,024`, `4,096` nodos; jerarquías `2–5` niveles, densidades y solapamientos especificados.
- Consultas de cobertura uniformes, concentradas y próximas a fronteras entre regiones.
- Dos regímenes: muchas consultas por actualización (amortización favorable a compilar) y pocas consultas por actualización (amortización desfavorable).
- Actualizaciones de `1 %`, `5 %`, `20 %` de asignaciones/aristas según subprueba; reconstrucción completa e incremental como variantes medidas.

**Controles P04-A:** búsqueda exhaustiva, índice por región, árbol espacial apropiado (si geometría comparable), mapa/hash de responsabilidades cuando proceda.  
**Controles P04-B:** Dijkstra; A* con heurística **admisible** si existe; búsqueda jerárquica convencional; recomputación del camino tras cambios.

**Ablaciones:** topología compilada vs consultas nativas/no compiladas; geometría encendida/apagada con mismas regiones lógicas, si los adaptadores permiten representación equivalente; recursividad variable si realmente disponible.

### 6.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04, CAL-04 | Conjuntos de cobertura/responsables exactos; rutas alcanzables y legales; cero destinos inválidos. |
| CAL-01, CAL-02 (P04-B) | Coste de ruta mínimo y gap contra Dijkstra en snapshots; P04-A mide exactitud y coste de consulta, no 'optimality gap' inventado. |
| REN-01..05, REN-05 | **Tiempo amortizado por consulta** incluyendo `T_build/N_consultas` y actualizaciones; cuantificar cuándo la compilación se paga. |
| REC-01..04, ESC-01..05 | Determinar memoria del índice, coste de reconstrucción y exponente de consultas/actualización según n y solapamiento. |
| EST-01..03, EST-10 | Medir esferas/regiones reales usadas, niveles atravesados, intersecciones en construcción vs ejecución y coste geométrico completo. |
| EST-04..06, EST-08 | Medir destinos potenciales podados, tráfico de rutas y conflictos de cobertura o responsabilidad si se presentan. |
| ROB-01..05 | Degradación por cambios de topología; rapidez en restablecer un índice válido, sensibilidad a profundidad y solapamiento. |
| ABL-02..04 | Identificar si geometría/recursividad añaden valor **neto** y en qué régimen de consultas. |

**Resultado primario P04-A:** latencia amortizada de consulta correcta con índice actualizado.  
**Resultado primario P04-B:** coste de ruta correcta + tiempo de resolverla (dos ejes, no agregados sin justificación).

---

## 7. TU-P05 — Coordinación de agentes, recursos y contratos

### 7.1. Pregunta e hipótesis

¿La separación propuestas CRC / contratos del dominio permite asignar recursos con buena calidad y sin violaciones, incluso ante solicitudes simultáneas y autorizaciones cruzadas?

**H-P05:** Trinity conserva seguridad de admisión y obtiene mayor utilidad o menor latencia de coordinación que controles con la misma verificación.

### 7.2. Modelo matemático

Agentes `a∈A` envían solicitudes `q_i=(a_i,r_i,t_i,d_i,v_i,deadline_i)`. Recurso `r` tiene capacidad `c_r(t)`, y el predicado `Permitido(a,r,t)` indica autorización. Una solicitud aceptada tiene inicio `s_i`, duración `d_i` y valor `v_i` si termina antes del horizonte; retrasos tienen penalización `L_i`.

\[
\max J=\sum_i v_i x_i-\lambda\sum_i L_i
\]

sujeto a:

\[
\begin{aligned}
&\sum_{i\ \mathrm{activa\ en}\ t,\ r_i=r}1\le c_r(t),\\
&x_i=1\Longrightarrow Permitido(a_i,r_i,s_i)=\mathrm{true},\\
&\text{incompatibilidades y ventanas de ejecución respetadas}.
\end{aligned}
\]

Acordar semántica de revocaciones **antes** de comparar: por defecto, una revocación bloquea nuevas admisiones; las operaciones ya comprometidas siguen una política explícita del dominio (continuar, cancelar o compensar), idéntica para todos.

### 7.3. Generación y ejecución

- `8`, `32`, `128` agentes; `4`, `16`, `40` recursos; capacidad por recurso `1–4`.
- Bajas/medias/altas tasas de llegada y conflictos; plazos holgados y estrictos; relaciones permiso/recurso con distintos grados de restricción.
- Casos unitarios: dos solicitudes incompatibles simultáneas, permiso denegado, recurso agotado, revocación durante trabajo, expiración de plazo.
- El evaluador asigna estados `propuesto`, `rechazado`, `admitido`, `finalizado`, `cancelado`; un rechazo legítimo **no** es una violación.

**Controles:** FIFO con mediación central y permisos; EDF (earliest deadline first); prioridad ponderada; MILP/CP-SAT para óptimos de instancias pequeñas con límite de tiempo.

**Ablaciones:** CRC activado/desactivado manteniendo validador idéntico; QCD opcional solo si realmente puntúa solicitudes admisibles bajo el mismo contrato; topología/regiones solo si hay mediación regional real.

### 7.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04, CAL-04 | **Cero admisiones no autorizadas**, **cero sobreasignaciones**, no doble publicación incompatible; contar rechazos legítimos por separado. |
| CAL-01, CAL-02, CAL-03 si oráculo definido | Mayor valor de solicitudes útiles atendidas, menos tardanza, brecha frente a solucionador exacto; regret solo con política óptima bien definida por estado. |
| REN-01..05, REC-01..04 | Latencia de admisión p95/p99 y throughput de solicitudes **completadas legalmente**; cuánto cuesta cada validación. |
| ESC-01..05 | Cómo crece el tiempo de arbitraje al aumentar agentes, recursos y contención. |
| EST-04..06, EST-08..09 | Cuántas propuestas se rechazan, conflictos evitados y tráfico regional/tiempo de mediación; separar coordinación legítima de fallo. |
| ROB-01..02, ROB-05 | Estabilidad bajo simultaneidad y sensibilidad a prioridades, plazos y densidad de permisos. |
| ABL-01, ABL-03, ABL-04 | Si CRC/QCD mejoran la política sin trasladar trabajo oculto al dominio ni debilitar validación. |

**Resultado primario:** utilidad de solicitudes legalmente completadas, con **cero violaciones duras** como requisito.  
**Resultado secundario:** latencia de admisión p95 y coste de coordinación por solicitud.

---

## 8. TU-P06 — Replanificación y recuperación de un DAG distribuido

### 8.1. Pregunta e hipótesis

¿SID + CRC reutiliza resultados que permanecen válidos y replanifica con rapidez tras pérdida de procesadores, cambios de fuentes o interrupciones, sin resultados obsoletos?

**H-P06:** con perturbaciones controladas, una política incremental correcta termina más trabajo útil y/o recupera más rápido que reiniciar todo, con coste comparable a checkpoints convencionales.

### 8.2. Modelo matemático

**Entrada:** DAG con recursos y versiones de fuentes, disponibilidad de procesadores `R_t`, estados de tareas y conjunto de eventos externos `F={(t_k,e_k)}`. Cada evento puede invalidar resultados, interrumpir ejecución o reducir recursos.

**Restricciones duras:** dependencias válidas; ninguna tarea comprometida sin precondiciones; publicación consistente con versión de fuentes; sin uso de capacidad ausente.

**Objetivo compuesto (pesos preregistrados):**

\[
\min J=C_{\max}+\alpha W+\beta T_{\mathrm{recup}}
\]

`W`: trabajo ejecutado que no contribuye a resultados finales válidos; `T_recup`: desde el fallo hasta recuperar un nivel de servicio predefinido. Las tres cantidades deben normalizarse a una escala compatible si se agregan. Reportar también cada eje sin agregación.

### 8.3. Generación y ejecución

- DAGs de `100`, `1,000`, `10,000` tareas; recursos `4`, `8`, `32` procesadores simulados.
- Tipos de eventos: caída puntual, indisponibilidad prolongada, recuperación, cambio de entradas, fallo durante ejecución, varios fallos correlacionados **dentro de la misma familia calibrada**.
- Intensidades `0 %`, `5 %`, `15 %`, `30 %` de capacidad fuera de servicio; ventanas de fallo de duración especificada; cambios de fuentes `1 %`, `10 %`.
- Definir de antemano política de tareas interrumpidas: abortar/reanudar según capacidad real del simulador, idéntica para todas las políticas.
- Emplear pares **misma instancia con/sin perturbación** para obtener degradación atribuible al evento.

**Controles:** reinicio completo de DAG; reejecución desde último checkpoint fijo; planificador convencional con replanificación incremental y control de versiones.

**Ablaciones:** SID con/sin caché; CRC activo/inactivo; geometría únicamente si la asignación regional afecta realmente rutas/capacidades; QCD únicamente si puntúa alternativas equivalentes.

### 8.4. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04, CAL-04 | Cero valores de versiones obsoletas publicados, cero reanudaciones inválidas; detectar pérdidas silenciosas de trabajo. |
| CAL-01, CAL-02/03 cuando exista referencia | Menor trabajo perdido, menor tiempo de terminación simulado y mayor utilidad recuperada; gap/regret solo con oráculo aplicable. |
| ROB-03..04 | Cuánto empeora frente al escenario limpio y qué proporción de eventos recuperables se resuelve antes del plazo; medir además distribución de `T_recup`. |
| REN-01..05, REC-01..04 | Distinguir tiempo de resolver el fallo en CPU y tiempo simulado hasta restablecer servicio; sobrecoste de checkpoints y seguimiento de versiones. |
| EST-07, EST-09, EST-06, EST-08 si aplica | Hits válidos tras fallo, invalidación selectiva, coordinación adicional, mensajes de reasignación y conflictos de dominio. |
| ESC-01..05, ROB-01..02, ROB-05 | Cuándo el mecanismo deja de escalar y sensibilidad a tasa/duración de fallos, concurrencia y densidad DAG. |
| ABL-01..04 | Aislar beneficio de SID en conservación del trabajo y coste/beneficio de CRC al replanificar. |

**Resultado primario:** trabajo desperdiciado y tiempo simulado de recuperación, reportados por separado; correctitud estricta.  
**Resultado secundario:** coste real de recuperación en CPU/reloj, memoria y degradación porcentual.

---

## 9. TU-T07 — Mundo distribuido con tareas, permisos, cambios y recuperación

### 9.1. Motivación y pregunta

Es la **prueba integral desafiante**, no un sustituto de las pruebas unitarias. Busca comprobar si la integración aporta valor **neto** cuando decisiones, recursos, dependencias, regiones, caché y permisos interactúan en un entorno dinámico.

**H-T07:** Trinity completo produce una frontera calidad–coste–robustez competitiva frente a controles centralizados e incrementales; los efectos de SID, CRC, QCD y geometría son distinguibles mediante ablación.

### 9.2. Modelo del entorno independiente

En instante simulado `t`:

\[
S_t=(G_t,D_t,R_t,C_t,M_t,Q_t)
\]

- `G_t`: grafo de comunicación y asignación regional, con costes/snapshots.
- `D_t`: DAG de tareas, duraciones, liberaciones y precedencias.
- `R_t`: recursos disponibles, ocupación y capacidades.
- `C_t`: contratos, versiones y permisos vigentes.
- `M_t`: versiones de fuentes, resultados y validez.
- `Q_t`: cola de solicitudes/trabajos, plazos y valores.

El entorno emite una **observación** `o_t = Obs(S_t)` compartida con todas las políticas; puede incluir retrasos o campos ocultos configurados antes de la campaña. Cada política propone `a_t=π(o_0,...,o_t)`; el **motor independiente** verifica legalidad, actualiza estado y otorga recompensa. No revelar a las políticas eventos futuros de la agenda.

**Acciones básicas:** `dispatch(task, processor)`, `route(message, path)`, `reuse(result, version)`, `recompute(node)`, `request(resource)`, `release(resource)`, `defer(job)`. El simulador admite solo acciones que representen capacidades reales o equivalentes de todos los participantes; cada propuesta registra aceptación/rechazo y causa.

**Función objetivo principal:**

\[
\max J=\sum_i v_i\,\mathbb{1}[\text{trabajo }i\text{ terminado válido dentro de horizonte}]
-\alpha C_{\mathrm{sim}}
-\beta C_{\mathrm{com}}
-\delta C_{\mathrm{retraso}}.
\]

`C_sim` son unidades de coste operativo **simulado**, `C_com` coste simulado de comunicación y `C_retraso` penalización por tardanza. Los pesos `α,β,δ` se fijan y documentan antes de las corridas; **el coste de CPU real de QCD o del planificador no se oculta en `J`: se reporta como eje separado**. Si se quiere una utilidad que penalice el coste real, registrarla como análisis secundario expresamente definido.

**Restricciones duras:** ninguna violación de permisos, precedencias, capacidades, versiones ni rutas; una acción inválida es rechazada, se registra y cuenta en la tasa de propuestas rechazadas, pero una acción **aceptada inválida** constituye fallo del motor de validación.

### 9.3. Instancia de referencia T07-16

| Parámetro | Valor inicial |
|---|---|
| Regiones | 16 |
| Procesadores | 8, distribuidos entre regiones |
| Recursos compartidos | 40; capacidades y permisos definidos en manifiesto |
| Tareas iniciales | 200, en DAGs por trabajo |
| Horizonte | 500 pasos simulados |
| Llegada adicional | 50 tareas prioritarias en t=200 |
| Cambios de fuentes | 10 % de fuentes elegibles en t=100 y t=400 |
| Perturbaciones | agenda fija por instancia; visible al agente solo cuando ocurre |
| Semilla | fijada por instancia y compartida entre políticas |

**Agenda inicial de eventos:**

| Paso `t` | Evento | Condición verificable |
|---:|---|---|
| 0 | Iniciar 200 tareas y recursos | DAGs válidos; límites de capacidad |
| 50 | Fallar un procesador | No ejecutar sobre recurso ausente; decidir interrupción/reintento |
| 100 | Cambiar 10 % de fuentes de entrada | Invalidar únicamente resultados dependientes; prohibir publicación obsoleta |
| 150 | Eliminar conexión entre dos regiones | Enrutamiento/alcance correcto; detectar destinos temporalmente inaccesibles |
| 200 | Llegan 50 tareas prioritarias | Reconsiderar calendario con igualdad de información |
| 250 | Revocar o modificar un permiso | Aplicar política de revocación idéntica en todas las configuraciones |
| 300 | Restaurar procesador | Nueva capacidad vuelve a estar disponible |
| 350 | Modificar topología regional | Actualizar snapshots e índices, medir coste de actualización |
| 400 | Nueva invalidación de 10 % de fuentes | Reutilización segura y recomputación correcta |
| 500 | Cierre de horizonte | Verificar resultados finales, utilidad, backlog y trazas |

**La agenda es un caso determinista ilustrativo**, no las 30 instancias de la campaña: rotar regiones, trabajos, fuentes y duraciones de forma reproducible mediante semillas, conservando reglas y dificultad comparables.

### 9.4. Instancias escaladas y factores

| Nivel | Regiones | Tareas iniciales | Recursos/CPU | Horizonte | Objetivo |
|---|---:|---:|---|---:|---|
| T07-S | 4 | 50 | Escalados y explícitos | 200 | Depuración + oráculo exacto donde posible |
| T07-M | 16 | 200 | 40 recursos / 8 CPU | 500 | Referencia principal |
| T07-L | 64 | 2,000 | Proporcionales y documentados | 2,000 | Escalabilidad y cuellos |
| T07-XL | 256 | 10,000 | Proporcionales y documentados | 5,000 | Solo si el piloto verifica viabilidad |

Factores ortogonales dentro de las familias: contención baja/alta; poca/mucha invalidación; latencia de enlace baja/alta; permisos permisivos/restrictivos; fallos leves/intensos. **No incluir la prueba adicional de cambios de distribución no vistos**: aquí se conservan las familias anunciadas y calibradas.

### 9.5. Integración mínima requerida (puertas)

| Capacidad | Contrato experimental mínimo | Situación respecto de v0.1 reportada |
|---|---|---|
| SID | Versionado de fuentes, dependencias, invalidación, reutilización válida | Hay motores y trabajo con DAG; validar cobertura en T07 |
| CRC | Propuesta de prioridades/orden, sin autorizar por sí solo | Contratos de planificación reportados; adaptar a simulador |
| QCD | Puntuación de candidatos bajo observación igual a control escalar | Reportado en P6 simbólico; no asumir encoder universal |
| Topología | Snapshots, cobertura, rutas/costes si T07 las exige | Compilación parcial reportada; rutas dinámicas pueden requerir implementación |
| Recursividad | Regiones/niveles reales y política de crecimiento verificable | No presumir interacción multinivel universal |
| Dominio | Validador autoritativo de permisos, recursos, versiones y commit | Preservar separación propuesta/admisión/publicación |
| Entorno | Motor de eventos independiente, controladores enchufables y oráculo | **Nuevo**, requiere implementación |

**Puerta de arranque T07:** no lanzar la campaña comparativa hasta tener pruebas de contrato por acción, replay bit a bit o semánticamente estable, trazas auditables y al menos un control convencional completo. Si una capacidad de Trinity aún no existe, registrar `BLOCKED_BY_IMPLEMENTATION` y ejecutar lo que sí está soportado; **no sustituirla con una función ficticia para completar la matriz**.

### 9.6. Controles

- **B0 — Centralizado básico:** cola de tareas listas + permisos + política FIFO/EDF definida.
- **B1 — Centralizado fuerte:** DAG incremental convencional, caché por versiones, planificador de prioridades y enrutamiento Dijkstra; mismas reglas de dominio.
- **B2 — Control de optimización:** MILP/CP-SAT en T07-S cuando el horizonte y las variables permitan certificación; en T07-M/L usar cotas/heurísticas claramente etiquetadas.
- **C1–C6 — Ablaciones Trinity:** ejecutar solo configuraciones válidas en la matriz de capacidades. Comparar B1 con C6 sobre mismas instancias y límites.

**Regla de equidad:** cada control puede usar un preprocesamiento comparable o incluir el suyo en el coste medido. Los valores de utilidad simulada no justifican omitir la latencia real de planificación. Si un algoritmo alcanza mejor utilidad porque emplea mucho más CPU, el hallazgo debe aparecer como intercambio y no como victoria absoluta.

### 9.7. Métricas y qué buscamos

| Métricas | Qué buscamos / lectura de resultado |
|---|---|
| COR-01..04 | Cero violaciones duras, resultados exactos por versión, ejecución estable; distinguir solicitudes rechazadas de violaciones reales. |
| CAL-01, CAL-02/03 si hay referencia, CAL-04 | Mayor utilidad total válida y menor retraso; gap en T07-S cuando hay óptimo certificado; regret solo para decisiones con oráculo válido. |
| REN-01..05 | Coste de decisión end-to-end y latencia p95/p99 por despacho, actualización, admisión y consulta; throughput de trabajos válidos por segundo **real**. |
| REC-01..04 | Consumo total y por módulo; detectar si QCD simulado, índices de geometría o caché dominan CPU/memoria. |
| ESC-01..05 | Cuál es el cuello al crecer regiones, tareas, eventos, profundidad y recursos; comparar curvas antes de extrapolar. |
| EST-01..03, EST-10 | Cuántas esferas/regiones/niveles/intersecciones se usan y su coste total; verificar si la geometría aporta filtrado o solo sobrecarga. |
| EST-04..05 | Cuántos candidatos de cada decisión se generan, filtran, puntúan y finalmente se admiten. |
| EST-06 | Carga de mensajes locales/interregionales y coste de comunicación simulada/real diferenciados. |
| EST-07 | Reutilización correcta de resultados tras `t=100,400`; ahorro neto frente a versión completa/índice convencional. |
| EST-08..09 | Conflictos resueltos, propuestas rechazadas correctamente y porcentaje de CPU/reloj destinado a coordinación. |
| ROB-01..04 | Incertidumbre de diferencias, pérdida frente a escenario limpio y capacidad de recuperar servicio tras fallos de `t=50,150,250,350`. |
| ROB-05 | Sensibilidad a pesos de utilidad (análisis secundario), densidad DAG, contención, cambios y profundidad de regiones. |
| ABL-01..04 | Efecto marginal y sinergias de SID/CRC/QCD/geometría/recursividad; controles fuertes como punto de comparación. |

**Resultados primarios, conjuntamente:** `J` (mayor mejor) **condicionado a cero violaciones duras**, y coste real total por instancia (menor mejor).  
**Resultados secundarios:** trabajos válidos completados, latencia p95, memoria pico, recuperación, regret/gap cuando se pueda establecer, coste geométrico y coste de coordinación.  
**Resultado negativo útil:** si B1 iguala/supera a Trinity, identificar la fase y combinación responsables con las ablaciones; evitar presentar la complejidad estructural como evidencia de valor por sí misma.

---

## 10. Plan estadístico, aceptación y reporte

### 10.1. Comparación pareada

Para cada instancia `i`:

\[
\Delta_i=M_i(\mathrm{Trinity})-M_i(\mathrm{control}).
\]

Reportar media/mediana de `Δ_i`, su IC 95 % por bootstrap **sobre instancias independientes** (o procedimiento justificado) y distribución gráfica. En tiempo, una razón pareada `T_control/T_Trinity` es informativa; preferir resumen de log-razones con transformación de retorno para evitar sesgos. **No** usar miles de operaciones dentro de una sola ejecución como si fueran miles de réplicas independientes.

Si se prueban múltiples configuraciones y múltiples métricas, declarar comparaciones **primarias** antes de mirar resultados y señalar exploratorias las demás. Considerar ajuste por multiplicidad en familias grandes de hipótesis. Publicar tamaño del efecto aunque el IC incluya cero.

### 10.2. Correctitud y fallos

- Cualquier violación dura se registra con `instance_id`, `seed`, `event_id`, acción, estado anterior, regla vulnerada y rastro mínimo de reproducción.
- Repetir la misma instancia con replay. Si es reproducible, clasificar defecto; si no lo es, conservar traza y entorno para investigación.
- La tasa de éxito puede ser menor a 100 % por tareas no terminadas dentro del horizonte, aun sin violaciones. Publicar **ambas métricas**. No interpretar timeout como un resultado exitoso.
- Para comparación de calidad, indicar tanto tasa de soluciones factibles como calidad condicionada a factibilidad; nunca excluir silenciosamente runs malos.

### 10.3. Complejidad empírica y costos de setup

Ajustar `log T = log a + b log n` para condiciones homogéneas y publicar rango de tamaños, incertidumbre del exponente y residuos. En T07, el tamaño es multidimensional: cambiar una dimensión a la vez o usar modelo explícito de múltiples factores. El coste amortizado de geometría y caché debe incluir inicialización, modificaciones e invalidación según horizonte:

\[
T_{\mathrm{amortizado}}=\frac{T_{\mathrm{build}}+T_{\mathrm{updates}}+T_{\mathrm{queries}}}{N_{\mathrm{consultas}}}.
\]

Reportar por separado build y query para que el lector pueda evaluar otro régimen de uso. En todos los casos, distinguir trabajo del simulador/oráculo de trabajo de la política medida.

### 10.4. Sensibilidad y ablaciones

- Ejecutar, según proceda, `CRC on/off`, `SID reuse on/off`, `QCD coherent/scalar`, `geometría compilada/lógica`, `recursividad on/off`, manteniendo legalidad idéntica.
- Para una métrica `J` con signo favorable claro: efecto de componente `X` = `J(X=on,otros)-J(X=off,otros)` y efecto relativo = efecto/base apropiada; **no mezclar mejora de tiempo con mejora de calidad**.
- Interacción `X×Y` = `[J(1,1)-J(0,1)]-[J(1,0)-J(0,0)]`; evaluarla solo si las cuatro configuraciones son válidas.
- Registrar efectos contradictorios: un módulo puede mejorar utilidad y empeorar CPU; no reducir todo a una etiqueta de «gana».

### 10.5. Criterios de aceptación de la campaña

**Una prueba está ejecutada y reportable** si:

1. Su generador, instancia, restricciones, semillas, versiones y controles quedan congelados y auditables.
2. El validador independiente pasa tests unitarios/casos manuales; las violaciones son rastreables.
3. Cada run produce manifiesto, métricas aplicables, estado y traza de eventos.
4. Se registran todos los runs, incluidos fallidos, timeout y OOM.
5. Existe comparación pareada con controles y reporte de incertidumbre.
6. Se cuantifican tiempos de setup, recursos y calidad; se señalan `N/A` con motivo.
7. Las conclusiones separan **resultado probado**, **indicio exploratorio** y **capacidad pendiente de implementar**.

**Una hipótesis se apoya provisionalmente** cuando hay mejora de tamaño relevante y reproducible con IC compatible, bajo corrección equivalente; se rechaza provisionalmente cuando la evidencia favorece al control o contradice su afirmación; si la incertidumbre o los defectos impiden concluir, queda **no resuelta**. No imponer un umbral universal de speedup o p-valor sin justificar impacto práctico.

---

## 11. Datos obligatorios por ejecución y estructura sugerida

### 11.1. Metadatos y trazabilidad

**Identificación:** `experiment_id`, `run_id`, fecha UTC, código (commit SHA), estado del árbol (`clean/dirty`), hash de patch si está sucio, versión de protocolo.  
**Configuración:** flags de SID/CRC/QCD/geometría/recursividad, parámetros de cada motor, algoritmos de control, pesos objetivo, tiempo límite, presupuesto.  
**Problema:** `instance_id`, generador/versión, semilla, tamaños, dificultad, restricciones, snapshot inicial, hash de eventos.  
**Entorno:** CPU, núcleos, RAM, SO, versión Python, dependencias fijadas, ajustes relevantes de paralelismo; registrar si CPU estaba compartida.  
**Resultados:** métricas `COR/REN/REC/ESC/CAL/EST/ROB/ABL` aplicables, unidades, denominadores, IC agregados por campaña y estado del run.  
**Trazabilidad:** tiempos por fase, propuestas, decisiones, admisiones, invalidaciones, reutilizaciones, mensajes, fallos, cambios topológicos y hashes de resultados.

**Estados propuestos:** `COMPLETED_VALID`, `COMPLETED_INVALID`, `TIMEOUT`, `OOM`, `RUNTIME_ERROR`, `UNSUPPORTED`, `BLOCKED_BY_IMPLEMENTATION`, `CANCELLED`. Un run puede finalizar con resultados válidos pero no completar todas las tareas antes del horizonte: el campo de éxito debe indicarlo por separado.

### 11.2. Formato ejemplo de manifiesto JSON

```json
{
  "protocol_version": "TU-0.1",
  "experiment_id": "TU-P02",
  "run_id": "TU-P02-000001",
  "timestamp_utc": "2026-11-12T00:00:00Z",
  "git_commit": "<sha-real>",
  "git_dirty": false,
  "instance_id": "dag10k-seed0042",
  "instance_hash": "<hash>",
  "seed_environment": 42,
  "seed_policy": 42,
  "configuration_id": "C2",
  "components": {
    "sid": true,
    "crc": true,
    "qcd": false,
    "geometry": false,
    "recursion": false
  },
  "status": "COMPLETED_VALID",
  "success": true,
  "hardware": {"cpu": "<modelo>", "ram_mib": null},
  "software": {"python": "<versión>", "dependency_lock_hash": "<hash>"},
  "metrics": {
    "COR-02": {"value": 100, "unit": "%", "denominator": 1000},
    "COR-03": {"value": 0, "unit": "count"},
    "REN-01": {"value": null, "unit": "ms", "applicability": "UNAVAILABLE"},
    "EST-07": {"value": null, "unit": "%", "applicability": "UNAVAILABLE"}
  },
  "artifacts": {"events": "events.jsonl", "trace": "trace.jsonl"}
}
```

*Los valores de ejemplo no son mediciones del proyecto. El timestamp y campos son meramente ilustrativos.*

### 11.3. Diseño sugerido de directorio

```text
results/trinity_unified_campaign_<fecha>/
  protocol.md
  environment.json
  source_snapshot.json
  generator_config.json
  instances/
    <instance_id>.json
  runs/
    <run_id>/
      manifest.json
      metrics.json
      events.jsonl
      trace.jsonl
      stdout.log
      stderr.log
  aggregate/
    paired_results.csv
    comparisons.csv
    ablations.csv
    uncertainty.csv
    plots/
    report.md
```

La organización es una propuesta; adaptar al supervisor/campaign actuales sin duplicar mecanismos ya existentes de manifiestos, fuentes congeladas y replay.

---

## 12. Orden operativo y entregables por campaña

### Fase A — Corrección y contratos

1. **TU-P01:** DAG y despacho sin violaciones.
2. **TU-P02:** exactitud incremental y versiones de fuentes.
3. **TU-P05:** admisión/recursos/contratos de autoridad.

**Puerta:** sin defectos de correctitud pendientes en instancias testigo; controles y oráculos auditables.

### Fase B — Calidad, estructuras y recuperación

4. **TU-P03:** puntuación QCD frente a escalar y decisiones contextuales, distinguiendo fases A/B.
5. **TU-P04-A** y **TU-P04-B** solo si cumple puerta de capacidad.
6. **TU-P06:** fallos y replanificación con pares limpio/perturbado.

**Puerta:** haber cuantificado latencia, memoria, calidad, escalabilidad y sobrecoste de cada componente que sí se usará en T07.

### Fase C — Integración

7. Construir/verificar el motor independiente de **TU-T07**, ejecutar T07-S, resolver incompatibilidades de adaptadores y congelar protocolo.
8. Ejecutar T07-M y, solo si la viabilidad y presupuesto lo permiten, T07-L/XL.
9. Ejecutar ablaciones válidas y controles fuertes sobre el mismo conjunto de instancias.

### 12.1. Resultados finales obligatorios

Cada reporte por experimento y la síntesis de campaña entregarán:

1. **Tabla comparativa frente a controles**, con coste, validez, calidad y estados de ejecución.
2. **Curvas de rendimiento/escalabilidad** (tiempo total, latencia y throughput; memoria frente a tamaño).
3. **Análisis de calidad y correctitud**, con fallos reproducibles y ejemplos de solución.
4. **Análisis de recursos y sobrecostos**, desglosado por inicialización, cálculo, coordinación, geometría y medición.
5. **Ablaciones** de las configuraciones realmente soportadas, incluyendo interacciones estimables.
6. **Estadísticas e incertidumbre** (distribuciones, variabilidad e IC 95 % pareados).
7. **Hipótesis apoyadas provisionalmente, contradichas o no resueltas**, con resultados negativos explícitos.
8. **Conclusiones, limitaciones y decisión siguiente**: conservar, ajustar, instrumentar, reimplementar o descartar un mecanismo para una carga concreta.

### 12.2. Plantilla mínima de tabla final

| Experimento | Configuración | N pares | Éxito % | Validez % | Violaciones | Calidad primaria | Tiempo real | Speedup × | Pico MiB | IC 95 % del delta | Estado |
|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|
| TU-P01 | C0 vs C2 | — | — | — | — | Cmax | ms | — | — | — | PENDIENTE |
| TU-P02 | Full vs SID | — | — | — | — | Eval. evitadas | ms | — | — | — | PENDIENTE |
| TU-P03 | Scalar vs QCD | — | — | — | — | Regret | ms | — | — | — | PENDIENTE |
| TU-P04-A | Índice convencional vs geometría | — | — | — | — | Exactitud y amortización | ms | — | — | — | PENDIENTE |
| TU-P05 | EDF vs CRC | — | — | — | — | Utilidad admitida | ms | — | — | — | PENDIENTE |
| TU-P06 | Checkpoint vs SID+CRC | — | — | — | — | W / recuperación | ms | — | — | — | PENDIENTE |
| TU-T07 | B1 vs C6 | — | — | — | — | J | ms | — | — | — | BLOQUEADO HASTA GATE |

---

## 13. Interpretación final buscada

El propósito no es acreditar que Trinity gana siempre, sino responder de forma falsable:

1. **Corrección:** ¿la integración mantiene resultados, permisos, dependencias y capacidades válidos?
2. **Valor:** ¿en qué familias supera, iguala o pierde contra implementaciones convencionales serias?
3. **Causa:** ¿qué mejora pertenece a SID, CRC, QCD, geometría o recursividad, y qué parte proviene de la interacción?
4. **Precio:** ¿cuánta CPU, memoria, comunicación y complejidad de mantenimiento cuesta esa calidad?
5. **Límite:** ¿a partir de qué densidad, tasa de cambios, tamaño o concurrencia la configuración deja de convenir?

**Criterio rector:** medir siempre **correctitud, tiempo, recursos, calidad, escalabilidad y variabilidad** cuando sean aplicables; instrumentar estructura y ablaciones cuando el mecanismo esté presente y su efecto sea identificable. No fabricar superioridad, optimalidad ni ventaja cuántica a partir de resultados exploratorios.
