# ADR 0004 – Freie Handlungen in Kolmsfurt

## Entscheidung

Prototyp III nutzt den vorhandenen Kanon, die Weitergabe und die atomaren Züge
von Spiel. engine/free.py enthält den alternativen Ablauf für abende_kolmsfurt.json.
Die vorbereiteten Karten bleiben als Material für I und II erhalten. III zieht
keine davon. Schema und Beispielkanons bleiben unverändert. Die neuen Pläne,
Beziehungen und Startorte sind Teil der eigenständigen Demo beim Anlegen von III.
Bestehende Spielstände werden weder konvertiert noch automatisch überschrieben.

POST /api/handlung akzeptiert text mit bis zu 800 Zeichen. Die lokale Auswertung
erkennt deutsche Formulierungen für Gespräche, Beobachtungen, Ortswechsel,
Warten und einzelne Hilfen. Eine Eingabe entspricht einem Zug. Eine unbekannte
Absicht kann als Versuch ohne Erfolg im Buch stehen. Mehrdeutige Sätze können
falsch eingeordnet werden. Es gibt keine automatische Spielerwahl.

Ortswechsel dauern eine Tageszeit. Gespräche haben kein Zuglimit und kosten keine
Tageszeit. Warten simuliert bis zu 30 Tage in Einzelschritten. Die Zeitpunkte
der Vorhaben sind im Szenario festgelegt. Wissen über einen Weg, geleistete Hilfe
und verpasste Gelegenheiten verändern ihre Ergebnisse. Auch abseits des Spielers
schreibt die Engine Ereignisse samt Ursache, Ort, Zeit und Wirkungen. Die öffentliche
Chronik zeigt nur eigene Ereignisse. Entwicklungen vor Ort werden beim Beobachten
oder im Gespräch erkennbar. Der Markt kehrt wieder. Die erste Fuhre bleibt einmalig.

## Erzählung und Grenzen

Die Sitzung hält Lesebuch, Gesprächspartner, zuletzt verwendete Töne und bereits
gezeigte Motive. Nur im direkten Dialog erhält der Erzähler mit Prompt v4 die aktuelle Eingabe, die festgelegte Folge
und höchstens vier direkt vorausgegangene Gesprächszüge mit demselben Gegenüber.
Er darf einen kurzen Antwortsatz ergänzen oder die Folge allein stehen lassen.
Beobachtungen, Zögern und Zeitsprünge erzählt die Engine lokal. Der feste Ausgang bleibt erhalten. Das Modell
kann keine Änderungen am Kanon einreichen. Bei erkannten Verstößen oder
Modellfehlern bleibt allein der lokale Absatz. Die Prüfungen erfassen nur
einen Teil denkbarer Widersprüche.

Das ist eine begrenzte Erzählprobe für A3, A6, A19, A29, A36, A42 und V4.
Die Regie arbeitet mit Motiven und Wiederholungsprüfung. Ein frei planender
Spielleiter, langfristige Staffelbögen und eine semantische Prüfung beliebiger
Eingaben bleiben offen. Die literarische Qualität erfordert Spieltests.
