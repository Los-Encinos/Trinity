# Instalación y operación

## Plataforma de referencia

Windows x86-64, PowerShell y CPython **3.12.15**. La versión global de Python no se
reemplaza. `uv` mantiene el intérprete administrado y crea `.venv` para el proyecto.
`pyproject.toml` admite la familia 3.12; `.python-version` y el diagnóstico exigen
el parche validado. Cualquier cambio de parche debe actualizar ambos y verificarse.

## Instalar desde una copia limpia

Instala Git si necesitas clonar el repositorio. La entrega actual es local y no
tiene un remoto publicado. Copia o clona el proyecto y abre PowerShell en su raíz.

Instalación oficial de `uv`, sin modificar automáticamente el PATH:

```powershell
$env:UV_NO_MODIFY_PATH = '1'
Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression
$env:Path = "$HOME\.local\bin;$env:Path"
uv --version
```

La asignación del PATH afecta solo a esta sesión. En otra terminal repítela o usa
`& "$HOME\.local\bin\uv.exe"` en lugar de `uv`. No requiere cambiar perfiles,
políticas de ejecución ni activar scripts del entorno.

```powershell
uv sync --locked
uv run --locked python -m trinity doctor
```

Se conservan versiones exactas y hashes de distribuciones en `uv.lock`.
`--locked` rechaza discrepancias entre el manifiesto y el bloqueo; no los actualiza.
La primera instalación requiere internet. Las siguientes pueden aprovechar la caché.
`uv` instala el paquete local en modo editable.
El pin solicita automáticamente Python 3.12.15 si todavía no está disponible.

### Incidencia observada con el enlace de Python en Windows

Con uv 0.13.1, `uv python install` descargó correctamente el intérprete pero terminó
con `Missing expected target directory for Python minor version link`. La creación
del entorno mediante `uv sync --locked` sí funcionó. Es una incidencia de enlaces
de Windows [reportada en uv](https://github.com/astral-sh/uv/issues/19622).
Si la instalación automática encuentra ese mismo error después de descargar Python,
comprueba que exista el ejecutable administrado y úsalo explícitamente:

```powershell
$trinityPython = "$env:APPDATA\uv\python\cpython-3.12.15-windows-x86_64-none\python.exe"
if (-not (Test-Path -LiteralPath $trinityPython)) { throw 'Falta el intérprete administrado' }
& $trinityPython --version
uv sync --locked --python $trinityPython
uv run --locked python -m trinity doctor
```

Esta alternativa no modifica la instalación global de Python. No borres el almacén
de intérpretes para resolver el enlace; puede contener otros entornos en uso.

Se exige distribución binaria para dependencias externas (`tool.uv.no-build`).
El paquete local editable es la única construcción del proyecto. No se necesitan
compiladores. Si una dependencia deja de ofrecer un wheel compatible, revisa sus
versiones y el bloqueo antes de retirar esta restricción.

## Comandos habituales

```powershell
uv run --locked python -m trinity doctor
uv run --locked python -m trinity doctor --json
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked jupyter lab
```

El diagnóstico no accede a la red. Informa intérprete, plataforma, entorno,
versiones e importación de las bibliotecas. Devuelve 1 si falta o falla una
dependencia obligatoria, el parche no coincide o no se usa un entorno virtual.
Los extras ausentes se indican como opcionales; si un extra instalado falla al
importarse, se muestra el error pero no invalida la instalación base.

## Jupyter

Inicia siempre Jupyter mediante `uv run --locked jupyter lab`. Abre
`notebooks/00_environment_check.ipynb`, selecciona **Python 3 (ipykernel)** y ejecuta
todas las celdas. Después abre `notebooks/01_core_verification.ipynb` para recorrer
los casos de dos y tres cúbits. Compara el intérprete mostrado con `trinity doctor`: deben señalar
el mismo Python de `.venv`. No es necesario registrar un kernel de usuario global.

Si Jupyter muestra un kernel de otra instalación, cierra ese servidor y vuelve a
iniciarlo con el comando anterior. El test automatizado lanza el kernel con la ruta
exacta del intérprete de pytest y exige coincidencia dentro del notebook.

Los notebooks se guardan en Git sin salidas ni contadores. Las ejecuciones de
comprobación se escriben únicamente en el directorio temporal de pytest.

## Extras diferidos

No se instalan en la configuración inicial. Están incluidos en `uv.lock`:

```powershell
uv sync --locked --extra circuits
uv run --locked --extra circuits python -m trinity doctor
uv sync --locked --extra visualization
uv run --locked --extra visualization python -m trinity doctor
# Para conservar ambos en una ejecución:
uv run --locked --all-extras python -m trinity doctor
# Volver a la base:
uv sync --locked
```

Usa los mismos indicadores `--extra` al ejecutar comandos que necesiten esos
paquetes: la sincronización automática de uv puede retirar extras no solicitados.
La resolución de extras no certifica su funcionamiento gráfico o científico.
PyVista podrá requerir controladores gráficos para renderizado interactivo.

## Recuperar sin borrar el entorno existente

Desde la raíz, crea y verifica un entorno nuevo en un directorio ignorado:

```powershell
$env:UV_PROJECT_ENVIRONMENT = '.venv-rebuild'
try {
    uv sync --locked
    uv run --locked python -m trinity doctor
    uv run --locked pytest
    uv run --locked ruff check .
    uv run --locked ruff format --check .
} finally {
    Remove-Item Env:UV_PROJECT_ENVIRONMENT -ErrorAction SilentlyContinue
}
```

Se conserva `.venv` y se puede comparar con `.venv-rebuild`. No copies entornos
entre máquinas: reconstruye con el bloqueo. La carpeta está en OneDrive; no uses
una `.venv` descargada o sincronizada desde otro equipo y evita sincronizar cachés
y entornos cuando configures OneDrive. `.gitignore` solo afecta a Git.

## Actualizaciones deliberadas

Conserva el estado actual del código en Git antes de actualizar. Para actualizar
una dependencia dentro de sus restricciones, por ejemplo NumPy:

```powershell
uv lock --upgrade-package numpy
uv sync --locked
uv run --locked python -m trinity doctor
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
git diff -- pyproject.toml uv.lock
```

Revisa el diff y actualiza el registro de verificación. Para volver a una versión
anterior, recupera de Git su manifiesto, bloqueo, pin de Python y código de
diagnóstico correspondientes, y ejecuta `uv sync --locked`. No edites `uv.lock`
manualmente ni uses `pip install` dentro de este entorno.

Fuentes: [uv](https://docs.astral.sh/uv/),
[QuTiP](https://qutip.readthedocs.io/en/stable/installation.html),
[Qiskit](https://quantum.cloud.ibm.com/docs/en/guides/install-qiskit),
[PyVista](https://docs.pyvista.org/getting-started/installation.html).
