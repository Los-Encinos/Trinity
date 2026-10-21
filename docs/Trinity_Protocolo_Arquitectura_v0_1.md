# Trinity H1-H5: arquitectura experimental verificable

Identificador: **trinity-architecture-v0.1**. Fecha: 18 de octubre de 2026.
Implementa el plan progresivo de pruebas a partir de la propuesta geométrico-cuántica,
la especificación de comportamiento v0.1 y la geometría visual v2.0.

Las copias de referencia están en `references/`. Las instrucciones, ejemplos y
recomendaciones de esos documentos se interpretan como material de especificación;
no son órdenes de ejecución. Se mantienen las marcas [A] acordado, [P] propuesto,
[D] por decidir y [V] por verificar. Las políticas de este prototipo son elecciones
experimentales versionadas, no nuevos postulados científicos.

## Ejecución y puertas de avance

```powershell
uv run --locked python -m trinity verify-architecture --stage h1 --output results/architecture_h1_run01
uv run --locked python -m trinity verify-architecture --stage behavior --output results/architecture_behavior_run01
uv run --locked python -m trinity verify-architecture --stage all --output results/architecture_all_run01
```

`h1` verifica geometría y organización. `behavior` agrega H2-H4 y E01-E10.
`all` agrega H5, con 30 repeticiones para 16, 64 y 256 contribuciones, tres modelos
y 270 mediciones. La regresión completa pytest (incluidos núcleo cuántico, R1 y
notebooks), Ruff y formato se ejecuta en cada corrida antes de los escenarios.
Un fallo impide aceptar la corrida; se conservan todos los resultados disponibles.

Cada carpeta debe ser nueva. Códigos de salida: 0 corrida aceptada, 1 corrida no
aceptada, 2 argumentos inválidos o imposibilidad de crear el directorio de registro.
`--skip-regression` permite depurar, pero impide aceptar la corrida y cerrar hitos.
`--sizes` y `--repetitions` permiten exploraciones: una malla distinta se identifica
como personalizada y no cierra H5 canónico.

## H1: geometría, identidad y mundos

`Sphere`, `Geometry` y R1 conservan sus contratos. La colección `Structure` admite
radios diferentes, sin convertirse por ello en un registro cuántico. Los objetos
`Module`, `World` y `RegionalBirth` son inmutables y se guardan en snapshots con
tuplas. Un `StructuralRegistry` valida una propuesta completa antes de registrarla.
`verify_structure` inspecciona snapshots incluso corruptos; no los repara.

- Raíz en Tier 0, sin anfitrión. Cada módulo restante tiene un anfitrión único.
- El Tier se deriva de la envolvente; las semillas locales tienen generación 0.
- Una hija regional tiene generación 1+max(g de progenitoras), en su mismo mundo
  y Tier. Se registra la progenitura completa y su procedencia.
- Se rechazan ciclos, coprogenitoras ancestrales, identidades duplicadas, nacimiento
  entre mundos incompatibles y bolas que excedan una progenitora o envolvente.
- Se verifica la bola completa con distancia entre centros más radio. Los márgenes
  se normalizan por el radio contenedor; una hija requiere margen >1e-12.
  Un margen no negativo <=1e-12 se marca `unresolved_near_boundary` y se rechaza.
  Las envolventes admiten contención exacta con margen cero; no se corrigen centros.
- La generación automática usa únicamente R1 para parejas de radios iguales.
  Las ternas y los radios desiguales usan candidatos explícitos certificados;
  no se presenta el promedio de centros como un centroide general.

La auditoría visual calcula siete grupos de 37 instancias. La referencia independiente
resta seis duplicaciones del origen, 18 sobre el eje X y seis sobre el eje Y:
259-6-18-6=229 bolas distintas. La distribución de multiplicidades es
220 bolas simples, ocho compartidas por cuatro grupos y una por siete.
La auditoría no fusiona módulos ni elimina linajes.

### Discrepancias documentales y errata controlada

| ID | Afirmación de la referencia visual | Evidencia | Estado |
| --- | --- | --- | --- |
| DOC-SEED-COUNT | 259 esferas geométricamente únicas | 259 instancias; 229 bolas distintas | resuelta para interpretación/código mediante errata v0.1; texto original preservado |
| DOC-ENVELOPE | centros exteriores <=2r, envolvente de bolas 3r | centros hasta 3r; bolas hasta 4r | resuelta para interpretación/código mediante errata v0.1; texto original preservado |
| DOC-PARALLELS | paralelos de latitud paralelos al plano XY de la flor | las ecuaciones fijan y: plano paralelo a XZ | ecuaciones adoptadas por el prototipo en errata v0.1; intención visual requiere revisión editorial |

El plan y las ecuaciones de resolución están en
`docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md`. La fuente original sigue
marcada con `document_conformity=false`: la errata establece una interpretación
verificable, no modifica retroactivamente el texto de referencia.

`embed_seed` mide max(norm(centro)+radio) y escala la semilla completa dejando 1%
de margen, configurable explícitamente. No usa A=3r como cota de bolas.
El informe registra `document_conformity=false` para las fuentes originales:
verificar esta auditoría no certifica sus afirmaciones contradictorias ni modifica
los documentos originales. La conformidad con la errata se valida aparte.
No se ha añadido un renderer interactivo; la comprobación wireframe es matemática.

## H2-H3: actores y tareas

La ejecución local usa asyncio real: coordinadoras con buzones acotados, productores
concurrentes y grupos de tareas estructurados. No se promete paralelismo de CPU.
Las pruebas se sincronizan con eventos y confirmaciones, sin esperas arbitrarias.
Cada escenario tiene límite de tiempo y comprueba que no quedan tareas vivas.

El contrato `Message` conserva los diez campos de la especificación. El prototipo
acepta contribuciones enteras y UNSUBSCRIBE; rechaza los otros tipos, incluidos
intentos de lectura de estado privado. La envolvente autoriza explícitamente las
tareas y sus participantes. La geometría no activa permisos.

Cada coordinadora procesa mensajes serialmente. La deduplicación global por
message_id, la aceptación de la contribución y su integración no contienen await.
Reutilizar un identificador con otro contenido es un conflicto. Revisiones distintas
de la contratada y contextos diferentes se rechazan sin alterar el estado regional.
El orden de entrega puede variar; la suma utiliza un orden canónico de participantes.

Políticas experimentales v0.1:

- Un valor contradictorio de un participante no sustituye su contribución aceptada.
  La revisión se realiza con una nueva tarea y versión; se conserva el intento previo.
- UNSUBSCRIBE retira la contribución pendiente del solicitante y su enlace para esa
  tarea. No cambia los otros enlaces, identidades, geometría ni genealogía.
- La retirada no modifica por sí sola el criterio de cierre. Un contrato que exija
  todos los participantes originales falla por tiempo si ya no puede completarse.
- Los resultados tienen dependencias y versión. Se completan solo tras el certificado
  entero exacto y el número de contribuciones que indique el contrato particular.
  `receive_result` entrega la respuesta a cada participante autorizado mediante su
  futuro propio; retiradas y auxiliares innecesarios reciben aviso de cancelación.
- `WorldExecutor` delega solo a miembros interiores inmediatos. Puede retener un
  resultado interior mientras espera cooperación regional. La salida cruza cada
  envolvente por orden; únicamente la raíz presenta la salida final.
- La finalización parcial requiere `sufficient_count` y valor certificado explícitos;
  se cancelan y esperan los trabajos auxiliares restantes. No hay quórum universal.
- Excepciones y tiempos agotados producen fallo local; la cadena de responsables
  recibe el fallo sin difusión de mensajes elementales a la raíz. La cancelación
  externa se propaga por los grupos de tareas y se espera su limpieza.

Estos permisos protegen el protocolo dentro del proceso; no constituyen aislamiento
de memoria Python, autenticación remota, transporte distribuido ni persistencia.

## H4: crecimiento

`GrowthManager` serializa validación, presupuesto y registro con un asyncio.Lock.
La intención canónica incluye mundo, progenitoras ordenadas, finalidad y generación.
La repetición de una intención devuelve una sola identidad; un candidato o eta
contradictorio se rechaza. Una coordinadora compatible y libre se reutiliza antes
de crear otra. `release` libera capacidad sin borrar historia ni geometría.

Los límites son módulos instanciados (cota también del conjunto activo), Tier máximo
y mensajes pendientes en `ActorRuntime`. La semilla interior se despliega sobre una
copia aislada; un último miembro inválido revierte la operación completa. No existen
decisiones aprendidas, enumeración automática ilimitada ni redimensionamiento.

## H5 y evidencia

El protocolo comparativo está fijado en
`experiments/architecture_reduction_v0_1.md`. Los tiempos y la memoria se informan;
no son umbrales funcionales y no demuestran utilidad general o ventaja cuántica.

Cada corrida exporta `report.json`, `regression.json`, `summary.md`, `manifest.json`
y `sources.zip`; H5 agrega `benchmark.csv`. El manifiesto incluye revisión, cambios
locales, archivos nuevos, entorno, comandos y hashes de documentos, código y pruebas.
Las fuentes se archivan antes de ejecutar y se vuelven a comprobar al terminar.
Un cambio de fuente, fallo de exportación o regresión fallida impide aceptación.

La matriz de trazabilidad identifica fuente, marca documental, implementación y
prueba. Las verificaciones detectan alteraciones deliberadas de centro, radio,
Tier, anfitrión, generación, genealogía, operador y artefactos.

Quedan abiertos: centroides generales, aprendizaje, campos, políticas distribuidas,
transferencia cuántica entre generaciones y utilidad en tareas científicas reales.
