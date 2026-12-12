"""Small database helper built on top of PyMySQL.

Every database call opens a connection through `get_cursor()`. The context
manager commits on success (when `commit=True`), rolls back on any exception,
and always closes the connection. This keeps transactions consistent without
requiring a full ORM.
"""

from contextlib import contextmanager

import pymysql
from flask import current_app
from pymysql.cursors import DictCursor


def get_connection():
    """Create a new PyMySQL connection using the active app configuration."""
    return pymysql.connect(
        host=current_app.config["DB_HOST"],
        port=current_app.config["DB_PORT"],
        user=current_app.config["DB_USER"],
        password=current_app.config["DB_PASSWORD"],
        database=current_app.config["DB_NAME"],
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
    )


@contextmanager
def get_cursor(commit: bool = False):
    """Yield a dictionary cursor inside a transaction.

    Example:
        with get_cursor(commit=True) as cursor:
            cursor.execute("INSERT INTO customers (...) VALUES (...)", values)
    """
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            yield cursor
        if commit:
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
