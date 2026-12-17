# ADR 0009 · Freie Spielzüge in der lokalen Bibliothek

17. Dezember 2026 · Entscheidung für die erste Umsetzung der freigegebenen Stufe C

## Ein Regalstart hat seine eigene Vorgeschichte

Der Spieler öffnet eine Variante und schreibt seinen Zug in eigenen Worten.
Die drei Prologe bleiben die jeweilige Ausgangslage. Der Anruf aus der
Chatprobe J1 gehört beispielsweise nur dann zu einem Spiel, wenn er dort
tatsächlich zustande kam. Die Testzweige aus [ADR 0008](0008-journal-und-testzweige.md)
bleiben getrennt. Das Öffnen des Regals, das Nachlesen und die Zeit am
Rechner treiben die Spieluhr nicht an.

Die bestehende FastAPI-App übernimmt die Spielsteuerung in `server/play.py`.
Das Journal bewahrt bestätigte Schritte auf. Der Browser übermittelt den
erwarteten Stand und eine Auftragskennung. Beim Fortsetzen ist der
gespeicherte Verlauf maßgeblich. Eine Modellantwort kann den Stand weder
beim Laden noch durch eine wiederholte Zustellung ändern.

## Welche Entscheidungen beim Modell liegen

Die vorhandene PipSqueak-Probe zeigte unter anderem erfundene Zusagen und
Fristen. Bei Gemma 4 liefen die ersten Anfragen in Zeitüberschreitungen.
Für C erproben wir daher das lokal installierte Granite 4.2 mit zwei
getrennten Aufgaben. Die erste deutet die Eingabe. Die zweite schlägt eine
Reaktion für eine einzelne betroffene Figur vor. Beide erhalten einen
eigenen Kontext und ein festes Ausgabeformat. Eine weitere Anfrage prüft
vorgeschlagene direkte Rede auf Wissensgrenzen, unbelegte Behauptungen
und die eingestellten Grenzen. Bei Ablehnung bleibt eine Kurzfassung.
Da dasselbe Modell den Satz vorschlägt und prüft, können dieselben
inhaltlichen Fehler auch die Prüfung passieren. Rollenaufträge liegen getrennt
in `server/prompts/`. Der Adapter `server/local_model.py` spricht ausschließlich
den lokalen Ollama-Dienst an. Für den Spielbetrieb gibt es weder einen
Cloud-Ersatz noch eine Sprachausgabe.

Die Spielsteuerung prüft die Vorschläge und bestimmt den Zeitfortschritt.
Ein Versuch belegt keinen Erfolg. Eine Äußerung belegt weder ihren Inhalt
als Tatsache noch die Zustimmung eines anderen. Figuren dürfen sich nur
auf empfangene Informationen und eigenes Vorwissen stützen. Modelltext
begründet von sich aus keine neuen Weltfakten. Bei einer offenen Rückfrage
oder einem Ausfall entsteht kein bestätigter Schritt.

## Zeit und Schutz

Wir verwenden ganze Minuten im Journal. Wo der Prolog nur einen ungefähren
Beginn nennt, zählen verstrichene Minuten ab dem Einstieg. Eine genaue
historische Uhrzeit lässt sich daraus nicht ableiten. Die Reihenfolge
bestätigter Eingaben schützt vor veralteten Aufträgen. Sie entscheidet keine
Konkurrenz um knappe Mittel innerhalb der Geschichte.

Die offenen Fragen zu A76/A94, engen Bindungen und verspäteten Warnungen
bleiben im [Entscheidungsspielraum](../entscheidungsspielraum.md) dokumentiert.
Bis zu ihrer Klärung lösen wir strittige irreversible Folgen nicht automatisch
aus. Für einen Eingriff nach einem Zeitstopp braucht es eine neue Eingabe.
Es gibt keine Migration des Kanonschemas oder früherer Spielstände.

## Umfang und Annahmen der ersten Fassung

Die Wege verbinden Jonas Wohnung, Hannahs Notenplatz, die Krämergasse,
die Buchhandlung und die Musikschule. Wegdauern und Auslöser sind
Spielannahmen für diese Fassung. Der Weg von der Gasse zur Musikschule
dauert zehn Minuten. Zu Beginn hat Jona 48 Minuten bis zu seinem Termin.
Nur ein bekannter Termin rechtfertigt einen Hinweis auf die verbleibende Zeit.

Der lokale Plan erfasst beispielhaft die Suche des Jungen, die Erreichbarkeit
des Termins und die Rückkehrfrist. Eine bestätigte Verabredung vor Ort kann
die nächste Bewegung verschieben. Das ist eine begrenzte Neuplanung.
Eine beliebige neue Staffel, vollständige Gruppendynamik und die Auflösung
der Buchhandlung sind damit noch nicht spielbar. Die vorgesehene
Developeransicht mit Messungen echter Züge steht weiterhin aus.

Die App legt in derselben SQLite-Datei auch Empfangsbestätigungen
für die Bedienung ab. Das ermöglicht Rückfragen und Wiederholungen nach
Verbindungsabbrüchen. Ein offener Bestätigungsdialog ist kein Weltereignis.
Eine Bestätigung bezieht sich auf den jeweiligen Text, die Variante und den
erwarteten Stand. Die App hat weiterhin keine getrennten Benutzerkonten.
