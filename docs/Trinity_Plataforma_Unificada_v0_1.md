# Trinity — plataforma experimental unificada v0.1

Implementación del plan de unificación del 12 de noviembre de 2026. Protocolo:
`trinity-unification-exploratory-v0.1`. El objetivo es composición verificable;
una corrida correcta puede conservar resultados desfavorables a Trinity.

El [registro de verificación](Trinity_Unificacion_Verificacion_v0_1.md) documenta
pruebas, campaña factorial, replay, conservación y alcance efectivo de esta entrega.

## Uso

```powershell
uv run --locked python -m trinity.platform plan --config experiments/platform/smoke.json
uv run --locked python -m trinity.platform run --config experiments/platform/smoke.json --output results/platform_smoke
uv run --locked python -m trinity.platform run --config experiments/platform/factorial.json --output results/platform_factorial
uv run --locked python -m trinity.platform audit --run results/platform_factorial
uv run --locked python -m trinity.platform analyze --run results/platform_factorial
uv run --locked python -m trinity.platform replay --run results/platform_factorial --output results/platform_replay
uv run --locked python -m trinity.platform run --output results/platform_factorial --resume
```

Cada salida es nueva. La reanudación se reserva para corridas incompletas:
conserva intentos fallidos/interrumpidos y sólo admite trabajos no intentados.
`analyze` crea una revisión nueva; `audit` es de lectura. La ejecución completa
incluye replay de la primera medición por mundo/variante antes de cerrar.
El perfil smoke prueba contratos; el exploratorio ejecuta la regresión completa.

## Arquitectura y contratos

```mermaid
flowchart TD
    Config[JSON resuelto y capacidades] --> Adapter[Adaptador de dominio]
    Topology[Esferas o topología compilada] --> Adapter
    Adapter --> Work[SID incremental o DAG completo]
    Work --> Queue[Trabajo READY y admisión]
    CRC[CRC opcional: orden propuesto] --> Queue
    Queue --> Pure[Operadores puros, incluida inferencia QCD]
    Pure --> Validate[Validación y publicación]
    Validate --> Work
    Validate --> Planner[Planificador BFS P6 sin cambios]
    Planner --> Gate[Revalidación de permisos y estado]
    Gate --> Effects[Única autoridad de efectos: simulador]
    Adapter --> Evidence[Snapshot, supervisor, auditoría y replay]
```

`trinity.scheduling` publica WorkKey, Candidate, ResourceSnapshot, DispatchProposal
y los puertos WorkPolicy/WorkProvider/ResponsibilityProvider. SID conserva sus
reexportaciones y el códec canónico sigue escribiendo los mismos nombres de tipo.
Las vistas de variables y referencias siguen siendo específicas de SID.

SidEngine admite inyección explícita de responsabilidades, estimador y política.
Las políticas convencionales no construyen el campo CRC. FullWorkProvider ejecuta
el mismo CompiledPlan sin SidStore: verifica fuentes, unidades/tipos al compilar,
dependencias, rutas, reservas, operador y resultado antes de publicar el lote.
El dispatcher común conserva servicio al más antiguo cada octava admisión.

ScoringService compila DAGs estables por catálogo/modelo/encoder. Publica entradas
NumericArray inmutables y preserva ValueRef cuando contenido y procedencia no
cambian. El QCD predictor conserva tres ramas internas y calcula un score por
proveedor. Las acciones no se cachean. Reunir todos los scores puede volver
degenerado el orden CRC; sus costes y actividad quedan registrados.

El servicio usa un asyncio.Runner de sesión para atender al planificador síncrono.
Debe cerrarse al terminar (context manager). No se debe invocar desde otro bucle
asyncio en el mismo hilo; los motores async siguen disponibles por su API nativa.

## Matriz de capacidades

| Dominio | Contrato nativo | SID/CRC | Topología compilada | Crecimiento |
|---|---|---|---|---|
| arithmetic | TaskSpec y certificados v0.2 | No | No | Perfil nativo |
| sid | SidPlan y épocas | Opcionales, combinables | Sí | Nativo o plantilla precertificada |
| symbolic | Scenario P6 y DAG de scores | Opcionales, combinables | Sí | No |
| poisson | Matriz/RHS y solver regional v0.6 | No, requiere contrato propio | No en este adaptador | Multilevel fijo/completo/selectivo |
| qcd | SELECT de tres etiquetas A1 | No | No requerido | No |
| physical | Caso geométrico 2Q | No | No | No |
| r1 | Protocolo G0→G1 | No | No | Construcción R1 acotada |

Una combinación no soportada falla antes de iniciar workers. Los adaptadores
nativos permanecen disponibles y no se mezclan sus resultados con campañas nuevas.
La versión inicial expone casos verificados; incorporar otro dominio requiere
registrar un adaptador/versión, declarar capacidades y añadir su validador y paridad.
No se importan plugins arbitrarios desde el JSON.

## Geometría y topología

TopologySnapshot conserva identidades, mundos, Tier, generación, progenitoras,
rutas tipadas, atributos y procedencia. Su validador rechaza duplicados, saltos de
Tier, rutas discontinuas y atajos entre pares no autorizados. El registro lógico
SID no contiene esferas. Las plantillas se certifican con GrowthManager durante
preparación; ejecución exige intención/autoridad/hash vigentes y cuotas. Una falla
de activación revierte estado y rutas, conservando las restricciones SID.

En P6 la compilación conserva cobertura en origen/destino y alineación direccional.
Las actualizaciones se compilan después de cada evento público, incluido cambio
de anfitrión. Sus consultas usan tablas; versiones, caducidad, revocaciones y
precondiciones se comprueban en el simulador. La fuente geométrica se conserva en
la evidencia del evaluador. El coste de compilación y de actualizar tablas se incluye
en el supervisor; no se afirma que esas relaciones se obtengan gratuitamente.

Esta ablación mide representación con información equivalente. `T-noG` histórico
usa BVH y sigue siendo geométrico. Poisson mantiene su discretización espacial;
el modo plano regional histórico tampoco constituye geometría ausente.

## Configuración y modelos

La configuración se resuelve estrictamente, rechaza claves desconocidas y archiva
todos los valores efectivos. `dependencies` selecciona `full`/`sid`; `policy`
admite `sid`, `fifo`, `adaptive`, `crc`, `graph`; `qcd` admite `off`, `predictor`,
`episode`; `geometry` admite `spherical`/`compiled`. TTL CRC de segundos y TTL P6
de pasos mantienen sus contratos separados.

Los modelos usan parámetros inline congelados o `model.checkpoint` con `path` y
`sha256`. El checkpoint JSON contiene `parameters`; se verifica/materializa antes
de congelar y ningún worker depende de un archivo externo mutable. Los ejemplos
son parámetros de conformidad, no entrenamiento ni evaluación de generalización.
`model.executor=scalar` es el control funcional equivalente del predictor QCD.

La matriz factorial registra SID × CRC × QCD × representación (16 variantes).
El control QCD-off usa heurística/MLP/fijo declarados con las mismas entradas. No se
reutilizan pesos P6 como política Poisson. Coordinación regional/plana conserva
las mismas decisiones y puede ser degenerada. Las nuevas familias/modelos requieren
entrenamiento y selección por validación separados de las nuevas semillas de test.

## Evidencia, costes y límites

Los manifiestos distinguen conformidad, intentos, cobertura, cierre técnico y
evidencia exploratoria. Un episodio no resuelto puede ser una observación válida;
una discrepancia de conformidad no lo es. Los workers aislados ejecutan fuentes
congeladas con un hilo numérico, capacidad uno y límites globales/por trabajo.
El RSS muestreado es un pico observado, no memoria incremental. CPU/mensajes/bytes
lógicos no se presentan como tiempo aditivo ni tráfico distribuido físico.

Cada corrida preserva sources.zip, diff, procedencia, plan, configuración,
supervisores, resultados crudos, trazas y revisiones de análisis. Los UUID y el orden
interno CRC no forman parte de la identidad científica. El replay sí compara
scores por ID, búsquedas, propuestas, rechazos y efectos. Las repeticiones se anidan
por mundo para los contrastes descriptivos; un techo de éxito impide atribuir ventaja.

`results/` y `artifacts/` siguen ignorados. El catálogo pequeño en
`experiments/platform/evidence.json` versiona fuentes, estados, hashes y ubicaciones.
El bundle se conserva localmente por contenido; un respaldo externo se registra
sólo cuando existe. No se sobrescriben propuestas, campañas o modelos históricos.

La primera versión no añade transferencia cuántica generacional, R2, GPU, red
distribuida, entrenamiento online, encoder universal ni equivalencia estadística.
La integración funcional y la rentabilidad permanecen criterios distintos.
