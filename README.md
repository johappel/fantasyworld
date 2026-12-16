# Endlose Geschichtenwelt (fantasyworld)

In „Die vergessenen Wege“ beginnt die Geschichte an einem Dienstagmorgen
in der Krämergasse. Die lokale App führt von der Figurenwahl bis zum Prolog.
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

Die Spieleransicht endet beim simulierten Prolog. Alle Browser am selben lokalen
Server teilen sich das Regal. Verwende erfundene Angaben. Ab „Geschichte beginnen“
speichert die App die bestätigten Angaben dauerhaft und unverschlüsselt in
`var/library-v1.sqlite3`. Für eine Sicherung den Server beenden und die Datei
kopieren. Frühere Varianten aus dem Arbeitsspeicher lassen sich nach einem
Neustart nicht zurückholen. Autoren- und Developeransicht zeigen
separate Beispiele. Um sie freizuschalten, setze vor dem Start in derselben
PowerShell-Sitzung `$env:FANTASY_PREVIEW_CODE` auf einen selbst gewählten
Testcode aus ASCII-Zeichen und gib ihn in der jeweiligen Ansicht ein. Ohne Konfiguration
bleiben beide Bereiche gesperrt. Verwende dafür kein bestehendes Passwort.
Die App braucht keinen Modellschlüssel. Alte Spielstände bleiben unberührt.

### Einen Testzweig öffnen

1. Öffne mit dem Testcode die Autorenansicht. Die Chatprobe J1 hat eine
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
