param([Parameter(Mandatory=$true)][string]$ArchivoGemini)
$ErrorActionPreference = "Stop"
$pythonProyecto = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (!(Test-Path -LiteralPath $pythonProyecto)) { throw "Instala el entorno según LEEME_AVANCE2.md." }
$ajustes = @{
    GEMINI_API_KEY = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $ArchivoGemini).Path).Trim()
    TOKEN_SECRET = (& $pythonProyecto -c "import secrets; print(secrets.token_hex(32))")
    LLM_PROVIDER = "gemini"
    LLM_MODEL = "gemini-3.1-flash-lite"
    EMB_PROVIDER = "gemini"
}
$anteriores = @{}
$apiProceso = $null
Push-Location -LiteralPath $PSScriptRoot
try {
    foreach ($nombre in $ajustes.Keys) {
        $anteriores[$nombre] = [Environment]::GetEnvironmentVariable($nombre, "Process")
        [Environment]::SetEnvironmentVariable($nombre, $ajustes[$nombre], "Process")
    }
    $apiProceso = Start-Process -FilePath $pythonProyecto -ArgumentList @("-m","uvicorn","api.producto:app","--host","127.0.0.1","--port","8000") -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru
    & $pythonProyecto -m streamlit run app/cliente_api.py --server.address 127.0.0.1
} finally {
    if ($apiProceso -and !$apiProceso.HasExited) { $apiProceso.Kill() }
    foreach ($nombre in $anteriores.Keys) {
        [Environment]::SetEnvironmentVariable($nombre, $anteriores[$nombre], "Process")
    }
    Pop-Location
}
