# Endlose Geschichtenwelt (fantasyworld)

Eine endlose, interaktive Geschichtenwelt: Geschichten entstehen beim Betreten, bleiben bestehen und leben von Beziehungen. Ein Sprachmodell erzählt, ein fester Kanon entscheidet, was gilt.

Einstieg für Menschen und Agents: [AGENTS.md](AGENTS.md). Weltmodell: [docs/weltmodell.md](docs/weltmodell.md).

## Prototyp: Start

Voraussetzung: Python 3.11 oder neuer.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 -m uvicorn server.app:app --port 8000
```

Dann [http://localhost:8000](http://localhost:8000) öffnen. Ohne Schlüssel läuft der **Mock-Erzähler** (deterministisch, ohne Netz): Er gibt den Kartentext des Kanons wieder. Für echte Erzählung:

```bash
export ANTHROPIC_API_KEY=...          # nie ins Repo legen
export FANTASY_MODEL=claude-sonnet-5-5   # optional, Standard
python3 -m uvicorn server.app:app --port 8000
```

| Umgebungsvariable | Bedeutung | Standard |
| --- | --- | --- |
| `FANTASY_LLM` | `auto` (Claude, wenn Schlüssel da, sonst Mock), `claude`, `mock` | `auto` |
| `ANTHROPIC_API_KEY`, `FANTASY_MODEL` | Claude API | – / `claude-sonnet-5-5` |
| `FANTASY_KANON` | Start-Kanon | `canon/examples/abende_kolmsfurt.json` |
| `FANTASY_STATE` | Spielstand (JSON) | `var/spielstand.json` |
| `FANTASY_SEED` | Seed für das Ziehen der Karten | `1` |

„Neu beginnen“ in der Oberfläche setzt den Spielstand auf den Start-Kanon zurück.

## Testszenario: die Abende in Kolmsfurt

Nach der Flucht kommst du in die Schenke „Zum Nassen Hund“ (Szene 7 und 7b der [Beispielsitzung](docs/beispielsitzung.md)).

1. **Karte ziehen** → Ein Abend im Nassen Hund. Wähle eine Einladung (Torwen, Mira, die Heschs, Zuhören); die Optionen sind Haltungen, keine Texte.
2. Die Wahl wird zum **Ereignis** mit Ursache, Ort und Zeit; Vertrauen, Erinnerungen und Haltungen wandern an die Betroffenen (Chronik rechts). Am Ende fragt „Komm mit mir“ nach einem „Noch nicht“, denn Vertrauen und Anlass fehlen.
3. **Pause** → 20 Tage: Die Uhr springt tageweise vor und hält bei der unvermeidbaren Karte „Die Frist der Zollherren läuft ab“ (Rückblick „Was inzwischen geschah“).
4. Weitere Pausen führen zu Abend 2 (Aschenblüten, nur mit der Fähigkeit „Schilfwege lesen“) und Abend 3, einer Wegmarke (Mira öffnet die Schicht „Geheimnis“, wenn du von der Fähre erzählst).

## Tests

```bash
pip install -r requirements-dev.txt
python3 -m pytest -q tests                # Engine, Erzähler-Prüfung, goldenes Szenario, API
python3 -I tests/validate_examples.py     # Beispielkanons gegen Schema und Invarianten
```

Die Tests brauchen weder Netz noch Schlüssel (Mock-Modus, Skript-Modelle).

## Aufbau

```
canon/schema/    Schema des Kanons (0.3), canon/examples/ Beispielkanons und Testszenario
engine/          Kanon-Speicher, Weltuhr, Karten, Weitergabe, Plausibilität, Spielablauf
narrator/        Prompt (prompts/erzaehler_v1.md), Kanon-Auszug, Erzähler, Modell-Anbindung
server/          FastAPI: JSON-API und Auslieferung von web/
web/             Oberfläche (HTML, CSS, JavaScript, kein Build)
tests/           pytest und Beispielprüfung
docs/            Idee, Beispielsitzung, Weltmodell, Entscheidungen (ADR)
```

API (Auszug): `GET /api/zustand`, `POST /api/szene`, `POST /api/wahl {option_id | auto}`, `POST /api/pause`, `POST /api/rueckkehr {tage}`, `GET /api/chronik`, `POST /api/neu`.

## Grenzen des Prototyps

Ohne Bild, Ton, Karten (Geografie), Mehrspieler, Staffelbögen und freie Texteingabe. Zeitrechnung vereinfacht (12 × 30 Tage, Jahreszeit fix). Die Zahlen für Vertrauensänderungen im Testszenario sind Annahmen; nur die Werte aus Szene 7 (Torwen 0 → 2, Mira 0 → 1) stammen aus der Beispielsitzung.
