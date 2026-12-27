import sqlite3

DATABASE = "urls.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_url TEXT NOT NULL,
                short_code TEXT NOT NULL UNIQUE,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def create_url(original_url, short_code):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO urls (original_url, short_code)
            VALUES (?, ?)
            """,
            (original_url, short_code)
        )

    return get_url(short_code)


def get_url(short_code):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM urls WHERE short_code = ?",
            (short_code,)
        ).fetchone()

    return dict(row) if row else None


def get_all_urls():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM urls ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def increment_clicks(short_code):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?",
            (short_code,)
        )

        return cursor.rowcount > 0


def delete_url(short_code):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM urls WHERE short_code = ?",
            (short_code,)
        )

        return cursor.rowcount > 0