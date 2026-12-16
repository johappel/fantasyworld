# Jona · Vom Autorenplan zum prüfbaren Einstieg

Fachentwurf J1, 16. Dezember 2026. Grundlage sind [Spieltest](jona-spieltest.md),
[Kanon 0.3](../canon/schema/kanon.schema.json) und [ADR 0005](adr/0005-spielstand.md).
Die Kürzel dienen der Papierprüfung. Sie sind keine neuen Schemafelder.

## Welche Daten gehören wohin?

| Bestand | Was heute passt | Was zusätzlich gebraucht wird |
| --- | --- | --- |
| Welt | Haus, Personen, Flügel und Orte als `wesen`, Verbindungen als `beziehungen` | Im Weltentwurf Herkunft und Gültigkeit jeder Ortsfassung, eindeutige Identitäten selbst bei gleichem Namen, Regeln und Grenzen des Übergangs |
| Figuren | `sichten` mit Träger, `antriebe`, `vermoegen`, gerichtete Beziehungen | Im bestätigten Bogen Quelle und Freigabe je Angabe, ausdrücklich offen getrennt von ergänzbar. Spielerpräferenzen bleiben außerhalb des Figurenwissens. |
| Dramaturgie | `faeden` mit Ebene, übergeordnetem Faden, Kurve und Versprechen, `karten` mit Bedingungen und Zeitfenster | Im Plan beliebig viele Verweise zwischen einem Vorgang und betroffenen Bögen, Geheimnis, Hinweis, Empfänger, Alternativen, Ausschlussgrund und letzter Eingriffschance |
| Verlauf | `ereignisse` mit Ort, Zeit, Ursachen und Wirkungen, `weltuhr` | Geordnete Schritte einschließlich gleichzeitiger Vorgänge, genaue Uhrzeiten, Wegezeiten und Unterbrechungen. Der geschlossene Typ `zeitpunkt` kennt nur Jahr, Monat, Tag und Tageszeit. |
| Fortsetzung | Ereignisse können eine Aussage und ihre Wirkung festhalten | Im DIFF außerdem Gesprächspartner, Kanal, letzte offene Bitte, noch nicht zugestellte Nachrichten, Schutzhalte und Planänderungen. Ein Klick auf Rückblick erzeugt kein Ereignis. |
| Test | Ein geprüfter Kanon kann den Anfang eines Tests darstellen | Herkunft, Planversion, gewählte Vorgeschichte, Annahmen, Schnitt vor oder nach einem Schritt, eigener DIFF, Quellen jeder Rückblickpassage |

**Vorschlag für die Entscheidung.** Das Wurzelobjekt erlaubt keine weiteren
Felder. Weltentwurf, Plan, Testauswahl und persönliche Einstellungen getrennt
versionieren. Für exakte Spielzeit im Kanon eine eigene ADR samt Migration
vorsehen. Altdaten behalten ihre belegte Genauigkeit. „Morgen“ darf bei einer
Migration nicht zu einer erfundenen Uhrzeit werden. Die Zuordnung von
Uhrzeiten zur Tageszeit und die Behandlung ungenauer Grenzen sind noch zu
entscheiden. Kein zweiter unabhängig fortschreitender Zeitgeber.

## Rekonstruktion bis zum Halt

J0 bezeichnet die Ausgangslage vor der Nachricht um 6:42 Uhr. Dazu gehören
Jonas [bestätigter Bogen](jona-spieltest.md), Verpflichtungen und Vorwissen.
Die folgenden Belege aus der Chatprobe sind nachträglich gruppiert. Für eine
technische Übernahme muss jede einzelne Wirkung ihren eigenen Vorzustand
erhalten. Planannahmen dürfen keine Lücken in dieser Chronik füllen.

| Beleg | Ort und Zeit am 17.11. | Ursache und Änderung aus Jonas Sicht |
| --- | --- | --- |
| C1 | Wohnung, 6:42 | Hannahs Nachricht zur Probe kommt an. Die Wiener Erinnerung ist ungelesen. |
| C2 | Gasse, gegen 7 | Arbeitsweg über die Bäckerei. Jona hört die vertraute Wendung, sieht Licht und Emils Plan. |
| C3 | Vor dem Laden, bis 7:08 | Auf Nachfrage berichten Emil und Hesse von Lotte, der alten Dame und dem Abtransport. |
| C4 | Laden, ab 7:09 | Jona begleitet Emil, sieht Buch und Foto, spricht Elisabeth auf die Beerdigung an. Emil identifiziert Lotte. |
| C5 | Laden, bis 7:17 | Auf Jonas Nachfrage bittet Elisabeth um Prüfung des Flügels. Das empfangene und gezeigte Notenfoto führt zu ihrer Aussage über Walter und Margarete. |
| C6a | Laden, Telefonat bis 7:21 | Jona ruft Hannah an. Sie liest die Widmung und berichtet von Walters Warnung. |
| C6b | Gleicher Anruf, 7:21 | Hannah fragt nach der Lage. |
| C6c | Unmittelbar danach | Elisabeth bittet leise um das Telefon. Empfang durch Hannah ungeklärt. |

**Schnitt J1/C6c danach.** Im Laden sind Jona, Emil und Elisabeth. Hannah
ist zugeschaltet, das Telefon noch bei Jona. Der Weg zum Termin dauert
ungefähr zehn Minuten bei neun verbleibenden Minuten. Weder Absage noch
Verspätung ist eingetreten. Die nächste Eingabe gilt beiden offenen Bitten.
Die Ladenuhr zeigte zuvor 7:12, als Jonas Handy 7:09 zeigte. Diese
Beobachtung korrigiert die Weltzeit nicht.

## Verfahren für jeden Schnitt

1. Ausgangsversion und Plan binden. Bis zur gewählten Grenze belegte Schritte
   genau einmal anwenden. Bei einem früheren Einstieg alle späteren Kenntnisse
   und Ergebnisse auslassen. Die Originalchronik bleibt erhalten.
2. Für spätere Zeiten den Übergang von Beleg zu Testannahme anzeigen. Nur
   einen erreichbaren Pfad mit erfüllten Voraussetzungen auswerten. Bei einer
   fehlenden Wahl vor ihr halten oder eine vom Tester benannte Variante laden.
   Auch die Ablehnung eines Auftrags ist eine Wahl.
3. Innerhalb eines Vorgangs den bereits vollzogenen Teil und den Rest trennen.
   Bei einem Gang zählen Abfahrt, erreichbarer Standort und Ankunft getrennt.
   Fehlen Zwischenorte oder genaue Zeiten, die Lücke anzeigen und eine
   Testannahme zur Freigabe anbieten. Keine Ankunft vorwegnehmen.
4. Vor Freigabe Wissen, Fristen, Mittel, Bindungen und offene Handlungen mit
   dem Pfad vergleichen. Derselbe Schnitt muss dieselben Fakten liefern.
   Nur Jonas freigegebene Belege an die Rückblickerzählung geben.
5. Testzweig ab hier separat fortführen. Eine geänderte Planversion ersetzt
   keinen alten Stand. Rückblick, Autorenansicht und Lesepausen kosten keine
   Spielzeit. Keine automatische Rückübernahme von Testergebnissen.

**Gegenprobe am Telefon.** Vor C6a kennt Jona den Wortlaut der Widmung
noch nicht. Nach C6b kennt er ihn, Elisabeth hat noch keine Bitte geäußert.
Nach C6c darf Hannah in einem Testlauf erst nach hörbarer Übergabe erfahren,
wer spricht. In einem zweiten Lauf kann Jona auflegen. Eine spätere Antwort
Hannahs über die getrennte Leitung entfällt. Ein erneuter Start bei C6c
enthält weder Übergabe noch Auflegen. Der [Rückblick](jona-spieltest.md)
benutzt C2 bis C6c und erhält keinen Zugriff auf die Weltauflösung.
