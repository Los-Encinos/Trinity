$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    for ($pass = 0; $pass -lt 3; $pass++) {
        & lualatex -interaction=nonstopmode -halt-on-error -file-line-error Trinity_Arquitectura_Recursiva_v0.1.tex
        if ($LASTEXITCODE -ne 0) { throw 'La compilación falló. Consultar el archivo .log.' }
    }
} finally { Pop-Location }
