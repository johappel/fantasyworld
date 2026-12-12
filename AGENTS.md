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
Verbindlich ist das Schema `canon/schema/kanon.schema.json`; erklärt wird es in `docs/weltmodell.md`. Acht Bausteine:

1. **Wesen** (`wesen`): alles, was existiert (Figuren, Tiere, Monster, Mächte, Orte, Gegenstände, Gruppen). Orte sind Wesen und zugleich der Raum für Ereignisse.
2. **Beziehungen** (`beziehungen`): gerichtete Verbindungen mit Vertrauensachsen, Gedächtnis, Schicht, Schuld.
3. **Sicht** (`sichten`): Wahrheit (Träger `kanon`), Glaube, Lüge, Gerücht, Ruf; jede Sicht hat einen Träger.
4. **Antriebe** (`antriebe`): Ziele, Werte, Gefühle, Missionen, Pläne; sie wandeln sich mit Ursache.
5. **Vermögen** (`vermoegen`): Fähigkeiten aller Träger mit Wirkung, Voraussetzung, Preis, Herkunft, Stufe.
6. **Ereignisse** (`ereignisse`, `karten`): alles Geschehene mit Ursachen, Ort, Zeit, Wirkung; Karten sind Ereignisse, die der Erzähler zieht (auch Wegmarken).
7. **Zeit und Kräfte** (`weltuhr`, `zeit_kraefte`): Weltuhr, Zeitgeschehen, Fraktionen, Pegel und Zug/Gegenzug der Mächte.
8. **Fäden** (`faeden`): Episode, Staffel, ewiger Bogen mit Thema, Spannungskurve, Versprechen.

## Repo-Struktur
```
docs/            Idee, Beispielsitzung, Weltmodell, Entscheidungen (ADR)
canon/schema/    Schema des Kanons (JSON Schema, verbindlich)
canon/examples/  Beispielkanons (kolmsfurt.json, abende_kolmsfurt.json = Testszenario)
engine/          Kanon-Logik: Speicher, Weltuhr, Karten, Weitergabe, Plausibilität, Spielablauf (kein Netz)
narrator/        Prompts (prompts/), Kanon-Auszug, Erzähler, Anbindung des Sprachmodells (Claude, Mock)
server/          FastAPI: JSON-API und Auslieferung von web/
web/             Oberfläche in HTML, CSS, JavaScript (kein Build-Schritt)
patterns/        Erzählmuster, Stile, Wesen-Vorlagen (Repertoire, noch leer)
tests/           pytest (Engine, Erzähler, goldenes Szenario, API) und Beispielprüfung
```
Technik und Gründe: `docs/adr/0002-prototyp-architektur.md`. Start und Tests: `README.md`.
Passe die Struktur nur per Entscheidungseintrag (ADR) in `docs/adr/` an.

## Arbeitsweise
- Sprache: Docs und Kommentare **Deutsch**, Code-Bezeichner Englisch.
- Eine Änderung = ein Thema. Kleine Branches `feat/…`, `fix/…`, `docs/…`.
- Pull Requests mit kurzer Beschreibung: Was, Warum, welche Anforderung (A-Nummer) betroffen.
- Vor jedem PR: `pip install -r requirements-dev.txt`, dann `python3 -m pytest -q tests` und `python3 -I tests/validate_examples.py` (Beispielkanons gegen Schema und Invarianten). Tests laufen ohne Netz und Schlüssel (Mock-Erzähler).
- Keine Schlüssel im Repo: `ANTHROPIC_API_KEY` nur aus der Umgebung. Spielstände (`var/`) werden nicht eingecheckt.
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
- Prompts liegen versioniert in `narrator/prompts/` (`erzaehler_v1.md`); keine Prompts im Code verstreuen. Eine inhaltliche Änderung des Prompts bekommt eine neue Version.
- Das Modell schlägt nur vor (Erinnerung, Glaube/Gerücht); Wahrheit, Geheimnisse und Unumkehrbares setzt nur der Kanon (`engine/plausibilitaet.py`). Geschlossene Schichten einer Beziehung erscheinen nicht im Auszug (`narrator/kontext.py`).

## Prioritäten (Prototyp)
- **Muss:** Wesen, Beziehungen mit Gedächtnis, Sicht (Wahrheit/Glaube), Ereignisse mit Ursachen, Orte mit Detailgrad, eine Episode mit Wegmarken.
- **Soll:** Antriebe/Missionen, Vermögen, Weltuhr, Spannungskurve.
- **Später:** Staffelbogen, Mächte mit Zug/Gegenzug, Zeitgeschehen, Mehrspieler, Medien.

## Offene Fragen
Siehe Abschnitt „Offene Punkte" in `docs/weltmodell.md`. Neue Fragen als Issue mit Label `frage`.

## Für Agents
- Lies zuerst diese Datei, dann `docs/weltmodell.md`.
- Ändere keine Dateien außerhalb deines Auftrags; keine neuen Abhängigkeiten ohne Begründung im PR.
- Erfinde keine Kanon-Fakten in Docs; beziehe dich auf die Beispielsitzung oder lege ein Issue an.
- Bei Unsicherheit: Frage im Issue oder PR, nicht raten.
