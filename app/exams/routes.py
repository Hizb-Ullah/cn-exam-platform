from flask import Blueprint, request, jsonify, session, current_app
from app.db import get_connection
from app.auth.utils import login_required, role_required

exams_bp = Blueprint("exams", __name__, url_prefix="/api/exams")


def served_by():
    return current_app.config["SERVER_LABEL"]


@exams_bp.route("/", methods=["POST"], strict_slashes=False)
@role_required("teacher")
def create_exam():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    duration = data.get("duration_minutes")

    if not title:
        return jsonify({"error": "title is required"}), 400
    if not isinstance(duration, int) or duration < 1 or duration > 300:
        return jsonify({"error": "duration_minutes must be a whole number from 1 to 300"}), 400

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO exams (title, description, duration_minutes, created_by) "
            "VALUES (%s, %s, %s, %s)",
            (title, description, duration, session["user_id"]))
        conn.commit()
        return jsonify({"message": "Exam created", "exam_id": cur.lastrowid,
                        "served_by": served_by()}), 201
    finally:
        cur.close()
        conn.close()


@exams_bp.route("/", methods=["GET"], strict_slashes=False)
@login_required
def list_exams():
    sql = ("SELECT e.id, e.title, e.description, e.duration_minutes, e.is_active, "
           "(SELECT COUNT(*) FROM questions q WHERE q.exam_id = e.id) AS question_count "
           "FROM exams e ")
    if session.get("role") != "teacher":
        sql += "WHERE e.is_active = 1 "
    sql += "ORDER BY e.id DESC"

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql)
        exams = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return jsonify({"exams": exams, "served_by": served_by()})


@exams_bp.route("/<int:exam_id>/status", methods=["PATCH"])
@role_required("teacher")
def set_status(exam_id):
    data = request.get_json(silent=True) or {}
    if "is_active" not in data:
        return jsonify({"error": "is_active (true or false) is required"}), 400

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM exams WHERE id = %s", (exam_id,))
        if not cur.fetchone():
            return jsonify({"error": "Exam not found"}), 404
        cur.execute("UPDATE exams SET is_active = %s WHERE id = %s",
                    (1 if data["is_active"] else 0, exam_id))
        conn.commit()
        return jsonify({"message": "Exam status updated", "served_by": served_by()})
    finally:
        cur.close()
        conn.close()


@exams_bp.route("/<int:exam_id>/questions", methods=["POST"])
@role_required("teacher")
def add_question(exam_id):
    data = request.get_json(silent=True) or {}
    text = (data.get("question_text") or "").strip()
    options = [(data.get("option_" + k) or "").strip() for k in "abcd"]
    correct = (data.get("correct_option") or "").upper()
    marks = data.get("marks", 1)

    if not text or not all(options):
        return jsonify({"error": "question_text and option_a to option_d are required"}), 400
    if correct not in ("A", "B", "C", "D"):
        return jsonify({"error": "correct_option must be A, B, C or D"}), 400
    if not isinstance(marks, int) or marks < 1:
        return jsonify({"error": "marks must be a whole number of 1 or more"}), 400

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM exams WHERE id = %s", (exam_id,))
        if not cur.fetchone():
            return jsonify({"error": "Exam not found"}), 404
        cur.execute(
            "INSERT INTO questions (exam_id, question_text, option_a, option_b, "
            "option_c, option_d, correct_option, marks) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (exam_id, text, options[0], options[1], options[2], options[3], correct, marks))
        conn.commit()
        return jsonify({"message": "Question added", "question_id": cur.lastrowid,
                        "served_by": served_by()}), 201
    finally:
        cur.close()
        conn.close()


@exams_bp.route("/<int:exam_id>/questions", methods=["GET"])
@login_required
def get_questions(exam_id):
    is_teacher = session.get("role") == "teacher"

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, title, duration_minutes, is_active FROM exams WHERE id = %s",
                    (exam_id,))
        exam = cur.fetchone()
        if not exam:
            return jsonify({"error": "Exam not found"}), 404
        if not is_teacher and not exam["is_active"]:
            return jsonify({"error": "This exam is not available"}), 403

        columns = "id, question_text, option_a, option_b, option_c, option_d, marks"
        if is_teacher:
            columns += ", correct_option"
        cur.execute("SELECT " + columns + " FROM questions WHERE exam_id = %s ORDER BY id",
                    (exam_id,))
        questions = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return jsonify({"exam": exam, "questions": questions, "served_by": served_by()})
