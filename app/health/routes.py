from flask import Blueprint, jsonify, current_app
from app.db import get_connection

health_bp = Blueprint("health", __name__)


@health_bp.route("/health")
def health():
    db_ok = True
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
    except Exception:
        db_ok = False

    body = {
        "status": "UP" if db_ok else "DOWN",
        "server": current_app.config["SERVER_LABEL"],
        "port": current_app.config["SERVER_PORT"],
        "database": "connected" if db_ok else "unreachable",
    }
    return jsonify(body), (200 if db_ok else 503)
