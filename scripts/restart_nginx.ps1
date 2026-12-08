$upstream = "D:\cn_lab_project\nginx\upstream.conf"
if (-not (Test-Path $upstream)) {
    Set-Content -Path $upstream -Encoding ascii -Value @(
        "upstream exam_servers {",
        "    server 127.0.0.1:5001 max_fails=1 fail_timeout=5s;",
        "    server 127.0.0.1:5002 max_fails=1 fail_timeout=5s;",
        "    server 127.0.0.1:5003 max_fails=1 fail_timeout=5s;",
        "}")
    Write-Host "Created default nginx\upstream.conf"
}
$nginx = "D:\nginx-1.28.0\nginx.exe"
$conf  = "D:\cn_lab_project\nginx\exam.conf"
$prefix = "D:\nginx-1.28.0"

& $nginx -p $prefix -c $conf -s stop 2>$null
Start-Sleep -Seconds 1
Get-Process nginx -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1
Start-Process $nginx -ArgumentList "-p `"$prefix`" -c `"$conf`"" -WindowStyle Hidden
Start-Sleep -Seconds 2
if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Nginx is running on port 8080"
} else {
    Write-Host "Nginx failed to start. Check D:\nginx-1.28.0\logs\error.log"
}

