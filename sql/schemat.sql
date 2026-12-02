CREATE TABLE "oddzial" (
  "id" SERIAL PRIMARY KEY,
  "nazwa" VARCHAR(100) UNIQUE,
  "miasto" VARCHAR(60),
  "adres" VARCHAR(200),
  "telefon" VARCHAR(20)
);

CREATE TABLE "kategoria" (
  "id" SERIAL PRIMARY KEY,
  "nazwa" VARCHAR(50) UNIQUE,
  "opis" TEXT
);

CREATE TABLE "marka" (
  "id" SERIAL PRIMARY KEY,
  "nazwa" VARCHAR(50) UNIQUE
);

CREATE TABLE "model" (
  "id" SERIAL PRIMARY KEY,
  "marka_id" INT,
  "nazwa" VARCHAR(50),
  "rodzaj_paliwa" VARCHAR(20),
  "skrzynia" VARCHAR(20),
  "liczba_miejsc" SMALLINT
);

CREATE TABLE "typ_uszkodzenia" (
  "id" SERIAL PRIMARY KEY,
  "nazwa" VARCHAR(80) UNIQUE,
  "domyslny_koszt" NUMERIC(10,2) CHECK (domyslny_koszt >= 0)
);

CREATE TABLE "samochod" (
  "id" SERIAL PRIMARY KEY,
  "model_id" INT,
  "kategoria_id" INT,
  "oddzial_id" INT,
  "nr_rejestracyjny" VARCHAR(10) UNIQUE,
  "vin" CHAR(17) UNIQUE,
  "rok_produkcji" SMALLINT,
  "kolor" VARCHAR(30),
  "przebieg" INT CHECK (przebieg >= 0),
  "status" VARCHAR(20)
);

CREATE TABLE "cennik" (
  "id" SERIAL PRIMARY KEY,
  "kategoria_id" INT,
  "obowiazuje_od" DATE,
  "obowiazuje_do" DATE,
  "cena_za_dobe" NUMERIC(10,2),
  "limit_km_dobe" INT,
  "oplata_za_km" NUMERIC(10,2),
  "kaucja" NUMERIC(10,2),
  "doplata_inny_oddzial" NUMERIC(10,2),
  "kara_za_dobe" NUMERIC(10,2),
  CHECK (obowiazuje_do IS NULL OR obowiazuje_do >= obowiazuje_od)
);

CREATE TABLE "klient" (
  "id" SERIAL PRIMARY KEY,
  "typ" VARCHAR(10),
  "imie" VARCHAR(50),
  "nazwisko" VARCHAR(50),
  "nazwa_firmy" VARCHAR(150),
  "nip" CHAR(10) UNIQUE,
  "data_urodzenia" DATE,
  "nr_prawa_jazdy" VARCHAR(20) UNIQUE,
  "prawo_jazdy_wazne_do" DATE,
  "email" VARCHAR(100) UNIQUE,
  "haslo_hash" VARCHAR(255),
  "telefon" VARCHAR(20),
  "adres" VARCHAR(200),
  "data_rejestracji" TIMESTAMP DEFAULT (now())
);

CREATE TABLE "pracownik" (
  "id" SERIAL PRIMARY KEY,
  "oddzial_id" INT,
  "imie" VARCHAR(50),
  "nazwisko" VARCHAR(50),
  "login" VARCHAR(30) UNIQUE,
  "haslo_hash" VARCHAR(255),
  "rola" VARCHAR(20),
  "aktywny" BOOLEAN DEFAULT true
);

CREATE TABLE "rezerwacja" (
  "id" SERIAL PRIMARY KEY,
  "klient_id" INT,
  "kategoria_id" INT,
  "samochod_id" INT,
  "oddzial_odbioru_id" INT,
  "oddzial_zwrotu_id" INT,
  "data_od" TIMESTAMP,
  "data_do" TIMESTAMP,
  "cena_wstepna" NUMERIC(10,2),
  "status" VARCHAR(20),
  "utworzona_przez" INT,
  "data_utworzenia" TIMESTAMP DEFAULT (now()),
  CHECK (data_do > data_od)
);

CREATE TABLE "wypozyczenie" (
  "id" SERIAL PRIMARY KEY,
  "rezerwacja_id" INT UNIQUE,
  "klient_id" INT,
  "samochod_id" INT,
  "oddzial_wydania_id" INT,
  "oddzial_zwrotu_id" INT,
  "pracownik_wydajacy_id" INT,
  "pracownik_przyjmujacy_id" INT,
  "data_wydania" TIMESTAMP,
  "planowana_data_zwrotu" TIMESTAMP,
  "data_zwrotu" TIMESTAMP,
  "cennik_id" INT,
  "kaucja" NUMERIC(10,2),
  "kwota_koncowa" NUMERIC(10,2),
  "status" VARCHAR(30)
);

CREATE TABLE "protokol" (
  "id" SERIAL PRIMARY KEY,
  "wypozyczenie_id" INT,
  "typ" VARCHAR(10),
  "pracownik_id" INT,
  "data" TIMESTAMP,
  "przebieg" INT CHECK (przebieg >= 0),
  "poziom_paliwa" SMALLINT CHECK (poziom_paliwa BETWEEN 0 AND 100),
  "uwagi" TEXT
);

CREATE TABLE "uszkodzenie" (
  "id" SERIAL PRIMARY KEY,
  "protokol_id" INT,
  "typ_uszkodzenia_id" INT,
  "opis" TEXT,
  "koszt" NUMERIC(10,2)
);

CREATE TABLE "doplata" (
  "id" SERIAL PRIMARY KEY,
  "wypozyczenie_id" INT,
  "rodzaj" VARCHAR(20),
  "uszkodzenie_id" INT,
  "kwota" NUMERIC(10,2) CHECK (kwota > 0),
  "opis" TEXT
);

CREATE TABLE "platnosc" (
  "id" SERIAL PRIMARY KEY,
  "wypozyczenie_id" INT,
  "rodzaj" VARCHAR(20),
  "metoda" VARCHAR(20),
  "kwota" NUMERIC(10,2) CHECK (kwota > 0),
  "status" VARCHAR(20),
  "data" TIMESTAMP,
  "pracownik_id" INT
);

CREATE UNIQUE INDEX ON "model" ("marka_id", "nazwa");

CREATE UNIQUE INDEX ON "protokol" ("wypozyczenie_id", "typ");

ALTER TABLE "model" ADD FOREIGN KEY ("marka_id") REFERENCES "marka" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "samochod" ADD FOREIGN KEY ("model_id") REFERENCES "model" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "samochod" ADD FOREIGN KEY ("kategoria_id") REFERENCES "kategoria" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "samochod" ADD FOREIGN KEY ("oddzial_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "cennik" ADD FOREIGN KEY ("kategoria_id") REFERENCES "kategoria" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "pracownik" ADD FOREIGN KEY ("oddzial_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("klient_id") REFERENCES "klient" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("kategoria_id") REFERENCES "kategoria" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("samochod_id") REFERENCES "samochod" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("oddzial_odbioru_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("oddzial_zwrotu_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "rezerwacja" ADD FOREIGN KEY ("utworzona_przez") REFERENCES "pracownik" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("rezerwacja_id") REFERENCES "rezerwacja" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("klient_id") REFERENCES "klient" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("samochod_id") REFERENCES "samochod" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("oddzial_wydania_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("oddzial_zwrotu_id") REFERENCES "oddzial" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("pracownik_wydajacy_id") REFERENCES "pracownik" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("pracownik_przyjmujacy_id") REFERENCES "pracownik" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "wypozyczenie" ADD FOREIGN KEY ("cennik_id") REFERENCES "cennik" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "protokol" ADD FOREIGN KEY ("wypozyczenie_id") REFERENCES "wypozyczenie" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "protokol" ADD FOREIGN KEY ("pracownik_id") REFERENCES "pracownik" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "uszkodzenie" ADD FOREIGN KEY ("protokol_id") REFERENCES "protokol" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "uszkodzenie" ADD FOREIGN KEY ("typ_uszkodzenia_id") REFERENCES "typ_uszkodzenia" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "doplata" ADD FOREIGN KEY ("wypozyczenie_id") REFERENCES "wypozyczenie" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "doplata" ADD FOREIGN KEY ("uszkodzenie_id") REFERENCES "uszkodzenie" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "platnosc" ADD FOREIGN KEY ("wypozyczenie_id") REFERENCES "wypozyczenie" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "platnosc" ADD FOREIGN KEY ("pracownik_id") REFERENCES "pracownik" ("id") DEFERRABLE INITIALLY IMMEDIATE;
