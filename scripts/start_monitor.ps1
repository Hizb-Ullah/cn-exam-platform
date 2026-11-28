$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root "venv\Scripts\python.exe"
$existing = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*monitor.py*" -and $_.Name -like "python*" }
if ($existing) { Write-Host "Monitor is already running"; return }
New-Item -ItemType Directory -Force -Path "$root\logs" | Out-Null
Start-Process -FilePath $python -ArgumentList "monitor\monitor.py" -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput "$root\logs\monitor.out.log" -RedirectStandardError "$root\logs\monitor.err.log"
Write-Host "Monitor started in the background. Events are written to logs\monitor.log"
