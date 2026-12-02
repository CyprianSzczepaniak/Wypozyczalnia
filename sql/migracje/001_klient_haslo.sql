-- Dla baz utworzonych przed dodaniem logowania klientów.
ALTER TABLE klient ADD COLUMN IF NOT EXISTS haslo_hash VARCHAR(255);
