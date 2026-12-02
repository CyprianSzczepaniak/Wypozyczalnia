"""Warstwa dostępu do bazy PostgreSQL."""

from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app.config import DB_CONFIG


class DatabaseError(Exception):
    """Błąd połączenia lub zapytania z komunikatem dla użytkownika."""


@contextmanager
def get_connection():
    """Zwraca połączenie (wiersze jako dict). Commit przy sukcesie, rollback przy błędzie."""
    try:
        conn = psycopg.connect(**DB_CONFIG, row_factory=dict_row)
    except psycopg.OperationalError as e:
        raise DatabaseError(
            "Nie można połączyć się z bazą danych.\n"
            f"Sprawdź, czy PostgreSQL działa ({DB_CONFIG['host']}:{DB_CONFIG['port']}, "
            f"baza '{DB_CONFIG['dbname']}').\n\nSzczegóły: {e}"
        ) from e
    try:
        with conn:
            yield conn
    finally:
        conn.close()
