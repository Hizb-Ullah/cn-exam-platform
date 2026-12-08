import mysql.connector
from app.config import Config


def get_connection():
    """Open a new connection to the shared MySQL database."""
    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        connection_timeout=3,
    )
