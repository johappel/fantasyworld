# Endlose Geschichtenwelt (fantasyworld)

In „Die vergessenen Wege“ beginnt die Geschichte an einem Dienstagmorgen
in der Krämergasse. Nach dem Prolog schreibst du selbst, was deine Figur tut oder sagt.
Die [Spielarchitektur](docs/spielarchitektur.md) beschreibt den weiteren Ausbau.

Einstieg für Menschen und Agents: [AGENTS.md](AGENTS.md). Weltmodell: [docs/weltmodell.md](docs/weltmodell.md).

## Lokale Bibliothek · erster App-Prototyp

Für die [lokale Bibliothek](docs/spielarchitektur.md#8--bauentscheidung-und-abnahme) im
Projektordner mit eingerichteter Python-Umgebung starten.

```powershell
.\.venv\Scripts\python.exe -m uvicorn server.prototype:app --host 127.0.0.1 --port 8016
```

[Bibliothek öffnen](http://127.0.0.1:8016). Wähle das Werk über die
Buchhandlung, übernimm Jona oder Hannah oder entwirf eine eigene Figur.
Prüfe den Bogen und bestätige den Start. Kehre zum Regal zurück und starte
dasselbe Werk mit einer anderen Figur. Starte den Server neu und öffne
die Geschichten im Regal. Jede behält ihren Titel, ihre Figur und ihren Prolog.

Alle Browser am selben lokalen
Server teilen sich das Regal. Verwende erfundene Angaben. Ab „Geschichte beginnen“
speichert die App Bogen, Spielzüge und offene Rückfragen dauerhaft und unverschlüsselt in
`var/library-v1.sqlite3`. Für eine Sicherung den Server beenden und die Datei
kopieren. Frühere Varianten aus dem Arbeitsspeicher lassen sich nach einem
Neustart nicht zurückholen. Autoren- und Developeransicht zeigen
separate Beispiele. Beide Bereiche sind derzeit ohne Code offen. Die
Autorenansicht kann Geheimnisse der Geschichte verraten. Um sie zu sperren,
setze vor dem Start in derselben PowerShell-Sitzung `$env:FANTASY_PREVIEW_CODE`
auf einen selbst gewählten Testcode aus ASCII-Zeichen und gib ihn in der
jeweiligen Ansicht ein. Verwende dafür kein bestehendes Passwort.
Die App startet auch ohne Modellschlüssel. Alte Spielstände bleiben unberührt.

### Spielen: Erzählmodus

Jede neu begonnene Geschichte zeigt Erzähltext, drei Vorschläge,
„Erzähl weiter“ und ein freies Eingabefeld (bis 2.000 Zeichen). Rückfragen gibt
es dort nicht. Mit Jona werden Prolog und Episode 1 gespielt, Hannah und eigene
Figuren erzählen offen aus ihrer Startsituation. Früher begonnene Geschichten
behalten die alte Ansicht. Zum Erzählen braucht die App einen
Schlüssel von OpenRouter in der Umgebungsvariable `OPENROUTER_API_KEY`.
**Die App liest keine `.env`-Datei.** Steht der Schlüssel dort, lade ihn vor
dem Start in dieselbe PowerShell-Sitzung:

```powershell
$env:OPENROUTER_API_KEY = (Select-String -Path .env -Pattern '^OPENROUTER_API_KEY=(.*)$').Matches[0].Groups[1].Value.Trim().Trim('"')
.\.venv\Scripts\python.exe -m uvicorn server.prototype:app --host 127.0.0.1 --port 8016
```

| Variable | Bedeutung |
| --- | --- |
| `FANTASY_STORY_MODEL` | Modell, Vorgabe `deepseek/deepseek-v4.1-flash-1214`, erprobt auch `anthropic/claude-haiku-5.5` |
| `FANTASY_STORY_PROVIDER` | fester Anbieter. Ohne Angabe beim Vorgabemodell `deepinfra/fp8`, sonst freie Wahl durch OpenRouter |

Eingaben, jüngster Verlauf und Angaben aus dem Charakterbogen gehen an
OpenRouter. Was genau gesendet wird, steht in [ADR 0010](docs/adr/0010-erzaehlmodus.md).

### Ältere Spielstände

Für diese Spielzüge muss Ollama auf diesem Rechner unter `127.0.0.1:11434`
laufen. Prüfe mit `ollama list`, ob `granite4.2:8b` in der geprüften Fassung
mit der Kurzkennung `f586c02fdecd` installiert ist. Beim ersten Zug muss
Ollama das Modell gegebenenfalls in den Speicher laden. Das Regal und die
gespeicherte Geschichte lassen sich auch bei ausgeschaltetem Modell lesen.

Öffne eine Geschichte und schreibe unter „Was tust oder sagst du?“ deinen
Zug. Wenn du Rede und Gedanken verbindest, setze die gesprochenen Worte in
Anführungszeichen. Gib bei einem Zeitsprung eine Dauer an. Lies vor einer
Bestätigung nach, welche Zeit oder Bekanntschaft der Server verstanden hat.
Bei einer Rückfrage kannst du den Zug ergänzen. Lesen verbraucht keine Spielzeit.

Der spielbare Ausschnitt beginnt bei den drei Prologen. Ereignisse der
Chatprobe werden im freien Spiel nicht vorausgesetzt. Spielzüge können
missverstanden werden. Verwende erfundene Angaben auch für Kontakte und
Dialoge. Die [Entscheidung zu Stufe C](docs/adr/0009-freies-spiel.md)
beschreibt die Aufgabenteilung zwischen Modell und Spielsteuerung.

### Einen Testzweig öffnen

1. Öffne die Autorenansicht. Die Chatprobe J1 hat eine
   eigene Vorgeschichte. Sie übernimmt keine Figur aus deinem Regal.
2. Wähle Episode 1, Jona und den Schnitt unmittelbar vor C6c um 7:21 Uhr.
   Hannah hat ihre Frage gestellt. Elisabeth hat noch nicht um das Telefon gebeten.
3. Bestätige den nächsten Schritt. Die Bitte erscheint in Jonas Rückblick.
   Wiederhole den Rückblick oder lade den Zweig nach einem Serverneustart.
   Die Bitte bleibt einmalig und die Uhr steht weiter bei 7:21 Uhr.
4. Starte erneut am Ausgangsschnitt. Die neue Kopie beginnt vor der Bitte.
   Der erste Zweig bleibt erhalten. In Hannahs Perspektive ist der Empfang
   der leisen Bitte unbelegt. Verwerfe nur Zweige, die du nicht mehr brauchst.

Die späteren Episoden zeigen, welche Vorgeschichte noch fehlt. Der Test
endet vor der freien Antwort. Details stehen in [ADR 0008](docs/adr/0008-journal-und-testzweige.md).

## Orientierung

- [Spielarchitektur und Bauabschnitte](docs/spielarchitektur.md)
- [Spielstart](docs/spielstart.md) und [Developeransicht](docs/developeransicht.md)
- [Die vergessenen Wege](docs/jona-autorenplan.md) mit Spoilern
- [Prüfplan für Speicherung und Modellbetrieb](docs/pruefplan.md)
- [Entscheidung zur Projektstruktur](docs/adr/0006-lokale-bibliothek.md)

## Einrichtung und Tests unter Windows

Im Projektordner einmalig die Umgebung anlegen und die Pakete installieren.
Die beiden Prüfungen laufen anschließend offline.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -I tests/validate_examples.py
```
