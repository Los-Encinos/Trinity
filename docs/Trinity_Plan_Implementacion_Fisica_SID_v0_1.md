# Trinity: plan de implementación física de SID v0.1

Fecha: 23 de octubre de 2026. Estado: diseño implementable; no acredita implementación de SID.

## 1. Resultado y base de revisión

La implementación recomendada es una capa de variables versionadas y evaluación incremental sobre la arquitectura clásica de Trinity. Debe conservar `TrinityEngine` v0.2 y sus contratos actuales, compartir infraestructura de buzones y recursos, y ofrecer un perfil SID separado. Traducir todo a `TaskSpec` sería insuficiente: se perderían identidad de variable, autoridad, manifiesto fuente, múltiples salidas y validez entre épocas.

Aquí «físico» significa ubicación en paquetes y archivos, tipos concretos, propietarios del estado, puntos de integración, entregas y pruebas. No implica hardware nuevo.

Base de código: commit `846e8646bd9f9809e1520ec8c1a6fc0c19805940`. El árbol estaba limpio al comenzar. La inspección se hizo mediante lectura directa y `tgrep`; la consulta inicial al servicio de grafo no respondió. Las referencias siguientes son rutas relativas a la raíz y líneas de esa revisión.

Fuente propuesta: `C:/Users/unesp/Downloads/Trinity_Sistema_Inteligente_Dependencias_v0.1.md`, SHA-256 `f8eefe65e314eedc23eeab20c44632f366756bb7b2bcc3685b256c938a10b5c7`. Se utiliza como especificación para diseñar; sus expresiones normativas no se tratan como órdenes de implementar ni como evidencia de funcionalidad existente. R1–R3 se consideran referencias documentales declaradas por SID; este plan no certifica su contenido completo.

## 2. Qué existe y qué falta

| Base real | Evidencia en código | Reutilización / brecha |
| --- | --- | --- |
| DAG inmutable, revisión y presupuesto | `src/trinity/task_spec.py:39`, `TaskSpec.__post_init__` | Valida ciclos y referencias. Solo admite literales enteros o dependencia de operación; exige que todas contribuyan a una única salida. SID necesita planes reutilizables con varias demandas y variables propias. |
| Certificación independiente | `src/trinity/task_spec.py:110`, `Certificate`; `ArithmeticVerifier.verify` | Conserva entradas y hashes de certificados. No separa revisión de plan, de variable y de operador, ni registra autoridad o época. |
| Once mensajes tipados | `src/trinity/task_spec.py:245`, `MessageV2` | Mantener los nombres de transporte; introducir cargas SID versionadas. `Assignment` y `Contribution` actuales solo transportan enteros. |
| Aceptación serializada | `src/trinity/engine.py:334`, `_accept`; `:433`, `_apply` | Deduplicación y efectos sin `await`. Es una buena base en memoria; falta aceptación por operación/intento y publicación de valores por época. |
| Selección, crecimiento y rutas | `src/trinity/engine.py:540`, `_resource`; `:702`, `_workers` | Reutiliza hijas o solicita crecimiento. El reparto por módulo/operando no equivale a asignar un productor estable a cada variable. |
| Fronteras entre mundos | `src/trinity/engine.py:714`, `_representative`; `:756`, `_operation` | Recorre envolventes. Faltan puertos explícitos, permisos de exportación y vínculos de importación versionados. |
| Ejecución del DAG | `src/trinity/engine.py:849`, `_execute` | Ejecuta niveles completos mediante `TaskGroup`; una operación rápida espera a sus pares del nivel. No hay índice incremental ni caché de resultados entre épocas. |
| Geometría y genealogía inmutables | `src/trinity/structure.py:91`, `verify_structure`; `StructuralRegistry`; `src/trinity/growth.py`, `GrowthManager` | Reutilizar las verificaciones y las transacciones de crecimiento. SID no debe cambiar geometría ni linajes para resolver una dependencia. |
| Retirada de contribuciones | `src/trinity/engine.py:433`, rama `UNSUBSCRIBE` | Antes de certificar elimina aportes del emisor. En SID, un valor ya publicado debe conservarse; solo se suspenden nuevas entregas o demandas. |
| Solucionadores numéricos específicos | `src/trinity/world_solver.py:39`, `BoundaryState`; `:61`, `WorldResult`; `src/trinity/regional_autonomy.py:56`, `WorldBus` | Hay revisiones de frontera, residuos y transporte numérico síncrono. No son un compilador ni un almacén SID y no se migran en el primer incremento. |
| Evidencia reproducible | `src/trinity/integrated_record.py:89`, `execute_integrated_protocol` | Reutilizar patrón de hashes, fuentes, regresión y cierre. El protocolo SID requiere escenarios y comparadores propios. |

`ActorRuntime` y `WorldExecutor` son antecedentes de comportamiento, pero `TaskContract.expected` y `WorkPlan.expected` los hacen inadecuados como ejecutor SID sin oráculo. La referencia numérica de prueba debe permanecer fuera del motor.

## 3. Decisiones de implementación

1. **Perfil inicial:** un proceso, un bucle `asyncio`, épocas fijadas, operadores puros deterministas, DAG y dependencias potenciales conservadoras. Rechazar ciclos instantáneos, incluidos los que se revelen al expandir importaciones.
2. **Compatibilidad:** mantener `TaskSpec`, `MessageV2`, certificados y CLI existentes. Introducir `SidPlan`, `SidMessage` y `SidEngine`; no cambiar silenciosamente el significado de `revision` de v0.2.
3. **Rutas:** SID usa `sid-regional-strict-v1`. Sin hija autorizada existente o creable se registra `WAITING(reason=BLOCKED_ROUTE)`; no se usa `envelope_mediation` para unir pares. El perfil v0.2 conserva su mediación. Delegar y reportar por envolventes inmediatas sigue permitido.
4. **Tipos:** comenzar con `integer`, `boolean` y `float64` escalar finito. Representar unidades por exponentes dimensionales canónicos y escala racional; excluir unidades afines inicialmente. Las conversiones requieren operador explícito. Vectores y tensores se incorporan mediante un códec posterior, sin fingir soporte genérico de objetos.
5. **Representación:** dataclasses congeladas y colecciones inmutables; una dataclass congelada que contenga un `dict` mutable no basta. Revisión monotónica por variable en el ámbito de su autoridad; IDs de valor diferentes de los de mensaje, operación y módulo.
6. **Historial:** almacén en memoria durante una sesión, límites explícitos de registros/bytes y cierre por presupuesto si se alcanzan. No eliminar registros referenciados por épocas activas. Persistencia transaccional queda fuera del cierre v0.1.
7. **Política inicial:** prioridad determinista por necesidad de salida, plazo, coste estimado declarado e ID. Registrar antigüedad para evitar postergación; estimaciones sin muestras se identifican como declaradas. No incorporar aprendizaje en este cierre.
8. **Reutilización:** igualdad de representación canónica y validez recursiva. Cambio de plan invalida caché; mismo valor numérico con distinta procedencia no permite cortar propagación automáticamente.

Estas son decisiones recomendadas de este plan, no reglas históricas atribuidas a los autores. Se documentarán junto con las limitaciones del perfil antes del primer cierre.

## 4. Distribución física propuesta

Los archivos marcados «nuevo» todavía no existen.

| Archivo | Responsabilidad y API prevista |
| --- | --- |
| `src/trinity/sid/__init__.py` — nuevo | API pública limitada: plan, fuentes, motor, resultados. |
| `src/trinity/sid/model.py` — nuevo | `VariableKey(world_id, task_id, variable_id)`, `VariableDefinition`, `Derivation`, `SidPlan`, `EpochSpec`, `ValueRef`, `ValueRecord`, `ValidationRecord`, `DemandState`. |
| `src/trinity/sid/types.py` — nuevo | `ValueType`, `UnitSpec`, restricciones de dominio y códec canónico versionado. |
| `src/trinity/sid/operators.py` — nuevo | Registro por `(operator_id, operator_revision)`, aridad, tipos, unidades, ejecución y validador independiente. Reutilizar operadores enteros mediante adaptador. |
| `src/trinity/sid/compiler.py` — nuevo | `compile_plan`: autoridades, productores únicos, referencias, tipos, componentes fuertemente conexos, orden y clausuras. Produce un `CompiledPlan` inmutable. |
| `src/trinity/sid/store.py` — nuevo | Fuentes, registros, índice de firmas, aceptaciones y deduplicación. `publish_batch` es el único punto de escritura de resultados aceptados. |
| `src/trinity/sid/validity.py` — nuevo | `signature`, `is_valid_for_epoch`, procedencia fuente transitiva y verificación completa del candidato recuperado. |
| `src/trinity/sid/planner.py` — nuevo | Índices productor/consumidores, `required(outputs)`, `affected(changes)`, selección de registros y cola de trabajo listo. |
| `src/trinity/sid/messages.py` — nuevo | Sobres y cargas SID inmutables para los once nombres existentes; motivos de espera y rechazo tipados. |
| `src/trinity/sid/routes.py` — nuevo | Asignación explícita operador→ejecutor, comprobación de hija regional, relación activa y recorrido por envolventes. |
| `src/trinity/sid/ports.py` — nuevo | `ExportPort`, `ImportBinding`, permisos, revisión de exportación y transformación. Validación de dependencias entre contextos. |
| `src/trinity/sid/engine.py` — nuevo | `SidEngine`: épocas, intentos, eventos, publicación, cancelación, cierre y presupuesto. |
| `src/trinity/mailbox.py` — nuevo | Infraestructura compartida de colas y actores extraída de v0.2; sin aritmética, políticas SID ni geometría. |
| `src/trinity/engine.py` — modificar | Delegar infraestructura de buzones al componente compartido manteniendo permisos, estados y resultados v0.2. Extraer solo lo necesario. |
| `src/trinity/sid/cases.py` — nuevo | Fixtures de energía, bifurcación, fuentes importadas y casos adversos; referencias fuera del motor. |
| `src/trinity/protocol_sid.py` — nuevo | Escenarios SID, matriz de invariantes y cierre semántico. |
| `src/trinity/sid_benchmark.py` — nuevo | Recomposición total, DAG incremental clásico y SID con contratos equivalentes. |
| `src/trinity/sid_record.py` — nuevo | Archivos de evidencia, hashes, límites de aceptación y resumen. |
| `src/trinity/__main__.py` — modificar | Comando propuesto `verify-sid`, etapas `behavior` y `all`. |
| `tests/test_sid_*.py` — nuevos | Pruebas por contrato, compilación, validez, publicación, transporte, puertos y protocolo. |
| `experiments/sid_v0_1.md` — nuevo | Contrato experimental y malla canónica. |
| `docs/Trinity_Protocolo_SID_v0_1.md` — nuevo | Perfil, decisiones y trazabilidad SID-01…SID-10. |
| `README.md` — modificar al cerrar | Acceso al protocolo y uso confirmado del CLI. |

No se requiere modificar `operations.py`, `evaluation.py` ni el registro cuántico. `structure.py` y `growth.py` se consumen mediante sus contratos actuales. Si la extracción de recursos requiere una utilidad compartida, se hará después de caracterizar `_resource`, conservando rollback de estructura, actores, reservas e intenciones.

### Propiedad del estado y fronteras internas

`CompiledPlan` contiene definiciones, no valores cambiantes. `EpochSpec` fija revisiones fuente y salidas demandadas. `SidStore` conserva registros históricos; `SidEngine` conserva estados de demanda e intentos. La envolvente registra autoridades y delegaciones; el productor físico no adquiere autoridad por ejecutar.

El anfitrión de buzones solo entrega mensajes al manejador del destinatario y devuelve su decisión. El manejador SID valida contexto y permisos antes de solicitar publicación al almacén. La infraestructura compartida no importa `TaskSpec` ni llama a `_apply` directamente.

Interfaz orientativa, por implementar:

```python
compiled = compile_plan(plan, operator_registry, port_catalog)
epoch_id = engine.open_epoch(compiled, source_manifest, outputs=(energy_key,))
result = await engine.wait(epoch_id)
await engine.cancel(epoch_id, authorizer_id=owner)
```

Abrir una época verifica la autoridad de cada fuente. Actualizar una fuente crea un registro nuevo; abrir otra época es una operación separada. `progress(epoch_id)` informa estados, razones de espera y presupuesto; el resultado incluye registros, procedencia y criterio de cierre, no solo un número.

## 5. Protocolo de evaluación y publicación

1. Compilar sin activar actores: verificar contratos y dependencias, incluidas importaciones conocidas. Rechazar referencia desconocida, productor duplicado, unidad incompatible, operador ausente o ciclo no soportado. Si una dependencia exterior no puede verificarse, no asumir que es acíclica: exigir resumen de frontera verificable o rechazar su admisión.
2. Fijar el manifiesto fuente de la época y su revisión de plan. Registrar plazo, presupuesto y autoridad; las revisiones fijadas siguen disponibles hasta terminar.
3. Calcular requisitos de las salidas. Buscar registros reutilizables y validar recursivamente su procedencia respecto del nuevo manifiesto. Programar también requisitos ausentes aunque no haya fuentes modificadas.
4. Resolver ejecutor, ruta y permisos. Dependencia matemática y transporte se validan por separado. Reusar capacidad antes de pedir crecimiento; una ruta bloqueada no genera un enlace ficticio.
5. Crear `attempt_id` y capturar las referencias exactas de lectura antes de ejecutar. El operador recibe valores de ese manifiesto, sin acceso a una consulta mutable «último valor».
6. Ejecutar y validar la salida. En v0.1 los operadores son pequeños y síncronos dentro del proceso; trabajo pesado futuro se calcula fuera del tramo de commit y vuelve a comprobar su vigencia al publicar.
7. `publish_batch` prepara y comprueba todo antes de mutar: época activa, plan, autoridad/delegación, intento vigente, entrada completa, tipos, unidades, validación y firmas. En un tramo sin `await`, añade todos los registros, aceptación y deduplicación. Si falla, no publica ninguna salida ni marca el mensaje como aceptado. Despertar consumidores ocurre después del commit.
8. Programar consumidores en cuanto estén listos. No esperar a que termine todo un nivel independiente. Completar solo al validar todas las salidas y evidencias de la demanda.

Clave de aceptación: `(world_id, task_id, plan_revision, epoch_id, operation_id)` para el lote y `(epoch_id, VariableKey)` para impedir dos publicaciones de una variable. `attempt_id` debe coincidir con el vigente; no es una vía para publicar una segunda solución. Un duplicado semántico con nuevo `message_id` devuelve la aceptación existente; contenido distinto produce conflicto sin mutación.

Los registros reutilizados conservan su época de producción. Una tabla de satisfacción de demandas enlaza `(epoch_id, VariableKey)` al registro anterior y conserva la justificación de validez. No se copia el registro para inventar una producción nueva.

### Firma y coherencia de revisiones

La firma incluye revisión de esquema/códec, contexto y plan, operador y revisión, parámetros, contrato numérico y lista ordenada de referencias de entrada. Debe conservar posición y multiplicidad de operandos. El hash es un índice; el candidato se compara con su representación canónica completa.

La compatibilidad se verifica contra las fuentes transitivas elegidas por la época, no solo contra `epoch_id` de un registro ni contra su valor. Memoizar esta comprobación por registro y época evita recorrer repetidamente el mismo subgrafo. Los manifiestos no se reescriben para hacer válida una combinación antigua.

Al cancelar se invalidan los intentos pendientes antes de ceder control. Un resultado tardío puede archivarse como rechazado, pero no satisface la época siguiente. Toda espera tiene motivo y plazo o cancelación; cola vacía con salidas pendientes no significa éxito.

### Puertos, rutas y retirada

Cada importación crea una identidad local independiente y conserva `export_port_id`, revisión exportada, referencia de origen y revisión de transformación. El consumidor recibe el contrato del puerto, no todo el grafo privado. El ancestro responsable mantiene el resumen necesario para detectar ciclos entre contextos.

SID debe permitir que A y B produzcan K y U y que H ejecute E: el reparto circular por operandos de `_operation` no garantiza ese mapeo. Una `ExecutionBinding` distingue ejecutor, autoridad y rutas de entrega, y se valida contra capacidades y geometría.

Suspender A–H no borra el nacimiento de H ni valores aceptados. Si falta una contribución obligatoria, la demanda espera/falla; B–H y C–H continúan. Un valor en tránsito todavía no aceptado no cuenta como publicación. El MVP aplica suspensión a entregas futuras, con estado/evento explícito; una revocación de permiso distinta requiere contrato específico.

## 6. Entregas y dependencias

| Entrega | Cambios concretos | Depende de | Criterio de salida |
| --- | --- | --- | --- |
| P0 — contrato del perfil | Protocolo SID, esquema, política de rutas, límites, malla de pruebas y copia identificada de la propuesta | Ninguna | Diferencias con v0.2 documentadas; formatos y alcance cerrados para implementación. |
| P1 — infraestructura compartida | Extraer anfitrión de buzones y caracterizar ciclo de vida/rollback; `TrinityEngine` lo consume | P0 | Tests v0.2 existentes aprobados; mismas decisiones de entrega y reservas liberadas. Sin agregar SID todavía. |
| P2 — modelo y compilación | `model`, `types`, `operators`, `compiler`; adaptador de aritmética y operadores escalares de energía | P0 | Cadena/bifurcación/múltiples salidas compilables; rechazos tempranos de autoridades, tipos, lecturas y ciclos. |
| P3 — registros y validez | `store`, `validity`; publicación de lotes, firmas y satisfacción de demandas | P2 | Historia inmutable, una aceptación por variable/época, rollback total, caché verificada y rechazo de mezcla de revisiones. |
| P4 — ejecución SID local | `planner`, `messages`, `engine`; eventos, presupuestos, intentos y cancelación | P1, P3 | DAG en un mundo con transporte real; duplicados/reintentos/tardíos no alteran el resultado; cierre sin trabajo abandonado. |
| P5 — organización Trinity | `routes`, `ports`; bindings A/B/H, crecimiento autorizado, cruces por envolventes | P4 | Energía sobre geometría de la propuesta, `BLOCKED_ROUTE` y recursividad Tier 2 con procedencia. |
| P6 — cierre reproducible | `protocol_sid`, `sid_record`, CLI, pruebas integrales y documentación | P5 | Todos los escenarios SID y regresión aprobados, fuentes y evidencias archivadas, manifest verificable. |
| P7 — evaluación experimental | `sid_benchmark`, malla congelada y reporte de resultados | P6 | Comparadores equivalentes, repeticiones y dispersión; medir sobrecostes aunque SID pierda. |

Orden recomendado: P0 → P1/P2 → P3 → P4 → P5 → P6 → P7. P1 y P2 son independientes a nivel de código después de fijar el contrato; la tabla no supone trabajo multiagente. Cada entrega debe ser un cambio revisable y mantener ejecutable el repositorio.

P4 constituye un MVP semántico local; **P6 es el mínimo para declarar implementado el perfil SID sobre Trinity**. P7 cierra evaluación de utilidad, no condiciona la corrección a una victoria de rendimiento. No se fija una fecha de entrega sin medir P1–P3 y la capacidad disponible.

## 7. Primer recorrido integral: balance de energía

Fixture independiente de la semilla actual: envolvente P con radio 2; A/B de radio 1 en `(-0.5,0,0)` y `(0.5,0,0)`; hija H en el origen con radio 0.25. Crear H mediante geometría explícita verificada y comprobar contención; no asumir que el generador R1 produce exactamente ese radio. Todos pertenecen al mundo de P en Tier 1 y H conserva generación regional.

Definir entradas `m,v,h,g`; K=`kinetic@1(m,v)` en A; U=`potential@1(m,g,h)` en B; E=`sum-energy@1(K,U)` en H. Tipos y unidades se comprueban antes de evaluar; autoridad y ejecutor quedan registrados por separado. Para este fixture las fuentes son finitas y `m>0`; las condiciones físicas del ejemplo se expresan en su contrato.

| Época | Cambio | K | U | E | Trabajo derivado exigido |
| --- | --- | ---: | ---: | ---: | --- |
| e1 | m=2, v=3, h=4, g=10 | 9 J | 80 J | 89 J | Ejecutar K, U, E. |
| e2 | v=4 | 16 J | 80 J | 96 J | Ejecutar K y E; reutilizar el mismo registro U de e1. |
| e3 | m=3 | 24 J | 120 J | 144 J | Ejecutar K, U y E; rechazar K nuevo + U de masa antigua. |
| e4 | Cambia fuente ajena al balance | 24 J | 120 J | 144 J | Cero ejecuciones derivadas del balance; reutilización validada. |

La referencia se calcula fuera de `SidEngine`. Verificar valores y contadores, referencias de entradas, motivos de reutilización, mensajes A/B→H y H→responsable admitido. Un test que solo compare E puede ocultar recomputación total o una ruta incorrecta.

Segunda variante: A delega K a su mundo Tier 2. m/v entran mediante puertos locales; K consolidado sale por A antes de llegar a H. Intentar acceso directo Tier 2→H debe fallar. La geometría y los linajes anteriores se comparan antes/después.

## 8. Matriz de aceptación

| Prueba nueva prevista | Comprobación observable | Invariantes |
| --- | --- | --- |
| `test_sid_model.py` | Mismo nombre en dos tareas no fusiona identidad; unidades/dominios inválidos se rechazan | SID-01, SID-02 |
| `test_sid_compiler.py` | Requisitos completos, productor único, subgrafo demandado, múltiples salidas y rechazo de ciclos | SID-02, SID-05, SID-08 |
| `test_sid_validity.py` | e1–e4, cambio de operador/plan, requisito inicialmente ausente, colisión de índice forzada | SID-04, SID-09 |
| `test_sid_store.py` | Autoridad incorrecta, intento obsoleto, lote parcialmente inválido y doble aceptación no mutan el almacén | SID-03, SID-04, SID-09 |
| `test_sid_engine.py` | Concurrencia, duplicado con nuevo ID, colisión de mensaje, cancelación y entrega tardía mediante barreras | SID-03, SID-04, SID-10 |
| `test_sid_routes.py` | H existente/creada/reutilizada, ruta ausente, presupuesto agotado y rollback de activación | SID-05, SID-06, SID-07 |
| `test_sid_ports.py` | Identidad local y procedencia exterior; permisos; cruce por cada envolvente; ciclo entre mundos rechazado | SID-01, SID-06, SID-08 |
| `test_sid_unsubscribe.py` | Retirada conserva valores aceptados y genealogía; dependencia ausente bloquea; otras ramas siguen | SID-05, SID-07, SID-09 |
| `test_sid_protocol.py` | Plazo sin cliente esperando, cierre con colas/actores/reservas vacíos, artefactos y fuentes estables | SID-10 |

Las guardas se validan con todas las dependencias potenciales en el perfil mínimo; cambiar la guarda no permite reutilizar una firma anterior. Un operador condicional admitido consume la guarda y ambas ramas conservadoramente. La reducción de lecturas por rama activa queda fuera del MVP.

Los ensayos usan eventos y barreras, siguiendo el enfoque existente de `test_engine_v2.py`; no descansos arbitrarios para ordenar éxitos. El fallo inyectado debe producir causa verificable y no únicamente un timeout genérico.

Comandos previstos tras implementar el CLI —**todavía no disponibles**—:

```powershell
uv run --locked pytest tests/test_sid_model.py tests/test_sid_compiler.py tests/test_sid_store.py tests/test_sid_validity.py -q
uv run --locked python -m trinity verify-sid --stage behavior --output results/sid_v0_1_behavior_run01
uv run --locked python -m trinity verify-sid --stage all --output results/sid_v0_1_all_run01
```

El registro nuevo reutilizará `architecture_record.run_regression`: pytest completo, Ruff y formato. No basta con aprobar las pruebas nuevas. Mantener los tests existentes de estructura, crecimiento, núcleo cuántico, recursividad, Poisson y autonomía. Cada carpeta de corrida debe ser nueva; omitir regresión o usar una malla personalizada no cierra el protocolo canónico.

Artefactos: `report.json`, `regression.json`, `manifest.json`, `summary.md`, `sources.zip`, `evidence.zip` y, para `all`, `benchmark.csv`. La evidencia añade planes, épocas, fuentes, registros, aceptaciones, intentos, puertos, rutas y decisiones de caché. Incluir la propuesta identificada en las fuentes de SID y verificar sus hashes; no depender del archivo original en Downloads para reproducir una corrida.

## 9. Comparación experimental

Los comparadores actuales de `integrated_benchmark.py` ejecutan DAGs enteros completos; no sirven directamente como referencia incremental. Implementar tres rutas con idénticos operadores, validación, entradas y demanda:

- Recomposición total del subgrafo solicitado en cada época, sin reutilización derivada.
- DAG incremental clásico con los mismos manifiestos, firmas y política de caché que SID, sin organización geométrica.
- SID con la misma semántica incremental y transporte/rutas Trinity.

La primera comparación mide incrementalidad; la segunda diferencia el coste de organización Trinity. Usar mismas cuotas de recursos y plazos, y contar preparación, validación, cierre y coste de caché de forma explícita. No trasladar resultados previos de Poisson a este experimento.

Malla inicial propuesta, a congelar en P0: 16/64/256 operadores; cadenas, bifurcaciones y DAGs dispersos/densos; 0/1/10/50/100 % de fuentes cambiadas, con cambios locales y repartidos; payloads escalares del perfil. Fuera de 0 %, usar al menos una fuente cambiada y registrar el porcentaje efectivo. Treinta repeticiones medidas por celda y calentamiento separado, semillas registradas y mismos cambios por modelo. Mallas reducidas son desarrollo.

Medir corrección, ejecuciones, reutilizaciones, latencia de cierre, tiempo total, planificación/invalidación, memoria máxima, mensajes/bytes, bloqueos y fallos. Separar asignaciones Python de RSS si se capturan ambas; no etiquetar `tracemalloc` como RSS. Registrar limitaciones del transporte local. Reportar mediana y dispersión, fallos y celdas donde mantener dependencias cuesta más que recalcular.

## 10. Extensiones posteriores y límites

1. **Recurrencias:** estado inicial explícito, revisión anterior y condición de parada; desplegarlas en épocas ordenadas. No aceptar autodependencias instantáneas como recurrencia implícita.
2. **Grupos simultáneos:** SCC autorizada, método Jacobi inicial, dos tolerancias escaladas (residuo e incremento), presupuesto y publicación de lote. Probar x=5, y=4 del ejemplo y divergencia. Un residuo de `WorldSolver` sirve de antecedente específico, no valida cualquier grupo SID.
3. **Vectores y Poisson:** códec inmutable compatible con `NumericArray`, manifiestos de matriz/RHS/frontera y adaptador explícito a `WorldResult`. Revisar firmas de factores y precondicionadores antes de reutilizar. No sustituir su transporte síncrono por asyncio dentro del primer cierre.
4. **Guardas activas y costes observados:** registrar lecturas efectivas y versionar estimadores antes de optimizar ramas o seleccionar ejecutores por medición.
5. **Durabilidad:** elegir almacén transaccional y bandeja de eventos pendientes; recuperar en conjunto valores, deduplicación, aceptaciones y entregas. Los ZIP de evidencia no son recuperación transaccional.

No forman parte de v0.1: transporte distribuido, efectos externos generales, equivalencia certificada entre planes, geometría general nueva, diferenciación automática, copia clásica de estados cuánticos desconocidos ni ventaja aprendida.

Riesgos principales: extracción de buzones que cambie la cancelación v0.2; reutilización incorrecta por mirar solo valores; revisión única sobrecargada; mutabilidad oculta; crecimiento que se use para eludir rutas; historial sin límite; y cierre incompleto por pruebas numéricas sin trazas. Las entregas P1/P3/P5 y la matriz anterior aíslan esos riesgos con criterios observables.

## 11. Comprobaciones de esta elaboración

Se revisaron contratos y caminos de ejecución de v0.2, estructura/crecimiento, puertos numéricos existentes, registro de evidencia, CLI y pruebas de integración. Se ejecutó `uv run --locked pytest tests/test_engine_v2.py tests/test_integrated_protocol.py -q`: **60 pruebas aprobadas en 37.48 segundos**. No se ejecutó la regresión completa para este cambio documental; no debe confundirse esta comprobación de base con aceptación del perfil propuesto.

La entrega añade únicamente este documento: no implementa clases, mensajes ni comandos SID. Las actualizaciones automáticas del índice local de `tgrep` generadas durante la inspección se descartaron para conservar el árbol de código original.
