# Paket H – Welche Entscheidung trägt der Entwurf?

**13. Dezember 2026 · Begrenzte Prüffreigabe.** Der [Arbeitsplan](architektur.md)
führt die Nachweise. Die drei Entscheidungen aus [A](entscheidungsspielraum.md)
gelten bereits. Der Projektverantwortliche hat den Offline-Test und die
lokale Modellevaluation genehmigt. Die Freigabe umfasst weder Prototyp IV
noch externe Modellaufrufe oder Änderungen an bestehenden Spielständen.

## Empfehlung

Zuerst prüfen, ob zwei unterschiedliche Geschichten beim Speichern und
Laden unterscheidbar bleiben. Die gefährlichste Verwechslung in der
[Gegenprobe](architektur-gegenproben.md) betrifft die Freiwilligen.
Eine Person hört die Warnung. Nach einer Unterbrechung könnte die ganze
Gruppe plötzlich als informiert und einsatzbereit gelten. Das würde zugleich
Wissen erfinden, eine Entscheidung vorwegnehmen und den Ausgang verändern.
Ein kleiner Offline-Test kann diesen Fehler sichtbar machen, bevor die
Qualität der Erzählung ihn verdeckt.

## Was bereits entschieden ist

- Bei bewusst gewählter Abwesenheit können ausreichende Weltursachen zum
  Verlust des Orts führen, auch wenn keine Warnung ankam.
- Tod, Verrat und endgültiger Verlust einer engen Bindung brauchen eine
  ausdrückliche Entscheidung. Nähe und Vertrauen können sich ändern.
- Beim Zuhören nach einer Ankündigung hält die Handlung spätestens vor
  der letzten echten Eingriffschance für die jeweilige dauerhafte Folge.

## Was ich zur Entscheidung empfehle

| Frage | Empfehlung | Auswirkung auf die Probe |
| --- | --- | --- |
| Wie verbindlich sind A76 und A94 aus der [Beispielsitzung](beispielsitzung.md)? | Eine konkrete Auflösung für den Referenzverlauf vorbereiten. In anderen Verläufen dieselbe dramatische Frage anhand ihrer tatsächlichen Folgen beantworten. Jeder weitere Verlust braucht eigene Ursachen. | Beide Rettungen aus [B](architektur-papierprobe.md) bleiben wirksam. Die erzwungene Hilfe kann spätere Verteilung erschweren. |
| Wann ist eine Bindung eng? | Den besonderen Schutz bei einer ausdrücklich belegten engen Bindung festhalten. Sinkendes Vertrauen hebt ihn nicht auf. Bei unklarem Schutzstatus einen endgültigen Bruch zurückstellen. | Rückzug und Verweigerung bleiben möglich. Der Schutz verpflichtet niemanden zur Versöhnung. |
| Was geschieht ohne rechtzeitige Warnung? | Für eine unbekannte Ortsgefahr keinen verräterischen Halt erzeugen. Einen verspäteten Bericht erst ab Empfang zeigen. Persönliche Folgen bleiben geschützt. | Keine erfundene Rettungschance. Für weiterhin mögliche Hilfe gelten eigene Fristen. |
| Wie genau läuft die Uhr? | Ganze Spielminuten für den ersten Test. Die Dauer jeder nötigen Handlung vorab einrechnen. Nur ein schon vorbereiteter Aufbruch darf ohne weitere Vorbereitung starten. | Die letzte Abreise ist um 18:00 Uhr. Dauert die Vermittlung eine Minute, muss sie spätestens um 17:59 Uhr beginnen. |
| Was beendet eine Zeitfreigabe? | Ein aktiver Eingriff beendet das bisherige Zuhörziel. Eine Fortsetzung braucht eine neue Zeitangabe oder erneutes Zuhören. Eine Lesepause lässt die Uhr stehen. | Nach dem Aufbruch in F bleibt die Spielfigur am Markt. Ein „hmm“ lässt eine offene Wahl offen. |
| Wann darf eine Gruppe entscheiden? | Empfang je Träger belegen. Eine Person kann nur mit vorher belegter Befugnis für die Gruppe handeln. Auch dann kennen andere den Bericht erst nach eigenem Empfang. | Zwei einzeln erforderliche Zusagen bleiben getrennt. Wiederholung einer Zustellung zählt nur einmal. |
| Welcher Stand gilt nach einer Störung? | [ADR 0005](adr/0005-spielstand.md) als Grundlage für die Probe verwenden. Nur vollständig bestätigte Schritte übernehmen. Ungeklärte Konkurrenz sperrt abhängige Wirkungen und Zeitfortschritt. | Laden ohne Modellaufruf. Bei abweichender Ausgangsversion anhalten. Keine Migration von Bestandsdaten. |
| Was darf der Erzähler bei Unsicherheit sagen? | Die [Rollen aus F](modellrollen.md) beibehalten. Bei fehlendem Beleg eine kurze, aus freigegebenen Tatsachen gebildete Ausgabe verwenden. Auch Bedienhinweise prüfen. | Die erfolglose Suche bleibt im Reiselauf verborgen. Ein späterer Bericht darf sie offenlegen. Die zuverlässige Erkennung indirekter Hinweise in freier Prosa bleibt ungelöst. |

### Welche Annahmen nicht zusammenpassen

In A trifft die Warnung an Tag 1 ein, in E an Tag 2 um 17 Uhr. Für den
folgenden Vergleich gilt einheitlich E. F ergänzt die Reichweite der Botin
und die Motive der Helfer. Diese Angaben gehören in eine eigene Prüffassung.
Der erfolgreiche Aufbruch von F um 18 Uhr setzt eine sofortige Verständigung
voraus. Im vorgeschlagenen Test dauert diese eine Minute. Deshalb beginnt
der Vergleich vor Z5. Ein bereits gespeichertes Z5 darf dafür niemals
zurückgedreht werden.

## Freigegebener Offline-Test

**Fragestellung.** Ändern eine unterbrochene Zustellung und das erneute
Laden das Wissen, die verfügbare Zeit oder die Zahl der Aufbrüche?

**Umfang.** Ein delegierter, isolierter Test unter `tests/` mit synthetischen
Daten und einem minimalen Ablauf im Test selbst. Dieselbe Auswertung für
alle Varianten. Keine Fallunterscheidung nach Namen oder Spielerwortlaut.
Keine Änderungen an Engine, Schema, Beispielen, Oberfläche oder Spielständen.
Keine externen Dienste, neuen Abhängigkeiten oder Modellkosten. Der Test
prüft die innere Konsistenz des Vertrags. Er belegt keine Eigenschaft der
bisherigen Prototypen.

**Ausgangslage.** Eine eigenständige Prüffassung ab Tag 2, 17:59 Uhr.
Zwei Freiwillige entscheiden jeweils für sich. Beide Zusagen sind für den
Aufbruch nötig. Der Bericht dauert eine Minute. Die bereits vorbereitete
Gruppe kann bei vollständiger Zustimmung unmittelbar abfahren. Für die
Probe fallen die vorbereiteten Entscheidungen unmittelbar beim Empfang.
Die ersten drei Varianten laufen jeweils einmal durchgehend und einmal
mit Laden zwischen Empfang und Reaktion bei gleicher Spielzeit. Die
vierte Variante prüft ausschließlich die Ablehnung des Ladevorgangs.

| Variante | Erwarteter Befund um 18 Uhr |
| --- | --- |
| Beide hören den Bericht und stimmen zu | Zwei Empfänger, zwei Zusagen, genau ein Aufbruch. Der spätere Schutz ist offen. |
| Nur eine Person hört ihn und stimmt zu | Ein Empfänger, eine Zusage, kein Aufbruch. Eine weitere volle Minute für einen zweiten Bericht käme zu spät für den Vollschutz. |
| Ersten Empfang erneut zustellen, auch mit neuer Auftrags-ID | Identisch zur vorigen Variante. Derselbe Empfang ersetzt niemals den fehlenden zweiten. |
| Gespeicherte Prüffassung gegen eine andere Ausgangsversion laden | Laden scheitert vor jeder Anwendung. Der ursprüngliche Stand bleibt unverändert. |

**Abnahme.** Pro Lauf Uhr, Wissen je Träger samt Quelle, Zusagen, offene
Reaktionen, Mittelbindung und Aufbrüche ausweisen. Bei zulässigem Laden
müssen diese Werte paarweise übereinstimmen. Als Negativkontrolle muss ein
absichtlich unterstellter zweiter Empfang ohne Quelle auffallen. Bei einer
Abweichung den kleinsten Gegenfall dokumentieren und zur Architektur
zurückkehren. Rückgabe mit Prüfprotokoll, geänderten Dateien und Ergebnissen
der Projektprüfungen. Auch bei Erfolg endet der Auftrag hier.

## Freigegebene lokale Modellevaluation

PipSqueak 3 über Ollama mit den hypothetischen Szenen aus F und G prüfen.
Deutsche Dialoge, Rollentreue, strukturierte Vorschläge, Wissensgrenzen
und Antwortzeiten getrennt protokollieren. Modellfassung, Hardware und
wirksamen Systemprompt festhalten. Die optionale Sprachausgabe aus dem
[Arbeitsplan](architektur.md) bleibt für diesen Vergleich ausgeschaltet.

## Offene Abnahme

Der Projektverantwortliche hat die fünf Texte aus [G](architektur-gegenproben.md)
am 13. Dezember 2026 positiv bewertet und vorläufige Ziele festgelegt.
Pro Spielstunde sollen höchstens 1 USD anfallen. Die erste sinnvolle Antwort
soll innerhalb von 5 Sekunden vorliegen, der Abschluss eines Gesprächszugs
innerhalb von 15 Sekunden und der eines Zeitsprungs innerhalb von 45 Sekunden.
Als [Variante](architektur.md) prüfen wir ein stärkeres Cloudmodell für den
ersten Seed und lokal PipSqueak 3 (mit angepassten Modelfile) für den gesamten weiteren Spielbetrieb.
Die 0,798 USD je Beispielstunde sind ein externer Preisvergleich. Die [lokale Messung](architektur-gegenproben.md)
soll Antwortqualität, Wartezeiten, Speicherbedarf und Energieverbrauch
auf der Zielhardware erfassen. Modellwahl und Kostenumfang bleiben offen.
Der hier vorgeschlagene Offline-Test läuft vollständig ohne Sprachmodell.

Der kleine Test deckt weder freie Eingaben noch Lesefluss oder Laufzeit
unter Last ab. Der Nachweis für Eingriff, Verweigerung, Zuhören und
Zeitsprung ohne Einzelantworten bleibt offen. Nach beiden Prüfungen sind
die verbleibenden Architekturfragen und ein etwaiger Bauauftrag zu entscheiden.
