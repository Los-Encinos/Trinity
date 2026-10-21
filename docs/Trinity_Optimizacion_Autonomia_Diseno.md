# Optimización y autonomía regional: interfaces y responsabilidades

La v0.4 se conserva ejecutable en `trinity.poisson_scaling`. La v0.5 está en
`trinity.poisson_optimized.OptimizedRegionalPCG`: misma firma, aritmética y salida
auditada, con caches privados, buffers y hashing incremental. No se sustituyen
los motores anteriores por defecto. Su clave de cache identifica operador,
malla, tipo y regla geométrica; la duración es una instancia. Por defecto toma
vistas de solo lectura y rechaza cambios al verificar las huellas antes y después
de resolver; `copy_problem=True` permite aislar también la propiedad de los datos.

La v0.6 está en `trinity.regional_autonomy.AutonomousRegionalSolver`. Es un
experimento clásico serial separado de los registros y operadores cuánticos.
Su organización utiliza el StructuralRegistry existente, mundos, genealogía,
responsabilidades y permisos. No añade un motor genérico de grafos.

## Contrato local

```python
from trinity.world_solver import BoundaryState, SolveBudget, WorldSolver

world = WorldSolver(local_operator, integer_coordinates, method="direct")
boundary = BoundaryState.for_rhs("task-1", 1, local_rhs)
result = world.solve(local_rhs, boundary, tolerance=1e-11, budget=SolveBudget())
result.verify_contract(boundary, world.operator_sha256, 1e-11)
```

El constructor posee una instantánea del operador y sus factores. `solve` acepta
rhs, frontera versionada, tolerancia y presupuesto. La frontera liga tarea,
revisión y hash del rhs. Las revisiones obsoletas y duplicadas se rechazan.
`WorldResult` devuelve valor inmutable, residuo verdadero, iteraciones, estado,
frontera y evidencia ligada al operador. El digest detecta alteraciones; la
verificación numérica local y la evaluación externa acreditan la precisión.
Una tarea cancelada no produce un resultado presentado como convergente.

El método multinivel usa un contrato local inexacto declarado (residuo <=0.5)
porque actúa como precondicionador. El método directo exige <=1e-11. FGMRES admite
esta variación. El solver global exige 5e-13 antes de cerrar; el evaluador externo
exige residuo <=1e-10 y error <=1e-8. No se entrega la solución manufacturada
al ejecutor. No se relajan las comprobaciones de v0.5.

## Propiedad y comunicación

Los puntos compartidos tienen un único propietario, la primera progenitora por
identidad. Cada mundo resuelve su sistema principal solapado y conserva vectores,
factores y niveles numéricos privados. Los puntos sin región son responsabilidad
de E mediante una corrección diagonal explícita.

El flujo regional es Pi → Li → Pi → H → Pi. Li responde en Wi; H combina en W y
reparte el resultado entre sus progenitoras. Pi reporta a E, su envolvente inmediata.
La responsabilidad de H está declarada en índices del problema, no se identifica
con el volumen de su pequeña esfera. Las filas del operador intercambian solo los
valores necesarios; los vectores de Krylov permanecen particionados. E coordina
escalares de FGMRES y reúne la salida fina al finalizar.

WorldMessage mantiene los diez campos lógicos del protocolo; el digest adicional
de transporte protege su payload inmutable. `created_at` es un reloj lógico
determinista. WorldBus verifica tarea, revisión, identidad de mensaje, contexto,
permisos, finitud e integridad, y mantiene un ledger reconstruible. Los rechazos
y fallos no se transforman en resultados válidos. Los errores locales ascienden
Li → Pi → E; CANCEL desciende por las envolventes inmediatas.

## Capacidad interior real

La semilla abre un mundo dentro de Li. Sus dos progenitoras de radio r/3 y centros
c ± r/4 e_z cooperan mediante una hija central de radio r/24. Son Tier 3, con
generaciones 0,0 y 1. La hija suma correcciones, reparte por propiedad única y las
progenitoras devuelven WORLD_RESULT a Li. Hay trabajo numérico real: directo hasta
343 puntos por semilla y multinivel por encima. Los niveles numéricos no añaden Tiers.

RESOURCE_REQUEST asciende Li → Pi → E; TASK_ASSIGN o ERROR retorna por el camino
inmediato. La creación usa un registro candidato y solo se publica con geometría
y responsabilidad verificadas. Se conserva la geometría anterior, se limita a
una expansión por mundo y a 32 módulos/Tier 3. Reutilizar capacidad no duplica
módulos. Si se deniega presupuesto, el mundo continúa con su capacidad anterior.

La política selectiva usa residuos verdaderos propios de cada región: tres
ventanas sucesivas de diez observaciones con reducción inferior al 10% y residuo
>1e-8. La política completa usa desde el principio el mismo catálogo; la fija
conserva solo el solucionador local base. La activación no acredita utilidad por sí sola.

## Ejecución y controles

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
uv run --locked python experiments/run_trinity_optimization.py --stage all --output results/trinity_optimization_run01
uv run --locked python experiments/run_trinity_optimization.py --audit results/trinity_optimization_run01
uv run --locked python experiments/summarize_trinity_optimization.py results/trinity_optimization_run01
uv run --locked python experiments/review_trinity_report.py results/trinity_optimization_run01
```

`--stage overhead` o `--stage autonomy` permiten separar etapas. `--pilot` no
constituye aceptación. Cada carpeta de salida debe ser nueva. El supervisor
mantiene la referencia externa, verifica un stencil independiente y aplica
512 MiB/300 s en procesos nuevos con un hilo. Los fallos se conservan.

FlatControl comparte los mismos kernels y políticas sin transporte: permite
aislar ese coste, pero no es una implementación numérica independiente. La
solución manufacturada, el stencil externo y las pruebas contra SciPy aportan
controles independientes. Los bytes son lógicos; no se simula una red física.
El cierre derivado verifica todas las muestras, equivalencia y replay, conservando
el manifiesto bruto. El contrato predeclarado y los resultados delimitan cualquier
afirmación de rendimiento.

La revisión final del informe es un paso de presentación separado: normaliza
la codificación de texto en Windows y añade comprobaciones y límites del cierre.
Las fuentes numéricas congeladas y la evidencia bruta permanecen intactas.
