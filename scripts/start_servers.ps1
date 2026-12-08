param([int[]]$Ports = @(5001, 5002, 5003))
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root "venv\Scripts\python.exe"
New-Item -ItemType Directory -Force -Path "$root\logs" | Out-Null

foreach ($p in $Ports) {
    if (Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue) {
        Write-Host "server-$p is already running on port $p"
        continue
    }
    Start-Process -FilePath $python -ArgumentList "run.py", $p `
        -WorkingDirectory $root -WindowStyle Hidden `
        -RedirectStandardOutput "$root\logs\server-$p.out.log" `
        -RedirectStandardError "$root\logs\server-$p.err.log"
    Write-Host "Started server-$p on port $p"
}
