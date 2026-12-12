import mysql.connector
from mysql.connector import Error
from app.config import get_settings


def _base_connection():
    settings = get_settings()
    return mysql.connector.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
    )


def get_connection():
    settings = get_settings()
    return mysql.connector.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database=settings.MYSQL_DATABASE,
    )


def init_db() -> None:
    settings = get_settings()
    conn = None
    cursor = None
    try:
        conn = _base_connection()
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}`")
        conn.commit()
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS study_plans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                topic VARCHAR(200) NOT NULL,
                days INT NOT NULL,
                daily_hours FLOAT NOT NULL,
                plan_markdown LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INT AUTO_INCREMENT PRIMARY KEY,
                topic VARCHAR(200) NOT NULL,
                score INT NOT NULL,
                total_questions INT NOT NULL,
                accuracy_pct FLOAT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS doubt_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                topic VARCHAR(200) DEFAULT 'General',
                doubt_text TEXT NOT NULL,
                answer_text LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    except Error as exc:
        raise RuntimeError(f"MySQL table initialization failed: {exc}") from exc
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
            