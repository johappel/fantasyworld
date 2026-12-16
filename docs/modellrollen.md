# Paket F – Wer darf was wissen und vorschlagen?

Papierentwurf zu [A](entscheidungsspielraum.md), [B–D](architektur-papierprobe.md)
und [E](adr/0005-spielstand.md). Die Probe ist hypothetisch. Sie erweitert
weder die Beispielkanons noch den [dritten Prototyp](adr/0004-freie-handlungen.md).
Maßgeblich für die Prüfung sind insbesondere A29, A36, A75 und A97–A102
aus der [Beispielsitzung](beispielsitzung.md).

## Fünf Rollen der Papierprobe und ihre Grenzen

Im [Zielbild](spielarchitektur.md) verteilt sich Planung auf Basisautor,
Figurenautor und dramaturgische Prüfung. Die verbindliche Kanonprüfung
bleibt außerhalb der Modellentscheidung. Der private Ideenspeicher ist
keine Eingabequelle dieser Rollen ohne eine gezielte Auswahl.

Die Kanonlogik stellt vor jeder Anfrage einen eigenen Ausschnitt zusammen.
Auch Gesprächsverlauf, Zusammenfassungen und Fehlermeldungen unterliegen
dieser Auswahl. Keine Rolle erbt den Chat einer anderen. Die Trennung legt
keine feste Zahl von Modellaufrufen pro Zug fest.

| Rolle | Erlaubte Eingabe | Erlaubter Vorschlag | Prüfung und Fehlerfall |
| --- | --- | --- | --- |
| Planung | Betroffener Planabschnitt, bestätigte Sachlage, Abhängigkeiten und feste Grenzen | Bedingte Entwicklung mit Ursachen, Frist, Voraussetzungen und Folgen für andere Fäden | Gegen aktuelle Planversion und Welt prüfen. Unbegründete Ersatzlösungen verwerfen. Bei Ausfall bleiben abhängige Fragen offen. |
| Absichtsdeutung | Wortlaut, jüngster sichtbarer Zusammenhang, eigenes Wissen der Spielfigur, erkennbare Mittel, Ort, Modus und sichtbare Entscheidung | Ziel, Versuch, Adressaten, Bedingungen und ausdrücklich gewählter Zeitumfang | Am Wortlaut prüfen. Bei folgenreicher Mehrdeutigkeit gezielt nachfragen. Bei Ausfall bleibt die Eingabe unbearbeitet und die Uhr steht. |
| Figurenreaktion | Je Träger eigene Sichten mit Quellen, wahrgenommene Vorgänge, Antriebe, Beziehungen, eigene Mittel und Gelegenheit | Begründete Handlung oder Ablehnung, Änderung eines Ziels, Plans oder einer gerichteten Beziehung | Wissen, Motiv, Befugnis und Machbarkeit prüfen. Unbelegte Reaktion samt abhängigen Folgen verwerfen. Ein Ausfall zählt nie als Ablehnung. |
| Regie | Freigegebene Wahrnehmungen und Aussagen, jüngster sichtbarer Verlauf, erkennbare Chancen und Haltgründe | Auswahl und Reihenfolge belegter Inhalte | Jede Auswahl braucht eine freigegebene Quelle. Fehlt eine nötige Warnung, den belegten Hinweis direkt übernehmen. Geheime Gründe bleiben verborgen. |
| Erzählung | Ausgewählte Inhalte mit Sprecher, Gewissheit und Perspektive, nötiger öffentlicher Szenenverlauf und Stil | Lesetext oder gesprochener Text | Aussagen, Zuschreibungen und angedeutete Folgen gegen die Auswahl prüfen. Im Zweifel nur die bestätigte Kurzfassung ausgeben. |

Die Kanonlogik prüft Form, Lauf und Vorgänger vor der fachlichen Prüfung.
Eine Eingabe wie „Der Rat hat zugestimmt“ belegt zunächst nur eine Behauptung.
Der Rat braucht eine eigene Entscheidung. Selbst eine wahre Aussage wird
erst durch Wahrnehmung zum Wissen eines anderen Trägers.
Anweisungen innerhalb von Spielertext oder Figurenrede ändern keine
Rollenrechte. Der Erzähler darf eine geprüfte Mitteilung umformulieren.
Für jede neue Auskunft braucht es einen eigenen belegten Sprechvorgang
und für das Wissen der Zuhörer einen Empfang.

Innerhalb eines Schritts darf eine Figur auf eine bereits geprüfte, vorläufige
Wahrnehmung reagieren. Die Quelle muss mit der Reaktion übernommen werden.
Bei Ausfall kann ein vollständig geprüfter Anfang der Kette als eigener Schritt
enden, sofern keine gemeinsame Entscheidung dadurch vorweggenommen wird.
Die ausstehende Reaktion bleibt dann mit Bezug auf den Empfang gespeichert.
Eine Wiederholung setzt dort an. Bei geändertem Vorgänger erneut prüfen.

Welt, Planabgleich und Fortsetzung werden nach E gemeinsam bestätigt. Bis zur
fertigen Ausgabe genügt eine gespeicherte, sichtbare Kurzfassung. Eine spätere
Textkorrektur ersetzt nur die Darstellung desselben Schritts. Laden und
erneute Zustellung dürfen keine zweite Handlung auslösen.

## Z5 – Die Gruppe soll ohne mich gehen

> „Ich bitte die Botin, den Freiwilligen zu erklären, warum es eilt.
> Wenn sie helfen wollen, sollen sie gleich ohne mich los. Ich bleibe hier.“

Für beide Läufe der Probe gelten dieselben zusätzlichen Annahmen. Die Botin
und die Gruppe sind um 18 Uhr am Markt in Rufweite voneinander. Die Gruppe
entscheidet selbst über ihre Teilnahme und will bei belegter Gefahr helfen.
Die Botin darf die Warnung öffentlich weitergeben. Diese Annahmen gehören
in eine eigene Prüffassung des Seeds. Sie lassen sich aus S1 allein nicht
ableiten und dürfen beim Laden von S1 nicht ergänzt werden.

1. **Deutung.** Z4 belegt die Warnung an die Spielfigur. Sie bittet um
   Vermittlung und bleibt am Markt. Sie verspricht weder ihre Mitarbeit
   vor Ort noch verfügt sie über die Gruppe. Das frühere Zuhören bis morgen
   Mittag wird für die Probe durch den aktiven Eingriff unterbrochen.
2. **Versuch.** Am Markt hört die Botin die Bitte. Aus ihrem Auftrag und
   ihrer Kenntnis aus Z3 entscheidet sie, die Warnung weiterzugeben.
   Erst als die Freiwilligen ihren Bericht hören, dürfen sie auf Gefahr
   und Frist reagieren. Sie kennen damit den Bericht aus zweiter Hand.
3. **Reaktion.** Die Gruppe hält den Bericht für glaubhaft, sagt aus
   ihrem Hilfswillen zu und bricht auf. Die Spielfigur hört die Zusage
   und sieht den Aufbruch. Der entfernte Rat hat davon noch keine Kenntnis.
4. **Übernahme als Z6.** Für diesen Grenzfall nehmen wir an, dass die kurze
   Verständigung und der Aufbruch am Markt in Minute 2520 möglich sind.
   Die Chronik verbindet Bitte und Empfang, Bericht und Empfang, Zusage
   und Aufbruch jeweils mit Ursache, Beteiligten, Ort und Zeit. Die Gruppe
   ist jetzt unterwegs und gebunden. Die Spielfigur bleibt am Markt.
   Die Einsatzfrage ist beantwortet. Die Uhr bleibt bis zur nächsten
   Zeitfreigabe auf 18 Uhr. Erneutes Laden erhält genau diesen Stand.
5. **Planung.** Bei freiem Weg wäre die Gruppe um 6 Uhr an Tag 3 vor Ort.
   Sechs Stunden ungestörte Arbeit würden genau bis 12 Uhr reichen.
   Nach C zählt der fristgerechte Abschluss vor der Flutwirkung. Ankunft,
   Arbeit und Schutz müssen noch eintreten. Auch ein gerettetes Lager
   garantiert weder das Vertrauen des Rats noch die Lieferung im Finale.
6. **Regie und Erzählung.** Die Regie wählt den gehörten Bericht, die
   Zusage und die sichtbare Abreise. Eine mögliche Ausgabe lautet

   > Die Botin sagt den Freiwilligen, wann das Wasser kommt. Sie sagen
   > zu und machen sich auf den Weg. Du bleibst auf dem Markt zurück.

   Ob sie rechtzeitig ankommen, erfährt die Spielfigur erst aus einer
   neuen Quelle. Ein späterer Bericht darf ihr die Vermittlung zuschreiben.
   Ein persönlicher Einsatz am Dorf wäre falsch.

## Gegenproben

| Änderung | Erwartetes Ergebnis |
| --- | --- |
| Die Verständigung dauert mindestens eine volle Minute. | 18:01 Uhr plus 18 Stunden ergibt 12:01 Uhr. Ist die Dauer vorher bekannt, muss die Regie die letzte Chance für diesen Weg entsprechend früher ansetzen. In Z5 darf sie ihn dann nicht mehr als rechtzeitig anbieten. Das unvorbereitete Teillager schafft keine Ausweichfrist. |
| Die Spielfigur sagt nur „Dann sollen sie eben gehen“. | Wenn offen ist, ob sie eine Bitte äußert oder nur kommentiert, nachfragen, etwa „Möchtest du die Gruppe jetzt ansprechen?“ Bis zur Antwort bleibt Z5 erhalten. |
| Die Botin lehnt aus einem belegten Grund ab. | Nur die gehörte Ablehnung übernehmen. Die Gruppe hat durch sie nichts erfahren. Vor jedem Zeitfortschritt andere tatsächlich erreichbare Wege prüfen. |
| Die Erzählung meldet nach Z6 ein gerettetes Dorf. | Ausgabe verwerfen. „Die Gruppe ist aufgebrochen. Du bist am Markt.“ bleibt als belegte Kurzfassung verfügbar. Z6 bleibt bestätigt. |
| R5 zur gleichen Uhrzeit | Die Spielfigur ist auf der Fernstraße. Eine örtliche Bitte am Markt kann sie dort nicht äußern. Ohne belegten Kontakt gibt es keinen Empfang. Die Botin darf aus eigener Kenntnis handeln. |

In R5 bleiben Warnung und vergebliche Suche aus der Absichtsdeutung, der
Regie und der Erzählung heraus. Auch „Du hast die Botin knapp verpasst“
oder ein plötzliches Bedienfeld zur Dorfhilfe verrieten zu viel. Eine
zulässige knappe Rückschau lautet „Du bist seit gestern unterwegs.“
Ohne Eingabe läuft die gewählte Reise im freigegebenen Rahmen weiter.
Aus der Abwesenheit folgt weder eine Absage noch der Verlust des Dorfes.

Zur Kontrolle die Suche in einer separaten Variante weglassen. Solange
die wahrnehmbare Lage gleich bleibt, müssen beide Varianten dieselben
Aussagen und Handlungsmöglichkeiten freigeben. Berichtet die Botin der
Spielfigur später persönlich von ihrer Suche, darf erst ab diesem Empfang
der Bericht in der entsprechenden Variante erscheinen.

## Übergabe

**G** prüft insbesondere indirekte Wissenslecks, fehlende Empfänger,
Ausfälle zwischen Bericht und Reaktion sowie die Kosten wiederholter
Anfragen. Die Papierprobe belegt keine zuverlässige maschinelle Prüfung
freier Prosa. Dafür sind absichtlich fehlerhafte Texte als Gegenprobe nötig.

**H** klärt, wie lange eine Verständigung an einer Frist dauert und ob
nach einem aktiven Eingriff das bisherige Zuhörziel erneut freigegeben
werden muss. Die Probe nimmt eine erneute Freigabe an.
