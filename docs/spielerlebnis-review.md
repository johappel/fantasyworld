# Trägt die Architektur eine Geschichte, in die ich zurückkehren möchte?

16. Dezember 2026 · Konzeptprüfung und Entscheidungsvorschlag. Ergänzt
[Paket H](architektur-review.md). Die bisherigen Freigaben bleiben unverändert.
Alle Varianten unten sind hypothetische Gegenproben. Es gab keinen Modelllauf.

## Urteil

Die Architektur kann erklären, weshalb die Welt nach einer Entscheidung anders
aussieht. Sie erklärt bisher weniger gut, wie der Spieler diese Veränderung
an einer vertrauten Person bemerkt. Die [Idee](idee.md) macht genau das zum
Kern. Die technische Probe mit den Freiwilligen prüft eine wichtige Voraussetzung
dafür. Zwei korrekte Zusagen ergeben aber noch keine erinnerungswürdige Szene.

## Was der Basisautor liefern muss

In der [Architektur](architektur.md) bezeichnet Seed das fertige, versionierte
Ausgangsmaterial. Die Eingabe des Basisautors nennen wir hier Weltidee.
Ein einmaliger Autorenauftrag kann mehrere Entwurfs- und Prüfschritte umfassen.

1. **Eine erzählbare Staffel.** Der Autor beschreibt den Verlauf ohne Eingriff
   so konkret, dass sich prüfen lässt, warum eine Figur heute handelt, was
   morgen dadurch schwieriger wird und welche frühere Begegnung im Finale
   Bedeutung gewinnt. Auch wer nur zuhört, soll eine zusammenhängende Geschichte
   erleben. Jede Episode bekommt eine Frage und eine mögliche Auflösung.
2. **Figuren mit eigenen Geschichten.** Für zentrale Figuren gehören ein eigener
   Wunsch, eine Grenze, eine erkennbare Stimme und Beziehungen untereinander
   zum Entwurf. Was tut eine Figur, wenn der Spieler nie wiederkommt? Welche
   Erinnerung könnte sie beim Wiedersehen von sich aus aufgreifen?
3. **Veränderbare Verläufe.** Für wichtige Wendepunkte hält der Autor fest,
   was sie ermöglicht, was sie verhindert und welche späteren Szenen davon
   abhängen. Er bereitet einige bedeutende Alternativen vor. Eine vollständige
   Aufzählung freier Eingaben wäre aussichtslos. Ferne Orte bleiben offen,
   soweit keine frühere Ursache dort bereits etwas festlegt.
4. **Eine Handschrift.** Kurze Beispiele für Ton, Dialog und stille Momente
   machen die gewünschte Qualität für die lokale Erzählung überprüfbar.
   Stilbeispiele dürfen keine künftigen Enthüllungen verraten.

Vor Übernahme trennt die Prüfung Ausgangsfakten, persönliche Sichten und
mögliche Zukunft gemäß [Speicherentwurf](adr/0005-spielstand.md). Die Qualität
des Referenzverlaufs lässt sich zuerst als Geschichte beurteilen. Für die
spätere Spielerprobe bleibt die Auflösung verborgen.

## Wo die bisherige Arbeitsteilung zu kurz greift

Der schwierige Fall ist eine kluge Handlung, die einen ganzen Konflikt früh
löst. Dann fehlen der lokalen Erzählung womöglich mehrere Episoden. Eine
schöne Formulierung kann diese Lücke nicht schließen.

- Die Engine prüft, welche Voraussetzungen entfallen und welche unabhängigen
  Fäden weiterlaufen. Die Chronik bleibt bestehen.
- Die lokale Planung darf aus verbliebenen Zielen, Mitteln und Verpflichtungen
  neue Entwicklungen vorschlagen. Sie muss auch erkennen dürfen, dass ein Bogen
  abgeschlossen ist. Ein früheres Staffelende ist zulässig.
- Die Regie darf einem selbst gewählten Vorhaben des Spielers Raum geben.
  Sie braucht dafür Kenntnis seiner geäußerten Interessen, offener sichtbarer
  Fragen und bereits erzählter Momente. Ein geheimer Plan bleibt ihr entzogen.
- Die [Modellrollen](modellrollen.md) brauchen eine klare Übergabe. Wenn Mira
  sich an einen Satz erinnert und ihn aufgreift, muss ihre Figurenreaktion
  diese Erinnerung belegen. Der Erzähler allein darf sie nicht erfinden.
  Bei einem Versprechen mit entscheidendem Wortlaut sollte dieser lokal
  erhalten bleiben. Eine Kurzfassung kann eine Bedingung unterschlagen.

Die Fähigkeit zur Neuplanung ist unabhängig von der Dialogqualität zu prüfen.
Scheitert sie, bleibt offen, ob ein stärkeres lokales Planungsmodell oder ein
engerer Staffelumfang genügt. Ein heimlicher Cloudaufruf scheidet aus.

## Konflikte mit der Beispielsitzung

Die [Beispielsitzung](beispielsitzung.md) enthält ältere Entwurfsvarianten.
Die folgenden Auslegungen sind Empfehlungen, soweit die
[Schutzentscheidungen](entscheidungsspielraum.md) sie noch offenlassen.

| Stelle | Risiko | Empfohlene Auslegung |
| --- | --- | --- |
| Szene 3, automatische Wahl nach 30 Sekunden | Nachdenken wird zur Handlung. | Lesen hält die Spielzeit an. Bewusstes Zuhören lässt andere handeln. Die Spielfigur übernimmt dadurch keinen Auftrag. |
| Szene 7b, Vertrauenswert | Wiederholte Gefälligkeiten kaufen eine Gefährtin. | Eine gemeinsame Erinnerung, die passende Art von Vertrauen und Miras eigener Anlass erklären ihre Antwort. Eine enge Freundschaft darf ohne gemeinsame Reise bestehen. |
| A76, feste Auflösung | Ein früher Erfolg wird bis zum vorgesehenen Finale verschleppt. | Der Referenzverlauf hat ein konkretes Ende. Eine beantwortete Frage darf früh enden. |
| A93, geplante Wandlung | Der Erzähler schreibt dem Spieler Reue, Liebe oder ein neues Selbstbild zu. | Der Autor entwirft eine mögliche Entwicklung. Figuren dürfen den Spieler deuten und sich irren. Der Spieler bestimmt seine innere Haltung. |
| A94, ersetzbarer Verlust | Eine gelungene Rettung kostet automatisch eine andere Figur. | Nur eine eigenständige Ursache rechtfertigt einen weiteren Verlust. Persönliche Schutzgrenzen gelten weiterhin. Auch ein ungetrübter Erfolg ist möglich. |

Beim Hörmodus muss eine angekündigte dauerhafte Folge an der letzten echten
Eingriffschance erkennbar werden. Ohne bekannte Gefahr verrät die Regie kein
Geheimnis durch einen Warnhinweis. Bewusstes Fernbleiben kann den Ort kosten.
Tod, Verrat und der endgültige Verlust einer engen Bindung bleiben geschützt.
Die genaue Abgrenzung einer engen Bindung bleibt offen.

## Papierprobe vor der Technik

Ausgangspunkt ist [Miras Geschichte in Szene 7b](beispielsitzung.md#szene-7b-kann-mira-gefährtin-werden).
Ein hypothetischer Spieler sagt ihr „Ich suche mit dir nach der Wahrheit,
aber ich werde dich nie bitten, die Schenke aufzugeben.“

| Vergleich | Woran das Erlebnis zu prüfen ist |
| --- | --- |
| Der Spieler bleibt zum Gespräch, ohne einen Auftrag anzunehmen. | Mira verfolgt ein eigenes Anliegen. Die Szene darf ruhig enden. Was möchte der Spieler beim nächsten Besuch erfahren? |
| Der Spieler gibt ihr einen Hinweis ohne Gegenleistung oder verlangt dafür ihre Begleitung. | Wenn Mira die Bedingung hört, kann sie später auf diesen Unterschied zurückkommen. Ihre Gründe müssen aus der Begegnung verständlich sein. |
| Der Spieler klärt die Frage zur Fähre früher als vorgesehen. | Spätere Suchszenen entfallen. Welche eigene Entscheidung kann Mira jetzt treffen? Auch ein Abschied ist möglich. |
| Der Spieler hört zu, liest schweigend oder reist bewusst für sieben Tage ab. | Nur freigegebene Spielzeit vergeht. Beim Wiedersehen erfährt er über eine plausible Quelle, was sich verändert hat. |
| Die nächste Staffel beginnt. | Eine frühe Zusage wirkt in einer neuen Situation. Mira kennt nur ihre eigene Geschichte. Verworfene Varianten tauchen auch im Rückblick nicht auf. |

Die Gegenprobe braucht zwei Fassungen derselben späteren Begegnung. Kann
man die frühere Entscheidung ändern und beide Texte unverändert lassen,
obwohl Mira davon weiß und sie für ihre jetzige Wahl wichtig ist, fehlt
die erlebbare Konsequenz. Ein anderer Gruß allein genügt nicht.

## Staffelwechsel und offene Entscheidung

Ein starker Basisautor ist auch für spätere Staffeln dramaturgisch sinnvoll.
Seine Aufgabe beginnt mit den Folgen der gespielten Staffel. Ein vorab
erzeugter zweiter Teil könnte diese Folgen noch nicht kennen.

Der bisherige Entwurf sieht lokale Fortsetzungen vor. Für einen optionalen
externen Autorenauftrag wäre vorab ein einsehbarer, ausdrücklich freigegebener
Auszug nötig. Er könnte den Weltzustand, offene Verpflichtungen, getrennte
Wissensstände und abgeschlossene Konflikte enthalten. Auch eine Zusammenfassung
kann persönliche Inhalte verraten. Rohdialoge, Chronik und DIFF bleiben lokal.
Neue Pläne dürfen die Vergangenheit nicht ändern. Die lokale Fortsetzung
bleibt als Ziel bestehen. Ihre Qualität ist unbewiesen.

## Reihenfolge der Nachweise

1. Eine kurze Staffel auf Papier mit Beginn, Wendung und Einlösung lesen.
   Danach dieselbe Staffel durch eine unerwartete frühe Lösung verändern.
   Beide Fassungen müssen aus den Interessen der Figuren verständlich bleiben.
2. Die lokale Modellevaluation an denselben Situationen ausrichten. Gespräch,
   Wissensgrenzen, Neuplanung und Wartezeiten getrennt beurteilen. Die isolierte
   Prüfung für Speichern und Laden bleibt unabhängig davon sinnvoll.
3. Erst nach gesonderter Freigabe frei spielen. Ohne vorgegebene Auswahl fragen,
   an wen der Spieler zurückdenkt, was er selbst bewirkt hat und was er als
   Nächstes tun möchte. Ein positiver Lesetest belegt diese Wirkung noch nicht.
