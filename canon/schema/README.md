# Kanon-Schema

`kanon.schema.json` (Entwurf 0.3) ist die verbindliche, maschinenlesbare Fassung des Weltmodells mit allen acht Bausteinen. Erklärung: [`docs/weltmodell.md`](../../docs/weltmodell.md). Prüfung der Beispiele: `python3 -I tests/validate_examples.py`.

Änderungen am Schema brauchen einen ADR in `docs/adr/` und, falls bestehende Kanons betroffen sind, eine Migration.

**0.3 (additiv, ADR 0002):** `karte` bekommt `titel`, `beschreibung`, `typ`, `beteiligte`, `bedingung`, `wirkung`, `zeitaufwand`, `nur_als_folge`, `gewicht`, `unumkehrbar` und Optionen mit Haltung, Wirkung und Folgekarte; `wirkung` ist maschinell anwendbar (`op`: `delta`, `setze`, `erinnerung`, `sicht_neu`, `history`); `sicht.schicht`; `ereignis.wahl`. Bestehende Kanons bleiben gültig, eine Migration ist nicht nötig.
