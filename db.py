import pymysql
from pymysql.cursors import DictCursor
from config import Config


def get_connection(include_db: bool = True, autocommit: bool = False):
    """Create and return a PyMySQL connection using DictCursor."""
    kwargs = {
        "host": Config.MYSQL_HOST,
        "port": Config.MYSQL_PORT,
        "user": Config.MYSQL_USER,
        "password": Config.MYSQL_PASSWORD,
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": autocommit,
    }
    if include_db:
        kwargs["database"] = Config.MYSQL_DB
    use_ssl = Config.MYSQL_SSL == "true" or (
        Config.MYSQL_SSL == "auto" and "aivencloud.com" in Config.MYSQL_HOST
    )
    if use_ssl:
        kwargs["ssl"] = {"check_hostname": False}
    return pymysql.connect(**kwargs)


def test_connection():
    """Return (ok: bool, message: str) for database health check."""
    try:
        conn = get_connection(include_db=True)
        with conn.cursor() as cur:
            cur.execute("SELECT DATABASE() AS db, VERSION() AS version")
            row = cur.fetchone()
        conn.close()
        return True, f"Connected to {row['db']} (MySQL {row['version']})"
    except Exception as exc:
        return False, str(exc)
