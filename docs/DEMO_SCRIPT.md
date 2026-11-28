# Demonstration Script

## Before the demo
1. Open VS Code in D:\cn_lab_project and activate the venv: .\venv\Scripts\Activate.ps1
2. Start the system: .\scripts\start_all.ps1
3. Start the monitor: .\scripts\start_monitor.ps1
4. Check: foreach ($p in 5001,5002,5003) { (Invoke-RestMethod "http://127.0.0.1:$p/health").status }  (UP x3)
5. Open http://127.0.0.1:8080/login. In the teacher dashboard make sure the demo exam is Active.

## Demo steps
1. Normal operation: login as a student, open the exam, answer a question. Show the blue badge (server name).
2. Load balancing: 1..9 | ForEach-Object { (Invoke-RestMethod http://127.0.0.1:8080/health).server }  (5001, 5002, 5003 rotate)
3. Concurrent users: python tests\load_test.py 20  (0 failed, about 80 requests per server)
4. Failure: note the server in the badge, then .\scripts\stop_servers.ps1 <port>
5. Keep answering in the browser: answers still save through another server (badge changes).
6. Show detection: Get-Content logs\monitor.log -Tail 4  (FAILED, removed from pool)
7. Reconnection: press F5. The saved answers and the timer come back from MySQL.
8. Recovery: .\scripts\start_servers.ps1 <port>, wait about 10 seconds, show RECOVERED in the log and the 3-server rotation.
9. Submit the exam. Show the result and the teacher's Results table.
10. Wireshark: open docs\capture_normal.pcapng, filter tcp.flags.syn == 1 (handshake, rotating ports),
    then docs\capture_failover.pcapng with tcp.port == 5002 && tcp.flags.reset == 1.

## After the demo
.\scripts\stop_monitor.ps1 and .\scripts\stop_servers.ps1
