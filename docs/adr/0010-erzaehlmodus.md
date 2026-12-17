# ADR 0010 · Erzählmodus mit externem Modell und ohne Rückfragen

17. Dezember 2026 · Freigegeben vom Projektverantwortlichen

## Anlass

Im freien Spiel aus [ADR 0009](0009-freies-spiel.md) stand nur ein Eingabefeld
da, und fast jede Eingabe endete in einer Rückfrage. Das nimmt der Geschichte
die Spannung.

## Entscheidung

Alle neuen Spielstände werden im Erzählmodus gespielt, mit Jona, Hannah oder eigener Figur: Erzähltext, drei
vom Modell erzeugte Vorschläge, „Erzähl weiter“ und eine freie Eingabe. Es
gibt weder Rückfragen noch Bestätigungsdialoge. Ein Modell über OpenRouter
deutet die Eingabe und erzählt. Vorgabe ist `deepseek/deepseek-v4.1-flash-1214`.

Was gilt, entscheidet weiter der Server (`server/story.py`): Uhr, Ort,
Anwesenheit, Wegzeiten, Besitz und die Ereignisfolge von Prolog und Episode 1.
Die Ereignisse liegen als Daten in `server/data/jona-e1.v1.json`. Tragende
Sätze fügt der Server wörtlich ein. Die dort als vorläufig markierten
Annahmen sind kein Kanon.

Nur Jona hat einen Bogen. Hannah und eigene Figuren spielen offen
(`server/data/offen.v1.json`): aus Eröffnungsszene, Charakterangaben und
Verlauf. Die Daten enthalten nur, was diese Einstiege schon vorher freigegeben
hatten, nie Jonas Sicht oder Hintergründe. „Erzähl weiter“ lässt dort am selben
Ort etwas geschehen und bewegt oder bindet die Spielfigur nicht. Ort, Zeit,
Anwesenheit und eine gemeinsame Ortsveränderung mit Emil führt auch hier der
Server.

Freie Eingaben brauchen zwei Aufrufe (Deutung, Erzählung), „Erzähl weiter“
einen. Ein unbrauchbares Ergebnis wird einmal neu angefragt. Scheitert auch
das, entsteht kein Journaleintrag und es vergeht keine Spielzeit.

## Was an das externe Modell geht

- die Eingabe der spielenden Person,
- aus dem Charakterbogen: Erzählprofil, Romantik und, soweit ausgefüllt,
  Grenzen, Anrede, Eigenschaften, Fähigkeiten, Beziehungen und Vorgeschichte,
- das Ausgangswissen des Einstiegs, Ort, Uhrzeit, Anwesende, Besitz,
- in offenen Einstiegen zusätzlich Eröffnungsszene, Name, Alter und Beruf der
  Figur und die freigegebenen Angaben zu Anwesenden und Kontakten,
- bisher Wahrgenommenes, das jetzt Geschehende und die letzten fünf Züge,
- die jetzt spielbaren Handlungen in neutraler Beschreibung.

Hintergründe, Alternativen und spätere Episoden stehen nicht in den Daten und
werden nie gesendet. Die Anfragen verlangen `data_collection: deny`. Für das
Vorgabemodell ist der Anbieter fest (`deepinfra/fp8`, ohne Ausweichen). Der
Schlüssel kommt nur aus `OPENROUTER_API_KEY` und erreicht weder Browser noch
Ablage.

## Abgrenzung

Bestehende Spielstände bleiben beim lokalen Modell nach ADR 0009. Die Tabelle
`story_runs` kennzeichnet neue Erzählstände. Jeder Zug ist genau ein Journalschritt und kann später als
Verzweigungspunkt dienen. Das Kanonschema bleibt unverändert.

## Bekannte Grenzen

- Das Modell kann trotz Vorgaben Kleinigkeiten erfinden oder die Spielfigur
  mehr tun lassen als verlangt.
- Offene Einstiege haben weder Ende noch Spannungsbogen. Orte außerhalb der
  Ortsliste, etwa eine Polizeistation, lassen sich nicht betreten.
- „Erzähl weiter“ führt Jona bei Bedarf an den Ort des nächsten Ereignisses.
- Ein bestätigter Zug lässt sich noch nicht zurücknehmen oder umdeuten.
