$procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*monitor.py*" -and $_.Name -like "python*" }
if (-not $procs) { Write-Host "Monitor is not running"; return }
foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
Write-Host "Monitor stopped"
