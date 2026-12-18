param(
    [ValidateSet('app', 'legacy', 'classroom', 'eval', 'custom-tests', 'config')][string]$Task = 'app',
    [ValidateSet('auto', 'nvidia', 'groq', 'custom')][string]$Provider = 'auto'
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8 = '1'
$taskNvidiaKey = [Environment]::GetEnvironmentVariable('NVIDIA_API_KEY', 'User')
if (-not $taskNvidiaKey) { $taskNvidiaKey = $env:NVIDIA_API_KEY }
$taskGroqKey = [Environment]::GetEnvironmentVariable('GROQ_API_KEY', 'User')
if (-not $taskGroqKey) { $taskGroqKey = $env:GROQ_API_KEY }
if ($Provider -eq 'auto') {
    if ($taskNvidiaKey) { $Provider = 'nvidia' }
    elseif ($taskGroqKey) { $Provider = 'groq' }
    else { $Provider = 'custom' }
}
switch ($Provider) {
    'nvidia' {
        if (-not $taskNvidiaKey) { throw 'NVIDIA_API_KEY is not configured.' }
        $env:LLM_API_KEY = $taskNvidiaKey
        $env:LLM_PROVIDER = 'openai'
        $env:LLM_BASE_URL = 'https://integrate.api.nvidia.com/v1'
        $env:LLM_MODEL = 'nvidia/nemotron-3.5-lightning-30b-a3b'
        $env:LLM_SERVICE = 'NVIDIA'
    }
    'groq' {
        if (-not $taskGroqKey) { throw 'GROQ_API_KEY is not configured.' }
        $env:LLM_API_KEY = $taskGroqKey
        $env:LLM_PROVIDER = 'openai'
        $env:LLM_BASE_URL = 'https://api.groq.com/openai/v1'
        $env:LLM_MODEL = 'openai/gpt-oss-120b'
        $env:LLM_SERVICE = 'Groq'
    }
    'custom' { $env:LLM_SERVICE = 'Custom provider' }
}
if ($Task -eq 'config') {
    Write-Output "Provider: $env:LLM_SERVICE"
    Write-Output "Model: $env:LLM_MODEL"
    Write-Output "Endpoint: $env:LLM_BASE_URL"
    exit 0
}
$taskPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) { throw 'Create .venv and install requirements.txt first; see README.md.' }
switch ($Task) {
    'app' {
        if (-not (Test-Path -LiteralPath 'dashboard/dist/index.html')) {
            throw 'Build the dashboard first: cd dashboard; npm install; npm run build.'
        }
        & $taskPython -m uvicorn app.dashboard_api:app --host localhost --port 8501
    }
    'legacy' { & $taskPython -m streamlit run app/streamlit_app.py --server.address localhost --server.headless true --server.port 8502 }
    'classroom' { & $taskPython scripts/precompute_classroom.py }
    'eval' { & $taskPython eval.py }
    'custom-tests' { & $taskPython scripts/check_custom_questions.py }
}
exit $LASTEXITCODE
