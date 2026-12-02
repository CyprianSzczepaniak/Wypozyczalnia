-- sprawdzanie aktualnej podłączonej bazy danych
-- SELECT
--     current_database() AS baza,
--     current_schema() AS schemat,
--     to_regclass('public.oddzial') AS tabela;

BEGIN;

-- 1. ODDZIALY
INSERT INTO oddzial (nazwa, miasto, adres, telefon)
VALUES
  ('Wroclaw Centrum', 'Wroclaw', 'ul. Legnicka 10', '123456789'),
  ('Warszawa Centrum', 'Warszawa', 'ul. Marszalkowska 20', '234567890'),
  ('Krakow Centrum', 'Krakow', 'ul. Dluga 15', '345678901')
ON CONFLICT (nazwa) DO NOTHING;

-- 2. KATEGORIE
INSERT INTO kategoria (nazwa, opis)
VALUES
  ('Ekonomiczna', 'Male samochody miejskie'),
  ('Kompaktowa', 'Samochody do codziennej jazdy'),
  ('SUV', 'Wieksze samochody rodzinne'),
  ('Premium', 'Samochody luksusowe')
ON CONFLICT (nazwa) DO NOTHING;

-- 3. MARKI
INSERT INTO marka (nazwa)
VALUES
  ('Toyota'), ('Volkswagen'), ('BMW'), ('Skoda'), ('Hyundai')
ON CONFLICT (nazwa) DO NOTHING;

-- 4. TYPY USZKODZEN
INSERT INTO typ_uszkodzenia (nazwa, domyslny_koszt)
VALUES
  ('Rysa', 300.00),
  ('Wgniecenie', 800.00),
  ('Peknieta szyba', 1200.00),
  ('Uszkodzone lusterko', 500.00),
  ('Uszkodzona opona', 400.00)
ON CONFLICT (nazwa) DO NOTHING;

-- 5. MODELE 
INSERT INTO model (marka_id, nazwa, rodzaj_paliwa, skrzynia, liczba_miejsc)
SELECT m.id, v.nazwa, v.paliwo, v.skrzynia, v.miejsca
FROM (VALUES
  ('Toyota', 'Yaris', 'benzyna', 'manualna', 5),
  ('Toyota', 'Corolla', 'hybryda', 'automatyczna', 5),
  ('Volkswagen', 'Golf', 'benzyna', 'manualna', 5),
  ('Volkswagen', 'Tiguan', 'diesel', 'automatyczna', 5),
  ('BMW', 'Seria 3', 'benzyna', 'automatyczna', 5),
  ('Skoda', 'Octavia', 'diesel', 'manualna', 5),
  ('Hyundai', 'Tucson', 'hybryda', 'automatyczna', 5),
  ('Hyundai', 'i20', 'benzyna', 'manualna', 5)
) AS v(marka, nazwa, paliwo, skrzynia, miejsca)
JOIN marka m ON m.nazwa = v.marka
WHERE NOT EXISTS (
  SELECT 1 FROM model x WHERE x.marka_id = m.id AND x.nazwa = v.nazwa
);

-- 6. PRACOWNICY (konta testowe: admin / admin123, jnowak / pracownik123)
-- nowy hash: python -m app.auth <haslo>
INSERT INTO pracownik (oddzial_id, imie, nazwisko, login, haslo_hash, rola, aktywny)
SELECT o.id, v.imie, v.nazwisko, v.login, v.haslo_hash, v.rola, true
FROM (VALUES
  ('Wroclaw Centrum', 'Adam', 'Kowalski', 'admin',
   'pbkdf2_sha256$600000$aec44c3699f33fcadac60ad4f53532dd$07530a0d1ff7114cd5b9ded1cd12d678ba172d52cfea83e1f0dce3960f9d96d2',
   'administrator'),
  ('Warszawa Centrum', 'Jan', 'Nowak', 'jnowak',
   'pbkdf2_sha256$600000$112a417eba0fa28fcdcf5fe4d07913e7$69ac1f024d8e6f6afadb7e456d629cef309558d1bca42a6a6d52c4c5e0d833f5',
   'pracownik')
) AS v(oddzial, imie, nazwisko, login, haslo_hash, rola)
JOIN oddzial o ON o.nazwa = v.oddzial
ON CONFLICT (login) DO NOTHING;

-- 7. SAMOCHODY (status: dostepny / wypozyczony / serwis / wycofany)
INSERT INTO samochod (model_id, kategoria_id, oddzial_id, nr_rejestracyjny, vin,
                      rok_produkcji, kolor, przebieg, status)
SELECT mo.id, k.id, o.id, v.nr, v.vin, v.rok, v.kolor, v.przebieg, v.status
FROM (VALUES
  ('Toyota', 'Yaris', 'Ekonomiczna', 'Wroclaw Centrum', 'DW1001A', 'JTDKBABC100000001', 2022, 'bialy', 31000, 'dostepny'),
  ('Hyundai', 'i20', 'Ekonomiczna', 'Wroclaw Centrum', 'DW1002A', 'KMHBB81CBNU000002', 2023, 'czerwony', 18000, 'dostepny'),
  ('Toyota', 'Corolla', 'Kompaktowa', 'Wroclaw Centrum', 'DW1003A', 'JTDBAMDE100000003', 2023, 'szary', 24000, 'dostepny'),
  ('Volkswagen', 'Golf', 'Kompaktowa', 'Warszawa Centrum', 'WA2001B', 'WVWZZZCDZPW000004', 2022, 'granatowy', 42000, 'dostepny'),
  ('Skoda', 'Octavia', 'Kompaktowa', 'Warszawa Centrum', 'WA2002B', 'TMBJJ7NX0P0000005', 2021, 'czarny', 67000, 'serwis'),
  ('Volkswagen', 'Tiguan', 'SUV', 'Warszawa Centrum', 'WA2003B', 'WVGZZZ5NZPW000006', 2023, 'bialy', 21000, 'dostepny'),
  ('Hyundai', 'Tucson', 'SUV', 'Krakow Centrum', 'KR3001C', 'TMAJ381AAPJ000007', 2024, 'zielony', 9000, 'dostepny'),
  ('BMW', 'Seria 3', 'Premium', 'Krakow Centrum', 'KR3002C', 'WBA5R1C00PF000008', 2023, 'czarny', 15000, 'dostepny'),
  ('Toyota', 'Yaris', 'Ekonomiczna', 'Krakow Centrum', 'KR3003C', 'JTDKBABC100000009', 2021, 'niebieski', 58000, 'dostepny')
) AS v(marka, model, kategoria, oddzial, nr, vin, rok, kolor, przebieg, status)
JOIN marka ma    ON ma.nazwa = v.marka
JOIN model mo    ON mo.marka_id = ma.id AND mo.nazwa = v.model
JOIN kategoria k ON k.nazwa = v.kategoria
JOIN oddzial o   ON o.nazwa = v.oddzial
ON CONFLICT (nr_rejestracyjny) DO NOTHING;

-- 8. CENNIK (aktualny dla kazdej kategorii, obowiazuje_do NULL = bezterminowo)
INSERT INTO cennik (kategoria_id, obowiazuje_od, obowiazuje_do, cena_za_dobe, limit_km_dobe,
                    oplata_za_km, kaucja, doplata_inny_oddzial, kara_za_dobe)
SELECT k.id, DATE '2026-01-01', NULL, v.cena, v.limit_km, v.za_km, v.kaucja, v.inny_oddzial, v.kara
FROM (VALUES
  ('Ekonomiczna', 129.00, 300, 0.50,  800.00, 150.00, 200.00),
  ('Kompaktowa',  169.00, 300, 0.70, 1200.00, 150.00, 250.00),
  ('SUV',         249.00, 400, 0.90, 2000.00, 200.00, 350.00),
  ('Premium',     399.00, 400, 1.50, 4000.00, 300.00, 600.00)
) AS v(kategoria, cena, limit_km, za_km, kaucja, inny_oddzial, kara)
JOIN kategoria k ON k.nazwa = v.kategoria
WHERE NOT EXISTS (
  SELECT 1 FROM cennik c WHERE c.kategoria_id = k.id AND c.obowiazuje_od = DATE '2026-01-01'
);

-- 9. KLIENCI (konta testowe: anna.wisniewska@example.com / klient123,
--                            biuro@transpol.example.com / klient123)
INSERT INTO klient (typ, imie, nazwisko, nazwa_firmy, nip, data_urodzenia, nr_prawa_jazdy,
                    prawo_jazdy_wazne_do, email, haslo_hash, telefon, adres)
VALUES
  ('osoba', 'Anna', 'Wisniewska', NULL, NULL, DATE '1994-05-12', 'PJ1234567',
   DATE '2033-05-12', 'anna.wisniewska@example.com',
   'pbkdf2_sha256$600000$84eb4f4f9e1e9a4fc113a6bd7fb9f43a$03a6d662cbca499a8b10aaedc4897ceca9383b56377b197a393f595ce6476230',
   '501234567', 'ul. Kwiatowa 5, Wroclaw'),
  ('firma', 'Piotr', 'Zielinski', 'Transpol Sp. z o.o.', '8971234567', NULL, 'PJ7654321',
   DATE '2031-09-30', 'biuro@transpol.example.com',
   'pbkdf2_sha256$600000$b8303c267f5d88ce16982b7bcbac097a$7c5cb21af4b40c717f79532bb306f6b7285a12c905fb1928f704fc99200c3ae0',
   '712345678', 'ul. Przemyslowa 12, Warszawa')
ON CONFLICT (email) DO NOTHING;

-- 10. PRZYKLADOWA REZERWACJA (blokuje Tiguana WA2003B na 10-15.12.2026)
-- statusy rezerwacji: nowa / potwierdzona / anulowana / zrealizowana
INSERT INTO rezerwacja (klient_id, kategoria_id, samochod_id, oddzial_odbioru_id, oddzial_zwrotu_id,
                        data_od, data_do, cena_wstepna, status)
SELECT kl.id, s.kategoria_id, s.id, s.oddzial_id, s.oddzial_id,
       TIMESTAMP '2026-12-10 00:00', TIMESTAMP '2026-12-15 00:00', 5 * 249.00, 'potwierdzona'
FROM klient kl, samochod s
WHERE kl.email = 'anna.wisniewska@example.com' AND s.nr_rejestracyjny = 'WA2003B'
  AND NOT EXISTS (SELECT 1 FROM rezerwacja r WHERE r.samochod_id = s.id AND r.klient_id = kl.id);
COMMIT;
