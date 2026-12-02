"""Uwierzytelnianie pracowników i klientów.

Pracownik loguje się loginem (pracownik.login), klient adresem e-mail (klient.email).
Hasła przechowywane są w kolumnach pracownik.haslo_hash / klient.haslo_hash w formacie:
    pbkdf2_sha256$<iteracje>$<sól hex>$<hash hex>

Wygenerowanie hasha dla nowego konta:
    python -m app.auth <haslo>
"""

import hashlib
import hmac
import secrets
import sys
from dataclasses import dataclass

from app.db import get_connection

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000


@dataclass(frozen=True)
class Pracownik:
    id: int
    login: str
    imie: str
    nazwisko: str
    rola: str
    oddzial_id: int | None
    oddzial_nazwa: str | None

    @property
    def pelne_imie(self) -> str:
        return f"{self.imie} {self.nazwisko}"


@dataclass(frozen=True)
class Klient:
    id: int
    email: str
    typ: str
    imie: str
    nazwisko: str
    nazwa_firmy: str | None

    @property
    def pelne_imie(self) -> str:
        if self.typ == "firma" and self.nazwa_firmy:
            return self.nazwa_firmy
        return f"{self.imie} {self.nazwisko}".strip() or self.email


Uzytkownik = Pracownik | Klient


class AuthError(Exception):
    """Nieudane logowanie – komunikat do pokazania użytkownikowi."""


def hash_password(password: str, iterations: int = ITERATIONS) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"{ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    if not stored:
        return False
    try:
        algorithm, iterations, salt_hex, hash_hex = stored.split("$")
        if algorithm != ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
        )
    except ValueError:
        return False
    return hmac.compare_digest(digest.hex(), hash_hex)


# Hash "na pusto", żeby czas odpowiedzi dla nieistniejącego loginu był taki sam
_DUMMY_HASH = hash_password(secrets.token_hex(8))


def authenticate(login: str, password: str) -> Uzytkownik:
    """Sprawdza dane logowania. Login z "@" traktujemy jako e-mail klienta,
    pozostałe jako login pracownika. Zwraca Pracownik albo Klient,
    rzuca AuthError / DatabaseError."""
    login = login.strip()
    if not login or not password:
        raise AuthError("Podaj login i hasło.")
    if "@" in login:
        return _authenticate_klient(login, password)
    return _authenticate_pracownik(login, password)


def _check_password(row, password: str) -> None:
    if row is None:
        verify_password(password, _DUMMY_HASH)
        raise AuthError("Nieprawidłowy login lub hasło.")
    if not verify_password(password, row["haslo_hash"]):
        raise AuthError("Nieprawidłowy login lub hasło.")


def _authenticate_pracownik(login: str, password: str) -> Pracownik:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT p.id, p.login, p.imie, p.nazwisko, p.rola, p.aktywny,
                   p.haslo_hash, p.oddzial_id, o.nazwa AS oddzial_nazwa
            FROM pracownik p
            LEFT JOIN oddzial o ON o.id = p.oddzial_id
            WHERE p.login = %s
            """,
            (login,),
        ).fetchone()

    _check_password(row, password)
    if not row["aktywny"]:
        raise AuthError("Konto jest nieaktywne. Skontaktuj się z administratorem.")

    return Pracownik(
        id=row["id"],
        login=row["login"],
        imie=row["imie"] or "",
        nazwisko=row["nazwisko"] or "",
        rola=row["rola"] or "",
        oddzial_id=row["oddzial_id"],
        oddzial_nazwa=row["oddzial_nazwa"],
    )


def _authenticate_klient(email: str, password: str) -> Klient:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, email, typ, imie, nazwisko, nazwa_firmy, haslo_hash
            FROM klient
            WHERE lower(email) = lower(%s)
            """,
            (email,),
        ).fetchone()

    _check_password(row, password)

    return Klient(
        id=row["id"],
        email=row["email"],
        typ=row["typ"] or "",
        imie=row["imie"] or "",
        nazwisko=row["nazwisko"] or "",
        nazwa_firmy=row["nazwa_firmy"],
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Użycie: python -m app.auth <haslo>")
        sys.exit(1)
    print(hash_password(sys.argv[1]))
