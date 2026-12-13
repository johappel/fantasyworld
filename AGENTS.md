# AGENTS.md: Endlose Geschichtenwelt (fantasyworld)

**Projektphase: Architekturklärung.** Die Prototypen I–III sind Vergleichsmaterial.
Bis zum ausdrücklichen Auftrag des Projektverantwortlichen keinen weiteren Prototyp bauen
und keine einzelnen Spielreaktionen nachprogrammieren. Auch ein positiver Architekturreview
ist keine Baufreigabe. Bereits laufende Spielstände bleiben unberührt.

Lies zuerst diese Datei, dann [Weltmodell](docs/weltmodell.md) und
[Architekturentwurf und Arbeitsplan](docs/architektur.md). Dort stehen die offenen
Entscheidungen, Aufgaben und Nachweise für den nächsten Auftrag. Frühere ADRs und
Prototyp-Stufen beschreiben den bisherigen Stand.

## Worum es geht
Eine endlose, interaktive Geschichtenwelt: Der Protagonist (Spieler) erlebt Geschichten in einer Welt, die erst beim Hinsehen entsteht und dann bleibt. Kern ist **Beziehung**, nicht Bauen. Ein Sprachmodell erzählt, aber **was gilt, steht im Kanon** (festes Weltmodell). Quellen: `docs/idee.md` (Ideenskizze), `docs/beispielsitzung.md` (durchgespielte Sitzung).

## Zielarchitektur

- Der **Seed** umfasst Ausgangswelt, Referenzverlauf ohne Eingriff, verknüpfte Ereignisse,
  alternative Entwicklungen und langfristige Abhängigkeiten. Bereite die laufende Staffel
  und ihre Episoden vor. Die nächste Staffel baut auf der tatsächlich erlebten Welt auf.
- Ereignisse auf allen Bögen, Jahreszeiten und Beziehungen treiben die Welt an. Betroffene
  Wesen handeln aus eigenem Wissen, Antrieb, Vermögen und Gelegenheit. Auch beim Zuhören
  und bei Abwesenheit schreitet die Geschichte nach den Regeln der Spielzeit fort.
- Lege je Konflikt fest, was bestehen bleibt und was verhindert, verändert oder ersetzt
  werden kann. Zusammenlaufende Zweige behalten ihre Folgen. Keine künstliche Ersatzfigur,
  die den Erfolg des Spielers entwertet.
- Der **Kanon** hält fest, was tatsächlich gilt. Halte den versionierten Plan getrennt
  von Chronik und individuellen Abweichungen (DIFF). Eine mögliche Zukunft ist kein Fakt.
- Der Spieler bestimmt seine Absicht frei. Die Regie wählt wahrnehmbare Folgen aus.
  Figuren und Beziehungen dürfen die Handlung über Episodengrenzen hinweg verändern.
  Weder Stichwortlisten noch feste Antwortmenüs definieren den Handlungsraum.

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
6. **Ereignisse** (`ereignisse`, `karten`): Geschehenes mit Ursachen, Ort, Zeit, Wirkung. Vorbereitete Karten und Wegmarken sind zunächst Möglichkeiten.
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
- Trenne Planung, Absichtsdeutung, Figurenreaktion und Erzählung. Gib jeder Rolle nur den nötigen Kontext. Der Erzähler erhält die aktuelle Situation, wahrnehmbare Folgen, jüngsten relevanten Verlauf und freigegebene Sichten. Keine unveröffentlichten Alternativen oder fremdes Wissen.
- Ausgaben werden gegen den Kanon geprüft; Verstöße werden korrigiert oder verworfen.
- Prompts liegen versioniert in `narrator/prompts/` (`erzaehler_v1.md`); keine Prompts im Code verstreuen. Eine inhaltliche Änderung des Prompts bekommt eine neue Version.
- Im Bestand gelten die Grenzen von `engine/plausibilitaet.py` und `narrator/kontext.py`. Geschlossene Schichten bleiben verborgen. Im Zielbild darf das Modell zusätzlich Änderungen an Zielen, Plänen und Beziehungen vorschlagen. Erst eine geprüfte Übernahme als Ereignis ändert den Kanon. Erzähltext allein hat keine Schreibrechte.

## Orchestrierung der Projektarbeit

- Der Orchestrator im Hauptthread trägt für jedes Paket die Gesamtverantwortung.
  Bevorzugtes Modell ist ASTRA (`gpt-6.3-astra`). Der Orchestrator entwirft die
  Architektur, formuliert Aufträge, koordiniert Abhängigkeiten, prüft Ergebnisse
  und legt dem Projektverantwortlichen Entscheidungen zur Freigabe vor.
- Der Orchestrator programmiert nicht selbst. Er delegiert nach entsprechender
  Freigabe sämtliche Programmierarbeiten, auch kleine Korrekturen, Testcode,
  Skripte und die Auflösung von Konflikten im Code. Er darf Code lesen,
  bestehende Prüfungen ausführen und Nachbesserungen beauftragen.
- Bei mehrteiligen Architekturaufträgen delegiere unabhängige, klar begrenzte Pakete
  nach dem Arbeitsplan an kleinere Modelle, sofern verfügbar. Nutze bevorzugt
  `gpt-6.2-sol` für fachliche Teilentwürfe und `gpt-6-luna` für Abgleiche und Prüffälle.
  Delegierte Agenten führen nur ihr Paket aus und delegieren nicht weiter.
- Prüfe die verfügbare Modellwahl. Diese Datei schaltet kein Modell um. Falls die
  Umgebung keine passende Delegation unterstützt, kann der Orchestrator rein
  konzeptionelle Arbeiten selbst übernehmen. Für Programmierarbeiten liefert er
  dann einen eigenständig verständlichen Prompt zur Weitergabe durch den
  Projektverantwortlichen. Diese manuelle Übergabe ist auch auf Wunsch möglich.
  Bis zur Rückgabe und Prüfung bleibt der Auftrag offen. Keine Modellnamen vortäuschen.
- Der Hauptthread vergibt pro Datei genau eine Schreibzuständigkeit. Standard für
  Teilaufträge ist eine Rückgabe im Thread. Nur der Hauptthread integriert gemeinsame
  Dokumente und hält Entscheidungen samt offenen Einwänden fest.
- Diese Rollen gelten für die Entwicklung. Die Modellwahl des Spiels ist eine eigene Entscheidung.

## Offene Fragen
Siehe Abschnitt „Offene Punkte" in `docs/weltmodell.md`. Neue Fragen als Issue mit Label `frage`.

## Für Agents
- Ändere keine Dateien außerhalb deines Auftrags; keine neuen Abhängigkeiten ohne Begründung im PR.
- Erfinde keine Kanon-Fakten in Docs. Kennzeichne hypothetische Prüfszenarien ausdrücklich und halte sie von verbindlichen Beispieldaten getrennt.
- Bei Unsicherheit: Frage im Issue oder PR, nicht raten.
