import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from werkzeug.security import generate_password_hash
from app.db import get_connection

NAME = "Admin Teacher"
EMAIL = "teacher@exam.com"
PASSWORD = "Teacher@123"

conn = get_connection()
cur = conn.cursor()
cur.execute(
    "INSERT INTO users (full_name, email, password_hash, role) "
    "VALUES (%s, %s, %s, 'teacher') "
    "ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), role = 'teacher'",
    (NAME, EMAIL, generate_password_hash(PASSWORD)))
conn.commit()
cur.close()
conn.close()
print("Teacher account ready:", EMAIL)
