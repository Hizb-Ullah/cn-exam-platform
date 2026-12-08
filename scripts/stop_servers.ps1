param([int[]]$Ports = @(5001, 5002, 5003))

foreach ($p in $Ports) {
    $conns = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue
    if ($conns) {
        foreach ($id in ($conns | Select-Object -ExpandProperty OwningProcess -Unique)) {
            Stop-Process -Id $id -Force
            Write-Host "Stopped server-$p (PID $id)"
        }
    } else {
        Write-Host "server-$p is not running"
    }
}
