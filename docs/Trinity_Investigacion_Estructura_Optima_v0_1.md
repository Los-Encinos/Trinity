# Trinity: investigación de estructura, dependencias, relevancia y dinámica direccional

**Fecha:** 24 de octubre de 2026.  
**Objeto:** investigar las preguntas de `references/`, proponer respuestas condicionadas y definir una estructura evaluable.  
**Condición:** análisis de investigación; las decisiones recomendadas no modifican los documentos originales ni constituyen una arquitectura adoptada. Las comprobaciones nuevas son pequeñas verificaciones matemáticas, sin entrenamiento, benchmark de rendimiento ni hardware cuántico.

## 1. Resultado principal

La estructura mejor justificada por los documentos y por el código disponible es **un sistema de relaciones tipadas con geometría verificable, jerarquía de mundos, ejecución incremental mediante SID y políticas intercambiables de relevancia**. Conviene compilar esa estructura a representaciones dispersas para ejecutar. La dinámica cuántica debe disponer de un contrato propio: hay dos modelos cuánticos diferentes en las fuentes y no se pueden fusionar identificando sus estados.

La pregunta de optimalidad admite una respuesta precisa solamente después de fijar tarea, distribución de entradas, recursos y criterio de calidad. Con la evidencia actual se puede definir una **estructura candidata coherente y parsimoniosa**, pero no demostrar que sea la mejor en cualquier problema. Las esferas pueden aportar restricciones constructivas, simetrías y localidad; falta demostrar cuándo esas restricciones mejoran el coste o la generalización frente a representaciones equivalentes.

Los hallazgos decisivos son:

1. **La geometría debe generar información operacional identificable.** Si el campo o el operador utilizan únicamente atributos ya compilados a un grafo, ese grafo puede reproducirlos. La comparación pertinente incluye un control con esos mismos atributos.
2. **SID resuelve validez; CRC propone decisiones.** La relevancia no habilita dependencias, no permite mezclar revisiones y no certifica respuestas.
3. **La propuesta original y la direccional usan espacios de estados distintos.** Un cúbit por esfera produce un producto tensorial; un caminante distribuido entre esferas produce un espacio de posiciones cuya dimensión crece como el número de puertos. Una simulación pequeña del segundo no acredita las capacidades del primero.
4. **Una política de prioridad necesita una oportunidad real de mejorar.** En un único ejecutor que debe terminar el mismo conjunto de operaciones, ordenar de otra forma no reduce por sí mismo el trabajo total. Debe existir selección de trabajo, concurrencia efectiva, localidad de memoria, plazos o refinamiento útil.
5. **La contención no garantiza conectividad ni capacidad adicional.** Una hija puede ser geométricamente válida y no aportar una ruta nueva ni un operador útil.
6. **Los resultados históricos clásicos aconsejan reducir costes de coordinación.** Los informes v0.4 y v0.5–v0.6 no acreditan ventaja arquitectónica frente a sus controles; sí documentan corrección y mejoras entre versiones de Trinity.

## 2. Alcance y jerarquía de evidencia

### 2.1 Corpus principal completo

| ID | Documento | Papel en la investigación |
|---|---|---|
| R0 | [Procedencia](../references/README.md) y `SHA256SUMS` | Identidad del PDF, diferencia entre nombre de archivo y versión de portada. |
| R1 | [Propuesta original, 19 páginas](../references/Trinity_Propuesta_v0_1_1.pdf) | Intersecciones como soportes de operadores, caso ZZ de dos cúbits, generaciones y canales entre dimensiones. |
| R2 | [Esferas Cartesianas v2.0](../references/Esferas_Cartesianas_v2_0.md) | Semilla espacial, rotaciones, parametrización y criterios geométricos. |
| R3 | [Comportamiento v0.1](../references/Trinity_Comportamiento_v0_1.md) | Mundos, Tiers, genealogía, hijas regionales, mensajes, invariantes y OPEN-01–12. |
| R4 | [SID v0.1](../references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md) | Variables, autoridades, dependencias, épocas, manifiestos y reutilización. |
| R5 | [Campo de Relevancia Computacional](../references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md) | Campo real, mapeo tarea–región y CRC-P01–15. |
| R6 | [Concentración direccional cuántica](../references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md) | Paseo coherente, puertos, interferencia, aprendizaje y DD-01–10. |

Se extrajo el texto completo del PDF y se inspeccionaron visualmente las páginas físicas 9 y 15, relacionadas con operadores, coste y comparación. Las numeraciones impresas del PDF están desplazadas respecto a sus páginas físicas.

Como evidencia secundaria se consultaron el [roadmap](RESEARCH_ROADMAP.md), el [protocolo SID implementado](Trinity_Protocolo_SID_v0_1.md), los [resultados v0.4](Trinity_Resultado_Escalabilidad_v0_4.md) y los [resultados v0.5–v0.6](Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md). Las fuentes principales se leyeron como propuestas; los informes históricos se trataron como resultados reportados, sin repetir ni auditar íntegramente sus miles de mediciones.

### 2.2 Convenciones de este análisis

- **Documentado:** aparece explícitamente en una fuente local.
- **Derivado:** consecuencia matemática de hipótesis escritas aquí; no implica novedad científica.
- **Comprobado:** ejecutado durante esta investigación, con alcance indicado.
- **Recomendado:** elección propuesta para cerrar una ambigüedad.
- **Abierto:** requiere experimento, prueba adicional o decisión de los autores.

El repositorio ya contenía cambios y archivos nuevos, incluidos SID y tres propuestas. Se investigó el árbol de trabajo efectivo. Los hashes del corpus y de los módulos examinados se conservan en la [evidencia numérica nueva](../artifacts/trinity_structure_research_v0_1.json). Un commit, por sí solo, no identifica ese estado.

## 3. Cómo se conectan realmente las propuestas

R2 proporciona coordenadas. R3 añade identidad, responsabilidades y cooperación. R4 convierte la cooperación en cálculos con entradas y resultados válidos. R5 estima dónde conviene dedicar recursos. R1 y R6 proponen dos maneras de asociar estados y transformaciones cuánticas a la estructura.

Esto forma una composición de contratos, no una cadena donde cada documento pruebe el siguiente. Una intersección no prueba una dependencia; una dependencia no crea un transporte; una prioridad no certifica una respuesta; una concentración probabilística no mide utilidad.

### 3.1 Modelo unificado recomendado

Definir una instancia finita:

\[
\mathfrak T=(V,\Gamma,\mathsf W,\mathsf P,\mathsf E,
\mathcal V,\mathcal F,\mathsf B,\mathsf L,\mathsf K,\Pi).
\]

| Objeto | Contenido | Regla esencial |
|---|---|---|
| \(V,\Gamma\) | Módulos y bolas con centro/radio | Identidad lógica separada de coincidencia espacial. |
| \(\mathsf W\) | Árbol de mundos y anfitrión primario | Tier derivado del contexto; frontera por envolvente inmediata. |
| \(\mathsf P\) | Hipergrafo dirigido de nacimientos | Genealogía inmutable; conserva todas las progenitoras. |
| \(\mathsf E\) | Capacidades de comunicación y sesiones | Permisos y estado de uso explícitos. |
| \(\mathcal V,\mathcal F\) | Variables y derivaciones | Cada derivación conserva su tupla de entradas y lote de salidas. |
| \(\mathsf B\) | Asignación de derivaciones a ejecutores y rutas | Distingue autoridad, ejecución y transporte. |
| \(\mathsf L\) | Registros inmutables, épocas y manifiestos | Validez relativa a una demanda y sus fuentes fijadas. |
| \(\mathsf K\) | Mapeo disperso de tareas a regiones | Conservación contable y trazabilidad. |
| \(\Pi\) | Política de selección y recursos | Actúa exclusivamente sobre candidatos admisibles. |

Para ejecutar, un hipergrafo puede representarse mediante nodos de factor: variables → derivación → variables. Así se aprovechan algoritmos de grafos sin olvidar que una operación necesita conjuntamente todas sus entradas. Lo mismo ocurre con una hija H conectada a varias progenitoras: la incidencia no debe reemplazarse por una camarilla que invente comunicaciones directas.

La jerarquía de mundos y el hipergrafo regional se superponen. El árbol organiza responsabilidad; el hipergrafo organiza cooperación. Forzarlos a ser la misma estructura destruye la multiparentalidad o el encapsulamiento.

```mermaid
flowchart TD
    P[Problema, datos y criterio de salida] --> D[SID: dependencias, épocas y validez]
    G[Geometría, mundos y genealogía] --> R[Rutas y ejecutores admisibles]
    D --> E[Candidatos ejecutables]
    R --> E
    D --> O[Observaciones versionadas]
    O --> C[CRC: estimadores y agregación]
    C --> S[Selección bajo presupuesto]
    E --> S
    S --> X[Ejecución clásica o bloque cuántico con contrato propio]
    X --> V[Validación y publicación]
    V --> D
    V --> O
```

### 3.2 Cuándo dos grafos son necesarios

Conviene distinguir explícitamente al menos:

1. Grafo de dependencias: dirección de necesidad de valores.
2. Grafo de transporte: dirección de entregas autorizadas.
3. Grafo de conflictos: operadores que compiten por memoria, recurso o registro cuántico.
4. Grafo de contexto: relaciones por las que se estima o propaga relevancia.

Un enlace puede aparecer en uno y no en los demás. La falta de ciclos en el primero no resuelve ciclos de espera por recursos; la ausencia de ciclos genealógicos tampoco resuelve ecuaciones simultáneas.

## 4. Geometría: respuestas y consecuencias estructurales

### 4.1 Semilla: 259 instancias, 229 bolas distintas y extensión 4r

**Documentado y comprobado.** `audit_seed()` ya identifica esta discrepancia. La construcción genera 259 instancias, pero hay 220 bolas con multiplicidad uno, ocho con multiplicidad cuatro y una central con multiplicidad siete. Por tanto:

\[
220+8+1=229,\qquad 220+8\cdot4+7=259.
\]

Los centros llegan a \(3r\); las bolas completas llegan a \(4r\). Para introducir esta semilla en una envolvente de radio B con fracción de holgura \(m\):

\[
\lambda=\frac{(1-m)B}{4r},\qquad 0<m<1.
\]

Es la estrategia que ya sigue `embed_seed()`. Escalar por B/(3r) dejaría partes de las bolas fuera de la envolvente.

**Implicación:** un mundo no necesita 259 actores. Mantener `instance_id`, `geometry_id` y `module_id` permite preservar la procedencia visual sin multiplicar trabajo, estado ni relevancia. La deduplicación geométrica no debe fusionar autoridades o tareas distintas.

También existe una discrepancia de ejes: los paralelos de R2 fijan la coordenada y y son paralelos a XZ; CRC emplea otra convención polar. Ambas parametrizaciones pueden ser válidas, pero necesitan una transformación explícita. Un módulo requiere marco local si sus direcciones tienen significado operacional; una bola sin marcas no posee orientación distinguida por sí sola.

### 4.2 Centro óptimo de una hija: un problema convexo preciso

R1 propone el centroide del volumen común; R3 deja abierto si debe usarse ese centroide, un centro de máxima holgura u otra opción. Son objetivos distintos.

**Respuesta recomendada para maximizar holgura geométrica:**

\[
\begin{aligned}
\max_{c,\delta}\quad&\delta\\
\text{sujeto a}\quad&\|c-c_i\|_2+\delta\le r_i,\quad i\in P.
\end{aligned}
\]

Es una formulación SOCP: objetivo lineal y restricciones de norma convexas. La clasificación y los métodos de programación cónica están establecidos en [Lobo et al., 1998](https://stanford.edu/~boyd/papers/socp.html). La aplicación concreta a las hijas se deriva aquí de la desigualdad de contención de R3.

Si \(\delta^*>0\), existe una bola común de radio positivo. Elegir \(r_H=\eta\delta^*\), con \(0<\eta<1\), deja margen. Si hay centros óptimos múltiples, hace falta un desempate reproducible; por ejemplo, minimizar después la distancia a un punto de referencia contractual, manteniendo una cota inferior de holgura.

Esto cierra OPEN-01 para el objetivo «mayor bola interior». No prueba el mejor rendimiento computacional ni reproduce necesariamente el centroide original. Adoptarlo exige versionar la regla. Un centro próximo a datos o puertos puede resultar mejor para otro coste aunque tenga menor holgura.

**Precaución comprobada:** una prueba con SLSQP sobre bolas de radios 2 y 0.1, separadas 0.8, no declaró éxito y produjo una pequeña violación de restricciones. La solución analítica es trivial: la bola pequeña está contenida y su centro admite holgura 0.1. El artefacto conserva el fallo numérico. Un optimizador genérico no constituye un certificado; hay que verificar la bola propuesta y tratar los casos próximos al límite como no resueltos cuando corresponda.

### 4.3 Las intersecciones por parejas y por ternas son insuficientes

**Contraejemplo derivado y comprobado.** Cuatro bolas unitarias centradas en los vértices de un tetraedro regular de lado 1.66 tienen:

\[
\delta^*_{\text{terna}}=1-\frac{1.66}{\sqrt3}\approx0.04159855>0,
\]

\[
\delta^*_{\text{cuatro}}=1-\frac{\sqrt6}{4}(1.66)
\approx-0.01653824<0.
\]

Todas las ternas admiten hijas; las cuatro no comparten ni un punto. La explicación general se relaciona con el teorema de Helly: para una familia finita de convexos en tres dimensiones, la condición de intersección se controla por subfamilias de hasta cuatro, no por parejas. Véase la [exposición y demostración de Tao](https://terrytao.wordpress.com/2007/11/30/the-hahn-banach-theorem-mengers-theorem-and-hellys-theorem/).

Para un **radio mínimo fijo** \(\varepsilon>0\), aplicar esa idea a las bolas erosionadas \(B(c_i,r_i-\varepsilon)\) decide si cabe una hija de ese radio, siempre que los radios erosionados sean admisibles. No basta certificar una intersección no vacía para afirmar volumen positivo. Tampoco comprobar subfamilias elimina el coste de enumerar muchas combinaciones: el SOCP directo puede resultar preferible.

### 4.4 La admisibilidad superficial y la volumétrica no son la misma regla

R1, ecuación (1), exige intersección de superficies para activar operadores. R3 admite hijas por volumen común positivo. Si una bola pequeña está estrictamente dentro de otra, comparten volumen pero sus superficies no se cortan.

**Respuesta:** registrar predicados distintos:

- `surface_support_admissible`: soporte de la familia cuántica de R1.
- `positive_common_slack`: nacimiento volumétrico de R3.
- `authorized_transport`: uso operativo de un canal.

El código R1 actual acepta parejas circulares de igual radio; no cubre automáticamente toda la geometría volumétrica de R3. Reutilizar una única función llamada «intersección válida» para los tres conceptos introduciría contradicciones.

### 4.5 Recursión: contracción y conectividad

De la regla de holgura se deriva:

\[
r_H\le\eta\min_{i\in P(H)}r_i.
\]

Si \(\eta\le\bar\eta<1\) en una cadena de nacimientos, entonces \(r_d\le\bar\eta^d r_0\). Con un radio mínimo resoluble \(\varepsilon\), la profundidad que aún puede tener radio al menos \(\varepsilon\) queda acotada por:

\[
d\le\frac{\log(r_0/\varepsilon)}{\log(1/\bar\eta)}.
\]

Es una cota sobre radios de una rama bajo esas hipótesis. No limita por sí misma el número de hermanas ni garantiza que existan nuevas intersecciones. Una ramificación b todavía puede generar \(O(b^d)\) módulos. Hacen falta cuotas de cantidad, trabajo y memoria además de radio y profundidad.

Crear H dentro de A y B tampoco conecta automáticamente componentes separados. La conectividad operacional depende de enlaces autorizados. **Recomendación:** comprobar realizabilidad de las dependencias antes de ejecutar y devolver un testigo de `BLOCKED_ROUTE` cuando sea imposible. Las cadenas de mediadores son una extensión explícita; usar la envolvente como atajo entre pares contradice el perfil SID estricto vigente.

### 4.6 El mapeo arbitrario tiene una disyuntiva estructural

Si se exige que un grafo coincida exactamente con los solapamientos de bolas de igual radio en tres dimensiones, no todos los grafos son realizables. Un testigo sencillo es una estrella con 28 hojas: cada hoja que solapa la central tiene su bola dentro de una bola de radio 3r alrededor del centro principal. Si las hojas no solapan entre sí, sus interiores son disjuntos. Su volumen total sería 28 veces el de una bola de radio r, superior al volumen 27 veces mayor del contenedor. Es imposible bajo esas hipótesis; la cota no pretende ser ajustada.

Trinity permite desactivar relaciones geométricamente posibles, por lo que esa restricción no demuestra imposibilidad para toda la arquitectura. Se puede conservar un subgrafo activo más disperso que los solapamientos. Pero si se colocan todos los módulos en una región común y se escoge libremente el grafo activo, la geometría deja de explicar por sí misma la conectividad. Entre ambos extremos hay una pregunta medible: cuánto cuesta realizar las dependencias con la semilla, las restricciones de nacimiento y los presupuestos elegidos. Ese coste debe formar parte de P02, no ocultarse en una etapa de mapeo previa al benchmark.

## 5. CRC: significado, representación y límites

### 5.1 Relevancia como utilidad esperada para un objetivo

Una puntuación solo es interpretable después de fijar la pérdida o el criterio de salida. Se recomienda distinguir:

- **Valor de trabajo:** mejora esperada en un objetivo declarado durante un horizonte.
- **Incertidumbre del estimador:** calidad de esa predicción.
- **Coste:** recursos necesarios para realizarla.
- **Elegibilidad:** posibilidad de ejecutarla correctamente ahora.

Para tareas de precisión, una candidata es la reducción esperada de error certificado. Para tareas con plazos, puede ser la reducción de retraso de las salidas demandadas. Una tarea de coste alto puede tener valor bajo; una tarea con incertidumbre alta puede ser irrelevante para la salida solicitada.

No hay una definición universal que permita mezclar energía, tiempo, error y confianza sin una función de utilidad. El CRC general debe conservar señales tipadas; cada perfil de problema establece cómo convertirlas a puntuaciones comparables.

### 5.2 Representación discreta conservativa

**Recomendado:** empezar con celdas lógicas finitas, medida de conteo y masas de relevancia. Si \(K_{ij}\) es la fracción de la tarea j atribuida a la región i:

\[
K_{ij}\ge0,\qquad\sum_iK_{ij}=1,\qquad m=Ks.
\]

Entonces \(\mathbf1^Tm=\mathbf1^Ts\). Una matriz de responsabilidad A, también con columnas de suma uno, permite repartir masas entre regiones de informe: \(M=Am\), sin multiplicarlas. Para pesos de área o volumen, distinguir masa de densidad e incorporar la medida a las sumas.

En el ejemplo ejecutado, \(s=(2,4,3)\), \(m=(4,5)\) y las masas de informe son \((2.4,2.85,3.75)\): todas suman 9.

**Jerarquía:** las masas de una madre y sus hijas describen a veces el mismo trabajo a distinta resolución. No se deben sumar todos los niveles como si fueran tareas adicionales. Contabilizar sobre una frontera de regiones sin ancestro y descendiente simultáneos, o separar explícitamente trabajo propio de la madre y trabajo delegado. Una prolongación conservativa no recupera información fina perdida por agregación.

### 5.3 Resultado de equivalencia con un grafo compilado

**Derivación.** Si el contexto de tarea se obtiene como \(h=K^Tm\), entonces:

\[
h=K^TKs=Bs.
\]

B es una matriz de afinidad entre tareas que puede calcularse sin renderizar ni integrar continuamente las esferas. Con otra agregación A y un operador de retorno L desde sus regiones de informe a las tareas, la misma identidad produce \(B=LAK\). Si A actúa sobre el mismo espacio regional y el retorno es \(K^T\), se obtiene el caso particular \(B=K^TAK\).

Por tanto, un planificador que solo usa ese contexto, los mismos costes y las mismas dependencias puede reproducir exactamente la decisión mediante B. La comprobación pequeña dio diferencia cero.

La geometría todavía puede aportar un modo compacto de construir B, compartir parámetros, imponer simetrías, actualizar vecindades o aproximar operadores. La equivalencia no niega esos beneficios; localiza dónde deben medirse. Si B queda fijo y cabe en memoria, mantener además una representación geométrica durante cada decisión necesita justificación.

No materializar B de forma densa por obligación: incluso con K dispersa, \(K^TK\) puede ser densa. Aplicar K y su traspuesta puede conservar menor coste y memoria.

Si la prioridad combina relevancia propia y contexto, la diagonal de B vuelve a introducir parte de la puntuación propia. Para un contexto exclusivamente ajeno, usar \(B-\operatorname{diag}(B)\) en el caso de afinidad cuadrada. Si se conserva el término propio, registrar su peso efectivo en vez de interpretar esa duplicación como información regional adicional.

### 5.4 Un campo agregado pierde información

Con:

\[
K=\begin{pmatrix}1&1/2&0\\0&1/2&1\end{pmatrix},
\]

los vectores de tarea \((1,0,1)\) y \((0,2,0)\) producen el mismo campo \((1,1)\). El campo no permite reconstruir qué tareas eran relevantes.

**Implicación:** conservar el registro de tareas y sus contribuciones. El CRC es una vista agregada para decisiones; no puede reemplazar el almacén SID, su procedencia ni el detalle necesario para elegir dentro de una región.

### 5.5 Prioridad, desbloqueo y equidad

Si la salida de mayor valor está bloqueada, conviene priorizar predecesores ejecutables de su clausura requerida. Contar descendientes indiscriminadamente duplica valor cuando varias rutas terminan en la misma salida. Usar salidas demandadas únicas o un estimador explícito de valor marginal de desbloqueo.

Una política inicial puede ordenar candidatos por prioridad de servicio, criticidad hacia la salida, coste previsto total y antigüedad. Es preferible iniciar con reglas interpretables y medir si la combinación ponderada U/D/G aporta algo adicional. La calibración se hace en entrenamiento/validación, no con los casos finales de prueba.

El envejecimiento aditivo no garantiza ausencia de inanición si llegan continuamente tareas con puntuaciones ilimitadas. Para una garantía acotada, reservar cupos por clase o dar servicio obligatorio al candidato más antiguo cada q despachos, bajo hipótesis de duración finita, elegibilidad persistente y carga admisible. La garantía debe expresar esas hipótesis.

### 5.6 Actualizaciones estables y con coste limitado

Cada actualización debe indicar al menos época, revisión de plan, versión del mapeo, versión del estimador y secuencia de observaciones. Retirar inmediatamente las contribuciones de tareas terminadas; el suavizado no debe mantener indefinidamente trabajo inexistente.

La media exponencial con \(0<\lambda\le1\) conserva no negatividad si sus entradas son no negativas. Para observación fija converge geométricamente al valor observado. Eso no prueba estabilidad del sistema completo cuando el planificador modifica las observaciones.

Para una propagación lineal opcional \(r=b+\alpha Pr\), una condición suficiente de solución única e iteración convergente es \(\alpha\rho(P)<1\). Si se usa una matriz estocástica con radio espectral uno, basta \(0\le\alpha<1\). El mensaje «te considero relevante» no debe regenerar en bucle su propia relevancia sin atenuación o deduplicación.

**Coste candidato:** almacenar K dispersa con k asignaciones por tarea cuesta \(O(k|\mathcal T|)\); una modificación local cuesta lo que sus entradas no nulas y sus agregados afectados. Una cola de candidatos permite actualizaciones \(O(\log |\mathcal T|)\), antes de contabilizar señales, invalidaciones y transporte. Este modelo es objetivo de implementación, no complejidad acreditada del código actual.

### 5.7 Por qué priorizar puede no acelerar el perfil actual

**Derivación:** con una máquina, operadores de costes fijos \(c_j\), sin efectos de caché dependientes del orden y obligación de terminar todos los operadores de Q:

\[
T_{\mathrm{cálculo}}=\sum_{j\in Q}c_j
\]

para cualquier orden topológico sin inactividad adicional. Un CRC solo añade coste si no cambia Q ni otro término relevante.

El perfil SID actual utiliza operadores síncronos en un bucle asyncio. Eso permite solapar esperas y mensajes, pero no demuestra paralelismo de CPU entre esos operadores. Para evaluar prioridad hay que elegir una tarea con salidas parciales útiles, varias demandas, recursos limitados reales o decisiones de refinamiento; o incorporar ejecución paralela y medirla de forma separada.

### 5.8 Refinar necesita un operador nuevo y una garantía

Una nueva esfera que ejecuta la misma fórmula con los mismos datos puede añadir solo coordinación. La propuesta de refinamiento debe declarar qué cambia: resolución, dominio, aproximación, capacidad del solver o conjunto de operaciones evitables.

Una regla de decisión candidata es:

\[
\widehat{\Delta J}_{\mathrm{mejora}}>
\widehat C_{\mathrm{crear}}+\widehat C_{\mathrm{transferir}}+
\widehat C_{\mathrm{mantener}}+\text{margen de incertidumbre}.
\]

Todos los términos deben estar en una utilidad común. Usar histéresis y reevaluar después de un horizonte mínimo. El refinamiento adaptativo numérico tiene teoría propia: las garantías dependen de propiedades del estimador y de la discretización, como muestra [Axioms of Adaptivity](https://arxiv.org/abs/1312.1171). Adoptar una regla de marcado no transfiere por sí solo esas garantías a Trinity.

## 6. Respuestas a CRC-P01–15

La tabla resuelve convenciones candidatas, no declara ventajas demostradas.

| ID | Respuesta recomendada | Implicación y prueba que falta |
|---|---|---|
| P01 | Dominio discreto de regiones identificadas; medida de conteo. Densidades continuas solo si el problema las necesita. | Independencia de la resolución del visor; validar unidades al cambiar de medida. |
| P02 | Contrato K disperso, columna por tarea, suma uno; mapeo derivado del problema y versionado. | Comparar un problema espacial y uno de dependencias sin geometría natural. No existe mapeo universal demostrado. |
| P03 | Responsabilidades normalizadas y contabilidad por frontera jerárquica. | Duplicar una instancia visual no debe duplicar masa; verificar conservación al refinar y agregar. |
| P04 | Utilidad esperada respecto a objetivo y horizonte; coste separado; desconocido distinto de cero. | Fijar el objetivo por familia de problemas; comprobar contraejemplos de carga alta y utilidad baja. |
| P05 | Criticidad de salidas demandadas, error/reducción observables y coste medido; calidad y frescura explícitas. | El residuo puede ser señal, pero necesita condiciones para estimar error; medir instrumentación. |
| P06 | Baseline interpretable; normalizaciones con escala fija por perfil; pesos calibrados fuera del test. | Ablación y sensibilidad; rechazar pesos universales sin evidencia. |
| P07 | Actualización por eventos agrupados, identidad/versiones y expiración; histéresis para reasignar. | Probar eliminación de tareas, mensajes tardíos y reacción acotada; separar estabilidad del filtro y del control. |
| P08 | SID filtra, CRC ordena, gestor reserva recursos y revalida al despachar. | Presupuesto y permisos comprobados atómicamente; equidad bajo hipótesis expresas. |
| P09 | Refinamiento solo con mejora operacional definida y ganancia neta estimada. | Comparar con operador adaptativo plano equivalente; aún no hay política óptima acreditada. |
| P10 | Eventos de delta identificados por contribución, no por copia recibida; fronteras por envolvente. | Propagación acotada y deduplicada; si hay difusión, contrato de convergencia. |
| P11 | Muestrear únicamente entre candidatos ejecutables: normalizar sus puntuaciones o una mezcla exploratoria declarada. | Respaldo para suma cero; medir valor frente a selección determinista. No interpretar como corrección. |
| P12 | Modelo complejo separado con fase operacional; CRC permanece real. | R6 aporta mecanismo candidato de fase; falta demostrar aprendizaje/beneficio. |
| P13 | Conservar invariantes geométricos, SID, presupuesto, autoridad y cierre; registrar decisiones. | Resultados iguales para operadores puros válidamente reordenables; contrato adicional para numéricos y cuánticos. |
| P14 | Matrices dispersas, índices inversos y actualizaciones por delta; medición extremo a extremo. | Medir cuándo el coste de estimar supera el ahorro; no reconstruir todo el campo por cada mensaje. |
| P15 | Controles FIFO, prioridad convencional, adaptativo plano con las mismas señales y geometría compilada con los mismos atributos. | Separar heurística, jerarquía, geometría y adaptación; tamaños y tareas de evaluación independientes. |

Para P11, la distribución espacial R/Z y la distribución de despacho no son idénticas en general. Si solo algunas tareas son elegibles, la selección requiere condicionamiento y una regla de elección dentro de cada región. Muestrear una región bloqueada y esperar desperdiciaría capacidad sin alterar la corrección formal.

## 7. Dinámica cuántica: dos modelos y una integración posible

### 7.1 La diferencia que decide la estructura

En R1 hay un subsistema por esfera:

\[
\mathcal H_{\mathrm{subsistemas}}=\bigotimes_{i=1}^N\mathbb C^2,
\qquad\dim\mathcal H_{\mathrm{subsistemas}}=2^N.
\]

En R6, con datos internos de dimensión fija, hay una posición esfera/puerto:

\[
\mathcal H_{\mathrm{rutas}}=
\operatorname{span}\{|i,k\rangle\}\otimes\mathcal H_C\otimes\mathcal H_D,
\qquad D=\left(\sum_iK_i\right)d_Cd_D.
\]

El primero permite un estado genérico de N cúbits locales. El segundo describe un caminante en superposición de posiciones y registros. Un solo caminante puede codificarse en un subespacio de excitación única de muchos modos; eso no convierte su espacio en el conjunto de todos los estados de N cúbits.

**Consecuencia derivada:** si \(K_i,d_C,d_D\) están acotados, un vector de rutas requiere memoria proporcional a N, mientras que el vector genérico del modelo original requiere \(2^N\). Es una diferencia de modelo. No se debe presentar como una eliminación del coste exponencial del primero.

La probabilidad de ocupar una esfera en R6 tampoco es su entropía de entrelazamiento en R1. «Concentración», «estado local», «generación» y «neurona» necesitan un perfil que identifique qué objeto matemático representan.

### 7.2 Perfil recomendado para concentración direccional: estados de puerto

Construir un grafo de incidencia autorizado con vértices primarios y regionales. Para cada enlace no dirigido admitido \(\{i,j\}\), definir dos estados de puerto, \(|i\to j\rangle\) y \(|j\to i\rangle\). Sobre ese espacio:

\[
S|i\to j\rangle=|j\to i\rangle,
\quad S^2=I,
\quad C=\bigoplus_i C_i,
\quad C_i\in U(\deg i),
\quad U=SC.
\]

S es una permutación biyectiva y cada bloque local es unitario; por tanto U es unitario. El puerto ya representa la alternativa de transición: no hace falta añadir otra moneda binaria si duplica exactamente esa información. Si el control tiene una función independiente, su registro se añade con significado explícito.

Es una construcción candidata concreta para cerrar DD-01, DD-02 y DD-04. Enlaces de delegación entre mundos requieren su propio contrato; no se añaden por analogía. Las orientaciones dirigidas tampoco justifican un envío irreversible en un modelo cerrado. Los [paseos sobre grafos orientados de Chagas y Portugal](https://arxiv.org/abs/2001.04814) muestran que hay familias unitarias para esa situación, pero elegir una familia y sus auxiliares sigue siendo parte del diseño.

**Dirección geométrica:** si \(c_i\ne c_j\) y Q_i es el marco local,

\[
u_{ij}=Q_i^T\frac{c_j-c_i}{\|c_j-c_i\|}.
\]

Registrar puerto y destino por identificador, usando u como atributo. Dos destinos pueden compartir dirección, y centros coincidentes no definen u mediante esa fórmula. Ni la igualdad angular ni la proximidad numérica identifican por sí solas un puerto. Bajo una rotación global R, transformar simultáneamente centros y marcos \(Q_i\mapsto RQ_i\) conserva estas coordenadas locales.

### 7.3 Comprobación con ocho módulos geométricamente admisibles

Se construyó una instancia pequeña distinta del ejemplo abstracto de cuatro esferas de R6:

- Primarias A, B, D y C en los vértices de un cuadrado de lado uno, radio uno.
- Una hija de radio 0.25 en el punto medio de cada lado: HAB, HBD, HCD y HAC.
- Todas pertenecen al mismo mundo; las hijas conservan el Tier y tienen otra generación.
- Una envolvente de radio dos contiene todas las bolas.
- Se activan ocho incidencias progenitora–hija. No hay salto directo entre primarias.

Cada hija tiene margen de contención 0.25 frente a sus dos progenitoras. El grafo activo es un ciclo de ocho vértices y ocho enlaces, con 16 estados de puerto. Las rutas:

\[
A\to HAB\to B\to HBD\to D,
\qquad
A\to HAC\to C\to HCD\to D
\]

tienen igual longitud. Mezcla equilibrada en A, fase relativa \(\varphi\) en una rama y recombinación en D producen:

\[
P(\text{puerto 0 de D})=\cos^2(\varphi/2),
\qquad P(\text{puerto 1 de D})=\sin^2(\varphi/2).
\]

| Fase | Probabilidad de puerto 0 | Probabilidad de puerto 1 |
|---|---:|---:|
| 0 | 1 | 0 |
| π/2 | 0.5 | 0.5 |
| π | 0 | 1 |

El error de unitariedad de U fue \(4.46\times10^{-16}\); el error máximo de norma durante los pasos fue \(2.22\times10^{-16}\). Con etiquetas de camino ortogonales y sin borrarlas coherentemente, la lectura marginal queda 0.5/0.5 en el control implementado.

Esto comprueba que se puede obtener interferencia sobre una incidencia compatible con las reglas de contención y parentesco de Trinity. **No ejecuta el transporte SID ni integra un motor cuántico en sus actores**: los puertos coherentes son el contrato experimental definido aquí. Es álgebra compleja clásica de dimensión 16, reproducible por un control clásico complejo idéntico. No hay entrenamiento ni prueba de velocidad.

Además, una hija estrictamente interior puede tener su superficie separada de la de su progenitora. El acoplamiento de puerto entre ambas no se deduce de la regla superficial de activación de R1. Para integrar este perfil hay que admitir expresamente operadores indexados por incidencia genealógica, o definir otra regla de soporte. No basta reutilizar el nombre «intersección».

### 7.4 Qué significan fase, historia y observación

Para dos alternativas que llegan al mismo resultado con etiquetas ambientales e_1 y e_2, el término de interferencia contiene:

\[
2\operatorname{Re}\bigl(a_1a_2^*\langle e_2|e_1\rangle\bigr).
\]

Si las etiquetas son ortogonales, desaparece el término cruzado. Por eso registrar físicamente qué ruta recorrió el estado y mantener la interferencia total son exigencias incompatibles salvo un protocolo de borrado coherente. Un log de amplitudes del simulador es una herramienta de análisis; no acredita que hardware físico pueda extraer ese mismo log en una sola ejecución.

Una intensidad CRC R no determina una amplitud: \(\psi_i=\sqrt{p_i}e^{i\phi_i}\) requiere además fases, y si el estado es mixto requiere información adicional. La misma distribución de probabilidades puede proceder de estados con dinámica posterior distinta.

La interpretación física de estados, mediciones, isometrías y canales debe apoyarse en el formalismo de información cuántica; una referencia primaria accesible es [Watrous, The Theory of Quantum Information](https://cs.uwaterloo.ca/~watrous/TQI/). R1 y R6 ya reconocen estas restricciones; la cuestión pendiente es implementarlas en los contratos de ejecución.

Para el caso puro de un cúbit, P(1)=0.33 fija z=0.34 y una latitud, pero deja la fase relativa sin determinar. En estados mixtos, fijar z deja todavía una sección de la bola de Bloch. Ese número no define por sí solo una dirección operacional de una red.

### 7.5 SID y CRC alrededor de un bloque coherente

**Integración recomendada:** SID controla preparación, datos clásicos, parámetros, circuitos, intentos y resultados clásicos; el motor cuántico conserva la propiedad del estado físico durante un bloque coherente. CRC puede elegir qué experimento o circuito ejecutar y qué recursos dedicarle.

No reutilizar un estado desconocido como si fuera un `ValueRecord` escalar libremente copiable. Se pueden reutilizar descripciones de circuitos, parámetros, cálculos clásicos y estadísticas con procedencia. Preparar de nuevo un estado conocido tiene coste; una muestra de medición tampoco equivale al estado que la produjo.

Un identificador de estado físico debería tener semántica de propiedad y consumo: transferencia, interacción, medición y descarte explícitos. Una simulación puede copiar un arreglo para análisis, pero ese permiso informático no se debe exportar como operación física.

**La elegibilidad clásica no garantiza reordenación cuántica.** Dos puertas que comparten un registro pueden ser no conmutativas aunque sus parámetros clásicos estén listos. Se necesita un grafo adicional de precedencia/conflictos sobre estados. El código existente ofrece un testigo: con `three_qubit_case`, el observable XXI vale aproximadamente 0.2222148835 en un orden y cero en el inverso. Un CRC que cambie ese orden cambia la dinámica, no solo su ejecución.

Para garantizar equivalencia, preservar el calendario o permitir únicamente intercambios justificados por conmutación; los soportes disjuntos proporcionan un caso suficiente sencillo. Los conflictos de recursos físicos se verifican además de la equivalencia algebraica.

### 7.6 Crecimiento y reducción del registro

Crear una hija geométrica no añade automáticamente un cúbit, memoria ni capacidad. En el modelo multipartito, añadir ancillas preparadas e interacción unitaria proporciona una extensión isométrica. Reducir dimensión exige un canal u otra restricción del conjunto de estados; no conserva toda la información de estados arbitrarios de mayor dimensión.

En el modelo de puertos, cambiar el catálogo cambia la dimensión o el operador. Para la primera versión conviene congelar topología durante cada bloque coherente y adaptar entre bloques. Un crecimiento coherentemente controlado requeriría un espacio ampliado, auxiliares y una regla reversible; observar amplitudes para decidir crecimiento introduciría medición o una actualización no lineal no declarada.

Una jerarquía de esferas tampoco proporciona por sí sola una compresión tensorial. Las redes tensoriales aprovechan estructura específica del estado y del entrelazamiento; [Orús, 2014](https://arxiv.org/abs/1306.2164) describe esos mecanismos. Proponer una representación tensorial exige medir dimensiones de enlace, error de truncamiento y coste de contracción.

### 7.7 Aprendizaje y contribución científica posible

Los paseos con monedas entrenables dependientes de características ya tienen antecedentes directos: [Dernbach et al., 2019](https://link.springer.com/article/10.1007/s41109-019-0188-2). R6 comparte esa familia de mecanismos. La aportación potencial de Trinity debe situarse en una regla de construcción, de parametrización geométrica, de compartición por escalas o de transferencia entre estructuras, y compararse con ese antecedente.

La conexión prometedora es un sesgo inductivo verificable: parámetros compartidos por invariantes de intersección o por simetrías del problema, con menos muestras o mejor generalización a orientaciones/tamaños nuevos. La idea de incorporar simetrías y estructura a modelos está desarrollada en [Geometric Deep Learning](https://arxiv.org/abs/2104.13478). Para Trinity es una hipótesis; no basta con asignar nombres esféricos a pesos libres de un grafo.

**Otra consecuencia derivada:** si cada ángulo es \(\theta_e=w_e g_e\), la geometría está fija, todos los \(g_e\ne0\) y cada \(w_e\) se entrena libre e independientemente, cualquier ángulo efectivo se obtiene tomando \(w_e=\theta_e/g_e\). Ese factor geométrico no restringe la familia de operadores. Puede cambiar el condicionamiento de la optimización, y los ceros de g sí cambian soportes. Para aportar una restricción adicional se necesitan parámetros compartidos, cotas, regularización o reglas funcionales justificadas; el mero producto por un volumen fijo no demuestra un sesgo geométrico útil.

La entrenabilidad depende del circuito, la preparación, el observable, el objetivo y el ruido; una geometría recursiva no excluye gradientes que se aplanan. Esta dependencia está revisada en [Larocca et al., 2025](https://arxiv.org/abs/2405.00781). Empezar con profundidad corta, parámetros compartidos y mediciones locales es una opción para investigar, sin garantía previa.

Al estimar gradientes con parameter-shift deben respetarse las convenciones del generador. Por ejemplo, para una aparición de \(R_P(\theta)=e^{-i\theta P/2}\), con \(P^2=I\), la derivada de un valor esperado admite desplazamientos ±π/2 y factor 1/2. Para \(e^{-i\theta P}\), cambian los desplazamientos y el factor. Véase [Schuld et al., 2019](https://arxiv.org/abs/1811.11184).

Medir coste completo de entrenamiento: ejemplos, evaluaciones por parámetro, shots, preparación, compilación y optimización. Estimar una probabilidad con precisión absoluta ε mediante muestreo independiente tiene coste que crece como \(\varepsilon^{-2}\) a confianza fija; visualizar una distribución completa no es una lectura gratuita del estado.

### 7.8 Respuestas a DD-01–10

| ID | Respuesta candidata | Condición de cierre |
|---|---|---|
| DD-01 | Puerto identificado por incidencia y destino; dirección como atributo en marco local. | Biyectividad del desplazamiento y tratamiento de coincidencias/colinealidad. |
| DD-02 | Regiones finitas o estados de puerto, no puntos continuos. | Probabilidades normalizadas y convergencia si se estudia después un límite continuo. |
| DD-03 | Etiquetar el significado de 0.33: coordenada, masa, densidad o probabilidad. | No inferir fase ni estado global a partir de un escalar. |
| DD-04 | Bloques locales unitarios y permutación recíproca; catálogo propio para fronteras. | Matriz unitaria en ejemplos pequeños y construcción analítica para la familia. |
| DD-05 | Codificación de entradas en estados conocidos o parámetros, con coste explícito. | Igual acceso a características para controles; sin dependencia oculta de amplitudes. |
| DD-06 | Declarar perfil multipartito o perfil de rutas. | Espacio de Hilbert y propiedad del estado inequívocos; interfaz explícita si se combinan. |
| DD-07 | Observable o POVM definido antes de entrenar; medición final en el primer perfil. | Separar probabilidad estimada, muestra y etiqueta predicha. |
| DD-08 | Entrenar parámetros de operadores; topología fija inicialmente. | Validación independiente y comparación de parámetros/coste. |
| DD-09 | Módulo esférico como unidad lógica; no equivale universalmente a un cúbit. | Tipo de estado por perfil, sin mezclas entre posición y subsistema. |
| DD-10 | Mejora en calidad, muestras o coste bajo recursos comparables. | Separar beneficio geométrico, interferencia clásica y ventaja de hardware cuántico. |

### 7.9 Preguntas de la propuesta original que no desaparecen con R6

**Interacciones triples y superiores.** Decidir existencia de volumen común y calcular ese volumen son problemas diferentes. La holgura positiva proporciona un testigo geométrico de interior; no entrega el volumen ni el centroide. Una integración numérica posterior necesita estimación de error, casos analíticos de control y tratamiento de lentes muy pequeñas. Una muestra Monte Carlo sin puntos aceptados no prueba volumen cero.

Para una normalización simétrica y adimensional puede investigarse:

\[
g_A=\frac{V_{\cap,A}}{(\prod_{i\in A}V_i)^{1/|A|}}\in[0,1].
\]

Se deriva el intervalo porque la intersección no supera el menor volumen y este no supera la media geométrica. La expresión conserva la regla de R1 para radios iguales y es invariante bajo escala uniforme. Es una **candidata**, no la normalización adoptada. Dividir por el menor volumen o usar una razón de intersección/unión produce otra interpretación y otra dinámica. La elección debe justificarse por el objetivo de acoplamiento, especialmente con radios distintos y contención estricta.

**Precisión geométrica y precisión cuántica.** Para un generador de Pauli fijo, con norma uno, y dos ángulos reales:

\[
\|e^{-i\theta P}-e^{-i\widetilde\theta P}\|\le
|\theta-\widetilde\theta|.
\]

Si \(\theta=\lambda g\), el error de operador queda acotado por \(|\lambda|\,|\Delta g|\). Para una secuencia de unitarias, una expansión telescópica acota el error por la suma de los errores de sus factores. Esto permite asignar un presupuesto geométrico al circuito. Comprobar que una matriz calculada es unitaria no comprueba que su ángulo corresponda al volumen correcto.

**Activación y redundancias.** Si N bolas coinciden, todas sus subfamilias comparten región y existen exponencialmente muchos soportes posibles. Un índice espacial no elimina ese peor caso. Limitar aridad, seleccionar soportes demandados y presupuestar operadores es necesario para una implementación finita. Activar únicamente hiperrelaciones máximas puede reducir enumeración, pero no conserva en general el operador obtenido al activar también parejas y ternas. «Redundancia geométrica» no significa «equivalencia algebraica».

**Composición y simultaneidad.** Mantener la distinción entre un calendario de puertas y \(e^{-it\sum_AJ_AP_A/\hbar}\). Si los términos no conmutan, el producto de exponentiales no es la exponencial de la suma. Un esquema aproximado requiere orden, paso temporal y convergencia respecto a una referencia. El CRC no puede escoger un orden distinto y declararlo una optimización equivalente sin ese análisis.

**Coste de operadores de muchos cuerpos.** Una rotación de una cadena de Pauli puede descomponerse mediante cambios de base, acumulación de paridad, una rotación y deshacer la paridad. En un modelo lógico con conectividad adecuada, una construcción habitual emplea 2(k−1) CNOT para k participantes, además de las puertas locales. La conectividad de hardware puede añadir transporte y profundidad. Una sola hiperarista lógica no constituye una operación física de coste constante.

**Transferencia entre generaciones.** Especificar por separado una frontera de generación y la jerarquía de mundos: R1 organiza generaciones geométricas y R3 organiza Tiers de responsabilidad. Una transformación entre generaciones no hereda una ruta entre Tiers ni viceversa. La elección entre conservar registros de progenitoras, añadir hijas o reducir estados sigue necesitando isometría/canal y presupuesto propios.

Estas respuestas convierten H1–H3 de R1 en obligaciones separadas: correspondencia unitaria, dinámica no trivial y transferencia válida. Ninguna obliga a entrenar una red ni acredita una ventaja por sí misma.

## 8. SID: qué está resuelto y qué falta

### 8.1 Conexión con trabajo previo

La invalidación y la reutilización sobre dependencias no necesitan geometría para existir. [Acar et al., 2006](https://www.cs.cmu.edu/~guyb/papers/ABBT06.pdf) estudian propagación de cambios y memoización. Su relación con SID justifica comparar contra una implementación incremental convencional y medir mantenimiento del índice, no solo operaciones evitadas.

La separación entre «qué hay que reconstruir» y «en qué orden hacerlo» tiene un antecedente especialmente pertinente en [Build Systems à la Carte](https://www.microsoft.com/en-us/research/publication/build-systems-la-carte/). Para Trinity sugiere desacoplar validez/reutilización de la política de planificación. Eso permite probar CRC sin cambiar simultáneamente la semántica del caché.

### 8.2 Respuestas a las decisiones de R4 §15.2

| Decisión | Respuesta recomendada | Estado delimitado |
|---|---|---|
| Tipos y revisiones canónicos | Contratos tipados, unidades y firma completa; hash como índice, con verificación de igualdad. | Implementado para el perfil escalar acotado; no equivale a tensores/campos generales. |
| Durabilidad | Transacción conjunta de publicación, deduplicación y eventos de salida; replay idempotente. | Requiere una extensión durable. La atomicidad sin `await` solo protege el proceso actual. |
| Retención | Raíces por demandas activas, procedencia, auditoría y política de conservación. | No borrar ancestros necesarios para validar una revisión reutilizada; cuotas actuales fallan al agotarse. |
| Revocación de puertos | Separar permiso de futuras lecturas y admisibilidad de registros ya aceptados. | La suspensión operacional no borra historia. La política de seguridad histórica requiere decisión contractual. |
| Pares sin hija | Rechazo explícito en v0.1; futuro enrutado de incidencias con capacidades por salto. | No sustituirlo silenciosamente por mediación de envolvente. |
| Equivalencia entre planes | Identidad estricta inicialmente; equivalencias certificadas solo para transformaciones definidas. | La igualdad numérica ocasional no prueba equivalencia de operadores. |
| Incertidumbre, derivadas y estados cuánticos | Perfiles adicionales con error, reglas de diferenciación o propiedad física. | No reutilizar automáticamente las garantías del escalar determinista. |

### 8.3 Ciclos: compilación, solución y progreso

Mantener tres categorías: DAG instantáneo, recurrencia temporal con estado inicial, y SCC con solver contractual. El SID actual rechaza ciclos instantáneos; eso es coherente con su perfil mínimo.

Para una SCC, residuo pequeño e incremento pequeño son diagnósticos útiles, pero no garantizan proximidad a una solución si el problema está mal condicionado o el estimador no es fiable. Hace falta una condición que conecte el residuo con el error, además del método y presupuesto. La contracción del ejemplo x=(u+y)/2, y=(v+x)/2 sí proporciona esa conexión particular.

Para progreso global, además del DAG de valores comprobar esperas de rutas, reservas y capacidad de colas. `WAITING` debe mantener causa y plazo; ausencia de trabajo listo no significa cierre ni extinción geométrica.

## 9. Respuestas a OPEN-01–12 de comportamiento

| ID | Respuesta candidata | Propiedad o implicación |
|---|---|---|
| OPEN-01 | Centro de máxima holgura para objetivo de bola interior; centroide en un perfil distinto. | Optimización geométrica definida; no confundirla con optimalidad computacional. |
| OPEN-02 | Semilla contenida con escala por extensión centro+radio; selección parcial permitida. | Para R2, usar extensión 4r; cada semilla nueva pasa contención. |
| OPEN-03 | Una coordinadora estructural por intención normalizada; sesiones separadas por tarea. | Varias coordinadoras con mismos padres solo si una finalidad/capacidad distinta lo justifica y tiene cuota. |
| OPEN-04 | Perfil estricto bloquea; extensión futura con cadenas autorizadas y coste por salto. | Compilar realizabilidad de cada dependencia; crear geometría no garantiza comunicación. |
| OPEN-05 | Separar registros de valores, estado de sesión, parámetros aprendidos y datos cedidos. | Cada clase tiene propiedad, vigencia y política de retención distinta. |
| OPEN-06 | Beneficio marginal sobre la tarea menos creación/transferencia/mantenimiento. | Una hija debe resolver un bloqueo u ofrecer una operación concreta; crecer por puntuación alta no basta. |
| OPEN-07 | Épocas fijadas, registros inmutables, deduplicación y autoridad por publicación. | Perfil local ya implementado; persistencia y distribución necesitan garantías adicionales. |
| OPEN-08 | Núcleo mínimo de identidad/contrato; perfiles escalares, numéricos y cuánticos tipados. | Los tipos de estado no comparten automáticamente operaciones de copia, igualdad o validación. |
| OPEN-09 | Certificador específico del problema y tolerancias versionadas. | Una tarea arbitraria no adquiere un certificador eficiente universal; declarar coste y límites de evidencia. |
| OPEN-10 | Aprender estimación de coste/ganancia y parámetros; preservar validadores y admisibilidad. | La política aprendida se evalúa fuera de muestra y puede volver a un respaldo determinista. |
| OPEN-11 | 259 instancias, 229 bolas distintas, centros 3r y bolas 4r en la semilla examinada. | Resuelto para esa construcción/tolerancia; no implica un número fijo de módulos computacionales. |
| OPEN-12 | Entrelazamiento multipartito en R1; interferencia de rutas en R6, con contratos distintos. | La geometría es parametrización/restricción; la propiedad cuántica procede del estado y las operaciones. |

## 10. Qué muestra el código actual

Se usó el grafo de conocimiento para descubrir símbolos y relaciones, y luego se inspeccionaron sus implementaciones. Los resultados del índice se contrastaron con archivos concretos cuando fue necesario. No se modificó el motor de producción.

| Símbolo/archivo | Hallazgo pertinente | Consecuencia para la investigación |
|---|---|---|
| [seed.py:42](../src/trinity/seed.py#L42), `audit_seed` | Cuenta coincidencias y discrepancias geométricas. | La ontología de instancias/bolas ya tiene un antecedente comprobable. |
| [seed.py:97](../src/trinity/seed.py#L97), `embed_seed` | Usa extensión de centro más radio y margen. | No hace falta inventar otra regla de escala para R2. |
| [structure.py](../src/trinity/structure.py), registro estructural | Separa módulos, mundos y nacimientos; admite candidatos explícitos. | Un candidato válido no equivale a un generador multiparental óptimo. |
| [recursion.py:67](../src/trinity/recursion.py#L67), R1 | Parejas seleccionadas, radios iguales, punto medio y controles de margen. | La generalización SOCP es una propuesta nueva, no una capacidad ya incorporada. |
| [sid/compiler.py:56](../src/trinity/sid/compiler.py#L56), `compile_plan` | Productor único, contratos y rechazo de ciclos. | Base adecuada para conservar corrección mientras se compara planificación. |
| [sid/planner.py](../src/trinity/sid/planner.py), `Planner` | Clausuras requerida/afectada y orden por coste/ID. | No es un CRC; hay escaneos y construcción de índices cuyo coste se debe medir antes de añadir otra capa. |
| [sid/engine.py:401](../src/trinity/sid/engine.py#L401), `_run` | Programa candidatos listos, reutiliza registros y espera eventos. | Punto natural para una interfaz de selección bajo cupos, preservando las validaciones existentes. |
| [sid/engine.py:318](../src/trinity/sid/engine.py#L318), `_operation` | Ejecuta el operador síncrono entre pasos de transporte. | `asyncio` no constituye por sí mismo paralelismo numérico. |
| [sid/routes.py:35](../src/trinity/sid/routes.py#L35), `Routes` | Perfil `sid-regional-strict-v1`, hija para pares, puertos entre mundos. | La conectividad de la propuesta cuántica requiere un compilador de puertos separado. |
| [operations.py:98](../src/trinity/operations.py#L98), `unitary` | Exponencial de generador de Pauli. | Verifica R1; no implementa por sí sola el paseo direccional de R6. |

El [protocolo SID local](Trinity_Protocolo_SID_v0_1.md) documenta escalares finitos, un proceso, DAG conservador y puertos identidad. Excluye expresamente SCC, tensores, Poisson SID, guardas activas, transporte distribuido y durabilidad. No corresponde atribuir esas capacidades al sistema por aparecer como opciones en R4.

Se revisaron dos manifiestos locales: `sid_v0_1_behavior_run03` informa aceptación de comportamiento, 24 comprobaciones sin fallos y regresión aprobada; `sid_v0_1_all_dev_run02` no está aceptado, usa malla no canónica y no cierra la regresión requerida. Esta lectura no sustituye una auditoría de sus ZIP y hashes ni convierte la corrida de desarrollo en evidencia de rendimiento.

### 10.1 Evidencia histórica que debe condicionar las decisiones

El informe v0.4 mantiene trabajo numérico equivalente en Trinity e hipergrafo y no cumple su criterio de utilidad arquitectónica. El informe v0.5–v0.6 reporta mejoras del motor fijo frente a su versión anterior, pero la autonomía continúa más costosa que el control equivalente; el crecimiento completo también añade trabajo en sus casos medidos.

La inferencia apropiada es que **profundizar o activar más módulos necesita una razón operacional nueva**. No se infiere que toda geometría recursiva sea inútil ni que la nueva propuesta cuántica haya fallado: no fueron los objetos de esos experimentos. Tampoco se deben citar mejoras v0.5/v0.4 como si fueran mejoras frente al mejor control plano.

## 11. Qué significa exactamente buscar una estructura óptima

Definir una familia de problemas \(\mathcal P\), distribución de demandas y cambios, recursos B y garantías C. Para cada arquitectura A y política π, medir:

\[
\bigl(T_{\mathrm{extremo\ a\ extremo}},\ M_{\mathrm{pico}},\
\text{trabajo},\ \text{comunicación},\ \text{calidad}\bigr).
\]

Primero restringir a soluciones que cumplen contratos, rutas, error y presupuesto. Después comparar la frontera de Pareto o fijar una función de coste con unidades y pesos declarados. Solo entonces tiene sentido escribir:

\[
(A^*,\pi^*)\in\arg\min_{A,\pi\ \text{factibles}}
\mathbb E_{p\sim\mathcal P}[T(A,\pi,p)].
\]

Esa expresión define un problema de optimización, no demuestra que pueda resolverse globalmente con los recursos disponibles. Si solo se prueban varias candidatas, el resultado es «mejor entre las evaluadas bajo este protocolo».

### 11.1 Comparación de estructuras candidatas

| Candidata | Cuándo tiene sentido | Principal coste/riesgo | Decisión actual |
|---|---|---|---|
| DAG incremental plano | Dependencias generales sin semántica espacial. | Puede perder organización por responsabilidad si esta es necesaria. | Control fuerte obligatorio. |
| Hipergrafo geométrico compilado | Operaciones regionales y atributos espaciales fijos. | Construcción geométrica y tamaño de incidencias. | Base recomendada de ejecución. |
| Mundos e hijas con actores activos | Estado regional persistente, aislamiento o distribución que compensa transporte. | Mensajes, certificación y duplicación de trabajo. | Activar por necesidad, no por toda bola existente. |
| CRC discreto disperso | Selección real entre trabajos de valor distinto. | Estimadores, actualización y posible contexto redundante. | Primera extensión a contrastar. |
| Campo continuo sobre S²/B³ | Problema con dominio angular/volumétrico real. | Discretización, integración y mapeo artificial. | Diferir salvo necesidad demostrada. |
| Paseo de puertos | Interferencia, transporte coherente y aprendizaje de monedas. | Lectura, preparación, entrenamiento y equivalencia con amplitudes clásicas. | Línea cuántica direccional pequeña y separada. |
| Registro multipartito por esfera | Interacciones y entrelazamiento de subsistemas locales. | Espacio de estados, circuitos y simulación. | Continuidad de R1, con presupuesto propio. |

### 11.2 Especificación mínima candidata

La estructura concreta recomendada para la siguiente revisión es:

1. Registros inmutables de geometría, módulos, mundos y nacimientos, con identidades separadas.
2. Hipergrafo de derivaciones representado por incidencia, con tipos, unidades y autoridades.
3. SID como propietario de épocas, manifiestos, publicación y reutilización.
4. Catálogo versionado de rutas/capacidades; realizabilidad comprobada antes o durante un bloqueo explícito.
5. K dispersa y masas regionales; campo continuo opcional fuera del camino crítico.
6. Selector intercambiable que recibe candidatos de SID, observaciones y recursos, y devuelve reservas verificables.
7. Crecimiento por intención deduplicada, cuota y mejora operacional explícita; semilla parcial inicialmente fija.
8. Para R6, compilador de puertos reversibles y bloques unitarios; estado físico bajo un motor propio.
9. Registro de medición de costes, calidad, decisiones y versiones que permita repetir cada experimento.

Un módulo es una unidad lógica; no exige un proceso, hilo o tarea residente por esfera. Una hija sin trabajo puede conservar su identidad en el registro y materializar ejecución cuando se necesite. La mejor correspondencia entre actores y módulos sigue dependiendo de persistencia y distribución reales.

## 12. Experimentos que pueden decidir entre respuestas

### 12.1 Diseño factorial para atribuir efectos

Separar factores en vez de cambiar toda la arquitectura a la vez:

| Factor | Nivel de control | Nivel experimental |
|---|---|---|
| Actualización | Recomputación completa | Incremental con mismas firmas y operadores |
| Prioridad | FIFO/criticidad convencional | CRC con mismas señales disponibles |
| Representación | Hipergrafo con atributos compilados | Geometría consultada/actualizada durante ejecución |
| Organización | Ejecución plana equivalente | Mundos y mediación regional |
| Capacidad | Fija | Adaptación con el mismo operador disponible al control |
| Fase | Modelo probabilístico/decoherente | Amplitudes complejas coherentes |
| Parametrización | Parámetros libres o compartidos de control | Restricciones por invariantes geométricos |

Además del control exacto compilado, usar controles topológicos adecuados: grado, número de parámetros, longitud de rutas y presupuesto comparables. No siempre se pueden conservar todas las propiedades a la vez; declarar qué pregunta responde cada control. Barajar etiquetas sin cambiar conectividad y operadores es una prueba de invariancia, no una topología alternativa.

### 12.2 Dos familias clásicas complementarias

**A. Grafo incremental con cambios localizados.** Variar tamaño, anchura, fan-out, porcentaje de fuentes cambiadas, reutilización y distribución de demandas. Comparar recomputación, incremental plano, SID y SID+CRC. Usar operaciones suficientemente costosas para estudiar el punto de amortización y otras baratas para identificar sobrecarga. Mantener idénticas firmas/caché cuando se compara organización.

Este caso evalúa incrementalidad, selección y coste de enrutado. Si el mapeo espacial se construye a partir de agrupaciones del grafo, incluir una partición de grafo convencional como control. No atribuir al espacio información que ya estaba en las dependencias.

**B. Problema espacial con muchas actualizaciones.** Por ejemplo, Poisson con operador fijo y fuentes variables, o un problema con estimador local de error. Reutilizar factorizaciones y operadores en todos los controles y fijar error global idéntico. Una perturbación local de una ecuación elíptica puede tener efecto global: la región de actualización no puede recortarse solo por cercanía sin una cota de error o una política contractual aproximada.

La hipótesis útil sería que cooperación regional reduce operaciones, transferencias o reducciones globales. No repetir simplemente el mismo trabajo distribuido entre más actores. Los resultados históricos ya permiten anticipar el coste de esa última estrategia.

### 12.3 Familia direccional y cuántica

Primero usar el ciclo de ocho módulos como prueba de consistencia. Después estudiar datos donde direcciones relativas, simetrías o escalas tengan un papel conocido, y separar entrenamiento, validación y prueba. Evaluar transferencias a orientaciones y tamaños no vistos.

Controles mínimos: caminante probabilístico sobre el mismo grafo, simulación compleja idéntica, modelo geométrico clásico, monedas entrenables sobre grafo con los mismos atributos y presupuesto, y parametrización sin restricciones de Trinity. La simulación compleja idéntica es un control de reproducción, no una arquitectura a la que se espere ganar calidad ejecutando la misma transformación.

Una etiqueta sintética elegida por la fórmula de interferencia sirve para verificar que un optimizador encuentra parámetros; no acredita ventaja sobre un clasificador que conoce esa fórmula. Una ventaja física requeriría además hardware o un modelo de recursos cuánticos explícito, costes de carga/lectura y controles clásicos adecuados.

### 12.4 Métricas, repetición y puertas de decisión

Medir tiempo total de pared, CPU, memoria pico, operaciones útiles, planificación, estimadores, mensajes/bytes y reorganización. Separar tiempo lógico de red física y no sumar medianas de fases para reconstruir una mediana total. En paralelo, declarar solapamientos de fases; el tiempo total no es la suma de tiempos de CPU de tareas concurrentes.

Para aprendizaje: calidad fuera de muestra, pérdida, semillas, tamaño de entrenamiento, parámetros, profundidad, puertas de dos cúbits, shots, ruido y tiempo total de ajuste. Las repeticiones temporales de una misma instancia no son nuevas muestras de una familia de problemas.

Fijar tamaño mínimo de efecto útil antes de medir. Como continuidad puede conservarse el umbral histórico del 10% de tiempo y 5% de memoria, si sigue siendo pertinente; no son constantes científicas universales. Usar comparaciones emparejadas, calentamiento declarado, orden de ejecución controlado y estimación de incertidumbre sobre instancias independientes. Separar intervalos de confianza de percentiles de dispersión.

Puertas propuestas:

1. **Consistencia:** identidades, rutas, masa, revisiones y operadores correctos.
2. **Aporte funcional:** evita trabajo, mejora precisión permitida o cambia una dinámica observable con un mecanismo declarado.
3. **Aporte neto:** mejora la métrica objetivo después de incluir mantenimiento, preparación y garantías.
4. **Atribución:** la mejora permanece frente al control que comparte incrementalidad, señales y atributos pertinentes.
5. **Generalización:** aparece en problemas de evaluación no utilizados para elegir parámetros o activar la hipótesis.

Si falla la cuarta puerta, conservar el mecanismo útil y limitar la atribución. Si el grafo compilado reproduce el beneficio con menor coste, puede ser la implementación preferida de una regla generada geométricamente; eso sigue siendo un resultado válido de la investigación.

## 13. Evidencia nueva y reproducibilidad

El [script de investigación](../experiments/investigate_structure_v0_1.py) escribe [un JSON de evidencia](../artifacts/trinity_structure_research_v0_1.json), con versiones y hashes de entrada. Desde la raíz:

```powershell
uv run --locked python experiments/investigate_structure_v0_1.py
```

La corrida de esta investigación utilizó el Python existente en `.venv`, sin reinstalar dependencias: Python 3.12.15, NumPy 2.5.4 y SciPy 1.18.1. Los resultados son:

| Comprobación | Resultado | Alcance |
|---|---|---|
| Semilla existente | 259 instancias; 229 bolas; extensión 4r | Reejecución de auditoría y contraste con conteo de multiplicidades. |
| Tetraedro de lado 1.66 | Ternas con holgura ≈0.04159855; conjunto con holgura ≈−0.01653824 | Contraejemplo con valores analíticos y verificación numérica. |
| Bolas desiguales contenidas | Existe centro analítico con holgura 0.1; punto medio da −0.3 | SLSQP no declaró éxito; se conserva el diagnóstico y un testigo analítico distinto. |
| Conservación CRC | Masa 9 en tareas, campo y reparto | Ejemplo discreto; no es implementación completa de CRC. |
| Afinidad compilada | Contextos iguales, error cero | Identidad algebraica en un caso pequeño. |
| Agregación no invertible | Dos vectores diferentes producen campo (1,1) | Testigo de pérdida de información. |
| Paseo de incidencia | Error de unitariedad ≈4.46e−16, franjas previstas | Simulación compleja de 16 dimensiones, topología fija. |
| Información de camino | Probabilidades 0.5/0.5 tras ignorar etiquetas ortogonales | Control de distinguibilidad implementado en la lectura. |
| Modelo cuántico existente | Entropía 2Q ≈0.3236197063 para d/r=1; XXI cambia con orden | Reejecución del modelo actual; no nuevo benchmark. |
| Regresión acotada | 177 pruebas aprobadas en 8.72 s | Geometría, estructura, cuántica, recursión y diez módulos SID seleccionados. |

La regresión seleccionada no incluye toda la batería del repositorio ni el protocolo canónico de rendimiento SID. El script no prueba entrenabilidad ni implementa un solver geométrico certificado. Sus errores numéricos pequeños no son tolerancias universales para futuras escalas.

El JSON está en `artifacts/`, directorio ignorado por Git según la política actual. El script y este informe son las fuentes reproducibles nuevas; la evidencia local debe conservarse o exportarse junto a una entrega si se necesita revisión fuera de esta máquina.

## 14. Prioridad de investigación y decisión propuesta

La siguiente revisión debería cerrar primero **la identidad del modelo**, después su utilidad:

1. Ratificar perfiles separados para subsistemas cuánticos y rutas coherentes. Especificar cómo se relacionan, si realmente se necesita combinarlos.
2. Adoptar identidades separadas de geometría/módulo/instancia, escala por centro+radio y mapeo K conservativo.
3. Elegir una familia clásica con selección de trabajo útil y fijar la utilidad que el CRC estima. Sin ello, P04–P06 no tienen respuesta operacional única.
4. Medir CRC como política intercambiable sobre SID, frente a un control adaptativo con las mismas señales y otro con atributos geométricos compilados.
5. Incorporar una regla geométrica multiparental solo con objetivo, verificación y tratamiento de fallos numéricos; no asumir que más progenitoras mejoran la ejecución.
6. Mantener la primera dinámica direccional sobre puertos discretos, topología fija y salida predefinida. Después estudiar entrenamiento y la contribución de parámetros geométricos compartidos.
7. Autorizar crecimiento y profundidad adicional por evidencia de ahorro o capacidad, con presupuestos explícitos.

**Definición candidata final:** Trinity es una familia de sistemas de ejecución y modelos de estado cuyo espacio de cooperación se construye mediante bolas intersectantes y mundos recursivos. Su semántica reside en contratos de operadores, dependencias, transporte y estado; la geometría restringe y parametriza esos contratos. CRC orienta recursos mediante estimadores auditables. Cada perfil cuántico especifica su propio espacio de Hilbert, operaciones y observables. La estructura preferida es la que satisface las garantías y mejora un objetivo declarado frente a controles que comparten los mecanismos pertinentes.

Con la evidencia disponible, esa definición permite avanzar sin identificar «óptimo» con una cantidad de esferas, una profundidad máxima o una intensidad de concentración. Los parámetros óptimos de mapeo, capacidad y aprendizaje permanecen abiertos hasta evaluar una familia de problemas concreta.

## 15. Fuentes externas consultadas

Las fuentes se usan para ubicar mecanismos y restricciones, no como validación de Trinity. Consulta: 24 de octubre de 2026. Se enlazan también junto a las afirmaciones correspondientes.

1. Acar, Blelloch, Blume y Tangwongsan (2006). [An Experimental Analysis of Self-Adjusting Computation](https://www.cs.cmu.edu/~guyb/papers/ABBT06.pdf).
2. Mokhov, Mitchell y Peyton Jones (2018). [Build Systems à la Carte](https://www.microsoft.com/en-us/research/publication/build-systems-la-carte/).
3. Lobo, Vandenberghe, Boyd y Lebret (1998). [Applications of Second-Order Cone Programming](https://stanford.edu/~boyd/papers/socp.html).
4. Tao, T. (2007). [The Hahn-Banach Theorem, Menger’s Theorem, and Helly’s Theorem](https://terrytao.wordpress.com/2007/11/30/the-hahn-banach-theorem-mengers-theorem-and-hellys-theorem/), exposición matemática del autor.
5. Carstensen, Feischl, Page y Praetorius (2014). [Axioms of Adaptivity](https://arxiv.org/abs/1312.1171).
6. Watrous (2018). [The Theory of Quantum Information](https://cs.uwaterloo.ca/~watrous/TQI/).
7. Dernbach et al. (2019). [Quantum Walk Neural Networks with Feature Dependent Coins](https://link.springer.com/article/10.1007/s41109-019-0188-2).
8. Chagas y Portugal (2020). [Discrete-Time Quantum Walks on Oriented Graphs](https://arxiv.org/abs/2001.04814).
9. Schuld et al. (2019; prepublicación de 2018). [Evaluating Analytic Gradients on Quantum Hardware](https://arxiv.org/abs/1811.11184).
10. Larocca et al. (2025; prepublicación de 2024). [Barren Plateaus in Variational Quantum Computing](https://arxiv.org/abs/2405.00781).
11. Bronstein, Bruna, Cohen y Veličković (2021). [Geometric Deep Learning: Grids, Groups, Graphs, Geodesics, and Gauges](https://arxiv.org/abs/2104.13478).
12. Orús (2014). [A Practical Introduction to Tensor Networks](https://arxiv.org/abs/1306.2164).
