# ADR 0002: Architektur des ersten Prototyps

Status: vorgeschlagen (PR „Prototyp“)

## Kontext
Der Prototyp soll die Stufe „Muss“ aus `docs/weltmodell.md` lauffähig zeigen: Kanon-Speicher, Ereigniskarten, Erzähler-Prompt, Weboberfläche und ein Testszenario (die Abende in Kolmsfurt). Der Nutzer wollte ein webbasiertes JavaScript-Frontend und hat die Wahl des Backends offen gelassen. Das Sprachmodell ist nicht festgelegt.

## Entscheidung
- **Backend Python 3 mit FastAPI.** Schema-Prüfung und Invarianten (`tests/validate_examples.py`) waren schon Python (`jsonschema`); ein einziger Code für Prüfung, Engine und Tests vermeidet doppelte Logik. Eine spätere Einbindung von libra_tts ist in Python einfacher. Abhängigkeiten: `fastapi`, `uvicorn`, `jsonschema`, `httpx` (für die Claude API ohne SDK).
- **Frontend: statisches HTML, CSS und JavaScript ohne Build-Schritt** (`web/`), von FastAPI ausgeliefert. Alle Texte kommen per `textContent` in die Seite.
- **Aufteilung nach AGENTS.md:** `engine/` (Kanon-Logik, kein Netz, kein Sprachmodell), `narrator/` (Prompts und Anbindung), `server/` (API), `web/` (Oberfläche).
- **Sprachmodell austauschbar:** Schnittstelle `Sprachmodell.antworte(system, nutzer, daten)`. Standard ist die Claude API (`ANTHROPIC_API_KEY`, Modell über `FANTASY_MODEL`, Standard `claude-sonnet-5-5`); ohne Schlüssel läuft der **Mock-Modus** (deterministisch, ohne Netz) für Tests und Demo. Schlüssel gehören nur in die Umgebung.
- **Der Kanon entscheidet.** Der Erzähler liefert Text und höchstens Vorschläge (Erinnerung, Glaube/Gerücht). Die Plausibilitätsprüfung verwirft Texte mit nicht anwesenden Wesen oder fehlenden Pflichtpunkten (eine Korrekturrunde, dann ersetzt der Kanon den Text) und filtert Vorschläge (nur Anwesende, nie Wahrheit, Lüge oder Geheimnis).
- **Persistenz:** ein JSON-Spielstand (`var/spielstand.json`, nicht im Repo) aus Kanon und Sitzung. Jede Aktion läuft atomar: verletzt sie Schema oder Invarianten, wird sie vollständig zurückgenommen.
- **Zeitrechnung des Prototyps:** 12 Monate zu 30 Tagen, vier Tageszeiten, Jahreszeit wird nicht fortgeschrieben.

## Schema 0.3 (additiv)
Neue optionale Felder für Karten (Stoff, Beteiligte, Bedingung, Wirkung, Zeitaufwand, Optionen mit Haltung und Folgekarte), maschinell anwendbare Wirkungen (`op`), `sicht.schicht`, `ereignis.wahl`, Kartenstatus `verfallen`. Details in `canon/schema/README.md`. **Migration:** keine nötig; `kolmsfurt.json` bleibt gültig.

## Folgen
- Weitergabe, Pause und Rückkehr sind Engine-Funktionen mit Tests, unabhängig vom Sprachmodell.
- Karten ohne Optionen sind „Weiter“-Karten; Wegmarken und Karten mit Optionen werden bei der Rückkehr nie übersprungen.
- Nicht im Prototyp: Bild, Ton, Karten (Geografie), Mehrspieler, Staffelbögen, Mächte mit Zug/Gegenzug, freie Texteingabe.
