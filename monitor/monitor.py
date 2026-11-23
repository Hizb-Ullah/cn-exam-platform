import os
import sys
import time
import subprocess
from datetime import datetime

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from app.db import get_connection

SERVERS = [5001, 5002, 5003]
CHECK_INTERVAL = 3      # seconds between check rounds
TIMEOUT = 2             # seconds to wait for /health
FAIL_LIMIT = 2          # failed checks in a row before DOWN
RECOVER_LIMIT = 2       # good checks in a row before UP again

NGINX_EXE = r"D:\nginx-1.28.0\nginx.exe"
NGINX_PREFIX = r"D:\nginx-1.28.0"
NGINX_CONF = os.path.join(ROOT, "nginx", "exam.conf")
UPSTREAM_FILE = os.path.join(ROOT, "nginx", "upstream.conf")
LOG_FILE = os.path.join(ROOT, "logs", "monitor.log")


def log(message):
    line = datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "  " + message
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def check_server(port):
    """Return True if /health answers 200 with status UP."""
    try:
        r = requests.get("http://127.0.0.1:%d/health" % port, timeout=TIMEOUT)
        return r.status_code == 200 and r.json().get("status") == "UP"
    except Exception:
        return False


def write_upstream(status):
    lines = ["upstream exam_servers {"]
    for port in SERVERS:
        if status[port] == "UP":
            lines.append("    server 127.0.0.1:%d max_fails=1 fail_timeout=5s;" % port)
        else:
            lines.append("    server 127.0.0.1:%d down;" % port)
    lines.append("}")
    with open(UPSTREAM_FILE, "w") as f:
        f.write("\n".join(lines) + "\n")


def reload_nginx():
    result = subprocess.run(
        [NGINX_EXE, "-p", NGINX_PREFIX, "-c", NGINX_CONF, "-s", "reload"],
        capture_output=True, text=True)
    if result.returncode == 0:
        log("Nginx reloaded with the new server list")
    else:
        log("Nginx reload FAILED: " + result.stderr.strip())


def update_db(port, state):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO server_status (server_name, port, status) "
            "VALUES (%s, %s, %s) "
            "ON DUPLICATE KEY UPDATE status = VALUES(status), port = VALUES(port)",
            ("server-%d" % port, port, state))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        log("Could not update server_status table: %s" % e)


def main():
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    log("Health monitor started. Checking %s every %ds" % (SERVERS, CHECK_INTERVAL))

    status = {}
    fails = {}
    oks = {}
    for port in SERVERS:
        status[port] = "UP" if check_server(port) else "DOWN"
        fails[port] = 0
        oks[port] = 0
        update_db(port, status[port])
        log("server-%d is %s" % (port, status[port]))
    write_upstream(status)
    reload_nginx()

    while True:
        time.sleep(CHECK_INTERVAL)
        changed = False
        for port in SERVERS:
            ok = check_server(port)
            if status[port] == "UP":
                fails[port] = 0 if ok else fails[port] + 1
                if fails[port] >= FAIL_LIMIT:
                    status[port] = "DOWN"
                    oks[port] = 0
                    changed = True
                    log("server-%d FAILED -> removed from Nginx pool" % port)
                    update_db(port, "DOWN")
            else:
                oks[port] = oks[port] + 1 if ok else 0
                if oks[port] >= RECOVER_LIMIT:
                    status[port] = "UP"
                    fails[port] = 0
                    changed = True
                    log("server-%d RECOVERED -> added back to Nginx pool" % port)
                    update_db(port, "UP")
        if changed:
            write_upstream(status)
            reload_nginx()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Health monitor stopped")
