"""Zapytania dotyczące floty: słowniki do filtrów i wyszukiwanie dostępnych aut."""

from datetime import date

from app.db import get_connection

# Statusy samochodu, przy których auta nie da się wypożyczyć niezależnie od terminu
STATUSY_NIEDOSTEPNE = ("serwis", "wycofany")
# Statusy rezerwacji, które blokują auto w danym terminie
STATUSY_REZERWACJI_BLOKUJACE = ("nowa", "potwierdzona")


def lista_oddzialow() -> list[dict]:
    with get_connection() as conn:
        return conn.execute("SELECT id, nazwa, miasto FROM oddzial ORDER BY miasto, nazwa").fetchall()


def lista_kategorii() -> list[dict]:
    with get_connection() as conn:
        return conn.execute("SELECT id, nazwa FROM kategoria ORDER BY nazwa").fetchall()


def lista_paliw() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT rodzaj_paliwa FROM model WHERE rodzaj_paliwa IS NOT NULL ORDER BY 1"
        ).fetchall()
    return [r["rodzaj_paliwa"] for r in rows]


def lista_skrzyn() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT skrzynia FROM model WHERE skrzynia IS NOT NULL ORDER BY 1"
        ).fetchall()
    return [r["skrzynia"] for r in rows]


def dostepne_pojazdy(
    data_od: date,
    data_do: date,
    oddzial_id: int | None = None,
    kategoria_id: int | None = None,
    paliwo: str | None = None,
    skrzynia: str | None = None,
) -> list[dict]:
    """Auta, które można wypożyczyć w przedziale [data_od, data_do).

    Auto jest dostępne, gdy:
      - nie jest w serwisie / wycofane,
      - nie ma rezerwacji (nowa/potwierdzona) nachodzącej na ten termin,
      - nie ma wypożyczenia nachodzącego na ten termin (niezwrócone auto
        po planowanym terminie blokuje je do dziś).
    Cena pochodzi z cennika kategorii obowiązującego w dniu odbioru.
    """
    dni = max((data_do - data_od).days, 1)
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT s.id,
                   ma.nazwa AS marka, mo.nazwa AS model,
                   k.nazwa AS kategoria,
                   s.rok_produkcji, s.kolor, s.przebieg,
                   mo.rodzaj_paliwa, mo.skrzynia, mo.liczba_miejsc,
                   o.nazwa AS oddzial, o.miasto,
                   c.cena_za_dobe, c.kaucja, c.limit_km_dobe,
                   c.cena_za_dobe * %(dni)s AS cena_calkowita
            FROM samochod s
            JOIN model mo     ON mo.id = s.model_id
            JOIN marka ma     ON ma.id = mo.marka_id
            JOIN kategoria k  ON k.id = s.kategoria_id
            JOIN oddzial o    ON o.id = s.oddzial_id
            LEFT JOIN LATERAL (
                SELECT cena_za_dobe, kaucja, limit_km_dobe
                FROM cennik
                WHERE kategoria_id = s.kategoria_id
                  AND obowiazuje_od <= %(od)s
                  AND (obowiazuje_do IS NULL OR obowiazuje_do >= %(od)s)
                ORDER BY obowiazuje_od DESC
                LIMIT 1
            ) c ON true
            WHERE COALESCE(s.status, '') <> ALL(%(niedostepne)s)
              AND (%(oddzial)s::int  IS NULL OR s.oddzial_id = %(oddzial)s)
              AND (%(kategoria)s::int IS NULL OR s.kategoria_id = %(kategoria)s)
              AND (%(paliwo)s::text  IS NULL OR mo.rodzaj_paliwa = %(paliwo)s)
              AND (%(skrzynia)s::text IS NULL OR mo.skrzynia = %(skrzynia)s)
              AND NOT EXISTS (
                  SELECT 1 FROM rezerwacja r
                  WHERE r.samochod_id = s.id
                    AND r.status = ANY(%(blokujace)s)
                    AND r.data_od < %(do)s::timestamp
                    AND r.data_do > %(od)s::timestamp
              )
              AND NOT EXISTS (
                  SELECT 1 FROM wypozyczenie w
                  WHERE w.samochod_id = s.id
                    AND w.data_wydania < %(do)s::timestamp
                    AND COALESCE(w.data_zwrotu, GREATEST(w.planowana_data_zwrotu, now()))
                        > %(od)s::timestamp
              )
            ORDER BY c.cena_za_dobe NULLS LAST, ma.nazwa, mo.nazwa
            """,
            {
                "od": data_od,
                "do": data_do,
                "dni": dni,
                "oddzial": oddzial_id,
                "kategoria": kategoria_id,
                "paliwo": paliwo,
                "skrzynia": skrzynia,
                "niedostepne": list(STATUSY_NIEDOSTEPNE),
                "blokujace": list(STATUSY_REZERWACJI_BLOKUJACE),
            },
        ).fetchall()
