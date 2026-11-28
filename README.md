# Multi-Server Online Examination Platform

A distributed, load-balanced and fault-tolerant online examination system built for a Computer Networks lab.

Browser -> Nginx load balancer (port 8080) -> 3 Flask servers (5001, 5002, 5003) -> shared MySQL database.
A Python health monitor checks every server, removes failed ones from the Nginx pool and restores them when they recover.

## Technology
HTML, CSS, Bootstrap, JavaScript | Python Flask | MySQL 8.4 | Nginx | Wireshark | Python socket/HTTP health checks

## Setup (Windows, PowerShell)
1. Install Python 3.12, MySQL 8.4, Git, Nginx (unzipped to D:\nginx-1.28.0) and Wireshark with Npcap.
2. Create the virtual environment and install packages:
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
3. Create the database, the user and the tables:
   CREATE DATABASE exam_platform; CREATE USER 'exam_user'@'localhost' IDENTIFIED BY '<your password>';
   GRANT ALL ON exam_platform.* TO 'exam_user'@'localhost';
   then run database/schema.sql on exam_platform.
4. Create a file named .env in the project root:
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=exam_user
   DB_PASSWORD=<your password>
   DB_NAME=exam_platform
   SECRET_KEY=<any long random text, the same on all servers>
5. Create the teacher account: python scripts\create_teacher.py

## Run
.\scripts\start_all.ps1       (checks MySQL, starts the 3 Flask servers and Nginx)
.\scripts\start_monitor.ps1   (starts the health monitor in the background)
Open http://127.0.0.1:8080/login

## Stop
.\scripts\stop_monitor.ps1
.\scripts\stop_servers.ps1

## Useful scripts
scripts\start_servers.ps1 / stop_servers.ps1 accept a port: .\scripts\stop_servers.ps1 5002 simulates a server crash.
tests\load_test.py <students> simulates concurrent students.

## Documentation (docs folder)
API.md, DIAGRAMS.md (architecture, topology, ER), TEST_RESULTS.md, DEMO_SCRIPT.md,
load test results, Wireshark captures (.pcapng) and failover logs.

## Features
Student registration and login, teacher accounts, password hashing (scrypt), role-based access,
exam and MCQ management, autosave of every answer to MySQL, answer and timer recovery after a server failure,
duplicate-submission protection, automatic marking, results for students and teachers,
load balancing, active health monitoring, failed-server detection and recovery.
