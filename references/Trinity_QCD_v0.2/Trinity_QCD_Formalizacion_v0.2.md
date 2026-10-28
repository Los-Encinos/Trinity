# Trinity-QCD
## Dinámica cuántica de concentración direccional

*Formalización de una arquitectura de aprendizaje sobre geometría esférica recursiva*

**Documento:** propuesta conceptual y especificación matemática preliminar  
**Versión:** 0.2.0 · edición formal e ilustrada  
**Fecha:** 24 de octubre de 2026  
**Estado:** hipótesis de investigación; especificación matemática propuesta, pendiente de validación  
**Investigador del área:** Paolo Giovanni Ceretti Gómez  
**Ámbito:** Trinity — geometría esférica recursiva, información cuántica y aprendizaje computacional

> **Principio rector.** La geometría de Trinity no se propone como una visualización posterior del cálculo. En esta hipótesis, las coordenadas direccionales de cada esfera forman parte del mecanismo operacional: una distribución de amplitudes complejas concentra actividad en ciertas direcciones, estas direcciones se relacionan con referencias en otras esferas y las transformaciones asociadas modifican el estado conjunto. Diferentes recorridos pueden coexistir coherentemente e interferir antes de una medición.

---

## 0. Síntesis y alcance de la formalización

Se propone investigar una **arquitectura neuronal cuántica geométrico-recursiva** en la que las esferas de Trinity constituyan módulos de una red de procesamiento de información. Cada esfera posee direcciones operacionales sobre su superficie, relaciones con otras esferas y reglas que restringen las transformaciones posibles. El sistema global admite **amplitudes complejas** distribuidas entre configuraciones de esfera, dirección y estado interno.

La magnitud cuadrada de esas amplitudes determina **concentraciones probabilísticas**; su fase relativa permite **interferencia**. La evolución desplaza y combina amplitudes mediante transformaciones cuánticas asociadas a la conectividad geométrica. Los parámetros de las transformaciones pueden aprenderse utilizando un objetivo verificable.

La intuición central se expresa así:

**información y reglas → evolución de amplitudes complejas → concentraciones direccionales → acoplamientos y transformaciones entre esferas → interferencia de caminos → respuesta y aprendizaje.**

La propuesta **no** afirma que Trinity sea una esfera de Bloch, que cada concentración sea una señal eléctrica física, que el cerebro humano opere de esta manera ni que exista una ventaja cuántica demostrada. Es un programa de investigación con condiciones de validez, experimentos y criterios de falsación.

La secuencia operacional de la Figura 1 distingue la ejecución coherente de la actualización clásica entre ejecuciones. Las concentraciones son salidas observables de la dinámica; el modelo inicial no las lee para decidir cada salto.


![Figura 1. Arquitectura y contratos de Trinity-QCD. Las flechas de aprendizaje representan nuevas ejecuciones con parámetros actualizados; no una lectura intermedia de amplitudes. Fuente: elaboración conceptual de esta edición.](figuras/01_arquitectura.png)

## 1. Problema y motivación

En problemas de grafos y planificación convencional, añadir esferas recursivas, jerarquías, estados complejos y comunicaciones adaptativas puede introducir un coste superior al de algoritmos especializados. Por ello, se propone investigar una finalidad diferente: **usar la geometría recursiva como arquitectura para el procesamiento y aprendizaje de estados complejos y cuánticos**.

La pregunta fundamental es:

> **¿Puede una red de módulos esféricos recursivos, cuyas direcciones indexan transformaciones y cuyas concentraciones se originan en amplitudes cuánticas, aprender patrones de propagación e interferencia útiles para una tarea computacional verificable?**

Preguntas complementarias:

1. ¿Qué significado matemático tiene una dirección de concentración dentro de cada esfera?
2. ¿Cómo referencia esa dirección un punto o una transformación en otra esfera?
3. ¿Cómo representar un camino completo mediante amplitudes complejas sin convertirlo prematuramente en una decisión clásica?
4. ¿Cómo modifica la información local o global la dinámica sin violar la linealidad de la evolución cuántica?
5. ¿Qué aportan realmente la recursión esférica, la fase compleja y los operadores cuánticos por separado?

## 2. Definiciones fundamentales

Esta edición añade contratos de partición, marcos locales y reversibilidad; una definición general de observables; proposiciones de conservación e interferencia; y un protocolo de verificación. Son especificaciones propuestas, no afirmaciones sobre código implementado. El nombre Trinity-QCD designa una línea de investigación. «Neuronal» se reserva aquí para la hipótesis de módulos acoplados con parámetros aprendibles; el modelo inicial es un paseo cuántico variacional.

### D1. Geometría recursiva de Trinity

Sea

\[
\mathcal S=\{S_1,\ldots,S_N\}
\]

el conjunto finito de esferas computacionales presentes en una instancia. Cada esfera dispone de un centro \(c_i\in\mathbb R^3\), radio \(r_i>0\), marco local orientado y relaciones recursivas (padres, hijas, vecinas, intersecciones o enlaces admitidos por la especificación geométrica de Trinity).

La superficie direccional local se parametriza mediante la esfera unidad:

\[
\Omega_i\cong S^2
=\{u\in\mathbb R^3:\|u\|=1\},
\qquad
\nu_i(u)=c_i+r_i Q_i u,\qquad Q_i\in SO(3).
\]

\(Q_i\) transforma el marco local en coordenadas globales; \(u\) indica una **dirección local**, mientras \(\nu_i(u)\) es el punto físico-geométrico sobre la superficie. La estructura recursiva define qué relaciones \(S_i\leftrightarrow S_j\) son admisibles. **No se exige que toda relación sea un rayo recto o una intersección física**: eso debe declararse para cada tipo de enlace.

### D2. Referencia operacional direccional

Para cada esfera se define una aplicación parcial de referencia; cuando una dirección admite varias salidas, un índice de puerto o control debe resolver la elección (§3.5):

\[
\mathfrak R_i:\Omega_i\dashrightarrow
\bigcup_j\bigl(\{S_j\}\times\Omega_j\times\mathcal G\bigr).
\]

Cuando está definida,

\[
\mathfrak R_i(u)=(S_j,v,G_{ij,u}),
\]

significa:

- \(u\): dirección o región activa en \(S_i\);
- \(S_j\): esfera de destino admitida;
- \(v\in\Omega_j\): referencia direccional correspondiente en la esfera de destino;
- \(G_{ij,u}\): operación o familia de operaciones que actúa sobre el registro cuántico pertinente.

\(G_{ij,u}\) puede ser una puerta unitaria, una interacción controlada o, si se modela ruido/medición, un canal cuántico completamente positivo y preservador de la traza (CPTP). La relación geométrica **indexa y restringe** las operaciones; **no convierte automáticamente una dirección en una puerta cuántica**.

En una implementación discreta se sustituye \(u\) por una celda o índice \(k\) de una partición \(\Omega_{i,k}\subseteq S^2\). Esta es la versión recomendada para los primeros experimentos.

La Figura 2 separa dirección, punto de superficie, referencia de destino y operación. Una dirección se define en el marco de la esfera de origen; la referencia de llegada pertenece al marco del destino.


![Figura 2. Referencia entre regiones de dos módulos esféricos. Esquema local abstracto, sin escala y sin fijar la geometría real de Trinity. La bidireccionalidad corresponde al contrato reversible propuesto. Fuente: elaboración de esta edición.](figuras/02_referencia_direccional.png)

### D3. Estado de información y parámetros

Sea \(x\) la información de entrada del problema, \(I_i\) la información clásica local de una esfera y \(G\) las reglas y dependencias globales. Sea \(\boldsymbol\theta\) el conjunto de parámetros entrenables.

La arquitectura tendrá una familia de transformaciones

\[
U_{\boldsymbol\theta}(x;G),
\]

que depende de la entrada **a través de un procedimiento de codificación y controles explícitos**. En el régimen cuántico cerrado, \(U\) debe ser unitaria. Las reglas pueden fijar puertas permitidas, parámetros o restricciones topológicas.

**Advertencia:** no está permitido hacer que una puerta dependa arbitrariamente de las amplitudes desconocidas del propio estado y continuar llamando unitaria a la evolución. Las adaptaciones dependientes de medición exigen modelar la medición y su retroalimentación clásica; las dependencias coherentes exigen registros de control y operaciones reversibles apropiadas.

### D4. Concentración direccional

La **concentración** no es una propiedad fija de la posición geométrica; es la distribución de probabilidad de una medición especificada sobre los grados de libertad correspondientes a direcciones, condicionada por el estado del sistema.

Para una función compleja local normalizada \(\psi_i(u)\in L^2(S^2,\mathbb C)\), cuando tal representación local sea válida:

\[
\rho_i(u)=|\psi_i(u)|^2,
\qquad \int_{S^2}\rho_i(u)\,d\Omega=1.
\]

La probabilidad de una **región** \(A\subseteq S^2\) es

\[
P_i(A)=\int_A |\psi_i(u)|^2\,d\Omega.
\]

En un espacio continuo, la probabilidad de un punto aislado es normalmente cero: \(|\psi_i(u)|^2\) es una **densidad**, no la probabilidad de ese punto. En el prototipo discreto cada región \(\Omega_{i,k}\) sí tiene una probabilidad \(P(i,k)\).

La palabra *favorable* añade un juicio de utilidad que **no se desprende por sí solo** del módulo cuadrado. Un mecanismo de entrenamiento o un criterio de recompensa tendrá que relacionar concentraciones con resultados deseables.

### D5. Camino de concentraciones

Un **camino operacional** admisible de longitud \(T\) es una secuencia

\[
\gamma=((i_0,k_0),(i_1,k_1),\ldots,(i_T,k_T))
\]

en la que cada paso cumple las reglas de enlace y transformación de Trinity.

La hipótesis propone que **la función de onda global se propague sobre configuraciones compatibles con estos caminos y que la amplitud final de una configuración acumule contribuciones de diferentes recorridos**.

Importante: el estado instantáneo \(|\Psi_T\rangle\) no registra de forma automática cuál fue el recorrido. Si se necesita conservar historiales distinguibles, habrá que introducir un registro de historia; hacerlo puede eliminar la interferencia entre caminos que, sin ese registro, terminarían en un mismo resultado.

## 3. Modelo matemático mínimo

### 3.1. Versión continua, como idealización

Se considera la unión disjunta de superficies locales

\[
\Omega=\bigsqcup_{i=1}^{N}\bigl(\{i\}\times S^2\bigr).
\]

El espacio de Hilbert direccional es

\[
\boxed{\mathcal H_{\mathrm{dir}}=L^2(\Omega,\mathbb C)
\cong\bigoplus_{i=1}^{N}L^2(S^2,\mathbb C).}
\]

Así, \(\Psi(i,u,t)\) es una amplitud compleja asociada a esfera y dirección, con

\[
\sum_i\int_{S^2}|\Psi(i,u,t)|^2\,d\Omega=1.
\]

Esto proporciona un significado preciso a la idea de **una función de onda global distribuida a través de las esferas**. Los operadores que mezclen componentes de distintas esferas deben respetar la norma si la evolución es cerrada.

Esta formulación continua es una **idealización**: la ejecución inicial utilizará discretización finita, porque una superficie tiene infinitos puntos y no puede asignarse un cúbit físico a cada uno.

### 3.2. Versión discreta, recomendada para implementación

Sea \(K_i\) el número de regiones direccionales de la esfera \(S_i\). La base del espacio de rutas es

\[
\mathcal B_R=\{|i,k\rangle:
1\le i\le N,\ 1\le k\le K_i\}.
\]

Definimos

\[
\mathcal H_R=\operatorname{span}(\mathcal B_R).
\]

Añadimos un registro de control de transición ("moneda cuántica") \(\mathcal H_C\) y opcionalmente un registro de datos cuánticos \(\mathcal H_D\):

\[
\boxed{\mathcal H=\mathcal H_R\otimes\mathcal H_C\otimes\mathcal H_D.}
\]

Un estado puro general es

\[
\boxed{|\Psi_t\rangle=
\sum_{i,k,c,d}a_{ikcd}(t)|i,k,c,d\rangle,
\quad
\sum_{i,k,c,d}|a_{ikcd}(t)|^2=1.}
\]

No se presupone que los registros estén separados: el estado puede estar entrelazado.

La concentración direccional de la esfera \(S_i\) se obtiene de la distribución marginal:

\[
P_t(i,k)=\sum_{c,d}|a_{ikcd}(t)|^2.
\]

La ocupación de la esfera es \(P_t(i)=\sum_k P_t(i,k)\). Cuando \(P_t(i)>0\), su distribución **condicional** de direcciones es

\[
\boxed{P_t(k\mid i)=\frac{P_t(i,k)}{P_t(i)}.}
\]

La concentración local puede, por tanto, ser calculable **sin asumir** que cada esfera dispone de una función de onda pura e independiente. Esta precaución es necesaria cuando hay entrelazamiento.

La Figura 3 permite comparar las tres cantidades con un ejemplo numérico normalizado. Para A, una ocupación de 0.40 y una probabilidad condicional de 0.90 producen una masa conjunta de 0.36 en la región 0. El valor 0.90 no significa que el 90 % de la probabilidad total esté en A.


![Figura 3. Ocupación, masa conjunta y concentración condicional. Ejemplo sintético: P(i,0/1) = (0.36/0.04), (0.15/0.15), (0.05/0.15), (0.02/0.08). Son valores ilustrativos, no mediciones ni resultados de entrenamiento. Fuente: cálculo normalizado de esta edición.](figuras/03_ocupacion_concentracion.png)

### 3.3. Evolución y propagación

Se propone como primera familia de modelos un **paseo cuántico discreto parametrizado**, construido mediante dos transformaciones:

\[
\boxed{|\Psi_{t+1}\rangle
=U_t(\boldsymbol\theta,x)|\Psi_t\rangle,
\quad U_t=S_G\,C_t(\boldsymbol\theta,x).}
\]

- \(C_t\): aplica operaciones de mezcla de amplitudes, fases y/o datos condicionadas por esfera y región direccional;
- \(S_G\): cambia de configuración de esfera/dirección siguiendo las relaciones admisibles de Trinity.

\(C_t\) y \(S_G\) deben ser unitarias. Una forma de lograrlo es usar una **permuta reversible de estados (esfera, dirección, puerto)** para \(S_G\), y operadores locales unitarios para \(C_t\). En conectividades arbitrarias pueden necesitarse puertos inversos, estados auxiliares o un modelo de *scattering quantum walk*.

La simple asignación "desde A enviar amplitud a B y C" **no basta** para definir una operación cuántica: hay que preservar productos internos, norma y reversibilidad en el sistema cerrado.

Si se incorporan medición, ruido o descarte de subsistemas, el estado se describe mediante \(\rho_t\) y canales cuánticos:

\[
\rho_{t+1}=\mathcal E_t(\rho_t),
\qquad
\mathcal E_t(\rho)=\sum_m K_m\rho K_m^{\dagger},
\qquad
\sum_m K_m^{\dagger}K_m=I.
\]

### 3.4. Caminos, amplitudes e interferencia

Para una entrada \(|a\rangle\) y una configuración final \(|b\rangle\), la amplitud después de \(T\) pasos es

\[
\langle b|U_{T-1}\cdots U_0|a\rangle
=\sum_{\gamma:a\leadsto b} A(\gamma),
\]

donde la suma recorre configuraciones intermedias admisibles y \(A(\gamma)\) es el producto de los correspondientes elementos de los operadores de transición.

La probabilidad de observar el resultado \(b\) es

\[
\boxed{P(b)=\left|\sum_{\gamma:a\leadsto b}A(\gamma)\right|^2.}
\]

**Esta es la interpretación rigurosa del "camino de concentraciones"**: las rutas contribuyen mediante amplitudes complejas que pueden interferir. El estado global recoge la superposición; la concentración observable aparece al tomar probabilidades marginales o proyectores de medición.

La interferencia exige que las alternativas contribuyan a un **mismo resultado indistinguible**. Si un registro revela inequívocamente el camino seguido, las probabilidades relevantes se agregan incoherentemente y desaparecen los términos cruzados entre esos caminos.


### 3.5. Contrato finito de una instancia ejecutable

**Definición 1. Instancia Trinity-QCD.** Una instancia finita queda especificada por la geometría y sus marcos, una partición direccional, un catálogo de puertos, un espacio de Hilbert, una preparación, una familia de operadores y una medición de salida:

\[
\mathcal Q=(\mathcal S,\{Q_i\},\mathcal P,\mathcal A,
\mathcal H,E,\{U_t(\boldsymbol\theta,x)\}_{t=0}^{T-1},\{\Pi_y\}).
\]

La geometría se importa de una versión identificada de Trinity. El catálogo \(\mathcal A\) debe conservar el tipo de enlace —vecindad, intersección o jerarquía— y la justificación de cada transición. Para evitar la sobrecarga de la letra \(G\), en este contrato la conectividad se conserva dentro de \(\mathcal A\); \(G_{ij,u}\) sigue designando una operación, mientras el subíndice de \(S_G\) alude a la conectividad.

**Partición.** Para cada esfera, las regiones discretas deben cubrir la superficie sin asignaciones ambiguas:

\[
\bigcup_{k=1}^{K_i}\Omega_{i,k}=S^2,\qquad
\Omega_{i,k}\cap\Omega_{i,l}=\varnothing\quad(k\ne l).
\]

Las fronteras compartidas se asignan mediante una regla determinista. La continuidad geométrica no implica convergencia automática del modelo discreto: aumentar \(K_i\) requiere definir una familia de operadores compatible y estudiar su límite.

**Puertos.** Sea \(\mathcal V=\{(i,k,c)\}\) el conjunto de configuraciones válidas, con control de dimensión fija \(q\). La referencia operacional discreta debe determinar una aplicación total y biyectiva

\[
s:\mathcal V\longrightarrow\mathcal V,\qquad
S_G=\sum_{v\in\mathcal V}|s(v)\rangle\langle v|\otimes I_D.
\]

La referencia geométrica puede ser parcial; el desplazamiento unitario debe estar definido en toda la base utilizada. Los puertos sin salida requieren una operación de espera, reflexión o ampliación de espacio explícitamente admitida. No se completan con enlaces geométricos inventados. Si el contrato impide completar la biyección, debe reformularse el modelo o usarse una dinámica abierta declarada.

Dos configuraciones distintas no pueden enviarse al mismo estado completo de salida. Pueden llegar a la misma esfera si conservan regiones o puertos ortogonales; la recombinación posterior debe mezclar esos grados de libertad mediante una unitaria. La Figura 5 desarrolla precisamente esta distinción.

**Moneda local.** Una familia válida y comprobable es

\[
C_t=\sum_{i,k}|i,k\rangle\langle i,k|\otimes C_{ik,t},
\qquad C_{ik,t}^{\dagger}C_{ik,t}=I_{C\otimes D}.
\]

En este caso la moneda actúa sobre control y datos sin cambiar el índice de región; el desplazamiento cambia después la configuración. Si se desea mezclar regiones dentro de una esfera, se define un bloque unitario mayor con ese soporte. Esta elección operacional es una restricción del prototipo, no una consecuencia de la forma esférica.

**Proposición 1. Conservación y reversibilidad.** Si \(s\) es biyectiva y cada bloque \(C_{ik,t}\) es unitario, entonces \(U_t=S_GC_t\) es unitario y preserva la norma y los productos internos.

**Demostración.** La biyección permuta una base ortonormal, por lo que \(S_G^{\dagger}S_G=I\). Los bloques de \(C_t\) actúan en subespacios ortogonales y satisfacen \(C_t^{\dagger}C_t=I\). Por tanto,

\[
U_t^{\dagger}U_t=C_t^{\dagger}S_G^{\dagger}S_GC_t=I.
\]

El resultado establece una condición suficiente; no certifica que los enlaces de una instancia concreta de Trinity satisfagan el contrato. Esa certificación corresponde a E0–E1.

### 3.6. Observables, estados mixtos y tamaño de representación

Para un estado puro o mixto, la concentración conjunta se expresa con un proyector:

\[
M_{ik}=|i,k\rangle\langle i,k|\otimes I_C\otimes I_D,
\qquad P_t(i,k)=\operatorname{Tr}(\rho_tM_{ik}).
\]

En el caso puro, \(\rho_t=|\Psi_t\rangle\langle\Psi_t|\), se recupera la suma de módulos cuadrados del §3.2. Como \(M_{ik}\) son positivos y suman la identidad, las probabilidades son no negativas y normalizadas. La distribución condicional \(P_t(k\mid i)\) solo se define cuando \(P_t(i)>0\). Un módulo desocupado no recibe una concentración local ficticia de cero o uniforme.

Si \(d_D=\dim\mathcal H_D\), la dimensión lógica del modelo discreto es

\[
D_{\mathrm{log}}=q\,d_D\sum_i K_i,\qquad
n_{\mathrm{rep}}=\lceil\log_2 D_{\mathrm{log}}\rceil.
\]

Estos cúbits expresan capacidad de representación, no el coste de compilar operaciones. Si \(D_{\mathrm{log}}\) no es potencia de dos, la extensión a los estados de relleno debe ser unitaria y no introducir población desde el subespacio válido. Los costes de datos, auxiliares, conectividad y síntesis de puertas se registran aparte. Para E1, \(N=4\), \(K_i=2\), \(q=2\) y \(d_D=1\) dan 16 amplitudes y cuatro cúbits de representación.

## 4. Correspondencia con la esfera de Bloch y el punto «0.33»

La esfera de Bloch describe el estado de un **cúbit** —dos niveles cuánticos—. Para un estado puro,

\[
|\psi\rangle=\cos(\theta/2)|0\rangle
+e^{i\phi}\sin(\theta/2)|1\rangle.
\]

Si \(0.33\) designa la probabilidad de medir \(|1\rangle\) en la base computacional,

\[
P(1)=0.33=\sin^2(\theta/2),\qquad
z=\cos\theta=1-2(0.33)=0.34.
\]

Ese valor restringe el estado a una **latitud**; para determinar un punto único hace falta además \(\phi\) (la fase relativa). La propuesta puede **utilizar** una codificación de coordenadas a partir de probabilidades y fases, pero no debe identificar sin más un número real con un punto único, ni extender la esfera de Bloch de un cúbit al estado completo de una red de numerosos subsistemas.

La extrapolación propuesta es distinta:

1. las coordenadas direccionales de Trinity identifican referencias operacionales;
2. las amplitudes complejas del estado global determinan concentraciones de actividad sobre esas coordenadas;
3. una referencia identifica una transición/transformación admitida hacia otra esfera;
4. la evolución conjunta puede producir superposición, correlación e interferencia entre rutas.

**No se afirma que Trinity "sea" una colección de esferas de Bloch.** La esfera de Bloch puede servir para codificar o visualizar **subespacios de dos niveles o cúbits locales**; la teoría completa necesita su espacio de Hilbert compuesto.

La Figura 4 descompone esta relación en dos vistas. El panel A destaca la latitud fijada por la probabilidad. El panel B muestra ese mismo círculo visto desde el eje z: recorrerlo cambia la fase relativa. Los dos puntos señalados representan fases 0 y π; ambos conservan P(1) = 0.33, aunque corresponden a estados distintos.


![Figura 4. Probabilidad y fase en la esfera de Bloch de un solo cúbit. A: P(1) = 0.33 fija la latitud z = 0.34 y θ ≈ 1.224 rad; O marca el origen. B: vista superior del mismo círculo, ampliado para leer la fase. El punto lleno corresponde a φ = 0 y el hueco a φ = π en ambas vistas. Sus estados difieren en el signo relativo entre las amplitudes y mantienen P(1) = 0.33. Esta figura representa un cúbit, no el estado de toda la red Trinity. Fuente: parametrización analítica de un cúbit.](figuras/06_bloch_latitud.png)

## 5. Ejemplo mínimo: dos caminos que llegan al mismo destino

La Figura 5 expone el mecanismo de recombinación. Los símbolos B y C representan modos ortogonales de entrada al recombinador; D y E representan modos ortogonales de salida. La geometría que los realice queda pendiente de E0. En particular, E es un puerto complementario y no exige añadir una quinta esfera al prototipo de cuatro esferas.


![Figura 5. Dos rutas coherentes y dos puertos de salida. H es un recombinador de Hadamard entre modos, no una fusión irreversible de B y C. Las conexiones son un esquema de mecanismo, condicionado al contrato geométrico. Fuente: ejemplo analítico del §5.](figuras/04_interferometro.png)

Supongamos dos rutas geométricamente admitidas:

\[
S_A\to S_B\to S_D,
\qquad
S_A\to S_C\to S_D.
\]

La primera transformación prepara, de modo coherente, las amplitudes

\[
|\Psi\rangle=
\frac{|B\rangle+e^{i\varphi}|C\rangle}{\sqrt2}.
\]

Para modelar una **recombinación unitaria** necesitamos al menos dos puertos de salida, \(|D\rangle\) y \(|E\rangle\). Por ejemplo:

\[
|B\rangle\mapsto\frac{|D\rangle+|E\rangle}{\sqrt2},
\qquad
|C\rangle\mapsto\frac{|D\rangle-|E\rangle}{\sqrt2}.
\]

El resultado es

\[
|\Psi_{\mathrm{salida}}\rangle=
\frac{1+e^{i\varphi}}{2}|D\rangle
+\frac{1-e^{i\varphi}}{2}|E\rangle.
\]

Por tanto:

\[
\boxed{P(D)=\cos^2(\varphi/2),
\qquad P(E)=\sin^2(\varphi/2).}
\]

- Con \(\varphi=0\), toda la concentración se dirige a \(D\).
- Con \(\varphi=\pi\), toda la concentración se dirige a \(E\).
- Con fases intermedias, la concentración se reparte.

Aquí **no se ha medido cuál de las dos rutas se recorrió**, ni se ha seleccionado una en cada paso. Se han combinado amplitudes antes de medir el resultado. El ejemplo prueba la **coherencia matemática del mecanismo elemental**, no una ventaja de Trinity ni una implementación física de toda su geometría.


### 5.1. Proposición de interferencia y control de caminos

**Proposición 2. Redistribución por fase.** Para el estado y el recombinador del §5, la norma de salida es uno y la variación de \(\varphi\) redistribuye probabilidad entre D y E sin modificar los módulos de entrada.

**Demostración.** El recombinador tiene columnas ortonormales. Al tomar el módulo cuadrado de \((1\pm e^{i\varphi})/2\), se obtiene \((1\pm\cos\varphi)/2\). De ahí resultan \(P(D)+P(E)=1\) y las expresiones de la Figura 6A. La diferencia procede del término cruzado, no de un incremento de la probabilidad total.

Para modelar información de camino, se introducen marcadores normalizados \(|h_B\rangle\) y \(|h_C\rangle\):

\[
|\Psi\rangle=\frac{|B\rangle|h_B\rangle+
e^{i\varphi}|C\rangle|h_C\rangle}{\sqrt2},
\qquad \eta=\langle h_B|h_C\rangle.
\]

Después de recombinar y sin resolver el marcador, las probabilidades marginales son

\[
P(D)=\frac{1+\operatorname{Re}(e^{i\varphi}\eta)}2,
\qquad P(E)=1-P(D).
\]

Si los marcadores son idénticos, \(\eta=1\) y reaparecen las franjas completas. Si son ortogonales, \(\eta=0\), ambas probabilidades valen \(1/2\) para cualquier fase. La pérdida de interferencia marginal ocurre aunque nadie lea el marcador: basta con que la información permanezca en un subsistema distinguible. Una lectura condicionada o un borrado cuántico constituye un protocolo diferente.

En el caso balanceado, la visibilidad de las franjas es \(V=|\eta|\). La Figura 6B fija \(\eta\) real y no negativo para mostrar tres grados de distinción de camino. Con \(\eta\) complejo se desplaza además la fase de la franja. Este cálculo ilustra el mecanismo general; no determina por sí mismo el ruido de un dispositivo Trinity.



![Figura 6. Predicciones analíticas de la interferencia. A: salidas complementarias cos²(φ/2) y sin²(φ/2). B: P(D) = [1 + η cos(φ)]/2 para η = 1, 0.5 y 0. Curvas calculadas en 401 fases entre 0 y 2π; no son datos experimentales. Fuente: ecuaciones del §5.1.](figuras/05_interferencia_visibilidad.png)

## 6. Arquitectura propuesta

### 6.1. Capa geométrica recursiva

Conserva las esferas, relaciones de intersección/linaje, Tiers y reglas de enlace ya definidas en Trinity. Debe entregar un catálogo verificable de vecinos y puertos permitidos para cada esfera.

### 6.2. Capa de referencias operacionales

Asocia regiones direccionales a operaciones y destinos:

\[
(i,k,c)\longmapsto(j,k',c',G).
\]

La asignación debe producir una transición reversible cuando se utilice como componente de una evolución unitaria. Esta capa **no representa solamente pesos visuales**: determina las transformaciones admisibles.

### 6.3. Capa de estado complejo global

Mantiene \(|\Psi\rangle\) —o \(\rho\), cuando corresponda— sobre configuraciones de ruta, control y datos. **No presupone pureza local** en presencia de entrelazamiento.

### 6.4. Capa de propagación e interferencia

Ejecuta operaciones parametrizadas \(C_t\) y desplazamientos admisibles \(S_G\). La concentración se interpreta como un **observable/marginal**, no como un control clásico leído gratis en cada paso.

### 6.5. Capa de aprendizaje

Dado un conjunto de entrenamiento \(\{(x_n,y_n)\}_{n=1}^M\), un codificador \(E(x_n)\), un circuito \(U_{\boldsymbol\theta}(x_n)\) y proyectores de salida \(\Pi_y\), se define:

\[
p_{\boldsymbol\theta}(y\mid x)=
\langle\Psi_0(x)|U_{\boldsymbol\theta}(x)^\dagger
\Pi_y U_{\boldsymbol\theta}(x)|\Psi_0(x)\rangle.
\]

Por ejemplo, para clasificación supervisada:

\[
\boxed{\mathcal L(\boldsymbol\theta)
=-\frac1M\sum_{n=1}^M
\log\bigl(p_{\boldsymbol\theta}(y_n\mid x_n)+\varepsilon\bigr).}
\]

Se optimizan las variables entrenables \(\boldsymbol\theta\), no las reglas matemáticas que garantizan la validez de los operadores. Para puertas parametrizadas compatibles pueden utilizarse métodos como *parameter-shift*; la fase de entrenamiento también puede ser completamente clásica sobre un simulador.

Para una puerta \(R(\theta)=e^{-i\theta P/2}\) con \(P^2=I\), un parámetro que aparece en esa puerta y un observable fijo, la regla de desplazamiento admite

\[
\partial_\theta f(\theta)=\frac{f(\theta+\pi/2)-f(\theta-\pi/2)}2.
\]

Se aplica primero a probabilidades o valores esperados y después se usa la regla de la cadena para la pérdida [4]. Si un parámetro se comparte entre varias puertas, se suman sus contribuciones. La identidad no se traslada automáticamente a cualquier parametrización ni a una pérdida logarítmica completa. El término \(\varepsilon>0\) estabiliza el logaritmo; su valor y su efecto se documentan.

### 6.6. Capa de observación y visualización

La interfaz puede mostrar concentraciones, direcciones y transiciones **calculadas a partir del simulador**. En hardware cuántico, estimar estas distribuciones requiere mediciones repetidas (*shots*) y cambia el estado de los sistemas medidos. El visor no debe implicar que todas las amplitudes son directamente observables en una ejecución física individual.

## 7. Hipótesis científicas separables

| ID | Hipótesis | Prueba y posibilidad de refutación |
|---|---|---|
| H1 | Las relaciones direccionales recursivas admiten una codificación cuántica válida. | Construir \(U\); comprobar \(U^\dagger U=I\), conservación de norma y respeto a enlaces. Rechazar si no existe implementación consistente bajo las restricciones elegidas. |
| H2 | La fase relativa cambia las concentraciones de manera causal y controlable. | Variar fases manteniendo módulos iniciales; verificar franjas/interferencia. Rechazar si el mecanismo no produce los patrones previstos. |
| H3 | La parametrización puede aprender una tarea definida. | Evaluar convergencia y generalización en datos no vistos. Rechazar la entrenabilidad para la tarea y el presupuesto fijados si no mejora el objetivo ni generaliza reproduciblemente; evaluar superioridad por separado. |
| H4 | La geometría de Trinity aporta algo frente a una topología alternativa comparable. | Mantener parámetros y recursos constantes; sustituir geometría recursiva por topologías de control. Rechazar si no hay mejora reproducible. |
| H5 | El modelo cuántico añade beneficios frente a modelos clásicos complejos. | Comparar calidad/coste con redes clásicas y amplitudes complejas, incluyendo el coste de simulación o circuitos. Rechazar si no hay beneficio demostrable. |

H1 exige una construcción compatible con el contrato geométrico elegido; no demuestra que cualquier geometría admita cualquier desplazamiento. H2 es una predicción analítica de la dinámica que debe reproducirse numéricamente y, si procede, físicamente. H3 exige aprendizaje y generalización reproducibles; superar controles constituye una exigencia comparativa adicional. H4 y H5 se evalúan empíricamente con presupuestos comparables. **Ninguna mejora está asumida.**

La familia de operadores propuesta se relaciona con los paseos cuánticos de [1, 2, 6]; el aprendizaje de monedas dependientes de características tiene precedentes en [3]. La revisión [5] motiva evaluar gradientes y entrenabilidad. Estas conexiones delimitan el antecedente técnico y no establecen originalidad de Trinity.

## 8. Programa experimental por etapas

El orden de la Figura 7 expresa dependencias de evidencia. Ninguna etapa se considera completada por su inclusión en este documento. Si falla un contrato físico o geométrico, se revisa antes de interpretar un resultado de aprendizaje.


![Figura 7. Secuencia de validación E0–E6. Es un programa de trabajo, sin fechas ni resultados atribuidos. La decisión final depende de consistencia, generalización, controles y coste completo. Fuente: programa experimental de la propuesta.](figuras/07_programa_experimental.png)

### E0 — Inventario y contratos de la geometría

- Importar de la especificación vigente de Trinity las esferas, Tiers, linajes, referencias y enlaces válidos.
- Determinar una regla explícita para traducir una dirección en una referencia de destino.
- Diferenciar enlaces por vecindad, intersección y relación jerárquica; no mezclar sus semánticas.
- Congelar una geometría mínima reproducible para el primer experimento.

**Entregable:** `geometry_contract.json` y tests de correspondencia y unicidad de identificadores.

### E1 — Prototipo discreto, sin aprendizaje

- Seleccionar una geometría pequeña de cuatro esferas, con dos regiones direccionales por esfera y un registro de control de dos estados.
- El espacio base tendrá \(4\times2\times2=16\) configuraciones (cuatro cúbits de capacidad de representación, sin contar datos auxiliares).
- Construir operadores \(C\) y \(S_G\) explícitamente unitarios.
- Visualizar ocupación por esfera, concentración condicional por región y fases relativas del simulador.

**Entregable:** simulador de vector de estado con pruebas de conservación de norma y evolución reproducible.

### E2 — Caminos coherentes e interferencia

- Construir un caso con al menos dos rutas hacia un mismo resultado.
- Variar la fase relativa y verificar las fórmulas del §5.
- Introducir un registro de camino que permita distinguir rutas y comprobar la pérdida de interferencia al conservar información de cuál camino se tomó.

**Entregable:** pruebas de interferencia constructiva/destructiva y de distinción de caminos.

### E3 — Información y concentración dinámica

- Introducir características \(x\) que modifiquen los ángulos de puertas parametrizadas.
- Comprobar que las concentraciones cambian con la información sin usar una actualización no lineal oculta sobre el vector de estado.
- Incorporar restricciones operacionales de Trinity al conjunto de transiciones válidas.

**Entregable:** mapas de concentración dependientes de entrada y registro de operaciones.

### E4 — Aprendizaje de un problema acotado

- Diseñar una clasificación binaria de patrones sintéticos con dependencias entre módulos.
- Entrenar \(\boldsymbol\theta\) y medir precisión, pérdida, gradientes y variación entre semillas.
- Separar datos de entrenamiento, validación y prueba.

**Entregable:** resultados replicables con semillas y conjuntos de datos fijados.

### E5 — Comparaciones y ablaciones

Controles mínimos:

1. Planificación/paseo aleatorio clásico sobre idéntica conectividad.
2. Red neuronal clásica pequeña con parámetros comparables.
3. Modelo clásico de estados complejos con la misma estructura de relaciones.
4. Modelo cuántico con geometría alternativa no recursiva y presupuesto comparable.
5. Trinity sin fases entrenables o con fases fijadas, para medir la contribución de interferencia.

Métricas: precisión, pérdida, tiempo de entrenamiento e inferencia, memoria, parámetros, número de operaciones, profundidad del circuito, puertas de dos cúbits, número de shots, ruido y escalamiento.

### E6 — Decisión

Continuar hacia hardware o modelos multipartitos solo si E1–E5 establecen consistencia física, entrenabilidad y una propiedad medible que justifique la complejidad. Si el mejor resultado procede del modelo clásico complejo, conservar ese hallazgo en lugar de etiquetarlo como ventaja cuántica.


### 8.1. Protocolo mínimo de verificación y trazabilidad

Antes de ejecutar E1 se congelan la versión de geometría, la tabla de puertos, la base ordenada, la codificación de entrada, los operadores y la medición. Cada artefacto debe incluir una huella o identificador de versión. La construcción algebraica del §3.5 se verifica además numéricamente; una comprobación de norma sobre un único estado no reemplaza la comprobación de unitariedad del operador completo.

Se proponen las siguientes condiciones iniciales para matrices pequeñas en doble precisión. Son umbrales de ingeniería revisables y no tolerancias de hardware ni garantías de escalamiento:

| Control | Magnitud | Criterio inicial propuesto |
|---|---|---|
| Unitariedad | Norma espectral de U†U − I | ≤ 10⁻¹⁰ por operador pequeño |
| Norma del estado | Diferencia absoluta respecto a 1 | ≤ 10⁻¹⁰ por paso registrado |
| Probabilidad total | Diferencia absoluta respecto a 1 | ≤ 10⁻¹⁰; valores negativos solo por redondeo documentado |
| Reversibilidad | Imagen de la tabla de puertos | Biyectiva; ningún destino duplicado |
| Interferencia ideal | Error absoluto frente a la fórmula | ≤ 10⁻¹⁰ en el simulador exacto pequeño |
| Resultado con shots | Conteos sobre ejecuciones independientes | Intervalos de incertidumbre y número de shots explícitos |

Para el ejemplo de interferencia se evalúan al menos las fases \(0,\pi/2,\pi\), el caso sin marcador y el caso de marcadores ortogonales. En simulación, debe compararse la marginal después de trazar el registro de camino, no eliminarlo informalmente del vector de estado. Los gráficos de la presente edición reproducen las fórmulas, sin sustituir la futura verificación del motor.

En E4 se fijan de antemano tarea, partición de datos, presupuesto de optimización y semillas. Como punto de partida se propone usar al menos cinco semillas, publicar resultados por semilla e informar incertidumbre entre repeticiones; un conjunto de cinco no garantiza potencia estadística suficiente. La selección de hiperparámetros usa validación; la prueba se reserva para la evaluación final. Deben publicarse también ejecuciones que no converjan.

En E5 se conserva el mismo problema, información de entrada y criterio de salida. La comparación distingue calidad predictiva, coste de preparación, ejecuciones del circuito, entrenamiento, medición y memoria. Se controlan parámetros, profundidad y recursos, o se explicitan las diferencias y se presentan curvas de calidad frente a coste. Una mejora a presupuesto desigual no demuestra una ventaja de la geometría ni una ventaja cuántica.

El registro mínimo de resultados debe contener: configuración versionada, semillas y datos; precisión y pérdida por partición; métricas por semilla; norma y errores de unitariedad; puertas, profundidad y auxiliares si hay compilación; shots y ruido si hay muestreo; y tiempos y memoria con plataforma identificada. No se prescribe un rendimiento esperado antes de medirlo.

## 9. Validaciones obligatorias

- [ ] Todos los identificadores de esfera, región y puerto son válidos y reproducibles.
- [ ] Toda transformación de estado cerrado satisface \(U^\dagger U\approx I\) dentro de tolerancia documentada.
- [ ] Se conserva \(\langle\Psi|\Psi\rangle=1\) en cada paso unitario.
- [ ] Las probabilidades marginales son no negativas y su suma total vale 1.
- [ ] Las distribuciones condicionales solo se evalúan para esferas con \(P(i)>0\).
- [ ] Las operaciones de comunicación no duplican estados cuánticos arbitrarios.
- [ ] Se demuestra un caso de interferencia y otro de pérdida de interferencia por información de camino.
- [ ] El modelo evita mediciones intermedias encubiertas cuando declara evolución coherente.
- [ ] Los costes experimentales incluyen preparación, medición y entrenamiento, no únicamente multiplicaciones matriciales ideales.
- [ ] Las mejoras se comparan con controles de recursos y parámetros equivalentes.

## 10. Riesgos y límites de interpretación

**L1. Geometría y física no son automáticamente equivalentes.** Que Trinity esté construida con esferas no implica que estas describan naturalmente cúbits, espacios de Bloch o interacciones físicas. Las correspondencias deben especificarse.

**L2. La concentración no demuestra utilidad.** Alta probabilidad de observación no equivale a resultado correcto; se requiere un objetivo y una estrategia de aprendizaje.

**L3. La amplitud cuántica no es una señal eléctrica neuronal.** La analogía cerebral sirve para concebir actividad distribuida y acoplamientos; no se pretende explicar neurofisiología mediante este modelo.

**L4. No existe lectura gratuita del estado completo.** Recuperar amplitudes o distribuciones detalladas en hardware requiere medición, reconstrucción o procedimientos adicionales, normalmente costosos.

**L5. Rutas no implican paralelismo útil automáticamente.** La superposición de caminos no garantiza ahorro temporal ni permite leer todas sus respuestas a la vez.

**L6. La simulación escala desfavorablemente.** El vector de estado de \(n\) cúbits genéricos requiere \(2^n\) amplitudes complejas; hay que medir la complejidad real de cada representación.

**L7. Entrenabilidad cuántica.** Profundidad, ruido, observables y elección del circuito pueden producir gradientes difíciles de optimizar (*barren plateaus*).

**L8. La originalidad debe establecerse mediante comparación.** Existen paseos cuánticos sobre grafos, redes neuronales basadas en paseos cuánticos y circuitos variacionales. La contribución potencial de Trinity sería una **regla geométrica-recursiva concreta** que modifique operaciones, aprendizaje o costes, no la existencia de amplitudes cuánticas en redes por sí misma.

## 11. Decisiones de diseño pendientes

| Clave | Definición todavía necesaria | Recomendación inicial |
|---|---|---|
| DD-01 | ¿Qué referencia de la esfera destino corresponde a cada dirección? | Mapa discreto explícito, validado contra la geometría base. |
| DD-02 | ¿Una concentración marca una región o un punto? | Regiones discretas; límite continuo como formalización posterior. |
| DD-03 | ¿Qué significa el número 0.33 en cada contexto? | Declarar por separado coordenada, densidad, probabilidad de región o resultado de medición. |
| DD-04 | ¿Qué transformaciones admiten los enlaces de distintos tipos? | Catálogo mínimo de puertas controladas y puertos reversibles. |
| DD-05 | ¿Cómo se codifica información del problema? | Parámetros de rotación y/o estados de entrada preparados explícitamente. |
| DD-06 | ¿Dónde existe coherencia cuántica? | Un único estado global de rutas/control para E1–E4. |
| DD-07 | ¿Cómo se lee una respuesta? | Proyectores de salida y medición solo al final para el primer modelo. |
| DD-08 | ¿Qué recibe aprendizaje? | Parámetros de puertas; geometría fija inicialmente. |
| DD-09 | ¿Qué significa una 'neurona' Trinity? | Módulo esférico, no necesariamente cúbit ni neurona individual. |
| DD-10 | ¿Qué constituiría una ventaja real? | Mejora reproducible sobre controles con coste completo medido. |

## 12. Conexión con el desarrollo previo de Trinity

Esta propuesta **no sustituye** la especificación geométrica recursiva ni las reglas de comportamiento existentes. Es una **línea experimental adicional** que necesita importar sus definiciones vigentes y no asumir enlaces que la geometría real prohíba.

Se recomienda mantener separadas:

- **Geometría Trinity:** estructura de esferas, Tiers, intersecciones, contención y linajes.
- **Semántica operacional:** correspondencia de direcciones con referencias, puertos y transformaciones.
- **Motor cuántico:** estados, puertas, mediciones y validación física.
- **Motor de aprendizaje:** parámetros, datos, objetivo y optimizador.
- **Evaluación:** controles clásicos, cuánticos y costes reales.

Los resultados históricos de Trinity en otros problemas **no constituyen evidencia** a favor de esta hipótesis neuronal-cuántica. Debe evaluarse como una nueva familia de experimentos.

## 13. Definición consolidada de la propuesta

> **Trinity-QCD (nombre de trabajo: Quantum Concentration Dynamics).** Arquitectura computacional experimental basada en una geometría esférica recursiva, cuyas regiones direccionales indexan transiciones y transformaciones entre módulos. Un estado cuántico global distribuye amplitudes complejas sobre configuraciones de esfera, dirección y registros internos. Una evolución compatible con la mecánica cuántica propaga y recombina esas amplitudes, produciendo concentraciones probabilísticas e interferencia entre caminos operacionales. Los parámetros de evolución pueden entrenarse con tareas y observables definidos. Su utilidad, eficiencia y posible ventaja frente a métodos clásicos son hipótesis sometidas a verificación experimental.

### Resultado mínimo exigido a la primera prueba de concepto

La primera demostración deberá mostrar **cuatro hechos, separadamente**:

1. Una dirección local apunta a una referencia operacional inequívoca en otra esfera.
2. La propagación es válida como operación cuántica y conserva la norma.
3. Dos rutas coherentes pueden recombinarse y cambiar una concentración por interferencia.
4. Una entrada o un parámetro entrenable puede modificar esa concentración y mejorar una tarea definida sin quebrar las tres propiedades anteriores.

Si se verifican los cuatro, Trinity contará con una **prueba de concepto de dinámica de concentraciones cuánticas dirigida por geometría**, no todavía con una red neuronal cuántica competitiva ni con ventaja cuántica.

---

## 14. Bibliografía de referencia

Estas referencias documentan mecanismos ya conocidos relacionados con la propuesta; no se citan como pruebas de originalidad o eficacia de Trinity.

1. Portugal, R. (2016). *Staggered quantum walks on graphs*. **Physical Review A**, 93, 062335. https://doi.org/10.1103/PhysRevA.93.062335
2. *Quantum-walk search in motion* (2024). **Scientific Reports**. https://www.nature.com/articles/s41598-024-51709-0 — modelo de posición, moneda y desplazamiento unitario.
3. Dernbach, S., Mohseni-Kabir, A., Pal, S., Gepner, M. & Towsley, D. (2019). *Quantum walk neural networks with feature dependent coins*. **Applied Network Science**, 4, 76. https://link.springer.com/article/10.1007/s41109-019-0188-2 — relación entre paseos cuánticos y parámetros dependientes de datos.
4. Schuld, M., Bergholm, V., Gogolin, C., Izaac, J. & Killoran, N. (2019). *Evaluating analytic gradients on quantum hardware*. **Physical Review A**, 99, 032331. https://doi.org/10.1103/PhysRevA.99.032331
5. Larocca, M., et al. (2025; preprint inicial de 2024). *Barren Plateaus in Variational Quantum Computing*. **Nature Reviews Physics**, 7, 174–189. https://doi.org/10.1038/s42254-025-00813-9 — limitaciones de entrenabilidad de modelos variacionales. Preprint: https://arxiv.org/abs/2405.00781
6. Chagas, B. & Portugal, R. (2020). *Discrete-Time Quantum Walks on Oriented Graphs*. **EPTCS**, 315, 26–37. https://doi.org/10.4204/EPTCS.315.3 · https://arxiv.org/abs/2001.04814 — operadores unitarios sobre conectividades orientadas.

---



## Apéndice A. Guía de lectura de conceptos

| Concepto | Qué representa | Cómo se verifica o utiliza |
|---|---|---|
| Esfera Trinity | Módulo y marco geométrico | Contrato de geometría y enlaces |
| Dirección u | Coordenada unitaria en el marco local | Marco Qᵢ, partición y referencia |
| Punto νᵢ(u) | Posición en el espacio geométrico | cᵢ + rᵢQᵢu |
| Región k | Conjunto de direcciones discretizado | Cobertura y fronteras deterministas |
| Amplitud a | Coeficiente complejo del estado | Evolución lineal y normalización |
| Ocupación P(i) | Masa total de una esfera | Suma sobre regiones y registros |
| Concentración P(k\|i) | Distribución local condicionada | Cociente válido solo si P(i) > 0 |
| Fase relativa | Relación entre amplitudes | Cambia términos de interferencia |
| Puerto | Grado de libertad de transición | Catálogo e inversión de la referencia |
| Aprendizaje | Ajuste de parámetros de puertas | Objetivo y generalización medidos |

Un camino es una contribución en la expansión de la evolución. Una concentración es una probabilidad derivada del estado. Esta distinción evita interpretar el dibujo de una ruta como una secuencia de decisiones ya observadas.

## Apéndice B. Procedencia y reproducción de esta edición

**Documento base.** Trinity — Propuesta de una arquitectura neuronal cuántica de concentración direccional, versión 0.1.0, 24 de octubre de 2026. Se conserva como fuente independiente. La versión 0.2.0 mantiene sus hipótesis H1–H5, etapas E0–E6, diez decisiones pendientes y límites L1–L8; añade contratos matemáticos y apoyos visuales. Las recomendaciones numéricas del §8.1 son nuevas y se identifican como propuestas.

**Naturaleza de las figuras.** Figuras 1, 2, 5 y 7: esquemas conceptuales. Figura 3: distribución sintética normalizada. Figuras 4 y 6: cálculo analítico a partir de las ecuaciones. No contienen resultados de entrenamiento, medidas de hardware ni una geometría Trinity certificada.

**Archivos reproducibles.** El directorio de esta edición incluye la fuente Markdown, la fuente XeLaTeX y el generador build_editorial.py. Las siete figuras se entregan en SVG, PDF y PNG. El archivo interferencia_analitica.csv conserva las 401 fases y sus probabilidades. El script verifica identidades del ejemplo analítico; no implementa ni valida el motor cuántico de Trinity. Requiere Python con NumPy y Matplotlib; para componer el PDF requiere XeLaTeX y las fuentes originales instaladas.

**Revisión bibliográfica.** Se verificaron las fichas primarias de [3]–[6] el 24 de octubre de 2026. Se completaron autores y metadatos de [3] y [6], y se actualizó [5] a la publicación de 2025 conservando su preprint de 2024. [1] y [2] se mantienen como referencias heredadas del documento base; esta edición no representa una revisión exhaustiva de literatura.
