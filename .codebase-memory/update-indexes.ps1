$ErrorActionPreference = 'Stop'
$repo = 'C:\Users\unesp\OneDrive\Desktop\Proyectos\Proyectos_Source\Trinity'
$exe = 'C:\Users\unesp\.vscode\extensions\tunakite03.codebase-memory-mcp-0.5.23\bin\win32-x64\codebase-memory-mcp.exe'
$log = Join-Path $repo '.codebase-memory\index-refresh.log'
Set-Location $repo
"[$(Get-Date -Format o)] Refresh started" | Add-Content -LiteralPath $log
try {
    & tgrep index $repo 2>&1 | Add-Content -LiteralPath $log
    if ($LASTEXITCODE -ne 0) { throw "tgrep index failed with exit code $LASTEXITCODE" }
    $argsJson = '{"repo_path":"' + $repo.Replace('\','/') + '","name":"Trinity","mode":"moderate","persistence":true}'
    & $exe cli index_repository $argsJson 2>&1 | Add-Content -LiteralPath $log
    if ($LASTEXITCODE -ne 0) { throw "codebase-memory indexing failed with exit code $LASTEXITCODE" }
    "[$(Get-Date -Format o)] Refresh completed" | Add-Content -LiteralPath $log
} catch {
    "[$(Get-Date -Format o)] ERROR: $_" | Add-Content -LiteralPath $log
    exit 1
}
