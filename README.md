# Endlose Geschichtenwelt (fantasyworld)

In „Die vergessenen Wege“ beginnt die Geschichte an einem Dienstagmorgen
in der Krämergasse. Die lokale App führt von der Figurenwahl bis zum Prolog.
Die [Spielarchitektur](docs/spielarchitektur.md) beschreibt den weiteren Ausbau.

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
Testcode aus ASCII-Zeichen und gib ihn in der jeweiligen Ansicht ein. Ohne Konfiguration
bleiben beide Bereiche gesperrt. Verwende dafür kein bestehendes Passwort.
Die App braucht weder Modellschlüssel noch Daten aus `var/`.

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
