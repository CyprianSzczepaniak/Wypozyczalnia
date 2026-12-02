"""Konfiguracja aplikacji.

Parametry połączenia z bazą można nadpisać zmiennymi środowiskowymi:
WYP_DB_HOST, WYP_DB_PORT, WYP_DB_NAME, WYP_DB_USER, WYP_DB_PASSWORD.
"""

import os

DB_CONFIG = {
    "host": os.getenv("WYP_DB_HOST", "localhost"),
    "port": int(os.getenv("WYP_DB_PORT", "5432")),
    "dbname": os.getenv("WYP_DB_NAME", "wypozyczalnia"),
    "user": os.getenv("WYP_DB_USER", "postgres"),
    "password": os.getenv("WYP_DB_PASSWORD", "1"),
    "connect_timeout": 5,
}
