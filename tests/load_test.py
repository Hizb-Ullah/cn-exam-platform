import sys
import time
import random
import threading
from collections import Counter

import requests

BASE = "http://127.0.0.1:8080"
EXAM_ID = 1
STUDENTS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
RUN_ID = str(int(time.time()))

lock = threading.Lock()
times = []
servers = Counter()
errors = Counter()
counts = {"ok": 0, "fail": 0}


def call(session, method, path, body=None):
    """Send one request and record time, serving server and any error."""
    start = time.time()
    try:
        resp = session.request(method, BASE + path, json=body, timeout=10)
        elapsed = time.time() - start
        try:
            data = resp.json()
        except Exception:
            data = {}
        with lock:
            times.append(elapsed)
            if resp.status_code < 400:
                counts["ok"] += 1
                if data.get("served_by"):
                    servers[data["served_by"]] += 1
            else:
                counts["fail"] += 1
                errors[method + " " + str(resp.status_code) + " " + str(data.get("error"))] += 1
        return resp.status_code, data
    except Exception as exc:
        with lock:
            counts["fail"] += 1
            errors["network error: " + type(exc).__name__] += 1
        return 0, {}


def student(i):
    s = requests.Session()
    email = "load" + RUN_ID + "_" + str(i) + "@test.com"
    password = "Load@12345"
    exam = str(EXAM_ID)

    call(s, "POST", "/api/auth/register",
         {"full_name": "Load Student " + str(i), "email": email, "password": password})
    code, data = call(s, "POST", "/api/auth/login", {"email": email, "password": password})
    if code != 200:
        return
    code, qdata = call(s, "GET", "/api/exams/" + exam + "/questions")
    if code != 200:
        return
    code, sdata = call(s, "POST", "/api/student/exams/" + exam + "/start")
    if code != 200:
        return
    attempt = str(sdata["attempt_id"])

    for round_no in range(2):
        for q in qdata["questions"]:
            time.sleep(random.uniform(0.2, 0.5))
            call(s, "PUT", "/api/student/attempts/" + attempt + "/answers",
                 {"question_id": q["id"], "selected_option": random.choice("ABCD")})

    call(s, "POST", "/api/student/attempts/" + attempt + "/submit")
    call(s, "GET", "/api/results/attempts/" + attempt)


def main():
    print("Load test: %d students, run id %s" % (STUDENTS, RUN_ID))
    began = time.time()
    threads = []
    for i in range(STUDENTS):
        t = threading.Thread(target=student, args=(i,))
        t.start()
        threads.append(t)
        time.sleep(0.1)
    for t in threads:
        t.join()

    total_time = time.time() - began
    total = counts["ok"] + counts["fail"]
    ordered = sorted(times)
    p95 = ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))] if ordered else 0
    average = sum(times) / len(times) if times else 0

    print("")
    print("Total requests    : %d" % total)
    print("Successful        : %d" % counts["ok"])
    print("Failed            : %d" % counts["fail"])
    print("Total time        : %.1f s" % total_time)
    print("Requests per sec  : %.1f" % (total / total_time if total_time else 0))
    print("Average response  : %.0f ms" % (average * 1000))
    print("95th percentile   : %.0f ms" % (p95 * 1000))
    print("Slowest           : %.0f ms" % ((ordered[-1] if ordered else 0) * 1000))
    print("")
    print("Successful requests handled per server:")
    for name in sorted(servers):
        print("  %s : %d" % (name, servers[name]))
    if errors:
        print("")
        print("Errors:")
        for message, count in errors.most_common():
            print("  %dx %s" % (count, message))


if __name__ == "__main__":
    main()
