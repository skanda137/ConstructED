param(
    [ValidateSet('app', 'legacy', 'classroom', 'eval', 'custom-tests', 'config', 'smoke')][string]$Task = 'app',
    [ValidateSet('auto', 'nvidia', 'groq', 'custom')][string]$Provider = 'auto',
    [ValidateRange(1, 1000)][int]$MaxRequests = 2,
    [ValidateRange(1, 1000)][int]$TotalRequests = 100,
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$')][string]$EvalRun = 'nvidia-development',
    [switch]$Resume,
    [switch]$RetryFailed,
    [switch]$Plan
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8 = '1'
$taskNvidiaKey = [Environment]::GetEnvironmentVariable('NVIDIA_API_KEY', 'User')
if (-not $taskNvidiaKey) { $taskNvidiaKey = $env:NVIDIA_API_KEY }
$taskGroqKey = [Environment]::GetEnvironmentVariable('GROQ_API_KEY', 'User')
if (-not $taskGroqKey) { $taskGroqKey = $env:GROQ_API_KEY }
$taskProfiles = Get-Content -LiteralPath 'config/model_profiles.json' -Raw | ConvertFrom-Json
if ($Provider -eq 'auto') { $Provider = $taskProfiles.shipping_profile }
$env:LLM_PROFILE = $Provider
if ($Provider -eq 'custom') {
    $env:LLM_SERVICE = 'Custom provider'
} else {
    $taskProfile = $taskProfiles.profiles.$Provider
    if ($Provider -eq 'nvidia') { $env:LLM_API_KEY = $taskNvidiaKey }
    else { $env:LLM_API_KEY = $taskGroqKey }
    $env:LLM_PROVIDER = $taskProfile.provider
    $env:LLM_BASE_URL = $taskProfile.base_url
    $env:LLM_MODEL = $taskProfile.model
    $env:LLM_SERVICE = $taskProfile.service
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
    { $_ -in @('eval', 'smoke') } {
        $taskEvalArgs = @('eval.py', '--run-dir', "runs/$EvalRun", '--max-requests', "$MaxRequests", '--max-total-requests', "$TotalRequests")
        if ($Task -eq 'smoke') { $taskEvalArgs += @('--cases', 'data/day1_smoke_cases.json', '--systems', 'taxonomy') }
        if ($Resume) { $taskEvalArgs += '--resume' }
        if ($RetryFailed) { $taskEvalArgs += '--retry-failed' }
        if ($Plan) { $taskEvalArgs += '--plan' }
        & $taskPython @taskEvalArgs
    }
    'custom-tests' { & $taskPython scripts/check_custom_questions.py }
}
exit $LASTEXITCODE
