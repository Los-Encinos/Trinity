---
title: "Trinity"
subtitle: "Sistema inteligente de variables independientes y dependientes"
author: "Germán Uriel Evangelista Martínez · Oved Alvarado Arvizu"
date: "23 de octubre de 2026"
lang: es-MX
---

**Especificación propuesta · SID v0.1**

**Condición documental.** Extensión de diseño para revisión de los autores. Este documento formaliza una propuesta; no acredita implementación, aprendizaje, rendimiento ni adopción de reglas nuevas. Su numeración es propia y no sustituye las versiones de los documentos base. La autoría indicada corresponde al proyecto; el contenido nuevo queda sujeto a su revisión.

**Tesis.** Trinity debe conocer qué información necesita cada resultado, en qué revisión se obtuvo y por qué canales puede circular. La geometría determina dónde es admisible organizar cooperación; el sistema de dependencias determina qué datos exige esa cooperación y cuándo su resultado sigue siendo válido.

## 1. Alcance y compatibilidad documental

La arquitectura recursiva ya define módulos con estado, mundos encapsulados, cooperación entre pares mediante hijas regionales, resultados versionados y un criterio contractual de finalización. También deja abiertos la representación funcional de estados, la resolución de dependencias circulares y detalles de concurrencia. SID propone contratos concretos para esa capa pendiente [R2, §§3.4, 7, 10.3, 13.3 y 14].

Se emplean las marcas **[H] heredado**, para reglas de los documentos base; **[P] propuesto**, para decisiones de SID; **[D] pendiente**, para opciones no cerradas; y **[V] por verificar**, para propiedades que requieren prueba o medición. Una regla heredada conserva el estado que tenía en su fuente: heredar una propuesta no la convierte en acuerdo.

**[H]** Se conservan geometría inmutable de módulos existentes, pertenencia primaria a un mundo, diferencia entre Tier y generación, genealogía independiente de comunicación y entrega entre mundos por la envolvente inmediata [R2, §14.7]. **[P]** Todas las reglas normativas nuevas de este documento son propuestas de SID, incluso cuando se expresan con «debe».

El perfil inicial es una capa clásica de control y metadatos. Puede gestionar parámetros de simulaciones cuánticas, pero no interpreta un estado cuántico desconocido como un valor clásico libremente copiable. La propuesta cuántica original y la arquitectura de comportamiento tienen alcances distintos [R1, §§4–8; R2, §16.3].

## 2. Qué significa independencia

**Definición 1. Contexto de evaluación.** Sea \(C=(W,T,e,p)\), donde \(W\) es un mundo, \(T\) una tarea, \(e\) una época de evaluación y \(p\) la revisión del plan. La época fija un conjunto coherente de entradas; el plan fija operadores, dependencias, contratos y responsabilidades. Una revisión del plan no es una generación geométrica.

**Definición 2. Variable independiente local.** Una variable es independiente en \(C\) si su valor lo suministra una fuente autorizada y el plan local no contiene una regla que lo derive de otras variables locales. Se escribe \(x\in I_C\).

**Definición 3. Variable dependiente.** Una variable \(y\) es dependiente en \(C\) cuando un operador declarado determina su valor a partir de entradas identificadas:

\[
y=f_y(x_1,\ldots,x_k;\theta_y),\qquad D_C(y)=\{x_1,\ldots,x_k\}.
\]

Los parámetros \(\theta_y\) deben ser entradas versionadas o parte de la revisión del operador. Un generador aleatorio requiere semilla y estado reproducible; el tiempo, los archivos externos y el estado persistente deben aparecer como entradas explícitas si influyen en el resultado.

**Principio 1. Relatividad del papel.** Una salida calculada por el mundo superior puede entrar al mundo interior como dato independiente local. Su procedencia exterior se conserva en un enlace de importación. Así, independencia local no implica independencia global, estadística ni causal en un experimento físico.

La clasificación es contractual, no una propiedad de la esfera. Una misma esfera puede producir varias variables, consumir otras y cambiar de tarea. La adaptación del ejecutor no altera silenciosamente la definición de las variables.

### 2.1. Clasificaciones complementarias

| Dimensión | Valores propuestos | Pregunta que responde |
|---|---|---|
| Papel en el contexto | entrada, derivada | ¿De dónde viene su valor? |
| Persistencia | constante del plan, mutable por época | ¿Cuándo puede cambiar? |
| Exposición | privada, exportada, importada | ¿Qué frontera puede atravesar? |
| Representación | escalar, vector, tensor, campo, objeto tipado | ¿Qué tipo de dato contiene? |

Una constante es una entrada fijada por el contrato o un parámetro del operador, no una tercera forma de dependencia. Una importación es una entrada en el contexto receptor y conserva dependencia de procedencia fuera de él. Ningún valor se convierte en entrada autorizada solo porque su productor falle.

## 3. Contrato de variable y definición computacional

**[P]** Cada variable posee identidad estable dentro de su ámbito. El valor y la revisión son registros separados de su definición. Los identificadores de módulos y variables no son intercambiables.

```text
VariableDefinition {
  variable_id, world_id, task_id
  name, value_type, shape, unit, domain
  role: input | derived
  authority_id                 # autoridad lógica de publicación
  visibility, plan_revision
  definition_id?               # obligatorio para una derivada
  import_binding?              # procedencia exterior, si existe
}
```

```text
Derivation {
  definition_id, operator_id, operator_revision
  output_variable_ids
  required_inputs, guarded_inputs
  validation_contract, execution_profile
}
```

```text
ValueRecord {
  variable_id, value_revision, value_or_reference
  epoch_id, plan_revision, producer_id
  input_manifest, operator_revision
  validation_record, record_status
}
```

El dominio expresa restricciones como positividad, finitud o límites admisibles. Las unidades forman parte del tipo semántico: no se suma una energía con una longitud sin una transformación declarada. Las conversiones tienen operador y revisión propios.

La autoridad lógica admite una sola publicación aceptada por variable y época. Puede delegar ejecución y usar réplicas; varias réplicas no adquieren permiso para sobrescribir el mismo registro sin arbitraje. El ejecutor físico puede variar entre épocas sin cambiar la identidad del resultado.

**[P]** Un operador con varias salidas publica un lote atómico cuando el contrato exige coherencia entre ellas. Una salida no se valida mediante la mera existencia de las demás. Para operadores con efectos externos, SID no promete caché ni ejecución exactamente una vez; el perfil inicial acepta operadores puros o efectos explícitamente idempotentes.

## 4. Modelo de dependencias y separación de relaciones

Para un contexto finito se propone un hipergrafo dirigido:

\[
\mathcal D_C=(\mathcal V_C,\mathcal F_C),\qquad
\mathcal F_C\ni(D(f),O(f),f),
\]

donde \(D(f)\) es el conjunto de entradas y \(O(f)\) el conjunto de salidas del operador. El hiperarco conserva que una operación requiere una tupla completa; varias aristas binarias no sustituyen su semántica conjunta. Para ordenación y detección de ciclos se utiliza la proyección \(x\to y\) para toda entrada \(x\) y salida \(y\) del mismo operador.

| Objeto | Describe | No determina por sí solo |
|---|---|---|
| Geometría \(\Gamma\) | centros, radios y contención | dependencia entre valores |
| Genealogía \(\mathsf P\) | nacimiento de hijas regionales | autorización de lectura |
| Mundos \(\mathsf W\) | pertenencia y responsabilidad | operador de una variable |
| Comunicación \(\mathsf E\) | enlaces y sesiones utilizables | necesidad matemática de un dato |
| Dependencias \(\mathcal D\) | entradas necesarias para salidas | existencia de una ruta válida |
| Asignación \(\mu_C\) | ejecutor de cada operador | autoridad para cambiar la fórmula |

**Principio 2. Dependencia y transporte.** Si \(x\to y\), el cálculo de \(y\) requiere una revisión admisible de \(x\). Esto no crea un canal directo entre sus módulos. La ejecución necesita, además, una ruta autorizada compatible con la arquitectura.

En el perfil inicial, un operador entre pares solo se asigna cuando su intercambio puede realizarse mediante una hija regional existente y autorizada, o cuando se crea una hija admisible conforme a [R2, §§7.3 y 11]. Si no existe una ruta definida, se declara `BLOCKED_ROUTE` y se informa a la envolvente. La notificación no autoriza transportar datos por un atajo ni resuelve la conectividad pendiente del documento base.

## 5. Fronteras, encapsulamiento y procedencia

Una variable privada pertenece a su mundo. Para exponerla, la envolvente publica un puerto con tipo, revisión, contrato y permisos. La importación en el mundo receptor crea un identificador local y un vínculo hacia el registro exportado:

\[
x_{\mathrm{local}}^{(r)}
\longleftrightarrow
(\text{puerto exterior},\text{revisión exportada},\text{transformación}).
\]

El mundo receptor trata ese puerto como entrada local, sin inspeccionar sus dependencias internas. El mundo emisor conserva su manifiesto interno y entrega una referencia de procedencia suficiente para auditoría. Si aplica una compresión o proyección, la transformación se registra; no se supone igualdad entre la representación interna y la exportada.

Una actualización exterior llega como una nueva entrada por la envolvente inmediata, y puede abrir otra época interior. No se suscribe un módulo profundo directamente a una variable del Tier superior distante. La dirección de los valores sigue las fronteras de responsabilidad existentes.

**[P]** La expansión conceptual de los vínculos de importación debe conservar las dependencias exteriores. Un ciclo no desaparece al ocultarlo detrás de un puerto. Si atraviesa varios mundos, su tratamiento exige un contrato coordinado por el ancestro común responsable; mientras no exista, el plan se rechaza como ciclo no soportado.

## 6. Épocas, revisiones y validez

Cada época fija un manifiesto de entradas fuente:

\[
\Sigma_e=\{(x,r_e(x)):x\in I_C\}.
\]

No se exige un reloj global: la envolvente responsable fija las revisiones elegidas para la tarea y conserva su relación con los puertos externos. «Coherente» significa que el conjunto satisface el contrato, incluyendo restricciones de causalidad entre entradas cuando existan; no equivale a elegir independientemente la última revisión de cada puerto.

Para cada valor derivado se registra un manifiesto de lecturas:

\[
L_y=\bigl(p,\operatorname{oprev}(y),
\{(x,r(x)):x\in D_{\mathrm{activo}}(y)\}\bigr).
\]

**Definición 4. Validez relativa.** Un registro de \(y\) es válido para una demanda de la época \(e\) si su operador y contrato coinciden, sus entradas registradas son admisibles para \(\Sigma_e\), los registros derivados de esas entradas son válidos recursivamente y su validación fue satisfactoria. Su validación no implica que sea la revisión más reciente en otro contexto.

Un cambio de entrada no borra resultados históricos. Hace que ciertos registros dejen de satisfacer demandas posteriores. Una época fijada puede terminar con sus revisiones originales; una demanda `LATEST` debe cancelarse y abrir otra época, o comprobar de nuevo el manifiesto al publicar según una política explícita.

**[P]** El perfil inicial utiliza épocas fijadas y publicación serializada por la autoridad de la variable. Antes de aceptar un resultado se comprueban época activa, revisión de plan, intento vigente y manifiesto de lecturas. Un resultado tardío de una época cancelada se conserva como histórico si interesa, pero no se incorpora a la época nueva.

### 6.1. Estados sin ambigüedad

Los registros publicados son inmutables y llevan aceptación o rechazo de validación. El trabajo pendiente usa estados separados: `MISSING`, `DIRTY`, `WAITING`, `READY`, `RUNNING`, `VALIDATING`, `VALID`, `FAILED` y `CANCELLED`. `DIRTY` expresa que aún no hay un registro utilizable para la demanda; no modifica el registro histórico.

`WAITING` incluye causa identificada: entradas pendientes, ruta bloqueada o recursos insuficientes. Solo se declara `VALID` después de validar y publicar. La tarea global se completa únicamente cuando el criterio \(\kappa_T\) acepta sus salidas y evidencias, conforme a [R2, §10].

## 7. Propagación selectiva y reutilización

Sea \(S\) el conjunto de entradas modificadas respecto de una época anterior. El cierre de alcanzabilidad es:

\[
\operatorname{Affected}(S)=S\cup
\{y:\exists x\in S\text{ con un camino }x\leadsto y\}.
\]

Esta región es una cota conservadora del trabajo potencialmente afectado, no una orden de ejecutar todos sus nodos. Para las salidas solicitadas \(Q\), se calcula además la clausura de requisitos \(\operatorname{Required}(Q)\). El planificador prioriza la intersección afectada y requerida; también calcula cualquier requisito que falte aunque ninguna entrada haya cambiado.

**[P]** La reutilización exacta exige igualdad de la firma de evaluación: operador, entradas, parámetros y contrato. En el perfil inicial, cualquier cambio de plan invalida la reutilización salvo equivalencia certificada entre planes. Coincidir en el valor numérico sin revisar procedencia no basta para declarar igualdad semántica.

Una caché puede indexar esa firma con un resumen criptográfico, pero la corrección se define por igualdad de los datos canónicos, no por suponer imposible una colisión. Si se usa un índice resumido, debe existir comprobación suficiente del registro recuperado.

Cuando un cambio produce el mismo resultado observable, SID puede detener propagación adicional solo si el contrato permite equivalencia por valor y conserva la nueva procedencia. Los operadores sensibles a revisión, tiempo o historial deben declarar esos elementos como entradas; no pueden usar esta reducción automáticamente.

### 7.1. Dependencias condicionadas

Para \(y=\operatorname{if}(b,f(x),g(z))\), la guarda \(b\) siempre es dependencia. El plan registra las dependencias potenciales de ambas ramas; una ejecución certifica las lecturas de la rama activa. Si cambia la guarda, se invalida la selección anterior y se calcula la nueva clausura antes de publicar.

El perfil mínimo usa el conjunto potencial conservador. La optimización de ramas activas es una extensión que debe probar ausencia de lecturas ocultas. El usuario u operador no puede omitir una entrada necesaria para mejorar artificialmente el ahorro declarado.

## 8. Planificación inteligente con límites explícitos

En SID, «inteligente» designa adaptación a información de ejecución observable: demanda, disponibilidad de entradas, ruta, carga, costes medidos y presupuesto. No exige una red neuronal ni atribuye aprendizaje a la geometría.

El conjunto de operadores ejecutables es:

\[
\mathcal R_e=\{f:\operatorname{requerido}(f)\land
\operatorname{entradasValidas}_e(f)\land
\operatorname{rutaAutorizada}(f)\land
\operatorname{presupuesto}(f)\}.
\]

La decisión tiene dos etapas. Primero se filtra por corrección, permisos y admisibilidad. Después se selecciona entre candidatos válidos. Una política de referencia determinista prioriza: trabajo necesario para desbloquear una salida, plazo más cercano, menor coste estimado total y desempate por identificador. El envejecimiento de solicitudes evita postergaciones cuando el presupuesto y las dependencias permiten progresar.

Si hay varios ejecutores compatibles, se compara:

\[
\widehat C(f,M)=\widehat C_{\mathrm{cálculo}}+
\widehat C_{\mathrm{comunicación}}+
\widehat C_{\mathrm{espera}}+\widehat C_{\mathrm{gestión}}.
\]

Los sumandos deben expresarse en una unidad común, por ejemplo tiempo estimado, o convertirse mediante una política documentada. Para tareas nuevas se usa una estimación declarada y conservadora; no se inventan mediciones. Las observaciones posteriores pueden actualizar promedios por tipo y tamaño de trabajo, registrando versión y número de muestras del estimador.

La política puede cambiar orden, ejecutor o ruta entre alternativas autorizadas. Cambiar fórmula, tolerancia, significado de peso o conjunto de dependencias requiere nueva revisión contractual. La relevancia heurística nunca permite descartar una entrada obligatoria.

**[P]** El perfil v0.1 intenta reutilizar capacidad antes de solicitar crecimiento. Una solicitud de nueva hija o mundo interior identifica el bloqueo que pretende resolver, su coste y presupuesto. La aprobación geométrica sigue siendo externa al planificador de variables. La creación de más esferas no garantiza resolver una dependencia ni un cuello de botella.

## 9. Ciclos de dependencia y evolución temporal

La genealogía puede ser acíclica aunque las variables formen un ciclo. SID distingue tres casos.

### 9.1. Recurrencia con retardo

Una regla \(s_{k+1}=F(s_k,u_k)\) consume una revisión anterior de estado y produce otra. Al desplegar los índices temporales, las dependencias avanzan hacia el futuro. Se exige estado inicial, regla de paso, orden de entradas y condición de detención. No se trata como ecuación instantánea circular.

### 9.2. Sistema simultáneo autorizado

Un componente fuertemente conexo sin retardo debe declararse como grupo de solución:

\[
\mathbf z=F(\mathbf z;\mathbf u).
\]

El grupo requiere inicialización, método, orden de actualización, tolerancias con unidades, máximo de iteraciones y presupuesto. El plan de grupos resultante debe ser acíclico. Un coordinador de grupo controla el protocolo; si el grupo ocupa varios mundos, se aplica el contrato de frontera de la sección 5.

Una posible regla de aceptación exige simultáneamente:

\[
\|F(\mathbf z_k;\mathbf u)-\mathbf z_k\|\le\varepsilon_r,
\qquad
\|\mathbf z_k-\mathbf z_{k-1}\|\le\varepsilon_\Delta,
\]

además de las restricciones del problema. Para magnitudes heterogéneas se usan escalas declaradas por componente. Un incremento pequeño aislado no certifica que se resuelvan las ecuaciones. Las salidas del grupo se publican como lote coherente.

**Ejemplo de solución.** Para valores adimensionales, sean \(x=(u+y)/2\) e \(y=(v+x)/2\), con \(u=6\) y \(v=3\). La solución es \(x=5\), \(y=4\). La iteración de Jacobi usa el par completo anterior en ambas ecuaciones. Su aplicación tiene constante de Lipschitz \(1/2\) en norma infinito, por lo que contrae las distancias; este argumento vale para este ejemplo, no para todo operador de Trinity. Aun aquí se registra el residuo final.

### 9.3. Ciclo no autorizado

Un ciclo instantáneo sin grupo de solución se rechaza al compilar el plan. Un tiempo de espera agotado no resuelve las ecuaciones. Si un grupo diverge o agota presupuesto, termina con fallo identificable y sus iterados no se presentan como solución validada.

## 10. Mensajería, concurrencia y desvinculación

SID extiende el contenido de los mensajes existentes, sin exigir en v0.1 nuevos tipos de transporte. La lista base se toma de [R2, §7.4], no de una implementación presupuesta.

| Mensaje base | Contenido propuesto de SID |
|---|---|
| `TASK_ASSIGN` | plan, época, puertos, salidas y criterio de cierre |
| `WORK_REQUEST` | operador o revisión faltante y correlación |
| `CONTRIBUTION` | referencia de valor, revisión y manifiesto pertinente |
| `REGIONAL_RESULT` | salida regional, entradas consumidas y validación |
| `LOCAL_RESULT` / `WORLD_RESULT` | exportaciones consolidadas y procedencia |
| `PROGRESS` | causa de espera o petición de revisión vigente |
| `RESOURCE_REQUEST` | recurso solicitado y bloqueo que resolvería |
| `UNSUBSCRIBE` | vínculo y ámbito que se suspenden |
| `ERROR` / `CANCEL` | causa, intento y época afectados |

Cada carga incluye `epoch_id`, `plan_revision`, `operation_id`, `attempt_id` y referencias de revisión, además del sobre base. Un cambio de época se anuncia por un nuevo encargo o una notificación `PROGRESS` tipada; esta no sobreescribe valores por sí misma. El registro responsable conserva el cambio para que los consumidores lo recuperen tras reconectar.

**[P]** Se admite entrega repetida con deduplicación de mensajes y aceptación idempotente de resultados. Se distingue el identificador del mensaje del identificador de operación: un reintento con nuevo mensaje no obtiene una segunda publicación válida. La aceptación y el registro de deduplicación deben ser atómicos en el ámbito del coordinador.

El perfil inicial no promete recuperación durable tras caída de proceso. Una extensión durable requiere persistencia transaccional de registros, deduplicación y eventos pendientes de entrega. Ese mecanismo queda **[D]**; no debe confundirse una prueba en memoria con tolerancia completa a fallos.

### 10.1. Qué ocurre cuando una fuente se retira

Suspender A–H no borra \(A\in P(H)\), no destruye H y no elimina una dependencia matemática. Si una contribución de A ya fue aceptada para la época fijada, se conserva conforme al contrato. Si falta o se necesita otra revisión, las operaciones que la requieren esperan o fallan con causa.

La coordinadora no retira a A del operador para aparentar una respuesta completa. Un operador alternativo que use solo B y C necesita una definición distinta o una modalidad parcial previamente autorizada. Los vínculos B–H y C–H permanecen operativos; las tareas que no requieren a A pueden continuar.

Un resultado parcial debe indicar variables omitidas, supuestos y garantía aplicable. Si el contrato exige suma exacta de tres contribuciones, dos contribuciones no bastan aunque ambos canales sigan activos.

## 11. Caso operacional: balance de energía con cambios locales

Se considera un modelo clásico ideal con masa constante durante cada evaluación, campo gravitatorio uniforme y sin disipación. El propósito es mostrar dependencias y circulación; no demostrar una ventaja de rendimiento.

La envolvente P alberga A y B en Tier 1. A y B tienen radios 1 y centros \((-0.5,0,0)\) y \((0.5,0,0)\). Su hija regional H tiene centro \((0,0,0)\), radio \(0.25\) y el mismo Tier. Una envolvente P de radio 2 en el origen contiene las tres bolas. Para ambas progenitoras, \(0.5+0.25\le1\); por tanto H satisface la contención. La generación regional aumenta sin cambiar Tier.

| Variable | Definición | Responsable de cálculo | Entradas |
|---|---|---|---|
| \(m,v,h,g\) | datos de la época | puertos de P | fuentes autorizadas |
| \(K\) | \(mv^2/2\) | A | \(m,v\) |
| \(U\) | \(mgh\) | B | \(m,g,h\) |
| \(E\) | \(K+U\) | H | \(K,U\) |

P asigna las subtareas y entrega las entradas pertinentes. A y B calculan, opcionalmente usando mundos interiores. Sus resultados llegan a H mediante `CONTRIBUTION`. H comprueba que K y U pertenecen a una combinación coherente de masa y revisiones, calcula E y comunica el resultado conforme al contrato. H puede reportarlo a P como miembro de su mundo, sin saltar una frontera.

### 11.1. Primera época

Con \(m=2\,\mathrm{kg}\), \(v=3\,\mathrm{m/s}\), \(h=4\,\mathrm m\) y \(g=10\,\mathrm{m/s^2}\):

\[
K=9\,\mathrm J,\qquad U=80\,\mathrm J,\qquad E=89\,\mathrm J.
\]

### 11.2. Cambio de velocidad

Si únicamente \(v\) cambia a \(4\,\mathrm{m/s}\), P abre otra época manteniendo las revisiones de masa, altura y gravedad. A calcula \(K=16\,\mathrm J\); B reutiliza \(U=80\,\mathrm J\), porque su firma permanece admisible; H calcula \(E=96\,\mathrm J\). El nuevo manifiesto de E referencia K actualizado y el registro reutilizado de U. Compartir una época de demanda no obliga a recrear físicamente todas las entradas derivadas.

### 11.3. Cambio de masa y protección contra mezcla

Si después cambia \(m\) a \(3\,\mathrm{kg}\), conservando \(v=4\,\mathrm{m/s}\), ambos cálculos se afectan: \(K=24\,\mathrm J\), \(U=120\,\mathrm J\) y \(E=144\,\mathrm J\). H debe rechazar el par K nuevo con U de masa anterior, aunque U haya superado su validación en una época previa.

Si se modifica una entrada no conectada a K, U o E, no se recalcula este balance. Esa selectividad es la utilidad funcional propuesta: propagar por necesidad demostrada y conservar coherencia. El coste total de mantenerla sigue pendiente de medición.

### 11.4. Recursividad del mismo caso

Si A delega K a su mundo Tier 2, masa y velocidad son entradas independientes locales allí. K es salida dependiente de ese subproblema; tras consolidarla, A la exporta hacia H en Tier 1. H conoce el puerto de K y su procedencia, sin recibir todas las operaciones Tier 2.

## 12. Algoritmo de referencia

```text
EVALUAR(W, T, plan, entradas_fijadas, salidas):
  validar tipos, unidades, autoridades y puertos
  validar operadores y dependencias completas
  detectar componentes fuertemente conexos
  rechazar ciclos instantáneos sin contrato de solución
  verificar rutas o registrar bloqueos explícitos
  abrir época e con plan y manifiesto de fuentes
  calcular clausura requerida por las salidas
  recuperar registros reutilizables y validar sus firmas
  poner requisitos ausentes en espera o listos según entradas

  mientras no se cumpla cierre, fallo o presupuesto:
    procesar eventos de la época con deduplicación
    identificar operadores o grupos listos
    seleccionar ejecutor autorizado según política vigente
    capturar manifiesto de lecturas y asignar intento
    ejecutar sobre esas revisiones fijadas
    validar salida y evidencia
    publicar atómicamente si época, plan e intento siguen activos
    despertar consumidores pertinentes
    registrar fallos y resolverlos dentro del contrato

  devolver resultados con época, revisiones y validación
```

Si no hay trabajo listo y faltan salidas, el coordinador distingue espera externa de bloqueo definitivo. Toda espera externa tiene límite o señal de cancelación. La ausencia de operadores listos no equivale a finalización.

## 13. Invariantes y propiedades delimitadas

**SID-01. Identidad contextual.** Toda variable tiene ámbito e identidad; nombres iguales no fusionan variables de tareas distintas.

**SID-02. Lecturas completas.** Toda influencia sobre un operador aparece en entradas, parámetros versionados o estado explícito.

**SID-03. Publicación responsable.** Toda revisión aceptada tiene autoridad, ejecutor, manifiesto y evidencia identificables.

**SID-04. Coherencia de evaluación.** Ningún resultado satisface una época con revisiones incompatibles con su manifiesto fuente.

**SID-05. Integridad de dependencias.** Una política de prioridad, caché o desconexión no elimina requisitos obligatorios.

**SID-06. Fronteras preservadas.** Toda importación y exportación atraviesa las interfaces admitidas por su mundo.

**SID-07. Geometría preservada.** Asignar o replanificar variables no mueve esferas ni altera su genealogía.

**SID-08. Ciclos explícitos.** Todo ciclo instantáneo ejecutado pertenece a un grupo con método y criterio de salida declarados.

**SID-09. Historia inmutable.** Una actualización crea revisiones y demandas nuevas; no reescribe la evidencia de resultados anteriores.

**SID-10. Cierre contractual.** Una salida parcial o un iterado no validado no se presenta como solución completa.

**Proposición 1. Corrección composicional en un plan acíclico.** Sea un plan finito con operadores puros deterministas, fuentes fijadas, lecturas completas y sin ciclos instantáneos. Si cada operador se ejecuta correctamente sobre las revisiones declaradas y las publicaciones respetan SID-04, cada salida obtenida coincide con la composición de esos operadores sobre las entradas fijadas, bajo la semántica numérica declarada.

**Justificación.** En un orden topológico, las entradas fuente coinciden con el manifiesto. Si las entradas de un operador coinciden con sus valores de composición, su ejecución correcta produce la salida correspondiente. La inducción sobre el orden cubre el plan. No prueba que la fórmula modele correctamente un fenómeno físico ni que los errores de redondeo estén acotados sin un contrato numérico adicional.

**Proposición 2. Suficiencia conservadora de la invalidación.** Bajo las mismas hipótesis y un plan sin cambios, modificar fuentes en S solo puede modificar valores de su clausura de alcanzabilidad. Fuera de ella, ningún operador depende directa ni transitivamente de S.

**Justificación.** Un nodo ajeno a la clausura no recibe entradas desde S ni desde un descendiente de S; por determinismo y ausencia de lecturas ocultas conserva el mismo valor. La proposición permite limitar invalidación; no garantiza ahorro de tiempo, porque mantener el índice también cuesta.

## 14. Verificación propuesta y criterios de evaluación

La siguiente matriz define pruebas futuras; no es un informe de pruebas ejecutadas.

| Caso | Comprobación exigida |
|---|---|
| Entrada local importada | se clasifica localmente y conserva origen exterior |
| Cadena y bifurcación | ejecuta solo con requisitos disponibles y reúne todas las ramas |
| Velocidad del ejemplo | K y E se actualizan; U se reutiliza con manifiesto válido |
| Masa del ejemplo | rechaza mezclar K nuevo con U anterior |
| Cambio durante ejecución | un intento cancelado no publica en la época sucesora |
| Duplicado y reintento | una operación obtiene una sola aceptación efectiva |
| Fuente desconectada | conserva genealogía y no suprime el requisito faltante |
| Ruta ausente | declara bloqueo sin crear enlaces ficticios |
| Cambio de guarda | reconstruye requisitos antes de aceptar otra rama |
| Ciclo instantáneo | rechaza el no autorizado; valida residuo del autorizado |
| Recurrencia temporal | exige estado inicial y consume la revisión anterior |
| Cruce entre mundos | exporta por envolvente y conserva revisión del puerto |
| Cambio de operador | impide reutilizar una salida con firma antigua |
| Magnitudes incompatibles | rechaza composición de tipos o unidades inválidas |

**[V]** Para evaluar utilidad, comparar al menos: recomputación completa con los mismos operadores; ejecución incremental mediante un DAG convencional; y SID sobre la organización de Trinity. Todos usan idénticas entradas, criterios numéricos, recursos y política de caché cuando corresponda. Así se separa el beneficio de la incrementalidad del posible aporte de la organización geométrica.

Registrar corrección de salidas, operadores ejecutados y reutilizados, latencia de cierre, tiempo total, memoria máxima, mensajes y bytes, coste de invalidación y planificación, bloqueos y fallos. Variar porcentaje y localidad de cambios, densidad de dependencias y tamaño de datos. Reportar repeticiones y dispersión, incluyendo casos donde gestionar dependencias cuesta más que recalcular.

## 15. Perfil inicial, decisiones abiertas y trazabilidad

### 15.1. Perfil de implementación propuesto

La primera implementación debe usar fuentes fijadas por época, operadores deterministas, dependencias conservadoras, rutas regionales ya admitidas, autoridad única de publicación y validación explícita. Comenzar con DAG; rechazar ciclos hasta implementar el contrato de grupos. Un simulador en memoria puede comprobar semántica, pero no certificar persistencia durable.

Después pueden añadirse grupos iterativos, dependencia condicional optimizada, actualización de estimaciones por observación y selección adaptativa de ejecutores. La comparación experimental precede a cualquier afirmación de ventaja de una política aprendida.

### 15.2. Decisiones que siguen abiertas

Quedan por fijar el formato canónico de tipos y revisiones, el almacén transaccional durable, los límites de retención histórica, la política de puertos ante revocación, la conectividad entre pares sin hija directa y los criterios de equivalencia entre planes. También requiere trabajo separado el tratamiento de incertidumbre numérica, diferenciación automática y operadores que manipulen estados cuánticos.

El eventual vector de ponderación de una esfera puede alimentar una política de selección si se define su semántica. No sustituye el manifiesto de dependencias, no representa por defecto una probabilidad y no se incorpora como regla heredada: los documentos adjuntos no fijan ese mecanismo [R2, §3.4].

### 15.3. Relación con las fuentes

| Fuente | Elemento usado | Extensión de SID |
|---|---|---|
| R1, §§5 y 8 | operadores parametrizados y separación entre crecimiento y estado | parámetros y operadores con revisión explícita |
| R2, §§3.4, 7 y 8 | estado abstracto, comunicación y encapsulamiento | variables tipadas, puertos y rutas verificadas |
| R2, §§10 y 13.3 | salida con dependencias y ciclos pendientes | manifiestos, épocas y grupos de solución |
| R2, §§11, 12 y 14 | crecimiento, desvinculación e invariantes | planificación limitada por contratos y geometría |
| R3 | identidad editorial y bloques formales | edición de lectura con desviación tipográfica declarada |

**Referencias documentales.**

**[R1]** Evangelista Martínez, G. U., y Alvarado Arvizu, O. *Trinity: hacia una arquitectura geométrico-cuántica de operadores definidos por intersecciones y organización multinivel*. Primera propuesta formal, v0.1, 14 de octubre de 2026. Documento PDF adjunto.

**[R2]** Evangelista Martínez, G. U., y Alvarado Arvizu, O. *Trinity: especificación de comportamiento y organización computacional recursiva*. v0.1, 17 de octubre de 2026. Especificación Markdown adjunta. Se utiliza su contenido documental, sin presuponer una implementación posterior.

**[R3]** *Sistema editorial de autor: Michelangelus autoral, negro y blanco*. v3.0, revisión del 14 de octubre de 2026. Sistema editorial Markdown adjunto.

**Nota de edición.** La edición PDF mantiene carta, una columna, negro sobre blanco, márgenes, jerarquías y bloques sin fondos. Ante la ausencia de los archivos originales de Michelangelus, emplea provisionalmente Latin Modern Roman con sus estilos auténticos, Latin Modern Sans y Latin Modern Math. Esta sustitución está declarada y no constituye cumplimiento tipográfico íntegro de R3. La fuente editable permite recomponer la edición con Michelangelus cuando sus archivos originales estén disponibles.
