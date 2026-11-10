# Trinity-QCD v0.2 · Ampliación A1: dinámica y aprendizaje de nubes de relevancia

**Fecha:** 10 de noviembre de 2026, America/Mexico_City. **Estado:** PROPUESTA de investigación. **Base:** [reformulación v0.2 de ND-01–ND-19](Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md). **Alcance:** ampliar su estado persistente, reponderación, preparación, asignación de crédito, memoria regional y evaluación. No constituye aprobación de las decisiones, un motor definitivo ni una nueva validación de utilidad.

Esta ampliación se lee con v0.2 y precisa las necesidades indicadas en §9. No reemplaza geometría, referencias tipadas, mediación intramundo ni las distinciones entre probabilidad, amplitud y utilidad. Los ejemplos anteriores de dos referencias conservan su alcance; se añade un candidato de tres referencias con predicciones analíticas que puede estudiarse antes de implementar un motor.

## 1. Recomendación y límites científicos

La opción inicial más defendible es **memoria clásica persistente y ejecuciones cuánticas nuevas por episodio**, con dos familias aprendibles separadas: pesos de participación y fases. La hija H coordina contexto, versiones y resultados de circuitos completos. No observa una rama durante una ejecución ni le asigna individualmente la recompensa de una superposición.

La nube debe aprender una **configuración de cooperación**, no necesariamente una referencia ganadora. En un circuito coherente, la utilidad contiene términos cruzados entre operaciones. La misma referencia puede ayudar o perjudicar según las otras referencias, fases y entrada. Por ello, «concentrar relevancia» significa ajustar el soporte y sus pesos hacia configuraciones útiles; no se impone minimizar siempre la entropía ni hacer π→una delta.

Se recomienda comparar tres mecanismos de reponderación: normalizar masas CRC; softmax contextual; y una combinación de prior CRC con corrección aprendida. Ninguno reemplaza la elegibilidad SID, los permisos ni la autoridad geométrica. Como primer candidato cuántico se conserva SELECT más recombinación y lectura explícita; la amplificación de amplitudes sigue siendo una extensión condicionada a disponer de un verificador coherente, no un sinónimo de aprendizaje.

**Clasificación epistemológica:** **O** documentado en Trinity o en la solicitud; **M** consecuencia matemática con supuestos expresos; **P** contrato o configuración propuestos; **H** hipótesis empírica aún abierta. Un umbral numérico propuesto no es evidencia observada. La revisión bibliográfica es dirigida, no exhaustiva.

## 2. Estado persistente y ciclo formal

### 2.1 Dos estados y dos relojes

Al comenzar el episodio ℓ:

\[
Z_\ell=(\theta_\ell,h_{H,\ell},\mathcal R_\ell,
v_\ell,\mathcal C_\ell),
\]

donde θ son parámetros, h_H es memoria regional clásica autorizada, R es una vista de relevancia, v reúne versiones y C es un caché clásico de planes/metadatos. El snapshot de geometría y catálogo se identifica aparte mediante hash. No se incluyen copias persistentes de un estado cuántico desconocido ni resultados no autorizados de los mundos interiores.

\[
\rho^{(\ell)}_0=\operatorname{Prepare}(x_\ell,Z_\ell),\qquad
\rho^{(\ell)}_{t+1}=\mathcal U^{(\ell)}_t\rho^{(\ell)}_t
\mathcal U^{(\ell)\dagger}_t.
\]

Después de medición y evaluación se recibe un lote clásico o_ℓ y se calcula:

\[
h_{H,\ell+1}=F_H(h_{H,\ell},o_\ell,\text{mensajes autorizados}),\quad
\theta_{\ell+1}=\operatorname{Update}(\theta_\ell,\widehat{\nabla J}_\ell),
\quad\mathcal R_{\ell+1}=\operatorname{View}(\theta_{\ell+1},h_{H,\ell+1}).
\]

ℓ es aprendizaje/comunicación entre episodios; t es evolución dentro de un circuito congelado. La medición se expresa como instrumento cuando se requieren resultados y estado posterior. No se usa ρ→ρ·recompensa seguido de normalización como actualización unitaria. Preparar un estado nuevo presupone entrada clásica reproducible o disponibilidad explícita de nuevas copias; una entrada cuántica desconocida requiere otro contrato.

**Ciclo P:** validar snapshot y elegibilidad → construir relevancia contextual → preparar → participar/recombinar → medir → evaluar todos los intentos → actualizar memoria/parámetros → publicar una versión nueva. Durante la ventana coherente, H puede conocer el circuito compilado; no recibe un mensaje que diga qué alternativa de SELECT «ocurrió».

### 2.2 Qué persiste y qué puede expirar

Los parámetros aprendidos pueden durar más que una observación. Una señal CRC vencida no autoriza usarla como dato actual; un modelo que fue entrenado con ella debe conservar procedencia y evaluar deriva. Separar: vigencia de evidencia, vigencia de un plan compilado, revisión del modelo y horizonte de memoria. Persistencia no significa confianza eterna ni una nueva excepción al TTL del CRC.

Cada actualización se identifica por episodio/lote y versión de parámetros. Duplicados idénticos no se aplican dos veces; una colisión de ID o una derivada calculada sobre otra geometría/catálogo se rechaza. En el primer estudio, usar aprendizaje sincrónico. Gradientes asíncronos obsoletos requieren una política nueva de aceptación y sesgo, no mezcla silenciosa.

## 3. Relevancia, puntuaciones y reponderación contextual

### 3.1 Objetos que se mantienen separados

\[
R_i(u;Z,x)\ge0,\qquad
m_{ik}=\int_{\Omega_{ik}}R_i(u;Z,x)\,d\Omega,
\qquad s_r=f_{\theta_r}(x,h_H).
\]

R es intensidad o relevancia no negativa; m, una masa de relevancia; s, un logit real adimensional. Se reserva **s para logits** en esta ampliación: la cantidad no negativa llamada s en §3.1 de v0.2 pasa a llamarse **w_r**. La notación cambia, no la semántica anterior. Las puntuaciones pueden ser negativas; no se introducen como relevancias negativas en `RelevanceField`.

La nube persistente es una función aprendida y su estado, no necesariamente el mismo vector fijo en todos los contextos. Para mostrar relevancia direccional se pueden agregar masas por región y conservar la relevancia total A_i aparte. Una política normalizada pierde información sobre escala absoluta: dos campos proporcionales generan la misma π aunque puedan tener distinta urgencia o carga. No se reconstruye esa escala a partir de π.

### 3.2 Tres candidatos y un control

La máscara e_r procede de SID, permisos y ruta válida. E={r:e_r=1} se congela por ejecución. Se consideran:

| Candidato | Distribución sobre E | Alcance y riesgo |
|---|---|---|
| C0, CRC normalizado | p_r=w_r/Σ_(j∈E)w_j, con w_r≥0 | Mantiene interpretación de masa; ceros y caducidad requieren respaldo. |
| C1, softmax contextual | p_r=exp(s_r/τ)/Σ_(j∈E)exp(s_j/τ) | Aprende preferencias relativas; no conserva masa CRC ni predice acierto por definición. |
| C2, prior con corrección | p_r=μ_r exp(s_r/τ)/Σ_(j∈E)μ_j exp(s_j/τ) | μ puede repartir masa CRC entre referencias; un cero de μ excluye ese soporte salvo respaldo explícito. |
| C3, fijo/uniforme | p_r=1/|E| o prior congelado | Aísla el valor de reponderar, separado del valor de aprender fases. |

τ>0 es temperatura de la política, sin significado termodinámico. Computar con log-sum-exp y máscara antes de normalizar. Si E es vacío, devolver abstención o fallo de elegibilidad; no preparar una superposición ficticia. NaN/Inf o un prior inválido producen error o respaldo registrado.

**Propuesta inicial:** evaluar C0 y C1 primero; añadir C2 si las señales CRC aportan información contextual medible. No dar simultáneamente al prior y al logit copias no identificadas de la misma señal. Comparar contra un planificador con los mismos rasgos, sin geometría, para detectar simple reetiquetado de prioridades.

### 3.3 Conservar alternativas sin prometer exploración cuántica

Una mezcla explícita con prior elegible normalizado μ̄ permite

\[
\pi_r=(1-\varepsilon)p_r+\varepsilon\bar\mu_r,
\qquad0\le\varepsilon<1.
\]

Con μ̄ uniforme y ε>0 se obtiene π_r≥ε/|E|. Esto conserva soporte en la preparación; **no garantiza** que una referencia sea observada individualmente ni que la probabilidad de cada respuesta final sea positiva: la interferencia puede anular resultados. Evitar llamar a ese suelo «tasa de ejecución de cada rama».

Para penalizar colapso prematuro proponer

\[
J=\mathbb E[r]-\lambda\mathbb E[C]
-\beta\,D_{KL}(\pi\|\bar\mu)
-\kappa\,D_{KL}(\pi_\theta\|\pi_{\rm anterior}),
\]

con soporte común e hiperparámetros registrados. El último término compara el modelo anterior y nuevo sobre **el mismo contexto y la misma máscara**, no episodios incompatibles. β,κ pueden ser cero en ablaciones. Un bonus de entropía clásica tiene precedentes [S1], pero no garantiza aprendizaje coherente, ausencia de mesetas ni superioridad Trinity. No se propone implementar SAC como requisito.

Si se usan alias/subregiones, una entropía uniforme por etiqueta favorece artificialmente catálogos con más etiquetas. Un prior μ dividido proporcionalmente y una KL relativa ayudan a conservar significado; además hay que transportar operaciones, fases y lectura. En un refinamiento de la misma referencia, sumar masas y no multiplicar recompensa por alias.

No reducir τ ni ε solo para conseguir una figura más concentrada. Fijar calendarios por validación y comparar recompensa real. Una política de exploración de **circuitos completos** —variar fases o configuraciones entre episodios— es distinta de observar una rama dentro de un circuito. Si se realizan episodios de diagnóstico por referencia individual, se etiquetan como selección clásica y su coste se suma.

### 3.4 Relación con CRC: conservación espacial, no inmutabilidad temporal

El CRC existente usa responsabilidades K_ij≥0 con Σ_iK_ij=1 y m=Kq, q_j≥0; entonces Σ_i m_i=Σ_jq_j para un lote. Esto conserva masa **al mapear ese lote**. No obliga a que la masa total sea igual tras recibir observaciones nuevas, retirar tareas terminadas o cambiar estimaciones.

Una softmax conserva suma uno y **no conserva** la masa/escala de q; por eso es una política derivada, no un reemplazo de `RelevanceField.update`. El adaptador debe recibir snapshots y devolver `ParticipationDistribution`, manteniendo los registros CRC originales. El coste permanece separado de relevancia hasta la función de utilidad o política declarada; no se transforma un segundo en un logit sin normalización expresa.

La propuesta CRC archivada contempla suavizado R⁺=(1−a)R+aR̂. El perfil implementado es por eventos, con versión, caducidad y sin difusión autónoma. No se atribuye a ese código el filtro ni aprendizaje por recompensa que se propone aquí. Si se añade suavizado, debe retirar contribuciones terminales sin conservarlas mediante inercia y respetar versiones/máscaras; su beneficio requiere una ablación.

## 4. Preparación cuántica y aprendizaje de combinaciones

### 4.1 Correspondencia candidata

Para cada episodio, preparar

\[
|a_\theta(x,h)\rangle=\sum_{r\in E}\sqrt{\pi_r(x,h)}|r\rangle,
\quad D_\varphi=\sum_re^{i\varphi_r(x,h)}|r\rangle\langle r|,
\]

y usar operaciones conocidas U_r sobre una firma común de datos. Con recombinador B fijo inicialmente:

\[
V=(B^\dagger\otimes I)\operatorname{SELECT}
(D_\varphi\otimes I),\quad
\operatorname{SELECT}=\sum_r|r\rangle\langle r|\otimes U_r.
\]

El estado inicial de V es |a⟩⊗|ψ(x)⟩. Equivale a incluir PREPARE en el circuito completo, pero **no se deshace automáticamente D_φ**. Al medir C=b, el bloque sobre datos es Σ_r B*_(rb)√π_r e^(iφ_r)U_r. Las probabilidades de preparación no son por sí mismas los coeficientes de una LCU: éstos dependen también de B. El caso especial B=PREPARE de v0.2 sigue produciendo coeficientes π, no √π.

Esta codificación por raíces es P: reproduce π al medir C antes de recombinar. No se afirma que toda noción de relevancia deba transformarse así. Comparar con: selección clásica; mezcla desfasada de las mismas operaciones; ansatz que prepare amplitudes sin imponer una softmax; y pesos que parametrizan generadores hermíticos. Preparaciones distintas pueden introducir costes, restricciones o sesgos de expresividad diferentes [S4].

Se mantienen las restricciones de v0.2: firmas compatibles, acceso controlado disponible, fase de implementación fijada, entorno modelado y ninguna copia de datos desconocidos. Descartar C da Σπ_r U_rρU_r† y no permite detectar fases en D solo. Una medida sensible en C o conjunta y su recompensa deben estar escritas antes del entrenamiento.

### 4.2 Fórmula que demuestra por qué el crédito es conjunto

Para entrada pura fija, operaciones y lectura fijas, escribir α_r=√π_r e^(iφ_r). Un observable de recompensa O define una matriz hermítica M sobre las alternativas:

\[
J_{\rm ejec}=\alpha^\dagger M\alpha,
\qquad
M_{rs}=\langle\psi|U_r^\dagger O^{B}_{rs}U_s|\psi\rangle,
\]

donde O^B=(B⊗I)O(B†⊗I) y O^B_rs es su bloque en C. Si 0≤O≤I, entonces 0≤M≤I para este subespacio de entrada. Para datos mixtos se reemplaza el producto por la traza apropiada.

\[
J_{\rm ejec}=\sum_r\pi_rM_{rr}
+2\sum_{r<s}\sqrt{\pi_r\pi_s}
\operatorname{Re}[e^{i(\varphi_s-\varphi_r)}M_{rs}].
\]

Un estimador de utilidad aislada de r solo estima M_rr y no determina los términos cruzados. **No existe una recompensa individual observada de cada rama** en este experimento. Aprender α conjuntamente ya permite aprender combinaciones, sin enumerar todos los subconjuntos. No asegura que se cubra cualquier posible estrategia de cooperación.

La forma cuadrática contiene interacciones por pares de alternativas. Una cooperación secuencial de varias operaciones se modela con catálogos de composiciones o varias capas SELECT, con registros y workspace declarados. Enumerar todos los programas de longitud L puede crecer como M^L; una parametrización secuencial/estructurada es una alternativa a estudiar, no una capacidad gratuita del ejemplo mínimo.

### 4.3 Derivadas y actualizaciones válidas

Para M fijo en la derivación, π_r>0 y softmax sin suelo, con z_r=α_r* (Mα)_r:

\[
\frac{\partial J}{\partial\varphi_r}=2\operatorname{Im}z_r,
\qquad
\frac{\partial J}{\partial s_r}
=\frac{\operatorname{Re}z_r-\pi_rJ}{\tau}.
\]

Las derivadas suman cero respecto a una fase común o un desplazamiento común de logits, como exige la invariancia. Eliminar redundancia fijando φ_0=0 para una referencia ancla; registrar la convención al cambiar la máscara. Los logits pueden centrarse sin cambiar la distribución.

Con suelo ε se usa la cadena completa:

\[
\frac{\partial\pi_r}{\partial s_l}
=\frac{1-\varepsilon}{\tau}p_r(\delta_{rl}-p_l),
\qquad
\frac{\partial J}{\partial\pi_r}=\frac{\operatorname{Re}z_r}{\pi_r}.
\]

No sustituir p por π en la regla de softmax cuando ε>0. Si B, U, datos o coste también dependen de θ, incluir sus derivadas; las fórmulas anteriores no contienen esos términos. Para un cociente postseleccionado, derivar numerador y denominador, y reportar utilidad por intento con fallos.

En simulación pequeña proponer derivadas analíticas/adjuntas, verificadas por diferencias centrales. En hardware derivar probabilidades/expectativas por puerta y luego aplicar cadena, revisando generadores controlados y parámetros compartidos [S2]. REINFORCE corresponde al baseline de selección realmente muestreada; no se aplica a un índice r que no fue observado [S5]. Estimar M completo es opcional y cuesta O(M²) entradas; no es un requisito de entrenamiento ni un observable gratuito.

**Actualización P:** maximizar J con lotes de episodios completos, θ⁺=θ+ηĝ, temperatura y suelo fijos en el primer estudio. Comparar descenso/ascenso de lote con Adam bajo el mismo presupuesto; no afirmar convergencia global. Un gradiente pequeño puede deberse a simetría, saturación, datos insuficientes o mesetas; su causa se investiga. Tampoco el parámetro aprendido equivale a una derivada espacial sobre la esfera.

## 5. Hija H, memoria regional y comunicación

### 5.1 Función persistente conservada

Se mantiene D2 de v0.2: H es hija regional admisible, con identidad y estado propios, mismo mundo/Tier que sus progenitoras. Coordina referencias y contribuciones de acuerdo con permisos; no adquiere acceso al mundo interior de A o B por contención. Genealogía y suscripciones siguen separadas.

El estado h_H debe ser acotado: contexto autorizado y su vigencia, estadísticas de episodios/circuitos completos, número de intentos y fallos, costes observados, versiones y una caché de configuraciones. Un esquema inicial puede almacenar medias y conteos por contexto/catálogo, últimas observaciones autorizadas y configuraciones candidatas. No almacenar una tabla de «recompensa de la rama r» inferida de una ejecución coherente.

Actualización candidata por observación nueva: b⁺=(1−a)b+a·u(o), donde u es un resumen autorizado. Conteos no se filtran como medias; cada componente declara su unidad y regla. Cambios de participantes/versiones invalidan entradas incompatibles. Al retirarse A no se borra el linaje ni toda la memoria de B; se aplican permisos de conservación y ámbito de cada dato.

### 5.2 Memoria y gradiente no son automáticamente aprendizaje recurrente

Primera opción P: F_H es una regla explícita no entrenable, y h_H se trata como contexto fijo al calcular el gradiente de un episodio. Se aprende una recompensa contextual de un paso; no se afirma optimizar el retorno de una trayectoria larga.

Si se aprende F_H o se busca recompensa diferida, hay que modelar el proceso secuencial, la política de observación y el crédito temporal: propagación por el historial, truncación o un algoritmo de RL con sus supuestos y coste. La literatura sobre observación parcial muestra por qué una memoria puede ayudar [S6], pero no demuestra que la implementación regional sea superior a una memoria plana equivalente.

Los parámetros θ también son memoria de experiencia. «Sin memoria regional» significa h_H ausente o reiniciado, **no** eliminar θ aprendido. En evaluación congelar θ cuando se quiera aislar el valor del contexto histórico. En evaluación online dar a todos los modelos el mismo presupuesto de actualización y distinguir adaptación por θ de adaptación por h.

### 5.3 Reuso y papel causal de H

Cachear circuitos, estadísticas y parámetros clásicos compatibles; no cachear como copia un estado cuántico desconocido. Una configuración histórica exitosa puede fallar al cambiar contexto, versiones o fase; el caché necesita clave, caducidad y revalidación. Utilizar la estadística como prior, no como garantía de éxito.

Comparar: H activa con memoria; H activa sin contexto persistente; mediador plano con **idéntica** memoria e información; mediador plano sin ella. Si H y el plano reciben la misma historia y aplican la misma función de estado/modelo, producen las mismas distribuciones por construcción. No puede reclamarse entonces una ventaja predictiva de la identidad geométrica de H; solo pueden diferir costes, garantías o restricciones de implementación. Quitar historia al plano crearía un control desigual.

La mediación cuántica/híbrida permanece posterior. Un registro regional que distinga r reduce interferencia al marginalizarlo, salvo que se deshaga coherentemente; compartir mensajes clásicos durante la ventana no puede simular esa limpieza. La hija inicial administra el episodio completo antes/después y no altera arbitrariamente sus ramas.

## 6. Prototipo propuesto: A, B, H y tres referencias

### 6.1 Instancia, operaciones y estado inicial

Conservar la instancia regional de v0.2: A=(0,0,0), B=(1,0,0), radios uno; H=(1/2,0,0), radio 1/4, márgenes 1/4. A,B proceden de `base:0:0` y `base:1:0`; H usa R1, generación posterior pero el mismo Tier/mundo. Una envolvente contextual centrada en (1/2,0,0), radio 2, contiene las bolas. No se asigna un cúbit por esfera.

Tres referencias con firma D=C² y fases de implementación fijas:

\[
U_0=I,\qquad U_1=X,\qquad U_2(\beta)=R_y(2\beta)
=\begin{pmatrix}\cos\beta&-\sin\beta\\\sin\beta&\cos\beta\end{pmatrix},
\quad\beta\in[\pi/12,5\pi/12].
\]

El catálogo puede asignar U_0 local a A y U_1,U_2 a B, mediadas por H para la cooperación. Que sean servicios de B no requiere que una amplitud cambie de posición; las referencias guardan anclaje regional, propietario y firma. La geometría valida cooperación; I,X,R_y son decisiones operacionales P, no leyes geométricas.

Control C=C³, datos |0⟩, amplitudes α_r=√π_r e^(iφ_r), recombinador Fourier fijo:

\[
F_{jr}=\frac{e^{2\pi i jr/3}}{\sqrt3},\qquad
|\Psi\rangle=(F^\dagger\otimes I)
\sum_{r=0}^2\alpha_r|r\rangle U_r|0\rangle.
\]

Medir C; recompensa R=1 si C=0, R=0 en los otros casos. Conservar todos los intentos. Esta lectura es sensible al control; no contradice la invariancia de la marginal de D respecto de fases. La «respuesta correcta» de este diagnóstico es un puerto de salida especificado y una probabilidad analítica verificable. **No es una aplicación que demuestre utilidad real o ventaja:** es una tarea controlada para comprobar cooperación y aprendizaje de nubes.

Preparación inicial π=(1/3,1/3,1/3), fases (0,0.6,−0.8) rad como caso no óptimo. Probar además fases cero, fases aleatorias y varias inicializaciones. H mantiene contexto β, versiones, historial permitido y resultados agregados por circuito.

### 6.2 Predicciones analíticas falsables

Definir v_0=(1,0), v_1=(0,1), v_2=(cosβ,sinβ). Entonces:

\[
P(C=0)=\frac13\left\|\sum_r\alpha_rv_r\right\|^2
=\alpha^\dagger\frac{G_\beta}{3}\alpha,
\quad
G_\beta=\begin{pmatrix}1&0&\cos\beta\\0&1&\sin\beta\\\cos\beta&\sin\beta&1\end{pmatrix}.
\]

Los autovalores de G_β son {2,1,0}. Un vector propio normalizado de autovalor 2 es (cosβ/√2,sinβ/√2,1/√2). Por tanto:

\[
P_{\max}=2/3,\qquad
\pi^*=(\cos^2\beta/2,\sin^2\beta/2,1/2),\quad
\varphi^*=(0,0,0)
\]

hasta fase común. Para β=π/4, π*=(1/4,1/4,1/2). El mejor uso de una sola referencia alcanza 1/3. El mejor uso de cualquier par alcanza

\[
P_{\le2}=\frac{1+\max(\cos\beta,\sin\beta)}3<2/3.
\]

En β=π/4 resulta aproximadamente 0.56904, frente a 0.66667 de las tres. La distribución óptima tiene entropía 1.5 bits: **el óptimo no es colapso en una referencia**. Intercambiar fases por una fase relativa π en la tercera referencia con π* reduce la probabilidad de salida cero a cero; así se separan nubes de pesos y fases favorables.

Para β uniforme en el intervalo propuesto, la mejor distribución **fija** alcanza recompensa media 1/3+1/π≈0.65164, mientras la distribución contextual óptima alcanza 2/3≈0.66667. La diferencia, aproximadamente 0.01502, permite comprobar aprendizaje de pesos contextuales frente a aprender solo fases con pesos constantes. Se elige este intervalo relativamente amplio para no diseñar una comparación de pesos con efecto casi indetectable. Estas cotas corresponden al objetivo sin penalizaciones; las regularizaciones se reportan aparte.

La selección clásica, con el mismo registro de control desfasado antes de F† y la misma lectura, produce P(C=0)=1/3 para cualquier π. Esto es una diferencia del mecanismo bajo un contrato deliberadamente sensible a coherencia, no superioridad sobre algoritmos clásicos generales: un cálculo clásico de G y un circuito cuántico plano reproducen el diagnóstico, sin necesitar geometría ni H activa.

Con suelo ε=0.02 y prior uniforme, π* sigue siendo representable en el intervalo de β, pues π*_r>ε/3. La distribución previa al suelo necesaria es p*=(π*−ε/3)/(1−ε). Su representabilidad por un **ansatz concreto de f_θ** debe comprobarse; no se deduce de la posibilidad matemática de asignar logits libres por contexto.

### 6.3 Codificación finita sin motor definitivo

Una implementación candidata en bits usa C=`00,01,10` y relleno `11`, más un cúbit de D: seis amplitudes lógicas y ocho codificadas, tres cúbits de representación sin auxiliares adicionales. Extender Fourier por identidad en relleno y SELECT por un bloque identidad; nunca poblar `11`.

Para π positiva, una preparación real explícita es P=R_02(γ₂)R_01(γ₁), donde cada R es una rotación de dos niveles con identidad en los demás:

\[
\gamma_1=2\arcsin\sqrt{\pi_1},\qquad
\gamma_2=2\operatorname{atan2}(\sqrt{\pi_2},\sqrt{\pi_0}).
\]

Así P|0⟩=(√π_0,√π_1,√π_2). Aplicar después D_φ y SELECT, y finalmente F† fijo. Esta preparación es un contrato de matriz, no una promesa de coste constante para M grande. Las derivadas físicas se calculan por sus puertas y cadena, no aplicando sin revisión dos desplazamientos a un logit.

Si π_0+π_2=0 en un caso de frontera, fijar γ₂=0: el estado ya es |1⟩ y no se evalúa atan2(0,0). Los ceros que resultan de máscaras se preparan por una extensión explícita; no se diferencian fórmulas singulares como si siguieran en el interior de la softmax.

No se implementa aquí el motor ni el entrenamiento. Las identidades de esta sección permiten un oráculo independiente pequeño y criterios de rechazo antes de construirlo.

## 7. Experimentos: separar matemáticas, aprendizaje, memoria y arquitectura

### E-A. Conformidad matemática previa

Comprobar preparación, unitariedad, base, relleno, Σprob=1, fórmula G, óptimo espectral, cota de dos referencias y gradientes. Casos β=π/12,π/4,5π/12; distribuciones uniformes, óptimas y aleatorias; fases 0,π/2,π y genéricas; máscara de tres/dos/una/cero referencias. Recalcular la lectura y dimensión efectiva cuando cambia la máscara: no reutilizar sin declarar la cota 1/3 de una configuración Fourier distinta.

Aceptar matrices pequeñas con ||U†U−I||₂≤1e-10, error absoluto de probabilidades≤1e-10 y derivadas con error≤1e-6·max(1,|g|) frente a diferencias centrales estables en varios h. Tests de aliasado, datos vencidos, idempotencia, permisos y fuga de relleno son obligatorios. Un fallo bloquea el ensayo de aprendizaje; conservar resultados y causa. Estas tolerancias son P para simulación exacta pequeña, no especificaciones de hardware.

### E-B. Aprender pesos y fases contextualizados

Comparar: C0/C1/C2; pesos fijos/fases aprendidas; pesos aprendidos/fases fijas; ambos aprendidos; selección clásica; mezcla desfasada; control coherente; circuito plano de igual familia. H sin memoria de contexto es suficiente aquí porque β está visible: la ausencia de beneficio de h es un control negativo deseable.

Proponer f_s y f_φ pequeños sobre rasgos públicos de β y contexto autorizado, iguales en H y plano. Empezar lineal; solo ampliar a una capa pequeña por validación y registrar incapacidad de representación. No suministrar π* ni fases óptimas al modelo como entrada/inicialización; la solución analítica es un control/oráculo de evaluación, que también se permite como baseline eficiente.

Configuración candidata, antes de medir: diez datasets independientes de β con 32 contextos de entrenamiento, 16 de validación y 128 de prueba, β uniforme en el intervalo; cinco inicializaciones por dataset, máximo 500 actualizaciones por ejecución. Los contextos de prueba se congelan y se evalúan con θ fijo. Guardar números y generador, no solo semillas. El aprendizaje online en prueba, si se estudia después, constituye otro protocolo con presupuesto idéntico para todos.

Métrica primaria de aprendizaje: regret realizable medio 2/3−P_θ(C=0) en prueba, más penalizaciones/costes por separado. Umbral inicial P: regret≤0.005 y mejora de recompensa frente a 1/3≥0.20 con IC por dataset; para afirmar aprendizaje contextual de pesos, exigir además mejora frente al mejor modelo de pesos fijos/fases contextuales de al menos 0.005, con IC emparejado que excluya ese margen. Aceptar conjuntamente solo si no hay fallos de conformidad. Un umbral de regret 0.02 sería insuficiente: permitiría superar el ensayo sin mejorar los mejores pesos constantes. A β=π/4, superar la cota analítica de cualquier par comprueba utilización ventajosa de tres alternativas bajo este contrato, no utilidad arquitectónica. Si el ansatz no expresa la familia óptima, reportar también su mejor aproximación conocida y no atribuir todo el fallo al optimizador.

Exacto primero, muestreo después con presupuesto de shots separado. Informar entropía, KL, soporte, sensibilidad a fase, variación de π con β, gradientes y éxito por **intento**. No optimizar entropía como métrica final de utilidad. Un modelo puede mejorar sin concentrarse más; otro puede concentrarse y empeorar.

### E-C. Memoria regional: prueba positiva y control equivalente

Añadir bloques con modo q∈{0,1} equiprobable y operación proporcionada por el entorno U_2=(-1)^qR_y(2β). El entorno suministra **SELECT controlado explícito**, construido desde primitivas conocidas con fase fijada; no se presupone control de una caja negra desconocida. El aprendiz no recibe q como rasgo corriente. Una señal clásica autorizada de B al inicio del bloque comunica q a H; h lo conserva durante ese bloque, con versión. Cada bloque usa un identificador opaco nuevo no correlacionado con q.

La señal es una calibración/observación disponible antes de las ejecuciones, no una etiqueta de éxito de la ejecución futura. El mismo mensaje y su coste están disponibles al mediador plano. Alternar bloques independientes con y sin señal; probar pérdida/expiración de señal. Las reglas de cierre de bloque reinician el contexto pertinente y preservan θ aprendido.

Con θ congelado en evaluación, información completa de q y fase φ_2=−πq se recupera el máximo 2/3. Sin información de q y promediando modos independientes, los términos cruzados con la tercera alternativa se anulan; los otros dos son ortogonales. Así la recompensa media máxima es 1/3. La diferencia prueba el valor del contexto histórico en **este problema parcialmente observable diseñado**, no una propiedad exclusiva de la geometría. H con h y plano con el mismo h deben ser predictivamente equivalentes si implementan la misma función.

Usar trayectorias de evaluación nuevas, parámetros congelados y ninguna recompensa/etiqueta de prueba para actualizarlos; h puede consumir solo las señales históricas autorizadas que el protocolo permite. En una segunda variante online, permitir actualizaciones de θ a todos con igual presupuesto y reportar adaptación: el modelo «sin h» todavía puede guardar experiencia en θ y no conserva necesariamente la cota 1/3 tras aprender dentro de un bloque.

Las máscaras, una vez congeladas, no cambian en mitad de una superposición para reflejar una recompensa. Si una señal expira, afecta a la siguiente preparación o invalida el episodio según contrato, sin editar amplitudes retrospectivamente.

### E-D. Utilidad real de coordinación y generalización estructural

No usar E-B/E-C como prueba de beneficio de H: ambos admiten soluciones analíticas y un control plano equivalente. Para utilidad arquitectónica reutilizar T1 de v0.2 y añadir secuencias de cooperación con cambios de operaciones/versiones, cachés de planes, participantes que se retiran y cargas con reutilización baja/alta. Comparar al menos cuatro configuraciones: H con/sin h y plano con/sin h; cruzar mecanismos cuando compartan la misma utilidad externa.

El plano debe tener las mismas funciones, memoria, permisos, datos, presupuesto de búsqueda y verificación. «Sin H activa» puede conservar registro de geometría/progenitura y ejecutar centralmente sus funciones: es una ablación, no eliminación automática de la arquitectura original. No atribuir a H un ahorro que provenga de darle un caché negado al control.

Separar generalización en: contextos nuevos dentro de la familia; modos/trayectorias nuevas; y mundos/catálogos/relaciones no vistos. E-B solo prueba la primera; E-C una memoria contextual construida; ninguna demuestra transferencia recursiva. Congelar splits por mundo/contexto relacionado para evitar fuga por planes repetidos. Mantener tareas sin estructura favorable para detectar sobreespecialización.

Criterio candidato de utilidad: ≥10% menos tiempo total a calidad no inferior por más de un punto porcentual, memoria dentro del presupuesto común y sin menor verificación; o una mejora de calidad a presupuesto fijo, escogida **antes** como objetivo primario. IC de efectos emparejados por mundo/dataset, multiplicidad controlada y potencia estimada con piloto separado. IC que abarque mejora y perjuicio práctico es inconclusión; IC que excluya el mínimo útil descarta esa utilidad en la carga, aunque el código sea correcto.

## 8. Contratos e invariantes de implementación candidata

Esta sección especifica qué se comprobaría; no implementa ni aprueba el backend.

| Contrato | Entradas/salidas mínimas | Invariantes y errores |
|---|---|---|
| `CloudState` | θ, contexto, h permitido, versiones → logits/masas y fases | Unidades, notación s/w, parámetros finitos; sin lectura de amplitudes. |
| `EligibilitySnapshot` | SID, permisos, catálogo, rutas → E | No se modifica por R ni recompensa; E vacío explícito. |
| `ParticipationDistribution` | C0/C1/C2, τ,ε,μ,E → π | π≥0, suma uno, cero fuera de E; fuente y fallback identificados. |
| `EpisodePlan` | snapshot, operaciones, π,φ,B, preparación y POVM | Versiones congeladas; fases, firmas y workspace compatibles. |
| `EpisodeOutcome` | conteos/exactos, costes, fallos, denominadores | Procedencia exacto/shots/hardware; todos los intentos, no solo éxitos. |
| `RewardBatch` | resultado, evaluador/versión, contexto permitido | Recompensa verificable del episodio; ninguna recompensa ficticia por rama. |
| `RegionalMemory` | mensajes autorizados y lotes → h nuevo | Ámbito, TTL, tamaño máximo, deduplicación y retiro selectivo. |
| `ParameterUpdate` | θ_version, datos/gradientes, optimizador → θ nuevo | Idempotencia, cadena completa, política de fallo y trazabilidad. |

Conservar casos negativos: prior vacío/cero, score no finito, alias, referencia revocada, modelo obsoleto, señal caducada, resultado tardío, reinicio de h, fase mal documentada, marcador de camino y doble actualización. No corregir errores de amplitud mediante renormalización silenciosa.

Ejemplo de trazabilidad: un mensaje `REGIONAL_RESULT` autorizado de un episodio publica la media de recompensa y coste de un **circuito completo** bajo una versión. H actualiza su resumen; una nueva distribución lleva nueva revisión. La misma publicación duplicada no modifica dos veces los parámetros. Una simple estadística de éxito de SELECT no transforma la genealogía ni crea una referencia nueva.

## 9. Integración explícita en ND-01–ND-19

Cada fila conserva las exigencias de contexto, alternativas, evidencia y validación de v0.2 y añade esta precisión. Los mecanismos matemáticos están en §§2–6; los experimentos falsables en §7; los costes en §10. Todas las modificaciones permanecen P/H salvo las identidades M demostradas.

| ND | Decisiones que se conservan | Ampliación y criterio de cierre adicional |
|---|---|---|
| ND-01, geometría | A,B,H, R1, IDs, Tier y contención | Tres referencias no requieren tres nuevas esferas. Reconstruir la misma instancia y mantener geometría al aprender. |
| ND-02, nube | Dirección/punto/región separados | R,m,w,s,π,α y salida distintos; nube como función contextual persistente. Probar escala, área, agregación, alias y entropía relativa. |
| ND-03, referencias | Contrato tipado, propietario y mediación | Asignar versiones, operaciones conocidas y rasgos al logit; máscara antes de preparar. La puntuación alta no crea elegibilidad. |
| ND-04, relaciones | H comunica y posee estado propio | Memoria regional de episodios/cooperación, nunca crédito imaginario por rama. Probar permisos y retiro sin borrar genealogía. |
| ND-05, registros | Control ≠ esfera física, datos y workspace explícitos | C³⊗C², relleno a ocho amplitudes sin fuga. Persistir θ/h, no coherencia entre tareas. |
| ND-06, participación | SELECT unitario, sin desplazamiento obligatorio | Preparación Givens más Fourier fijo; no exigir biyección de referencias semánticas. Probar extensión de relleno y máscara. |
| ND-07, operaciones | Firmas, fases, canales y entorno | I,X,R_y(2β) y modo de fase explícito; aprender combinación de estas operaciones, no invención geométrica de puertas. |
| ND-08, protocolo | Ventana coherente y medida explícita | Dos relojes ℓ/t, ciclo de recompensa y actualización versionada. Comprobar que nueva recompensa solo afecta a episodios posteriores. |
| ND-09, interferencia | Indistinguibilidad y lectura sensible | Gram de tres alternativas; peso y fase óptimos conjuntos, pérdida de términos cruzados por marcas. No inferir utilidad de un único peso. |
| ND-10, H/Tiers | H intramundo ≠ anfitrión entre Tiers | F_H inicial fijo; memoria H frente a memoria plana equivalente. Datos de mundo interior solo por frontera autorizada. |
| ND-11, aporte | G/R/T/Q separados y falsables | Separar aporte de memoria, parametrización, coherencia y organización. E-B/E-C no acreditan geometría ni recursión. |
| ND-12, parámetros | x y θ explícitos, sin dependencia oculta de ρ | θ_s,θ_φ,h y posibles θ_U separados; comparar CRC normalizado/softmax/prior+logit. Registrar temperaturas y soporte. |
| ND-13, tarea | Utilidad externa y splits independientes | Diagnóstico espectral de tres referencias y prueba contextual/memoria separadas de utilidad T1; denominador por intento. |
| ND-14, entrenamiento | Gradientes correctos por puerta/espectro | Optimizar términos cruzados; cadena con suelo, créditos de circuito y evaluación congelada/online distintas. Verificar contra diferencias finitas. |
| ND-15, interfaces | Oráculo y serialización versionada | Ocho contratos de §8, señales/parametrización aparte del CRC, trazabilidad de cada actualización e idempotencia. |
| ND-16, observación | Magnitudes y procedencia etiquetadas | Curvas π/φ/recompensa/contexto y memoria; concentración no se usa como métrica de acierto. No mostrar ramas como ejecutadas individualmente. |
| ND-17, coste | Coste integral y sin QRAM gratuita | Memoria regional, entrenamiento, comunicación, caché, preparación y fallos amortizados. Comparar plano con misma función y memoria. |
| ND-18, falsación | Prerregistro, controles y negativos | E-A/B/C/D, sin h ≠ sin θ aprendido, control de historia y presupuesto idénticos; potencia por datasets/trajectorias. |
| ND-19, resolución | Refinamiento no implica límite continuo | Transportar masa, prior, política, fases y lectura; un alias no recibe más relevancia por duplicación de etiquetas. Probar isometría cuando proceda. |

## 10. Coste de memoria, entrenamiento, comunicación y ejecución

### Memoria persistente y reuso

Con N_H hijas, p_H parámetros locales, d_H números de resumen y B_H entradas de caché de longitud L_H, el almacenamiento básico crece como O[Σ_H(p_H+d_H+B_HL_H)], más metadatos y optimizador. Un Adam con dos momentos aumenta varias copias por parámetro; no contabilizar solo θ. Compartir parámetros puede reducir p_H, pero necesita un experimento de sesgo/generalización y autoridad de actualización.

Un historial bruto de T episodios crece O(TL), a diferencia de un resumen acotado. Proponer límites de memoria y olvido explícitos; registrar efectos de expiración sobre recompensa. Si se almacenan todas las interacciones por pares de M referencias, el coste puede ser O(M²) por contexto, y por todas las combinaciones es exponencial. Aprender mediante gradientes de circuito y resúmenes compactos evita exigir esas tablas, sin demostrar que nunca sean necesarias para otra tarea.

### Preparación, evolución y medición

Para M alternativas, dimensión de datos d y workspace w, el vector genérico requiere Mdw amplitudes: 16Mdw bytes por copia en complex128. El candidato mínimo tiene 6 amplitudes lógicas o 8 codificadas; sus bytes crudos son 96/128 y no representan el consumo real del proceso. Más ancillas, densidades, buffers y trazas se reportan aparte.

Preparar una distribución arbitraria y SELECT no cuestan automáticamente O(log M) por usar log₂M bits. Registrar síntesis, soporte, puertas controladas, fases, profundidad y trabajo de deshacer auxiliares. Cada nuevo episodio repite preparación según contrato. Usar recompensas de un shot introduce varianza Bernoulli; medir muchas celdas o todas las coherencias no es gratuito.

### Entrenamiento

Con P parámetros/ocurrencias relevantes, L actualizaciones, b contextos por lote, n_shots y n_inicios, una cuenta ilustrativa de desplazamientos es O(L·b·n_inicios·n_shots·g), donde g suma las evaluaciones necesarias según generadores y apariciones; no fijar g=2P si existen controles o parámetros repetidos. Añadir validación, búsqueda de hiperparámetros y estimación de coste. El adjunto de simulación puede ahorrar evaluaciones y requerir memoria de estados intermedios; ese ahorro no es automáticamente de hardware.

Las reglas de actualizar h por evento cuestan O(d_H) o lo que declare F_H; una red recurrente entrenada por historiales añade secuencias y almacenamiento de activaciones. Empezar con F_H fijo es una decisión de eficiencia y atribuibilidad, no una afirmación de suficiencia universal.

### Comunicación regional

Contar solicitudes, señales autorizadas, resultados, recompensas, revisiones e invalidaciones; bytes de metadatos pueden superar los pocos números de recompensa. En una implantación de un solo proceso, bytes lógicos no prueban tráfico/red física. Compartir resultados de lotes amortiza mensajes a costa de latencia; fijar el tamaño antes de comparar.

El plano recibe la misma señal/historia y puede cachear el mismo plan; incluir su contabilidad. Si H evita lecturas globales, demostrar cuáles y cuánto reduce el tiempo total. Si solo añade actores alrededor del mismo cálculo, la ausencia de ahorro es un resultado válido. La literatura clásica de Trinity ya documenta casos donde organización regional añade coste; el presente mecanismo no hereda una ventaja por incorporar aprendizaje.

### Escalamiento recursivo y activación

No activar H, nuevos Tiers ni nuevas operaciones solo porque π o R sean grandes. Separar entrenamiento de una distribución dentro de capacidad fija de una adaptación arquitectónica con presupuesto. Con b módulos por mundo y profundidad L, el despliegue completo puede crecer como Σb^τ, y los grupos regionales candidatos añaden coste combinatorio. La activación selectiva exige ahorro neto previsto y validado, vigencia, límites y rollback conforme a contratos existentes.

## 11. Fundamentos científicos y alternativas contrastadas

Las referencias apoyan mecanismos conocidos, no una eficacia demostrada de Trinity. Las derivaciones del prototipo y de sus cotas son propias de esta instancia finita y se verifican por las matrices escritas.

- **S1.** Haarnoja, T., Zhou, A., Abbeel, P. y Levine, S. (2018). *Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor*. [Artículo primario ICML/PMLR](https://proceedings.mlr.press/v80/haarnoja18b.html). Motiva comparar recompensa y entropía en aprendizaje clásico; no establece que un bonus sobre π optimice interferencia ni que SAC sea necesario aquí.
- **S2.** Wierichs, D., Izaac, J., Wang, C. y Lin, C. Y.-Y. (2022). *General parameter-shift rules for quantum gradients*. [Trabajo primario](https://arxiv.org/abs/2107.12390). Relaciona reglas de derivación con frecuencias/generadores y sus recursos. No garantiza convergencia ni elimina el coste de parámetros compartidos.
- **S3.** Childs, A. M. y Wiebe, N. (2012). *Hamiltonian Simulation Using Linear Combinations of Unitary Operations*. [Trabajo primario](https://arxiv.org/abs/1202.5822). Fundamenta distinguir combinación coherente, bloque condicionado y evolución determinista; no convierte una reponderación por recompensa en una puerta física.
- **S4.** Schuld, M., Sweke, R. y Meyer, J. J. (2021). *The effect of data encoding on the expressive power of variational quantum machine learning models*. [Trabajo primario](https://arxiv.org/abs/2008.08605). Apoya revisar la familia expresiva de la codificación. La existencia de una solución para logits libres no prueba que el ansatz elegido la aprenda.
- **S5.** Williams, R. J. (1992). *Simple statistical gradient-following algorithms for connectionist reinforcement learning*. [Artículo primario](https://people.cs.umass.edu/~barto/courses/cs687/williams92simple.pdf). Baseline de crédito por recompensa para acciones realmente muestreadas; no atribuye acciones clásicas a una superposición no observada.
- **S6.** Hausknecht, M. y Stone, P. (2015). *Deep Recurrent Q-Learning for Partially Observable MDPs*. [Trabajo primario](https://arxiv.org/abs/1507.06527). Antecedente de memoria para observación parcial; sus resultados no prueban ventaja de una hija regional ni obligan a usar una red recurrente en el primer estudio.
- **S7.** Li, L., Chu, W., Langford, J. y Schapire, R. E. (2010). *A Contextual-Bandit Approach to Personalized News Article Recommendation*. [Trabajo primario](https://arxiv.org/abs/1003.0146). Justifica un control contextual clásico fuerte; sus garantías/modelo de acción no se trasladan automáticamente a recompensas con interferencia.

**Trazabilidad local:** [CRC propuesto](../references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md), [perfil SID+CRC](Trinity_SID_CRC_v0_2.md), [campo implementado](../src/trinity/crc/field.py), [comportamiento de H](../references/Trinity_Comportamiento_v0_1.md), [R1](Trinity_Protocolo_Recursividad_R1_v0_1.md), [errata geométrica](Trinity_Plan_Resolucion_Discrepancias_v0_1.md), [v0.2](Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md). El grafo se utilizó para localizar la actualización CRC; la propuesta no presupone que ese código ya implemente las nuevas políticas.

## 12. Consistencia, decisiones pendientes y entrega

El conjunto es compatible con v0.2 si se mantienen tres separaciones: R/π/amplitudes; aprendizaje clásico/ventana coherente; y valor de historia/valor de organización geométrica. El prototipo obliga a conservar varias alternativas porque su óptimo analítico así lo exige; esto evita usar concentración visual como sustituto de rendimiento. La hija sigue comunicando y manteniendo contexto regional, sin convertirse en un detector oculto de ramas.

### Orden recomendado

1. Ratificar semántica de logits/masa, política C0/C1, máscara, lectura, recompensa y alcance de h; fijar contratos/errores antes de escoger optimizador.
2. E-A: oráculo de tres referencias y conformidad de CRC/adaptador/estados; resolver cualquier contradicción antes de entrenar.
3. E-B: aprender fases y pesos por separado y juntos, exacto primero, con evaluación congelada y baseline analítico/plano.
4. E-C: memoria autorizada y control sin H con funciones equivalentes; verificar que no se confunde memoria en h con adaptación de θ.
5. E-D: utilidad de coordinación, perfiles y generalización estructural, con potencia y presupuestos fijados.
6. Solo después considerar redes recurrentes entrenadas, programas de varias capas, H cuántica, amplificación, persistencia de coherencia o crecimiento adaptativo.

### Decisiones que permanecen abiertas

- C0/C1/C2, prior geométrico/CRC y manejo de masa cero; no hay ganador empírico.
- Arquitectura de f_θ, rasgos contextuales, τ,ε, regularización y sus calendarios; las cifras propuestas son configuraciones de investigación.
- Semántica/retención de h, autoridad de mensajes, reinicios y compatibilidad de contexto entre tareas/mundos.
- Parametrización de fases, capacidades físicas de control y generación de señales realistas de modo/contexto, más allá del diagnóstico diseñado.
- Benchmark de utilidad externa donde las nubes y la organización regional aporten algo frente al mejor control plano y clásico; E-B/E-C no resuelven esa pregunta.
- Métrica primaria y efecto mínimo práctico de E-D; potencia final y hardware solo con evidencia posterior.
- Cuándo añadir composiciones secuenciales o registros regionales cuánticos y si compensan su coste.

**Alcance de la entrega:** se redacta esta propuesta y se contrastan identidades matemáticas puntuales; no se implementan motores, actualizaciones de producción ni entrenamiento confirmatorio. Las comprobaciones puntuales, cuando se adjuntan, no validan E-B/E-C/E-D ni cierran ND alguno. El informe v0.2 y sus artefactos se conservan como antecedentes; todas las nuevas decisiones siguen como PROPUESTA o HIPÓTESIS.

### Revisión matemática puntual realizada

Se aprobaron **116 contrastes algebraicos y numéricos**, con discrepancia máxima inferior a **8.85×10⁻¹²** en las magnitudes comparadas. Incluyen matrices unitarias codificadas de 8×8, ausencia de relleno, predicciones de Gram, cotas espectrales de tres/dos referencias, fases destructivas, derivadas de logits/fases con y sin suelo, invariancias, media de modos y conservación de un lote CRC. La recompensa fija poblacional se contrastó mediante cuadratura Gauss–Legendre de 32 nodos frente a su expresión analítica; no procede de entrenamiento ni de shots.

El [registro de revisión](../artifacts/qcd_clouds_v0_2_a1/math_review.json) conserva entradas, pasos de derivación numérica, tolerancias y resultados. La [procedencia](../artifacts/qcd_clouds_v0_2_a1/provenance.json) identifica versiones y hashes de la propuesta, v0.2, CRC y solicitud. Las fórmulas de §§4/6 y las entradas del registro permiten repetir los contrastes de forma independiente. Esta revisión respalda los ejemplos escritos, no ejecuta E-B/E-C/E-D ni sustituye el futuro oráculo de conformidad completo.
