# How to contribute

Every member uploads only their own part, on their own branch. Nobody pushes directly to main.

| Member | Branch | Files |
|---|---|---|
| 1 Authentication and users (also admin) | feature/auth | app/auth, app/admin, login, register and admin pages |
| 2 Exam management | feature/exams | app/exams, teacher page |
| 3 Student exam and answers | feature/student | app/student, student and exam pages |
| 4 Result processing | feature/results | app/results |
| 5 Networking and monitoring | feature/networking | app/health, nginx, monitor, scripts, tests, docs |

## Steps
1. Clone: git clone https://github.com/Hizb-Ullah/cn-exam-platform.git
2. Open the folder and switch to your branch: git checkout feature/<your-branch>
3. Put your files in the project folder (keep the same folders as in the table).
4. Run the project and test your part (see README.md for the setup).
5. git add . then git commit -m "what you added" then git push origin feature/<your-branch>
6. Open a Pull Request into main on GitHub.

## Merge order (the project owner merges)
Member 1, then Member 2, then Member 4, then Member 3, then Member 5.
Member 3 uses the marking function from Member 4, so Member 4 is merged first.

## Rules
- Do not commit .env, the venv folder or passwords.
- Do not change another member's files or the API in docs/API.md without telling the team.
- The app skips a module that is not uploaded yet, so a missing part never stops the others.
