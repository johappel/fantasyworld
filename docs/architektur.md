# Architektur vor dem nächsten Prototyp

**Stand 16. Dezember 2026.** Der erste App-Prototyp umfasst
[Stufe A](spielarchitektur.md#8--bauentscheidung-und-abnahme).
Offline-Speichertest und lokale Modellevaluation bleiben offen. Grundlage sind
[Idee](idee.md), [Beispielsitzung](beispielsitzung.md), [Weltmodell](weltmodell.md)
und die Auswertung der drei Prototypen. Das [Schema](../canon/schema/kanon.schema.json)
bleibt für bestehende Daten verbindlich. Die folgenden Begriffe beschreiben
Verantwortlichkeiten. Noch ist offen, welche davon neue Datenstrukturen brauchen.

## Zielbild und nächster Bauabschnitt

Der [Architekturabschluss für die App](spielarchitektur.md) führt die
Entscheidungen vom 16. Dezember zusammen. Er präzisiert ältere Entwürfe
zu Seed, Rollen und Fortsetzung. Dort stehen auch die Grenzen der ersten
App-Fassung und ihre Abnahmekriterien.

Die [Developeransicht](developeransicht.md) verknüpft jeden Spielzug mit
Datenstand, Prüfungen, Modellaufrufen, Verbrauch und Kosten. Sie ist ab
dem ersten Bauabschnitt eingeplant.

## Spielstart

Die [Spezifikation für den Spielstart](spielstart.md) trennt den wiederverwendbaren
Werkbestand von der individuellen Spielinstanz. Ensemble, erste Staffel
und mögliche Abschlüsse liegen vor der Figurenwahl vor. Nach Bestätigung
werden die betroffenen Pläne angepasst und die Ausgangslage geprüft.

Für [Jona und die Buchhandlung](jona-spieltest.md) sind die Pflichtangaben,
die vollständige Autorenansicht und der freie Testeinstieg mit Rückblick festgelegt.

## Modellbetrieb

**Variante zur Prüfung.** Ein stärkeres Cloudmodell entwirft einmalig das
Basiswerk. Die persönliche Anpassung soll lokal möglich sein. Vor Spielbeginn
werden Ausgangsfakten, Referenzverlauf und Alternativen getrennt geprüft
und versioniert. Die Cloud hat keinen direkten Schreibzugriff auf den Kanon.
Laden und Weiterspielen benötigen nach Übernahme des Seeds keinen Cloudzugriff.

Für alle [Rollen](modellrollen.md) im laufenden Spiel ist
[PipSqueak 3 über Ollama](https://ollama.com/coolc4228/pipsqueak3)
der erste lokale Kandidat. Dazu zählen auch Planänderungen und der Entwurf
der Folgestaffel aus dem tatsächlichen Spielstand. Die Rollen erhalten
getrennte Kontexte. Spielereingaben, Chronik und DIFF bleiben lokal.
Ein automatischer Wechsel zur Cloud ist ausgeschlossen.

Der Anbieter beschreibt ein experimentelles Dialog- und Rollenspielmodell
auf Basis von Qwen3 8B mit eigenem Persönlichkeitsprompt. Für die
[lokale Messung](architektur-gegenproben.md) die genaue Modellfassung und
den wirksamen Systemprompt festhalten. Prüfen, ob der Modellcharakter
Figurenstimmen überlagert oder bei der Absichtsdeutung Handlungen hinzuerfindet.
Die Eignung für deutsche Dialoge und strukturierte Vorschläge ist offen.

## Optionale Sprachausgabe über OpenRouter

Für den Hörmodus ist [Qwen-Audio-3.1-TTS Next](https://openrouter.ai/qwen/qwen-audio-3.1-tts-next)
mit der Kennung `qwen/qwen-audio-3.1-tts-next` vorgesehen. Das vorgelegte
Beispiel verwendet [Flash](https://openrouter.ai/qwen/qwen-audio-3.1-tts-flash)
(`qwen/qwen-audio-3.1-tts-flash`). Vor einem Hörtest die Verfügbarkeit
der Beispielstimme `longanhuan_v3.1`, deutsche Aussprache, MP3-Ausgabe und
die Beschränkung auf Alibaba für Next prüfen. Kein stiller Modellwechsel.

1. Erst nach ausdrücklicher Aktivierung der externen Sprachausgabe sendet
   der Server den geprüften, sichtbaren Erzählabschnitt an
   `POST https://openrouter.ai/api/v1/audio/speech`. Auch dieser Text kann
   persönliche Inhalte enthalten. Vor Aktivierung auf die Übertragung an
   OpenRouter und den ausgewählten Anbieter hinweisen. Keine Rohdialoge,
   Rollenprompts, verborgenen Sichten oder Spielstände übertragen.
   `OPENROUTER_API_KEY` bleibt ausschließlich in der Serverumgebung.
2. Der bestätigte Text ist sofort lesbar. Wiedergabe, Pause, Wiederholung
   und Ausfälle ändern weder Weltzeit noch Entscheidungen. Bei einem
   Szenenwechsel veraltete Audioantworten verwerfen. Vor einem Schutzhalt
   keine Fortsetzung vorauslesen. Bei Ausfall bleibt der Text verfügbar.
3. Zeit bis zum ersten hörbaren Satz und Kosten je Hörstunde separat messen
   und bei aktiviertem Hörmodus in die Gesamtkosten einbeziehen. Die
   bestehende Modellrechnung enthält keine Sprachsynthese.

## Was bleibt, was darf sich ändern?

| Ebene | Vorbereitet | Individuell veränderlich |
| --- | --- | --- |
| Welt und ewiger Bogen | Naturgesetze, Ausgangslage, große Kräfte | Machtverhältnisse und dauerhafte Spuren |
| Geschichte | Zentrale Frage, mögliche Schlüsse und Epilog | Dauer, Zahl der Staffeln, tatsächliches Ergebnis und Anschluss |
| Staffel | Grundkonflikt, mögliche Enden, Abhängigkeiten über Episoden hinweg | Bündnisse, Rollen, erreichbare Enden |
| Episode | Dramatische Frage, Verlauf ohne Eingriff, Fristen, Wendepunkte | Ursachenketten, Verlauf, Verluste und Auflösung |
| Persönliche Geschichte | Ausgangsbeziehungen und Interessen | Wissen, Vertrauen, Versprechen, selbst gewählte Vorhaben |
| Szene | Aktuelle Lage und wahrnehmbare Anlässe | Gespräch, freie Absicht, Reaktion und unmittelbare Folge |

Der Seed bezeichnet die geprüfte Ausgangslage einer Instanz mit Verweis
auf die genaue Werkfassung, Figurenwahl und bestätigte Ergänzungen.
Bewahre es zusammen mit seiner Kennung auf. Eine Zufallszahl allein genügt
nicht, um generierte Texte oder Pläne zuverlässig wiederherzustellen.

## Ablauf, den der Entwurf erklären muss

1. **Vorbereiten.** Für jeden Bogen den Verlauf ohne Eingriff festlegen. Jede
   Möglichkeit nennt Ursachen, Voraussetzungen, Zeitfenster, Betroffene, Wirkung,
   Gegenwirkung und spätere Abhängigkeiten. Festlegen, ob Eintritt, Wirkung oder
   nur die dramaturgische Frage verbindlich ist. Alternativen dürfen einander ausschließen.
2. **Auslösen.** Spielzeit, Jahreszeit, eine Handlung oder der Ablauf einer Frist
   machen Ereignisse möglich. Bestimme Betroffene auch über Beziehungen und Orte.
   Eine Lesepause ist keine Zustimmung und verbraucht für sich keine Spielzeit.
3. **Reagieren.** Betroffene Figuren beurteilen die Lage aus ihrer Sicht. Das
   Modell darf eine neue Absicht oder einen geänderten Plan begründen. Prüfe,
   was die Figur wissen und mit ihren Mitteln am Ort tatsächlich tun kann.
   Für freie Spielerhandlungen Absicht, Versuch und Ergebnis getrennt behandeln.
   Bei folgenreicher Mehrdeutigkeit nachfragen.
4. **Festschreiben.** Nur eingetretene Ereignisse samt Ursachen in die Chronik
   übernehmen. Zustandsänderung und Folgen gemeinsam prüfen. Abhängige Pläne
   neu bewerten, unmögliche Varianten ausschließen. Keine frühere Entscheidung
   nachträglich umdeuten. Der individuelle DIFF muss mit der zugehörigen
   Ausgangsversion denselben Spielstand ergeben, auch ohne erneuten Modellaufruf.
5. **Erzählen.** Die Regie wählt für den Spieler erkennbare Entwicklungen.
   Auf genaueres Hinhören folgt etwa eine konkrete Information, eine Reaktion
   oder ein nachvollziehbares Hindernis. Ruhe bleibt möglich. Bei Zeitsprüngen
   die wichtigsten sichtbaren Veränderungen und offenen Möglichkeiten aufgreifen.
6. **Weiterführen.** Spätere Ereignisse fragen die aktuelle Lage und relevante
   Vorgeschichte ab. In die nächste Staffel gehen gültige Tatsachen, offene
   Verpflichtungen, Beziehungen und ungelöste Konflikte ein. Verworfene
   Alternativen dürfen nicht als Erinnerungen zurückkehren.

## Gemeinsame Papierprobe

Hypothese für die Architekturprüfung, keine Festlegung über Kolmsfurt.
Ein Dorf ist gefährdet. Im Staffelfinale könnte Hilfe aus dem Dorf eintreffen.
Die zentrale Frage des Finales bleibt in allen Durchläufen gleich.

| Früherer Verlauf | Was später gilt | Woran die Prüfung scheitern würde |
| --- | --- | --- |
| Dorf gerettet, Vertrauen gewachsen | Die Gemeinschaft kann helfen, wenn sie den Hilferuf erhält und rechtzeitig anreisen kann. | Ein einzelnes Rettungsmerkmal garantiert Hilfe. |
| Dorf gerettet, Bewohner erpresst | Die Bewohner können verweigern oder Bedingungen stellen. | Beide Rettungswege liefern dieselbe Zusage ohne Begründung. |
| Dorf teilweise zerstört | Nur tatsächlich erreichbare Gruppen und Mittel stehen bereit. | Verlorene Mittel erscheinen im Finale wieder. |
| Dorf vernichtet | Keine organisierte Dorfhilfe. Einzelne Überlebende brauchen eine belegte eigene Geschichte. | Eine erfundene Ersatzgruppe gleicht den Verlust automatisch aus. |
| Protagonist bleibt fern | Der vorbereitete Verlauf und eigenständige Reaktionen entscheiden über die Weltlage. | Die Welt wartet unbegrenzt oder der Spieler erhält Wissen ohne Quelle. |

Am 13. Dezember 2026 hat der Projektverantwortliche die
[Grenzen für Abwesenheit, persönliche Folgen und Zuhören](entscheidungsspielraum.md)
festgelegt. Bei bewusst gewählter Abwesenheit darf das Dorf aus ausreichenden
Weltursachen auch ohne Warnung verloren gehen. Tod, Verrat und der endgültige
Verlust einer engen Bindung erfordern eine ausdrückliche Entscheidung. Nähe und
Vertrauen dürfen sich eigenständig ändern. Beim Zuhören hält die Handlung vor
einem angekündigten dauerhaften Verlust an der letzten echten Eingriffschance an.
Ob eine solche Chance besteht, ist für jede Folge einzeln zu prüfen. Kann der
Protagonist den Verlust des Ortes nicht verhindern, kann er unter Umständen
noch die Versorgung der Bewohner sichern.

## Arbeitsplan für die Architekturphase

Die drei Entscheidungen in A sind getroffen. Die Auslegung von A76 und A94 sowie
die genaue Abgrenzung enger Bindungen bleiben Vorschläge. Für B bis D liegen
[Staffelverläufe, Ereignisablauf und Schemaabgleich](architektur-papierprobe.md)
als gemeinsam geprüfter Papierentwurf vor. Der [Speichervertrag aus E](adr/0005-spielstand.md)
ist mit A bis D auf Papier abgeglichen. Die [Modellrollen aus F](modellrollen.md)
sind an beiden Läufen aus E geprüft. Für G liegen die
[Gegenproben, Lesetexte und Kostenrechnung](architektur-gegenproben.md) vor.
Für [H](architektur-review.md) liegt die Entscheidungsvorlage vor.
Der begrenzte Offline-Test und die lokale Modellevaluation sind freigegeben.
**Der Orchestrator trägt für alle Pakete die Gesamtverantwortung.**
Die zweite Spalte schlägt vor, wer das Ergebnis erarbeitet. Der Orchestrator
delegiert sämtliche Programmierarbeit gemäß [AGENTS.md](../AGENTS.md).
In dieser Phase gibt es weiterhin keinen Programmierauftrag.
Ein Paket ist erst abgeschlossen, wenn sein Ergebnis vorliegt und im Hauptthread
gegen die anderen Ergebnisse geprüft wurde.

| Paket | Vorgeschlagene Ausführung | Voraussetzung | Erwartetes Ergebnis |
| --- | --- | --- | --- |
| A | ASTRA mit Projektverantwortlichem | keine | Festlegen, welche Bögen, Rollen, Verluste und Spielerentscheidungen geschützt sind. Grenzfälle für Abwesenheit und reines Zuhören entscheiden. |
| B | Sol | A | Einen konkreten Staffel- und Episodenplan auf Papier ausarbeiten, einschließlich Referenzverlauf, früher Verzweigung, später Einlösung und Übergang zur Folgestaffel. |
| C | Sol | A | Ereignisablauf für Fristen, gleichzeitige Auslöser, konkurrierende Ziele und Kettenreaktionen beschreiben. Abbruchbedingungen und Umgang mit unmöglichen Folgeereignissen angeben. |
| D | Luna | A | Alle acht Bausteine mit Schema und Beispielen abgleichen. Je Anforderung vorhandene Felder, Lücken und Belegstellen zurückgeben. Keine Schemaänderung. |
| E | ASTRA | B–D | Vertrag für Seed, Chronik, DIFF, Versionierung, Speicherstand und Wiederherstellung festlegen. Datenhoheit und Konfliktregeln klären. Bei Bedarf ADR und Migrationskonzept entwerfen. |
| F | Sol | E | Eingaben, erlaubte Vorschläge, sichtbares Wissen, Prüfungen und Fehlerfälle je Modellrolle beschreiben. Eine unerwartete freie Handlung vollständig durchspielen. |
| G | Luna, danach ASTRA | E, F | Unabhängige Gegenproben, Kostenrechnung und Grenzen der Lösung dokumentieren. Keine Schätzung als Messwert ausgeben. |
| H | ASTRA mit Projektverantwortlichem | G | Offene Widersprüche bewerten, Entscheidungen dokumentieren und den kleinstmöglichen nächsten Prüfauftrag zur Freigabe vorlegen. |

B, C und D können parallel laufen. Der Orchestrator vergibt Aufträge direkt
oder stellt dem Projektverantwortlichen einen kopierfertigen Prompt zur
Weitergabe bereit. Bei manueller Übergabe nennt er auch die benötigten
Unterlagen und das erwartete Rückgabeformat. Der Prompt muss ohne Zugriff
auf den Chatverlauf verständlich sein.

> **Auftrag** Paket und zu beantwortende Frage.
> **Grundlage** Version, relevante Dateien, getroffene Entscheidungen und Annahmen.
> **Grenzen** Erlaubte Dateien, ausgeschlossene Arbeiten, kein Prototyp.
> **Rückgabe** Ergebnis mit Belegstellen, Gegenbeispiel, offenen Fragen und betroffenen Nachbarpaketen.
> **Abnahme** Konkreter Prüffall und erwartetes beobachtbares Ergebnis.

## Nachweise für den Spielbetrieb

Die folgende Liste gilt für den vollständigen Spielbetrieb. Der
[gestufte Bauvorschlag](spielarchitektur.md) trennt davon die frühere
Erprobung der lokalen Oberfläche. Der Bauauftrag umfasst diese erste Stufe.

- [x] Die [Papierprobe](architektur-papierprobe.md) enthält für jeden Pfad Ursache, Wissensträger, Zeitpunkt,
  Änderung, ausgeschlossene Zukunft und sichtbare Folge bis ins Finale.
- [ ] Mindestens ein unerwarteter Eingriff, eine Verweigerung, reines Zuhören und
  ein längerer Zeitsprung funktionieren ohne eigens programmierte Einzelantwort.
- [x] Die Folge „umsehen → genauer hinhören → sieben Tage warten → hmm → umsehen“
  wurde auf Informationsgewinn, Kontinuität und Handlungsmöglichkeiten geprüft.
  Der Projektverantwortliche hat den Lesefluss der [fünf Texte](architektur-gegenproben.md) positiv bewertet.
- [x] Ein Beispielspielstand lässt sich auf Papier aus Ausgangsversion und DIFF
  rekonstruieren. Doppelte Ereignisse, widersprüchliche Änderungen und abweichende
  Seed-Versionen haben eine definierte Behandlung.
- [x] [Vorläufige Ziele für Kosten und Wartezeit](architektur-gegenproben.md) sind vereinbart. Die Messung steht aus. Szenarien für
  Gespräch, Abwesenheit und viele gleichzeitige Folgen trennen Vorbereitung,
  laufende Aufrufe, Ein- und Ausgabetokens, Wiederholungen und Ausfallbetrieb.
  Der Vergleich mit vollständiger Neugenerierung weist Annahmen und Preise aus.
- [ ] Der Projektverantwortliche hat die Architekturentscheidungen, verbleibende
  Risiken und einen begrenzten Auftrag mit Erfolgskriterien ausdrücklich freigegeben.

**Fortsetzung am 16. Dezember.** Aus dem [Spielerlebnis-Review](spielerlebnis-review.md)
folgt der [Arbeitsplan für den Basisautor](basisautor.md). Die Papierstaffel
liefert Vergleichsmaterial für die lokale Modellevaluation. Die beiden
[technischen Prüfungen](architektur-review.md) bleiben offen.
