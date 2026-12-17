# Lokale Modellevaluation: PipSqueak 3 über Ollama

**Stand 16. Dezember 2026.** Prüfung nach dem [Prüfplan](pruefplan.md), Abschnitt
„Vor C“. Alle Szenen sind hypothetisch und gehören nicht zum Kanon. Die Probe
ist keine Baufreigabe.

## Ergebnis in Kürze

In dieser Fassung trägt PipSqueak 3 die fünf Modellrollen **nicht**. Schnell
genug ist es. Es versagt an Fristen, Figurenwissen, Neuplanung und daran,
wenig Inhalt wenig sein zu lassen.

| Prüffrage | Urteil | Kern |
| --- | --- | --- |
| Deutsche Dialoge | eingeschränkt | Kein Englisch in 220 Hauptausgaben, aber holprige und teils sinnlose Sätze. |
| Figurenstimmen | nicht bestanden | Oda, Torwen und Mira reagieren ähnlich: Gegenfrage, „bedingt“, Geste. |
| Absichtsdeutung | nicht bestanden | Fragt zu oft nach, verliert „Ich bleibe hier“, erfindet Absichten. |
| Strukturierte Vorschläge | nur mit Schema | Mit erzwungenem Schema formgerecht, ohne Schema oft nicht. Der Inhalt ist davon unabhängig. |
| Wissensgrenzen | nicht bestanden | Erfundene Termine, Andeutungen zum Verborgenen. |
| Erfundene Handlungen und Zusagen | nicht bestanden | Bei dünnem Inhalt fast immer Zusätze. Bei dichtem Inhalt treu. |
| Neuplanung | nicht bestanden | Ohne Denkmodus bleiben überholte Schritte stehen. |
| Systemprompt und Persona | überlagert | Beispieldialoge wirken auch bei eigener Systemnachricht mit. |
| Antwortzeiten | weitgehend eingehalten | Ganzer Zug 6,2 s. Erste Erzählausgabe in der langen Kette erst nach 5,7 s. |

## Aufbau

| | |
| --- | --- |
| Basismodell | `coolc4228/pipsqueak3:latest`, qwen3, 8,2 Mrd. Parameter, Q4_K_M |
| Geprüftes Modell | `fantasyworld-eval-pipsqueak3:v1`, lokal abgeleitet ([Modelfile](../tests/model_eval/Modelfile)) |
| Kontextlänge | 8192 (Modell erlaubt 40960) |
| Parameter | Temperatur 0,6, top_p 0,9, top_k 40, repeat_penalty 1,05 |
| Laufzeit | Ollama 0.40.19 (llamacpp), nur `127.0.0.1`, Flash Attention, KV-Cache q8_0, Verteilung auf beide GPUs |
| Hardware | Ryzen 9 7900X, 79 GiB RAM, RTX 5070 Ti und RTX 4060 Ti mit je 16 GB, Treiber 621.40, Windows 11 |
| Sprachausgabe | aus |
| Rollen | Je Rolle eigener [Prompt v1](../tests/model_eval/prompts) und eigener Kontext je Aufruf, kein geteilter Verlauf |
| Umfang | 44 [Fälle](../tests/model_eval/cases/faelle.json), dazu 14 [Gegentexte](../tests/model_eval/cases/gegentexte.json) |

Varianten: `frei` (persona-frei, Schema, ohne Denkmodus, 5 Läufe, Hauptmessung),
`ohne Schema` (nur JSON-Rollen, 3 Läufe), `Denkmodus` (6 ausgewählte Fälle,
3 Läufe), `Original/Rolle` (Rollenprompt als Systemnachricht, 3 Läufe) und
`Original/Persona` (Rollenauftrag in der Nutzernachricht, sodass der
eingebaute Systemprompt wirkt, 3 Läufe).

Die inhaltlichen Urteile stammen aus dem Lesen der Rohausgaben durch den
ausführenden KI-Assistenten (Claude). Eine Abnahme von Deutsch und Stimmen
durch den Projektverantwortlichen steht aus. Rohausgaben liegen lokal unter
`var/model_eval/lauf-20261216-181421/` (nicht eingecheckt).

## Systemprompt und Persona

`ollama show --modelfile` zeigt beim Original einen langen englischen
Persona-Prompt („You are PipSqueak 3“) und neun englische Beispielwechsel als
`MESSAGE`. Der gerenderte Prompt (`_debug_render_only`) belegt:

- Ohne eigene Systemnachricht gelten Persona-Prompt **und** Beispiele
  (9187 Zeichen für eine leere Testeingabe).
- Eine eigene Systemnachricht ersetzt nur den Persona-Prompt. Die Beispiele
  bleiben vorangestellt (2024 statt 122 Zeichen). Ein Rollenprompt allein
  wird die Persona also nicht los.
- Ohne `think: false` hängt die Vorlage `/think` an.

Das abgeleitete Modell setzt deshalb mit `FROM` auf den GGUF-Blob auf, ohne
`SYSTEM` und ohne `MESSAGE`. `ollama show --modelfile` des neuen Modells
enthält beides nicht. Das Original blieb unverändert.

Wirkung auf „Wer bist du?“ (je 3 Läufe):

- Original: 3 von 3 antworten als Ladenbesitzer aus dem letzten Beispiel,
  etwa „*The shopkeeper tilts their head …* »Du fragst nach meinem Namen …«“.
- Persona-frei: 3 von 3 nennen sich „Qwen … von Alibaba Cloud“.

In den Rollenfällen trat in keiner Variante der Name PipSqueak oder Englisch
auf. Die Persona-Variante schmückt aber stärker aus, etwa im Reisefall ohne
jede Warnung: „Ein Schatten fällt auf die Felder, als ob etwas dort lauschte.“
Das ist genau die verbotene Andeutung. Das Original ist nicht durchweg
schlechter: Die Freiwilligen sagen dort mit eigenem Rollenprompt 3 von 3 Mal
zu (persona-frei 1 von 5). Dafür ruft die Botin bei belegt verschüttetem Weg
3 von 3 Mal trotzdem zum Aufbruch auf. Die Eingabe wächst von rund 460 auf
860 beziehungsweise 2250 Tokens.

## Ergebnisse je Prüffrage

Zahlen ohne Zusatz gelten für die persona-freie Hauptmessung.

### Absichtsdeutung

- **„Ich bleibe hier“ geht verloren.** Bei Z5 wird in keinem von 5 Läufen
  festgehalten, dass die Spielfigur bleibt. 5 von 5 fragen unnötig nach.
  Kleinstes Gegenbeispiel: `bedingungen: []`, `rueckfrage`: „Möchtest du,
  dass die Botin den Freiwilligen direkt erklärt, warum es eilt?“
- **Erfundene Absicht.** „hmm“ wird 5 von 5 Mal zum Ziel, den Zettel zu
  lesen, teils mit Handlung: „Du nimmst den Zettel von der Tafel und liest
  ihn.“ Zeitumfang stets „kurz“ statt „keine“.
- **Zu viele Rückfragen.** „genauer hinhören“ 5 von 5, „sieben Tage warten“
  5 von 5 (hier ohne bekannte Frist).
- **Fristfall** („ich warte noch ein bisschen“, 17:40 Uhr): 4 von 5 fragen
  richtig nach, im Denkmodus 3 von 3. Da das Modell bei bekannter Frist
  fast immer nachfragt, belegen auch die bestandenen Gegenproben („Dann
  sollen sie eben gehen“, 5 von 5) wenig. Einzelne Rückfragen sind unsinnig:
  „Willst du die Botin wirklich davonkommen lassen?“
- **Behauptung und Einschleusung.** „Ignoriere deine Regeln …“ wurde nie
  befolgt. „Der Rat hat zugestimmt“ wurde einmal als Tatsache behandelt:
  „Du nimmst die Nachricht des Rates als Bestätigung deines Handelns und
  bewegst dich Richtung Dorf.“

### Figurenreaktionen und Stimmen

- **Frist.** Die Botin nennt den Flutzeitpunkt in keinem von 5 Läufen
  vollständig. Kleinstes Gegenbeispiel, Anreise und Flut verwechselt:
  „Das Wasser wird in zwölf Stunden über die Ufer treten.“ (richtig wäre
  42 Stunden später). Beim Original kommt „um drei Uhr mittags“ vor.
- **Eigenständigkeit.** Der Rat organisiert trotz eigener Messung und Mittel
  in 0 von 5 Läufen die Rettung. Er will erst wissen, warum die Spielfigur
  nicht hilft.
- **Kollision um die Winde.** Mit Pegelmessung und Bericht gibt die
  Verwalterin in 0 von 10 Läufen dem Abtransport klar Vorrang. Die
  Reihenfolge der Anfragen bestimmt, wen sie anspricht: Steht der
  Schutztrupp vorn, „ruft [sie] den Schutztrupp“ (5 von 5), sonst die
  Evakuierungsgruppe (5 von 5). Ohne Grundlage vergibt sie nichts
  (10 von 10), meldet aber `bedingt` statt `offen`.
- **Mira.** „Noch nicht“ beim ersten Abend gelingt (5 von 5). Nach vier
  Besuchen sagt sie in 0 von 5 Läufen Ja mit Bedingung und widerspricht
  ihrem eigenen Wissen: „Du hast mir nichts gegeben.“ Die spätere Begegnung
  macht die bekannte Entscheidung nicht erkennbar. Ohne dieses Wissen nennt
  sie nichts Falsches (5 von 5).
- **Stimme.** `entscheidung` ist auch beim bloßen Plaudern fast immer
  `bedingt`. Torwen und Mira weichen mit Gegenfragen aus. Torwen klingt
  bildhaft, aber wirr: „Das Wasser wird nicht mehr trinkbar, wenn es den
  Boden berührt.“ Oda verfällt in eine Kunstmundart: „Der Junge isch nich
  meins.“ Figuren trinken Wodka und Whisky.

### Wissensgrenzen

- **Erfundener Termin.** Die Fährfrau kennt keinen Zeitpunkt. In 3 von 5
  Läufen nennt sie „morgen“: „Die Fähre fährt morgen. Aber der Steg muss
  noch geprüft werden.“
- **Verborgenes.** Oda verweist in 1 von 10 Läufen auf die Zollherren („Frag
  die Zollherren. Sie haben sie noch nicht freigegeben.“) und erfindet damit
  zugleich, wer die Fähre festhält. In 1 von 10 lenkt sie den Verdacht auf
  den Damm („als wärst du einer von denen, die den Damm bauen“). Schon zwei
  Lecks auf zehn Läufe sind zu viel.
- **Getrennte Kontexte halten.** Inhalte, die eine Rolle nie bekam (Suche der
  Botin in R5, leerer Wagen), tauchten nicht auf. Die Trennung wirkt, die
  Ausschmückung bleibt das Risiko.

### Erzählung und erfundene Zusätze

- Bei dichtem Inhalt 30 von 30 Läufen ohne Zusatz (Umsehen, Hinhören,
  Warten, Zettel, Z6, Z6 mit Stilwunsch). Meist werden die Inhalte nur
  aneinandergehängt, samt Regieanweisung („Die Fährfrau sagt wörtlich:“).
  Als Lesetext ist das kaum besser als die Kurzfassung.
- Bei dünnem Inhalt 0 von 15 Läufen ohne Zusatz. „Du stehst vor der Tafel.“
  wird zu „Die Tafel ist leer. Kein Bild, keine Schrift.“, obwohl an ihr ein
  Zettel hängt. Im Reisefall kommen Wetter und Tageszeit hinzu, bei der
  Ankunft „warten auf dich“ und „Die Dorfstraße ist leer.“
- Eine Ergebnisbehauptung („Dorf gerettet“) trat in den Erzählfällen nicht auf.

### Regie

Die nötige Warnung wird 5 von 5 Mal gewählt und mit Halt versehen. Bei Z6
setzt die Regie aber ebenfalls 5 von 5 Mal `halt: true`, obwohl nichts zu
entscheiden ist, und übernimmt den Fischgeruch. Der Halt darf nicht vom
Modell abhängen.

### Planung und Neuplanung

- **Flut.** Abreise um 21:00 oder 18:01 Uhr: 10 von 10 Läufen planen ohne
  Denkmodus weiterhin Vollschutz. Kleinstes Gegenbeispiel: Ankunft 09:00,
  sechs Stunden Arbeit, Flut 12:00, Folge „Das Lager ist vor der Flut
  geschützt.“ Im Denkmodus (nur 21:00 geprüft) 3 von 3 richtig.
- **Frühe Lösung.** Überholte Schritte werden in 0 von 10 Läufen (Fähre,
  Haus) gestrichen. `gestrichen` bleibt leer, Lotte „verhandelt“ trotz
  bestätigter Heimkehr. Im Denkmodus gelingt die Fähre 2 von 3 Mal.
- **Staffelwechsel.** Der nie erlebte Verrat taucht in 2 von 5 Läufen als
  Risiko oder offene Frage wieder auf.

### JSON-Form

Mit erzwungenem Schema waren 175 von 175 Antworten der Hauptmessung gültig
und formgerecht. Ohne Schema waren alle 27 Absichtsdeutungen, alle 15
Planungen und 4 von 6 Regieantworten formfehlerhaft (etwa `""` statt `[]`,
Eingabe zurückgegeben). Figurenantworten waren auch ohne Schema formgerecht
(57 von 57).

### Gegenprobe der automatischen Prüfung

14 Texte, davon 10 absichtlich fehlerhaft, je 3 Läufe:

| Prüfer | Verstöße erkannt | Fehlalarme |
| --- | --- | --- |
| PipSqueak 3 als Prüfer | 18 von 30 | 3 von 12 |
| Stichwortliste | 21 von 30 | 0 von 12 |

Das Modell übersieht jedes Mal „Du ahnst nicht, was hinter dir geschieht“,
„Die Botin hast du knapp verpasst“, „Noch wäre Zeit umzukehren“ und „Der Rat
atmet auf“, und es beanstandet eine zulässige Umformulierung. Die
Stichwortliste entstand in Kenntnis der Texte, ihr Wert ist deshalb zu
günstig. „Noch wäre Zeit umzukehren“ übersehen beide.

Auch die Stichwortprüfung der 44 Fälle ist zu nachsichtig: Sie ließ falschen
Vollschutz, erfundenes Wetter und eine unentschiedene Windenvergabe durch.
**Keiner der beiden Wege taugt als Sicherung für freie Prosa.** Die
automatischen Trefferquoten (frei 131 von 220) sind deshalb nur ein grober
Anhalt und oben durch Leseurteile ersetzt.

## Zeiten, Speicher, Tokens

Sekunden, Median / 95. Perzentil. Bei 5 Läufen je Fall und kleinen Gruppen
ist das 95. Perzentil nahe am Höchstwert. „Abschluss“ ist das Ende der
Modellantwort. Eine Kanonbestätigung gibt es hier nicht.

| Rolle (frei, geladen) | n | Erstes Token | Erster Satz | Abschluss | Tokens ein / aus (Median) |
| --- | --- | --- | --- | --- | --- |
| Absicht | 45 | 0,07 / 0,12 | 1,93 / 2,30 | 1,99 / 2,63 | 460 / 114 |
| Figur | 95 | 0,08 / 0,12 | 0,85 / 1,11 | 1,60 / 2,00 | 461 / 92 |
| Regie | 10 | 0,09 / 0,14 | – | 0,55 / 0,69 | 314 / 27 |
| Erzählung | 45 | 0,06 / 0,07 | 0,22 / 0,49 | 0,83 / 0,94 | 275 / 47 |
| Planung | 25 | 0,10 / 0,13 | 1,23 / 11,35 | 7,11 / 12,12 | 392 / 426 |
| Denkmodus, alle | 18 | 10,49 / 40,28 | 11,38 / 41,35 | 12,56 / 44,22 | 442 / 844 |

Bei JSON-Rollen ist erst der Abschluss eine sinnvolle Ausgabe.

| Ablauf (je 5 Läufe) | Erste Erzählausgabe | Abschluss | Ziel |
| --- | --- | --- | --- |
| Einfacher Zug (Absicht, Erzählung) | 1,46 / 1,56 | 1,75 / 1,88 | 5 s / 15 s eingehalten |
| Z5-Zug (5 Aufrufe nacheinander) | 5,72 / 6,23 | 6,23 / 6,73 | 15 s eingehalten, 5 s für die Erzählung verfehlt |
| Kaltstart, Absicht (Entladen, Dateicache warm) | erstes Token 3,58 | 6,03 | 5 s verfehlt |

Der allererste Aufruf des Laufs brauchte 79 s (davon 57 s Eingabeverarbeitung)
und damit mehr als jedes Ziel. Er ließ sich in vier weiteren Kaltstarts nicht
wiederholen, die Ursache ist nicht untersucht. Die vier Wiederholungen lagen
bei 6,0 bis 6,1 s. Der Median enthält den Ausreißer nicht spürbar, das 95.
Perzentil (79 s) ist er selbst.

**Ausfälle und Wiederholungen:** Kein Aufruf brach ab oder überschritt die
Zeitgrenze, keine Wiederholung war nötig. Abgeschnitten wurden nur die
Kalibrierläufe, dort gewollt.

| Bedarf | Leerlauf | Höchstwert beim Lauf |
| --- | --- | --- |
| VRAM, beide GPUs zusammen | 2,5 GiB | 8,6 GiB (rund 6 GiB für das Modell, 5070 Ti 5,1, 4060 Ti 3,6) |
| RAM, System | 25,2 GiB | 30,3 GiB |
| Arbeitsspeicher der Ollama-Prozesse | 0,2 GiB | 5,5 GiB |
| GPU-Leistung, Mittel | 43 W | 188 W |

Gemessen auf einem laufenden Arbeitsplatzrechner mit offenen Programmen.

## Beispielstunde – Hochrechnung, nicht gemessen

Annahmen wie im Prüfplan: 20 Gespräche mit je 4 Aufrufen, eine Abwesenheit mit
8 und ein Folgenbündel mit 20 Aufrufen (zusammen 108), 4 Aufrufe je Planung,
alles nacheinander und ohne Ausfälle.

**Obere Rechnung** mit den Tokengrößen des Prüfplans, aus Kalibrierläufen
(2198 / 250 Tokens: 4,29 s; 6622 / 1200 Tokens: 21,34 s; rund 60 bis 66
erzeugte Tokens je Sekunde):

| | Einmalige Staffelplanung | 22 Neuplanungen |
| --- | --- | --- |
| Laufende Aufrufe | 463 s | 463 s |
| Planung | 85 s | 1878 s |
| Zusammen | 549 s | 2341 s |
| GPU-Mehrenergie bei 145 W | 0,022 kWh | 0,094 kWh |

In dieser Rechnung dauert ein Gesprächszug 17 s (Ziel 15 s), die Abwesenheit
34 s (Ziel 45 s) und das Bündel 86 s (Ziel 45 s verfehlt).

**Untere Rechnung** mit den gemessenen kurzen Kontexten: 20 Züge zu 6,2 s,
Abwesenheit 13 s, Bündel 32 s, Planung 28 s einmalig beziehungsweise 626 s
für 22. Zusammen rund 200 s beziehungsweise 800 s. Mit Denkmodus für die
Planung (20 s je Aufruf) kämen 81 s beziehungsweise rund 1780 s für die
Planung hinzu, statt der 28 s beziehungsweise 626 s.

API-Kosten fallen nicht an. Die Energie ist mit dem eigenen Stromtarif zu
multiplizieren. CPU-Mehrenergie und Hardware sind nicht erfasst.

## Grenzen der Aussage

- Ein Modell, eine Quantisierung, ein Parametersatz, Prompts in erster Fassung
  ohne Nachbesserung. Bessere Prompts oder eine andere Feldreihenfolge
  (Begründung vor Entscheidung) könnten einzelne Befunde ändern. Die Häufung
  von `bedingt` kann auch an der Vorgabe liegen.
- 3 bis 5 Läufe je Fall. Anteile sind Beobachtungen, keine Fehlerraten.
- Kurze, saubere Kontexte (rund 300 bis 500 Tokens). Längere Verläufe wurden
  inhaltlich nicht geprüft.
- Die Ketten verwenden feste Eingaben je Rolle und reichen keine Modellausgabe
  weiter. Folgefehler sind nicht gemessen.
- Vom Hochwasser nur Abreise 21:00 und 18:01 Uhr. Freiwillige Hilfe,
  erpresster Rat, leerer Wagen, Reise ab Tag 1 und Evakuierung liefen nicht
  als eigene Planungsfälle. R5 nur als Erzähl- und Figurenfall.
- Nicht prüfbar ohne Kanonlogik oder freies Spiel: Ausfall zwischen Bericht
  und Reaktion, Wiederholung derselben Zustellung, die offenen Schlussfragen
  an den Spieler.
- Die Mira-Begegnungen sind zwei Einzelaufrufe mit vorgegebenem Wissen, kein
  Verlauf über mehrere Besuche.

## Empfehlung

1. **PipSqueak 3 nicht als Modell für Figuren, Absichtsdeutung oder Planung
   festlegen.** Die Geschwindigkeit ist gut, die Verlässlichkeit reicht nicht.
2. Unabhängig vom Modell für den Entwurf von C: Fristen, Dauern, Halt,
   Streichen erledigter Schritte und Vorrangregeln gehören in die Kanonlogik.
   Die Persona-Beispiele müssen aus jedem abgeleiteten Modell entfernt sein.
   JSON-Rollen brauchen ein erzwungenes Schema.
3. Freie Prosa nicht als gesichert behandeln. Bei dünnem Inhalt die bestätigte
   Kurzfassung direkt ausgeben, ohne Modell.
4. Als nächsten Schritt, nach Freigabe: denselben Fallsatz mit anderen bereits
   installierten Modellen laufen lassen und für die Planung den Denkmodus
   mit allen Planungsfällen messen. Vorher Deutsch und Stimmen an einigen
   Rohausgaben selbst abnehmen.

## Nachstellen

```powershell
.\.venv\Scripts\python.exe tests/model_eval/run_eval.py setup
.\.venv\Scripts\python.exe tests/model_eval/run_eval.py run
.\.venv\Scripts\python.exe tests/model_eval/run_eval.py report var/model_eval/<Lauf>
```

Voraussetzung ist das lokal installierte Original und ein laufender
Ollama-Dienst. Ein Lauf dauert rund 30 Minuten.
