# ADR 0008 · Bestätigte Schritte und isolierte Testzweige

16. Dezember 2026 · Stufe B der bestehenden Bibliothek

## Welche Geschichte wird fortgesetzt?

Ein Start im Regal bindet die Figur an eine Werkfassung. Aus dem Prolog
folgt keine genaue Uhrzeit. Erst wenn ein geprüfter Anfangszustand mit
Spielminute vorliegt, kann die interne Schnittstelle einen ersten Schritt
speichern. Der Browser darf keine beliebigen Weltänderungen einreichen.

Für den Autorentest gibt es eine andere Quelle. Die dokumentierte
[Chatprobe J1](../jona-datenmodell.md) belegt einen bestimmten Verlauf
bis zur Bitte um das Telefon. Selbst ein Regalstart mit Jona belegt diesen
Verlauf nicht. Deshalb bekommt jeder Test eine eigene Kennung mit Quelle,
Fassung, Schnitt und Perspektive. Ein Neustart vom Ausgangspunkt erzeugt
eine neue Kopie. Verwerfen betrifft nur die gewählte Kopie.

## Was bleibt nach einem Neustart erhalten?

Das Journal in der Bibliotheksdatenbank ergänzt die unveränderten
Einstiege aus [ADR 0007](0007-regal.md). Es bindet jeden Lauf an seine
Ausgangslage. Der leere DIFF im ursprünglichen Einstieg beschreibt weiterhin
den Moment des Starts. Danach stehen die bestätigten Schritte im Journal.
Es gibt keine zweite, unabhängig fortgeschriebene Chronik.

Ein Schritt nennt Auftrag, Ereignis, Ursache, Ort, Spielminute und Änderungen
mit erwartetem Vorzustand und Ergebnis. Die Reihenfolge der Bestätigungen
unterscheidet Schritte derselben Minute. Sie erteilt keiner Figur Vorrang
bei einem Konflikt. Das Laden prüft die Kette bis zum bestätigten Ende.
Lesen und Wiederholen verbrauchen keine Spielzeit.

## Grenzen des Nachweises

Die Minute dient dem Testablauf außerhalb des geschlossenen Kanonschemas.
„Gegen sieben“ bleibt eine ungefähre Angabe. Für die Vorgeschichte sind nur
belegte Grenzen wählbar. Im Telefonat kann der Autor vor und nach C6c
einsteigen. Dass Jona die Bitte hört, belegt keinen Empfang bei Hannah.
Der Rückblick verwendet nur die jeweils zugeordneten Belege.

Ab der offenen Antwort fehlt eine Entscheidung. Die Szenen des
[Staffelplans](../jona-staffel.md) sind mögliche Entwicklungen. Für einen
späteren Einstieg fehlen ein geprüfter Übergang und gegebenenfalls
ausdrückliche Testannahmen. Die strukturelle Prüfung des Journals ersetzt
keine Prüfung von Wissen, Mitteln, Schutzregeln oder konkurrierenden
Handlungen durch die künftige Spielsteuerung. Das Kanonschema bleibt gleich.
