# Trinity SID + CRC v0.2: implementación y límites

El CRC es una vista de relevancia y una política opcional sobre SID. El perfil
predeterminado conserva la selección SID. Las propuestas archivadas en
`references/` permanecen sin cambios; sus expresiones normativas son fuentes de
diseño, no evidencia de funcionalidades ni órdenes de ejecución.

## Base y compatibilidad

`artifacts/sid_crc_baseline_20261028/manifest.json` identifica la base anterior al
trabajo. El árbol inicial solo tenía cambios en el índice tgrep; el archivo de
fuentes reconstruye exactamente HEAD, excluyendo resultados históricos. Los
registros nuevos incluyen archivos modificados y nuevos; HEAD no basta para
identificar sus fuentes. El script editorial QCD conserva sus constantes de
texto; los cambios de formato no alteran las propuestas Markdown.

SID ya implementaba variables, épocas, manifiestos, caché, puertos y rutas
estrictas. El plan físico SID de octubre 23 describe una propuesta histórica;
sus archivos marcados «nuevos» ya existen. No se ha vuelto a implementar esa base.

Las cargas escalares conservan el códec `sid-scalar-json-v1`. Los arreglos usan
`NumericArray` inmutable, bytes float64 little-endian, forma explícita y códec
`sid-float64-array-v2`; requieren sobre SID revisión 2. No hay migración de
historia persistente: las sesiones permanecen en memoria. Tipos, puertos,
operadores y revisiones siguen formando parte de la validez. Una agrupación de
referencias con la misma ruta puede viajar en una sola `CONTRIBUTION`; se valida
cada referencia y cada salto. Esto reduce transporte sin eliminar dependencias.

## Uso y propiedad del estado

```python
from trinity.sid import SidEngine

async with SidEngine(registry, capacity=2, selection_policy="crc") as engine:
    epoch = engine.open_epoch(compiled, sources, outputs=outputs, bindings=bindings)
    snapshot = engine.snapshot(epoch)
    result = await engine.wait(epoch)
```

Las políticas disponibles son `sid`, `fifo`, `adaptive`, `crc` y `graph`.
`adaptive` usa señales sin construir geometría; `graph` implementa el control de
afinidad compilada con las mismas responsabilidades. CRC no recibe el almacén.
`Dispatcher` comparte su cuota entre todas las épocas, revalida lecturas y plazos
al reservar y libera reservas al acabar. Cada octavo despacho atiende al más
antiguo admisible. La garantía supone duraciones finitas y elegibilidad persistente.

Las rutas se comprueban con SID y su gestor geométrico al ejecutar. Un bloqueo no
crea enlaces ni borra variables, y permite progreso de las demás ramas. La
publicación sigue pasando exclusivamente por `publish_batch`. El gestor de
buzones, la autoridad y el validador permanecen en el bucle coordinador.

## Campo y señales

El trabajo se identifica por mundo, tarea, huella de plan, época y operación; un
lote de varias salidas cuenta una sola vez. El dominio discreto usa medida de
conteo y responsabilidades K no negativas con suma uno por trabajo. `m = K s`
conserva masa. La geometría coincidente no fusiona módulos. Una frontera de
delegación debe enumerar cada trabajo lógico una sola vez; el campo no descubre
automáticamente equivalencias entre subproblemas.

El mapeo inicial asigna cada operación a su ejecutor existente. Se pueden
proporcionar responsabilidades explícitas. Un ejecutor aún no creado produce
respaldo convencional hasta que exista una geometría admisible.

Para el perfil CRC, `Derivation.estimated_cost` declara segundos. Una estimación
histórica en otra unidad debe convertirse antes de activar este perfil.

La criticidad cuenta salidas demandadas únicas alcanzables; la compilación de
ese indicador usa el orden topológico. El coste es una estimación en segundos,
primero declarada y después media aritmética de observaciones por plan/operación.
Los registros distinguen costes declarados y medidos. `engine.observe` admite
residuo, escala y ganancia de una autoridad o ejecutor autorizado, con trazabilidad.
El residuo normalizado se transforma mediante `r/(1+r)`; su uso no demuestra que
sea una cota del error de la solución. Ganancia desconocida permanece `None`.

Las actualizaciones son lotes por ámbito con secuencia, versión de mapeo y
estimador; duplicados idénticos se ignoran, colisiones se rechazan. Las señales
caducan a los cinco segundos; campo nulo, vencido o inválido usa respaldo SID.
Las contribuciones terminales se retiran. No hay difusión ni un temporizador que
regenere relevancia sin observaciones. Lambda predeterminada es 1.

La prioridad adaptativa es relevancia/coste; CRC añade contexto regional
excluyendo la contribución propia. La equidad reside en admisión, por lo que
ninguna puntuación puede suprimirla. Las decisiones y observaciones se registran.

## Ejecución numérica, guardas y ciclos

`LocalExecutor` ejecuta solo operadores numéricos enumerados explícitamente en su
pool de hilos. El llamador cierra el ejecutor después del motor. Cancelar un await
no detiene un hilo: la reserva permanece hasta su terminación física y el
resultado tardío no publica. No se promete interrupción forzada de kernels.
El CLI configura un hilo BLAS/OpenMP por trabajador antes de importar NumPy.
El uso desde una biblioteca exige configurar esos límites antes de cargar NumPy.

Los adaptadores `world_solver_operator` y `autonomy_operator` mantienen factores
y vectores internos privados. Exportan únicamente el arreglo resultado declarado;
tipo, forma, frontera, operador, tolerancia y presupuesto se validan. El validador
comprueba el residuo contra el operador, sin referencia manufacturada.

`compile_plan(..., groups=(GroupSpec(...),))` contrae grupos Jacobi declarados en
una operación de varias salidas, con inicialización, escalas, tolerancias de
residuo e incremento y presupuestos. No publica iterados. Los ciclos sin grupo
siguen rechazados. `CoordinatedJacobi` usa puertos iterativos explícitos autorizados
por cada envolvente; el ancestro responsable coordina intercambios `PROGRESS`
tipados por cada frontera. Solo el lote convergente se publica. Los pasos también
comparten capacidad; el coordinador no ocupa una plaza de cálculo mientras espera.

`evaluate_recurrence` despliega estados temporales en épocas SID. Cada estado crea
una revisión nueva con vínculo histórico `previous`; ese vínculo no es una
dependencia instantánea ni sustituye el manifiesto corriente.

`compile_plan(..., guards=(GuardSpec(...),))` conserva dependencias potenciales.
La especialización explícita `active_values` requiere guardas fuente fijadas y
conserva su lectura en la firma. Si cambia una guarda, se recompila el plan;
ejecutar la especialización antigua falla. No hay equivalencia automática de planes.

## Adaptación y puertas de investigación

`AdaptationController` requiere estimación validada separadamente, dos checkpoints
consecutivos con ahorro neto positivo, una adaptación por checkpoint y dos
checkpoints completos de espera por región. La solicitud define un efecto de
capacidad, resolución o método y una activación explícita. Crecimiento y rollback
usan `GrowthManager`. El propietario libera las reservas conservando genealogía.
Crear un módulo no demuestra por sí mismo capacidad útil ni beneficio.

`engine.apply_adaptation` revalida la época en vivo y revierte actores parcialmente
activados. Usar el controlador directamente requiere validación vigente y un
callback de rollback; un snapshot antiguo no autoriza mutaciones por sí solo.

El protocolo distingue la prueba sintética de admisión CRC de la comparación PDE
nativa fija/completa/selectiva y sus controles planos. Esa comparación no entrena
ni valida automáticamente un predictor de costes CRC. El caso localizado
desfavorable se conserva y no se exige que la selectiva gane.

P01–P06: dominio, K, contabilidad, criticidad y costes explícitos. P07/P08/P10/P13:
secuencias, admisión, trazas e invariantes SID. P09: propuesta transaccional
condicionada a evidencia. P14/P15: coste integral y controles equivalentes.
P11: muestreo reproducible entre candidatos; sin masa usa respaldo convencional.
P12 y dominios continuos: diferidos por falta de un caso que requiera fase o una
medida continua. Suavizado y selección probabilística son experimentales y no se
adoptan como predeterminados. No se atribuyen propiedades físicas cuánticas al CRC.

## Evidencia

```powershell
uv run --locked python -m trinity verify-crc --stage behavior --output results/crc_behavior_run01
uv run --locked python -m trinity verify-crc --stage all --output results/crc_all_run01
```

Cada directorio debe ser nuevo. Se archivan reportes, fuentes, regresión, muestras
CSV/JSONL, trazas y hashes verificados antes y después. El límite de regresión CRC
es 900 s por comando; los plazos operacionales y del benchmark no se amplían.
Una corrida reducida, sin regresión o sin PDE nativa no cierra la etapa canónica
correspondiente. Corrección, evaluación completa y ventaja observada son campos
distintos. La política predeterminada no cambia por aprobar corrección.

Persistencia durable, red distribuida y GPU siguen fuera del perfil.
