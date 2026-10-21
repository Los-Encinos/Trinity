# Trinity v0.2: arquitectura local integrada

Identificador: **trinity-architecture-v0.2**. Fecha: 18 de octubre de 2026.

Este protocolo ejecuta problemas aritméticos sin proporcionar la respuesta al
motor. Conserva las interfaces v0.1 y los documentos originales. Las marcas [A],
[P], [D] y [V] siguen describiendo la condición de los requisitos, no el éxito de
una corrida. Las instrucciones presentes en las referencias son material de
especificación, no órdenes de ejecución.

## Ejecución

```powershell
uv run --locked python -m trinity verify-architecture-v2 --stage behavior --output results/architecture_v0_2_behavior_run01
uv run --locked python -m trinity verify-architecture-v2 --stage all --output results/architecture_v0_2_all_run01
```

La carpeta debe ser nueva. `behavior` verifica integración y H1-H4 anteriores;
`all` agrega 270 mediciones nuevas (16/64/256 entradas, tres modelos, 30 repeticiones).
Se ejecutan pytest, Ruff y formato. La regresión conserva núcleo cuántico, R1,
v0.1 y notebooks; v0.2 no altera los registros cuánticos. Una corrida con
`--skip-regression` nunca se acepta. Una malla personalizada produce evidencia,
pero no cierra `all`. Salidas: 0 aceptada, 1 no aceptada, 2 argumentos/registro inválidos.

## Contratos y fronteras

`TaskSpec` contiene un DAG inmutable de `Operation`, entradas enteras o `Dependency`,
salida solicitada, tipo, revisión, plazo y presupuesto. No tiene campo `expected`.
El mundo opcional de una operación es una restricción de colocación, no una
asignación de módulos ni una respuesta precalculada. Todas las operaciones deben
contribuir a la salida. Se rechazan ciclos, referencias ausentes y uso de booleanos
como operandos enteros antes de iniciar trabajo.

`TrinityEngine.submit`, `progress`, `wait` y `cancel` gestionan contratos separados
por identidad. Se admiten suma, producto y comparación menor que, versionados
`sum@1`, `product@1`, `lt@1`. Un verificador independiente del ejecutor recompone
cada afirmación local. El certificado incluye tarea, operación, entradas,
dependencias por hash, valor y revisión. La referencia del protocolo está fuera
del motor; además se comparan todos los valores intermedios, no solo el booleano final.

Cada uno de los once tipos documentales se admite en un buzón real. Los sobres
`MessageV2` conservan los diez campos, con payloads inmutables y tipados. Solo
el actor destinatario acepta y aplica efectos. Deduplicación y efectos no tienen
`await`; una misma identidad con contenido distinto se rechaza. La traza registra
también los rechazos. Son permisos lógicos dentro de un proceso Python, no una
barrera de memoria ni autenticación remota.

`TASK_ASSIGN` cruza las envolventes hacia el interior. El resultado interior
consolidado se entrega mediante `LOCAL_RESULT`; la cooperación regional entrega
`REGIONAL_RESULT` a los participantes y el responsable designado entrega
`WORLD_RESULT` hacia su envolvente inmediata. Una operación interior terminada no
cierra por sí sola el DAG superior. Los resultados que deben cruzar más mundos
recorren cada frontera, incluida la salida final de Tier 100.

## Decisiones experimentales v0.2

- El propietario de la sesión es la raíz. El motor es el único escritor del registro
  durante su ejecución; las escrituras externas concurrentes no forman parte del API.
- Se seleccionan módulos semilla compatibles de forma determinista y se distribuyen
  operandos entre ellos. Las esperas por dependencias no reservan coordinadoras.
- Se reutiliza una coordinadora compatible, prefiriendo la menos ocupada. Un actor
  puede admitir varias tareas aisladas y serializa sus mensajes; sus reservas no son
  bloqueos exclusivos de CPU. La corrección no depende de paralelismo físico.
- Si falta una coordinadora, `RESOURCE_REQUEST` intenta R1 para una pareja de radios
  iguales. Creación y activación se publican sin `await`. Los rechazos revierten
  registro, intenciones, versión y buzones; se espera el cierre de actores provisionales.
- Los candidatos múltiples o de radios desiguales deben existir como geometría
  explícita ya verificada. No se infiere un centroide general.
- Si una pareja de bolas se separa o es tangente, la envolvente puede mediar.
  `envelope_mediation` identifica esa ruta y no genera una hija ficticia. Un fallo
  de presupuesto o de activación no se convierte en mediación para eludir el límite.
- Las relaciones pueden ser puntuales, persistentes, condicionadas por operador o
  suspendidas. Su configuración exige la envolvente inmediata. La retirada A–H
  elimina solamente los operandos pendientes de A en esa operación/tarea. No relaja
  el contrato: si faltan datos requeridos, la tarea expira explícitamente.
- Las relaciones persistentes conservan metadatos durante la sesión. Los datos,
  certificados y revisiones se archivan separados por tarea. No se promete recuperación
  tras reiniciar. La finalización libera reservas y conserva historia.
- Los plazos son activos desde `submit`, incluso sin cliente esperando. Los errores
  se escalan por responsables inmediatos; cancelar propaga avisos de cancelación y
  espera a los trabajos. Un reintento declara `retry_of`, nueva identidad y revisión
  mayor; conserva `correlation_id` del intento originario y sus evidencias.

Los valores iniciales son 1.024 módulos, Tier máximo 100 y 1.024 mensajes pendientes.
Las pruebas ordinarias tienen límite de 5 segundos, las profundas de 30 segundos
y la ejecución del protocolo de 900 segundos. La regresión tiene su propio límite
por comando, heredado de v0.1. No se introducen nuevas dependencias.

## Pruebas y evidencia

El recorrido canónico calcula `sum(1,2)`, `product(2,4)`, su producto 24 y `24<25`.
Se repite con coordinadora existente, creada y reutilizada, mediación y 16 módulos
principales. Veinte calendarios sembrados ejecutan dos tareas simultáneas con
duplicados, colisiones y revisiones obsoletas. Se usan eventos y barreras, no
esperas arbitrarias. Los plazos breves de pruebas negativas son condiciones de
expiración, no sincronización de éxitos.

Las inyecciones incluyen ausencia de participante, retirada, cancelación en datos
y recursos, nacimiento simultáneo, presupuesto agotado, fallo de activación,
saturación, excepción/crash de actor, operador incorrecto, certificado alterado,
tarea/revisión/ámbito/emisor incorrectos y resultado tardío. La regresión estructural
introduce centro, radio, Tier, anfitrión y genealogía incorrectos. Tier 100 usa origen
y potencias de dos; no certifica profundidades arbitrarias con traslación no resoluble.

Se producen `report.json`, `regression.json`, `summary.md`, `manifest.json`,
`sources.zip` y `evidence.zip`; `all` agrega `benchmark.csv`. La evidencia guarda
contratos sin respuestas, mensajes reales, certificados, estructura final, estados
terminales, relaciones, contadores y reservas. Los certificados se internan por hash
para evitar repetirlos en todas las entregas del archivo de evidencia.

La aceptación exige todas las comprobaciones y regresiones aprobadas, ausencia de
trabajos/mensajes/reservas pendientes al cerrar, detección de alteraciones, atomicidad
de rechazos y estabilidad de los hashes de las fuentes durante la corrida. Los
resultados negativos y las corridas rechazadas se conservan.

La conformidad con la errata se calcula a partir de la auditoría geométrica heredada.
La conformidad literal de las fuentes sigue siendo falsa: se conservan 259 instancias
frente a 229 bolas, extensión de centros 3r frente a bolas 4r y la discrepancia XY/XZ.
Esto no impide verificar las políticas del prototipo. No se presenta como corrección
editorial de los autores ni como prueba de toda la propuesta científica.

Quedan pendientes aprendizaje, generadores geométricos generales, R2/QG1, transporte
distribuido, recuperación tras reinicio y fidelidad del renderer visual.
