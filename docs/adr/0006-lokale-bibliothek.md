# ADR 0006 · Eine App und ein Architekturplan

Angenommen am 16. Dezember 2026 auf Wunsch des Projektverantwortlichen.

Die [Spielarchitektur](../spielarchitektur.md) führt die Bauabschnitte.
Die lokale Bibliothek ist die einzige App. Sie startet über
`server.prototype:app` und liefert die drei Dateien `web/prototype.*` aus.
Der [Prüfplan](../pruefplan.md) hält ausstehende Nachweise fest.

Die früheren Spielprogramme, Modelladapter, Prompts und zugehörigen Tests
entfallen zusammen mit den überholten Architekturpapieren und ADR 0002–0004.
Ihr letzter gemeinsamer Stand ist im Git-Commit `e45e8ce` nachlesbar.
Die Nummern bleiben reserviert.

Das Weltmodell, sein Schema, die Beispielkanons und die Invariantenprüfung
bleiben als fachliche Grundlage bestehen. Die Beispiele sind ausschließlich
Prüfdaten. ADR 0005 bleibt Entwurf für Stufe B. Diese Entscheidung ändert
weder Schema noch Spielstände. In Stufe A öffnete die App keine Dateien aus
`var/`. Für das dauerhafte Regal gilt [ADR 0007](0007-regal.md).
