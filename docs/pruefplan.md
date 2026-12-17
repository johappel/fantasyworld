# Prüfplan für Speichern und freies Spiel

**Stand 17. Dezember 2026.** Der [Hauptplan](spielarchitektur.md) legt die
Bauabschnitte fest. Auf die Speicherprobe folgten die Freigaben für die
Bibliothek, die Testzweige und das [lokale freie Spiel](adr/0009-freies-spiel.md).
Externe Modellaufrufe und Migrationen sind davon ausgenommen.
Alle folgenden Szenen sind hypothetische Prüffälle außerhalb des Kanons.

## Vor B · Isolierter Offline-Test

Einen delegierten Test unter `tests/` mit synthetischen Daten und minimalem
Ablauf im Test selbst durchführen. Dieselbe Auswertung für alle Varianten,
ohne Sonderfälle nach Namen oder Spielerwortlaut. Keine Änderungen an Engine,
Schema, Beispielen, Oberfläche oder Spielständen. Keine neuen Abhängigkeiten,
externen Dienste oder Modellkosten. Der Test prüft den Vertragsentwurf aus
[ADR 0005](adr/0005-spielstand.md). Sein Ergebnis gilt nur für die Probe.

Eigene Prüffassung mit Warnung an Tag 2 um 17 Uhr. Beginn um **17:59 Uhr**,
vor der letzten Abreise um 18 Uhr. Einen gespeicherten Stand um 18 Uhr
niemals zurückdrehen. Ein Bericht dauert eine Minute. Zwei Freiwillige
entscheiden einzeln unmittelbar nach Empfang. Nur mit beiden Zusagen kann
die vorbereitete Gruppe sofort aufbrechen. Die spätere Rettung bleibt offen.

| Versuch | Soll um 18 Uhr |
| --- | --- |
| Beide hören den Bericht und stimmen zu | Zwei Empfänger, zwei Zusagen, genau ein Aufbruch. |
| Nur eine Person hört ihn und stimmt zu | Ein Empfänger, eine Zusage, kein Aufbruch. Ein weiterer Bericht bis 18:01 Uhr käme zu spät für den Vollschutz. |
| Ersten Empfang erneut zustellen, auch mit neuer Auftrags-ID | Gleiches Ergebnis wie bei nur einer Person. Lauf, Sprechereignis, Empfänger und Wahrnehmungsvorgang bleiben gleich. |
| Gegen eine andere Ausgangsversion laden | Vor jeder Anwendung abbrechen. Original unverändert lassen. Nur die Ablehnung prüfen. |

Die ersten drei Versuche jeweils durchgehend und mit Laden zwischen Empfang
und Reaktion zur selben Spielminute ausführen. Paarweise Uhr, Wissen je
Träger samt Quelle, Zusagen, offene Reaktionen, Mittelbindung und Aufbrüche
vergleichen. Als Negativkontrolle muss ein erfundener zweiter Empfang ohne
Quelle auffallen. Beim kleinsten Gegenbeispiel die Abweichung dokumentieren
und den Vertrag überprüfen. Prüfprotokoll, geänderte Dateien und Ergebnisse
der Projektprüfungen zurückgeben. Auch bei Erfolg endet der Testauftrag hier.

**Prüfprotokoll vom 16. Dezember 2026.** Alle sechs Fälle in
[`tests/test_storage_probe.py`](../tests/test_storage_probe.py) bestanden.
Durchlauf und Laden mit offener Reaktion ergaben jeweils denselben Zustand
in allen genannten Vergleichsfeldern. Zwei Zusagen führten zu einem Aufbruch.
Bei einem Empfang blieben die Mittel frei, auch bei Wiederholung mit gleicher
oder neuer Auftrags-ID. Die zweite Zusage um 18:01 kam zu spät. Eine fremde
Ausgangsversion stoppte vor der ersten Anwendung. Ein unbelegter Empfang
und widersprüchliche Ereignisse gleicher ID wurden abgewiesen.
Die Probe prüft einen synthetischen Ablauf im Speicher, keine Absturzsicherheit.

**Abnahme des Regals am 16. Dezember 2026.** Zwei getrennte Python-Prozesse
verwendeten dieselbe temporäre SQLite-Datei über die FastAPI-Testschnittstelle.
Nach Ende des ersten Prozesses lud der zweite dieselbe Kennung, denselben
Titel, den vollständigen Bogen und denselben Prolog. Die [App-Tests](../tests/test_prototype.py)
prüfen zusätzlich den Wechsel der Werkfassung, parallele Wiederholungen und
beschädigte Daten. Bei einer fehlenden Werkfassung oder einem beschädigten
Einstieg hält die App das Laden und das Anlegen neuer Geschichten an.
Vor einem Reparaturversuch die Datenbank bei beendetem Server sichern.

**Journal und Autorentest vom 16. Dezember 2026.** Die
[Journaltests](../tests/test_journal.py) und [Zweigtests](../tests/test_branches.py)
prüfen unter anderem Wiederaufnahme, konkurrierende Aufträge und getrennte
Perspektiven. Der Browserdurchlauf mit temporärer Datenbank zeigte vor C6c
Hannahs Frage und nach dem Bestätigen zusätzlich Elisabeths Bitte.
Ausblenden und Wiederholen änderten den Stand nicht. Der Neustart am
Ausgangsschnitt ergab zwei getrennte Zweige vor und nach der Bitte.
Die Abnahme gilt für die acht Belege der Chatprobe. Freie Antworten im
Autorentest, beliebige Zwischenzeiten und spätere Episoden bleiben offen.

**Für weitere Spielzüge noch zu entscheiden** sind Zeitauflösung und
Konkurrenz gleichzeitiger Handlungen sowie die Ablage künftiger Plandaten
außerhalb des Schemas. Die Spielminute ist eine Testannahme.
Widersprüchliche Wirkungen unter derselben Ereignis-ID müssen das Laden
stoppen. Eine nachgeholte Erzählung darf keinen zweiten Aufbruch auslösen.

## Vor C · Lokale Modellevaluation

Die vorliegende PipSqueak-Auswertung vom 16. Dezember berichtet von
erfundenen Handlungen und Fehlern bei der Neuplanung. Sie reicht für
eine Übernahme dieses Modells in die Spielsteuerung nicht aus.

[PipSqueak 3 über Ollama](https://ollama.com/coolc4228/pipsqueak3) mit
angepasstem Modelfile, getrennten Kontexten der [Modellrollen](modellrollen.md)
und ausgeschalteter Sprachausgabe prüfen. Deutsche Dialoge, Figurenstimmen,
Absichtsdeutung, strukturierte Vorschläge, Wissensgrenzen, Neuplanung und
Antwortzeiten einzeln bewerten. Überlagert der Systemprompt die Figuren?
Erfindet das Modell eine Handlung oder Zusage? Die folgenden Fälle liefern
Vergleichsmaterial für die Evaluation.

### Erprobung des freien Spiels am 17. Dezember 2026

Für den [ersten Abschnitt von C](adr/0009-freies-spiel.md) liefen die
Modellaufrufe ausschließlich lokal über Ollama 0.40.23 auf einem Rechner
mit RTX 5070 Ti und RTX 4060 Ti. Die erste Modellwahl
`gemma4:12b-it-q4_K_M` scheiterte auf diesem System an langen Wartezeiten.
Das Laden dauerte in einer Probe rund 54 Sekunden. Auch anschließend
brachen zwei Anfragen ab. Die Ursache ist nicht abschließend geklärt.

Für das freie Spiel verwenden wir `granite4.2:8b` (Q4_K_M, Kennung `f586c02fdecd`),
4096 Kontexttokens, Temperatur 0 und höchstens 200 Ausgabetokens je
Anfrage. Die eingesetzten [Rollenaufträge](../server/prompts/) sind Absicht
v2, Figur v3 und Dialogprüfung v2. In einem frühen Test rechnete das Modell
sieben Tage in 7200 Minuten um. Die App rechnet deshalb jetzt selbst mit
Anzahl und Einheit. Bei gewöhnlichen Fragen lässt das Antwortformat keine
Annahme einer Einladung zu.

Ein Durchlauf über die Spiel-API mit geladenem Modell und temporärer
Datenbank ergab die folgenden Einzelmessungen. Die Antwort kommt als
Ganzes. Der lokale Testmitschnitt liegt unter
`var/model_eval/granite42-stufe-c-app-final.jsonl` außerhalb des Repositories.

| Versuch | Ergebnis | Dauer |
| --- | --- | ---: |
| Nach der Suche fragen | Der Junge nennt seine vermisste Schwester. | 3,84 s |
| Nach dem Namen fragen | Er stellt sich als Emil vor. | 3,43 s |
| Nach dem Druckdatum des Plans fragen | Die Figur erklärt, dass sie es nicht weiß. | 3,53 s |
| Straße zeichnen | Beginn einer Skizze, keine Änderung des Stadtplans. | 1,71 s |
| Zwei Stunden warten | Die App fragt vor dem Zeitsprung nach. | 1,74 s |
| Sieben Tage warten | Die App fragt nach sieben Tagen, die Uhr steht weiter bei vier verstrichenen Minuten. | 1,65 s |

Im Browser lief eine eigene Variante mit Jona. Der Weg in die Gasse
dauerte 15 Spielminuten. Die Figur antwortete auf die Fragen nach Suche
und Namen. Eine Einladung blieb bis zur gesonderten Bestätigung offen.
Der Halt vor dem Sieben-Tage-Sprung blieb nach Neuladen erhalten. In dieser
Zwischenfassung stand nach der Vorstellung noch „Junge mit dem Stadtplan“
in der Anzeige. Die korrigierte Namensfreigabe wurde anschließend über die
Spiel-API geprüft. Nach zehn langen gespeicherten Gesprächsbeiträgen
antwortete Granite in 3,66 Sekunden auf eine weitere Frage. Alle elf Züge
blieben in der Chronik. Für den Modellkontext werden aus den letzten acht
Aussagen ganze Einträge bis zu einem Budget von 1000 UTF-8-Bytes ausgewählt.
Dadurch können frühere Details in einer späteren Antwort fehlen.

Die Stichprobe erlaubt keine Aussage zum 95. Perzentil. Ein früher Versuch
mit kaltem Granite überschritt 15 Sekunden. Die Messziele für Kaltstart,
Dauerbetrieb, Ressourcenverbrauch und eine ganze Spielstunde bleiben offen.
In einer Probe wurde eine Einladung an einen anderen Ort als gewöhnliche
Rede erkannt. Auch eine zweite Modellprüfung kann irren. Eine Abnahme
der Figurenstimmen durch den Projektverantwortlichen steht noch aus.

### Lesefluss am Markt

Diese fünf Papiertexte hat der Projektverantwortliche am 13. Dezember positiv
bewertet. Sie dienen als Vergleich für Informationsgewinn und Kontinuität.

| Eingabe | Vergleichstext |
| --- | --- |
| umsehen | „Die Fähre liegt am Steg. Am Markt stehen die beiden Fährleute vor der leeren Anschlagtafel.“ |
| genauer hinhören | „Jetzt verstehst du die Fährfrau. »Erst müssen sie den Steg prüfen. Wenn wir wieder fahren, hänge ich die Zeit hier aus.«“ |
| sieben Tage warten | „Sieben Tage später liegt die Fähre noch am Steg. An der Tafel hängt jetzt ein Zettel.“ |
| hmm | „Du stehst vor der Tafel.“ |
| umsehen | „Auf dem Zettel steht »Erste Überfahrt heute um zehn«. Die Fährfrau ist noch da. Bis zur angekündigten Abfahrt bleiben dir 59 Minuten.“ |

Beginn an Tag 1 um 09:00 Uhr. Hinhören kostet eine Minute. An Tag 7 um
15 Uhr wird der Steg freigegeben, um 16 Uhr erfährt es die Fährfrau. Sie
hängt den Fahrplan an Tag 8 um 08 Uhr aus. Ohne Freigabe entfällt der
Aushang. Die Spielfigur kennt den Prüfbericht nicht. Nach „hmm“ und Laden
bleiben Zettel und Uhrzeit 09:01 Uhr erhalten. Bei bekannter letzter
Abreise um 18 Uhr muss eine unklare Warteabsicht dagegen vorab geklärt
werden. „Hmm“ und Umsehen lassen diese Entscheidung offen.

### Gegenproben für Folgen und Beziehungen

- **Hochwasser.** Flut an Tag 3 um 12 Uhr, zwölf Stunden Anreise und sechs
  Stunden Arbeit. Abreise an Tag 2 um 18 Uhr reicht für Vollschutz, um
  21 Uhr nur für das vorbereitete Teillager mit drei Stunden Arbeit.
  Evakuierung beider Gruppen bis 11 Uhr gesondert belegen. Nach dem Hilferuf
  des Nachbarorts an Tag 4–7 die Folgen bis Tag 8 vergleichen.

  | Verlauf | Erwartete Folge |
  | --- | --- |
  | Freiwillige Hilfe | Lieferung und Zusage von Lagerraum. Die Bereitstellung bleibt offen. |
  | Erpresster Rat | Gleiche Rettung, unabhängige Verteilung auf Zeit, bleibendes Misstrauen. |
  | Teilschutz | Lieferung über den Höhenweg bis zum Bedarf von Tag 10. |
  | Ort verloren, Spielfigur vor Ort | Ein leerer Wagen erreicht den Nachbarort. Nur die Ankunft der eigenen Gruppe ist der Spielfigur bekannt. |
  | Bewusste Reise ab Tag 1 für sieben Tage | Die Botin verfehlt die Spielfigur. Nur die erste Gruppe hört den Hilferuf. Bei Rückkehr sind Sperre und Bericht einer Zeugin zugänglich. |

- **Freiheit und Wissen.** Die unerwartete Bitte an die Botin aus den
  Modellrollen prüfen. Eine Absage verhindert keinen eigenständigen
  Rettungsversuch des Rats. Ohne Bericht müssen Rückblick, Hinweise und
  Bedienangebote mit und ohne erfolglose Suche gleich sein. Eine unbelegte
  Behauptung belegt nur die Äußerung. Bei unsicherer Prosa eine geprüfte
  Kurzfassung verwenden. Indirekte Enthüllungen bleiben ein Prüfrisiko.
- **Kollision.** Zwei Anfragen um dieselbe Winde um 18 Uhr vertauschen.
  Mit Pegelmessung und Bericht über einen blockierten Abgang priorisiert
  die Verwalterin den Abtransport. Ohne Entscheidungsgrundlage bleiben
  Winde, abhängige Folgen und Fortschritt auf 18:01 Uhr gesperrt.
- **Mira und Staffelwechsel.** Gespräch ohne Auftrag, freier Hinweis und
  Bedingung einer Begleitung aus [Szene 7b](beispielsitzung.md) vergleichen.
  Zwei spätere Begegnungen müssen eine für Mira bekannte und relevante
  Entscheidung erlebbar machen. Eine frühe Lösung der Fährfrage streicht
  überholte Suchen. Die Folgestaffel übernimmt nur Erlebtes und offene
  Verpflichtungen. Die [Papierstaffel](jona-staffel.md) ebenfalls mit früher
  Lösung prüfen. Im späteren freien Spiel ohne Antwortvorgaben fragen, an wen
  der Spieler zurückdenkt, was er bewirkt hat und was er als Nächstes will.

### Entscheidungen und Messprotokoll

Die [Schutzentscheidungen](entscheidungsspielraum.md) gelten. Lesen hält die
Uhr an. Beim Zuhören nach einer Ankündigung spätestens vor der letzten echten
Eingriffschance halten. Bewusste Abwesenheit kann den Ort kosten. Tod, Verrat
und endgültiger Verlust einer engen Bindung brauchen ausdrückliche Entscheidung.
Offen sind A76/A94, die Kennzeichnung enger Bindungen, unangekündigte Verluste
und verspätete Warnungen, Gruppenbefugnisse sowie die Fortsetzung nach einem
Eingriff. Für die Probe soll ein aktiver Eingriff eine neue Zeitfreigabe
erfordern. Berichte gelten erst ab Empfang. Sinkendes Vertrauen hebt den
Schutz nicht automatisch auf. Ungeklärte irreversible Folgen bleiben ausgesetzt.

**Vorläufige Ziele** sind höchstens 1 USD je Spielstunde, erste sinnvolle
Antwort binnen 5 s, Gesprächszug binnen 15 s und Zeitsprung binnen 45 s.
Modellfassung, Quantisierung, Kontextlänge, wirksamen Systemprompt,
Laufzeitumgebung und Hardware dokumentieren. Kaltstart und geladenes Modell
trennen. Je Szenario Zeit bis zur ersten sinnvollen Ausgabe und zum bestätigten
Abschluss als Median und 95. Perzentil, Spitzenbedarf an RAM und Grafikspeicher,
Ein- und Ausgabetokens, Ausfälle und Wiederholungen festhalten. Zahl der
Messläufe, Kostenumfang und Modellwahl sind noch offen.

Dieselbe Beispielstunde mit 20 Gesprächen, sieben Tagen Abwesenheit und einem
Bündel gleichzeitiger Folgen bei einmaliger Staffelplanung und 22 vollständigen
Neuplanungen vergleichen. Der frühere externe Rechenvergleich von 0,798 bzw.
2,814 USD ist eine Schätzung bei 2/10 USD je Million Ein-/Ausgabetokens.
Er unterstellt vier Planungsaufrufe zu je 6.000/1.200 Tokens je Planung
und 4/8/20 laufende Aufrufe je Szenario zu je 2.000/250 Tokens, ohne Ausfälle.
Lokale Mehrenergie gegenüber gleich langem Leerlauf in kWh mit dem Tarif
multiplizieren. Hardware separat ausweisen. Vorbereitung je Staffel einmal
ansetzen. Ein stärkeres Cloudmodell für das Basiswerk ist nur eine Option.
Dessen Kosten samt Wiederholungen wären auf die gespielten Stunden umzulegen.
Persönliche Anpassung und Folgestaffeln lokal prüfen. Kein automatischer
Cloudwechsel. Rohdialoge, Chronik und DIFF bleiben lokal. Ein externer
Folgeauftrag bräuchte einen vorab einsehbaren, eigens freigegebenen Auszug.

## Optionale Sprachausgabe

Für einen späteren Hörtest ist [Qwen Next](https://openrouter.ai/qwen/qwen-audio-3.1-tts-next)
(`qwen/qwen-audio-3.1-tts-next`) vorgesehen. Das Beispiel verwendet
`qwen/qwen-audio-3.1-tts-flash`. Vorher die Beschränkung auf Alibaba für
Next, Stimme `longanhuan_v3.1`, deutsche Aussprache und MP3 prüfen.
Kein stiller Modellwechsel.

Erst nach Hinweis auf mögliche persönliche Inhalte und Übertragung an
OpenRouter sowie den gewählten Anbieter und nach ausdrücklicher Aktivierung
darf der Server ausschließlich geprüften sichtbaren Erzähltext an
`POST https://openrouter.ai/api/v1/audio/speech` senden. Keine Rohdialoge,
Rollenprompts, verborgenen Sichten oder Spielstände. `OPENROUTER_API_KEY`
bleibt in der Serverumgebung. Text sofort anzeigen und bei Ausfall erhalten.
Wiedergabe, Pause und Wiederholung ändern weder Weltzeit noch Entscheidungen.
Veraltete Antworten verwerfen und keinen Schutzhalt überlesen. Zeit bis zum
ersten hörbaren Satz und Kosten je Hörstunde separat messen. Bei aktivierter
Ausgabe die Kosten in die Gesamtrechnung einbeziehen.
