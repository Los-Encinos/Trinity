# Trinity QCD — protocolo exploratorio ejecutable 0.2.0

Base: formalización 0.3.0 y plan exploratorio 0.1.0 adjuntos. Este protocolo
implementa las decisiones acordadas antes de la campaña. Los documentos y
resultados históricos conservan su identidad; no son resultados de esta ejecución.

## Ejecutar

```powershell
uv sync --locked --extra visualization
uv run --locked python -m trinity.qcd plan --config experiments/qcd/full.json
uv run --locked python -m trinity.qcd run --config experiments/qcd/full.json --output results/qcd_full_20261111
uv run --locked python -m trinity.qcd report --run results/qcd_full_20261111
uv run --locked python -m trinity.qcd audit --run results/qcd_full_20261111
uv run --locked python -m trinity.qcd reproduce --run results/qcd_full_20261111 --output results/qcd_replay --job p1-scan-beta-04
```

La salida debe ser nueva. `run --resume --output <corrida>` conserva intentos y
reanuda únicamente trabajos no ejecutados, dentro del presupuesto restante. Las
fuentes se archivan y se ejecutan desde `snapshot`, incluso si luego cambia el
árbol de trabajo. `sources.zip` contiene fuentes no rastreadas, tests, configuración,
lock y referencias. El entorno usa Python 3.12, float64/complex128 y un hilo numérico.

## Matriz y controles

- P1: nueve beta en [pi/12,5pi/12], 25 fases en [0,2pi], C0–C3,
  tau=.5/1/2, epsilon=0/.01/.05, shots=128/1024/8192, catálogos=3/4/8,
  desfasado=0/.01/.05/1. Barridos unifactoriales y oráculos independientes.
- P1 aprendizaje y P2: 10 datasets, 32/16/128 train/validation/test, 128 OOD,
  cinco inicializaciones, 500 actualizaciones máximas, Adam .03. Selección
  exclusivamente por validación cada diez actualizaciones. Se preservan todos los
  datos, pasos, gradientes, checkpoints y predicciones. P2 contiene beta y XOR
  continuo con ruido .2; su generador está en `make_dataset`.
- P3: treinta trayectorias, 256 episodios, bloques 8/32 y TTL 2/16; H/plano
  con/sin memoria e información ideal/ausente. Siete controles de falsación.
- P4: diez familias de cada biblioteca (puertas y funciones módulo 17), veinte
  solicitudes por familia/configuración; profundidad 2/4/6, catálogos 8/16/32,
  Tiers 1/2/3; reutilización y agrupaciones favorables/desfavorables. UCS con
  10 000 expansiones por solicitud; oráculo exhaustivo hasta profundidad cuatro.
- P5: mallas 7/15/31/63, tres familias y seis brazos, cinco repeticiones más
  calentamiento. Stencil independiente, residual<=1e-10 y error discreto<=1e-8.
  Prueba continua separada para convergencia de segundo orden.

P1/P2 conservan 2350 entrenamientos y nueve barridos. Para evitar repetir la
importación del entorno por cada brazo, los entrenamientos pareados se agrupan en
150 procesos por dataset/inicialización, con orden rotativo y tiempo por brazo.
P3/P4 también agrupan brazos pareados. Su RSS se informa solo para el proceso
compartido. P5 conserva un proceso nuevo por intento. Esta decisión de ejecución
no altera los datos, semillas, objetivos, actualizaciones ni número de brazos.

## Decisiones, límites y aceptación

H es clásica. La geometría no genera puertas ni permisos; los campos no son
amplitudes. A1 mantiene las tres etiquetas y F3, con relleno explícito. Los
oráculos analíticos del barrido son controles sin entrenamiento. La selección
clásica durante entrenamiento se evalúa por su expectativa exacta; los shots se
estudian por separado y no representan hardware.

P4 usa la misma búsqueda y capacidad en todos los brazos: mide organización,
mediación y reutilización. P5 usa precondicionamiento diagonal y una corrección
gruesa compartida con el control plano; no implementa Schwarz ni un solver cuántico.
El seno suave es un autovector. La familia multiescala aumenta también su contenido
espectral con n. La solución manufacturada discreta prueba el solver; la prueba
continua independiente prueba discretización.

Conformidad: geometría normalizada 1e-12; unitariedad y probabilidad 1e-10;
gradientes 1e-6*max(1,|g|). La puerta de conformidad bloquea la campaña si falla.
El éxito técnico no exige una ventaja experimental. Regret A1<=.005 y ganancia
contextual>=.005 son objetivos exploratorios, no criterios para excluir corridas.

Presupuesto: 24 h y 16 GiB, incluyendo conformidad y reserva de auditoría.
Timeouts por trabajo 300 s (P2 900 s). Las fases tienen reservas 2/6/2/5/7 h
para P1–P5 y transfieren tiempo no utilizado hacia adelante. No se reintentan
automáticamente fallos. Los casos pendientes quedan enumerados y justificados.

## Evidencia

`plan.json` enumera cada trabajo; `manifest.json` registra ejecución y límites;
`raw` conserva observaciones; `analysis` contiene tablas, IC, figuras y reporte.
Los IC bootstrap95% usan 10 000 remuestreos de datasets/trayectorias/familias.
Inicializaciones, episodios correlacionados y repeticiones temporales son anidados.
Las comparaciones son exploratorias y no ajustadas por multiplicidad.

Extensiones fuera del alcance acordado: paseo, H cuántica, entrenamiento online,
hardware, construcción geométrica general y síntesis optimizada a puertas.
Los conteos físicos no disponibles se registran como nulos.
