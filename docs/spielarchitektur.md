# Vom Basiswerk zur persönlichen Geschichtenwelt

Zentraler Architektur- und Arbeitsplan vom 16. Dezember 2026.
Nach der [lokalen Oberfläche](../README.md#lokale-bibliothek--erster-app-prototyp)
folgen in Stufe B die Speicherung und die isolierten Autorentests.

**Eine Welt kann fortbestehen, auch wenn ihre Geschichten enden.** Der
Basisautor entwirft ein Werk, das ohne menschlichen Eingriff einen schlüssigen
Verlauf hat. Jeder Spielbeginn eröffnet eine eigene Variante. Das Ergebnis
einer früheren Geschichte zählt auch dann, wenn die nächste anderswo spielt.

## 1 · Was gespeichert wird und wer darüber entscheidet

| Bestand | Inhalt | Änderungsrecht und Lebensdauer |
| --- | --- | --- |
| Basiswerk | Kennung, Version, öffentliche Vorschau, Weltregeln, Vorgeschichte, tatsächliche Geheimnisse, Ensemble, Ausgangsbeziehungen, Referenzpläne, mögliche Schlüsse | Basisautor legt geprüfte Fassungen vor. Eine veröffentlichte Fassung bleibt für bestehende Spiele erhalten. |
| Seed | Verweis auf genaue Werkfassung, individueller Anfang, gesteuerte Figur, freigegebene Ergänzungen, Startzeit, Sichten und anfängliche Planfassung | Einmal pro Spielstart prüfen und unveränderlich aufbewahren. Gleiche Wahl darf mehrere Instanzen erzeugen. Wiederholen desselben abgebrochenen Startauftrags erzeugt höchstens eine. |
| Instanz | Eigene Kennung, Seed, Chronik, aktueller Plan, Fortsetzung, Geschichtenarchiv | Nur bestätigte Schritte dieser Instanz ändern sie. Weiterführende Geschichten teilen deren Welt und Zeit. |
| DIFF | Geordnete bestätigte Schritte einschließlich genau einer Chronik, Planwechseln, offenen Handlungen und Haltepunkten | Auch planmäßig eingetretene Ereignisse erfassen. Laden rekonstruiert aus Seed und DIFF ohne neue Modellentscheidung. |
| Testzweig | Herkunft, Version, Zeitpunkt mit Reihenfolge, Perspektive, angenommene Vorgeschichte und eigener DIFF | Isoliert. Verwerfen oder erneut vom Ausgangspunkt starten. Keine Rückübernahme in laufende Spiele. |
| Persönliche Ideen | Ausgewählte oder vorgeschlagene Skizzen samt Verwendungszweck und optionaler Herkunft | Lokal beim Spieler, getrennt von Kanon und DIFF. Nur gezielt ausgewählte Inhalte gelangen in die Planung. |

Der Seed aus [ADR 0005](adr/0005-spielstand.md) kann unveränderte Werkteile
referenzieren. Aufbewahrung muss auch bei einer neuen Werkfassung funktionieren.
Fehlt die benötigte Fassung, mit verständlicher Diagnose anhalten. Niemals
unbemerkt die neueste einsetzen. Bestehende Spielstände bleiben unangetastet.

### Geschichte, Staffel, Episode

Die Welt trägt Kräfte und langfristige Entwicklungen. Innerhalb einer Instanz
können mehrere Geschichten gleichzeitig dieselben Menschen und Orte betreffen.
Jede Geschichte hat eine eigene Frage, Versprechen, mögliche Ausgänge und
einen Abschluss. Eine Staffel bündelt Episoden um einen Teilkonflikt. Ein
Ereignis kann mehrere Bögen betreffen und wird dafür nur einmal verbucht.

Der Basisautor kennt den möglichen Schluss von Anfang an. Die erste Staffel
enthält konkret spielbare Episoden samt Fristen, Alternativen und Folgen.
Für die zweite genügen Schlüsselereignisse und Eintrittsbedingungen, für
die dritte eine Richtung. Diese Planungstiefe ist ein Richtwert. Ein
Einakter darf enden. Jede tatsächlich benötigte Folgestaffel wird aus
dem erreichten Zustand geplant. Unmöglich gewordene Folgen fallen weg.

## 2 · Übernahme und eigener Einstieg

Der [Spielstart](spielstart.md) bietet Übernahme, eigene Figur, gezielten
Vorschlag und Überraschung. Für jedes Ensemblemitglied bereitet der Autor
Alter und Lebensphase, Selbstbild, feste und offene Biografie, Wissen mit
Quellen, Irrtümer, Mittel, Grenzen, Beziehungen in beiden Richtungen,
Termine, autonome Vorhaben, persönlichen Einstieg und erste freie Situation
vor. Die Vorschau zeigt nur öffentlich freigegebene Angaben. Wer durch
Übernahme einer Eingeweihten Geheimnisse erfahren würde, sieht vor der
Wahl einen spoilerfreien Hinweis. Erst danach wird deren Wissen zugänglich.

Ab der Übernahme hat ausschließlich der Spieler die Entscheidungshoheit
über diese Figur. Frühere Zusagen bleiben bestehen. Die Figur kann sie
brechen, sofern der Spieler das entscheidet und die Folgen trägt. Künftige
Referenzhandlungen werden neu geprüft. Alle anderen handeln weiter, auch
die Person, die in einer anderen Variante Hauptfigur war. Neue Spielfiguren
erhalten ein plausibles eigenes Anliegen, Zugang zu bestehenden Menschen
und Gelegenheiten. Sie verdrängen niemanden. Begegnungen sind Angebote.

**Gegenprobe Buchhandlung.** Im [Figurenbuch](jona-figuren.md) gehört Jona
zum Ensemble. Die [Chatprobe um 7:21](jona-datenmodell.md) ist eine mögliche
Vorgeschichte, keine Pflichtszene. Ohne Jonas Anruf gibt es kein laufendes
Telefonat. Ein Test aus Hannahs Sicht am belegten Schnitt enthält nur das,
was sie hören konnte. Eine neu eingeführte Journalistin braucht eine Quelle
für die Vermisstenmeldung. Der Perspektivwechsel mitten im regulären Spiel
bleibt als spätere Option offen. Ein Testzweig darf ihn sofort erproben.

## 3 · Wer einen Spielzug verantwortet

1. **Eingabe einordnen.** Bedienwunsch, freie Rede, biografische Ergänzung,
   Handlungsversuch, Zuhören und Ideenwunsch trennen. Bei folgenreicher
   Mehrdeutigkeit die eine offene Frage stellen. Keine Spielzeit durch
   Nachfragen, Tippdauer, Rückblick oder das Schließen der App.
2. **Betroffene ermitteln.** Aus Ort, Zeit, Beziehungen, Fristen und
   Wissenswegen die Beteiligten bestimmen. Jede Figur entscheidet aus ihrer
   Sicht. Nur tatsächlich empfangene Informationen begründen ihr Wissen.
3. **Kanonwächter prüfen lassen.** Identitäten, Version, Ursachen, Zeit,
   Mittel, Gelegenheit, Wissen, Weltgesetze und Schutzentscheidungen prüfen.
   Eine unmögliche behauptete Wirkung verwerfen. Ein plausibler Versuch
   kann Folgen haben. Zulässige Erfolge bleiben auch dann gültig, wenn
   das geplante Finale entfällt.
4. **Dramaturgischen Story Guard einsetzen.** Abhängige Möglichkeiten
   markieren, Bedingungen neu bewerten, entfallene Szenen samt Grund
   sperren und offene Versprechen prüfen. Der Guard darf Vorschläge zur
   Zukunft machen. Er hat kein Vetorecht über ein zulässiges Ergebnis und
   schreibt weder Geschichte noch Figurenwissen um.
5. **Bestätigen und erzählen.** Den geprüften Schritt samt unmittelbaren
   Folgen und ungültig gewordenen Plänen zusammen sichern. Eine größere
   Neuplanung darf später folgen. Bis dahin überholte Szenen nicht ausführen.
   Bei Konflikt mit neuerem Stand erneut prüfen. Ein erneuter Versuch darf
   bereits bestätigte Ereignisse nicht verdoppeln. Regie und Erzähler erhalten
   nur freigegebene Wahrnehmungen. Ein Ausfall erzeugt weder Ablehnung noch
   zusätzliche Handlung. Siehe [Modellrollen](modellrollen.md).

| Tatsächliche Wirkung | Kleinster nötiger Planungsauftrag |
| --- | --- |
| 0 · Neue Beobachtung ohne betroffene Zukunft | Kenntnis und Quelle sichern |
| 1 · Andere Reaktion innerhalb der Szene | Nächste Wahrnehmung anpassen |
| 2 · Zweck der Episode entfällt | Alternativen der betroffenen Episode prüfen |
| 3 · Mehrere Episoden verlieren ihre Voraussetzung | Abhängige Staffelabschnitte neu planen |
| 4 · Zentrale Frage beantwortet oder Weltordnung verändert | Abschluss prüfen, bei Bedarf neuen Autorenauftrag vorbereiten |

Die Stufen folgen den Auswirkungen, nicht der Länge der Eingabe. Bei früher
Rettung Lottes scheiden ihre späteren Botengänge im Archiv aus. Bleibt
die Gefahr für das Haus bestehen, hat sie eine eigene Ursache. Ist auch
diese behoben, entfallen die Rettungsszenen vollständig. Ein erneuter
externer Autorenauftrag braucht die Freigabe des konkret gezeigten Auszugs.

## 4 · Mitgestalten, Bekanntschaften und Bündnisse

**Empfohlener Standard ist Mitgestalten.** Plausible persönliche Kontakte
und bisher freie biografische Details dürfen ergänzt werden. Optional kann
die App auf Begegnungen innerhalb des Vorhandenen beschränken oder weitergehende
Weltvorschläge zum gemeinsamen Erzählen erlauben. Keine Einstellung verleiht
Verfügungsgewalt über fremde Zusagen oder bereits erlebte Tatsachen.

„Ich kenne Matthias“ kann in einer Rede eine Behauptung sein. Erst ein
eindeutiger Mitautorenvorschlag und die Prüfung auf Widersprüche begründen
einen biografischen Fakt. Die heutige Festlegung einer schon früher
bestehenden Bekanntschaft wird mit Quelle und Geltungszeit eingeordnet.
Kein früheres Gespräch erhält dadurch nachträglich eine neue Information.
Widerspricht sie der Chronik, bleiben Korrektur des Vorschlags oder eine
bewusst abweichende neue Variante möglich.

Der Figurenautor prüft zuerst, ob die Person bereits existiert. Eine
Erwähnung darf vorläufig bleiben. Eine neugierige Hannah kann nachfragen,
ein eiliger Emil schweigen. Beim Kontakt werden nötige Angaben vertieft,
bei Beteiligung Ziele und Pläne, bei dauerhafter Bedeutung ein eigener
Bogen. Keine Pflichtbefragung. Verweigerte Auskünfte bleiben offen.
Bekannte der Nebenfiguren entstehen nach denselben Regeln. Ein ruhender
Kontakt bleibt auffindbar. Vor einer Rückkehr fällige Verpflichtungen
und belegte Entwicklungen seit der letzten Begegnung abgleichen.

Eine Einladung löst keine Mitgliedschaft aus. Für ein kurzes gemeinsames
Vorhaben genügen die konkreten Zusagen mit Aufgabe, Dauer und Bedingungen.
Eine eigenständig handelnde Gruppe wird als Wesen mit Zweck, Mitgliedern,
gerichteten Bindungen, Entscheidungsbefugnissen, Mitteln, Informationswegen
und Auflösungsbedingungen geführt. Eintritt, Austritt, neue Leitung und
Ende sind Ereignisse. Eine Gruppe kann über Staffeln fortbestehen, selbst
wenn ihre Gründerin geht. Nach Auflösung bleiben Geschichte und unerledigte
Zusagen erhalten. Gemeinsames Wissen braucht eine tatsächliche Weitergabe.

## 5 · Abschluss, Epilog und Folgegeschichte

| Übergang | Voraussetzung und Ergebnis |
| --- | --- |
| Vorbereitet → aktiv | Ein passender Anlass erreicht Beteiligte. Individuelle Ziele werden wirksam. |
| Aktiv → aufgelöst | Zentrale Frage durch tatsächliche Ereignisse beantwortet, auch bei Scheitern oder Kompromiss. Versprechen als erfüllt, gebrochen oder begründet offen einordnen. |
| Aufgelöst → Epilog | Bleibende Folgen und Beziehungen aus der gewählten Sicht zeigen. Größere Zeitsprünge nur nach bewusster Zeitfreigabe und Prüfung aller Zwischenfristen. |
| Epilog → abgeschlossen | Nachklang erlebt oder übersprungen. Ausgang, Belege, offene Bindungen und ausgeschlossene Entwicklungen im Geschichtenarchiv festhalten. Der Alltag geht weiter. |

Abkehr einer Figur, Spielpause und Abschluss unterscheiden. Die Aufgabe
einer Suche kann andere weitersuchen lassen. Ein abgeschlossener Bogen
benötigt weder eine neue Bedrohung noch eine nächste Staffel.

„Was wurde aus Lotte?“ erhält zuerst eine Antwort aus der aktuellen Sicht.
Bei fehlender Nachricht bleibt eine Wissenslücke. Ein Anruf ist ein eigener
Versuch. Erst ein gewünschter größerer Bogen mit erreichbarem Anlass und
eigener Frage begründet einen neuen Geschichtenauftrag. Eine Fortsetzung
in derselben Instanz übernimmt die erreichte Welt. Eine alternative
Vergangenheit bekommt einen getrennten Zweig. Ein unabhängiges Werk braucht
seine eigene Ausgangslage. Erlebte Erfolge bleiben in der Herkunft erhalten.

## 6 · Persönliches Ideenregal

Beim Start stehen laufende Instanzen, abgeschlossene Geschichten,
persönliche Ideen und neue Werke getrennt zur Wahl. Fortsetzen lädt direkt
den bestätigten Stand. Die Anzeige des Regals löst keine Autorengenerierung aus.

- Ausdrückliches Merken hat Vorrang. Als Voreinstellung automatische
  Vorschläge erst nach Aktivierung sammeln. Der Guard kann dann einen
  kurzen Titel und Anreißer aus sichtbaren Interessen ableiten. Kein
  Rohdialog, keine versteckten Lösungen und keine übernommenen privaten
  Angaben anderer Personen. Ähnliche Ideen zusammenführen oder zur
  Zusammenführung anbieten. Eine passende Handlung bleibt im laufenden Spiel.
- Je Idee Kennung, Skizze, Herkunft manuell oder vorgeschlagen, Art,
  optionalen Bezug auf Werk, Instanz und Zeitpunkt sowie Favorit führen.
  Arten sind Fortsetzung, Nebengeschichte, Perspektive, Alternative,
  neues Werk und freies Motiv. Die Skizze bleibt privat und lokal.
- Bearbeiten, kombinieren, favorisieren, verwerfen, löschen und Sammlung
  abschalten sind Bedienvorgänge. Löschen entfernt die lokale Notiz samt
  Vorschau. Bereits bestätigte Weltgeschichte bleibt erhalten. Bei fehlender
  Herkunft nur eine eigenständige Bearbeitung anbieten.
- Auswahl öffnet eine Vorschau. Erst nach Wahl von Ziel und Umfang erhält
  der Basisautor einen Auftrag. Vorher Quellen, Widersprüche und mögliche
  Spoiler anzeigen. Fremde Instanzen erhalten keine persönlichen Daten.
  Externe Verarbeitung erfordert eine getrennte, konkrete Freigabe.

**Papierprobe.** „Musik erschafft ganze Welten“ kann in Jonas Werk eine
Vermutung bleiben. Auf Wunsch steht beim nächsten Start eine neue Fantasyidee
im Regal. Ihr Öffnen ändert weder die Kammer noch Lottes Aufenthaltsort.

## 7 · Drei Ansichten für dieselbe Instanz

Die Spieleransicht zeigt die freigegebene Geschichte. Die Autorenansicht
erklärt mögliche Verläufe und ermöglicht isolierte Episodentests. Die
[Developeransicht](developeransicht.md) zeigt den technischen Ablauf und
die Kosten eines tatsächlichen Laufs. Alle drei beziehen sich auf einen
eindeutigen Stand. Berechtigungen und ausgelieferte Daten bleiben getrennt.
Die Diagnose ist lesend und verändert weder den Kanon noch Modellkontexte.

## 8 · Bauentscheidung und Abnahme

**Aktueller Stand.** Die lokale App bietet das vorbereitete Werk
„Die vergessenen Wege“, ein eigenes Regal und simulierte Prologe.
Keine Migration, kein Zugriff auf laufende Spielstände, keine externe
Übermittlung. Keine fest verdrahteten Reaktionen für die Buchhandlung.

| Reihenfolge | Lieferumfang | Nachweis |
| --- | --- | --- |
| A · Lokale Oberfläche | Regal, Werkvorschau, Jona und Hannah als zwei erste Übernahmen, eigene Figur, Bogen und Prüfung. Getrennte Spieler-, Autoren- und Developeransicht mit gekennzeichneten Beispieldaten. | Drei Starts mit demselben Werk erzeugen getrennte Varianten. Spielerdaten enthalten keine verborgenen Plan- oder Diagnosefelder, auch nicht im ausgelieferten Antwortobjekt. |
| B · Speichern und Testen | Versionierte Ausgangslage, DIFF, Laden, Episoden- und Zeitwahl, Perspektive und wiederholbarer Rückblick. | Derselbe Schnitt vor und nach Elisabeths Bitte bleibt unterscheidbar. Laden dupliziert keine Wirkung. Testen verändert kein Original. |
| C · Freies Spiel | Lokales Modell hinter derselben Rollentrennung, eigene Kontakte, Absprachen, Zeitfortschreibung und Neuplanung. | Unerwarteter Eingriff, Verweigerung, Zuhören und Zeitsprung ohne Stichwortreaktionen. Keine vorweggenommene Zusage, keine Wissensübertragung ohne Quelle. |
| D · Abschluss und Neustart | Epilog, Archiv, manuelle und optionale automatische Ideen, Anschlussauftrag. | Frühe Lösung bleibt gültig. Notiz überlebt Neustart, Löschen verändert die Chronik nicht. Eine Alternative verändert ihre Herkunft nicht. |

**Stufe A** nutzt FastAPI und eine Weboberfläche ohne Build-Schritt.
[ADR 0006](adr/0006-lokale-bibliothek.md) legt die Projektstruktur fest.

**Stufe B** hat mit der bestandenen [Speicherprobe](pruefplan.md) begonnen.
Das Regal bewahrt die Werkfassung und den Einstieg bis zum Prolog lokal auf
([ADR 0007](adr/0007-regal.md)). Das [Journal](adr/0008-journal-und-testzweige.md)
speichert bestätigte Schritte. Die Autorenansicht bietet Testzweige für die
belegten Schnitte der ersten Episode aus J1 mit Rückblick aus Jonas oder
Hannahs Perspektive. Für spätere Episoden fehlen geprüfte Übergänge.
Vor dem ersten freien Spielzug sind die genaue
Spielzeit, gleichzeitige Schritte und zusätzliche Plandaten außerhalb
des geschlossenen Schemas zu klären. Das [Datenmodell](jona-datenmodell.md)
benennt die Lücken. Insbesondere kennt der bisherige Fadentyp keine Ebene
„Geschichte“. Vorschlag für die erste Fassung ist ein eigener Geschichtenplan
mit Verweisen auf Fäden. Änderungen des Kanons erfordern ADR und Migration.

**Vor C** lokale Modellevaluation durchführen. Deutsche Sprache,
Rollentreue, Wissensgrenzen, strukturierte Ausgaben, Wartezeiten und
Kosten getrennt bewerten. Offene [Schutzregeln](entscheidungsspielraum.md)
klären. Vorschlag für A76 und A94 ist eine konkrete Referenzauflösung
mit entfallenden verhinderten Verlusten. Enge Bindungen explizit festhalten,
Schutz nie allein durch sinkendes Vertrauen löschen. Für unangekündigte
Verluste bei reinem Zuhören und verspätete Nachrichten bleibt eine
Entscheidung nötig. Bis dahin keine automatischen irreversiblen Folgen
in ungeklärten Fällen. Kein Hinweis darf ein Geheimnis verraten.

**Vor D** die Voreinstellung zur Ideensammlung und die Grenzen automatischer
Vorschläge prüfen. Stimmen, Cloudbetrieb und ein Wechsel der Spielfigur
im selben laufenden Spiel sind für A bis D entbehrlich.
