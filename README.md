# System zarządzania wypożyczalnią samochodów
Projekt na przedmiot Bazy Danych — PostgreSQL + Python (PySide6).

## Uruchomienie
```
pip install PySide6 "psycopg[binary]"
python main.py
```
Połączenie z bazą: `app/config.py` (domyślnie `postgres` / `1` @ `localhost:5432/wypozyczalnia`),
można nadpisać zmiennymi `WYP_DB_HOST`, `WYP_DB_PORT`, `WYP_DB_NAME`, `WYP_DB_USER`, `WYP_DB_PASSWORD`.

Konta testowe (z `sql/dane.sql`):
- pracownicy (logowanie loginem → panel pracownika): `admin` / `admin123`, `jnowak` / `pracownik123`
- klienci (logowanie e-mailem → panel klienta): `anna.wisniewska@example.com` / `klient123`,
  `biuro@transpol.example.com` / `klient123`

Hash hasła dla nowego konta: `python -m app.auth <haslo>`.

Baza założona przed dodaniem logowania klientów: uruchom `sql/migracje/001_klient_haslo.sql`,
potem ponownie `sql/dane.sql`.

ADD:
Tam sobie coś wyeksportowałem.
Hasło to 1
Co trzeba mieć XD:
PostgreSQL zainstalowne.
ctrl shit p
    |
    |
    v
PGSQL: Change PostgreSQL Database
    |
    |
    v
wypozyczalnia