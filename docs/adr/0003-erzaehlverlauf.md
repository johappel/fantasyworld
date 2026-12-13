# ADR 0003 – Fortlaufende Erzählung im zweiten Prototyp

## Entscheidung

FANTASY_VERSION=2 aktiviert den zweiten Ablauf. Der Kanon bleibt unverändert im Aufbau.
Die Sitzung enthält zusätzlich version=2 und nach dem ersten Schritt ein book mit
Lesetext, Szenennummer, Ort, Zeit, Beteiligten, Motiven und offenen Gesprächsfäden.
Alte Spielstände bleiben bei Version 1. Die API weist die falsche Version auch beim Neustart ab.

engine/story.py trennt Szenengrenzen und die Regeln für Kolmsfurt vom Modell.
Eine direkte Folgekarte am gleichen Ort zur gleichen Weltzeit setzt die Szene fort.
Eine neu gezogene Karte eröffnet eine Szene. Die Regie übernimmt die letzten 4500 Zeichen
der Szene, bis zu vier Motive und offene Punkte je Liste und höchstens sechs ältere gemeinsame
Entscheidungen. Nur der aktuelle Kanonauszug bestimmt das Wissen der Figuren.
Die vorherigen Beteiligten dürfen im Übergang auf die Wahl reagieren. Vorschläge betreffen
nur die aktuelle Karte und werden mit ihrem Ereignis übernommen.
narrator/offline.py liefert die lokale Demo und den Ersatz bei Modellfehlern.

## Folgen

Ein normaler Schritt benötigt einen Modellaufruf, bei ungültiger Ausgabe höchstens einen
Korrekturversuch zusätzlich. Kein automatischer Zeitdruck beim Lesen. Beim Neustart ersetzt
die Demo die unbelegte Vorgeschichte um Blüten und Verletzung durch Begegnungen in der Schenke.
Bekannte Ziele eröffnen Wege, gemeinsame Ereignisse und Vertrauen bestimmen Wiedersehen und
Handlungsmöglichkeiten. Die Regeln sind auf die Kolmsfurt-Demo zugeschnitten.

Das Lesebuch ist kein Faktenbestand. Die Prüfung kontrolliert bekannte Namen, gemeldete
Pflichtnummern und strukturierte Vorschläge. Sie erkennt nicht jeden semantischen Widerspruch.
Die vollständige Sitzung wird pro Schritt gespeichert und ausgeliefert. Für sehr lange
Geschichten wären eine seitenweise API und ein Archiv sinnvoll. Spielstände privat halten.
