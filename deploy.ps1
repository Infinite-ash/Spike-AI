$ErrorActionPreference = "Stop"

# 1. Create virtual environment if it doesn't exist
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

# 2. Activate and Install
# In PowerShell script, we can't easily "activate" for the whole shell persistence, 
# so we call the executable directly.
Write-Host "Installing dependencies..."
& .\.venv\Scripts\pip.exe install -r requirements.txt

# 3. Start Server
Write-Host "Starting server on port 8080..."
& .\.venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8080
