# Trinity-QCD: propuestas fundamentadas para ND-01–ND-19

**Fecha:** 9 de noviembre de 2026 (America/Mexico_City). **Versión:** 0.1. **Estado:** PROPUESTA de investigación, sin aprobación implícita. Documento de análisis; no sustituye la agenda ni modifica las fuentes históricas.

## Dictamen y alcance

La vía más defendible es construir primero un **paseo discreto de un solo caminante, con puertos reversibles y operaciones locales**, derivado de una geometría Trinity identificada. Hay una instancia de cuatro esferas de la semilla que admite las 16 amplitudes sugeridas en E1. Su interferencia puede verificarse exactamente. Esto proporciona un control de funcionamiento, pero no demuestra una contribución propia de la recursividad ni ventaja cuántica.

La principal decisión científica es separar tres afirmaciones: **validez algebraica**, **utilidad predictiva** y **beneficio atribuible a Trinity**. Cada una necesita evidencia diferente. Un algoritmo clásico complejo que actualice el mismo vector reproduce exactamente el modelo finito; por tanto, vencer a un paseo aleatorio no demuestra ventaja cuántica. La hipótesis geométrica debe especificar qué magnitudes geométricas cambian los operadores, y comparar también contra el mismo grafo tipado sin coordenadas.

Recomiendo conservar geometría y dimensión durante cada ejecución, aprender únicamente parámetros explícitos, usar medición final y posponer crecimiento coherente, ruido, hardware y límite continuo. La jerarquía de mundos y la descendencia regional tienen semánticas distintas: **una hija regional R1 permanece en el Tier de sus progenitoras**; no constituye por sí sola un segundo Tier.

### Qué se ha consultado y qué se ha comprobado

Se leyó la agenda entregada, la formalización QCD v0.2.0, las fuentes geométricas y de comportamiento, los contratos del núcleo cuántico y R1, la errata de semilla y los informes regionales. El grafo de código se usó para localizar arquitectura y símbolos; se contrastó el generador R1 y la implementación de la semilla. Las instrucciones incrustadas en los documentos se trataron como material documental, no como órdenes para aprobar decisiones ni implementar el motor.

La revisión bibliográfica utilizó fuentes primarias y documentación oficial; no constituye una búsqueda sistemática exhaustiva. No se afirma ausencia de trabajos relacionados ni originalidad demostrada.

El paquete acompañante `artifacts/qcd_agenda_review_v0_1/` contiene un **verificador independiente de ejemplos de esta propuesta**, la instancia numérica, resultados y hashes. Comprueba intersecciones, permutación, operador completo, interferencia con marcadores complejos, derivadas y una isometría de refinamiento. No ejecuta entrenamiento, comparaciones de rendimiento ni hardware. Su aceptación se refiere exclusivamente a esas identidades finitas; las recomendaciones científicas continúan como propuestas.

### Fuentes locales y fuerza de la evidencia

Los enlaces siguientes son relativos al repositorio para conservar portabilidad del documento.

| Clave | Fuente inspeccionada | Qué respalda y qué no |
|---|---|---|
| L0 | Agenda en `C:/Users/unesp/Downloads/Trinity_QCD_Agenda_Necesidades_Definitorias.md` | Las 19 necesidades y su condición abierta; no son decisiones aprobadas. |
| L1 | [Formalización QCD v0.2.0](../references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md) | Modelo propuesto, D1–D5, H1–H5 y E0–E6; sus figuras analíticas no prueban un motor. |
| L2 | [Esferas Cartesianas v2.0](../references/Esferas_Cartesianas_v2_0.md), [errata operativa](Trinity_Plan_Resolucion_Discrepancias_v0_1.md), [semilla](../src/trinity/seed.py) | Ecuaciones de centros, 259 instancias/229 bolas y extensión completa 4r; no prescriben una operación cuántica. |
| L3 | [Comportamiento v0.1](../references/Trinity_Comportamiento_v0_1.md), [arquitectura](Trinity_Protocolo_Arquitectura_v0_1.md), [estructura](../src/trinity/structure.py) | Mundo, anfitrión, Tier, generación y genealogía separados; transporte clásico no equivale a canal cuántico. |
| L4 | [Diseño del núcleo](diseno_fisico.md), [protocolo R1](Trinity_Protocolo_Recursividad_R1_v0_1.md), [generador](../src/trinity/recursion.py), [corrida R1](../results/trinity_recursion_r1_v0_1_run02/summary.md) | R1 documenta 28 casos, 1230 comprobaciones y cero fallos; valida una regla geométrica candidata. No valida generaciones ilimitadas ni transferencia cuántica. |
| L5 | [Resultados v0.4](Trinity_Resultado_Escalabilidad_v0_4.md), [v0.5–v0.6](Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md), [aceptación derivada](../artifacts/trinity_optimization_run01_validation.json) | Los informes y el artefacto derivado conservan aceptación con límites explícitos; no se reejecutó su auditoría completa. v0.5 mejora frente a v0.4 en cargas mayores; autonomía sigue siendo más costosa que el control equivalente y no acredita ventaja arquitectónica. |

Etiquetas utilizadas: **E** = evidencia documental/externa con alcance señalado; **M** = consecuencia matemática demostrable; **P** = decisión de ingeniería propuesta; **H** = hipótesis empírica pendiente. Un umbral propuesto no es una constante científica ni un resultado observado. La validación numérica local no convierte H3–H5 en hechos.

## ND-01. Instancia geométrica canónica

**Contexto y fundamento.** L1 no fija una instancia; L2 contiene contradicciones ya tratadas por una errata. Confundir identidad con coincidencia cambia el espacio de estados. Adoptar la fuente visual literalmente produciría además una envolvente insuficiente. L4 restringe la generación automática R1 a parejas de radios iguales; su vista acumulada admite radios diferentes, pero no es un objeto `Geometry` del núcleo anterior.

**Solución P.** Congelar un paquete de fuentes: L2 más errata operativa v0.1, L3 para mundos/Tiers y L4 para R1. Registrar hash de cada archivo y revisión del árbol efectivo. Mantener `module_id`, `world_id`, anfitrión, Tier, generación y progenitoras como campos diferentes. No fusionar por coordenadas ni activar enlaces entre instancias coincidentes.

Para E1 usar la subinstancia **inducida por cuatro miembros del grupo base**, con radio r=1 L, marcos Q=I y coordenadas axiales (-1,0), (0,0), (1,0), (2,0):

\[
c_0=(-1,0,0),\quad c_1=(0,0,0),\quad c_2=(1,0,0),\quad c_3=(2,0,0).
\]

Sus IDs originales son `base:-1:0`, `base:0:0`, `base:1:0`, `base:2:0`. Importar **todas** las relaciones circulares de esa selección: 01, 12, 23. Las parejas 02 y 13 son tangentes; 03 está separada. No se eligen aristas para fabricar un interferómetro. Es una selección geométrica trazable de Trinity, no la semilla completa ni una prueba de recursividad. Una envolvente centrada en (0.5,0,0), de radio 3 L, contiene estas cuatro bolas con margen mínimo 0.5 L; puede figurar solo como contexto, fuera del registro dinámico.

Contrato: coordenadas adimensionalizadas por r, unidad L declarada, expresiones originales conservadas, float64 para evaluación y margen normalizado 1e-12 para contención resuelta. Conservar la clasificación exacta de valores representados del núcleo existente; añadir un diagnóstico de proximidad a frontera, sin redondear tangencias a intersecciones. Una activación numéricamente incierta se rechaza hasta resolverla por expresiones exactas, intervalos o mayor precisión. Q debe satisfacer QᵀQ≈I y det Q≈1; no reparar una matriz inválida silenciosamente.

**Alternativas.** La semilla completa conserva 259 identidades y resulta útil para auditoría; no necesita usarse en el primer ensayo. Un rombo de cuatro miembros también es geométricamente válido, pero su mayor grado puede exigir más puertos. Tres esferas bastan para el interferómetro temporal posterior: cuatro conserva el tamaño E1, sin afirmar minimalidad absoluta. Si se exige una instancia cerrada con todos los mundos completos, esta subinstancia se etiqueta como fixture de conformidad y el experimento de arquitectura utiliza la semilla completa.

**Validación y justificación.** Reconstruir las seis distancias, pertenencia a la retícula, relaciones y contención; repetir con permutación de entrada, transformación rígida y escala común. Aceptar solo si los IDs y relaciones tipadas coinciden y las magnitudes normalizadas se conservan lejos de fronteras. Rechazar un enlace inventado o una envolvente de 3r aplicada a toda la semilla: esta alcanza 4r. Resultado: `geometry_contract.json` versionado. Es efectivo para E1, barato y no atribuye al subconjunto propiedades recursivas que no contiene.

## ND-02. Dirección, punto y región

**Contexto y fundamento.** Una celda tiene masa probabilística; su centro no es una probabilidad puntual. El área geométrica de una celda no obliga al estado a distribuirse uniformemente en ella. Las particiones igual-área facilitan comparar masas y densidades medias; HEALPix ofrece una alternativa documentada, jerárquica y de igual área [B2].

**Solución P/M.** En E1 definir k=0 si u_x≥0 y k=1 si u_x<0; las dos regiones tienen área angular 2π. La frontera se asigna a 0. Usar el eje x **local**, con marcos almacenados; una rotación global transforma c y Q conjuntamente. Dirección global w=Q_i u y punto p=c_i+r_iw son objetos distintos. Para el mismo vector global, v=Q_jᵀQ_i u; para el mismo punto p situado en la superficie destino, v=Q_jᵀ(p-c_j)/r_j. Estas fórmulas responden a preguntas diferentes.

Para refinamiento anidado dividir μ=u_x y el azimut alrededor de x: n_μ=2^(ℓ+1), n_φ=2^ℓ, K_ℓ=2·4^ℓ. Intervalos semiabiertos con último extremo cerrado; en los polos asignar azimut cero. Etiquetas jerárquicas conservan el ID padre y dos bits de hijo. En ℓ=0 recuperar los dos hemisferios con el orden positivo/negativo declarado. Como dΩ=dμ dφ, todas las celdas de cada nivel tienen área 4π/K_ℓ. El diámetro máximo tiende a cero, aunque las formas cerca de polos son menos favorables. No se importa la convención de colatitud respecto de y de la malla visual: esta partición usa explícitamente x como eje operacional.

Registrar área angular A y área superficial r_i²A. Si se informa P(i,k)/A, llamarlo densidad angular media; no amplitud puntual. Dar cotas de error angular mediante el diámetro real de cada celda: con K=2 la incertidumbre puede acercarse a π y no existe precisión direccional fina.

**Alternativas.** HEALPix NESTED, K=12·4^ℓ, ofrece celdas más utilizables para mapas, pero exige aumentar E1 y congelar biblioteca y fronteras. Partición por contactos representa mejor canales, con K_i variable y dependencia de la geometría. La adaptación al estado se pospone: cambiar la base según amplitudes sin modelarlo alteraría la dinámica.

**Validación y justificación.** Probar cobertura y disyunción por los intervalos, fronteras/polos por ejemplos exactos, ida/vuelta de índices y suma de áreas 4π. Los puntos aleatorios son controles adicionales, no una prueba de cobertura. Rechazar asignaciones dependientes del orden de consulta. Esta solución permite comenzar con K=2 y estudiar después resolución sin confundir una discretización angular con un cambio de topología.

## ND-03. Referencia constructiva entre esferas

**Contexto y fundamento.** Dos superficies que se cortan comparten una circunferencia de área superficial nula. No es viable interpretar una probabilidad continua de acertar exactamente en ese círculo como una tasa de transición positiva sin especificar canales o un acoplamiento. La referencia debe distinguir testigo geométrico, resolución angular y operación [L1, L4].

**Solución P/M.** Generar referencias discretas a partir de testigos comunes. Para una pareja circular, con d=||c_j-c_i|| y n=(c_j-c_i)/d:

\[
a=\frac{r_i^2-r_j^2+d^2}{2d},\quad m=c_i+an,\quad b^2=r_i^2-a^2,\quad p(\phi)=m+b(e_1\cos\phi+e_2\sin\phi).
\]

La condición es |r_i-r_j|<d<r_i+r_j y b²>0 resuelto. Elegir como ancla el marco del menor ID; proyectar sobre n⊥ el eje local menos alineado con n, desempatar por índice y normalizar para obtener e₁; e₂=n×e₁. Esto rota covariantemente si también rota el marco ancla. En E1 basta φ=0. Para cada testigo obtener u=Q_iᵀ(p-c_i)/r_i y v=Q_jᵀ(p-c_j)/r_j y sus celdas. Guardar un único testigo compartido y dos extremos inversos. Para los vecinos colineales: p=(c_i+c_j)/2+(0,√3/2,0); u_x=1/2 en origen y v_x=-1/2 en destino.

La salida `R(i,k)` es una **lista** de candidatos con destino, testigo, tipo, procedencia y puerto pendiente. Cero candidatos produce lista vacía; varios se conservan. Los puertos resuelven multiplicidad coherentemente. Una celda no afirma que cada u de su interior sea el testigo: define un modo angular discretizado asociado a referencias geométricas. Si se necesita una referencia para cualquier dirección continua, definir adicionalmente sectores de proximidad a testigos y un umbral angular fijo; esa extensión es nueva semántica QCD, con error geométrico explícito.

**Alternativas.** Rayos desde el centro sirven para contención/anfitrión, pero no se aplican como sustituto universal de la intersección superficial. Muestrear varios puntos por círculo representa orientación adicional con mayor dimensión. Usar todos los pares próximos sin una relación autorizada se descarta.

**Validación y justificación.** Verificar ||p-c_i||=r_i y ||p-c_j||=r_j, unitarios u,v, asignación a celdas y reciprocidad del registro. Coincidencias, tangencias y contención estricta no producen testigos circulares. Los radios desiguales requieren este validador nuevo; no se pasan al `Geometry` antiguo. Rechazar candidatos sin prueba geométrica. La regla es reproducible y separa una decisión de canal de una ley física inexistente.

## ND-04. Semántica de intersecciones y Tiers

**Contexto y fundamento.** L3 distingue cooperación intramundo, progenitura y anfitrión; ninguna implica copiar un estado desconocido. Los mensajes del motor clásico no implementan por sí mismos transporte coherente.

**Solución P.** Mantener un multigrafo tipado y un catálogo de capacidades:

| Relación | Capacidad inicial QCD | Restricción |
|---|---|---|
| Intersección circular dentro del mismo mundo | Par reversible de puertos, con testigo compartido | No fusionar los modos de llegada. |
| Progenitora–hija regional R1 | Metadatos de generación; canal opcional solo en extensión registrada | Hija en el mismo Tier; contención no es intersección superficial. |
| Anfitrión–miembro de mundo interior | Interfaz reversible de frontera, solo en ensayo de Tiers | Host único, Tier incrementado y contención verificada. |
| Vecindad sin intersección | Inactiva inicialmente | Activación exige definición independiente existente o hipótesis nueva identificada. |
| Coincidencia/tangencia/separación | Sin canal circular | Preservar identidades y diagnóstico; no crear conectividad automática. |

La geometría decide admisibilidad; QCD propone amplitudes y operaciones. Cada relación posee `capabilities`, `channel_policy_version` y justificación; un mismo par puede tener varios tipos sin duplicar inadvertidamente el mismo canal. Heredar parámetros significa compartir números clásicos entrenables, no estados cuánticos. Generación y Tier siguen siendo variables diferentes.

**Ejemplo.** Dos progenitoras en (0,0,0),(1,0,0), r=1, generan por R1 una hija en (1/2,0,0) de radio 1/4. La hija está estrictamente dentro de ambas; sus superficies no las cortan. Por ello, el canal circular de ND-03 no conecta automáticamente la hija: habilitar un canal de linaje es una hipótesis operacional adicional.

**Alternativas.** Reducir todas las relaciones a aristas homogéneas es un control nulo útil; pierde semántica de Trinity. Dar a cada tipo una puerta distinta por decreto no demuestra que la distinción sea útil.

**Validación y justificación.** Probar que cambiar solo linaje no cambia E1 cuando la política de linaje está inactiva; en la extensión, debe cambiar exactamente los controles declarados. Rechazar saltos entre mundos sin interfaz o creación de un Tier por R1. Este catálogo mantiene coherencia arquitectónica y evita complejidad antes de disponer de una hipótesis contrastable.

## ND-05. Base, registros y convenciones

**Contexto y fundamento.** El espacio de rutas es una suma de modos asociados a esferas, no un producto de un cúbit por esfera. No es el mismo modelo que los registros tensoriales del núcleo histórico de dos/tres cúbits [L1, L4].

**Solución P/M.** Para dimensión fija de moneda q y datos d_D:

\[
o_i=\sum_{j<i}K_j,\qquad b(i,k,c,d)=((o_i+k)q+c)d_D+d,
\quad D=q\,d_D\sum_iK_i.
\]

Ordenar IDs por un manifiesto explícito, no por coordenadas; índices internos desde cero, dato como índice más rápido, vectores columna. En E1, K=2,q=2,d_D=1: b=4i+2k+c y D=16. R identifica esfera/región; C distingue canales o espera; D es información cuántica opcional y vale dimensión uno inicialmente. El camino pasado no se almacena por defecto.

Usar complex128, ángulos en radianes, composición cronológica `U_(T-1)…U_0`, fase global irrelevante y fases relativas con referencia explícita. Un K_i heterogéneo cambia o_i, no obliga a rellenar cada esfera. Mantener q global suficiente: q≥máximo número de canales que comparten una celda, con canales vacíos convertidos en espera. Como opción eficiente posterior, usar suma directa de grados variables, que exige una revisión explícita del contrato tensorial R⊗C⊗D.

Si D no es potencia de dos, n=ceil(log₂D); insertar por una isometría V y usar U_ext=VUV†+(I−VV†). No mezclar relleno y subespacio válido. Los bits físicos y el orden de amplitudes de cada backend deben mapearse mediante una tabla, sin asumir que coinciden con esta convención.

**Alternativas.** Codificación por aristas dirigidas evita parte del relleno y se relaciona con paseos de dispersión [B1]. La codificación unaria aumenta cúbits pero puede facilitar localidad física; comparar compilación completa.

**Validación y justificación.** Enumerar toda la base, probar ambas inversiones de b, dimensiones, proyecciones y fuga hacia relleno ≤1e-10 en el ejemplo. Ejemplo b(1,1,0,0)=6 y b(2,1,0,0)=10. Rechazar amplitudes sin configuración o dimensiones inferidas ambiguamente. Es una representación compacta, auditable y compatible con K_i variables sin atribuir recursos físicos inexistentes.

## ND-06. Puertos y desplazamiento reversible

**Contexto y fundamento.** La relación geométrica puede ser parcial; una operación cerrada no puede ser una función muchos-a-uno. Los paseos sobre modos dirigidos ofrecen el antecedente apropiado [B1].

**Solución P/M.** Cada canal geométrico genera dos extremos distintos α=(i,k,c), β=(j,k′,c′). Asignar puertos ordenando claves estables de relación, testigo y extremo; emparejarlos mediante s(α)=β, s(β)=α. Reservar un puerto por candidato dentro de cada celda; completar los demás con s(v)=v. Esta espera es identidad local y no una nueva arista geométrica. Las parejas son disjuntas, luego S²=I y S†S=I.

Para E1 asignar c=0 a los contactos y c=1 a espera. Los únicos intercambios de índices son

\[
(0\;6),\qquad(4\;10),\qquad(8\;14),
\]

con otros diez estados fijos. La permutación completa, en orden 0…15, es `[6,1,2,3,10,5,0,7,14,9,4,11,12,13,8,15]`. No hay colisiones: estados que llegan a la misma esfera conservan región o puerto. El inverso es la misma tabla.

Algoritmo: enumerar extremos → contar capacidad por celda → rechazar si falta q o aumentarlo explícitamente → asignar parejas recíprocas → completar esperas → verificar que el conjunto imagen es toda la base → construir inverso. Coste O(M log M+D) al ordenar M canales, O(M+D) con entrada ya ordenada. La prueba de biyección es exacta sobre enteros, sin tolerancia flotante.

**Alternativas.** Reflexión puede intercambiar dos modos internos vacíos, siempre que ambos se reserven conjuntamente. Un canal genuinamente dirigido requiere estados adicionales o ciclos reversibles autorizados; no se inventa una relación inversa y se llama geométrica. Un canal disipativo exige un modelo abierto.

**Validación y justificación.** Comprobar totalidad, unicidad, inversión sobre cada índice y matriz completa; no basta evolucionar un único estado. Rechazar un par sin reciprocidad contractual o la asignación de dos candidatos al mismo puerto. Esta construcción resuelve reversibilidad con coste lineal de ejecución y la menor semántica adicional necesaria.

## ND-07. Operadores locales y monedas

**Contexto y fundamento.** Mezclar solo c dentro de una celda no permite necesariamente recombinar rutas que regresan a regiones diferentes. La agenda permite bloques mayores, pero hay que declararlos. Las monedas aprendibles tienen precedentes: su uso no demuestra novedad [B3].

**Solución P/M.** Separar dos familias: monedas `C_ik` en C⊗D y mezcladores direccionales `B_i` dentro de todos los modos de la esfera i. Definir C_t=⊕_i B_(i,t), o una secuencia declarada de ambas. Ningún bloque local mezcla esferas. Construir B_i como producto ordenado de fases y rotaciones de Givens de dos niveles, no como matriz densa libre:

\[
R_{ab}(\theta,\phi)|_{a,b}=
\begin{pmatrix}\cos(\theta/2)&-e^{-i\phi}\sin(\theta/2)\\
e^{i\phi}\sin(\theta/2)&\cos(\theta/2)\end{pmatrix},
\]

con identidad en el complemento. Es unitaria por columnas ortonormales. Restringir los pares mezclables mediante capacidades locales; conservar fases de bloques controlados, pues una fase global de un bloque es relativa frente a otros bloques. Datos inicialmente ausentes; si se añaden, usar puertas unitarias explícitas sobre C⊗D.

El ejemplo usa el bloque Hadamard H=(1/√2)[[1,1],[1,−1]] entre índices 4 y 6 de la esfera 1, identidad en los otros 14 modos. La fase P_A(φ) multiplica solo el índice 0 por e^(iφ). El JSON acompañante contiene la matriz completa real/imaginaria H_B; S y P quedan totalmente determinados por sus tablas y fórmula. Cada paso es U_t=S C_t.

**Alternativas.** Exponenciar un Hamiltoniano hermítico local permite más familias, con derivadas y costes de síntesis mayores. Monedas Grover/Fourier sirven como controles fijos. Introducir ruido, descarte o lectura requiere Kraus con ΣK†K=I; no se agrega renormalización ad hoc a una evolución declarada unitaria.

**Validación y justificación.** Comprobar todos los bloques y el operador compuesto con norma espectral ||U†U−I||₂≤1e-10 para matrices pequeñas, además de demostración constructiva. Rechazar mezcla entre esferas dentro de una operación etiquetada local o cambios de región ocultos. Givens ofrece parámetros interpretables y bajo coste; universalidad de bloques completos no es un requisito del primer prototipo.

## ND-08. Preparación, evolución y lectura

**Contexto y fundamento.** La dinámica de L1 no lee concentración para escoger un salto. La simulación sí puede inspeccionar el estado, pero esa inspección no debe convertirse en una capacidad física gratuita.

**Solución P/M.** Para el ensayo sin datos preparar |Ψ₀⟩=|b=4⟩ y ejecutar exactamente tres pasos:

\[
U_0=SH_B,\quad U_1=SP_A(\varphi),\quad U_2=SH_B;
\quad |\Psi_3\rangle=SH_BSP_A(\varphi)SH_B|4\rangle.
\]

Primero se divide en dos modos de la esfera central, se visitan los vecinos, se vuelve y se recombina localmente; el último S lleva los dos resultados a salidas diferentes. La cuarta esfera forma parte de la instancia y de la permutación, pero no se ocupa en esta preparación: no se presenta como prueba de utilización de los cuatro módulos.

Definir Π_D=|10⟩⟨10|, Π_E=|0⟩⟨0| y Π_other=I−Π_D−Π_E. Reportar todas las probabilidades, incluso other. Para clasificación general usar Π_1=Π_D y Π_0=I−Π_D: no hay postselección gratuita. Si se estudia salida condicionada al éxito, contabilizar explícitamente éxito y repeticiones.

Con entrada x, E(x) y cada dependencia de C_t se especifican en ND-12. T es fijo y la terminación ocurre al finalizar el calendario; no se decide mirando amplitudes durante el circuito. Tras cada paso, solo el simulador de referencia registra norma y marginales. P(k|i) es `null` con razón `zero_occupation` cuando P(i)=0; no devolver un vector uniforme ni ceros como distribución condicional.

**Alternativas.** Medición/realimentación produce un instrumento cuántico con ramas, probabilidades y controles clásicos registrados; requiere otro protocolo. Parada por hitting time también exige declarar qué se mide y cuándo.

**Validación y justificación.** Probar calendario vacío, entrada inválida, esfera desocupada, medidas completas y suma uno. Exacto: fórmulas del ND-09. Shots: conteos multinomiales de ejecuciones preparadas de nuevo; hardware: circuito compilado y ruido identificado. Es un protocolo cerrado, económico y reproducible; evita que un controlador clásico introduzca sin declarar la capacidad que luego se atribuye a QCD.

## ND-09. Interferencia e historia

**Contexto y fundamento.** Guardar cuál camino se recorrió puede eliminar las franjas marginales, aunque nadie lea ese registro. La complementariedad tiene respaldo teórico general [B4]; aquí la predicción concreta se deriva directamente del estado, sin suponer un dispositivo Trinity físico.

**Solución M/P.** Usar el circuito temporal anterior. Después del primer desplazamiento, el brazo derecho ocupa 10 y el izquierdo 0. Tras el retorno ocupan 4 y 6 de la misma esfera. H_B los recombina; por ello D/E son modos reales de la instancia, no vértices complementarios añadidos a mano. Sin marcador:

\[
a_D=(1+e^{i\varphi})/2,\quad a_E=(1-e^{i\varphi})/2,
\quad P_D=(1+\cos\varphi)/2.
\]

Para |Ψ⟩=(|R⟩|h_R⟩+e^(iφ)|L⟩|h_L⟩)/√2 y η=⟨h_R|h_L⟩, el vector marcador de D es (h_R+e^(iφ)h_L)/2. Su norma da

\[
P_D=\tfrac14(2+e^{i\varphi}\eta+e^{-i\varphi}\eta^*)
=\frac{1+\operatorname{Re}(e^{i\varphi}\eta)}2.
\]

**La fórmula de L1 es correcta con esa convención.** Conjugar η sin cambiar el orden del producto interno introduciría un error. Visibilidad |η| para brazos balanceados y marcadores puros; una fase compleja desplaza la franja. Tomar h_R=|0⟩ y h_L=η|0⟩+√(1−|η|²)|1⟩ realiza cualquier η de módulo ≤1 mediante una preparación controlada unitaria.

| η | P_D(0) | P_D(π/2) | P_D(π) |
|---|---:|---:|---:|
| 1 | 1 | 1/2 | 0 |
| 1/2 | 3/4 | 1/2 | 1/4 |
| 0 | 1/2 | 1/2 | 1/2 |
| i/2 | 1/2 | 1/4 | 1/2 |

**Alternativas.** Una expansión de rutas calculada offline no deja un marcador físico. Registrar rutas dentro del estado sí lo hace. Deshacer coherentemente el marcado antes de recombinar puede restaurar interferencia; borrar una etiqueta en la interfaz no puede. Un borrado condicionado requiere informar el coste y la condición.

**Validación y justificación.** Comparar densidad reducida mediante traza parcial con las fórmulas, incluyendo fases 0,π/2,π y una fase genérica. Error absoluto ≤1e-10 en el ejemplo. Rechazar un motor que sume amplitudes de puertos ortogonales sin mezclador unitario o que conserve franjas con marcadores ortogonales al marginalizar. Este ensayo comprueba el mecanismo cuántico conocido; no prueba H4 ni H5.

## ND-10. Operadores entre Tiers

**Contexto y fundamento.** El linaje R1 no equivale a profundidad de mundo. Tampoco puede comprimirse reversiblemente un mundo de muchos modos a un único modo externo y olvidar el resto. La exigencia es preservar dimensión o mantener grados de libertad auxiliares [L3].

**Solución P/H.** Primero H0: la jerarquía solo restringe el catálogo. Después una extensión Hτ: parámetros locales compartidos por tipo de relación y profundidad, más interfaces anfitrión–mundo explícitas. En cada paso aplicar una secuencia ordenada de subcapas: mezcladores internos → intercambio reversible de puertos de interfaz → desplazamientos intramundo. Escribir U_t=F_t…F_1. Cada F es unitario; el producto también, aunque los bloques superpuestos no conmuten. Solo bloques de soportes disjuntos pueden ejecutarse en paralelo sin otra prueba.

No sumar operadores de Tiers y llamar unitaria a la suma. Si se usa una suma de Hamiltonianos hermíticos, exponentiar el total o declarar fórmula de producto y error. Un estado compartido entre mundos forma parte del único estado global; no se copia en dos actores. Las herencias son funciones de números clásicos: θ_(i,t)=θ_(tipo,τ,t)+δ_(i,t), con δ=0 inicialmente y conteo de parámetros efectivos.

**Ejemplo mínimo de estructura.** A, de Tier 1, alberga un mundo Tier 2 obtenido por `embed_seed(A, margin_fraction=0.01)`; la escala usa extensión 4r, no 3r. Un puerto del anfitrión y otro de un miembro interior forman un intercambio; la dirección de interfaz puede derivarse del rayo desde el anfitrión hacia ese miembro, con retorno opuesto y tipo `host_interface`. Esta interfaz es hipótesis QCD, no intersección circular. Para evitar ambigüedad arquitectónica, usar la semilla interior completa en el primer ensayo de Tiers; una selección menor debe declararse como subinstancia. Una hija R1 aislada no satisface este ejemplo de dos niveles.

**Alternativas.** Coarse-graining con descarte es un canal CPTP, no evolución cerrada. Una isometría puede embeber el mundo anterior en uno ampliado, sin demostrar que la nueva dinámica preserve salidas.

**Validación y justificación.** Verificar contención, anfitrión único, Tiers, interfaces y operador global. Desactivar interfaces debe recuperar exactamente el sistema previo en su subespacio. Al añadir un Tier activo registrar ΔD, parámetros, operaciones y variación de observables; al eliminarlo, solo recuperar el estado si no hay población/entrelazamiento relevante o si se aplica un protocolo explícito. Comparar contra compartición aleatoria de parámetros con igual presupuesto. Solo continuar si la jerarquía aporta utilidad medible; esta formulación añade expresividad sin violar invariantes, pero aún no justifica su coste.

## ND-11. Contribución geométrica propia

**Contexto y fundamento.** Si coordenadas y radios desaparecen tras generar la tabla de puertos, un grafo tipado que conserve esa tabla y monedas ejecuta exactamente el mismo U. Mover las esferas sin alterar ningún dato operacional no puede cambiar las salidas: es una equivalencia matemática, no un experimento que deba descubrir una ventaja. L5 aconseja distinguir capacidad numérica de sobrecoste arquitectónico.

**Solución H.** Plantear dos hipótesis separadas. H_G: características geométricas normalizadas aportan un sesgo útil de parametrización con pocos parámetros. H_τ: compartir operadores según mundos/Tiers mejora generalización o coste a calidad fija frente a compartición alternativa. La interferencia por sí sola no es el mecanismo diferencial.

Para H_G, en parejas iguales usar la fracción de solapamiento ya existente en L4,

\[
g(t)=\frac{(4+t)(2-t)^2}{16},\qquad t=d/r,\quad0<t<2.
\]

Ejemplo t=1: g=5/16. Para una rotación local entre puertos e,f proponer un ángulo con parámetros compartidos `θ=α_tipo+β_tipo(g_e+g_f)/2+γ_tipo(u_e·u_f)`, y una fase entrenable separada. Es una **hipótesis de acoplamiento**, no una ley derivada de esferas. Relaciones de anfitrión usan rasgos propios documentados, sin aplicar la fórmula de solapamiento circular a contención.

Contrastar: (a) mismo grafo tipado y rasgos reales; (b) mismo grafo y rasgos geométricos permutados dentro de tipos/grados; (c) mismos recursos y rasgos constantes; (d) topologías alternativas con grado y tipos emparejados; (e) parámetros independientes y compartidos. La comparación (b)/(c) aísla rasgos; (d) cambia conectividad; ninguna debe confundirse con otra. Si el grafo fija rígidamente una geometría, no fingir que una perturbación euclídea que conserva todo existe: usar controles de rasgos como ablaciones funcionales, etiquetadas no geométricas.

**Validación.** Prerregistrar, por ejemplo, una reducción relativa de pérdida ≥5% con límite inferior del IC 95% emparejado por encima de 5%, coste de inferencia ≤1.10 y sin mayor presupuesto de búsqueda. Son umbrales P revisables antes de medir. Si el IC incluye ambos lados, resultado inconcluso; si su límite superior queda por debajo del efecto mínimo, descartar esa utilidad práctica para la familia ensayada. Equivalencia dentro de ±5% debilita la necesidad de la geometría. Un p>0.05 aislado no refuta H_G.

**Justificación y alternativas.** El mecanismo usa geometría donde realmente puede actuar: rasgos y restricciones de operadores. Si el grafo solo funciona igual, presentar el aporte como arquitectura de grafo, sin atribuir causalidad a esferas. Posibles efectos sobre robustez o localización quedan como nuevas hipótesis con sus propios controles; no se rescatan a posteriori como objetivo primario.

## ND-12. Información y parámetros aprendibles

**Contexto y fundamento.** La expresividad depende de la codificación y sus frecuencias accesibles; repetir puertas puede ampliarlas bajo condiciones específicas [B5]. Esto no garantiza aprendizaje ni justifica codificación arbitraria del estado desconocido.

**Solución P.** Entrada inicial x=(x_A,x_C), ángulos clásicos en [−π,π), sin preprocesamiento aprendido. Preparar siempre |4⟩ y sustituir el paso intermedio por fases P_0(x_A+θ), P_10(x_C). La probabilidad de D depende de φ=x_A−x_C+θ. La puerta depende de datos clásicos conocidos, nunca de amplitudes consultadas. Este primer modelo tiene un parámetro efectivo θ. Geometría, marcos, partición, puertos, medida y calendario permanecen fijos.

Para modelos posteriores registrar una lista explícita de cada aparición de parámetro, su generador, escala, sesgo, soporte y grupo de compartición. Usar ángulos libres con periodicidad del **operador completo** comprobada: una rotación controlada puede requerir 4π, aunque una probabilidad particular parezca 2π. Evitar envolver automáticamente a 2π un bloque cuya fase relativa cambie. Inicialización propuesta: sesgo entrenable cero más N(0,0.05²), semillas congeladas; registrar también inicializaciones dispersas para no confundir identidad con entrenabilidad general.

**Ejemplo.** Para x_A=x_C=0, θ=0 da P_D=1; θ=π da P_D=0; θ=π/2 da 1/2. Para entradas generales, regenerar el circuito únicamente a partir del archivo de entrada, parámetros y versión.

**Alternativas.** Codificar amplitudes requiere especificar normalización y preparación y puede costar O(D) en general; no se presume acceso QRAM gratuito. Reuploading se prueba después con igual número de características y presupuesto. Datos cuánticos desconocidos necesitan registros reales y canales válidos; el presente experimento es de datos clásicos.

**Validación y justificación.** Reconstrucción determinista, invariancia ante fase común en ambas ramas, unidades y rangos, y pruebas de perturbación aislada por parámetro. Rechazar cambios implícitos de grafo según x o una adaptación `argmax |a|²` dentro del circuito coherente. La codificación en fases permite entender exactamente qué capacidad se aprende y evita un coste de preparación innecesario.

## ND-13. Tarea y significado de utilidad

**Contexto y fundamento.** Concentrarse en una salida fija no resuelve una tarea. Para E4 conviene una tarea con dependencia entre dos módulos y solución conocida, que diagnostique aprendizaje sin pretender ventaja [L1].

**Solución P/M.** Muestrear x_A,x_C independientes uniformes en [−π,π). Definir

\[
y=\mathbf1\{\cos(x_A-x_C+\delta)\ge0\},\qquad \delta=0.7\pi.
\]

El generador conoce δ; los modelos reciben solo x y etiquetas de entrenamiento, no δ como característica ni inicialización. Ambas clases tienen probabilidad 1/2 y cada entrada aislada es independiente de y: la regla exige relación entre módulos. La solución θ=δ del interferómetro clasifica exactamente salvo la frontera de medida cero, pero aprenderla a partir de datos finitos sigue siendo el ensayo H3. Un optimizador analítico clásico es un comparador legítimo, no una fuga.

Para q=p_θ(1|x)=P_D usar pérdida de Brier L=mean(q−y)², métrica primaria de optimización. Con θ=δ, el Brier poblacional es (3/2−4/π)/4≈0.05669; la precisión umbralizada es uno casi seguramente. Un predictor constante 1/2 tiene Brier 0.25 y precisión esperada 0.5. Estos son valores analíticos, no resultados de entrenamiento. No exigir pérdida cero a una familia de probabilidades sinusoidales con etiquetas de umbral.

Congelar por dataset 1024 ejemplos de entrenamiento, 512 de validación y 4096 de prueba. Diez semillas de datos independientes y cinco inicializaciones por dataset en E4; publicar los 50 resultados, sin tratarlos como 50 datasets independientes. Para división de frontera usar y=1 en igualdad exacta; almacenar x,y y hashes para no depender solo del RNG.

**Alternativas.** Entropía cruzada con suavizado es secundaria; una tarea con etiquetas Bernoulli de probabilidad (1+cos φ)/2 tiene un límite Bayes diferente y exige otro protocolo. Usar tareas generadas por el propio QCD solo como prueba de realizabilidad; no como evidencia principal de H4. Para H4 añadir familias independientes —por ejemplo, señales multiescala sobre grafos y tareas no geométricas— y controles con el mismo acceso a rasgos.

**Validación y justificación.** H3 preliminar: límite inferior del IC 95% de mejora de Brier sobre 0.25 >0.10 y precisión media >0.90; reportar dispersión por dataset/inicialización. El IC y el promedio se definen antes de ejecutar; un fallo indica falta de aprendizaje bajo esa configuración, no imposibilidad universal. Fuga, reutilización de test en ajustes o etiquetas precargadas invalidan el ensayo. Esta tarea es barata y explicable; su sencillez es deliberada y no permite inferir especificidad Trinity.

## ND-14. Entrenamiento y gradientes

**Contexto y fundamento.** La regla de desplazamiento depende del espectro del generador [B6]. En QCD, una rotación local controlada por esfera puede tener espectro {−1/2,0,+1/2} en el espacio completo, aunque su bloque 2×2 use un Pauli. Aplicar automáticamente la regla de dos evaluaciones introduce derivadas erróneas.

**Solución P/M.** En el simulador pequeño usar derivadas exactas de los bloques y propagación adjunta; contrastar diferencias centrales con h=1e-4,1e-5,1e-6 y comprobar estabilidad, no solo un h. Para el modelo de un parámetro de ND-12, un proyector de fase tiene dos autovalores y admite desplazamientos de ±π/2 para expectativas, con el signo correspondiente a su convención e^(iθP). Derivar primero dq/dθ y después dL/dθ=mean[2(q−y)dq/dθ].

Para una aparición de e^(−iθA/2), A con espectro {−1,0,1}, las frecuencias de una expectativa son 0,1/2,1. Una regla exacta —derivada al igualar coeficientes seno— es

\[
f'(\theta)=\tfrac12[f(\theta+\pi/2)-f(\theta-\pi/2)]
+\frac{1-\sqrt2}{4}[f(\theta+\pi)-f(\theta-\pi)].
\]

Aplica por aparición, con las demás fijas; un parámetro compartido suma las contribuciones y sus escalas por regla de cadena. No aplicarla sin revisar el espectro ni a la pérdida completa. Otra opción es descomponer en puertas Pauli nativas y derivar cada una. El verificador acompañante incluye un caso de espectro de tres niveles donde la regla ingenua falla y la de cuatro evaluaciones coincide con derivada analítica y diferencias finitas.

Protocolo inicial: Adam, tasa 0.03, β₁=0.9, β₂=0.999, estabilizador 1e-8, máximo 500 actualizaciones de lote completo; seleccionar el checkpoint de menor Brier de validación. Fijar cinco inicializaciones; no descartar ejecuciones malas. Un barrido opcional {0.01,0.03,0.1} usa idéntico presupuesto de validación para todos los modelos. Para una variable incluir búsqueda exhaustiva 1D como control de optimización.

**Alternativas y riesgos.** L-BFGS es apropiado con expectativas exactas y gradientes suaves. SPSA reduce evaluaciones por iteración con ruido, sin garantizar menor coste total. Si se usa logaritmo, definir q_ε=(1−2ε)q+ε, ε fijado (p.ej. 1e-6), y derivar ese objetivo; no sustituirlo por recorte duro sin registrar el gradiente. La teoría de barren plateaus depende de hipótesis sobre ansatz, profundidad y observables [B7]; localidad geométrica no implica localidad en bits de codificación compacta ni garantiza ausencia de mesetas.

**Validación y justificación.** En casos pequeños exigir error de gradiente ≤1e-6·max(1,|g|), con controles de parámetros compartidos y espectros completos. Registrar normas y varianzas sobre semillas/tamaños; gradiente cero por simetría o parametrización redundante no demuestra meseta asintótica. Fallos numéricos se conservan. Esta estrategia prioriza corrección y diagnóstico sobre una optimización sofisticada prematura.

## ND-15. Interfaces y conformidad

**Contexto y fundamento.** El proyecto ya separa álgebra, geometría y registro reproducible [L4]. Reutilizar esa separación es coherente; reutilizar sus tipos de registro cuántico sin adaptarlos no lo sería.

**Solución P.** Añadir en una implementación futura un espacio de nombres QCD, conservando el núcleo histórico. Interfaces puras: `GeometrySnapshot → RelationCatalog → ReferenceCatalog → PortPermutation → OperatorSchedule → EvolutionResult → Observables`; entrenamiento recibe configuración inmutable más θ y devuelve nuevas versiones. El motor clásico puede planificar corridas y transportar archivos clásicos, pero sus buzones no representan intercambio de estados cuánticos.

Esquemas separados con `schema_version`, `semantics_version`, IDs y hashes de insumos. Complejos como pares `[real, imag]`; matrices con `shape`, orden y lista de filas; índices enteros, unidades y tolerancias explícitos. Prohibir NaN/Inf y dimensiones incompatibles. Datos inválidos producen error tipado sin reparar: `GeometryUnresolved`, `InsufficientPorts`, `NonBijectiveShift`, `NonUnitaryOperator`, `InvalidMeasurement`, etc. Distinguir fallo científico de excepción de infraestructura.

El oráculo pequeño construye matrices densas de forma independiente y ejecuta productos explícitos; el motor eficiente usa intercambios y Givens sobre el vector. Ambos reciben el mismo archivo, pero no comparten la función cuya corrección se contrasta. Tests metamórficos de reetiquetado, rotación rígida con marcos, escala común, inversión temporal y fase global complementan las referencias analíticas. Un cambio pasivo de marcos con partición transportada es cambio de representación; girar una partición anisótropa respecto de la geometría cambia el experimento.

**Ejemplo.** `example.json` acompaña la propuesta con 16 estados, tabla y H_B. No sustituye todos los esquemas solicitados por la agenda ni se etiqueta como contrato aprobado de producción.

**Alternativas.** Un formato de circuitos puede ser backend secundario; no debe convertirse en fuente única que oculte relaciones geométricas. La serialización binaria puede añadirse conservando una representación canónica auditable.

**Validación y justificación.** Comparar el operador completo y varias preparaciones, probabilidades ≤1e-10 de discrepancia absoluta en E1; verificar que los hashes detectan cambios y que la versión incompatible se rechaza. Las pruebas deben incluir corrupciones deliberadas. Esta arquitectura permite optimizar después sin cambiar silenciosamente la física propuesta.

## ND-16. Observabilidad e interpretación

**Contexto y fundamento.** Ocupación, concentración condicional y fase responden a preguntas diferentes. Una esfera geométrica tampoco describe automáticamente la esfera de Bloch de un cúbit [L1].

**Solución P.** Exportar por paso P(i), P(i,k), P(k|i), ocupación de puertos y, únicamente en simulación de estado conocida, amplitudes complejas. Cada valor lleva origen: `exact_statevector`, `sampled_simulator` o `hardware_counts`. La vista geométrica usa coordenadas reales y enlaces tipados, con filtros por mundo/Tier sin cambiar el estado representado. Grosor de celda por masa conjunta y escala separada para condicional; evitar que una esfera con ocupación minúscula parezca dominar por concentración local cercana a uno.

Fases relativas se representan entre modos definidos, con referencia y amplitud mínima visible; fase de amplitud cero es indefinida. Para estados mixtos usar coherencias ρ_ab, no inventar un vector de fase local. Una fase relativa a una referencia de amplitud despreciable se marca como numéricamente inestable. Curvas de transición muestran soporte permitido o contribuciones calculadas, con rótulo; no trayectorias medidas de una ejecución coherente.

**Ejemplo.** P(i)=0.01 y P(k|i)=0.9 significan masa conjunta 0.009. Si P(i)=0, mostrar `no definida`. Con shots y cero conteos en una esfera, la distribución condicional es no estimable en esa muestra; no afirmar que la probabilidad física sea cero. Intervalos deben usar el número de conteos realmente condicionado, junto a su incertidumbre de ocupación.

**Alternativas.** Un panel de Bloch solo se permite para una reducción 2×2 identificada y explica su relación con la codificación. Las vistas de caminos anotados pueden ofrecerse como expansión del cálculo o protocolo medido separado.

**Validación y justificación.** Reconstruir una figura desde JSON versionado, comprobar sumas y leyendas, reproducir la tabla ND-09 y un estado mixto con coherencia perdida. No se necesita un prototipo visual para demostrar todavía H1; sí se requiere antes de interpretar resultados. El esquema evita atribuir a hardware la inspección completa y gratuita del simulador.

## ND-17. Coste y hardware

**Contexto y fundamento.** Cuatro cúbits pueden indexar 16 amplitudes, pero no sintetizan automáticamente una permutación ni una preparación. La síntesis general y la inicialización de registros son problemas separados [B8].

**Solución P/M.** Para D=q d_D ΣK_i, vector complex128: 16D bytes por copia; densidad: 16D²; matriz densa: 16D² y aplicación O(D²) por paso. Si se usan bloques locales de dimensión m_i=K_i q d_D, la aplicación densa por bloques cuesta O(Σm_i²); la permutación O(D). Una lista de L rotaciones de dos niveles más desplazamiento cuesta O(L+D), con memoria O(D+L+M) y buffers declarados. Formación densa y pruebas de norma espectral tienen costes superiores y se reservan al oráculo.

En E1 el vector crudo ocupa 256 bytes y cada matriz 4096 bytes: el proceso Python y los registros cuestan mucho más. El crecimiento del vector es exponencial en n=ceil(log₂D), pero no necesariamente exponencial en el número de esferas de este **modelo de un caminante**: para K,q,d_D acotados es lineal en N. Añadir un registro multipartito por esfera cambiaría esa conclusión y constituye otro modelo.

Coste de entrenamiento: ejemplos × pasos × evaluaciones por actualización × iteraciones × inicios × búsqueda, más validación y preparación. Con desplazamientos, contar apariciones de puertas, no solo parámetros compartidos; un gradiente exacto puede requerir 2 o 4 circuitos por aparición según ND-14. Registrar el ahorro del adjunto en simulación y su memoria por checkpoints; no atribuirlo al hardware.

Para una probabilidad binaria estimada por shots independientes, una cota conservadora es

\[
m\ge\frac{\log(2/\alpha)}{2\epsilon^2}
\]

para error absoluto ε y fallo ≤α, mediante la cota de Hoeffding. A ε=0.01, α=0.05 corresponden 18445 shots redondeando hacia arriba. Es una derivación de concentración para Bernoulli, no estimación de ruido real. Para muchas celdas/consultas ajustar el riesgo simultáneo; una ejecución aporta un resultado categórico, no todas las amplitudes.

**Alternativas y puerta de hardware.** Compilar S y monedas en codificación compacta, unaria o mixta; medir cúbits lógicos/auxiliares, puertas 1/2 cúbits, profundidad, SWAP, preparación, shots y calibración. Una tabla reversible arbitraria no implica circuito polilogarítmico. Hardware solo tras E1–E5 y una razón medida para asumir sus costes, o como ensayo físico expresamente delimitado sin prometer ventaja. Comparar a calidad fija y presupuesto fijo por separado, conservando tiempo de pared y coste completo.

**Validación y justificación.** Perfiles con calentamiento separado, procesos y plataforma fijados, varios tamaños y costes totales, sin inferir ley asintótica con tres o cuatro puntos. Probar circuito compilado contra oráculo en el subespacio válido. Rechazar presupuestos que omitan carga de datos, búsqueda, medición o compilación amortizada. El modelo disperso hace viable la investigación clásica y revela si existe algún motivo para hardware.

## ND-18. Banco experimental y falsación

**Contexto y fundamento.** Las H1–H5 de QCD no son las H1–H5 de los protocolos históricos: deben llevar prefijo `QCD-H`. La aceptación de un protocolo tampoco equivale a ganar una comparación [L1, L5].

**Solución P.** Prerregistrar un banco con capas separadas y controles concretos:

| Control | Construcción y pregunta |
|---|---|
| Paseo clásico/decoherente | En la misma base de puertos, p_(t+1)=|U_t|²p_t; |U_t|² es estocástica por unitariedad. Equivale a desfasar completamente cada paso, no a emular amplitudes. |
| Modelo real | Restringir monedas a entradas reales; puede conservar interferencia de signos. No llamarlo modelo sin interferencia. |
| Fases fijas | Congelar fases manteniendo mezcladores; si es posible reparametrizar el mismo efecto en otras puertas, declararlo. |
| Emulador clásico complejo exacto | Misma U y medida: igualdad de predicciones obligatoria; comparar ejecución/coste, no esperar distinta precisión. |
| Modelo complejo clásico libre | Misma conectividad, parámetros y datos; relajar unitariedad con normalización final declarada. Mide coste/valor de la restricción. |
| Baselines predictivos | Constante, regresión logística sobre entradas y sobre rasgos Fourier sin/cos, MLP pequeña. En la tarea de ND-13, rasgos de diferencia dan un control clásico especialmente fuerte. |
| Ablaciones de Trinity | Mismo grafo sin rasgos, rasgos permutados, compartición aleatoria, topología alternativa y jerarquía apagada, según ND-11. |

Si una familia topológica no admite conservar simultáneamente grado, tipos, espectro y distancias, declarar qué se conserva y qué cambia. No construir un control que sea isomorfo al original y afirmar que se cambió su capacidad; bajo reetiquetado completo las predicciones deben coincidir. Añadir también un baseline estructurado eficiente, como redes tensoriales, solo cuando la estructura y tamaño hagan pertinente su capacidad [B9].

Métrica primaria: Brier de prueba. Secundarias: precisión, log-loss bajo suavizado fijo, tiempo, memoria, evaluaciones, gradientes, operaciones y fallos. Validación selecciona hiperparámetros y checkpoint. El test permanece congelado; si se consulta para reformular, pasa a ser desarrollo y se necesita un test nuevo. Compartir datasets y presupuestos, aleatorizar orden de ejecución y emparejar comparaciones; las repeticiones de timing no sustituyen datasets/semillas independientes.

**Potencia e incertidumbre.** E4 usa las 10×5 corridas de ND-13 como estudio inicial. Para H4, estimar varianza con piloto separado y calcular tamaño de muestra para efecto mínimo; una aproximación para diferencias independientes es n≈[(z_0.975+z_0.8)σ_d/Δ]². Verificar después supuestos o usar simulación de potencia. Agregar por dataset/instancia independiente y bootstrap por grupos; publicar también cada inicialización. Para varias hipótesis confirmatorias usar Holm u otra corrección predeclarada. No fijar cinco semillas como garantía universal.

**Criterios de decisión.**

| Hipótesis | Aceptación acotada | Refutación/revisión |
|---|---|---|
| QCD-H1: realizabilidad | Contratos y operador completo conformes | Unitariedad, identidad o enlace falso impiden avanzar. |
| QCD-H2: interferencia | Tabla ND-09 y marcadores dentro de tolerancia | Diferencias persistentes con el oráculo indican fallo de modelo/implementación, no física nueva. |
| QCD-H3: aprendizaje | Umbrales ND-13 y gradientes correctos | Fracaso repetido bajo presupuesto exige revisar parametrización/optimización; no excluye toda tarea. |
| QCD-H4: aporte Trinity | Efecto práctico ND-11 con controles y coste | Equivalencia o efecto menor al mínimo descarta la utilidad ensayada; baja potencia es inconclusión. |
| QCD-H5: beneficio cuántico | Mejor frontera calidad/coste en una realización y escala identificadas | Simulador igual al emulador no demuestra ventaja; costes desfavorables apoyan conservar el modelo clásico. |

**Justificación.** Publicar negativos, no convergencias y exclusiones técnicas con motivo independiente de la métrica. Continuar tras H1–H3 si hay una pregunta H4 viable; reformular si el supuesto mecanismo es inoperante; conservar clásico si aporta igual calidad a menor coste. No cambiar retrospectivamente la tarea principal para salvar el resultado.

## ND-19. Refinamiento y límite continuo

**Contexto y fundamento.** Aumentar K cambia dimensión y canales; no demuestra aproximación de una dinámica sobre L²(S²). El esquema ND-03 de testigos aislados requiere especial cuidado: mantener solo esos testigos al refinar no produce por sí mismo un acoplamiento continuo de superficie.

**Solución P/M.** Estudiar primero compatibilidad de representaciones. Para particiones anidadas, con áreas A_k y A_k′, definir la isometría de amplitudes constantes por celda:

\[
J|k\rangle=\sum_{k'\subset k}\sqrt{A_{k'}/A_k}\,|k'\rangle,
\qquad J^\dagger J=I.
\]

Con cuatro hijas igual-área cada coeficiente vale 1/2. Las masas gruesas se comparan sumando probabilidades de hijas; la recuperación de amplitudes mediante J† solo preserva norma en la imagen de J. Proyectar y renormalizar un estado fino genérico elimina información, por lo que no se presenta como cambio unitario de resolución. Mantener puertos etiquetados de manera compatible o definir también su isometría.

Para evolución de T pasos exigir, en la clase de estados y tiempo declarados, defectos ||U_(ℓ+1)J−JU_ℓ||, fuga fuera de Im J y discrepancia de observables comunes. Usar variación total 1/2 Σ|P_gruesa−P_fina_agregada|, con aceptación inicial ≤1e-3 para tres refinamientos y tolerancia científica elegida antes de medir. Eso acredita estabilidad numérica a esas escalas, no convergencia continua universal.

Existe la extensión exactamente compatible U_f=JU_cJ†+e^(iχ)(I−JJ†), que es unitaria. Es un control algebraico útil, pero puede ser no local y solo reproduce una dinámica gruesa; no demuestra mayor resolución física. La variante continua necesitaría operadores sobre L², dominios, medida, escalado temporal y convergencia fuerte de las aproximaciones para estados de energía/resolución controlada. Si se usa Hamiltoniano, probar autoadjunción y convergencia del propagador pertinente; no basta dibujar una esfera más suave.

**Alternativas.** Reentrenar cada malla mide una familia de modelos, no convergencia del mismo operador. Transferir ángulos mediante reglas por área o rasgos es otra hipótesis, que debe compararse con reentrenamiento completo a presupuesto igual. La adaptación multirresolución puede mejorar coste sin necesitar un límite continuo.

**Validación y justificación.** Pruebas J†J, masas agregadas y fuga; rechazo de conclusiones de convergencia si defectos no decrecen o los observables cambian fuera de tolerancia. Posponer esta investigación hasta que la familia discreta tenga utilidad; preserva rigor y evita dedicar recursos a un límite que quizá no sea necesario para la tarea.

## Consistencia global, dependencias y decisiones que cambian

Las propuestas son algebraicamente compatibles si se mantienen tres contratos: espacio global fijo por ejecución, puertos completos reversibles y operaciones locales unitarias con medida explícita. La cadena de cuatro esferas, partición hemisférica, tabla ND-06 y mezclador direccional ND-07 satisfacen conjuntamente esos contratos. La medición residual impide esconder fallos como postselección. El ensayo inicial no utiliza recursión: H4 requiere una familia adicional con mundos y controles.

### Tensiones resueltas o pendientes

| Tensión | Resolución propuesta | Consecuencia |
|---|---|---|
| Fuente visual: 259 únicas y envolvente 3r | Aplicar errata: 259 identidades, 229 bolas; extensión de bolas 4r | No fusionar ni incrustar mal la semilla. |
| Geometría como mecanismo frente a mero grafo | Declarar si solo cambia puertos o también parámetros/rasgos | Si U coincide, predicciones coinciden exactamente. |
| K=2 frente a precisión direccional | Dos hemisferios como modos gruesos; error angular explícito | E1 no acredita resolución angular fina. |
| Intersección circular frente a hija interior | Canales tipados distintos | Sin canal de linaje, R1 puede quedar dinámicamente desconectada. |
| Moneda por celda frente a recombinación | Autorizar bloque mayor dentro de la misma esfera | Registrar ampliación de semántica, no ocultarla. |
| Hija regional frente a Tier nuevo | Genealogía y contexto separados | R1 no prueba composición entre Tiers. |
| Actores clásicos frente a estado cuántico | Actores coordinan archivos y corridas; evolución vive en motor QCD | No importar copia/broadcast de estados desconocidos. |
| Árbol creciente frente a dimensión fija | Construir snapshot antes de preparar; crecimiento entre ejecuciones | Crecimiento coherente necesita registro ampliado y protocolo nuevo. |
| Dos desplazamientos frente a control por esfera | Revisar espectro completo y contribuciones compartidas | Evitar gradientes falsos que aparenten mala entrenabilidad. |
| Simulabilidad frente a H5 | Emulador exacto como control obligatorio | Ventaja de precisión frente a ese emulador es imposible bajo el mismo cálculo. |
| Norma de un estado frente a unitariedad | Demostración estructural más verificación completa pequeña | No basta que una trayectoria conserve norma. |
| Evidencia previa frente a QCD | Reutilizar infraestructura; mantener hipótesis con prefijo QCD | No trasladar aceptación clásica a ventaja cuántica. |

### Orden de implementación recomendado

| Orden / puerta | Trabajo | Dependencias y evidencia para avanzar |
|---|---|---|
| 0. Marco científico y procedencia | ND-11 preliminar, ND-13 preliminar, esqueletos ND-15/17/18 | Definir antes qué utilidad se busca y cómo puede fallar. Versionar fuentes; no esperar a terminar motor. |
| 1. Geometría efectiva | ND-01 → ND-02 → ND-03 → ND-04 | Auditoría de IDs, todas las relaciones, marcos y testigos; ratificar política de subinstancias. |
| 2. Oráculo finito | ND-05 → ND-06 → ND-07 → ND-08 → ND-09, con ND-15/16 | Matrices completas y protocolo de 16 amplitudes, tabla de interferencia y casos negativos. |
| 3. Aprendizaje de diagnóstico | ND-12 → ND-13 definitivo → ND-14 | Datos congelados, derivadas correctas, baselines analíticos/Fourier y generalización. |
| 4. Coste y causalidad | ND-17 + ND-18, contrastar ND-11 | Igual acceso a datos y presupuesto; equivalencias y ablaciones; separar precisión y costes. |
| 5. Recursividad operacional | ND-10 y nuevas instancias con mundos reales | Solo si hay hipótesis de mecanismo y recursos; repetir H4 con compartición alternativa. |
| 6. Escalamiento | ND-19 y, si se justifica, compilación/hardware | Utilidad previa, perfiles y defectos de refinamiento; ninguna promesa de límite continuo. |

ND-15 y ND-17 deben empezar antes de lo que sugiere la dependencia estricta de la agenda: pueden fijar esquemas, presupuestos y errores sin esperar todos los operadores. ND-11 se define antes del banco, pero se evalúa después de ND-18; es una dependencia de diseño frente a evidencia, no un ciclo lógico. La tarea preliminar puede orientar arquitectura, pero sus datos de prueba no se usan para escogerla retrospectivamente.

### Cuestiones que este informe no da por cerradas

1. Ratificación de qué combinación de fuentes y erratas es normativa para QCD y si una subinstancia inducida es aceptable como E1 fiel. La propuesta es concreta; su aprobación corresponde al proyecto.
2. Elección de semántica para canales de progenitura y anfitrión. Sin ella no hay dinámica entre Tiers ni uso computacional de R1.
3. Familia de tareas independiente que haga plausible H_G/H_τ y tamaño de efecto suficiente para compensar coste. La tarea sinusoidal solo diagnostica E4.
4. Potencia estadística y presupuesto de búsqueda de H4/H5, a estimar con piloto separado. Los umbrales aquí son candidaturas prerregistrables.
5. Síntesis eficiente sobre hardware concreto y comportamiento con ruido: sin compilación y medidas no puede juzgarse viabilidad física útil.
6. Familia continua de acoplamientos de superficie: los testigos discretos no la definen.

El estado recomendado de cada ND sigue siendo **PROPUESTA**; ND-01/05–09 y parte de ND-14/19 incluyen ejemplos comprobables, pero no contratos de producción aprobados. Ninguna H de utilidad queda VALIDADA por el paquete algebraico acompañante.

## Bibliografía primaria y relación con las propuestas

Las afirmaciones específicas de Trinity se sostienen en L0–L5 o se identifican como propuestas. Las referencias siguientes fundamentan mecanismos conocidos, sin transferir sus resultados empíricos a Trinity. Consulta web: 9 de noviembre de 2026 según la fecha de trabajo del usuario.

- **B1.** Hillery, M., Bergou, J. y Feldman, E. (2003). *Quantum walks based on an interferometric analogy*. Physical Review A 68, 032314. [Artículo primario](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.68.032314). Antecedente de paseos con dispersión local; ND-05–07. No prueba ventajas de esta geometría.
- **B2.** HEALPix Collaboration. *Geometric and Algebraic Properties of HEALPix*. [Documentación oficial](https://healpix.sourceforge.io/doc/html/intro_Geometric_Algebraic_Propert.htm). Igual área y estructura jerárquica, alternativa de ND-02/19. [Conversión de índices y coordenadas](https://healpix.sourceforge.io/doc/html/sub_pix2xxx_ang2xxx_vec2xxx_nes.htm). No demuestra convergencia de operadores QCD.
- **B3.** Dernbach, S., Mohseni-Kabir, A., Pal, S., Gepner, M. y Towsley, D. (2019). *Quantum walk neural networks with feature dependent coins*. Applied Network Science 4, 76. [Artículo primario](https://link.springer.com/article/10.1007/s41109-019-0188-2). Antecedente de monedas dependientes de características y aprendizaje en grafos; ND-07/11. Sus resultados corresponden a sus modelos y tareas.
- **B4.** Englert, B.-G. (1996). *Fringe Visibility and Which-Way Information: An Inequality*. Physical Review Letters 77, 2154. [Artículo primario](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.77.2154). Relación general entre visibilidad e información de camino; ND-09. La tabla concreta de este documento se deriva y verifica independientemente.
- **B5.** Schuld, M., Sweke, R. y Meyer, J. J. (2021). *The effect of data encoding on the expressive power of variational quantum machine learning models*. Physical Review A 103, 032430. [Preprint primario y ficha de publicación](https://arxiv.org/abs/2008.08605). Relación de codificación con frecuencias; ND-12/13. No garantiza entrenamiento ni ventaja.
- **B6.** Schuld, M., Bergholm, V., Gogolin, C., Izaac, J. y Killoran, N. (2019). *Evaluating analytic gradients on quantum hardware*. Physical Review A 99, 032331. [Preprint primario](https://arxiv.org/abs/1811.11184). Base para desplazamientos de parámetros; ND-14. La regla de cuatro evaluaciones usada aquí se demuestra por sus frecuencias y se comprueba en el paquete.
- **B7.** Cerezo, M., Sone, A., Volkoff, T., Cincio, L. y Coles, P. J. (2021). *Cost function dependent barren plateaus in shallow parametrized quantum circuits*. Nature Communications 12, 1791. [Artículo primario](https://doi.org/10.1038/s41467-021-21728-w). Riesgos de entrenabilidad bajo supuestos concretos; ND-14. No extrapolar sus garantías a bloques locales en geometría codificada compactamente. Como contexto adicional, [Larocca et al., revisión de 2025](https://www.nature.com/articles/s42254-025-00813-9), sin usarla como prueba primaria de una garantía para QCD.
- **B8.** Shende, V. V., Bullock, S. S. y Markov, I. L. (2006). *Synthesis of Quantum-Logic Circuits*. IEEE Transactions on Computer-Aided Design 25, 1000–1010. [Manuscrito primario](https://arxiv.org/abs/quant-ph/0406176). Coste de síntesis general y preparación; ND-17. Sus cotas generales no sustituyen compilar la estructura particular de QCD.
- **B9.** Stoudenmire, E. M. y Schwab, D. J. (2016). *Supervised Learning with Quantum-Inspired Tensor Networks*. [Trabajo primario](https://arxiv.org/abs/1605.05775). Antecedente de control clásico estructurado; ND-18. No se presume que comprima eficientemente cualquier estado de este modelo.

## Reproducción de los ejemplos de esta propuesta

Desde la raíz del repositorio:

```powershell
.venv\Scripts\python.exe artifacts/qcd_agenda_review_v0_1/verify_proposal.py
```

Inspeccionar [report.json](../artifacts/qcd_agenda_review_v0_1/report.json), [example.json](../artifacts/qcd_agenda_review_v0_1/example.json), [provenance.json](../artifacts/qcd_agenda_review_v0_1/provenance.json) y [código del verificador](../artifacts/qcd_agenda_review_v0_1/verify_proposal.py). Los hashes identifican este documento y las fuentes contrastadas, además de la agenda externa cuando está disponible. El script actualiza únicamente sus archivos JSON hermanos: se trata de un paquete de revisión regenerable, no una corrida canónica inmutable del proyecto. Para conservar una ejecución histórica, copiar el paquete completo a una carpeta nueva antes de regenerarlo.

Las pruebas algebraicas son específicas del ejemplo. La conformidad general de un futuro motor, los esquemas solicitados por la agenda, los ensayos E3–E6 y la aprobación de estas decisiones siguen siendo trabajo posterior.

### Verificación realizada en esta revisión

- Verificador independiente: **67 comprobaciones aprobadas**; discrepancia numérica máxima entre las magnitudes comprobadas **8.99e-12**. Cada prueba conserva su tolerancia propia en el informe; las diferencias finitas usan 1e-8 y las identidades algebraicas pequeñas 1e-10.
- Regresión focalizada de infraestructura existente: **94 pruebas aprobadas** mediante `python -m pytest tests/test_geometry.py tests/test_recursion.py tests/test_quantum.py -q`. No es la suite completa ni una validación de QCD.
- Ruff y formato del verificador acompañante comprobados. No se modificaron los motores de producción ni se ejecutaron E4–E6.
