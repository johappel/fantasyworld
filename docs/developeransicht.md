# Developeransicht · Was ist in diesem Spielzug passiert?

Planungsstand 16. Dezember 2026 für die [App](spielarchitektur.md).
Ziel ist eine durchgängige Antwort auf drei Fragen. Was hat die App getan?
Welche Daten haben sich aus welchem Grund geändert? Wo lohnen sich
Optimierungen bei Kontext, Wiederholungen, Laufzeit oder Kosten?

## Vom Lesetext zum technischen Befund

Im freigeschalteten Entwicklungsbetrieb kann die Projektleitung neben der
Spieleransicht einen Diagnosebereich öffnen oder ihn in ein eigenes Fenster
lösen. Eine markierte Passage wählt den zugehörigen Spielzug. Umgekehrt
führt ein Ereignis zu den zugehörigen Passagen, falls es sichtbare gab.
Auch unsichtbare Entwicklungen und Versuche ohne Ausgabe bleiben auffindbar.
Bei schmaler Anzeige wechseln die Ansichten mit gleicher Auswahl.

Oben stehen Werkfassung, Instanz oder Testzweig, Perspektive, Episode,
Spielzeit, Stand und Laufkennung. „Live folgen“ zeigt laufende Schritte.
„Stand festhalten“ fixiert die Anzeige für eine Untersuchung. Das ist
keine Spielpause. Ein historischer Schnitt ändert die Weltuhr nicht.

| Bereich | Was sichtbar ist | Nächster Schritt |
| --- | --- | --- |
| Überblick | Letzter bestätigter Stand, laufende Aufträge, Warnungen, Dauer, Token und Kosten für Zug und Sitzung | Auf eine Kennzahl klicken und die enthaltenen Vorgänge sehen |
| Datenmodell | Schema und Version, lesbare Felder und technisches JSON, stabile IDs und Querverweise | Objekt öffnen, Herkunft prüfen, vorher und nachher vergleichen |
| Ablauf und Logs | Zeitlich geordnete Schritte mit parallelen Vorgängen, Rolle, Dauer, Ergebnis und Prüfgrund | Fehlgeschlagenen Versuch, Folgeschritte oder betroffene Daten öffnen |
| Modellaufrufe | Anbieter oder lokaler Dienst, Modellfassung, Rolle, Promptversion, Kontextbestandteile, Antwortstatus, Verbrauch, Preisbasis | Wiederholungen aufklappen und Kontextaufwand vergleichen |
| Kosten und Leistung | Entwicklung über Zeit, größte Kostenanteile, längste Wartezeiten, Fehler und Korrekturen | Nach Rolle, Modell, Version, Testfall, Instanz, Staffel oder Zeitraum filtern |
| Vergleiche | Zwei Läufe desselben Szenarios mit Änderungen an Modell, Prompt oder Kontext | Unterschiede in Qualität, Kanonwirkung, Kosten und Zeit gemeinsam prüfen |

### Datenmodell im Detail

Der Objektbaum gruppiert die acht Bausteine aus dem [Schema](../canon/schema/kanon.schema.json)
mit ihren tatsächlichen Feldern. Bei Ereignissen und Karten unterscheidet
die Ansicht Geschehenes und Möglichkeiten. Ergänzend zeigt sie Werk,
Seed, Geschichtenplan, Planversionen, Chronik, DIFF, offene Gespräche
und Speicherstand als getrennte Quellen. Für jeden Wert sind belegter
Stand, Quelle und Zeitpunkt einsehbar, soweit vorhanden. Fehlende Angaben
bleiben unbekannt. Die Darstellung erfindet keine historischen Werte.

Bei einer Figur führen Verweise zu gerichteten Beziehungen, Antrieben,
Vermögen, Sichten und ausstehenden Vorhaben. „Wer weiß das?“ zeigt pro
Träger Quelle, Empfang und Gültigkeit. Ein direkter Vergleich stellt
Kanon, Figurenwissen und tatsächlich für eine Modellrolle ausgewählte
Fakten nebeneinander. Filter unterscheiden hinzugefügt, geändert, entfernt,
unverändert und nur vorgeschlagen. Jeder bestätigte Unterschied verweist
auf seinen auslösenden Schritt. Ein verworfener Vorschlag bleibt Diagnose.

## Messung vom Auftrag bis zur Ausgabe

Das konfigurierte Ausgabelimit ist keine Verbrauchsmessung. Die
[Modellrollen](modellrollen.md) können Antworten verwerfen und neue
anfordern. Deshalb jeden tatsächlichen Versuch am Modelladapter erfassen,
bevor die fachliche Prüfung die Antwort übernimmt oder verwirft.
Auch lokale Modelle, Vorbereitungen, Reparaturversuche und optionale
Sprachausgabe brauchen eine eindeutige Herkunft.

| Einheit | Erforderliche Angaben |
| --- | --- |
| Lauf | Kennung, Auslöser, Zeitpunkt, Instanz oder Werkauftrag, Testkennzeichen, Versionen von App, Schema und Plan, Vor- und Endstand |
| Schritt | Eigene Kennung, übergeordneter Schritt, Reihenfolge, reale Startzeit und monotone Dauer, Spielzeit vorher und nachher, Komponente, Status, strukturierter Grund, betroffene Objekt- und Ereigniskennungen |
| Prüfung | Regel und Version, geprüfte Quellen, angenommen, angepasst, abgewiesen oder offen, sichtbare Folge und ausgeschlossene Planoptionen |
| Aufrufversuch | Eigene Kennung, logischer Auftrag, Versuchszahl, Anbieterkennung soweit verfügbar, Modell und Einstellungen, Promptfassung, Kontextumfang, Start, Ende, Abbruch, Verbrauch und Preisnachweis |
| Ausgabe | Passage, freigegebene Belege, Zeitpunkt der ersten brauchbaren Darstellung, bestätigter Abschluss, Ersatztext oder Fehler |

Die Laufkennung verbindet Eingabe, Absichtsdeutung, Figurenreaktionen,
Kanonprüfung, Story Guard, Speicherung und Erzählung. Parallele Schritte
behalten ihren gemeinsamen Ursprung. Ein nachgelagerter Auftrag verweist
auf seinen Auslöser. Getrennte Filter für Fehler, Warnungen, Wiederholungen,
verändertes Wissen und teure Aufrufe. Zeitstempel allein reichen für
die Zuordnung nicht. Die Ansicht zeigt die geprüften Gründe und Ergebnisse
der Komponenten, keine verborgenen Gedankengänge eines Modells.

Technische Logs bleiben getrennt vom Spielstand. Ein Diagnoseausfall
markiert Messlücken und darf keine erneute Generierung oder doppelte
Speicherung auslösen. Ein erneutes Öffnen, Filtern oder Exportieren ist
modellfrei. Einen Test erneut ausführen darf nur ein eigener Startauftrag
in einer Testkopie. Dessen tatsächliche Kosten bleiben sichtbar.

## Token und Kosten

1. **Verbrauch.** Eingabe und Ausgabe getrennt ausweisen. Cache-Lesen,
   Cache-Schreiben und andere berechnete Kategorien nach Anbieterdefinition
   erfassen. Bereits enthaltene Teilmengen nicht nochmals addieren. Je
   Messwert Herkunft angeben, etwa Anbieter, lokaler Zähler, Schätzung
   oder unbekannt. Bei fehlendem Verbrauch keine Null unterstellen.
2. **Kontext.** Anteile von Systemvorgaben, Weltzustand, Figurenwissen,
   Verlauf, Eingabe, Ausgabeformat und Korrekturhinweisen ausweisen.
   Eine lokale Schätzung je Abschnitt bleibt von den gemeldeten Gesamtwerten
   getrennt. Damit lässt sich etwa ein wachsender Gesprächsverlauf erkennen,
   ohne ihn dauerhaft im Log zu speichern.
3. **Geld.** Bei belegter Abrechnung den Betrag mit Währung und Quelle
   zeigen. Andernfalls je überschneidungsfreier Kategorie Menge mal Tarif
   geteilt durch Tarifeinheit rechnen. Modell, Preisstand, Gültigkeit und
   Einheit am Aufruf sichern. Neue Preise ändern keine historischen Werte.
   Für Sprache gegebenenfalls Zeichen oder Audiolänge separat führen.
   Gemischte Währungen ohne belegten Wechselkurs getrennt lassen.
4. **Summen.** Jeden tatsächlichen Versuch genau einmal zählen, auch bei
   späterer Ablehnung, Abbruch oder Ersatzantwort. Gleiche Messmeldung
   anhand ihrer Kennung deduplizieren. Einen Timeout ohne Rückmeldung als
   ungeklärt führen. Nachträgliche Anbieterabrechnung ersetzt die Schätzung.
   Unvollständige Summen zeigen bekannte Beträge und Zahl offener Versuche.
5. **Zuordnung.** Werkaufbau, persönliche Initialisierung, Staffelplanung,
   laufendes Spiel, Sprache und Entwicklungstests separat darstellen.
   Einmalige Kosten nur einmal in die Gesamtsumme aufnehmen. Wahlweise
   anteilige Sicht je aktiver Spielstunde über die tatsächlich nutzenden
   Instanzen. Verteilung auf Stunden ist keine weitere Buchung.
6. **Lokal.** Reine lokale Inferenz hat keine API-Gebühr. Token, Modellladezeit,
   Durchsatz, Speicherbedarf und gegebenenfalls Mehrverbrauch gegenüber
   gleich langem Leerlauf in kWh mal Stromtarif separat zeigen. Ohne
   Messung bleiben Energie- und Hardwarekosten offen.

### Rechenprobe mit frei erfundenem Testtarif

| Versuch | Ergebnis | Eingabe | Ausgabe | Berechnet |
| --- | --- | ---: | ---: | ---: |
| 1 | Ausgabe wegen Wissensfehler verworfen | 2 000 | 200 | 0,0030 USD |
| 2 | Korrektur übernommen | 2 100 | 180 | 0,0030 USD |
| Gesamt | Ein bestätigter Zug | 4 100 | 380 | 0,0060 USD |

Annahme je Million Token sind 1 USD für Eingabe und 5 USD für Ausgabe.
Die Korrektur benötigt die Hälfte der Gesamtkosten. Fehlt bei Versuch 1
die Abrechnung samt Verbrauch, bleibt nur der zweite Betrag bekannt.
Dieser Fall ist kein Beleg für eine Einsparung.

## Später gezielt optimieren

Für den ausgewählten Zeitraum nach Gesamtbetrag, Token, Wartezeit und
Korrekturanteil sortieren. Den Korrekturanteil als Kosten aller zusätzlichen
Versuche geteilt durch die bekannten Gesamtkosten ausweisen. Bei unbekannten
Werten als unvollständig markieren, bei Nenner null keinen Anteil berechnen.
Kosten je bestätigtem Zug schließen im Filter auch gescheiterte Anläufe ein.

Die vorläufigen Ziele für den [Modellbetrieb](pruefplan.md) sind 5 Sekunden
bis zur ersten sinnvollen Ausgabe, 15 Sekunden bis Gesprächsabschluss,
45 Sekunden für den Zeitsprung und 1 USD pro Spielstunde. Für die Wartezeit
zählt die verstrichene Zeit ab Absenden. Ein Ladehinweis zählt nicht.
Parallele Laufzeiten nicht addieren. Median, 95. Perzentil, Stichprobengröße,
Ausfälle und Kaltstarts je Szenario ausweisen.

Vorschlag für die Spielstunde ist aktive reale Sitzungszeit einschließlich
Modellwartezeit, ohne explizite Pausen, geschlossene App, Diagnose und Tests.
Die gewählte Definition und die einbezogenen Kosten stehen neben dem Wert.
Sieben Tage übersprungene Weltzeit zählen nicht als 168 Spielstunden.
Ohne Nutzungszeit keine Hochrechnung. Bis zur Festlegung der Kostenbestandteile
keine pauschale Behauptung, das Dollarziel sei erreicht.

Vergleiche starten vom gleichen Teststand mit gleicher Eingabe und
gleichen Erwartungen. Modell, Prompt, Kontextstrategie, Hardware und
Ladezustand dokumentieren. Gespräch, siebentägigen Zeitsprung und
Ereignisbündel getrennt vergleichen. Neben Einsparungen stehen falsche
Wissensweitergabe, ausgelassene Folgen, fehlerhafte Ausgaben und die
Lesebewertung. Eine billigere fehlerhafte Variante besteht die Prüfung nicht.

## Schutz und Aufbewahrung

- Server prüft Entwicklungszugriff unabhängig von der Oberfläche. Derzeit
  ist der lokale Zugang ohne `FANTASY_PREVIEW_CODE` offen; ein gesetzter
  Code wird verlangt. Reguläre Antworten enthalten keine verdeckten
  Planfelder, Diagnoseobjekte oder fremdes Figurenwissen. Bei Rückkehr in
  die Spielansicht keine Diagnosedaten in deren Verlauf oder Modellkontext.
- Keine Schlüssel, Header, Umgebungsvariablen oder unbereinigten Fehlertexte
  protokollieren. Standardmäßig strukturierte Metadaten und Quellenverweise.
  Vollständige Spielerdialoge, private Ideen und Modelltexte nicht duplizieren.
  Detaillierte Kontextansicht nur für bewusst aktivierte lokale Testläufe
  mit synthetischen Inhalten. Auch dabei Geheimnisse entfernen.
- Vorschlag für lokale Aufbewahrung sind 14 Tage für technische Einzelspuren,
  Detailtexte nur bis zum Ende der Testsitzung. Verdichtete Messwerte und
  Kostenbelege ohne Text getrennt und löschbar halten. Fehlende alte Spuren
  kenntlich machen. Löschen ändert keinen Weltzustand.
- Gefilterter Export von Kennzahlen als CSV und bereinigten Abläufen als
  JSON mit Vorschau. Keine Rohtexte oder vollständigen Spielstände im
  Standardexport. Keine automatische Übermittlung an Dritte.

## Baufolge und Abnahme

| Abschnitt | Nachweis |
| --- | --- |
| A · Oberfläche | Beispielzug auswählen, vom Text zum Objekt und zur Kostenrechnung wechseln. Beispieldaten deutlich markieren. Bei gesetztem Code bleibt der direkte Diagnoseabruf ohne Berechtigung gesperrt. |
| B · Speicherung | Vor und nach C6c um 7:21 Uhr unterscheiden. Zwei Testzweige vergleichen. Das Öffnen der Diagnose, erneutes Laden und Löschen der Logs lassen die Spielstände unverändert. |
| C · Modellbetrieb | Echte Aufrufwerte, Korrektur, Timeout, lokaler Lauf und Parallelaufrufe testen. Rechenprobe, fehlende Werte und doppelte Messmeldung prüfen. Kein Schlüssel im Export. |
| D · Fortsetzung | Werkaufbau über mehrere Instanzen nicht doppelt abrechnen. Vorschau einer vorhandenen Idee löst keinen Modellauftrag aus. Neue Ausarbeitung und Folgestaffel separat zuordnen. |

**Fachliche Gegenprobe um 7:21 Uhr.** Elisabeth bittet leise um das Telefon.
Die Diagnose zeigt C6c und Hannahs ungeklärten Empfang. In einer Testkopie
reicht Jona das Telefon weiter, in der anderen antwortet er selbst. Erst
nach tatsächlichem Hören erhält Hannah eine neue Sicht samt Quelle. Die
Anzeige des geheimen Autorenplans darf in keinem der Läufe ändern, was
Hannah weiß oder im Rückblick erfährt.
