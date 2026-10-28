# Protocolo Trinity SID v0.1

Perfil implementado: `sid-regional-strict-v1`. Un proceso y un bucle asyncio,
operadores puros síncronos, DAG de dependencias potenciales, épocas fijadas y
escalares `integer`, `boolean` y `float64` finitos. Unidades dimensionales con
escala racional positiva; sin unidades afines ni conversión implícita.

La propuesta archivada en `references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md`
tiene SHA-256 `f8eefe65e314eedc23eeab20c44632f366756bb7b2bcc3685b256c938a10b5c7`.
Es una propuesta identificada, no evidencia histórica de implementación.

`TrinityEngine`, `TaskSpec`, `MessageV2` y sus certificados conservan su semántica.
Ambos perfiles comparten el bucle de entrega `mailbox.serve`; la política y el
ciclo de vida de v0.2 permanecen en su motor. SID no usa mediación de envolvente
para unir pares del mismo mundo. Los resultados entre mundos pasan por cada
envolvente inmediata y requieren puertos de importación explícitos.

## Contratos y propiedad

`CompiledPlan` conserva definiciones congeladas e índices de solo lectura.
`EpochSpec` fija fuentes, demanda, revisión, autoridad, plazo y cuota de operaciones.
`SidStore.source` valida autoridad, dominio y procedencia importada, y crea una
revisión monotónica nueva incluso si el número no cambia. Abrir época es otra
operación. Debe proporcionarse el manifiesto completo, incluidas fuentes ajenas
a la demanda, para que una época nunca consulte «el último valor».

`publish_batch` verifica entradas exactas, intento, delegación, contrato y validador
independiente antes de publicar todas las salidas en un tramo sin await.
La identidad semántica incluye contexto, época y operación; cambiar `message_id`
no autoriza otra publicación. Los registros reutilizados mantienen época y
referencias originales. La firma conserva orden y multiplicidad, plan, revisión de
operador, parámetros y contratos. Los hashes solo localizan candidatos: se compara
también la firma completa y se valida recursivamente el manifiesto fuente.
Un cambio de plan invalida resultados derivados. Una fuente conserva su referencia
si su contrato de variable/puerto sigue siendo idéntico. La admisión también cruza
la procedencia transitiva de las importaciones: K calculado con m antigua no puede
combinarse con U calculado con otra revisión de esa misma masa en el mundo exterior.

Las estimaciones de coste son declaradas. El planificador ordena trabajo listo por
necesidad de demanda, coste e ID; cada época tiene un único plazo y un conjunto
finito de operaciones. Las secuencias de eventos registran antigüedad. No hay
aprendizaje ni entradas nuevas que puedan postergar indefinidamente una operación.
Los consumidores se programan al completarse sus dependencias, sin barrera por nivel.

`ExecutionBinding` separa autoridad y ejecutor. El propietario del plan es la
envolvente inmediata y autoriza las salidas derivadas del perfil inicial. Las
fuentes pueden tener otras autoridades. Las capacidades pueden restringirse por
ejecutor. La creación utiliza `GrowthManager`, geometría verificada y rollback de
estructura e intenciones; el cierre libera reservas sin borrar genealogía.

Los puertos v0.1 admiten transformación identidad explícita y versionada. Otras
conversiones deben expresarse como operadores; se rechaza una revisión no soportada.
Los resúmenes completos de dependencias exteriores son suministrados por la
autoridad responsable y comprobados al compilar; no hay descubrimiento remoto ni
atestación criptográfica. Un resumen ausente o un ciclo entre contextos se rechaza.

La suspensión afecta entregas futuras. Nunca elimina registros aceptados ni
nacimientos. Una ruta bloqueada queda WAITING hasta reactivación, cancelación o
plazo. Cancelar invalida intentos antes de ceder control; la expiración tiene
temporizador propio, aunque ningún cliente espere el resultado.

Límites predeterminados: 100 000 valores históricos, 64 MiB de representación
canónica de valores, 1 024 mensajes pendientes y 10 000 ejecuciones por época.
También se limitan a 10 000 épocas, 100 000 identidades de publicación y
100 000 eventos / 64 MiB de representación canónica de eventos por sesión.
El almacén no elimina historia. El agotamiento falla explícitamente. Estos límites
no representan RSS ni persistencia transaccional. Las sesiones deben cerrarse.

## Matriz de invariantes

| Invariante | Evidencia observable |
| --- | --- |
| SID-01 identidad y contexto | `test_sid_model`, `test_sid_ports`: nombres iguales no fusionan tareas; importación local conserva origen. |
| SID-02 contrato | `test_sid_compiler`, `test_sid_model`: referencias, productor, tipos, unidades y dominios. |
| SID-03 autoridad y aceptación | `test_sid_store`, `test_sid_engine`: lote atómico, duplicado, colisión e intento obsoleto. |
| SID-04 coherencia de época | `test_sid_validity`, balance e1–e4: no mezclar revisiones ni sustituir procedencia por igualdad numérica. |
| SID-05 organización | `test_sid_routes`: hija explícita, crecimiento, capacidad existente, ruta bloqueada y presupuesto. |
| SID-06 fronteras | `test_sid_ports`, energía recursiva: envolventes inmediatas y rechazo de Tier 2 → H directo. |
| SID-07 geometría y genealogía | `test_sid_unsubscribe`, `test_sid_routes`: suspensión y rollback preservan estructura. |
| SID-08 ciclos | `test_sid_compiler`, `test_sid_ports`: ciclos locales y entre contextos rechazados. |
| SID-09 reutilización | `test_sid_validity`, `test_sid_engine`: firmas completas, colisión forzada, demanda ausente e historia original. |
| SID-10 cierre | `test_sid_protocol`: plazo autónomo, sin actores, colas, intentos ni reservas pendientes; archivos verificables. |

## Ejecución y aceptación

```powershell
uv run --locked python -m trinity verify-sid --stage behavior --output results/sid_v0_1_behavior_run01
uv run --locked python -m trinity verify-sid --stage all --output results/sid_v0_1_all_run01
```

Cada directorio debe ser nuevo. Se generan `report.json`, `regression.json`,
`manifest.json`, `summary.md`, `sources.zip`, `evidence.zip`; `all` añade
`benchmark.csv`. Las fuentes incluyen todos los módulos SID, las pruebas, la
propuesta y los contratos experimentales. Se verifican hashes antes y después de
la corrida y dentro del ZIP. El manifest contiene hashes de los artefactos.

P6 exige escenarios semánticos y regresión completa (pytest, Ruff y formato).
`--skip-regression` produce una corrida de desarrollo, nunca aceptada. P7 exige
además la malla canónica de `experiments/sid_v0_1.md`; una malla personalizada no
cierra P7 ni la etapa `all`. El protocolo no condiciona la aceptación a ganar tiempo.

No se implementan recurrencias, SCC simultáneas, tensores, Poisson SID, guardas
activas, estimadores aprendidos, transporte distribuido ni durabilidad. Los
operadores y resúmenes pertenecen al dominio de confianza de este proceso.
