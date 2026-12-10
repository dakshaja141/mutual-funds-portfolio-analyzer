$ROOT = $PSScriptRoot
$PYTHON_CANDIDATES = @(
    "C:\Users\daksh\AppData\Local\Programs\Python\Python313\python.exe"
)

$pythonCommand = Get-Command python.exe -ErrorAction SilentlyContinue
if ($pythonCommand) {
    $PYTHON_CANDIDATES += $pythonCommand.Source
}

$PYTHON = $null
foreach ($candidate in $PYTHON_CANDIDATES) {
    if (Test-Path $candidate) {
        & $candidate -c "import fastapi, uvicorn, pandas" 2>$null
        if ($LASTEXITCODE -eq 0) {
            $PYTHON = $candidate
            break
        }
    }
}

if (-not $PYTHON) {
    Write-Error "Python with FastAPI, Uvicorn, and pandas is required. Install the backend dependencies, then run this launcher again."
    exit 1
}

if (-not (Test-Path (Join-Path $ROOT "frontend\package.json"))) {
    Write-Error "Could not find the frontend project under $ROOT\frontend."
    exit 1
}

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js and npm are required to start the React frontend."
    exit 1
}

Write-Host "Using Python: $PYTHON" -ForegroundColor DarkGray
Write-Host "[1/2] Starting FastAPI backend..." -ForegroundColor Yellow
$backendCommand = "Set-Location -LiteralPath '$ROOT'; & '$PYTHON' -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
$backendEncoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($backendCommand))
Start-Process powershell.exe -ArgumentList @("-NoExit", "-EncodedCommand", $backendEncoded)

Write-Host "[2/2] Starting React frontend..." -ForegroundColor Yellow
$frontendRoot = Join-Path $ROOT "frontend"
$frontendCommand = "Set-Location -LiteralPath '$frontendRoot'; npm.cmd run dev"
$frontendEncoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($frontendCommand))
Start-Process powershell.exe -ArgumentList @("-NoExit", "-EncodedCommand", $frontendEncoded)

Write-Host "Waiting for backend startup..." -ForegroundColor Yellow
$backendReady = $false
for ($attempt = 0; $attempt -lt 15; $attempt++) {
    Start-Sleep -Seconds 1
    try {
        $health = Invoke-RestMethod "http://127.0.0.1:8000/api/health" -TimeoutSec 2
        if ($health.status -eq "healthy") {
            $backendReady = $true
            break
        }
    } catch {
        # The backend may still be starting.
    }
}

if ($backendReady) {
    Write-Host "Backend is responding at http://localhost:8000." -ForegroundColor Green
} else {
    Write-Warning "Backend did not respond. Check the FastAPI window for startup errors."
}

Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "API docs: http://localhost:8000/docs" -ForegroundColor Cyan
Start-Process "http://localhost:5173"
