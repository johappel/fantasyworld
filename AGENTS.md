# AGENTS.md: Endlose Geschichtenwelt (fantasyworld)

Diese Datei ist der Einstieg für alle Menschen und Agents, die an diesem Repo arbeiten. Sie ist kurz gehalten; Details stehen in `docs/`.

## Worum es geht
Eine endlose, interaktive Geschichtenwelt: Der Protagonist (Spieler) erlebt Geschichten in einer Welt, die erst beim Hinsehen entsteht und dann bleibt. Kern ist **Beziehung**, nicht Bauen. Ein Sprachmodell erzählt, aber **was gilt, steht im Kanon** (festes Weltmodell). Quellen: `docs/idee.md` (Ideenskizze), `docs/beispielsitzung.md` (durchgespielte Sitzung).

## Leitprinzipien (Manifest, nicht Regelwerk)
1. Alles ist ein **Wesen** oder ein **Ereignis**; jede Änderung ist ein Ereignis mit Ursache.
2. **Wahrheit und Glaube** sind getrennt; jede Sicht hat einen Träger.
3. Ereignisse brauchen Antrieb, Mittel und Gelegenheit.
4. Neues entsteht beim Hinsehen und bleibt (lazy, dann fest).
5. Das Sprachmodell erzählt und schlägt vor; **der Kanon entscheidet**.
6. Wenige harte Prüfungen (Kanon, Sicherheit), sonst Haltung statt Regeln.

## Weltmodell (Bausteine)
Wesen (inkl. Orte) · Beziehungen · Sicht · Antriebe · Vermögen · Ereignisse · Zeit und Kräfte · Fäden (Episode, Staffel, ewiger Bogen). Zuordnung der Anforderungen: `docs/beispielsitzung.md` (Kapitel „Das Weltmodell").

## Repo-Struktur (Vorschlag)
```
docs/            Idee, Beispielsitzung (inkl. Weltmodell), Entscheidungen (ADR)
canon/schema/    Schema des Kanons (JSON Schema oder TypeScript-Typen)
canon/examples/  Beispielkanon (Kolmsfurt aus der Beispielsitzung)
engine/          Kanon-Logik: Ereignisse, Prüfungen, Weltuhr, Karten
narrator/        Prompts und Schnittstelle zum Sprachmodell
patterns/        Erzählmuster, Stile, Wesen-Vorlagen (Repertoire)
tests/           Invarianten, Replay-Tests, goldene Szenarien
```
Passe die Struktur nur per Entscheidungseintrag (ADR) in `docs/adr/` an.

## Arbeitsweise
- Sprache: Docs und Kommentare **Deutsch**, Code-Bezeichner Englisch.
- Eine Änderung = ein Thema. Kleine Branches `feat/…`, `fix/…`, `docs/…`.
- Pull Requests mit kurzer Beschreibung: Was, Warum, welche Anforderung (A-Nummer) betroffen.
- Vor jedem PR laufen die Tests (`tests/`), insbesondere Invarianten.
- Änderungen am Schema des Kanons brauchen einen ADR und eine Migration.

## Invarianten (nie verletzen)
- Jedes Ereignis hat Ursache(n), Ort und Zeit.
- Keine Figur weiß, was sie nicht erlebt oder gehört hat.
- Die Weltuhr läuft nie rückwärts.
- Festgelegte Wahrheit wird nur durch benannte Ereignisse geändert.
- Unumkehrbare Entscheidungen (Tod, Verrat) fallen nie automatisch.

## Umgang mit dem Sprachmodell
- Das Modell bekommt pro Szene nur: nächste Karte, Pflichtpunkte, relevante Profile und Sicht der Beteiligten.
- Ausgaben werden gegen den Kanon geprüft; Verstöße werden korrigiert oder verworfen.
- Prompts liegen versioniert in `narrator/`; keine Prompts im Code verstreuen.

## Prioritäten (Prototyp)
- **Muss:** Wesen, Beziehungen mit Gedächtnis, Sicht (Wahrheit/Glaube), Ereignisse mit Ursachen, Orte mit Detailgrad, eine Episode mit Wegmarken.
- **Soll:** Antriebe/Missionen, Vermögen, Weltuhr, Spannungskurve.
- **Später:** Staffelbogen, Mächte mit Zug/Gegenzug, Zeitgeschehen, Mehrspieler, Medien.

## Offene Fragen
Siehe Abschnitt „Offene Punkte" im Kapitel „Das Weltmodell" in `docs/beispielsitzung.md`. Neue Fragen als Issue mit Label `frage`.

## Für Agents
- Lies zuerst diese Datei, dann `docs/beispielsitzung.md` (Kapitel „Das Weltmodell").
- Ändere keine Dateien außerhalb deines Auftrags; keine neuen Abhängigkeiten ohne Begründung im PR.
- Erfinde keine Kanon-Fakten in Docs; beziehe dich auf die Beispielsitzung oder lege ein Issue an.
- Bei Unsicherheit: Frage im Issue oder PR, nicht raten.
