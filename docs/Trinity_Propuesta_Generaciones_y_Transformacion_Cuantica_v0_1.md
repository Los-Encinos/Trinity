# Trinity: generaciones sucesivas y transformación cuántica

Estado: **propuesta de investigación y diseño, pendiente de implementación**.
Fecha: 17 de octubre de 2026. Versión de esta propuesta: 0.1.

Base verificable: [R1](Trinity_Protocolo_Recursividad_R1_v0_1.md),
[entrelazamiento 3Q](Trinity_Protocolo_3Q_Entanglement_v0_1.md) y
[roadmap](RESEARCH_ROADMAP.md). Los resultados anteriores se conservan.

## 1. Pregunta y respuesta propuesta

¿Cómo construir G0 -> G1 -> ... de manera consistente y asociar a cada transición
una transformación válida de estados cuánticos?

Se propone separar tres decisiones: qué geometría nace, qué sistemas cuánticos
representan esos registros y qué dinámica se aplica a esos sistemas. La geometría
será información clásica fijada antes de evolucionar el estado. Una hija geométrica
solo tendrá un cúbit cuando una política de asignación explícita lo establezca.

La primera investigación tendrá dos etapas independientes:

1. **R2 geométrica:** recurrencia por fronteras generacionales, con parejas de radios
   iguales y familias de referencia cerradas analíticamente.
2. **QG1 cuántica:** ancillas preparadas, acoplamientos progenitora-hija explícitos
   y evolución unitaria ampliada. Su reducción define un canal hacia las hijas.

Construir una aplicación CPTP acredita validez algebraica. Elegir ese mapa por
motivos geométricos sigue siendo una hipótesis del modelo, que requiere estudios
posteriores sobre información conservada, capacidad descriptiva y utilidad.

## 2. Procedencia de las decisiones

| Elemento | Procedencia |
| --- | --- |
| Centroide, holgura, contracción y contención | Construcción candidata de Trinity y consecuencia matemática, verificadas en R1 |
| Progenitoras exclusivamente en Gn | Elección propuesta del protocolo R2 |
| Parejas circulares explícitas de radios iguales | Restricción de alcance heredada y elección R2 |
| Ciclo cuadrado, semillas y valores de eta | Elecciones del protocolo, sin rango universal |
| Un cúbit por registro de esfera y ancilla en cero | Hipótesis de representación y elección QG1 |
| Dos pulsos XX y ZZ, parametrizados por el solapamiento progenitor | Hipótesis de dinámica entre generaciones |
| Unitariedad, isometrías y canales CPTP | Estructuras de teoría cuántica estándar, fuentes al final |
| Orden tensorial, tolerancias, límites y estados de parada | Convenciones de implementación |
| Radios desiguales, fusión, selección óptima y mecanismo físico | Problemas pendientes |

## 3. Recurrencia geométrica propuesta

### 3.1 Frontera, selección y simultaneidad geométrica

Gn contiene exclusivamente los registros nacidos en n. El archivo acumulado An
contiene G0,...,Gn. Solo Gn puede aportar progenitoras a Gn+1. No se reutilizan
parejas antiguas ni se seleccionan parejas entre generaciones.

Antes de construir una transición se fija Sn, una lista de parejas no repetidas de
Gn. Todas las hijas se calculan desde una instantánea inmutable de Gn; ninguna
hija participa en su propia transición. La selección no se deduce automáticamente
de detectar una intersección.

El constructor inicial solo admite parejas de radios exactamente iguales. Un
selector general debe registrar las parejas desiguales como fuera de alcance,
sin aproximarlas por un radio medio. Las semillas propuestas garantizan radio
común dentro de cada generación y permiten reutilizar las primitivas actuales.

### 3.2 Regla local y garantía heredada

Para una pareja seleccionada i,j de radio rn y 0<dij<2rn:

\[
c_h=(c_i+c_j)/2,\quad
\delta_h=r_n-d_{ij}/2,\quad
r_h=\eta\delta_h,\quad 0<\eta<1.
\]

Se verifican sobre los valores almacenados los dos márgenes
hi=ri-||ch-ci||-rh. Solo se admite una hija con radio positivo y márgenes
normalizados estrictamente mayores que 1e-12. Los otros candidatos conservan
su registro como inactivos o no resueltos. No se reparan coordenadas ni radios.

La hija está contenida en ambas progenitoras. Por transitividad, también lo está
en cada ancestro de cualquiera de sus caminos de linaje. Esto certifica una
contención ancestral; no atribuye interacciones volumétricas múltiples al modelo.

Además rh<eta*rn para parejas circulares. La contracción del radio no demuestra
por sí sola que existan parejas admisibles en la siguiente generación.

### 3.3 Identidad, roles y coincidencias

Cada hija tendrá identidad estructural dada por generación, pareja canónica de
identificadores de progenitoras y versión de la construcción. El registro conserva
por separado parámetros, roles, índice del ciclo y política de selección. Los
identificadores no dependen de coordenadas ni de la enumeración de entrada.

Los linajes forman un DAG, no necesariamente un árbol: una progenitora puede
participar en varias parejas. Las coincidencias geométricas se auditan y no se
fusionan. La proximidad dentro de tolerancia no se tratará como relación de
equivalencia transitiva ni como permiso para identificar sistemas cuánticos.

Los roles cuánticos X y Z se declaran explícitamente para cada pareja. Ordenar
identificadores para deduplicar no asigna roles físicos. Un relabelado coherente
debe transportar también roles, calendario y factores tensoriales.

### 3.4 Parada y presupuestos

Se distinguirán: frontera sin hijas admisibles, selección vacía, contención no
resuelta, configuración fuera de alcance, profundidad máxima, radio mínimo y
presupuesto de registros o memoria. Una interrupción administrativa no se
presentará como extinción matemática.

Se proponen max_depth=4 para la caracterización geométrica inicial y max_depth=2
para la primera ejecución cuántica acumulada. Los límites se registrarán antes
de ejecutar. No se truncará silenciosamente una selección para ajustarla al límite.
Una etapa se valida completa antes de incorporarla al archivo; los intentos de
una etapa interrumpida se conservan sin declararla completa.

Se registrarán r_h/r_inicial y r_h/r_progenitora, precisión de coordenadas y
recentrados usados para cálculo. Las tolerancias locales usarán el radio
progenitor; un radio mínimo respecto de la semilla limita la resolución global.
No se afirmará certificación de aritmética exacta a partir de float64.

## 4. Semillas y predicciones geométricas independientes

### 4.1 Control de extinción heredado de R1

La configuración de tres esferas de R1 produce dos hijas a distancia 1.5 L,
ambas de radio 0.125 L. En una política de frontera exclusiva, su única pareja
está separada. G2 es vacía. Obtener más descendientes de ese caso exigiría
cambiar la política, no simplemente repetir el código.

### 4.2 Familia cuadrada de múltiples generaciones

G0 consta de cuatro esferas en los vértices de un cuadrado de lado d0, radio r0
y centro común de simetría. Coordenadas iniciales: (+/-d0/2,+/-d0/2,0), con ciclo
orientado v0,v1,v2,v3 alrededor del cuadrado.

Sn selecciona exclusivamente las cuatro aristas (vk,v(k+1) mod 4). La hija hk
procede de esa arista; el ciclo siguiente será h0,h1,h2,h3. Las diagonales pueden
solaparse: quedan no seleccionadas y su existencia se registra. Esta semilla
puede tener intersecciones triples o cuádruples; no se afirma que estén vacías
ni se les asignan hijas u operadores.

Los puntos medios forman otro cuadrado, girado pi/4 y reducido por 1/sqrt(2).
Mientras las aristas sean admisibles:

\[
d_n=d_0 2^{-n/2},\qquad
r_{n+1}=\eta(r_n-d_n/2),
\]
\[
r_n=\eta^n\left[r_0-\frac{d_0}{2}
\sum_{k=0}^{n-1}\left(\frac{1}{\eta\sqrt2}\right)^k\right].
\]

La expresión de suma finita también cubre eta=1/sqrt(2), sin división singular.
Las predicciones solo se aplican a las generaciones construidas desde aristas
admisibles. Una prolongación formal con radios negativos no es geometría válida.

**Caso finito principal:** r0=1, d0=0.5, eta=0.5.

| Generación | Radio común | Lado del cuadrado de centros | Resultado siguiente |
| --- | --- | --- | --- |
| G0 | 1 | 0.5 | Cuatro hijas |
| G1 | 0.375 | 1/(2sqrt(2)) | Cuatro hijas |
| G2 | 3/16-1/(8sqrt(2)) ≈ 0.0991116523516816 | 0.25 | Sin hijas: 0.25>2r2 |

**Caso persistente ideal, solo geométrico inicialmente:** r0=1, d0=0.25, eta=0.9.
Si eta>1/sqrt(2) y

\[
0<d_0/r_0<2\left(1-\frac{1}{\eta\sqrt2}\right),
\]

la solución cerrada garantiza aristas circulares en toda generación finita en
aritmética exacta. Aquí el umbral es aproximadamente 0.428651597363228, mayor
que 0.25. Los radios tienden a cero sin que exista una generación terminal finita
en la recurrencia ideal. La simulación sí debe detenerse por sus límites.

Esta distinción prueba que “contracción” y “terminación finita” son propiedades
diferentes. No se investigará un objeto límite como parte de la primera entrega.

## 5. Asignación cuántica propuesta

### 5.1 Modelo acumulado, recomendado como primera referencia

Cada registro aceptado representa un cúbit distinto. Registros geométricamente
coincidentes siguen siendo sistemas abstractos distintos, identificados por
linaje. Si se desea interpretar una sola localización como un solo sistema físico,
hará falta otra política antes de usar esa interpretación.

Sea HAn el registro de todos los cúbits acumulados y Hnuevas el de las mn+1 hijas.
Todas las nuevas ancillas se preparan en |0>. Se añaden al final del orden tensorial;
la lista de identificadores que define cada factor se guarda completa.

\[
J_n|\psi\rangle=|\psi\rangle\otimes|0\rangle^{\otimes m_{n+1}},
\quad V_n=U_nJ_n,
\quad V_n^\dagger V_n=I.
\]

\[
\rho_{A_{n+1}}=V_n\rho_{A_n}V_n^\dagger.
\]

La isometría se obtiene de preparar ancillas y evolucionar unitariamente. Conserva
la información global e inner products, aunque puede modificar las reducciones
de las progenitoras. No implica que cada hija reciba una copia del estado parental.

### 5.2 Dinámica local concreta que se propone contrastar

Para una hija h de una pareja con roles ordenados (i,j), sea

\[
t_h=d_{ij}/r_n,\quad g_h=(4+t_h)(2-t_h)^2/16,
\quad \alpha_h=\lambda_Xg_h,\quad\beta_h=\lambda_Zg_h.
\]

Primera elección: lambdaX=lambdaZ=pi/4, adimensionales, y dos pulsos:

\[
W_{ih}=e^{-i\alpha_h X_iX_h},\qquad
W_{jh}=e^{-i\beta_h Z_jZ_h},\qquad
U_h=W_{jh}W_{ih}.
\]

La pareja progenitora aporta el solapamiento que parametriza dos operaciones
distintas. Cada pulso tiene su ángulo completo y su costo propio; no se declara
equivalencia con un único pulso ni un presupuesto energético físico.

La regla es una **nueva hipótesis explícita**. No se obtiene automáticamente de la
posición de la hija. Las operaciones tienen soportes de dos cúbits; la genealogía
de tres participantes no introduce un Hamiltoniano fundamental de tres cuerpos.

En el ciclo, roles (i,j)=(vk,v(k+1) mod 4). El calendario primario recorre h0,...,h3
y, para cada hija, aplica primero Wih y después Wjh. Otros calendarios tendrán
identificación independiente. Los pulsos de hijas diferentes que comparten una
progenitora no se supondrán conmutativos. No se reactivan además los términos
XX/ZZ del protocolo antiguo salvo que otro caso los seleccione explícitamente.

### 5.3 Segundo modelo: conservar solo la frontera

Para estudiar una transformación Gn -> Gn+1 se prepara el mismo conjunto de
ancillas y se descartan TODAS las progenitoras después de sus pulsos:

\[
\Phi_n(\rho_n)=\operatorname{Tr}_{G_n}
\left[U_n(\rho_n\otimes|0\cdots0\rangle\langle0\cdots0|)U_n^\dagger\right].
\]

Una representación de Kraus explícita es

\[
K_z=(\langle z|_{G_n}\otimes I_{G_{n+1}})U_n
(I_{G_n}\otimes|0\cdots0\rangle),\qquad
\sum_zK_z^\dagger K_z=I_{G_n}.
\]

Por construcción, Phi es CPTP. Los padres se descartan una vez al final; no se
aplican canales independientes por hija ni se usa rho_i tensor rho_j para
reemplazar un estado conjunto posiblemente correlacionado. Si no nacen hijas,
el espacio de salida geométrica es trivial y la simulación termina explícitamente.

Este modelo tiene una semántica de pérdida de información diferente de la del
archivo cuántico acumulado. Si se usa la misma secuencia de operaciones de frontera,
puede contrastarse con reducir el modelo acumulado: los ancestros que ya no
interactúan pueden trazarse antes o después sin cambiar el resultado restante.
Si se reintroducen interacciones con ancestros, esa equivalencia deja de estar
garantizada y no se asumirá dinámica cerrada sobre la frontera.

## 6. Verificación cuántica e información transferida

La validez del canal y la transferencia útil son preguntas separadas. Un canal
constante que solo prepara ancillas es CPTP, pero no transporta información.

### 6.1 Referencias locales y controles

- lambdaX=lambdaZ=0: isometría de preparación, padres intactos; canal a las hijas
  constante en |0...0>. Geometría y linajes no cambian.
- Cada fortaleza nula por separado; intercambio del orden de pulsos; generadores
  conmutativos como control. Se derivará la predicción de cada preparación.
- Una pareja y su hija, orden tensorial (i,h,j), preparación |00+>: coincide con
  el circuito 3Q previo XXI/IZZ. En orden X seguido de Z se espera
  tau=sin²(2alpha)sin²(2beta); en orden inverso, separación j|ih. Así se dispone
  de referencias ya contrastadas, mediante una permutación explícita de factores.
- Un test independiente de transferencia al hijo usa las entradas parentales
  |+0> y |-0>, con hija |0>. Tras los dos pulsos y descartar padres, la distancia
  de traza entre estados hijos debe ser |sin(2alpha)|. El pulso Z común no cambia
  esa distancia. Para los ángulos principales es positiva y excluye canal constante.
- Se comparará cada exponencial de Pauli con cos(theta)I-i sin(theta)P y con QuTiP.

**Limitación demostrable del mapa local XX/ZZ.** Para una sola hija, Xi y Zj
conmutan y ambos actúan como controles. Si Pi(x,z) proyecta sobre sus autovalores
x,z en {+1,-1}, el canal reducido es exactamente

\[
\Phi(\rho)=\sum_{x,z}\operatorname{Tr}[\Pi(x,z)\rho]
|\chi_{xz}\rangle\langle\chi_{xz}|,\qquad
|\chi_{xz}\rangle=e^{-i\beta zZ}e^{-i\alpha xX}|0\rangle.
\]

Es un canal de medir y preparar, que rompe el entrelazamiento entre la hija y
una referencia externa. Puede producir entrelazamiento en la descripción
acumulada y transportar dependencia clásica al descartar padres. Estas dos
propiedades no demuestran transferencia cuántica coherente hacia la hija.
La conclusión se refiere a este mapa local: no se extrapolará sin análisis al
canal colectivo de varias hijas cuyos padres desempeñan roles incompatibles.

### 6.2 Familia alternativa para investigar herencia cuántica

Si se desea transferencia coherente, se propone contrastar el mapa anterior con
un intercambio parcial entre una progenitora fuente i y su hija h:

\[
S_{ih}=\operatorname{SWAP}_{ih}=\frac{I+X_iX_h+Y_iY_h+Z_iZ_h}{2},
\quad W_{ih}(\varphi)=e^{-i\varphi S_{ih}}
=\cos\varphi I-i\sin\varphi S_{ih}.
\]

Primera parametrización candidata: varphi=lambdaT*g(d/r), lambdaT=pi/4.
El solapamiento corresponde a las dos progenitoras geométricas, aunque solo una
sea fuente del pulso. La fuente es un rol explícito; no se deduce de identidad
canónica, radio o proximidad. La otra progenitora conserva su función geométrica.
Alternar fuentes o aplicar dos intercambios sucesivos son variantes diferentes,
que requieren calendario y referencias propios.

Con hija preparada en sigma=|0><0|, descartando la fuente, el canal es

\[
\Psi_\varphi(\rho)=\cos^2\varphi\,\sigma+
\sin^2\varphi\,\rho+i\sin\varphi\cos\varphi[\sigma,\rho].
\]

La expresión se escribe para rho de traza uno; su extensión lineal usa
cos²(varphi)*Tr(rho)*sigma. Se comprobará contra Kraus/Choi y el circuito ampliado.
Referencias independientes:

- varphi=0: canal constante en sigma.
- varphi=pi/2: intercambio completo, salida hija igual a la entrada parental,
  incluso cuando esta está entrelazada con una referencia; la fuente termina
  en sigma. Este control algebraico queda fuera de los ángulos principales.
- Para media pareja de Bell como entrada y referencia intacta, la negatividad
  referencia-hija es sin²(varphi)/2. Es positiva para 0<varphi<pi/2 y contrasta
  con la destrucción de ese entrelazamiento en el mapa local XX/ZZ.

Este mapa preserva cierta información cuántica sin copiarla: transfiere y altera
el estado de la fuente. No demuestra transmisión perfecta cuando varphi<pi/2,
ni capacidad cuántica positiva de usos asintóticos a partir de esa negatividad.
La primera investigación comparará ambas familias en tamaños pequeños antes
de decidir qué significado de herencia se adopta para generaciones completas.
La recomendación inicial es usar XX/ZZ como continuidad y control de correlaciones,
y el intercambio parcial como candidato principal cuando el objetivo sea
transferir información cuántica a la nueva frontera. Ambas reglas conservarán
identidad propia; no se cambiará una por otra durante una corrida.

### 6.3 Certificación del mapa

En dimensiones pequeñas se comprobarán V†V=I, completitud de Kraus y Choi con
convención explícita

\[
C_\Phi=\sum_{ab}|a\rangle\langle b|\otimes\Phi(|a\rangle\langle b|),
\quad C_\Phi\succeq0,\quad\operatorname{Tr}_{salida}C_\Phi=I_{entrada}.
\]

La Choi será no normalizada. Se añadirá un sistema de referencia entrelazado en
los casos pequeños; comprobar positividad en unas pocas entradas no sustituye
la demostración estructural de completa positividad.

Se medirán estados y correlaciones de las hijas, coherencias, información mutua
y distancia de traza entre entradas declaradas. No se usará la 3-tangle como
diagnóstico de estados de más de tres cúbits. No se prometerá conservar estados
parentales arbitrarios en padres e hijas: lo impide la no clonación universal.

### 6.4 Costos de la primera entrega

El cuadrado tiene cuatro registros por generación: dos transiciones acumuladas
usan doce cúbits, 4096 amplitudes complex128 (64 KiB para un ket). Una densidad
global densa de doce cúbits requiere 256 MiB y una unitaria densa de ese tamaño
también; no se construirán para el barrido principal. Se aplicarán pulsos por
contracción tensorial y se obtendrán reducciones pequeñas desde el ket.

El modelo de frontera usa hasta ocho cúbits antes de descartar padres y matrices
de cuatro cúbits entre etapas. Las certificaciones matriciales exhaustivas se
reservarán a esos tamaños pequeños, con estimación de memoria previa. Una
Choi del registro acumulado completo no forma parte de la entrega.

Para la referencia acumulada se propone |0+0+> en el orden cíclico de G0. La
comparación con frontera utiliza exactamente la misma preparación y calendario.
La no constancia del canal se verifica con los controles locales, sin deducirla
solamente del entrelazamiento observado en esa preparación fija.

## 7. Plan de trabajo y condiciones de avance

| Etapa | Entrega | Condición para avanzar |
| --- | --- | --- |
| R2.1 | Especificación de frontera, selector, linajes y paradas | Semántica única versionada y oráculos independientes |
| R2.2 | Semilla cuadrada finita, persistente acotada y control R1 | Referencias, contención ancestral, transformaciones y paradas correctas |
| QG1.1 | Una hija: XX/ZZ frente a intercambio parcial | Isometría, Kraus, Choi, referencias locales y referencia externa aprobadas |
| QG1.2 | Cuadrado, dos transiciones y ambos modos de registro | Estados reducidos concordantes y presupuesto respetado |
| Investigación posterior | Comparación de reglas de acoplamiento y selección | Pregunta informacional, controles y recursos fijados previamente |

Arquitectura propuesta: mantener recursion como primitiva R1; añadir un
coordinador de generaciones con selector explícito, un compilador independiente
de eventos geométricos a pulsos y un motor de ancillas/isometrías/canales.
No ampliar Geometry a radios distintos por conveniencia de almacenamiento.

Las pruebas incluirán traslación, rotación, escala uniforme, relabelado coherente,
independencia de enumeración y cambios deliberados de centro, radio, calendario,
roles y subsistema descartado. Las coincidencias conservarán linajes y registros
cuánticos separados; en los casos que excedan resolución se informará el límite.

Se conservarán las tolerancias R1/3Q: float64/complex128, álgebra atol=rtol=1e-12,
entropías atol=1e-10 y rtol=0. Se registrará error acumulado por profundidad y
repeticiones. Si excede la aceptación, se informa el fallo; no se normalizan estados
ni reparan densidades para aprobar. Continuarán pasando los protocolos anteriores,
pytest, Ruff y formato. No se requieren nuevas dependencias.

Cada nueva corrida tendrá directorio exclusivo, report, manifest, summary,
fuentes archivadas, hashes, configuración completa, límites, causas de parada y
figuras de geometría/linaje y correlaciones por generación. Se distinguirán las
reglas propuestas de las propiedades probadas y de los resultados numéricos.

## 8. Fuentes y alcance de sus aportaciones

1. [W. F. Stinespring, Positive Functions on C*-Algebras (1955)](https://community.ams.org/journals/proc/1955-006-02/S0002-9939-1955-0069403-4/S0002-9939-1955-0069403-4.pdf).
   Fundamento de la dilatación de mapas completamente positivos. No prescribe
   la geometría ni los generadores de Trinity.
2. [IBM Quantum, Channel representations](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/quantum-channels/representations-of-channels).
   Convenciones operativas para representaciones de Kraus, Choi y dilataciones.
3. [Wootters y Zurek, A single quantum cannot be cloned (1982)](https://doi.org/10.1038/299802a0).
   Restricción sobre la copia universal exacta de estados desconocidos.
4. [Ciccarello et al., Quantum collision models: open system dynamics from repeated interactions (2022)](https://arxiv.org/abs/2106.11974).
   Contexto para interacciones repetidas con sistemas auxiliares y tratamiento
   de memoria. Se usa como marco de comparación; QG1 no afirma por ello un
   límite continuo, una ecuación maestra ni dinámica markoviana física.
5. [Ziman et al., Quantum homogenization, publicado como Diluting quantum information (2002)](https://arxiv.org/abs/quant-ph/0110164).
   Antecedente de interacciones de intercambio parcial entre un sistema y ancillas.
   La asociación del ángulo con g(d/r) y el selector de fuentes de Trinity son
   hipótesis nuevas; no se atribuyen a este trabajo.

Las recurrencias cuadradas, la política de frontera y el mapa concreto QG1 son
propuestas y derivaciones de este documento. Las fuentes respaldan el marco
cuántico, no validan la hipótesis de que el solapamiento determine esos pulsos.
