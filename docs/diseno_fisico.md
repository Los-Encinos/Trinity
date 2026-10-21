# Diseño físico del núcleo verificable

Esta implementación traduce las ecuaciones (5)-(11) y los generadores de la sección
7.2 de `references/Trinity_Propuesta_v0_1_1.pdf` a código verificable. La versión del
paquete sigue siendo 0.1.0; este trabajo prepara el fundamento para Trinity v0.2.

## Procedencia de las decisiones

| Elemento | Categoría | Fuente o alcance |
| --- | --- | --- |
| Centro, radio, superficie y bola | Definición existente | Sección 3.1 |
| Volumen y fracción para dos bolas iguales | Definición existente | Ecuaciones (5)-(6) y apéndice B.1 |
| Asociación de geometría a un operador | Hipótesis propuesta | A3-A4; no se establece un mecanismo físico |
| Regla `theta = lambda*g` | Hipótesis propuesta | Ecuación (7); su cálculo es determinista |
| Exponencial de Pauli y evolución de dos cúbits | Definición existente | Ecuaciones (4), (7)-(11) |
| Generadores XX12 y ZZ23 | Definición existente | Sección 7.2 |
| Centros, estado y observable del caso de tres cúbits | Convención de implementación | Parámetros de prueba declarados abajo |
| Activar solo parejas circulares seleccionadas | Convención de implementación | Satisface la implicación de (1), sin definir la política general |
| Orden tensorial, precisión y tolerancias | Convención de implementación | Contratos numéricos de esta entrega |
| Primera generación de parejas iguales | Construcción candidata y elección R1 | Sección 8 y protocolo R1 |
| Interacciones triples, generaciones sucesivas y canales | Problema pendiente | `RESEARCH_ROADMAP.md` |

## Componentes y flujo

`geometry` describe una pareja; `coupling` aplica la política de activación y calcula
su ángulo; `operations` construye y aplica matrices; `evaluation` coordina el caso.
El álgebra es independiente de la geometría: recibe soportes, ángulos y registros.
`cases` aporta configuraciones de referencia. Ninguna capa inferior importa la evaluación.
`protocol_3q` verifica el caso versionado y sus controles sobre esas capas;
`protocol_record` añade procedencia y escritura de informes a su resultado.

`entanglement` calcula diagnósticos puros de tres cúbits y negatividad de parejas,
sin depender de geometría. `protocol_entanglement` añade referencias independientes,
controles y barrido simétrico con aceptación por etapas. `entanglement_record`
exporta registros y figuras. Ambos protocolos comparten comparación numérica,
serialización y procedencia; conservan preparaciones y referencias distintas.

`recursion` construye una primera generación de parejas iguales y registra linajes
sin importar el motor cuántico. `protocol_recursion` contrasta la construcción
con referencias y cuadratura; `recursion_record` exporta procedencia y figuras.
`generate_first_generation(geometry, selected_pairs, eta=0.5)` devuelve
`FirstGenerationResult`: G0, G1, intentos y auditoría de coincidencias. La vista
acumulada admite radios diferentes y no se convierte en `Geometry`.

- `Sphere(id, center, radius)` conserva datos finitos y un radio positivo.
- `Geometry(spheres, length_unit="arbitrary")` conserva orden e identificadores únicos.
  Radios exactamente iguales; una etiqueta común declara las unidades sin convertirlas.
- `intersect_pair(geometry, participants)` devuelve `PairIntersection`: participantes,
  distancia, relación superficial, volumen y fracción normalizada. No activa operaciones.
- `couple_pair(geometry, participants, strength)` exige `0 < d < 2r` y devuelve
  `PairCoupling`, con descriptor, intensidad adimensional y ángulo en radianes.
- `PauliOperation(support, paulis, angle)` asocia cada letra X/Y/Z al identificador
  en la misma posición del soporte. `generator(register)` inserta identidades y
  `unitary(register)` usa `scipy.linalg.expm`.
- `PairTerm(name, support, paulis, strength)` declara un término geométrico.
- `ModelCase(geometry, terms, initial_state, schedule, observables={})` reúne entradas.
  Cada término seleccionado debe aparecer en el calendario; se permiten repeticiones
  deliberadas. Nombres de términos únicos; varios términos pueden compartir pareja.
  Un caso sin términos y con calendario vacío representa la identidad.
- `evaluate(case)` devuelve `EvaluationResult`, incluidos ángulos, generadores,
  operadores individuales y compuesto, estado, densidad, reducciones de cada cúbit,
  entropías, esperanzas y errores de consistencia. No escribe archivos.

La evaluación geométrica está limitada a dos o tres cúbits. El contrato algebraico
admite soportes mayores, sin inferir para ellos activación, volumen ni acoplamiento.
El protocolo R1 implementa solo G0 -> G1, con geometría independiente del registro cuántico.

## Convenciones numéricas

El orden de `Geometry.ids` es el orden tensorial, de izquierda a derecha. En dos
cúbits la base es `00, 01, 10, 11`. El soporte puede venir en otro orden: sus letras
siguen asociadas a sus identificadores, sin ordenar ni permutar silenciosamente.
Un calendario `("A", "B")` aplica A primero y produce `U_B @ U_A`.

La geometría usa reales de doble precisión; los estados y matrices son `complex128`.
Las tolerancias algebraicas son `atol=rtol=1e-12`; la comparación de entropía usa
error absoluto `1e-10`. Los errores matriciales reportados usan norma de Frobenius.
La positividad se informa como `max(0, -min(eigenvalues))`, incluida cada reducción.

La clasificación superficial compara los valores representados sin ajustar las
fronteras con una tolerancia: coincidencia `d=0`, circular `0<d/r<2`, tangencia
`d/r=2`, separación `d/r>2`. Un cambio de coordenadas cerca de una frontera puede
alterar esa clasificación por redondeo. Las pruebas de invariancia de las parejas
activadas usan configuraciones alejadas de esas fronteras. Para escalas cuyo volumen
positivo no sea representable se exige reescalar las unidades y se devuelve un error.

Los estados deben estar normalizados y tener dimensión compatible; las densidades
deben ser hermíticas, positivas dentro de tolerancia y de traza uno. Se rechazan
entradas inválidas mediante `ValueError`. No se renormalizan ni reparan matrices.
Solo `entropy` ajusta autovalores negativos de magnitud <= `1e-12` a cero; no cambia
la matriz ni renormaliza el espectro. Usa logaritmos en base dos y `0 log(0)=0`.
La entropía reducida mide entrelazamiento bipartito cuando el estado conjunto es puro;
no se generaliza esa interpretación a densidades mixtas.

`partial_trace(rho, keep)` usa índices tensoriales desde cero y conserva el orden
solicitado; `keep=()` produce la traza como matriz 1x1. `expectation` admite ket o
densidad y exige un observable hermítico de dimensión compatible.

## Casos reproducibles

### Dos cúbits

`two_qubit_case(distance=1, strength=pi/4)` usa centros `(0,0,0)` y `(d,0,0)`,
radio uno, estado `|++>` y generador ZZ. `TABLE_DISTANCES` contiene las siete
distancias del cuadro 1. Las pruebas contrastan ecuaciones (5)-(11) sin usar la
tabla redondeada como entrada. La tabla solo comprueba la presentación a seis decimales.

Las funciones geométricas y algebraicas admiten los límites `d=0` y `d=2r`.
El constructor del caso los rechaza porque su política requiere una pareja circular.
Para `d>2r` el volumen y la fracción son cero. El control `|00>` solo adquiere una
fase global bajo ZZ; el control de acoplamiento cero conserva el estado inicial.

### Tres cúbits

`three_qubit_case(schedule=("A", "B"))` fija centros `(0,0,0)`, `(1,0,0)` y
`(2,0,0)`, radios uno, estado `|000>` y fortalezas `lambda_A=lambda_B=pi/4`.
Selecciona 12 y 23: `P_A=XXI`, `P_B=IZZ`, con `alpha=beta=5*pi/64`.
La pareja 13 es tangente y no se selecciona. El observable es `XXI`.
Estas elecciones son parámetros de prueba; el documento únicamente proporciona
los generadores y la posibilidad de composición no conmutativa para este caso.

Aplicar A y después B produce amplitudes no nulas
`cos(alpha)*exp(-i*beta)` en `000` y `-i*sin(alpha)*exp(i*beta)` en `110`.
De ellas se obtiene `<XXI> = sin(2*alpha)*sin(2*beta)`.
Aplicar B y después A produce una fase global `exp(-i*beta)` multiplicando
`cos(alpha)|000> - i*sin(alpha)|110>`, cuya esperanza de XXI es cero.
Los valores de referencia son aproximadamente `0.2222148834901989` y `0`.
La comparación de densidades comprueba que la diferencia excede una fase global.

### Protocolo 3Q v0.1

`three_qubit_protocol_case` conserva un caso distinto con centros `(-1.5,0,0)`,
`(0,0,0)`, `(1.5,0,0)`, radios uno y unidad L. Las parejas seleccionadas 12 y 23
son circulares; la pareja 13 está separada. Se obtienen fracciones `11/128` y
ángulos `11*pi/512`. Añade el observable YXZ y verifica explícitamente que el
tercer cúbit permanece separable en `|0>` para esta preparación.

`run_protocol_3q` evalúa 14 casos y contrasta sus predicciones, controles e
invariancias. La especificación y el comando de reproducción están en
[Trinity_Protocolo_3Q_v0_1.md](Trinity_Protocolo_3Q_v0_1.md). Los valores y
referencias se conservan en el informe, sin renormalizar estados para aceptarlos.

## Verificación y uso

El [protocolo de entrelazamiento](Trinity_Protocolo_3Q_Entanglement_v0_1.md) añade
`three_qubit_entanglement_case`, `ThreeQubitDiagnostics`, `pair_negativity`,
`three_tangle`, `diagnose_three_qubit_state` y `run_entanglement_protocol`.
Sus constructores aceptan exclusivamente la familia y dimensiones documentadas.
La clasificación numérica no confunde un valor por debajo del umbral con una
demostración de separabilidad. Las preparaciones GHZ y W calibran esa distinción.

```python
from trinity import evaluate, three_qubit_case, two_qubit_case

two = evaluate(two_qubit_case())
forward = evaluate(three_qubit_case(("A", "B")))
reverse = evaluate(three_qubit_case(("B", "A")))
print(two.entropies, forward.observables, reverse.observables)
```

Las pruebas integran discos para comprobar el volumen, emplean fórmulas analíticas
para los estados y exponenciales, y usan QuTiP para contrastar evoluciones y trazas
parciales. Incluyen entradas inválidas, orden de soportes, controles conmutativos,
repetición del calendario, invariancias y copia de entradas mutables.

El notebook `01_core_verification.ipynb` es un recorrido de funcionamiento con tablas
pequeñas e identidades comprobadas. Se guarda sin salidas. pytest ejecuta ambos
notebooks desde cero con su propio intérprete y conserva las copias ejecutadas solo
en su directorio temporal. Ejecutar desde la raíz:

```powershell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

Las comprobaciones establecen conformidad con el modelo y sus convenciones.
La utilidad científica y las comparaciones de recursos requieren los protocolos
pendientes en el roadmap.
