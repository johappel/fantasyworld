# ADR 0005 – Was beim Laden wieder gelten muss

**Paket E · Entwurf vom 13. Dezember 2026 · zur Entscheidung in H.**
Grundlage sind die [Schutzentscheidungen](../entscheidungsspielraum.md) und
die [Papierprobe B–D](../architektur-papierprobe.md). Keine Freigabe für
Schemaänderungen, Migration oder Bau.

## Welche Quelle entscheidet?

| Quelle | Verbindlicher Inhalt |
| --- | --- |
| Seed | Unveränderliche Ausgangsfakten einschließlich Uhr und individueller Sichten. Davon getrennt stehen Referenzverlauf, Alternativen, Fristen und Abhängigkeiten. Nur die Ausgangsfakten initialisieren den Kanon. |
| Chronik | Alle tatsächlich eingetretenen Ereignisse seit dem Start, auch im Referenzverlauf. Jedes nennt ID, Ursachen, Ort, Zeitpunkt, Beteiligte und geprüfte Auswirkungen. Auch ein gescheiterter Versuch kann Wissen ändern. |
| DIFF | Geordnete Folge bestätigter Schritte seit dem Seed. Sie enthält die Chronik genau einmal und zusätzlich die Änderungen an Plan und Spielfortsetzung. Ein reiner Bedienvorgang braucht kein erfundenes Weltereignis. |
| Speicherstand | Verweis auf die aufbewahrte Ausgangsversion, DIFF und bestätigter Endstand. Ein zusätzliches Zustandsabbild ist ein ersetzbarer Zwischenspeicher. |

Der Kanon ergibt sich aus Ausgangsfakten und Chronik. Für jede Änderung stehen
Ziel, erwarteter Vorzustand und Ergebnis fest, auch bei neu entstandenen Wesen,
gerichteten Beziehungen, Schutzstatus, Verpflichtungen und verbrauchten Mitteln.
Sichten nennen Träger und Quelle. Versand und Empfang sind getrennte Ereignisse.
Gespeicherter Lesetext bleibt mit seiner Szene abrufbar, begründet aber kein
Wissen. Eine Korrektur der Welt braucht ein neues begründetes Ereignis.

Der Planabgleich hält für jede betroffene Möglichkeit Version, Status, Grund
und Abhängigkeiten fest. Eine vorübergehend fehlende Voraussetzung darf später
neu geprüft werden. Eine verstrichene Gelegenheit bleibt verstrichen. Die
Folgestaffel erhält einen eigenen unveränderlichen Plan mit Bezug zum bestätigten
Endstand der vorigen. Der DIFF bewahrt diesen Plan samt Aktivierung auf.
Offene Zusagen und Misstrauen bleiben im Kanon. Eine geplante Lieferung gilt
erst bei belegter Ankunft als eingetroffen.

## Einen Schritt sichern und wieder laden

1. Der Kopf bindet den Lauf an Seed-Kennung, Ausgabe und Inhaltsprüfsumme
   sowie an Versionen von Speicherformat, Kanonschema und Ablaufregeln.
   Jeder Schritt nennt Lauf, fortlaufende Nummer, Vorgängerprüfsumme und
   Auftrags-ID. Spielzeit zählt in ganzen Minuten ab Tag 1 um 00 Uhr.
   Gleichzeitige Auslöser teilen eine Ausgangslage. Die Nummer ordnet die
   Speicherung, sie entscheidet keine Konkurrenz um Mittel.
2. Vor dem Schreiben prüft die Kanonlogik Ursachen, Vorzustände, Zeitfolge,
   Wissen, Verfügung und Schutz nach A und C. Eine ausdrückliche Wahl muss
   zur betroffenen Folge und offenen Entscheidung gehören. Absicht, Versuch
   und Ergebnis bleiben unterscheidbar. Bei ungeklärter Konkurrenz die
   Anfragen gemeinsam als offen sichern. Keine strittige Wirkung übernehmen.
3. Ereignisse, Planänderungen und Fortsetzung werden gemeinsam mit dem neuen
   Endstand bestätigt. Die Fortsetzung enthält Uhr, Modus, freigegebenes
   Zeitziel, Restzeit, bereits bearbeitete und ausstehende Auslöser, Haltgrund,
   offene Entscheidung samt verbleibenden Möglichkeiten und letzte Ausgabe.
   Ein Halt vor der Vergabe lässt die Mittel frei. Nach einer Antwort die
   Voraussetzungen erneut prüfen. Eine geänderte Reise ersetzt das alte Ziel.
4. Beim Laden Versionen und Prüfsummen abgleichen, dann ab dem Seed alle
   bestätigten Schritte lückenlos bis zur erwarteten Nummer und Endprüfsumme
   anwenden. Vorzustände und Invarianten prüfen. Keine Frist neu auslösen,
   keine Rolle befragen und keine Zeit für das Laden verbuchen. Erst ein
   gesondertes Fortsetzen darf die nächste offene Ursache bearbeiten.

| Störung | Ergebnis |
| --- | --- |
| Derselbe Auftrag im selben Lauf trifft erneut ein | Bei gleicher ID und identischem Inhalt das gespeicherte Ergebnis zurückgeben, auch nach verloren gegangener Bestätigung. Bei abweichendem Inhalt ablehnen. |
| Andere Auftrags-ID, derselbe Empfang | Nachricht, Empfänger und Zustellvorgang identifizieren den Empfang. Keine zweite Wirkung. Eine spätere erneute Mitteilung braucht einen eigenen Vorgang. |
| Zwei Änderungen beanspruchen denselben alten Stand | Nur gegen den aktuellen Vorgänger bestätigen. Veralteten Vorschlag neu prüfen. Bei gleichzeitigen Weltansprüchen gilt die Sachentscheidung aus C, auch wenn eine Anfrage früher gespeichert wurde. |
| Abbruch, Lücke oder Widerspruch | Unbestätigten Rest ignorieren. Bei fehlendem bestätigtem Schritt, doppelter Ereignis-ID im gespeicherten Verlauf oder falschem Vorzustand Laden stoppen und letzten prüfbaren Stand zur Diagnose erhalten. Kein stiller Rücksprung. |
| Abbild oder Version weicht ab | Fehlerhaftes Abbild verwerfen und aus der vollständigen Folge laden. Fehlt die passende Ausgangsfassung oder Regelunterstützung, bleibt der Lauf gesperrt. Gleicher Seed-Name genügt nicht. |

## Papierprobe mit zwei Läufen

Hypothetische Ergänzungen zu B, ohne die zusätzliche Windenprobe. Für diese
Probe bezeichnet **S1** genau eine archivierte Ausgabe mit identischen
Prüfsummen und Versionen in beiden Läufen. Tag 1 um 08 Uhr sind Rat und
Botin im Dorf, die Spielfigur am Markt des Nachbarorts. Dort sind Freiwillige
einsatzbereit, aber noch niemandem zugesagt. Der Rat hat keine zusätzliche
Gruppe. Niemand kennt die neue Messung. Das Teillager ist unvorbereitet.

Die folgenden Nummern gelten jeweils innerhalb eines Laufs. Alle nicht
genannten Werte bleiben erhalten. Die Uhr rückt jeweils auf die angegebene Zeit.

| Schritt | Lauf Z | Lauf R |
| --- | --- | --- |
| 1 · Tag 1, 09 Uhr | Am Markt wählt die Spielfigur Zuhören bis Tag 3, 12 Uhr. | Sie wählt sieben Tage Reise und bricht deshalb vom Markt auf die Fernstraße auf. Rückkehrziel Tag 8, 09 Uhr. |
| 2 · Tag 1, 10 Uhr | Der Rat misst wegen des steigenden Wassers am Dorfpegel den kritischen Stand. Er kennt jetzt die Gefahr. | Dieselbe Messung mit derselben Ursache und Wirkung. |
| 3 · Tag 1, 11 Uhr | Wegen der Messung unterrichtet der Rat die Botin am Dorfpegel und entsendet sie zum Markt. Sie kennt Gefahr und Frist. | Gleiche Unterrichtung und Entsendung. |
| 4 · Tag 2, 17 Uhr | Die Botin erreicht auf ihren Auftrag hin den Markt und warnt die anwesende Spielfigur persönlich vor dem Verlust. Empfang Z4 belegt deren Kenntnis. | Die Botin erreicht den Markt und sucht erfolglos. Sie kennt den Fehlschlag. Die Spielfigur bleibt unterwegs und erfährt nichts. |
| 5 · Tag 2, 18 Uhr | Die Fristprüfung hält nach Z4 vor dem letzten möglichen Aufbruch an. Die Entscheidung über den Einsatz ist offen. Keine Vergabe und keine Abreise. | Die Fristprüfung findet keine Eingriffschance der abwesenden Spielfigur. Der Prüfstand liegt während der Reise. Kein Halt und keine Verweigerung. |

**Kontrolle nach Wiederaufbau aus S1 und jeweils fünf Schritten.** Beide Uhren
stehen auf Minute 2520. Die Messung und die Entsendung sind erledigt. Die
Flutwirkung an Minute 3600 steht aus. In Z reichen die verbleibenden 1080
Minuten genau für zwölf Stunden Anreise und sechs Stunden Arbeit, falls die
Gruppe jetzt gewonnen wird und sofort aufbricht. Die Warnung ist sichtbar.
Erneutes Laden lässt die Entscheidung offen. In R sind bis Minute 10620 noch
8100 Minuten Reise freigegeben. Die Gruppe ist am Markt weiterhin frei, für
die Spielfigur von der Fernstraße aus unerreichbar. Der Rückblick enthält
keine Warnung. Auch in R bleibt der spätere Schaden unentschieden.

Ein zweiter Empfang Z4 durch wiederholte Zustellung verändert Schritt 5
nicht. Ein Eintrag „Gruppe bereits unterwegs“ ohne Aufbruch widerspricht
dem belegten Zustand und sperrt die Übernahme. Eine Ausgabe S2 mit kürzerer
Anreise würde die letzte Chance verschieben und darf S1 beim Laden nie ersetzen.

## Übergang vom Bestand

Die heutige Tageszeit „Abend“ unterscheidet 18 und 21 Uhr nicht. Auch ein
Lesebuch nach [ADR 0003](0003-erzaehlverlauf.md) belegt keinen Empfang.
Bestehende Läufe bleiben bei ihrer bisherigen Version. Für eine spätere
Migration zunächst Original sichern und an einer Kopie Version, Zeitbelege,
Quellen, Schutzstatus und offene Vorgänge prüfen. Fehlende Angaben bleiben
unbekannt. Bei entscheidenden Lücken im bisherigen Format weiterführen.
Bei vollständigen Belegen die Zuordnung dokumentieren, die Kopie zweimal
laden und Uhr, Kanon, Sichten, Mittel, Plan und Fortsetzung mit dem Original
vergleichen. Erst nach Freigabe umstellen, Original für Rückkehr erhalten.

Für F sind aus demselben Stand rollenweise freigegebene Ausschnitte abzuleiten.
Insbesondere darf die Regie in R den internen Zustellfehler nicht preisgeben.
Offen für H bleiben die genaue Grenze enger Bindungen und die Bestätigung
der Minutenauflösung. Ein konkretes Schema und eine ausführbare Migration
brauchen einen gesonderten Auftrag.
