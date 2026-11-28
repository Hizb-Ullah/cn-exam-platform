# API Documentation

All requests go through Nginx at http://127.0.0.1:8080. Requests and responses use JSON.
Login uses a signed session cookie. All Flask servers share the same SECRET_KEY, so a login
works on every server. Every API response includes `served_by` (the server that answered).

## Health
| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | /health | public | Server and database status (200 UP, 503 DOWN) |

## Authentication
| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | /api/auth/register | public | Register a student (full_name, email, password) |
| POST | /api/auth/login | public | Login (email, password) |
| POST | /api/auth/logout | any | Logout |
| GET | /api/auth/me | logged in | Current user |
| GET | /api/auth/users | teacher | List all users |

## Exams
| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | /api/exams | teacher | Create exam (title, description, duration_minutes) |
| GET | /api/exams | logged in | List exams (students see active only) |
| PATCH | /api/exams/{id}/status | teacher | Activate or deactivate (is_active) |
| POST | /api/exams/{id}/questions | teacher | Add MCQ (question_text, option_a..d, correct_option, marks) |
| GET | /api/exams/{id}/questions | logged in | Get questions (correct_option only for teachers) |

## Student attempts
| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | /api/student/exams/{id}/start | student | Start or resume an attempt |
| GET | /api/student/attempts/{id} | student | Saved answers and seconds left (recovery) |
| PUT | /api/student/attempts/{id}/answers | student | Autosave one answer (question_id, selected_option) |
| POST | /api/student/attempts/{id}/submit | student | Submit once; marks the attempt automatically |

## Results
| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | /api/results/my | student | My results |
| GET | /api/results/attempts/{id} | owner or teacher | One result |
| GET | /api/results/exam/{id} | teacher | All submissions and the average for an exam |

## Pages
/login, /register, /student, /exam/{id}, /teacher

## Common errors
400 invalid input, 401 login required, 403 wrong role or exam closed or time is up,
404 not found, 409 duplicate (email already registered, exam already submitted).
