# Trinity: núcleo verificable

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

- [Diseño físico, contratos, convenciones y procedencia](docs/diseno_fisico.md)
- [Preguntas abiertas y condiciones de avance](docs/RESEARCH_ROADMAP.md)
- [Instalación, CLI, notebooks y resolución de problemas](docs/entorno.md)
- [Herramientas y prioridades](docs/herramientas.md)
- [Reproducibilidad y convenciones para investigación](docs/reproducibilidad.md)
- [Registro de verificación de esta entrega](docs/verificacion.md)
- [Procedencia de la propuesta](references/README.md)

Biblioteca y diagnóstico en `src/trinity/`; pruebas en `tests/`; espacios reservados
para protocolos de investigación en `experiments/` y resultados en `results/`.
Los notebooks fuente se conservan sin salidas; pytest escribe las ejecuciones solo
en directorios temporales. No se implementan todavía recursividad ni canales entre generaciones.

No se ha elegido una licencia de distribución. Antes de publicar el repositorio,
los autores deberán definir la licencia del código y los permisos del documento.
