# Una Esfera

*Definición y funcionamiento en Trinity*

NOTA CONCEPTUAL Y TÉCNICA · 23 de octubre de 2026

## Qué es una esfera

**Definición.** Una esfera en Trinity es una entidad geométrica identificada por un nombre, un centro tridimensional y un radio positivo. Cuando se incorpora a la estructura del sistema, sirve de geometría a un módulo: una unidad con identidad, pertenencia a un mundo y posición en una jerarquía. Ese módulo puede participar en tareas, coordinar una cooperación regional o actuar como envolvente de un mundo interior, según la estructura y el motor que lo utilice. [1, 4–6]

La definición exige distinguir tres objetos del código. `Sphere` contiene la geometría; `Module` la vincula con un contexto estructural; el actor, cuando un motor lo activa, recibe y procesa mensajes asociados a la identidad del módulo. Tener una esfera registrada no implica tener un actor activo. Tampoco toda esfera tiene un mundo interior: ese mundo debe registrarse expresamente. [1, 4, 6]

En términos matemáticos, centro y radio describen tanto una superficie como la bola que encierra. Trinity clasifica las relaciones entre superficies, pero calcula volúmenes de solapamiento y verifica la contención de bolas completas. Por eso, al hablar de una esfera «dentro» de otra, la condición afecta a todo su volumen, no únicamente a su centro. [1, 4]

Esta definición permite reunir los usos implementados sin confundirlos. En los experimentos cuánticos, los identificadores de las esferas ordenan factores de un registro de qubits. En la arquitectura de ejecución, esos identificadores designan módulos que cooperan mediante mensajes. La asociación cuántica pertenece al caso experimental; el objeto `Sphere` no almacena un qubit ni un estado cuántico. [2, 3, 6]

## Qué propiedades tiene

Las propiedades propias de `Sphere` son exactamente tres. `id` es una cadena no vacía; `center` es una tupla de tres coordenadas reales finitas; `radius` es un número real finito estrictamente positivo. Se rechazan los booleanos y los valores no finitos como parámetros geométricos. La clase es inmutable y usa campos restringidos mediante `frozen=True` y `slots=True`: las relaciones, las tareas y los resultados no se añaden como atributos de la esfera. [1]

El identificador distingue entidades, aunque compartan centro y radio. La unicidad se comprueba dentro de colecciones y estructuras; construir una `Sphere` aislada no registra globalmente su nombre. Dos descendientes geométricamente coincidentes pueden conservar identidades y genealogías distintas. La coincidencia espacial no constituye, por sí sola, una regla de fusión. [1, 4, 5]

Las unidades se declaran en la colección o estructura que utiliza las esferas. `Geometry.length_unit` y `Structure.length_unit` proporcionan una etiqueta compartida para coordenadas y radios. No hay una conversión automática entre metros, centímetros u otras unidades: la consistencia de las magnitudes debe establecerse al construir el contexto. [1, 4]

Al convertirse en módulo, la esfera adquiere un contexto adicional mediante `Module`: `world_id`, `tier` y `generation`. El mundo anfitrión establece dónde pertenece; el nivel o *Tier* expresa profundidad de anidamiento; la generación expresa descendencia regional. El identificador del módulo debe coincidir con el de su esfera. Estos datos también forman parte de registros inmutables. [4]

Las capacidades de cálculo, los buzones, las relaciones operativas, las reservas y los estados de tarea pertenecen a los motores y sus registros. Son propiedades de la participación del módulo en una ejecución, no de la geometría desnuda. En SID, incluso las variables tienen una identidad contextual propia, formada por mundo, tarea y nombre de variable; no son campos intrínsecos de `Sphere`. [6, 7]

## Cómo se relaciona geométricamente

El núcleo de pares trabaja con esferas de radios exactamente iguales. `Geometry` exige una colección no vacía, identificadores distintos y ese radio común. Esta restricción pertenece a `Geometry`, no a toda la arquitectura: `Structure` puede alojar módulos de radios diferentes y comprobar su contención. [1, 4]

Para dos centros separados por una distancia d y un radio común r, `intersect_pair` distingue cuatro relaciones: coincidencia cuando d = 0; intersección circular cuando 0 < d < 2r; tangencia cuando d = 2r; y separación cuando d > 2r. En la intersección circular, las superficies se cortan en un círculo y los volúmenes comparten una lente. La clasificación no redondea una distancia hacia una frontera mediante tolerancia. [1]

La fracción de solapamiento se calcula respecto del volumen de una de las bolas. Con x = d/r, el código implementa:

    g = (4 + x)(2 − x)² / 16, para 0 ≤ x < 2.
    g = 0, para x ≥ 2.
    V = (4πr³ / 3)g.

La coincidencia da g = 1; la tangencia y la separación dan g = 0. Esta fracción mide solapamiento geométrico. Su uso como peso de una operación depende de una regla adicional. `intersect_pair` describe el par y no lo activa. [1]

### Su participación en el modelo cuántico

En los casos cuánticos, `ModelCase` asocia una geometría con un estado inicial, términos de interacción y una secuencia de aplicación. El evaluador admite actualmente dos o tres qubits, uno por identificador de la geometría. El orden de las esferas fija el orden tensorial, desde el factor situado más a la izquierda. [2]

Cada término selecciona expresamente dos participantes, una pareja de operadores de Pauli y una intensidad adimensional λ. `couple_pair` acepta únicamente la intersección circular y calcula el ángulo θ = λg. `PauliOperation` construye después el operador U = exp(−iθP), extendiendo el generador con identidades sobre los factores ajenos al soporte. La fórmula θ = λg es la hipótesis de acoplamiento implementada; no equivale a una ley física demostrada por el programa. [2, 3]

La secuencia también debe declararse: aplicar A y después B produce el producto BA. La posición de las esferas no determina ese orden. El evaluador obtiene el estado final, matrices de densidad reducidas, entropías y observables. Estos resultados describen el registro y sus subsistemas; no alteran el centro ni el radio de las esferas. La existencia de solapamiento tampoco basta para afirmar entrelazamiento, que depende del estado y de las operaciones. [2, 3]

## Cómo pertenece a un mundo y cómo genera descendencia

Un `World` tiene un identificador, un módulo envolvente y una colección de miembros. La raíz es un módulo de Tier 0 sin mundo anfitrión. Cada módulo no raíz debe pertenecer a un único mundo primario y quedar enteramente dentro de su envolvente. Su Tier es el de la envolvente más uno, y la cadena de anfitriones debe alcanzar la raíz sin ciclos. Un módulo puede, a su vez, envolver un mundo propio. [4]

El anidamiento y el nacimiento regional son relaciones distintas. Si dos módulos de Tier 1 cooperan y generan una hija regional, esa hija permanece en el mismo mundo y en Tier 1. Su generación aumenta a uno más que la mayor generación parental. En cambio, los módulos semilla de un mundo desplegado dentro de uno de esos progenitores estarán en Tier 2 y pueden tener generación 0. Ser descendiente regional no significa estar un nivel más profundo. [4, 5]

Para un par de radio común r e intersección circular, `generate_first_generation` propone el centro de la hija en el punto medio de los centros parentales. Su radio es η(r − d/2), con 0 < η < 1 y valor predeterminado η = 0.5. La bola resultante debe quedar estrictamente contenida en ambas progenitoras, con un margen normalizado mayor que la tolerancia numérica de implementación, 10⁻¹². Un candidato demasiado próximo a la frontera se registra como no resuelto y no genera hija. [5]

La rutina geométrica construye una sola generación a partir de pares seleccionados expresamente. El registro estructural y el gestor de crecimiento permiten añadir nacimientos sucesivos de forma controlada. Para más de dos progenitores o radios distintos, el registro admite candidatos explícitos y verifica la contención completa; no aporta un constructor general automático de intersecciones múltiples. Que todos los pares se solapen no demuestra que exista una región común a todos. [4, 5]

La genealogía conserva progenitores y procedencia. El verificador rechaza ciclos, coprogenitores unidos por una relación ancestral y reescrituras de módulos ya existentes. Las incorporaciones se validan antes de confirmar el nuevo estado. `GrowthManager` requiere autorización de la envolvente inmediata, aplica presupuestos de módulos y profundidad y busca reutilizar capacidad antes de crearla. Liberar una reserva conserva la identidad, la geometría y el historial del módulo. [4, 5]

## Qué hace durante una ejecución

Un módulo puede aportar datos, ejecutar o coordinar una operación y devolver resultados. Si es envolvente, también puede autorizar relaciones o crecimiento y recibir resultados de su mundo. La función concreta depende de la tarea, de sus capacidades y de la política del motor. La geometría delimita posibilidades estructurales; el cálculo lo ejecutan operadores de software. [5, 6]

En `TrinityEngine` v0.2, activar un módulo crea un actor local con un buzón acotado. Las operaciones de una tarea forman un grafo de dependencias: una operación espera a que estén disponibles sus entradas. El motor asigna trabajo, solicita un coordinador, entrega contribuciones, calcula y verifica un certificado, comunica el resultado regional y lo informa a la envolvente. Entre los operadores aritméticos implementados están suma, producto y comparación menor que. [6]

Cada mensaje identifica tarea, mundo, emisor, receptor, tipo, revisión y correlación. La recepción comprueba ese contexto y los permisos antes de aplicar efectos. También distingue duplicados, colisiones de identificador, revisiones antiguas y contratos vencidos. Los buzones y las contribuciones tienen límites y reglas de admisión; compartir un volumen no concede permiso general para enviar mensajes. [6]

El coordinador puede ser una hija regional ya existente. Si no existe una candidata adecuada, el motor v0.2 puede solicitar una nueva hija para un par admisible. Para un único participante utiliza la envolvente; cuando detecta un par sin solapamiento volumétrico puede usar mediación de la envolvente. Por tanto, en este motor la intersección no es una condición universal para toda comunicación operativa. [6]

Las relaciones operativas pueden ser puntuales, persistentes, condicionales o suspendidas. La envolvente inmediata autoriza su configuración. Una condición puede restringir los operadores admitidos; una suspensión impide aceptar una contribución por esa relación. Retirar una participación o liberar una reserva cambia la ejecución y la disponibilidad de recursos, sin eliminar la esfera de la estructura. [5, 6]

Esta concurrencia es local: los actores del motor v0.2 comparten un bucle de eventos de `asyncio`. La implementación no convierte cada esfera en una máquina independiente ni garantiza transporte distribuido durable. En las variantes numéricas, las esferas sustentan módulos y regiones que cooperan en problemas como Poisson; algunas ejecuciones son deliberadamente seriales y deterministas. Esa organización no prueba por sí misma una aceleración física paralela. [6, 8]

### La interacción bajo SID

El Sistema Inteligente de Dependencias incorpora planes, variables tipadas, revisiones, procedencia y épocas de evaluación con fuentes fijadas. Una operación se vincula explícitamente a un ejecutor mediante `ExecutionBinding`; el ejecutor debe estar en el mundo local y satisfacer las capacidades configuradas. El motor puede activar un módulo existente o solicitar crecimiento autorizado para proporcionar ese ejecutor. [7]

SID aplica una política regional más estricta que la mediación general del motor v0.2. `Routes.path` permite saltos entre envolvente y miembro, y de un progenitor hacia su hija regional registrada. Bloquea un envío directo entre pares ordinarios del mismo mundo. El solapamiento de sus esferas no crea una ruta ni una hija por el mero intento de enviar. [7]

Para cruzar mundos exige un contrato de importación y exportación, con permisos, revisión, tipo, unidad y procedencia compatibles. El recorrido respeta las envolventes inmediatas. Los valores importados adquieren una identidad local vinculada al origen; no conceden acceso indistinto al estado del otro mundo. Así, la respuesta precisa a «cómo interactúa» debe identificar qué motor y qué política están activos. [7]

## Un ejemplo que reúne la definición

Considérese una envolvente E, centrada en el origen y de radio 3, con un mundo W. Dentro de W se registran A y B, ambas de radio 1, con centros (−0.5, 0, 0) y (0.5, 0, 0). Las dos caben completamente en E y son módulos de Tier 1 y generación 0. Su distancia es 1, de modo que tienen intersección circular y fracción de solapamiento g = 5/16. [1, 4]

Si se solicita una hija regional H con η = 0.5, su centro es (0, 0, 0) y su radio es 0.25. La suma de la distancia a cada centro parental y su radio vale 0.75, menor que 1. H queda contenida en ambas progenitoras, pertenece a W, conserva Tier 1 y tiene generación 1. Su registro no cambia las geometrías de A y B. [4, 5]

Para una tarea aritmética, H puede coordinar aportaciones autorizadas de A y B. Bajo SID, A → H es un salto regional admisible y H → E un salto hacia la envolvente; A → B queda bloqueado como envío directo entre pares. Si A despliega un mundo propio y aloja nuevas semillas, estas pertenecen a Tier 2: ese anidamiento no modifica el Tier de H. [4, 6, 7]

Si, en un experimento distinto, A y B se usan como los dos factores de un registro cuántico, su solapamiento permite calcular θ = λ·5/16 para un término seleccionado. El estado, el generador y la secuencia deben especificarse por separado. Construir H geométricamente no incorpora automáticamente un tercer qubit, no clona el estado de los progenitores y no define una transformación cuántica de nacimiento. [2, 3, 5]

La esfera proporciona, por tanto, una identidad geométrica estable. El módulo sitúa esa identidad en una organización de mundos y genealogías. El motor le asigna una función y regula su participación en el cálculo. Mantener explícitas esas relaciones permite describir qué existe, qué puede conectarse y qué trabajo se realiza sin atribuir al objeto geométrico funciones que residen en otras capas del programa.

## Referencias al código

La numeración remite a los símbolos de la copia de trabajo consultada el 23 de octubre de 2026. Base Git: `846e864`. Se incluyen los archivos SID y los cambios locales presentes en esa copia; las descripciones de cada motor conservan su alcance específico.

[1] `src/trinity/geometry.py`: `Sphere`, `Geometry`, `SurfaceRelation`, `intersect_pair`, `overlap_fraction` y `overlap_volume`. `src/trinity/_validation.py`: `finite_real`, `identifiers` y `ATOL`.

[2] `src/trinity/evaluation.py`: `PairTerm`, `ModelCase` y `evaluate`.

[3] `src/trinity/coupling.py`: `couple_pair`. `src/trinity/operations.py`: `PauliOperation`, `compose`, `partial_trace`, `entropy` y `expectation`.

[4] `src/trinity/structure.py`: `Module`, `World`, `RegionalBirth`, `verify_structure`, `containment_margin` y `StructuralRegistry`.

[5] `src/trinity/recursion.py`: `generate_first_generation`. `src/trinity/growth.py`: `GrowthBudget` y `GrowthManager`.

[6] `src/trinity/engine.py`: `OperationalRelation`, `TrinityEngine._activate`, `_accept`, `_permitted`, `_resource`, `_operation`, `configure_relation` y `_release`. `src/trinity/task_spec.py`: contratos y operadores aritméticos.

[7] `src/trinity/sid/model.py`: `VariableKey`, `SidPlan` y `EpochSpec`. `src/trinity/sid/routes.py`: `ExecutionBinding`, `Routes.prepare` y `Routes.path`. `src/trinity/sid/ports.py`: `PortCatalog`. `src/trinity/sid/engine.py`: `SidEngine`.

[8] `src/trinity/poisson_runtime.py`: motor numérico local. `src/trinity/regional_autonomy.py`: `WorldBus` y organización de cooperación regional.

**Verificación.** Las pruebas existentes de geometría, estructura, recursión, crecimiento, rutas SID y puertos SID completaron 107 casos sin fallos. Esta comprobación respalda las reglas ensayadas; no constituye una validación física de la hipótesis cuántica.
