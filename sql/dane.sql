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
COMMIT;

