# Test Results

## 1. Load balancing
Test: 20 simulated students (register, login, open exam, autosave answers, submit, view result) through Nginx.
Result: 240 requests, 240 successful, 0 failed. Server distribution: 5001 = 80, 5002 = 80, 5003 = 80.
Average response 175 ms, 95th percentile 545 ms, about 38 requests per second. Evidence: docs/loadtest_normal.txt, docs/capture_normal.pcapng

## 2. Server failure under load
Test: 40 simultaneous students, server-5002 killed 5 seconds into the run.
Result: 480 requests, 480 successful, 0 failed. Distribution: 5001 = 196, 5002 = 86, 5003 = 198.
Server-5002 served traffic until it was killed; the other two took over. 95th percentile 1108 ms. Evidence: docs/loadtest_failover.txt

## 3. Active health monitor
Test: server-5002 stopped, then restarted, with monitor.py running in the background.
Result: the monitor logged "server-5002 FAILED -> removed from Nginx pool" about 6 seconds after the stop,
and "server-5002 RECOVERED -> added back to Nginx pool" after two successful checks. All 25 client requests during the outage succeeded.
Afterwards all three servers rotated again. Evidence: docs/test_failover_run6.txt, docs/capture_failover_monitor.pcapng

## 4. Passive detection only (monitor off)
Wireshark showed Nginx probing the dead server about every 10 seconds with repeated SYN retries (RST replies),
delaying an unlucky request by about 2 seconds. Evidence: docs/capture_failover.pcapng
Conclusion: the active monitor removes the dead server so clients no longer pay that delay.
The monitor itself keeps sending health checks (a burst of SYNs about every 5 seconds) so it can detect recovery.

## 5. Session shared across servers
Login on one server was accepted by all three (shared SECRET_KEY, signed cookie).
Student session survived the crash of server-5002; requests were answered by 5001 and 5003.

## 6. Answer recovery after a crash
Student autosaved answers 1=B and 2=C. The server that handled the last save (5001) was killed.
A different server (5002) returned both answers from MySQL, with the timer still counting (seconds_left 1756).
Calling "start" again resumed the same attempt instead of creating a new one.

## 7. Duplicate submission and security
A second submit returned 409 "already submitted"; saving answers after submission was rejected.
A student calling a teacher endpoint received 403. Passwords are stored as scrypt hashes.
Students never receive correct_option from the questions endpoint.

## 8. Automatic marking
Attempt 1 scored 3 of 4 marks (75%), calculated automatically at submission.

## 9. Browser test
Student exam page with autosave, reload recovery and server failure: to be recorded after the live browser test.
