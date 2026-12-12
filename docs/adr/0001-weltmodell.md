# ADR 0001: Weltmodell statt Regelkatalog

Status: angenommen (PR 2)

## Kontext
Die Beispielsitzung ergab über 100 Anforderungen (A1 bis A103 und weitere). Als Regelkatalog sind sie starr und schwer zu pflegen.

## Entscheidung
Der Kanon folgt einem Weltmodell aus acht Bausteinen: Wesen (inkl. Orte), Beziehungen, Sicht, Antriebe, Vermögen, Ereignisse, Zeit und Kräfte, Fäden. Alles ist ein Wesen oder ein Ereignis; jede Änderung ist ein Ereignis mit Ursache. Statt vieler Regeln gilt ein Manifest (siehe AGENTS.md) plus wenige harte Invarianten.

## Folgen
- Das Schema in `canon/schema/` beginnt mit Wesen, Beziehung, Sicht und Ereignis.
- Anforderungen werden den Bausteinen zugeordnet (Kapitel „Das Weltmodell" in `docs/beispielsitzung.md`).
- Spätere Bausteine (Mächte, Staffel, Mehrspieler) kommen ohne Schemabruch hinzu.

## Umsetzung
- `canon/schema/kanon.schema.json` (Entwurf 0.2) bildet alle acht Bausteine ab und ist die verbindliche Fassung.
- `docs/weltmodell.md` erklärt Prinzipien, Zuordnung der Anforderungen und offene Punkte.
- `canon/examples/kolmsfurt.json` ist ein Beispielkanon aus der Beispielsitzung; `tests/validate_examples.py` prüft ihn gegen Schema und einfache Invarianten (Ursache und Ort je Ereignis, gültige Verweise).
