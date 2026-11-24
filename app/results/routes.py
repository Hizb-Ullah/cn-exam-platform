from flask import Blueprint, jsonify, session, current_app
from app.db import get_connection
from app.auth.utils import login_required, role_required

results_bp = Blueprint("results", __name__, url_prefix="/api/results")


def served_by():
    return current_app.config["SERVER_LABEL"]


def clean(rows):
    for r in rows:
        if r.get("percentage") is not None:
            r["percentage"] = float(r["percentage"])
    return rows


@results_bp.route("/my")
@role_required("student")
def my_results():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT r.attempt_id, e.title, r.score, r.total_marks, r.percentage, a.submitted_at "
            "FROM results r JOIN attempts a ON a.id = r.attempt_id "
            "JOIN exams e ON e.id = a.exam_id "
            "WHERE a.student_id = %s ORDER BY a.submitted_at DESC", (session["user_id"],))
        rows = clean(cur.fetchall())
    finally:
        cur.close()
        conn.close()
    return jsonify({"results": rows, "served_by": served_by()})


@results_bp.route("/attempts/<int:attempt_id>")
@login_required
def attempt_result(attempt_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT r.attempt_id, e.title, u.full_name, a.student_id, "
            "r.score, r.total_marks, r.percentage, a.submitted_at "
            "FROM results r JOIN attempts a ON a.id = r.attempt_id "
            "JOIN exams e ON e.id = a.exam_id JOIN users u ON u.id = a.student_id "
            "WHERE r.attempt_id = %s", (attempt_id,))
        row = cur.fetchone()
    finally:
        cur.close()
        conn.close()

    if not row:
        return jsonify({"error": "Result not available"}), 404
    if session.get("role") != "teacher" and row["student_id"] != session["user_id"]:
        return jsonify({"error": "Result not available"}), 404
    return jsonify({"result": clean([row])[0], "served_by": served_by()})


@results_bp.route("/exam/<int:exam_id>")
@role_required("teacher")
def exam_results(exam_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, title FROM exams WHERE id = %s", (exam_id,))
        exam = cur.fetchone()
        if not exam:
            return jsonify({"error": "Exam not found"}), 404
        cur.execute(
            "SELECT a.id AS attempt_id, u.full_name, u.email, a.status, a.submitted_at, "
            "r.score, r.total_marks, r.percentage "
            "FROM attempts a JOIN users u ON u.id = a.student_id "
            "LEFT JOIN results r ON r.attempt_id = a.id "
            "WHERE a.exam_id = %s ORDER BY a.id", (exam_id,))
        rows = clean(cur.fetchall())
    finally:
        cur.close()
        conn.close()

    marked = [r["percentage"] for r in rows if r["percentage"] is not None]
    summary = {"total_attempts": len(rows), "marked": len(marked),
               "average_percentage": round(sum(marked) / len(marked), 2) if marked else None}
    return jsonify({"exam": exam, "summary": summary, "submissions": rows,
                    "served_by": served_by()})
