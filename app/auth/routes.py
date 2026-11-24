from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import get_connection
from app.auth.utils import login_required, role_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def served_by():
    return current_app.config["SERVER_LABEL"]


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not full_name or not email or not password:
        return jsonify({"error": "full_name, email and password are required"}), 400
    if "@" not in email:
        return jsonify({"error": "Invalid email address"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            return jsonify({"error": "Email already registered"}), 409
        cur.execute(
            "INSERT INTO users (full_name, email, password_hash, role) "
            "VALUES (%s, %s, %s, 'student')",
            (full_name, email, generate_password_hash(password)))
        conn.commit()
        return jsonify({"message": "Registered successfully",
                        "user_id": cur.lastrowid,
                        "served_by": served_by()}), 201
    finally:
        cur.close()
        conn.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, full_name, email, password_hash, role "
                    "FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
    finally:
        cur.close()
        conn.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    session.clear()
    session["user_id"] = user["id"]
    session["role"] = user["role"]
    session["full_name"] = user["full_name"]
    return jsonify({"message": "Login successful",
                    "user": {"id": user["id"], "full_name": user["full_name"],
                             "email": user["email"], "role": user["role"]},
                    "served_by": served_by()})


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out", "served_by": served_by()})


@auth_bp.route("/me")
@login_required
def me():
    return jsonify({"user": {"id": session["user_id"],
                             "full_name": session["full_name"],
                             "role": session["role"]},
                    "served_by": served_by()})


@auth_bp.route("/users")
@role_required("teacher")
def list_users():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, full_name, email, role FROM users ORDER BY id")
        users = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return jsonify({"users": users, "served_by": served_by()})
