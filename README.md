# Endlose Geschichtenwelt (fantasyworld)

Eine endlose, interaktive Geschichtenwelt: Geschichten entstehen beim Betreten, bleiben bestehen und leben von Beziehungen. Ein Sprachmodell erzählt, ein fester Kanon entscheidet, was gilt.

Einstieg für Menschen und Agents: [AGENTS.md](AGENTS.md). Weltmodell: [docs/weltmodell.md](docs/weltmodell.md).

## Lokale Bibliothek · erster App-Prototyp

Für [Stufe A](docs/spielarchitektur.md#8--bauentscheidung-und-abnahme) im
Projektordner mit eingerichteter Python-Umgebung starten.

```powershell
.\.venv\Scripts\python.exe -m uvicorn server.prototype:app --host 127.0.0.1 --port 8016
```

[Bibliothek öffnen](http://127.0.0.1:8016). Wähle das Werk über die
Buchhandlung, übernimm Jona oder Hannah oder entwirf eine eigene Figur.
Prüfe den Bogen und bestätige den Start. Kehre zum Regal zurück und starte
dasselbe Werk mit einer anderen Figur. Die bisherigen Einstiege bleiben
in diesem Serverprozess abrufbar.

Die Erprobung endet beim simulierten Prolog. Alle Browser am selben lokalen
Server teilen sich das Regal. Verwende erfundene Angaben. Beim Beenden des
Servers gehen die Varianten verloren. Autoren- und Developeransicht zeigen
separate Beispiele. Um sie freizuschalten, setze vor dem Start in derselben
PowerShell-Sitzung `$env:FANTASY_PREVIEW_CODE` auf einen selbst gewählten
Testcode und gib ihn in der jeweiligen Ansicht ein. Ohne Konfiguration
bleiben beide Bereiche gesperrt. Verwende dafür kein bestehendes Passwort.
Die App braucht weder Modellschlüssel noch Daten aus `var/`.

## Prototyp III – Freies Spiel in Kolmsfurt

Nach Installation der Abhängigkeiten im Projektordner starten.

```powershell
$env:FANTASY_VERSION = "3"
$env:FANTASY_LLM = "mock"
.\.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8015
```

[Kolmsfurt öffnen](http://127.0.0.1:8015). Tippe eine Handlung pro Zug.
Die Vorschläge füllen nur das Eingabefeld. Mit „Handeln“ schickst du es ab.
Ein Gespräch läuft weiter, bis du etwas anderes tust. Bei einem Wechsel des
Gesprächspartners nenne den Namen. Probier zum Beispiel diese Folge aus.

1. Ich frage Torwen, was er schnitzt.
2. Ich gehe ins Schilfland.
3. Ich suche einen Schilfweg.
4. Ich gehe in die Schenke.
5. Ich zeige Hesch den Weg.
6. Ich warte 4 Tage.
7. Ich gehe zur Furt.

Zum Vergleich kannst du in einem neuen Durchlauf Mira beim Abräumen helfen
oder einfach warten. „Neu beginnen“ ersetzt den aktuellen Spielstand.
Standard ist `var/story-v3.json`. Verwende für jede Version und jeden parallelen
Server eine eigene Datei. III erwartet den Beispielkanon abende_kolmsfurt.json.

Offline stammen die Reaktionen aus dem Szenario. Die lokale Erkennung kennt
nur einen Teil möglicher Handlungen. Für zusätzliche generierte Dialogantworten mit
vorhandener .env und installiertem python-dotenv separat starten.

```powershell
$env:FANTASY_VERSION = "3"
$env:FANTASY_STATE = "var/story-v3-online.json"
$env:FANTASY_LLM = "claude"
.\.venv\Scripts\python.exe -m uvicorn server.app:app --env-file .env --host 127.0.0.1 --port 8016
```

Der [Online-Modus](http://127.0.0.1:8016) benötigt ANTHROPIC_API_KEY und ein
verfügbares FANTASY_MODEL. Eingaben und jüngste gemeinsame Gesprächszüge
gehen an den Anbieter. Es können API-Kosten entstehen. Private Angaben vermeiden.
Details und Grenzen stehen in [ADR 0004](docs/adr/0004-freie-handlungen.md).

## Prototyp II – Lesebuch

Nach Installation der Abhängigkeiten unter Windows im Projektverzeichnis starten.

```powershell
$env:FANTASY_VERSION = "2"
$env:FANTASY_LLM = "mock"
.\.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8012
```

[Lesebuch öffnen](http://127.0.0.1:8012). Die Offline-Demo verwendet handgeschriebene Texte.
Für generierte Prosa FANTASY_LLM auf claude setzen und den Schlüssel über die Umgebung bereitstellen.
Dabei gehen auch die jüngsten Erzählpassagen an den Anbieter. Die Datei .env wird nur bei
expliziter Einbindung geladen. Ohne FANTASY_VERSION startet der erste Prototyp.
Standardspielstand für II ist var/story-v2.json. Bei FANTASY_STATE eigene Pfade pro Version angeben.

Zum Ausprobieren erst zuhören, dann zum Tresen gehen, trinken und Mira einladen.
Jeweils 30 Tage pausieren und bis zur nächsten Begegnung weitererzählen. Am Zoll anhalten
und weitergehen. Beim Wiedersehen auf Miras Frage antworten. Zum Vergleich in einem neuen
Durchlauf nach dem Zuhören leise aufbrechen. Neu beginnen überschreibt den aktuellen Spielstand.
Details stehen in [ADR 0003](docs/adr/0003-erzaehlverlauf.md).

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
export FANTASY_MODEL=claude-haiku-5-5   # optional, Standard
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
