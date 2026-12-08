$root = Split-Path -Parent $PSScriptRoot

$svc = Get-Service MySQL84 -ErrorAction SilentlyContinue
if ($svc -and $svc.Status -eq "Running") { Write-Host "MySQL: running" }
else { Write-Host "MySQL: NOT running. Open an admin PowerShell and run: Start-Service MySQL84"; return }

& "$root\scripts\start_servers.ps1"
Start-Sleep -Seconds 8
foreach ($p in 5001,5002,5003) {
    try { $h = Invoke-RestMethod "http://127.0.0.1:$p/health"; Write-Host "port $p : $($h.status)" }
    catch { Write-Host "port $p : DOWN" }
}

# Cold start: every server is fresh, so reset the Nginx server list to "all up"
Set-Content -Path "$root\nginx\upstream.conf" -Encoding ascii -Value @(
    "upstream exam_servers {",
    "    server 127.0.0.1:5001 max_fails=1 fail_timeout=5s;",
    "    server 127.0.0.1:5002 max_fails=1 fail_timeout=5s;",
    "    server 127.0.0.1:5003 max_fails=1 fail_timeout=5s;",
    "}")

& "$root\scripts\restart_nginx.ps1"

Write-Host ""
Write-Host "Next: .\scripts\start_monitor.ps1   then open http://127.0.0.1:8080/login"
