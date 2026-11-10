# Trinity-QCD: reformulación por referencias operacionales, relevancia y coordinación

**Informe de investigación v0.2 · 9 de noviembre de 2026 · Estado: PROPUESTA.** Esta es una revisión del informe de respuestas ND-01–ND-19, no una nueva edición aprobada de la formalización QCD v0.2.0. Incorpora las aclaraciones conceptuales entregadas por el usuario y conserva el informe anterior como antecedente, sin sobrescribirlo.

## 1. Dictamen y corrección de enfoque

La interpretación ampliada es matemáticamente viable, pero necesita una separación más cuidadosa entre **relevancia**, **referencia**, **participación de operaciones**, **coordinación regional** y **lectura de resultados**. El paseo cuántico fue una elección de modelo añadida en el informe anterior. Su reversibilidad y su interferómetro son correctos como ejemplos particulares, pero no demuestran que represente el mecanismo pretendido por Trinity. Se retira su condición de núcleo recomendado por defecto.

La alternativa mejor fundamentada es una **arquitectura híbrida de referencias tipadas**: la geometría y las hijas regionales organizan y autorizan cooperación; un campo explícito informa la relevancia; un catálogo asocia referencias con operaciones conocidas; varios mecanismos de participación —clásico, probabilístico, coherente o hamiltoniano— se comparan bajo el mismo contrato de tarea. Como primera realización cuántica se propone estudiar **control coherente de operaciones con lectura conjunta de control y datos**. La combinación lineal heraldada y la amplificación se investigan como variantes con requisitos adicionales, no como capacidades gratuitas.

La mediación clásica de las hijas, dentro de este sistema híbrido, es el punto inicial más conservador: preserva su función documentada y aprovecha infraestructura existente sin añadir un registro cuántico por entidad. Su necesidad funcional y su coste se someten a ablación frente a un coordinador plano equivalente. La mediación cuántica se justifica solo si aporta un servicio conjunto específico que pueda comprobarse y que compense su implementación.

**Dos correcciones adicionales al informe anterior son esenciales.** Primero, las hijas ya tenían una finalidad computacional en la especificación de comportamiento; no debían tratarse como meros metadatos geométricos hasta añadir un canal de transporte. Segundo, usar operaciones referenciadas directamente no autoriza a eludir la mediación regional ordinaria que establece esa especificación. La referencia puede nombrar una operación remota mientras H organiza su participación. La dirección de referencia y la ruta física del dato son objetos diferentes.

### Estado de las afirmaciones

- **O — Original/documentado:** intención conceptual aclarada y reglas existentes de Trinity. No implica implementación cuántica validada.
- **M — Matemático conocido o derivado:** consecuencia demostrable de los estados, operadores y supuestos escritos.
- **P — Propuesta:** elección de contrato o implementación candidata, aún no aprobada.
- **H — Hipótesis:** afirmación de utilidad, eficiencia, aprendibilidad o aporte arquitectónico que necesita experimentos.

Los ejemplos numéricos acompañantes comprueban identidades finitas. No validan ventaja cuántica ni utilidad general. La búsqueda bibliográfica fue dirigida a los mecanismos relevantes; no es una revisión sistemática ni una prueba de originalidad.

## 2. Base documental y evidencia que se conserva

| Clave | Fuente contrastada | Alcance |
|---|---|---|
| D0 | Aclaraciones del usuario: `Texto pegado.txt`, adjunto de este chat | Orientación solicitada y criterios de esta reformulación; conceptos en desarrollo, no especificación matemática aprobada. |
| D1 | [Agenda ND-01–ND-19](C:/Users/unesp/Downloads/Trinity_QCD_Agenda_Necesidades_Definitorias.md) y [formalización QCD v0.2.0](../references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md) | Preguntas abiertas, propuesta anterior de paseo y sus límites. Las restricciones específicas de ese paseo se revisan donde contradicen D0. |
| D2 | [Comportamiento v0.1, §§4–8](../references/Trinity_Comportamiento_v0_1.md), [protocolo de arquitectura](Trinity_Protocolo_Arquitectura_v0_1.md) | Identidad y estado de H; cooperación intramundo; genealogía distinta de comunicación activa; responsabilidad entre mundos. |
| D3 | [Semilla geométrica](../references/Esferas_Cartesianas_v2_0.md), [errata operativa](Trinity_Plan_Resolucion_Discrepancias_v0_1.md), [R1](Trinity_Protocolo_Recursividad_R1_v0_1.md) | 259 instancias y 229 bolas, extensión completa 4r, contención y construcción candidata de hijas para parejas iguales. |
| D4 | [Propuesta CRC](../references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md), [perfil SID+CRC](Trinity_SID_CRC_v0_2.md), [RelevanceField](../src/trinity/crc/field.py) | Distinción relevancia/elegibilidad/prioridad; conservación de masa por responsabilidades; actualizaciones clásicas versionadas. CRC no es una realización cuántica. |
| D5 | [Informe anterior de respuestas](Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md), [sus ejemplos](../artifacts/qcd_agenda_review_v0_1/report.json) | Biyección y paseo de 16 amplitudes como casos particulares; no prueban fidelidad conceptual de todo QCD. |
| D6 | [Resultados regionales v0.5–v0.6](Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md) | Coordinación y autonomía numérica documentadas; el control equivalente sigue siendo más barato en los casos allí medidos. No se reejecutó esa auditoría completa ni se extrapola a QCD. |

El grafo de código permitió localizar `RelevanceField.update`; se contrastó su implementación: conserva masa mediante asignaciones normalizadas, versiones y secuencias. Eso respalda reutilizar contratos clásicos de observación y actualización, no atribuirles amplitudes o aprendizaje ya implementados. No se modifican esos motores en esta revisión.

## 3. Núcleo formal candidato, independiente del mecanismo elegido

### 3.1 Cuatro objetos distintos para las «nubes»

Para una esfera i, región Ω_ik y contexto clásico autorizado z:

\[
R_i(u;z,\theta)\ge0,\qquad m_{ik}=\int_{\Omega_{ik}}R_i(u)\,d\Omega.
\]

R es una relevancia estimada y m una masa de relevancia, sin ley de Born ni normalización obligatoria a uno. En una implementación discreta pueden darse directamente m≥0; no se vuelven a multiplicar por área si ya son masas. Si se parte de densidad media, sí se multiplica por área. Los radios solo introducen r_i² si se ha elegido área física como medida.

Una región puede contener varias referencias r. Un reparto explícito w_(r|ik)≥0, con suma uno entre las referencias de esa región, evita duplicar relevancia por añadir alias. La elegibilidad e_r∈{0,1}, determinada por permisos, dependencias y contratos —no por recompensa— precede a la normalización:

\[
s_r=m_{ik}w_{r|ik},\qquad
\pi_r=\frac{e_rs_r}{\sum_q e_qs_q}.
\]

π es una distribución candidata de selección o participación inicial. No es todavía la probabilidad de una respuesta útil. Si no hay masa elegible, usar respaldo clásico explícito o abstención; si no hay ninguna referencia autorizada, no se inventa una. El caso de todas las masas cero requiere una política registrada, no división por cero.

Una realización cuántica puede preparar

\[
|a\rangle_C=\sum_r\sqrt{\pi_r}|r\rangle,
\quad D_\varphi=\sum_re^{i\varphi_r}|r\rangle\langle r|.
\]

Esta correspondencia entre relevancia y módulos de amplitud es **P**, no una equivalencia conceptual necesaria. Las fases constituyen parámetros adicionales. Otra familia de ansatz podría preparar amplitudes distintas; debe explicar cómo se relacionan con R. Tras entrelazarse C con los datos, C puede estar mixto: su «nube cuántica» es una reducción ρ_C, no necesariamente una función de onda pura local. Las probabilidades finales proceden de una medida declarada, p(y)=Tr(ρΠ_y), y pueden diferir de π.

### 3.2 Referencia como contrato de una operación

Proponer cada referencia como registro tipado:

```text
Reference = {
  reference_id, source_module, source_region, owner_module,
  operation_id, operation_version, input_signature, output_signature,
  target_registers, geometry_witness, mediator_id, world_route,
  eligibility_predicate, coherent_control_capability, inverse_capability,
  phase_convention, workspace_contract, cost_contract
}
```

La geometría certifica una relación admisible; el catálogo semántico identifica qué se calcula. Ninguna fórmula de centros y radios determina por sí sola si la operación debe ser sumar, comparar o aplicar Z. El enlace de una dirección a una operación se deriva de **geometría más un registro operacional explícito**, no de geometría sola. Esta es una revisión necesaria de la exigencia demasiado fuerte de generar toda semántica desde las coordenadas.

Para cooperación A–B mediada por H, una dirección candidata es hacia c_H: u_AH=Q_Aᵀ(c_H−c_A)/||c_H−c_A||. Es una referencia al ámbito regional, no una afirmación de que ν_A(u_AH) pertenezca a la superficie de B ni de que una amplitud recorra ese segmento. Operaciones distintas pueden compartir región y distinguirse por ID/control. Con centros coincidentes no hay dirección canónica: conservar las identidades y usar un ancla semántica declarada o dejar el anclaje no resuelto.

### 3.3 Mecanismos que deben compararse antes de elegir

| Mecanismo | Modelo | Qué permite y qué exige |
|---|---|---|
| Selección clásica | r∼π, ejecutar operación r | Baseline barato; recompensa y registro de r son ordinarios. |
| Mezcla de canales | E(ρ)=Σ_r π_r U_rρU_r† | Participación probabilística; sin términos cruzados entre alternativas. |
| Control coherente y lectura conjunta | SELECT=Σ_r |r⟩⟨r|⊗U_r; recombinador y Π_y conjuntos | Conserva coherencias si no quedan marcas distinguibles; no exige transporte entre esferas. |
| Combinación lineal heraldada | K_b=Σ_r B*_(rb) a_r e^(iφ_r)U_r | Rama de un instrumento; éxito y fallos se contabilizan. K_b no tiene por qué ser unitario. |
| Generador conjunto | U=exp[−itΣ_r λ_r H_r], H_r hermíticos | Composición determinista de interacciones; no equivale a Σ_r a_r U_r. Requiere H, tiempo, síntesis y errores. |
| Paseo discreto | U=SC | Caso especial útil cuando realmente se modela propagación; no semántica por defecto de una referencia. |

Un quantum switch cambia coherentemente el orden de operaciones: responde a otra pregunta y no se necesita para superponer referencias con orden fijo. No se introduce causalidad indefinida por analogía.

### 3.4 Qué demuestra el control coherente

Si todas las U_r actúan sobre la misma firma de datos y son unitarias conocidas y controlables,

\[
\mathrm{SELECT}^\dagger\mathrm{SELECT}
=\sum_r|r\rangle\langle r|\otimes I=I.
\]

Con P|0⟩=Σ√π_r|r⟩ y un recombinador B†,

\[
W=(B^\dagger\otimes I)\,\mathrm{SELECT}\,(D_\varphi P\otimes I).
\]

W es unitario. Medir C=b implementa K_b=Σ_r B*_(rb)√π_r e^(iφ_r)U_r, con Σ_bK_b†K_b=I. En particular, si B=P, el bloque b=0 es

\[
K_0=\sum_r\pi_r e^{i\varphi_r}U_r.
\]

Los coeficientes de esta rama son π, **no √π**. Para implementar una suma deseada M=Σc_rU_r, una preparación habitual usa π_r=|c_r|/L, fases arg c_r y L=Σ|c_r|; la rama produce M/L, con éxito ||Mψ||²/L². La normalización condicionada depende del estado; no es una evolución unitaria determinista [F1].

**Límite M.** Si se descarta C, tanto antes como después de B†:

\[
\rho_D'=\sum_r\pi_rU_r\rho_DU_r^\dagger.
\]

Las fases no cambian ningún observable de D solo. Recombinar C no basta para mejorar la respuesta si el lector ignora C. Una tarea puede, en cambio, leer correlaciones C–D, condicionar una rama con coste o realizar interacciones posteriores. Esto impide atribuir utilidad a interferencia que la medida escogida no puede detectar.

**Otro límite M.** Poner fases únicamente dentro de PREPARE y deshacer exactamente esa misma preparación puede cancelarlas en el bloque de éxito: a_r a_r*=π_r. En el circuito anterior D_φ es una operación independiente que no se deshace. Las fases de implementación de U_r importan bajo control: U y e^(iχ)U definen el mismo canal aislado, pero pueden ser diferentes ramas coherentes. Una caja negra arbitraria no proporciona gratuitamente acceso controlado ni fase relativa [F3, F4].

## 4. Reformulación de cada necesidad

### ND-01. Geometría canónica y ejemplo arquitectónico

**Qué cambia.** Se mantienen identidad, marcos, unidades, errata, reconstrucción y contención. La cadena de cuatro esferas conserva valor como ejemplo de paseo; deja de ser el ejemplo principal de comunicación regional porque no incorpora una hija con responsabilidad computacional.

**Propuesta P.** Usar A=`base:0:0`, B=`base:1:0`, centros (0,0,0),(1,0,0), radios 1 L, y H generada por R1 con η=1/2: c_H=(1/2,0,0), r_H=1/4. Márgenes 1/4 en ambas progenitoras. A,B,H están en el mismo mundo y Tier; H tiene generación regional posterior y estado clásico propio. Una envolvente contextual P centrada en (1/2,0,0), radio 2 L, contiene ambas bolas con margen 1/2 y no se cuenta como cúbit. Q_i=I inicialmente. La selección de dos miembros es una subinstancia explícita de la semilla; la corrección R1 no implica que toda subinstancia sea una arquitectura completa aprobada.

Asignar a H la coordinación versionada de solicitudes A–B, preparación de lotes de operaciones autorizadas y agregación de evaluación. A cada operación se le asigna un propietario y una firma; esa semántica no se deduce del radio. Los primeros ejemplos cuánticos pueden usar dos operaciones sobre un registro lógico autorizado en un backend común; ello no acredita distribución física ni transporte instantáneo.

**Alternativas y evidencia.** Semilla completa para conformidad estructural; tres o más progenitoras solo con certificado de región común de radio positivo, no a partir de intersecciones por parejas. R1 está documentada y tiene pruebas propias [D3]; el uso cuántico de H es nuevo.

**Validación/compatibilidad.** Reconstruir IDs, seis campos de contexto —mundo, Tier, generación, anfitrión, progenitoras y pertenencia— y márgenes; demostrar que H mantiene estado/servicio sin volverse nodo de transporte obligatorio. Rechazar parentescos inferidos por mera contención, fusión de coincidencias o un Tier nuevo por R1. La simplicidad reduce coste y el ejemplo representa la cooperación intramundo original.

### ND-02. Semántica de dirección y nube

**Qué cambia.** Se mantienen dirección u, punto ν_i(u), región y área como objetos diferentes. Una región indexa posibilidades operacionales y relevancia; ya no se interpreta necesariamente como posición del caminante ni como instrucción de ejecución.

**Propuesta P.** Partición determinista de dos hemisferios para conformidad —u_x≥0 frente a u_x<0, frontera en el primero— y etiquetas de referencias adicionales dentro de cada región. Las direcciones A→H y B→H ocupan hemisferios opuestos en sus respectivos marcos. Guardar m_ik y medida; π se normaliza solo en el conjunto de alternativas de una invocación. No sumar probabilidades locales de diferentes esferas como si fueran una sola distribución global sin pesos de contexto.

En un campo suave, definir gradiente espacial tangente ∇_(S²)R=(I−uuᵀ)∇R̃ para una extensión R̃ diferenciable; mide variación por dirección. Con celdas constantes, usar diferencias entre vecinas y llamarlas discretas, no derivada continua. ∇_θJ es otro objeto, perteneciente al espacio de parámetros. El concepto original de nube no obliga a que ninguno sea una fuerza física.

**Alternativas.** Partición por ámbitos regionales o una malla igual-área más fina si representa mejor las referencias. Interpolar para visualizar es admisible con rótulo. Un ansatz cuántico por esfera que conserve coherencia persistente exigiría registros y coste adicionales; no se presume.

**Validación y justificación.** Cobertura/disyunción, fronteras, suma de áreas y asignación estable bajo cambio de representación. Multiplicar R por una constante debe conservar π si no cambian máscaras ni reparto; refinar sin añadir información debe conservar masas agregadas. Rechazar equiparar densidad, masa y probabilidad de respuesta. Este contrato conserva la intención direccional sin exigir prematuramente física en la superficie.

### ND-03. Referencias operacionales constructivas

**Qué cambia.** La referencia deja de ser un par de extremos inversos para S. Se conserva trazabilidad geométrica y se amplía a propietario, operación, datos, mediación, efectos y permisos.

**Propuesta P.** Construir candidatos mediante: snapshot estructural válido → relaciones/hiperrelaciones admitidas → mediación H o frontera de anfitrión → operaciones registradas compatibles con la firma → anclaje direccional → elegibilidad. Una referencia A→op_B puede resolverse por H sin que el estado «salte» A→B. Guardar por separado `reference_id`, `operation_id`, `mediator_id`, ruta autorizada y, si existe, transporte físico. Ninguna referencia produce una operación autorizada por el mero hecho de tener gran R.

Ejemplo: una región de A referencia una transformación Z sobre D, ofrecida por B y coordinada por H. A puede tener otra referencia local I sobre la misma firma D. H valida versiones y acuerda una invocación donde ambas operaciones son coherentemente controlables. No envía mensajes clásicos revelando cuál rama fue ejecutada durante esa invocación.

**Alternativas y límites.** Los testigos comunes de superficies de la propuesta anterior siguen sirviendo para relaciones que requieran precisamente ese contacto. Para una hija dentro de una lente, la contención y la progenitura son el certificado apropiado: exigir contacto superficial sería un error. Si no hay H admisible, la vía por envolvente necesita un contrato reconocido; no se inventa una hija ni un enlace.

**Validación/compatibilidad.** Cero candidatos → abstención/respaldo; múltiples → catálogo estable, sin escoger de forma oculta por amplitud. Probar operación ausente, firma inválida, versión obsoleta y ruta entre mundos no autorizada. Rechazar que el compilador convierta cualquier arista geométrica en una puerta por conveniencia. Es más fiel a D0/D2 porque la comunicación nombra servicios y no presupone transporte.

### ND-04. Intersecciones, comunicación e hijas

**Qué cambia.** Se mantiene el multigrafo tipado y la distinción Tier/generación. Se corrige la reducción de la hija a metadatos hasta habilitar un puerto cuántico: su rol clásico de coordinación ya es original [D2, §§6–7].

**Propuesta P.** Representar la intersección admisible y su grupo de progenitoras como una hiperrelación; H conserva identidad, estado regional z_H, participantes activos, versiones, tareas y presupuesto. La actualización clásica z_H⁺=F_H(z_H,{m_A→H},evaluación) no se confunde con una unitaria. Las referencias identifican posibilidades; H organiza quién aporta qué, cuándo, bajo qué contrato y a quién se devuelve el resultado.

| Relación | Semántica conservada o candidata |
|---|---|
| Intersección y nacimiento | Certifican H; no determinan su operación. |
| Progenitura | Historia inmutable, incluso al suspender cooperación. |
| Comunicación activa | Suscripción/política modificable entre ejecuciones. |
| Anfitrión–mundo | Frontera inmediata de responsabilidad entre Tiers. |
| Referencia operacional | Nombre tipado y anclado de una operación participante. |
| Enlace físico cuántico | Recurso adicional; debe demostrarse si se requiere. |

**Alternativas.** H clásica, H con interfaz cuántica y H híbrida se comparan en ND-10/18. Un coordinador plano sin H es un control de coste y necesidad, no una reinterpretación automática compatible con la forma ordinaria de cooperación de D2. Eliminar H de la arquitectura normativa requeriría una revisión explícita apoyada por resultados.

**Validación y justificación.** Demostrar que suspender A↔H no borra A como progenitora y que un dato de un mundo interior no se divulga por contención. Rechazar duplicación de responsabilidad al agregar varias hijas. La diferenciación deja una función evaluable para H y evita justificarla solo por existir geométricamente.

### ND-05. Estados y registros

**Qué cambia.** Se conservan bases explícitas, precisión, relleno y orden. Se retira la identificación universal de H_R con modos de posición; el registro ahora identifica **alternativas de operación** de una invocación.

**Propuesta P/M.** Separar memoria clásica M_cl —R, metadatos, θ, z_H, versiones— de registros cuánticos C (referencia/control), D (datos) y W (trabajo/entorno coherente). Para M referencias, C tiene M estados válidos; n_C=ceil(log₂M). La estructura geométrica puede tener muchas esferas sin que cada una posea un cúbit. Una única invocación no requiere un producto de todos los controles locales. Si varias esferas conservan estados cuánticos simultáneos, especificar ese producto o codificación y su crecimiento; no esconderlo bajo una suma directa.

Ejemplo mínimo: dos referencias y un cúbit de datos, H clásica; H_lógica=C²_C⊗C²_D, cuatro amplitudes. Base b=2c+d, `00,01,10,11`; controles cero/uno no son esferas físicas. Si H cuántica añade un cúbit W_H, la dimensión sube de 4 a 8. No se mantiene artificialmente el número anterior de 16 amplitudes como requisito conceptual.

Firmas distintas requieren adaptar registros mediante isometrías y dilataciones explícitas: no sumar operadores de tamaños diferentes. Las ramas auxiliares se conservan o se deshacen; el relleno se extiende por identidad sin fuga. Complex128, vectores columna, cronología de derecha a izquierda y convención de fases de cada implementación.

**Alternativas/validación.** Un registro por esfera puede ser necesario para datos realmente distribuidos; la codificación global de referencias es más barata para el primer ensayo. Enumerar base, comprobar preparación/medición, inversión de índices y fugas ≤1e-10 en ejemplos pequeños. No declarar puro el control reducido si está entrelazado. Este diseño representa participación operacional sin imponer una partícula recorriendo módulos.

### ND-06. Participación reversible sin desplazamiento obligatorio

**Qué cambia.** Se conserva exigir validez física de toda operación cerrada. La biyección de un catálogo de puertos solo se exige cuando el backend contiene un desplazamiento; deja de ser condición universal de una referencia.

**Propuesta P/M.** Sustituir el contrato principal `PortPermutation` por `ParticipationPlan`: catálogo de alternativas, capacidades de control, registros objetivo, orden, workspace e inversos disponibles. Para operaciones conocidas de igual firma, SELECT es unitario por bloques, aunque una referencia tenga un solo sentido semántico. U_r† invierte una transformación de datos; no requiere que exista una referencia de comunicación B→A con el mismo significado. Distinguir inverso matemático de autorización arquitectónica.

Casos vacíos se resuelven por una identidad local o salida de abstención explícita. Estados de control no utilizados por una codificación en bits reciben bloques identidad. Varias referencias a la misma operación siguen siendo estados ortogonales; su aliasado puede afectar la recombinación si no se consolida. Consolidar alias exige preservar la masa de relevancia y revisar fases; no fusionar bases a posteriori mediante un mapa muchos-a-uno.

**Alternativas y límites.** Un generador Σλ_rH_r permite participación sin control explícito, si los H_r están disponibles. Un canal abierto requiere Kraus/dilatación en lugar de un inverso ficticio. Si la operación es una API clásica irreversible, no se la incorpora como U_r: puede ser parte del coordinador entre corridas o un cálculo reversible con coste de basura y deshacerla.

**Validación y justificación.** Comprobar SELECT†SELECT=I y firmas, con casos de operaciones repetidas y control inactivo. Rechazar la «suma ponderada unitaria» sin prueba o acceso controlado no suministrado. Esta solución impone la reversibilidad donde corresponde —al circuito— y preserva referencias de servicio no reversibles semánticamente.

### ND-07. Catálogo de operaciones referenciadas

**Qué cambia.** Se mantienen familias unitarias, composición temporal y distinción CPTP. Las monedas locales pasan a ser una familia particular dentro de un catálogo más amplio de operaciones sobre datos y controles.

**Propuesta P.** Registrar, por operación, U_r(θ,x), firma, propietario, ámbito, generadores, implementación controlada, fase, coste, workspace y rutina inversa cuando exista. Comenzar con I,Z y rotaciones de Pauli conocidas sobre D, preparaciones de C y una recombinación de C. Después estudiar operaciones conjuntas autorizadas sobre D_A⊗D_B; «localidad» significa soporte en registros y permisos, no una cercanía dibujada.

Para ruido o servicios no unitarios, E_r(ρ)=Σ_aK_raρK_ra† es suficiente para selección/mezcla clásica. **No basta para definir coherentemente la alternativa entre canales:** deben fijarse implementaciones/dilataciones y entorno [F4]. Dos realizaciones del mismo canal pueden dejar marcas diferentes y, por tanto, interferir de forma diferente. Un servicio de medición que publique su rama al coordinador no sigue siendo una operación coherente no observada.

**Ejemplo/alternativas.** U_0=I y U_1=Z sobre el mismo D realizan el experimento ND-09. U_1 y −U_1 inducen el mismo canal aislado, pero SELECT cambia sus correlaciones: la fase de rama es parte del contrato. El generador efectivo Σλ_rH_r ofrece composición determinista; comparar errores de producto y coste con la opción controlada antes de elegirlo. Una biblioteca genérica de todas las unitarias sería innecesaria inicialmente.

**Validación y justificación.** Probar unitariedad completa, cancelación con inverso y ausencia de marcas residuales no declaradas. Para un canal, comprobar ΣK†K=I y simular su entorno explícito al estudiar coherencia. Rechazar que «la misma operación lógica» baste para intercambiar implementaciones bajo control. El catálogo hace revisable qué capacidades cuánticas están realmente disponibles.

### ND-08. Protocolo de ejecución y lectura

**Qué cambia.** Se mantiene preparar → evolucionar → medir → evaluar, sin lectura gratuita de amplitudes. Se amplía a congelar un plan mediado y a devolver todos los resultados, no solo concentraciones finales en esferas.

**Propuesta P.** Cada episodio tiene dos relojes: ℓ, actualización clásica entre ejecuciones; t, puertas dentro de una ejecución coherente. Secuencia: H recibe solicitudes y contribuciones clásicas permitidas → valida dependencias y versiones → congela R, referencias y θ → compila/prepara → ejecuta SELECT/recombinación/operaciones acordadas → mide la POVM declarada → H agrega resultados, fallos, costes y recompensa → el optimizador genera parámetros nuevos. Una invalidación en mitad de una invocación cancela o finaliza esa invocación según contrato; no reescribe sus puertas retrospectivamente.

Para la primera prueba usar P=H en C, D preparado en |+⟩, SELECT=diag(1,1,1,−1), fase D_φ=diag(1,e^(iφ)) en C y recombinación H en C. El circuito se escribe W=(H⊗I)SELECT(D_φH⊗I). Esta elección de P=H es equivalente en probabilidades al PREPARE real rotacional del verificador, que usa una fase de signo distinta en la salida c=1. Medir ambos bits y devolver y=c XOR d; conservar todos los shots. El lector de paridad está declarado, no inferido de una figura.

**Alternativas.** Leer solo D es el control sin sensibilidad a fase para esta construcción. Leer c=0 como éxito define otra tarea con abstenciones. Instrumentos con realimentación intermedia son posibles, pero requieren ramas y nueva preparación cuando corresponda.

**Validación y compatibilidad.** Validar suma de probabilidades, versión del episodio y que mensajes/logs no contienen ramas durante SELECT. Probar ausencia de referencias, resultados inválidos y cancelación. H no necesita inspeccionar amplitudes para coordinar el protocolo: su función clásica conserva la arquitectura sin destruir coherencia.

### ND-09. Interferencia entre operaciones, recombinación e historia

**Qué cambia.** Se conserva la condición de indistinguibilidad y la fórmula con η complejo. Los caminos pasan a ser alternativas de operación, no necesariamente trayectorias entre posiciones.

**Propuesta M/P.** Con operaciones I y Z sobre |+⟩ y control balanceado:

\[
|\Psi\rangle=\frac{|0\rangle|+\rangle+e^{i\varphi}|1\rangle|-\rangle}{\sqrt2}.
\]

Después de H en C, las cuatro probabilidades —filas c, columnas d— son

\[
P(c,d)=\frac14
\begin{pmatrix}1+\cos\varphi&1-\cos\varphi\\
1-\cos\varphi&1+\cos\varphi\end{pmatrix}.
\]

Por tanto P(y=0)=[1+cosφ]/2, mientras P(d=0)=P(c=0)=1/2. Las fases afectan una **correlación conjunta**, aunque las marginales individuales no cambien. No se fusionaron estados ortogonales irreversiblemente.

Si H u otro entorno guarda marcadores h_0,h_1 de la operación realizada, η=⟨h_0|h_1⟩ y P(y=0)=[1+Re(e^(iφ)η)]/2 después de marginalizar ese registro. η=0 aplana la franja a 1/2; η=i/2 da 1/4 en φ=π/2. No se necesita que alguien lea el marcador para que afecte la coherencia. Registrar el catálogo y el circuito no distingue una rama; registrar qué referencia se ejecutó sí puede distinguirla.

**Alternativas y límites.** La postselección c=0 produce estado de datos (|+⟩+e^(iφ)|−⟩)/√2 con éxito 1/2. Puede dar una respuesta condicional perfecta, pero duplica intentos esperados con preparación repetible. Esto no mejora por sí solo la probabilidad útil por intento frente a la mezcla; debe incluirse el resultado c=1. La lectura de paridad evita descartar la mitad y constituye otra función de salida, que los controles también reciben.

**Validación y justificación.** Fases 0,π/2,π y genéricas, marcadores idénticos/parciales/ortogonales/complejos, traza parcial y medida conjunta. Tolerancia exacta pequeña 1e-10. Refutar un modelo que prediga fase en D solo tras descartar C en este circuito. El ejemplo prueba composición y recombinación de operaciones referenciadas sin desplazamiento geométrico; no prueba necesidad de H ni ventaja sobre circuitos convencionales.

### ND-10. Coordinación regional y composición entre Tiers

**Qué cambia.** Se conserva la distinción intramundo/intermundo y la composición válida. La pregunta ya no se limita a herencia de parámetros: incluye la función computacional y el estado de las hijas.

**Propuesta P/H.** Comparar explícitamente cuatro realizaciones con idéntica tarea y contratos:

| Opción | Estado y servicio | Riesgo/coste distintivo |
|---|---|---|
| A. Mediación clásica | z_H, versiones, unión de contribuciones, caché de planes, recompensa y reintentos | Actores, mensajes, creación y persistencia; no observa ramas durante el circuito. |
| B. Mediación cuántica | Registros propios W_H y una operación conjunta reversible V_H | Acoplamientos físicos/lógicos, coherencia, workspace, ruido y deshacer auxiliares. |
| C. Híbrida | Servicio A con ventanas coherentes B cuando una operación regional lo requiere | Mayor complejidad de ciclo de vida y fronteras de medición. |
| D. Sin H en ejecución | Coordinador plano ejecuta el mismo contrato; geometría/genealogía pueden conservarse en el registro | Ablación: demostrar qué función puede emularse y qué costes desaparecen. |

Recomendar **A dentro de un sistema global híbrido** como primera etapa; C solo añade B por una necesidad observada. H no debe quedar como entidad decorativa: debe ofrecer un servicio con entrada/salida, estado y efecto medible. Tampoco debe recibir un cúbit solo para justificar su nombre.

Ejemplo B: D_A,D_B separados y ancilla h=0. Calcular h=a XOR b con dos CNOT, aplicar diag(1,e^(iζ)) a h y deshacer los CNOT. H vuelve a cero y se induce diag(1,e^(iζ),e^(iζ),1) sobre D_AD_B. Comparar con una interacción ZZ directa equivalente, incluyendo fase global y costes. Si no se deshace h, queda información regional distinguible. Este es un servicio cuántico concreto, no copia de resultados desconocidos ni compresión sin pérdidas de todo el mundo en un bit.

Entre Tiers, el anfitrión inmediato conserva la interfaz. Un mundo que responde coherentemente ofrece un circuito reversible conocido con auxiliares limpiados o conservados en el contrato; un mundo que publica resultados clásicos ofrece un instrumento. No se usan los dos como si fueran la misma subrutina. Compartir θ entre Tiers es independiente de compartir estados.

**Validación/rechazo.** A: probar deduplicación, revisiones y rutas. B/C: probar V†V, auxilares y coherencia. D: mismos datos, función, permisos y capacidad de caché. Si A/C no aportan calidad, menor coste o una garantía necesaria frente a D, no se justifica su uso adicional para esa carga; revisar su activación, sin borrar la genealogía ni alterar la especificación por decreto. Eficiencia de la recursión sigue siendo H.

### ND-11. Aporte propio de Trinity

**Qué cambia.** Se mantiene exigir causalidad y controles. La contribución ya no se formula como una ventaja de propagación en la esfera, sino como un posible **sesgo de organización de operaciones, coordinación y aprendizaje**.

**Propuesta H.** Separar cuatro hipótesis: G, asignación geométrica de referencias; R, coordinación regional con memoria/reuso; T, composición y compartición entre mundos; Q, mecanismo coherente frente a selección/mezcla. Una mejora Q no demuestra G/R/T. Un catálogo compilado que no usa radios ni direcciones genera el mismo circuito bajo coordenadas distintas: en ese caso no hay efecto causal de esas coordenadas sobre la predicción.

Para G proponer mecanismos identificables: agrupar referencias con información correlacionada en ámbitos de intersección, compartir parámetros por rasgos adimensionales y limitar interfaces entre mundos. Comparar geometría real con anclajes permutados dentro de tipos, un hipergrafo de regiones sin coordenadas y agrupaciones no geométricas de igual tamaño. Si una geometría no admite perturbaciones que conserven el hipergrafo, llamar a esa ablación cambio de rasgos, no nueva instancia geométrica válida.

Para R comparar cooperación reiterada con y sin z_H persistente, igual cacheabilidad y versiones. Para T comparar jerarquía frente a compilación plana con la misma composición y presupuesto. El contrafactual «sin hijas» debe conservar la función regional en un comparador y eliminarla en otro: el primero mide organización; el segundo cambia capacidad y no aísla el coste de H.

**Validación y justificación.** Proponer como efecto mínimo práctico una reducción de coste total ≥10% a calidad no inferior por más de un punto porcentual, o mejora de calidad predeclarada a coste fijo. Fijar cuál antes del experimento; no escoger el que gane. IC emparejados deben excluir el margen práctico correspondiente. Si el efecto máximo compatible con datos queda por debajo del mínimo, descartar esa utilidad para la carga; si el IC abarca ambos lados, declarar inconclusión. Las agrupaciones regionales podrían ser un sesgo útil, pero aún no existe evidencia QCD de ello.

### ND-12. Entrada, reponderación y recompensa

**Qué cambia.** Se mantienen x y θ explícitos, geometría fija por episodio y prohibición de dependencia no lineal oculta de amplitudes. El aprendizaje abarca relevancia, fases, parámetros de operaciones y, en una etapa separada, políticas regionales.

**Propuesta P.** Separar parámetros θ_R del estimador R, θ_φ de fases, θ_U de operaciones y θ_H de la política clásica de coordinación. No entrenarlos todos a la vez inicialmente. En el primer estudio congelar operaciones I,Z, aprender una fase y luego pesos de preparación; añadir R y memoria H con ablaciones que permitan atribuir la mejora.

Entradas: características clásicas x, observaciones autorizadas z_H, versión y máscara de elegibilidad; salidas: masas, π, fases y plan. La fase de entrenamiento usa recompensas de corridas previas o pérdidas sobre etiquetas de entrenamiento. Ninguna etiqueta de prueba se transforma en un oráculo de éxito dentro de su propia ejecución.

Una utilidad candidata es J(θ)=E[r(y,x)]−λE[C]−μE[abstención], con recompensa, unidades de coste y coeficientes fijados. Si se busca calibración, usar una pérdida propia como Brier sobre probabilidades finales. No llamar a π una estimación de «probabilidad de ser correcto» sin verificar calibración; puede ser solo una política de participación.

**Alternativas.** Selección clásica entrenada por REINFORCE [F6], estimadores de utilidad por referencia y optimización variacional del circuito completo. En la variante coherente no existe necesariamente una referencia ejecutada de forma clásica a la que atribuir toda la recompensa: aparecen términos cruzados. Medirla para asignar crédito cambia el experimento. Crédito por gradiente/counterfactual tiene costes que se contabilizan.

**Validación y compatibilidad.** Repetir x,θ,z y snapshot produce el mismo plan; cambiar recompensa sin actualizar θ no cambia retrospectivamente un circuito. Probar campo nulo, datos vencidos, máscara vacía y ciclos de actualización versionados. El CRC existente aporta señales y contratos reutilizables, no una demostración de correspondencia física ni capacidad de recompensa ya aprendida.

### ND-13. Tarea y criterio de utilidad

**Qué cambia.** Se conserva que concentración no equivale a acierto. La clasificación sinusoidal anterior puede reinterpretarse como correlación de operaciones, pero no debe seguir siendo la única tarea ni prueba de arquitectura.

**Propuesta P.** Dos niveles de evaluación. **T0, diagnóstico:** referencias I/Z, entrada φ=x_A−x_B+θ y salida de paridad. Etiqueta y=1{cos(x_A−x_B+δ)<0}, δ fijado por el generador, con x_A,x_B uniformes y separados en entrenamiento/validación/prueba. Entonces p(y=1|x)=[1−cosφ]/2. Ambos datos son necesarios estadísticamente; un modelo Fourier clásico es un baseline fuerte. Es una tarea realizable analíticamente que comprueba codificación, lectura y aprendizaje, sin demostrar relevancia geométrica.

**T1, coordinación:** bibliotecas pequeñas de operadores y dependencias publicadas, contribuciones versionadas que se reutilizan entre episodios y cambios de contexto que invalidan parte de los planes. Mismo objetivo y operadores para A/B/C/D de ND-10. Medir respuesta correcta y coste total por consulta, separando tiempo de cálculo, compilación, mensajes y estado. El evaluador comprueba resultado con una referencia independiente; no entrega el resultado esperado al motor. Generar familias con y sin estructura regional favorable y con reutilización baja/alta; no solo problemas fabricados para necesitar H.

Un ejemplo T1 clásico puede integrar transformaciones de vectores y validaciones regionales; no todas esas tareas admiten composición cuántica coherente útil. Cuando se comparen mecanismos cuánticos, usar firmas reversibles sobre el mismo problema lógico y contabilizar carga/lectura. Un subconjunto de tarea no coherente no obliga a cuantizar toda la coordinación.

**Validación y justificación.** Prerregistrar generador, splits por familia/mundo para evitar fuga por reuso, seeds, presupuestos y mínimos de utilidad. T0: superar predictor constante y alcanzar un error cercano a la referencia realizable. T1: calidad equivalente y efecto ND-11, con control plano capaz de la misma caché. Rechazar conclusiones de arquitectura obtenidas solo en T0, o ahorros por no ejecutar/validar el mismo trabajo. La secuencia comprueba primero el mecanismo y después su necesidad.

Como punto inicial **propuesto**, T0 utiliza 1024/512/4096 ejemplos de entrenamiento/validación/prueba, diez semillas de datos y cinco inicializaciones por dataset. Exigir precisión de prueba media >0.90 y Brier medio <0.10, además de mejora frente a 0.25 con IC por dataset; no tratar las 50 inicializaciones como 50 muestras independientes. El óptimo sinusoidal para etiquetas de umbral tiene Brier poblacional (3/2−4/π)/4≈0.05669, por lo que no se exige cero. Para T1, un ensayo reproducible puede usar 2–4 operaciones conocidas por progenitora, rotaciones de Pauli sobre 1–3 cúbits, secuencias de consultas con versiones repetidas y cambios sembrados de versión/entrada. La referencia densa y sus observables se calculan fuera del motor. Las comparaciones de mediación mantienen la misma función matemática dentro de cada mecanismo; comparar mecanismos con funciones distintas exige una utilidad externa común, no redefinir la respuesta correcta para favorecer a uno.

### ND-14. Reponderación entrenable, gradientes y amplificación

**Qué cambia.** Se conserva el cuidado espectral de las derivadas. Se separan expresamente tres procesos: modificar parámetros entre ejecuciones, redistribuir amplitudes durante un circuito y amplificar un subespacio mediante un verificador coherente.

**Propuesta M/P.** Para recompensas medibles, derivar J=Σ_y r_y p_θ(y) y ∂J=Σ_y r_y∂p_θ(y), más costes. Para selección clásica r∼π_θ, el estimador (recompensa−baseline)∇logπ_θ(r) corresponde a ese modelo [F6]; no asignarlo sin más a una superposición de operaciones. Para el circuito usar derivadas analíticas/adjuntas en simulación y desplazamientos según el espectro completo [F5]. Los parámetros compartidos suman apariciones; los controlados pueden tener más de dos autovalores relevantes.

Para entrenamiento condicional q=p(éxito∧acierto)/p(éxito), derivar el cociente, registrar ambas probabilidades y no optimizar solo q: puede crecer mientras el éxito desaparece. Para amplitudes preparadas por raíces de π, tratar con cuidado las fronteras π=0; parametrizar por ángulos o mantener soporte positivo sin reactivar alternativas inelegibles. Registrar por separado gradientes espaciales de ND-02 y derivadas de θ.

**Amplificación candidata [F2].** Si A prepara de forma reversible y repetible el estado completo desde |0⟩ y Π_good es computable coherentemente, con p=sin²ϑ una iteración apropiada de reflexiones produce p_j=sin²[(2j+1)ϑ]. Necesita A† y reflexión de éxito; puede sobrepasar el óptimo. Para p=1/4, una iteración da uno en el modelo ideal. Eso es un test del algoritmo conocido, no evidencia de que Trinity encuentre recompensas desconocidas ni ventaja de pared.

**Alternativas/límites.** Recompensa dada por un humano o una etiqueta de prueba no disponible no constituye un oráculo reversible. Una entrada cuántica desconocida no se recrea gratis para reintentar ni proporciona reflexión gratuita sobre su estado. Amplificación general de una rama LCU no convierte cualquier suma no unitaria en una puerta determinista sobre cualquier entrada; no asumir amplificación oblivious sin sus condiciones adicionales.

**Validación.** Gradientes frente a diferencias finitas en varios pasos h y espectros, tolerancia 1e-6·max(1,|g|); medir varianza, saturación, sensibilidad a inicialización y coste. Comprobar p_j y contar A,A†,verificadores. Un ejemplo sintético de ajuste de fase no valida entrenamiento general. Rechazar «amplificación» usada como sinónimo de recompensa clásica o de renormalización arbitraria.

### ND-15. Interfaces y artefactos

**Qué cambia.** Se conserva separar capas y disponer de oráculo independiente. Se reemplaza la dependencia universal de la tabla S por el contrato de participación; se incorpora la hija como servicio verificable.

**Propuesta P.** Flujo: `GeometrySnapshot + RegionalRegistry → ReferenceCatalog → EligibilitySnapshot + RelevanceSnapshot → ParticipationPlan → CompiledCircuit/ClassicPlan → Outcome → RewardBatch → ParameterUpdate`. Versiones y hashes unen cada paso. El catálogo de operaciones no depende de la visualización. Un `RegionalService` declara memoria permitida, política de invalidación, entradas, outputs y coste; `ParticipationBackend` declara si permite control coherente, inverso, canal o solo ejecución clásica.

Serializar complejos como pares real/imaginario, unidades explícitas y firmas de registros; rechazar referencias incompatibles, datos vencidos, fases no especificadas para composición, workspace insuficiente y mediciones incompletas. Publicar salidas de fallo con su denominador de intentos. El oráculo denso de dos referencias opera sobre cuatro amplitudes; un backend eficiente compone puertas. El código de validación acompaña la propuesta y no sustituye el esquema completo de producción.

**Alternativas.** Conservar `PortPermutation` como un backend de paseo; no eliminar sus pruebas históricas. Integrar con SID/CRC mediante adaptadores que lean observaciones permitidas, sin dar al campo acceso al almacén privado ni convertir publicación clásica en transmisión de estado cuántico. Un protocolo de llamadas remotas cuánticas requeriría recursos físicos que el formato lógico no prueba.

**Validación y justificación.** Mismos archivos producen mismo circuito/resultado dentro de 1e-10 en ejemplos exactos; corrupciones de tipo, versión o fase deben detectarse. Probar trazabilidad de recompensa a episodio y evitar duplicar actualizaciones por mensajes repetidos. Dos implementaciones deben compartir contratos, no la rutina que calculó su propia referencia. La separación conserva infraestructura y hace comparables los mecanismos sin fijarlos por conveniencia.

### ND-16. Visualización e interpretación

**Qué cambia.** Se mantienen procedencia de magnitudes, intervalos y fases indefinidas. Se retira usar ocupación de una esfera como vista principal universal.

**Propuesta P.** Mostrar en capas distintas: geometría/linajes/mundos; relevancia R o masas; probabilidades iniciales π; referencias con propietario y mediador; probabilidades finales y recompensa; actividad/coste regional. Un control de vista puede superponerlas, pero cada escala debe identificar unidades y normalización. La flecha A→op_B identifica una dependencia de servicio, no necesariamente desplazamiento de energía o trayectoria medida.

Para el ejemplo: con φ=0 y φ=π, la nube inicial π=(1/2,1/2) es idéntica; la respuesta de paridad cambia de certeza cero a certeza uno. Esto demuestra por qué no se puede interpretar π como utilidad final. Mostrar la tabla conjunta C,D y sus marginales; si se presenta un estado condicionado, acompañarlo de p_success y número de descartes. H clásica aparece como coordinadora del episodio, sin dibujar una amplitud residente en ella.

**Alternativas.** Si H incorpora W_H, mostrar su reducción y coherencias pertinentes; fase por región solo cuando exista una representación pura justificada. Un campo de colores interpolado no convierte relevancia clásica en densidad cuántica ni permite medir amplitudes de hardware de una sola vez.

**Validación y compatibilidad.** Reconstruir vistas desde resultados versionados; no estimar condicional con denominador cero, no mostrar arg(0) como fase física. Para shots usar conteos e incertidumbre de la medida real. Rechazar una leyenda que llame «probabilidad de ejecutar» a una puntuación de R o «ruta observada» a un circuito. La visualización debe explicar organización y cooperación además de estados cuánticos.

### ND-17. Coste integral y crecimiento recursivo

**Qué cambia.** Se mantienen costes de preparación, lectura, entrenamiento y compilación. Se incluyen catálogo, mediadores, estado, reuso e invalidación, y se abandona estimar todo a partir de N×K×q del caminante.

**Propuesta M/P.** Con M alternativas, datos de dimensión d y workspace de dimensión w, una invocación coherente necesita D=Mdw amplitudes en simulación directa, memoria cruda 16D bytes en complex128. Una implementación secuencial genérica de SELECT debe controlar e implementar las M operaciones; el acceso mediante log₂M bits no vuelve su coste O(log M). Contar preparación de π, fases, compilación, U_r controladas, retorno de auxiliares, medida conjunta y optimización. Para varios controles/datos persistentes registrar el producto real de dimensiones; no asumir la misma escala.

La postselección cuesta en media C_attempt/p_success solo con intentos independientes y preparación repetible; si p_success=0 no existe coste finito por éxito. La amplificación puede reducir llamadas a O(1/√p) bajo el modelo de acceso de F2, pero suma A†, verificador y profundidad; no implica ventaja frente al mejor método clásico ni frente a un circuito directo. Registrar coste por respuesta aceptada y tasa de respuestas útiles por intento, no solo calidad condicionada.

Para H: C_birth + C_geometry + C_state + C_messages + C_compile + C_invalidation + C_execution + C_validation. Amortizar sobre una vida útil observada, incluyendo regiones que nunca se reutilizan. Un comparador plano debe poder cachear exactamente los mismos planes. La regla candidata de activar capacidad exige ahorro neto esperado robusto y presupuesto; no basta un mayor R.

Con n progenitoras posibles, probar todas las parejas supone O(n²) candidatos antes del filtro geométrico. Admitir cualquier subconjunto permite hasta 2^n−n−1 grupos, sin que ello signifique que sean realizables ni que R1 los genere. Acotar aridad y candidatos. Con b módulos por mundo y profundidad L, un despliegue completo puede alcanzar Σ_(τ=0)^L b^τ módulos antes de contar hijas; evitar crecimiento automático por toda relevancia positiva.

**Validación/alternativas.** Perfiles A/B/C/D con misma tarea, límites, caché y calidad. Informar memoria estable/pico, datos transferidos lógicos frente a red real, fallos y coste completo. Comparar mecanismo directo sin SELECT, generador conjunto y selección clásica. Hardware se justifica por una pregunta física o utilidad medida, no por el nombre QCD. Esta contabilidad permite rechazar una arquitectura correcta pero económicamente injustificada.

### ND-18. Banco experimental y falsación

**Qué cambia.** Se conserva prerregistro y publicar negativos. Los controles prioritarios pasan de topologías de caminantes a **mecanismos de participación y mediación**; el paseo queda como baseline opcional cuando la tarea sí involucra propagación.

**Propuesta P.** Dos ejes cruzados: mecanismo {selección clásica, mezcla, control coherente con lectura conjunta, LCU condicionada, generador conjunto cuando proceda}; mediación {A,B,C,D de ND-10}. No ejecutar una matriz completa si las firmas o presupuestos la hacen inválida: declarar qué comparaciones son pertinentes. Añadir emulador complejo exacto, circuito plano convencional con igual familia de puertas, y ablaciones de relevancia uniforme/fija/aprendida, fases fijas, registros distinguibles, memoria H apagada y agrupación no geométrica.

Las comparaciones deben compartir entradas, medidas permitidas, verificador, función de utilidad, acceso a datos y presupuesto de búsqueda. Una mezcla que solo mide D no puede compararse con un modelo coherente que obtiene variables de salida adicionales sin proporcionar un baseline clásico con la misma interfaz. Puede no emular las correlaciones; esa diferencia debe medirse y también compararse con un circuito cuántico sin geometría que sí pueda producirlas.

Separar cinco preguntas confirmatorias:

| Hipótesis reformulada | Evidencia de aceptación | Motivo para rechazar/revisar |
|---|---|---|
| RF-H1, fidelidad arquitectónica | Referencias tipadas, mediación y fronteras conformes | El modelo necesita saltarse H/hosts sin excepción documentada. |
| RF-H2, consistencia cuántica | SELECT, instrumento y lectura coinciden con álgebra | Suma no unitaria tratada como puerta, pérdida de traza o fase imposible en la medida. |
| RF-H3, aprendizaje | Mejora en tarea/splits congelados con coste e incertidumbre | Falla bajo presupuesto o solo mejora una métrica condicional con éxito decreciente. |
| RF-H4, aporte regional/geométrico | Efecto práctico de G/R/T frente a controles equivalentes | Control plano/hypergrafo iguala dentro del margen; utilidad no justifica sobrecoste. |
| RF-H5, valor del mecanismo cuántico | Mejora de frontera calidad/coste o capacidad pertinente con acceso equivalente | Ventaja aparente desaparece al contar preparación, descartes, oráculos o circuito directo. |

Estas RF-H revisan las preguntas de QCD; no heredan automáticamente la aceptación de H1–H5 de los protocolos clásicos o de D1. Separar validez, mérito empírico y ventaja computacional.

**Potencia y decisiones.** Piloto separado para estimar varianza, datos confirmatorios nuevos y tamaño suficiente para el efecto ND-11; inicializaciones anidadas por dataset/mundo, IC por grupos independientes y corrección de multiplicidad para contrastes confirmatorios. Repeticiones temporales no son nuevas tareas. Si el IC incluye mejora y perjuicio práctico, el resultado es inconcluso. Si excluye el mínimo de utilidad, abandonar esa hipótesis para la carga. Continuar solo el componente que aporte evidencia: puede resultar conveniente Trinity clásica, QCD sin H cuántica o un circuito ordinario sin ventaja geométrica.

### ND-19. Refinamiento del campo y de las operaciones

**Qué cambia.** Se conserva no afirmar límite continuo por aumentar K. Se separa refinamiento descriptivo de R, cambio de catálogo y refinamiento de un estado cuántico.

**Propuesta M/P.** Para R constante por celda y subdivisión, conservar m_k=Σ_(k′⊂k)m_k′. Si cada operación sigue siendo la misma, el reparto entre alias no debe aumentar su masa ni su recompensa por contarla varias veces. Si aparecen nuevas operaciones por resolver una región, cambió la familia de modelos: medir esa capacidad adicional.

Para una codificación cuántica de amplitudes constantes por área, la isometría J|k⟩=Σ_(k′⊂k)√(A_k′/A_k)|k′⟩ conserva norma. No implica que SELECT_f J=J SELECT_c: verificar la compatibilidad de operaciones, fases, controles y lectura. Dividir una referencia en dos alias con fases distintas puede cambiar una LCU aun cuando el campo R agregado sea idéntico; esa modificación no es refinamiento inocuo.

**Ejemplo.** Una referencia con masa 1 dividida en dos subregiones iguales con la misma U y fase conserva K_0=U si no hay otras alternativas. Dar a una fase π produce K_0=0 en el esquema balanceado: la descripción de R no basta para fijar la dinámica. Deben transportarse también semántica y coherencias.

**Alternativas/validación.** Interpolación clásica para visualizar R, mallas adaptativas entre episodios y familias discretas útiles son objetivos legítimos sin límite físico continuo. Para reclamar uno, especificar espacios, medida, dominios y operadores, convergencia de observables y coste. Aceptación inicial: conservación de masa exacta por construcción, discrepancia ≤1e-10 en refinamientos algebraicamente equivalentes y estabilidad científica predefinida en mallas distintas. Si cambia la utilidad por aliasado o número de operaciones, atribuirla a ese cambio y refutar la afirmación de equivalencia de resolución.

## 5. Comparación global de las opciones para las hijas

La referencia y la hija no son duplicados conceptuales. La referencia responde «qué operación puede participar y con qué vínculo»; H responde «cómo coordinar contribuciones, estado, versiones y devolución dentro de esta región». Pueden implementarse juntas o compilarse parte de sus funciones, sin que una sustituya automáticamente a la otra.

| Criterio | H clásica | H cuántica | H híbrida | Sin H en dinámica |
|---|---|---|---|---|
| Fidelidad inicial a D2 | Alta si coordina realmente | Requiere semántica nueva de registros, conservando D2 | Alta en la capa clásica; extensión explícita | Control no normativo si elimina mediación ordinaria |
| Ventana coherente | Circuito central sin mensajes que revelen ramas | V_H y entorno explícitos | Aísla preparación/evaluación de interacción coherente | Circuito plano de igual capacidad |
| Qué podría aportar | Reuso, responsabilidad, invalidación y coordinación regional | Servicio conjunto de datos entre progenitoras | Servicio selectivo con gestión clásica | Menor sobrecoste organizativo |
| Qué puede fallar | Duplicar lo que un grafo/cache plano hace más barato | Ruido, ancillas y tráfico de estado superiores al circuito directo | Coste y complejidad sin beneficio neto | Perder garantías/capacidad si no se restituyen en el control |
| Criterio de continuación | Servicio necesario o ahorro neto a calidad fija | Efecto funcional comprobado y coste competitivo | Beneficio localizado y repetible | Referencia de coste; adopción exige revisar arquitectura |

Una función puede ser arquitectónicamente importante sin dar aceleración. Si la justificación de H es certificación, encapsulamiento o responsabilidad, medir esa garantía frente a controles que también la implementen. No llamarla mejora de tiempo cuando solo cumple un contrato distinto.

## 6. Consistencia, conflictos y orden de implementación

### Decisiones anteriores que se mantienen, reinterpretan o retiran

| Elemento anterior | Estado en esta revisión |
|---|---|
| Identidades, contención, marcos, Tiers, generaciones y errata | Se mantienen. |
| Relevancia ≠ probabilidad ≠ amplitud ≠ utilidad | Se refuerza y formaliza mediante R,m,π,ρ y medida. |
| Medición final y actualización clásica entre ejecuciones | Se mantiene como primera opción; instrumentos intermedios requieren protocolo separado. |
| Paseo como núcleo definitivo recomendado | Se retira; queda como caso particular y evidencia algebraica histórica. |
| Referencia exclusivamente como puerto reversible | Se reemplaza por contrato tipado de participación. |
| H sin función computacional hasta habilitar transporte | Se corrige: D2 ya establece coordinación y estado propios. |
| Monedas por celda | Se mantienen como una familia, sin agotar el catálogo. |
| 4 esferas/16 amplitudes como tamaño principal | Se conserva para el paseo; ejemplo regional nuevo A,B,H con dimensión cuántica independiente. |
| Controles clásicos, emulación exacta, gradientes y costes completos | Se mantienen y amplían a mediación, workspace y verificación coherente. |

### Consistencia del candidato recomendado

El sistema es coherente si H coordina **antes/después** de una ventana cuántica sin observar las alternativas dentro de ella; las operaciones tienen firma y acceso controlado conocido; se declara qué se mide; y las actualizaciones de R/θ ocurren por observaciones y recompensa versionadas. Una referencia puede ser direccional y remota semánticamente sin que el estado cambie de posición geométrica. La geometría conserva su papel de admisibilidad, organización y contexto; su contribución a utilidad sigue siendo H.

Los siguientes conflictos bloquearían una implementación fiel: registrar la referencia realizada como mensaje clásico y simultáneamente exigir coherencia perfecta; normalizar una suma U_r sobre cada estado y llamarla unitaria; usar la etiqueta correcta como oráculo en test; devolver un mundo cuántico coherente después de haber medido sus datos sin declarar el instrumento; crear H solo para colorearla o añadirle un cúbit sin función; puentear fronteras de Tier mediante una referencia no autorizada.

### Secuencia recomendada y puertas de salida

1. **Semántica y contratos:** ND-01–04 y versión inicial ND-11/13/15/17. Ratificar catálogo de referencias, mediación ordinaria, correspondencia R→participación y función de lectura; conservar abiertas las opciones matemáticas.
2. **Oráculos comparables:** ND-05–09. Implementar selección/mezcla y control coherente con salida conjunta sobre A,B,H; verificar la igualdad marginal y los casos que suprimen interferencia. Si falla fidelidad o álgebra, no avanzar por añadir tamaño.
3. **Aprendizaje acotado:** ND-12–14 y ND-16. Separar fases, pesos y estimación de relevancia; T0 con control Fourier/circuito plano, recompensa y gradientes correctos. Mejorar T0 no valida H regional.
4. **Necesidad de coordinación:** ND-10/11/17/18, T1 con cooperación repetida. Comparar H clásica y coordinador plano con misma función, caché y garantías. Adoptar activación selectiva si los costes de H solo se amortizan en ciertos contextos.
5. **Extensiones justificadas:** H cuántica/híbrida B/C, generadores conjuntos o amplificación únicamente cuando exista servicio/verificador y la comparación previa lo justifique. Comparar siempre con su circuito directo equivalente.
6. **Recursividad y resolución:** mundos múltiples y ND-19, presupuestos de crecimiento, pruebas entre Tiers y estudio de escalas. Hardware solo con contrato de recursos y pregunta científica concreta.

ND-10 tiene ahora dos ramas: coordinación intramundo puede evaluarse desde el inicio; la composición coherente entre Tiers depende de contratos de subrutina posteriores. ND-11 se define antes de elegir tareas confirmatorias; ND-18 aporta la evidencia después. Esa diferencia entre dependencias de diseño y validación evita el ciclo aparente de la agenda anterior.

### Qué podría requerir extensión o abandono

- **Extensión:** una nube con fases necesita información adicional a R; R no permite recuperarlas.
- **Revisión:** si la lectura final solo depende de D y el plan solo usa SELECT más recombinación local de C, las fases no sirven para esa tarea; cambiar la medida con justificación o conservar la mezcla clásica.
- **Abandono acotado:** si postselección mejora calidad condicionada pero pierde en utilidad por intento/coste, retirar esa variante para la carga.
- **Revisión arquitectónica basada en evidencia:** si las funciones de H se emulan con iguales garantías y menor coste en un hipergrafo plano, conservar los conceptos de responsabilidad cuando sean útiles y reconsiderar su realización como entidad activa persistente.
- **Abandono de una afirmación:** si coordenadas/recursión no cambian operaciones ni costes frente al control equivalente, no atribuirles la mejora; el resultado puede ser un circuito variacional ordinario útil.
- **Pendiente:** no existe aún una tarea que demuestre ventaja propia de G/R/T/Q ni un mapeo físico de toda la arquitectura. La coherencia matemática no decide estas cuestiones.

## 7. Fundamentos científicos externos

Fuentes primarias consultadas para distinguir mecanismos conocidos de las hipótesis Trinity. Las fórmulas finitas del informe se derivan de los contratos escritos y se contrastan con el paquete acompañante; ningún resultado publicado se transfiere como validación empírica de Trinity.

- **F1 — Combinación de operaciones.** Childs, A. M. y Wiebe, N. (2012). *Hamiltonian Simulation Using Linear Combinations of Unitary Operations*. [Manuscrito primario](https://arxiv.org/abs/1202.5822). Fundamenta estudiar LCU y sus requisitos; no implica que cualquier suma ponderada sea una unitaria determinista.
- **F2 — Amplificación.** Brassard, G., Høyer, P., Mosca, M. y Tapp, A. (2000/2002). *Quantum Amplitude Amplification and Estimation*. [Trabajo primario](https://arxiv.org/abs/quant-ph/0005055). Ahorro cuadrático de llamadas bajo preparación/inversa y predicado de éxito disponibles. No promete menor tiempo total para esta arquitectura.
- **F3 — Acceso controlado.** Araújo, M., Feix, A., Costa, F. y Brukner, Č. (2014). *Quantum circuits cannot control unknown operations*. [Manuscrito primario](https://arxiv.org/abs/1309.7976). Limita el control de una caja negra completamente desconocida; implementaciones físicas con información/estructura adicional pueden permitirlo. No se usa como prohibición universal de control cuántico.
- **F4 — Canales e implementación.** Abbott, A. A., Wechs, J., Horsman, D., Mhalla, M. y Branciard, C. (2020). *Communication through coherent control of quantum channels*. [Trabajo primario](https://arxiv.org/abs/1810.09826). Muestra por qué la descripción aislada del canal no basta para caracterizar su control coherente; el entorno/realización importa. No exige quantum switch para el modelo aquí propuesto.
- **F5 — Gradientes.** Wierichs, D., Izaac, J., Wang, C. y Lin, C. Y.-Y. (2022). *General parameter-shift rules for quantum gradients*. [Trabajo primario](https://arxiv.org/abs/2107.12390). Derivadas vinculadas a estructura de frecuencias y recursos; justifica revisar generadores y apariciones compartidas. No garantiza entrenabilidad.
- **F6 — Recompensa clásica.** Williams, R. J. (1992). *Simple statistical gradient-following algorithms for connectionist reinforcement learning*. Machine Learning 8, 229–256. [Artículo primario](https://people.cs.umass.edu/~barto/courses/cs687/williams92simple.pdf). Fundamenta el control de selección estocástica por recompensa; no asigna un identificador clásico a ramas coherentes no medidas.

## 8. Evidencia reproducible de esta revisión

Paquete: [verificador](../artifacts/qcd_reformulation_v0_2/verify_reformulation.py), [instancia](../artifacts/qcd_reformulation_v0_2/example.json), [informe numérico](../artifacts/qcd_reformulation_v0_2/report.json), [procedencia y hashes](../artifacts/qcd_reformulation_v0_2/provenance.json). Ejecución desde la raíz:

```powershell
.venv\Scripts\python.exe artifacts/qcd_reformulation_v0_2/verify_reformulation.py
```

Comprueba: contención y direcciones regionales; conservación de relevancia; máscara previa a normalización; circuito unitario de referencias; bloques Kraus completos; igualdad de marginal de datos con mezcla; correlación de paridad sensible a fase; éxito condicionado y denominadores; cancelación de fases de preparación; pérdida de interferencia por marcas; dependencia de fase de implementación; suma no unitaria y éxito cero; servicio regional de fase conjunta con ancilla limpia; aliasado bajo refinamiento; fórmula de amplificación; derivada y ajuste determinista de una función sinusoidal conocida.

La regresión sintética es un **test de derivada y realizabilidad**, con probabilidades docentes exactas y una rejilla desplazada de evaluación. No es T0/T1 confirmatorio, no utiliza shots ni ruido y no valida generalización estadística ni eficiencia. El ejemplo con amplificación usa un predicado de paridad trivial ya conocido: no resuelve un problema de recompensa desconocida.

El paquete es regenerable: el script actualiza solo sus JSON hermanos. No se modifican los artefactos anteriores ni los motores. La revisión se entrega como propuesta evaluable; la adopción de un mecanismo y el cierre de las 19 necesidades requieren contratos ratificados y experimentos posteriores.

### Resultado de las comprobaciones locales

- **102 comprobaciones del verificador aprobadas**, con discrepancia máxima inferior a **3.59×10⁻¹²** entre las cantidades contrastadas. El JSON conserva la tolerancia propia de cada prueba.
- **78 pruebas existentes aprobadas** mediante `python -m pytest tests/test_crc.py tests/test_recursion.py tests/test_structure.py -q`: regresión focalizada de relevancia, generación y estructura, no suite completa ni validación de QCD.
- Ajuste sintético conocido: pérdida final aproximadamente **5.68×10⁻²⁰**; confirma que el pequeño circuito y su derivada representan esa función, sin constituir evidencia de ventaja, de coordinación regional implementada o de generalización sobre una población desconocida.
- Ruff y formato comprobados para el verificador acompañante. Las ventajas de G/R/T/Q y los ensayos T0/T1 confirmatorios permanecen pendientes.
