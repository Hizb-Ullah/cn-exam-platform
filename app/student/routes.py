from flask import Blueprint, request, jsonify, session, current_app
from app.db import get_connection
from app.auth.utils import role_required
from app.results.service import calculate_result

student_bp = Blueprint("student", __name__, url_prefix="/api/student")


def served_by():
    return current_app.config["SERVER_LABEL"]


def load_attempt(cur, attempt_id):
    """Return the attempt (with time left) if it belongs to the logged-in student."""
    cur.execute(
        "SELECT a.id, a.exam_id, a.student_id, a.status, "
        "e.duration_minutes * 60 - TIMESTAMPDIFF(SECOND, a.started_at, NOW()) AS seconds_left "
        "FROM attempts a JOIN exams e ON e.id = a.exam_id WHERE a.id = %s",
        (attempt_id,))
    attempt = cur.fetchone()
    if not attempt or attempt["student_id"] != session["user_id"]:
        return None
    return attempt


def saved_answers(cur, attempt_id):
    cur.execute("SELECT question_id, selected_option FROM answers WHERE attempt_id = %s",
                (attempt_id,))
    return {str(r["question_id"]): r["selected_option"] for r in cur.fetchall()}


@student_bp.route("/exams/<int:exam_id>/start", methods=["POST"])
@role_required("student")
def start_exam(exam_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, is_active FROM exams WHERE id = %s", (exam_id,))
        exam = cur.fetchone()
        if not exam:
            return jsonify({"error": "Exam not found"}), 404
        if not exam["is_active"]:
            return jsonify({"error": "This exam is not available"}), 403
        cur.execute("SELECT COUNT(*) AS n FROM questions WHERE exam_id = %s", (exam_id,))
        if cur.fetchone()["n"] == 0:
            return jsonify({"error": "This exam has no questions yet"}), 409

        cur.execute("INSERT IGNORE INTO attempts (exam_id, student_id) VALUES (%s, %s)",
                    (exam_id, session["user_id"]))
        conn.commit()
        cur.execute("SELECT id FROM attempts WHERE exam_id = %s AND student_id = %s",
                    (exam_id, session["user_id"]))
        attempt_id = cur.fetchone()["id"]

        attempt = load_attempt(cur, attempt_id)
        if attempt["status"] == "submitted":
            return jsonify({"error": "You have already submitted this exam",
                            "attempt_id": attempt_id}), 409
        return jsonify({"message": "Attempt ready", "attempt_id": attempt_id,
                        "seconds_left": max(0, attempt["seconds_left"]),
                        "answers": saved_answers(cur, attempt_id),
                        "served_by": served_by()})
    finally:
        cur.close()
        conn.close()


@student_bp.route("/attempts/<int:attempt_id>", methods=["GET"])
@role_required("student")
def get_attempt(attempt_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        attempt = load_attempt(cur, attempt_id)
        if not attempt:
            return jsonify({"error": "Attempt not found"}), 404
        return jsonify({"attempt_id": attempt_id, "exam_id": attempt["exam_id"],
                        "status": attempt["status"],
                        "seconds_left": max(0, attempt["seconds_left"]),
                        "answers": saved_answers(cur, attempt_id),
                        "served_by": served_by()})
    finally:
        cur.close()
        conn.close()


@student_bp.route("/attempts/<int:attempt_id>/answers", methods=["PUT"])
@role_required("student")
def save_answer(attempt_id):
    data = request.get_json(silent=True) or {}
    question_id = data.get("question_id")
    option = (data.get("selected_option") or "").upper()
    if not isinstance(question_id, int) or option not in ("A", "B", "C", "D"):
        return jsonify({"error": "question_id (number) and selected_option (A-D) are required"}), 400

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        attempt = load_attempt(cur, attempt_id)
        if not attempt:
            return jsonify({"error": "Attempt not found"}), 404
        if attempt["status"] != "in_progress":
            return jsonify({"error": "This exam is already submitted"}), 409
        if attempt["seconds_left"] <= 0:
            return jsonify({"error": "Time is up"}), 403

        cur.execute("SELECT id FROM questions WHERE id = %s AND exam_id = %s",
                    (question_id, attempt["exam_id"]))
        if not cur.fetchone():
            return jsonify({"error": "Question does not belong to this exam"}), 404

        cur.execute(
            "INSERT INTO answers (attempt_id, question_id, selected_option) "
            "VALUES (%s, %s, %s) "
            "ON DUPLICATE KEY UPDATE selected_option = VALUES(selected_option)",
            (attempt_id, question_id, option))
        conn.commit()
        return jsonify({"saved": True, "question_id": question_id,
                        "selected_option": option, "served_by": served_by()})
    finally:
        cur.close()
        conn.close()


@student_bp.route("/attempts/<int:attempt_id>/submit", methods=["POST"])
@role_required("student")
def submit_attempt(attempt_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        attempt = load_attempt(cur, attempt_id)
        if not attempt:
            return jsonify({"error": "Attempt not found"}), 404

        cur.execute(
            "UPDATE attempts SET status = 'submitted', submitted_at = NOW() "
            "WHERE id = %s AND status = 'in_progress'", (attempt_id,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "This exam is already submitted"}), 409
        calculate_result(conn, attempt_id)
        return jsonify({"message": "Exam submitted", "attempt_id": attempt_id,
                        "answers_saved": len(saved_answers(cur, attempt_id)),
                        "served_by": served_by()})
    finally:
        cur.close()
        conn.close()


