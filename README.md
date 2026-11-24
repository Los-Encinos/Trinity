# Trinity: núcleo verificable

La [plataforma unificada v0.1](docs/Trinity_Plataforma_Unificada_v0_1.md) compone
adaptadores por dominio, CRC/SID opcionales y un puente de inferencia QCD en P6.
Incluye topología compilada con información equivalente, configuraciones estrictas,
campañas aisladas, auditoría y replay. Su [protocolo](experiments/platform/protocol.md)
separa integración funcional y resultados exploratorios de cualquier ventaja.

La implementación [Trinity QCD 0.3.0](experiments/qcd/README.md) añade un núcleo
modular de referencias, relevancia, SELECT, aprendizaje, memoria y composición,
con una campaña exploratoria P1–P5 y evidencia separada de los protocolos históricos.
La [matriz de trazabilidad](experiments/qcd/traceability.md) vincula sus definiciones,
pruebas y artefactos. El estado efectivo de cada campaña lo determina su manifiesto.

El [banco integrado P6](experiments/p6/README.md) incorpora simulador simbólico,
oráculo independiente, cinco brazos emparejados y puertas separadas de piloto y
confirmación. Su [protocolo ejecutable](experiments/p6/protocol.md) conserva
límites de 24 horas/16 GiB y exige evidencia antes de declarar una ventaja.

Biblioteca Python para verificar la correspondencia propuesta entre intersecciones
esféricas y operaciones cuánticas de Trinity v0.1. Implementa el caso analítico de
dos cúbits (ecuaciones 5-11) y el caso de tres cúbits con XX12 y ZZ23 en orden
explícito. Incluye pruebas deterministas y un notebook explicativo.

El alcance es de funcionamiento: identidades analíticas, consistencia numérica y
contraste independiente con QuTiP. Las preguntas de investigación pendientes y sus
condiciones de implementación se conservan en el roadmap.

## Inicio rápido en Windows / PowerShell

Instala `uv` siguiendo [la guía de instalación](docs/entorno.md). Desde la raíz:

```powershell
uv sync --locked
uv run --locked python -m trinity doctor
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked jupyter lab
```

No es necesario activar `.venv`. Los grupos `dev` y `notebooks` se instalan por
defecto. El notebook `notebooks/00_environment_check.ipynb` verifica la instalación;
`notebooks/01_core_verification.ipynb` recorre el núcleo y comprueba ambos casos.
En JupyterLab selecciona el kernel **Python 3 (ipykernel)** del entorno iniciado.

## Uso de la biblioteca

```python
from trinity import evaluate, three_qubit_case, two_qubit_case

two = evaluate(two_qubit_case(distance=1))
forward = evaluate(three_qubit_case(("A", "B")))
reverse = evaluate(three_qubit_case(("B", "A")))
print(two.entropies["q1"])  # aproximadamente 0.323620
print(forward.observables["XXI"])  # aproximadamente 0.2222148834901989
print(reverse.observables["XXI"])  # 0 dentro de la tolerancia numérica
```

La geometría exige radios iguales. Las parejas se seleccionan explícitamente y
deben tener intersección circular. El primer cúbit es el factor tensorial izquierdo;
el calendario `(A, B)` produce `U_B @ U_A`. La evaluación geométrica admite dos o
tres cúbits. La primitiva algebraica de Pauli admite soportes mayores sin asignarles
reglas geométricas adicionales. Véanse contratos y tolerancias en el diseño físico.

## Documentación

- [TVS 1.0: construcción del atlas Quarto y verificación visual](docs/Trinity_TVS_Guia_Operacion.md)

- [v0.5–v0.6: optimización y autonomía regional; resultados validados](docs/Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md)
- [v0.5–v0.6: contrato de optimización y autonomía regional](experiments/trinity_optimization_v0_5_v0_6.md)
- [Diseño y uso de los solucionadores regionales](docs/Trinity_Optimizacion_Autonomia_Diseno.md)
- [v0.4: costes, escalabilidad y estancamiento; resultados validados](docs/Trinity_Resultado_Escalabilidad_v0_4.md)
- [Contrato de la revisión regional dispersa v0.4](experiments/poisson_v0_4_regional.md)
- [v0.3: contrato y ejecución del experimento Poisson](experiments/poisson_v0_3.md)
- [Resultados de Poisson v0.3: corrida aceptada y límites](docs/Trinity_Resultado_Poisson_v0_3.md)
- [Evidencia conservada y auditoría de v0.2](docs/Trinity_Evidencia_v0_2.md)
- [v0.2: arquitectura integrada, mensajes y trabajo sin respuestas precargadas](docs/Trinity_Protocolo_Arquitectura_v0_2.md)
- [Trazabilidad de v0.2 y decisiones experimentales](docs/Trinity_Matriz_Trazabilidad_v0_2.md)
- [H1-H5: arquitectura, actores, tareas y comparación](docs/Trinity_Protocolo_Arquitectura_v0_1.md)
- [Matriz de trazabilidad y discrepancias documentales](docs/Trinity_Matriz_Trazabilidad_v0_1.md)
- [R1: primera generación geométrica interior](docs/Trinity_Protocolo_Recursividad_R1_v0_1.md)
- [Entrelazamiento 3Q: definiciones, controles y barrido simétrico](docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md)
- [Protocolo de verificación 3Q v0.1 y predicciones](docs/Trinity_Protocolo_3Q_v0_1.md)
- [Diseño físico, contratos, convenciones y procedencia](docs/diseno_fisico.md)
- [Preguntas abiertas y condiciones de avance](docs/RESEARCH_ROADMAP.md)
- [Instalación, CLI, notebooks y resolución de problemas](docs/entorno.md)
- [Herramientas y prioridades](docs/herramientas.md)
- [Reproducibilidad y convenciones para investigación](docs/reproducibilidad.md)
- [Registro de verificación de esta entrega](docs/verificacion.md)
- [Procedencia de la propuesta](references/README.md)

## Experimento numérico Poisson v0.3

```powershell
uv run --locked python -m trinity verify-poisson --stage all --output results/poisson_v0_3_run03
```

Ejecuta seis variantes sobre el mismo sistema 3D, 30 repeticiones por variante,
calentamientos y perfiles separados, procesos aislados, evaluación externa,
auditoría de correcciones y regresión. La carpeta debe ser nueva. El manifiesto
decide el cierre; no se exige que Trinity gane. `--stage fixed`,
`--repetitions 1` o `--skip-regression` conservan registros de desarrollo y nunca
aceptan una corrida como validación de v0.3. El contrato numérico es independiente
de los operadores enteros y del núcleo cuántico.

## Protocolo 3Q con registro reproducible

```powershell
uv run --locked python -m trinity verify-3q --output results/trinity_3q_v0_1_run01
```

El caso `trinity-3q-v0.1` usa separación adyacente `a=1.5r`, con la pareja exterior
separada. Ejecuta ambos órdenes y seis controles en ambos órdenes: 14 evaluaciones
con referencias analíticas y contraste con QuTiP. La diferencia prevista de XXI es
aproximadamente `0.0181119671022801`; el tercer cúbit permanece separado en `|0>`.
El caso anterior `three_qubit_case`, con `a=r`, conserva sus parámetros y resultados.

Cada corrida guarda `report.json`, `manifest.json` y `summary.md`, incluidos errores,
versiones, revisión, cambios pendientes y hashes. Usar un directorio nuevo para cada
corrida; las salidas se ignoran en Git. Véase el protocolo para criterios e interpretación.

## Entrelazamiento dependiente del orden

```powershell
uv run --locked python -m trinity verify-3q-entanglement --stage symmetric --output results/trinity_3q_entanglement_v0_1_run01
```

El protocolo `trinity-3q-entanglement-v0.1` prepara `|00+>` y verifica el caso fijo
antes de un barrido de nueve separaciones simétricas. AB produce entrelazamiento
genuinamente tripartito en esta familia; BA conserva la factorización 12|3.
Las reducciones de parejas, negatividades y 3-tangle distinguen propiedades
diferentes. El diagnóstico numérico conserva su umbral separado de la clasificación
analítica. `--stage fixed` ejecuta únicamente el caso fijo y sus controles.

La salida incluye JSON, resumen Markdown, CSV, figuras PNG/SVG y una copia ZIP de
las fuentes identificadas por hashes. Cada corrida requiere un directorio nuevo.
Se reutilizan NumPy, SciPy, QuTiP y Matplotlib del entorno bloqueado.

Biblioteca, diagnóstico y verificadores en `src/trinity/`; pruebas en `tests/`;
espacio para investigación posterior en `experiments/` y salidas en `results/`.
Los notebooks fuente se conservan sin salidas; pytest escribe las ejecuciones solo
en directorios temporales. Las generaciones posteriores a R1 y los canales entre
generaciones permanecen pendientes.

## Primera generación geométrica R1

```powershell
uv run --locked python -m trinity verify-recursion-r1 --output results/trinity_recursion_r1_v0_1_run01
```

`generate_first_generation` construye hijas de parejas circulares seleccionadas,
con centroide analítico y verificación de contención. Conserva generaciones,
intentos inactivos, candidatos no resueltos y todos los linajes. El protocolo
comprueba 28 casos y controles con referencias y cuadratura independiente.
La salida incluye JSON, Markdown, fuentes archivadas y figuras 3D/cortes 2D PNG/SVG.
Cada corrida exige una carpeta nueva. La generación geométrica no cambia el registro cuántico.

No se ha elegido una licencia de distribución. Antes de publicar el repositorio,
los autores deberán definir la licencia del código y los permisos del documento.

## Arquitectura recursiva experimental H1-H5

```powershell
uv run --locked python -m trinity verify-architecture --stage behavior --output results/architecture_behavior_run01
uv run --locked python -m trinity verify-architecture --stage all --output results/architecture_all_run01
```

El nuevo modelo separa módulos, mundos, Tiers, generaciones y comunicación. Incluye
coordinadoras asyncio con colas reales, contratos de tareas, responsabilidad hasta
Tier 100 y crecimiento limitado con reutilización. `behavior` recorre E01-E10;
`all` añade 270 mediciones de reducción entera frente a dos comparadores clásicos.
Cada corrida ejecuta pytest, Ruff y formato, y archiva las fuentes efectivas.

La auditoría visual distingue 259 instancias de 229 bolas y una extensión total de
4r; una errata controlada fija la interpretación operativa y conserva las fuentes
originales para trazabilidad. Los operadores de comportamiento
son enteros deterministas de prueba; geometría y tareas no modifican registros
cuánticos. La comparación mide costes y no acredita aprendizaje o ventaja cuántica.

## Arquitectura integrada v0.2

```powershell
uv run --locked python -m trinity verify-architecture-v2 --stage all --output results/architecture_v0_2_all_run01
```

`TaskSpec` recibe un DAG de suma, producto y comparación con sus entradas, sin
resultado esperado. `TrinityEngine` asigna módulos, procesa los once mensajes
documentales por buzón, crea o reutiliza coordinadoras y entrega certificados.
La envolvente puede mediar cuando no hay intersección admisible. Las relaciones
persistentes y los datos de tareas se mantienen separados durante la sesión.

La corrida conserva fuentes, hashes, mensajes, certificados, estados y regresión.
`--stage behavior` omite la comparación; `--stage all` agrega 270 mediciones de
los mismos flujos frente a grafo y jerarquía. Una carpeta nueva es obligatoria;
`--skip-regression` y las mallas personalizadas no cierran la corrida completa.

## Perfil SID v0.1

El perfil de variables versionadas, épocas e incrementalidad se ejecuta con
`uv run --locked python -m trinity verify-sid --stage behavior --output results/sid_run01`.
El directorio de salida debe ser nuevo. La etapa `all` añade los tres comparadores
y la malla experimental; omitir regresión o reducir la malla no acepta el cierre.
Véanse el [protocolo SID](docs/Trinity_Protocolo_SID_v0_1.md) y el
[contrato experimental](experiments/sid_v0_1.md). El motor v0.2 conserva sus contratos.
- [SID + CRC v0.2: planificación opcional, CPU local y contratos](docs/Trinity_SID_CRC_v0_2.md)
- [Malla y criterios de evaluación CRC](experiments/crc_v0_2.md)

## Suite experimental unificada TU-0.1

La suite TU-P01–TU-T07 incorpora simulación discreta, incrementalidad, selección
QCD, cobertura/rutas, contratos y recuperación, con controles por dominio.
La [documentación de implementación](docs/Trinity_TU_Implementacion_v0_1.md)
describe capacidades, bloqueos, presupuestos, conformidad y límites de evidencia.
El [registro de verificación TU](docs/Trinity_TU_Verificacion_v0_1.md) identifica
los snapshots y las pruebas ejecutadas.
El [protocolo científico congelado](experiments/tu/protocol.md) conserva su hash.

```powershell
uv run --locked python -m trinity.platform plan --config experiments/tu/configs/tu-p01-validate.json
uv run --locked python -m trinity.platform validate --config experiments/tu/configs/tu-p01-validate.json
```

Los perfiles están en `experiments/tu/configs/`. Las plantillas principales exigen
piloto y preregistración reales; esta entrega no lanza las campañas científicas.
