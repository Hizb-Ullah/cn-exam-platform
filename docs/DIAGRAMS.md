# Diagrams

## 1. System architecture

```mermaid
flowchart TD
    U[Students and Teachers - Browser<br/>HTML, CSS, Bootstrap, JavaScript] --> N[Nginx Load Balancer<br/>port 8080, round-robin]
    N --> F1[Flask server-5001]
    N --> F2[Flask server-5002]
    N --> F3[Flask server-5003]
    F1 --> DB[(MySQL exam_platform<br/>port 3306)]
    F2 --> DB
    F3 --> DB
    M[Health Monitor - Python<br/>checks /health every 3 s] -.checks.-> F1
    M -.checks.-> F2
    M -.checks.-> F3
    M -.rewrites upstream.conf and reloads.-> N
```

## 2. Network topology (all on one host, loopback 127.0.0.1)

```mermaid
flowchart LR
    C[Client browser<br/>random port] -- TCP/HTTP --> N[Nginx :8080]
    N -- TCP/HTTP --> A[Flask :5001]
    N -- TCP/HTTP --> B[Flask :5002]
    N -- TCP/HTTP --> D[Flask :5003]
    A -- TCP --> DB[(MySQL :3306)]
    B -- TCP --> DB
    D -- TCP --> DB
    M[monitor.py] -- HTTP GET /health --> A
    M -- HTTP GET /health --> B
    M -- HTTP GET /health --> D
```

## 3. Database ER diagram

```mermaid
erDiagram
    USERS ||--o{ EXAMS : creates
    EXAMS ||--o{ QUESTIONS : contains
    EXAMS ||--o{ ATTEMPTS : has
    USERS ||--o{ ATTEMPTS : takes
    ATTEMPTS ||--o{ ANSWERS : stores
    QUESTIONS ||--o{ ANSWERS : answered_in
    ATTEMPTS ||--o| RESULTS : produces
    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        enum role
    }
    EXAMS {
        int id PK
        string title
        int duration_minutes
        bool is_active
        int created_by FK
    }
    QUESTIONS {
        int id PK
        int exam_id FK
        string question_text
        enum correct_option
        int marks
    }
    ATTEMPTS {
        int id PK
        int exam_id FK
        int student_id FK
        enum status
    }
    ANSWERS {
        int id PK
        int attempt_id FK
        int question_id FK
        enum selected_option
    }
    RESULTS {
        int id PK
        int attempt_id FK
        int score
        int total_marks
        decimal percentage
    }
    SERVER_STATUS {
        int id PK
        string server_name UK
        int port
        enum status
    }
```
