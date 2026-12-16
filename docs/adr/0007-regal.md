# ADR 0007 · Geschichten bis zum Prolog aufbewahren

Am 16. Dezember 2026 für den freigegebenen Teil von Stufe B gewählt.
Die bestehende App speichert bestätigte Starts in einer eigenen SQLite-Datei
unter `var/library-v1.sqlite3`. SQLite gehört zur Python-Standardbibliothek
und kann Werk und Einstieg gemeinsam in einer Transaktion sichern.
Die Datenbank gehört zur lokalen Bibliothek. Alle Browser mit Zugriff auf
diesen Server können die Figurenangaben lesen. Es gibt keine Migration.

Die Werkfassung enthält die damalige Vorschau, Besetzung und Prologe.
Ihre SHA-256-Prüfsumme identifiziert den Inhalt. Der Einstieg bindet
die eigene Kennung und den Startauftrag an diese Fassung, den bestätigten
Bogen und den ausgegebenen Prolog. Dieselbe Auftragskennung mit demselben
Bogen liefert den gespeicherten Einstieg. Eine neue Kennung eröffnet eine
eigene Geschichte. Beim Laden wird der Prolog weder erzeugt noch fortgeschrieben.
Prüfsummen helfen gegen versehentliche Änderungen. Wer die Datei bearbeiten
kann, kann auch die Prüfsummen ersetzen.

Der Regalstart endet vor dem ersten Spielzug. Sein DIFF ist daher leer. Format und
Werkfassung liegen außerhalb des Kanonschemas. Es gibt noch keine spielbare
Uhr und keine konkurrierenden Weltaktionen. Für anschließende Schritte und
Autorentests gilt [ADR 0008](0008-journal-und-testzweige.md).
