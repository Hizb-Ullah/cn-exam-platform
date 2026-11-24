def calculate_result(conn, attempt_id):
    """Mark an attempt: add up the marks of correct answers and save the result."""
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT exam_id FROM attempts WHERE id = %s", (attempt_id,))
        attempt = cur.fetchone()
        if not attempt:
            return None

        cur.execute("SELECT COALESCE(SUM(marks), 0) AS total FROM questions WHERE exam_id = %s",
                    (attempt["exam_id"],))
        total = int(cur.fetchone()["total"])

        cur.execute(
            "SELECT COALESCE(SUM(q.marks), 0) AS score "
            "FROM answers a JOIN questions q ON q.id = a.question_id "
            "WHERE a.attempt_id = %s AND a.selected_option = q.correct_option",
            (attempt_id,))
        score = int(cur.fetchone()["score"])

        percentage = round(score * 100.0 / total, 2) if total else 0

        cur.execute(
            "INSERT INTO results (attempt_id, score, total_marks, percentage) "
            "VALUES (%s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE score = VALUES(score), "
            "total_marks = VALUES(total_marks), percentage = VALUES(percentage), "
            "evaluated_at = NOW()",
            (attempt_id, score, total, percentage))
        conn.commit()
        return {"score": score, "total_marks": total, "percentage": percentage}
    finally:
        cur.close()
