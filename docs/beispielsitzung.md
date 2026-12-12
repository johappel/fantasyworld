# Endlose Geschichtenwelt – Beispielsitzung

Dec 12, 2026 · @Joachim Happel

Diese Sitzung spielt eine Episode von rund 45 Minuten durch, vom ersten Wort des Erzählers bis zur Vorschau auf die nächste Herausforderung. Sie zeigt jedes Konzept der [Ideenskizze](https://claude.ai/artifact/UJWNegipgtm1xSuUHUf3Vg) an einer Stelle, an der es gebraucht wird, und leitet daraus am Ende die Anforderungen an das Datenmodell des Kanons ab.

So ist sie zu lesen:

- **Zitate** sind, was der Spieler hört (Erzähler oder Figuren).
- **\[Klick\]** markiert die vorgeschlagenen Optionen an einer Wegmarke; die gewählte ist fett.
- **Kanon-Blöcke** (als Code gesetzt) zeigen, welche Einträge entstehen (`+`), sich ändern (`~`) oder festgelegt werden (`!`). Sie sind Skizzen, kein fertiges Schema.

Einstellungen dieser Sitzung: Schwierigkeit „Abenteuer“, Rolle zwischen Zeuge und Getriebenem, Verhältnis Hören zu Handeln etwa 60 : 40. Alle Namen und Orte sind für dieses Beispiel erfunden.

## Szene 1: Einstieg mit Erzähler und Herkunft

Der Spieler legt nur einen kleinen Kern seiner Herkunft fest; alles andere bleibt offen, bis die Geschichte es braucht.

**Hörphase.** Schwarzer Bildschirm, Wasserrauschen. Dann die Erzählerstimme, ruhig und etwas rau:

> „Der Nebel liegt tief über dem Schilfland am Grauwasser. Ein Boot treibt ans Ufer, und darin liegst du. Bevor du die Augen öffnest, sag mir: Woher kommst du?“

**\[Klick\]** Volk, drei Vorschläge aus dem Seed der Welt:

- **Flussvolk von Vell** – Boote, Lieder, ein Leben auf dem Wasser
- Bergvolk der Harnek – Stein, Zoll, strenge Ordnung
- „Ich weiß es nicht“ – die Herkunft bleibt ganz offen

> „Und was trägst du mit dir, das noch nicht verheilt ist?“

**\[Klick\]** Offene Wunde:

- Ein Haus, das du verloren hast
- **Deine Schwester Lenja, die du zurückgelassen hast**
- Eine Schuld bei jemandem, dessen Namen du vergessen hast

**\[Klick\]** Haltung für den Anfang: vorsichtig · **neugierig** · mutig · misstrauisch

Der Erzähler fragt nicht nach Beruf, Alter oder Vergangenheit. Das Szenenbild erscheint: ein schmales Boot im Schilf, dahinter die Pfähle eines Fährdorfs. Die Figur des Protagonisten bekommt hier ihr Referenzbild, die Stimme des Erzählers liegt schon fest.

> „Du öffnest die Augen. Kolmsfurt. Die Fähre, die hier einmal übersetzte, ist nicht mehr da.“

```yaml
+ protagonist P1
    volk: Flussvolk von Vell          ! Wahrheit (vom Spieler gewählt)
    wunde: Schwester Lenja zurückgelassen  ! Wahrheit, Details offen
    beruf: offen
    vergangenheit.kriegsdienst: offen
    haltung: neugierig                (änderbar, steuert Auto-Entscheidungen)
    rolle: Abenteuer / Getriebener-leicht
    referenzbild: img_p1_v1
+ ort Kolmsfurt (Ebene: Ort, Region Schilfland)  detail: grob
+ chronik P1 [1] „Am Grauwasser angespült, ohne Erinnerung an die Überfahrt“
```

Der Kern ist bewusst klein. Die Felder mit `offen` sind keine Lücken, sondern ein Versprechen: Sie werden erst gefüllt, wenn jemand hinschaut (vgl. Szene 4).

## Szene 2: Beziehungen mit Gedächtnis

In Kolmsfurt trifft der Protagonist vier Beziehungspartner; technisch sind alle gleich gebaut, nur ihr Muster unterscheidet sich.

| Partner | Art | Muster (Archetyp, Ziel, Wert) | Was er verbirgt |
| --- | --- | --- | --- |
| Oda, die Fährfrau | NPC | Hüterin; will die Fähre zurück; Wert: Treue zum Dorf | Ihr Sohn Kerr arbeitet für die Zollherren am Damm |
| Asche, ein streunender Hund | Tier | Gefährte; will Futter und Wärme; Wert: Treue gegen Treue | – |
| Die Schlickmutter | Monster | Bedrohung mit Grund; will ihre Brut schützen; Wert: Revier | Ihr Gelege liegt hinter dem neuen Damm |
| Der Stille Herr | Macht | Flussgeist der Ertrunkenen; will Erinnerungen; Wert: Gleichgewicht | Weiß, wohin die Grauflut führt |

**Gespräch mit Oda (Handlungsphase).** Die Spannungsfrage kommt aus dem Kanon: Oda will jemanden, der zum Wrack der Fähre hinausfährt, und sie verbirgt, wo ihr Sohn ist.

> Oda: „Flussvolk, was? Die rudern wenigstens. Die Fähre liegt draußen im Schlick. Seit drei Wochen kommt keiner mehr rüber.“

**\[Klick\]** freundlich nachfragen · **nach dem Dorf fragen** · Hilfe anbieten · (frei sprechen)

Der Erzähler formuliert die Frage des Protagonisten. Oda antwortet kurz und weicht beim Damm aus (Schicht „Oberfläche“). Nach drei Wechseln wird sie ungeduldig: „Ich hab Netze zu flicken.“ Das Gespräch endet von selbst, aber es hat etwas bewegt: Sie hat den Damm erwähnt und dann geschwiegen.

**Begegnung mit Asche.** Ein grauer Hund folgt dem Protagonisten zum Steg.

**\[Klick\]** **Brot teilen** · wegscheuchen · ignorieren

Asche frisst und bleibt. Das ist noch keine Freundschaft, aber eine Erinnerung, auf die später etwas aufbauen kann.

```yaml
+ beziehung P1 ↔ Oda
    vertrauen: 1 (von -5..+5)   geduld_heute: erschöpft
    schicht_offen: oberfläche
    erinnerung[Oda]: „Der Fremde hat nach dem Dorf gefragt, nicht nach Geld.“
+ beziehung P1 ↔ Asche
    vertrauen: 1   erinnerung[Asche]: „Brot am Steg“
+ geheimnis G1 (Halter: Oda) „Kerr arbeitet am Damm“  schicht: geheimnis
+ spannungsfrage S1 „Was ist mit der Fähre passiert?“  quelle: Oda
~ ort Kolmsfurt  detail: grob → mittel (Steg, Netzschuppen, Odas Haus)
```

Die Erinnerung liegt bei der Figur, nicht beim Spieler: Oda erinnert sich an *ihre* Deutung, nicht an ein Protokoll.

## Szene 3: Wegmarke, Optionen per Klick, Hör- und Handlungsphase

Nach dem Gespräch läuft die Geschichte von selbst weiter. Der Spieler tippt nichts.

**Hörphase (ca. 3 Minuten).** Der Erzähler führt vom Steg durch das Schilf. Hintergrundgeräusche, ein Szenenbild pro Absatz, Asche trottet nebenher. Unterwegs hört man Gerede im Dorf: Die Fähre sei „verflucht“, die Zollherren am Damm wollten sie nicht freigeben. Das sind Gürüchte, noch keine Wahrheit.

Dann eine Glocke, ein einzelner heller Ton. Die Wegmarke ist erreicht.

> „Am Rand des Schilfs teilt sich der Pfad. Links führt ein Steg zum Wrack der Fähre, rechts ein Karrenweg zum Damm. Hinter dir ruft Oda, aber sie ruft nicht nach dir.“

**Handlungsphase.** Das Tempo wechselt: die Musik wird leiser, der Erzähler hält an. Das LLM schlägt vier Optionen vor, bewusst aus verschiedenen Handlungsarten:

| Option | Handlungsart | Folge (dem Spieler nicht gezeigt) |
| --- | --- | --- |
| **Zum Wrack rudern** | Wegentscheidung | Der Weg zum Damm läuft ohne ihn weiter |
| Zum Damm gehen | Wegentscheidung | Das Wrack bleibt unberührt, Odas Geheimnis kommt eher ans Licht |
| Den Netzschuppen durchsuchen | Nachforschen | Tiefere Schicht der Weltgeschichte, aber Oda wird misstrauisch |
| Odas Rufen folgen | Beziehung | Vertrauen steigt, die Wegmarke wird verschoben |

Dazu: eine Zeile für freie Eingabe und die Haltung (neugierig, geändert auf Wunsch). Der Spieler klickt **Zum Wrack rudern**.

Wartet der Spieler zu lange, greift die automatische Entscheidung: Nach etwa 30 Sekunden wählt das System nach der Haltung „neugierig“. Hier wäre das ebenfalls das Wrack. Unumkehrbares, etwa Tod oder Verrat, wird nie automatisch entschieden; dann wartet die Geschichte.

**Zurück in die Hörphase.** Das Rudern, der Nebel und der erste Blick auf das Wrack laufen als Erzählung. Parallel passiert, was der Spieler nicht sieht: Am Damm wird die Frist der Zollherren hart.

```yaml
+ wegmarke W1 (Ort: Schilfrand)  optionen: [wrack, damm, schuppen, oda]
    gewählt: wrack  ·  modus: klick  ·  haltung: neugierig
+ geschichte[Pfad Damm] läuft ohne P1 weiter  (hinweis_später: Bote, Gegenstand)
+ gerücht R1 „Die Fähre ist verflucht“  wahrheit: offen  verbreitet_von: Dorf
+ gerücht R2 „Die Zollherren halten die Fähre zurück“  wahrheit: offen
~ phase: hören → handeln → hören   (Verhältnis nach Spielereinstellung)
~ chronik P1 [2] „Entschied sich am Schilfrand für das Wrack“
```

Wichtig: Der nicht gewählte Pfad wird nicht gelöscht, sondern läuft als eigener Strang weiter. Der Spieler erfährt davon später durch Boten, Gerücht oder einen Gegenstand.

## Szene 4: Wahrheit gegen Glauben (Erinnern vs. Sagen)

Am Wrack wartet Brand, ein Zollwächter des Damms. Er mustert den Protagonisten und spricht ihn an, bevor der Erzähler es einordnen kann.

> Brand: „Dich kenne ich. Du warst doch Soldat, damals an der Harnek-Furt?“

Das Feld `vergangenheit.kriegsdienst` ist noch `offen`. Brand hat also eine Behauptung aufgestellt, aber nichts im Kanon gilt. Der Erzähler hält kurz an.

**\[Klick\]** **Ich erinnere mich: Ich habe nie gekämpft.** · Ich erinnere mich: Ich war Soldat. · Brand antworten, ohne den Erzähler zu fragen

Der Spieler wählt den ersten Kanal, **Erinnern**, gerichtet an den Erzähler. Weil das Feld noch offen ist, hat er Vorrang:

> Erzähler: „Es stimmt. Du hast nie eine Waffe gegen einen Menschen erhoben. Du hasst Krieg, seit du ihn als Kind am Fluss gesehen hast.“

Die Wahrheit steht jetzt fest. Brand hält dagegen an seinem Glauben fest, denn er hat den Protagonisten ja gesehen:

> Brand: „Komisch. Der Mann an der Furt hatte dein Gesicht.“

```yaml
! protagonist P1.vergangenheit.kriegsdienst = nie   (Wahrheit, gesetzt per Erinnern, Quelle: Spieler)
! protagonist P1.hintergrund += „hat als Kind Krieg am Fluss gesehen“   (vom Erzähler ergänzt, an Wahrheit gebunden)
+ glaube[Brand → P1] „war Soldat an der Harnek-Furt“   sicherheit: hoch   herkunft: gesehen
+ spannungsfrage S2 „Wer war der Mann an der Furt mit P1s Gesicht?“   quelle: Widerspruch Wahrheit/Glaube
+ beziehung P1 ↔ Brand   vertrauen: -1
```

Zwei Schichten, die das Datenmodell trennen muss: Die **Wahrheit** (kriegsdienst = nie) gilt für den Kanon, der **Glaube** von Brand ist ein eigener Eintrag mit Herkunft und Sicherheit. Der Konflikt zwischen beiden erzeugt automatisch die Spannungsfrage S2, ein Doppelgänger oder eine Verwechslung.

**Der zweite Kanal: Sagen.** Später am Wrack fragt Brand nach einem Passierschein. Der Protagonist hat keinen, aber der Spieler wählt:

**\[Klick\]** **Sagen: „Den hat mir Oda gegeben.“** · Sagen: „Ich habe keinen.“ · Das Thema wechseln

Das ist eine Behauptung an eine Figur, und sie darf eine Lüge sein. Sie ändert nie die Wahrheit, nur den Glauben. Das System prüft: Brand kennt Oda, glaubt ihr aber nicht viel, und er hat keinen Beweis. Er glaubt halb.

```yaml
+ glaube[Brand → P1] „Oda hat P1 einen Passierschein gegeben“   sicherheit: mittel   herkunft: Behauptung
+ lüge L1 (Sprecher P1, Adressat Brand)   wahrheit: falsch   status: ungeprüft
    kann_auffliegen_durch: [Oda befragt, Passierscheinliste]
```

Später wird es teuer. Fragt Brand Oda und sie verneint, fliegt die Lüge auf: Vertrauen sinkt bei Brand und bei Oda (Odas Name wurde missbraucht). Wird die Lüge geglaubt, bleibt sie im Kanon und kann zurückkommen.

**Der Widerspruch gegen eine feste Wahrheit.** Wollte der Spieler nun sagen „Ich war doch Soldat“, wäre das eine Lüge gegen die eigene Wahrheit. Das System würde sie zulassen, aber als Lüge markieren; ein Erinnern gegen die Wahrheit lehnt der Erzähler knapp ab („So war es nicht.“). Ist unklar, was gemeint ist, fragt er nach: „Erinnerst du dich daran, oder willst du es nur behaupten?“

## Szene 5: Zoom der Karte

Die Karte folgt der Handlung und lässt sich jederzeit von Hand verändern. Sie zeigt immer nur so viel, wie der Spieler gesehen hat.

| Moment | Zoomstufe | Was die Karte zeigt |
| --- | --- | --- |
| Die Fahrt durch das Schilf (Hörphase) | Region | Schilfland als Fläche, Kolmsfurt, der Damm als Strich; der Rest im Nebel |
| Ankunft am Wrack (Handlungsphase) | Ort | Skizze des Wracks: Bug, Laderaum, Steg, Kolmsfurt am Rand |
| Der Protagonist öffnet die Luke | Szene | Der Laderaum mit Kisten, einem Wasserfleck, einer Schrift im Holz |
| Der Spieler tippt auf das Wort „Damm“ in der Karte | Region | Erste grobe Umrisse des Damms und einer Siedlung dahinter |

**Ablauf.** Die Handlung schlägt die Stufe vor (Reise → Landkarte, Erkundung → Ortsplan, Begegnung → Szene). Der Spieler zoomt von sich aus aus dem Laderaum zurück auf die Region, um zu sehen, wo er ist. Die Landkarte zeigt jetzt neu: einen kleinen Marker am Wrack („gesehen“) und einen zweiten am Damm („erwähnt, nie besucht“).

Im Laderaum fällt dem Spieler beim Hinschauen etwas auf. Das Detail entsteht erst jetzt:

> „In das Holz sind Zeichen geritzt, noch frisch. Eine kleine Hand, die ein Boot zeichnet.“

```yaml
+ ort Wrack der Fähre  (Ebene: Ort, übergeordnet: Kolmsfurt)  detail: mittel
+ ort Laderaum (Ebene: Szene, übergeordnet: Wrack)   detail: hoch
    objekte: [Kisten (leer), Wasserfleck, Ritzzeichen Z1]
+ gegenstand Z1 „Ritzzeichnung: Hand mit Boot“   fundort: Laderaum   bedeutung: offen
~ ort Schilfland  (Ebene: Region)  detail: nebel → grob
+ ort Damm  (Ebene: Region-Rand)  status: erwähnt, nie besucht   detail: nebel
+ karte P1  sichtbare_orte: [Kolmsfurt, Wrack, Laderaum]   marker: [gesehen, erwähnt]
```

Die Ebenen sind echte Eltern-Kind-Beziehungen im Kanon (Welt → Land → Region → Ort → Szene). Ein Eintrag „weiß“, wie genau er schon ist; was nie besucht wurde, bleibt grob oder im Nebel und wird erst bei Bedarf erzeugt. Was einmal erzeugt wurde, bleibt, auch wenn man es ein Jahr lang nicht ansieht.

## Szene 6: Beziehung einlösen

Brand hat die Lüge aus Szene 4 geprüft und kommt mit zwei Zollknechten zurück. Er will den Protagonisten zum Damm bringen. Hier endet die Hörphase abrupt, denn die Glocke klingt – eine Wegmarke mit Druck.

> „Brand hat Oda gefragt. Sie hat gesagt, sie habe nie einen Passierschein ausgestellt. Er legt die Hand an den Gurt.“

Die Lüge fliegt auf. Das Vertrauen sinkt, bevor der Spieler handeln kann:

```yaml
~ lüge L1  status: ungeprüft → aufgeflogen
~ beziehung P1 ↔ Brand   vertrauen: -1 → -3
~ beziehung P1 ↔ Oda    vertrauen: 1 → -1   erinnerung[Oda] += „Er hat meinen Namen benutzt.“
```

**\[Klick\]** vier Optionen, aus vier Handlungsarten:

| Option | Handlungsart | Kosten |
| --- | --- | --- |
| Fliehen | Handlung im Moment | Brand wird zum Verfolger, Odas Dorf wird unsicher |
| Verhandeln | Freies Gespräch | Brand sucht eine Gegenleistung, die er nicht bekommt |
| **Asche bitten, die Zollknechte abzulenken** | Beziehung einlösen | Asche riskiert sich, Beziehung wird belastet |
| Den Stillen Herrn um Hilfe rufen | Beziehung einlösen | Pakt mit Preis |

Der Spieler nimmt die dritte. Der Hund hat Brot am Steg bekommen (Szene 2), also hat die Beziehung Kapital. Der Erzähler weiß das aus dem Kanon:

> „Asche zögert nicht. Er rennt bellend an den Knechten vorbei, einer stolpert. Brand schreit. Du hast zwei Atemzüge.“

Der Protagonist entkommt, aber Asche wird am Bein getroffen. Die Beziehung hat funktioniert, und sie hat etwas gekostet.

```yaml
~ beziehung P1 ↔ Asche   vertrauen: 1 → 3  (hat geholfen)
    ressource_eingelöst: „Ablenkung“   kosten: Asche verletzt (zustand: lahmt)
    schuld: P1 schuldet Asche (offen)   ablauf: bei nächster Gelegenheit
+ ereignis E7 „Asche lenkte die Zollknechte ab“   beteiligte: [P1, Asche, Brand]
~ zustand Asche  gesundheit: lahmt   (bleibt, bis geheilt)
```

Die Beziehung wurde als Ressource genutzt („Hilfe“), aber der Preis ist real: Der Hund lahmt, und eine Schuld bleibt. Würde der Spieler Asche ein zweites Mal so einsetzen, ohne etwas zurückzugeben, verspielt er das Vertrauen. Genau das unterscheidet Beziehung vom reinen Tausch.

**Die vierte Option hätte** den Stillen Herrn gerufen und einen Pakt eröffnet: Der Spieler hätte etwas bekommen und im Gegenzug eine Erinnerung hergegeben. Auch das wäre ein Kanon-Eintrag gewesen (`pakt`, `preis`, `fällig_wenn`), der erst Wochen später wieder auftaucht.

## Szene 7: Ein Abend in der Schenke, ohne Auftrag

Nach der Flucht ruht die Handlung. Der Protagonist kommt bei Dunkelheit in die Schenke „Zum Nassen Hund" in Kolmsfurt. Hier gibt es keine Wegmarke und keine Spannungsfrage. Das System legt nur Menschen in den Raum, die selbst etwas tun und etwas wollen.

**Wer im Raum ist.** Der Kanon führt sie als Figuren mit Tagesablauf, Laune und Gewohnheit, aber ohne Auftrag für den Spieler:

| Figur | Was sie gerade tut | Was sie will (für sich) | Auftrag an P1 |
| --- | --- | --- | --- |
| Mira, die Schankwirtin | Gläser spülen, den Raum im Blick | Einen ruhigen Abend; neugierig auf Fremde, aber vorsichtig | keiner |
| Torwen, ein Druide | Sitzt am Fenster, schnitzt an einem Zweig | Wissen, ob Menschen noch zuhören können | keiner |
| Familie Hesch (Bauer, Frau, zwei Kinder) | Essen, streiten leise über die Ernte | Satt werden, die Kinder ins Bett bringen | keiner |

Der Erzähler beschreibt kurz den Raum (Feuer, Geruch von Bier und nassem Fell) und lässt Asche sich unter den Tisch legen. Dann hält er an, aber ohne Glocke. Es gibt keine vier Optionen, sondern Einladungen:

**\[Klick\]** Zu Mira an den Tresen · **Zu Torwen ans Fenster** · Den Heschs zuhören · Einfach sitzen und zuhören

Der vierte Punkt ist ernst gemeint: Wer sitzen bleibt, bekommt den Raum als Hörstück. Gespräche an den Nachbartischen laufen weiter, Gerüchte fallen, und nichts verlangt eine Entscheidung.

**Gespräch mit Torwen.** Weil kein Ziel hinterlegt ist, folgt das Gespräch dem, was Torwen selbst beschäftigt: Er fragt den Protagonisten, woran er glaubt, wenn er an den Fluss denkt. Das System braucht dafür keine Aufgabe, nur Werte und eine Haltung der Figur.

> Torwen: „Du hast das Flussvolk in den Augen. Sag, was ist ein Fluss, der niemanden mehr ertränkt: ein Geschenk oder ein Schuldschein?"

**\[Klick\]** Ein Geschenk · **Ein Schuldschein** · Ein Fluss ist kein Gläubiger · (frei sprechen)

Der Spieler wählt die Haltung „Schuldschein". Torwen widerspricht freundlich, bringt die Gegenposition des Waldes, und das Gespräch geht in drei, vier Wechseln tiefer. Es ändert nichts an der Handlung, aber an der Figur: Torwen erinnert sich, wie P1 denkt. Die Antwort wird zu einer Haltung im Kanon, die später ein Pakt mit dem Stillen Herrn oder eine Begegnung mit Torwens Orden färben kann.

**Gespräch mit Mira.** Später, wenn die Schenke leerer wird:

> Mira: „Du riechst nach Schilf und Ärger. Soll ich fragen, oder trinkst du erst?"

**\[Klick\]** **Erst trinken** · Fragen lassen · Zurückfragen

Das Gespräch entwickelt sich mit Lust am Spiel, aber ohne Ziel. Mira lässt den Protagonisten nicht in ihre Geschichte, bevor er etwas von sich gibt: Vertrauen öffnet die nächste Schicht. Sie hat einen verstorbenen Mann, aber das bleibt Schicht „Geheimnis" und kommt erst, wenn er wiederkommt.

**Warum die Geschichte sich nicht verliert.** Drei Leitplanken halten sie zusammen, ohne die Szene zu steuern:

- **Der Erzähler lenkt nicht, er holt zurück.** Wenn ein Gespräch dreht oder leer läuft, wird es beendet, nicht durch Auftrag, sondern durch Welt: Mira muss abräumen, ein Kind weint, die Tür geht auf.
- **Alles, was entsteht, wird festgehalten.** Auch ohne Auftrag landen Haltungen, Erinnerungen und Beziehungen im Kanon und können später aufgegriffen werden.
- **Die Welt hat ihren Rhythmus.** Am Ende fällt die Nacht, der Spieler schläft, der Morgen kommt, und die Figuren haben sich verändert, weil Zeit vergangen ist. Das Klopfen im Wrack (Vorschau V1) wartet.

```yaml
+ ort Schenke „Zum Nassen Hund" (Ebene: Szene, übergeordnet: Kolmsfurt)  tageszeit: abend
+ figur Mira (Schankwirtin)   tagesablauf: [abends: Tresen, nachts: abräumen]   laune: aufmerksam
    ziel_eigen: ruhiger Abend   auftrag_für_P1: keiner   geheimnis G2: „ihr Mann ertrank im Fluss"  schicht: geheimnis
+ figur Torwen (Druide)   ziel_eigen: zuhören   wert: Gleichgewicht   auftrag_für_P1: keiner
+ gruppe Familie Hesch   mitglieder: [Bauer, Frau, Kind1, Kind2]   sorge: Ernte
+ beziehung P1 ↔ Mira   vertrauen: 0 → 1   erinnerung[Mira]: „Trank erst, fragte nicht zurück"
+ beziehung P1 ↔ Torwen   vertrauen: 0 → 2   erinnerung[Torwen]: „Ein Fluss ist ein Schuldschein"
+ haltung P1 „Der Fluss ist eine Schuld"   quelle: Gespräch Torwen   wirkt_auf: [Pakte, Gespräche mit Torwen]
~ weltuhr: Abend → Nacht → Morgen   figurenzustände fortgeschrieben
~ phase: handeln (offen) → hören (Nacht) → hören (Morgen)
~ chronik P1 [7] „Einen Abend im Nassen Hund verbracht"
```

Das Modell unterscheidet hier zwischen **Figur mit Auftrag** (Teil eines Bogens) und **Figur ohne Auftrag** (Teil der Welt). Beide sind gleich gebaut; nur das Feld `auftrag_für_P1` ist leer. Das ist keine Lücke, sondern der Zweck: Die Welt hat Menschen, die man ansprechen kann, wenn man will, und sonst nicht stören.

## Szene 7b: Kann Mira Gefährtin werden? Vertrauen über Zeit

Beim Abschied fragt der Protagonist am ersten Abend spontan: „Komm mit mir.“ Das System erlaubt die Frage, aber die Antwort kommt aus Miras Stand, nicht aus dem Wunsch des Spielers.

> Mira: „Du kennst mich seit einem Abend. Ich kenne dich nicht mal von nass bis trocken. Komm wieder, wenn du weißt, wohin du gehst.“

Das ist ein **„Noch nicht“ mit Begründung**, kein Nein und kein Ja. Der Kanon hält fest, was ihr fehlt: Vertrauen (steht bei 1, nötig wäre etwa 4) und ein Grund, die Schenke zu verlassen. Der Spieler erfährt beides nicht als Zahl, sondern als Satz.

**Wie es wächst.** Über mehrere Besuche, oft Wochen Spielzeit auseinander:

| Besuch | Was geschieht | Vertrauen | Wirkung |
| --- | --- | --- | --- |
| 1 (Abend) | Erst trinken, nicht fragen | 1 | Mira merkt: er drängt nicht |
| 2 | P1 bringt ihr Aschenblüten aus dem Schilf, weil sie am Fluss einmal davon sprach | 2 | Erinnerung wird eingelöst: er hat zugehört |
| 3 | P1 war beim Damm, kommt verletzt zurück, sie verbindet ihn, und er erzählt ihr von der Fähre | 3 | Schicht „Geheimnis“ öffnet sich: ihr Mann ertrank an der Fähre |
| 4 | P1 findet einen Hinweis zu ihrem Mann (Z1) und gibt ihn ihr ohne Gegenleistung | 5 | Sie hat jetzt einen eigenen Grund mitzukommen |

Entscheidend ist, dass **Vertrauen und Anlass zusammenkommen**. Ohne Anlass bleibt sie, auch bei hohem Vertrauen: dann ist sie eine Freundin, keine Gefährtin. Ohne Vertrauen ist ein Anlass nur ein Risiko, das sie nicht eingeht.

**Der Moment.** Erst nach Besuch 4 fragt der Spieler noch einmal. Diesmal kommt die Antwort aus ihrem Wert:

> Mira: „Ich wollte seit Jahren fragen, wer ihn übergesetzt hat. Wenn du mich mitnimmst, frage ich selbst. Aber die Schenke bleibt, und ich komme zurück.“

Sie sagt Ja mit **Bedingung**. Gefährte sind keine Besitztümer.

```yaml
~ figur Mira   status: ortsgebunden → gefährtin   heimat: Kolmsfurt (Stärke 7/10)
    bedingung: „Rückkehr zur Schenke“   eigenes_ziel: „erfahren, wer ihren Mann übersetzte“
    tagesablauf: folgt P1   zustand: aufgebrochen
~ beziehung P1 ↔ Mira   vertrauen: 1 → 5   schichten_offen: [oberfläche, geheimnis]
    erinnerungen[Mira] += [Zuhören, Aschenblüten, Verband, Hinweis Z1]
    schuld: Mira schuldet P1 (offen)   erwartet: P1 hilft bei Zielfrage
+ gruppe G1 [P1, Asche, Mira]   rollen: [Führer, Gefährte, Gefährtin]
~ ort Schenke   zustand: Vertretung (Tilda)   gerücht: „Mira ist mit dem Fremden weg“
~ geheimnis G2   status: Mira kennt ihn, P1 kennt ihn   weitergegeben: ja
+ beziehung Mira ↔ Torwen   spannung: Torwen warnt sie vor dem Fluss
```

**Folgen für die Region.** Die Welt wartet nicht still. Die Schenke bekommt eine Vertretung, Stammgäste reden, die Heschs vermissen ihre Schankwirtin. Kommt der Protagonist zurück, ohne sie, heißt es: „Wo hast du sie gelassen?“ Die Heimat ist ein Wert, kein Zaun.

**Und wenn sie Nein sagt?** Dann hat sie Nein gesagt, und der Spieler kann es nicht erzwingen. Das Nein ist im Kanon ebenso real, mit Grund und Zeitpunkt. Es kann sich später ändern, wenn sich Vertrauen oder Anlass ändern, oder nie.

## Szene 7c: Mira schmiedet im Hintergrund eine Intrige

Später lernt der Protagonist in Vessin, zwei Tagesreisen entfernt, die Bogenschützin Kaira kennen. Sie ist spannender als Mira, und er wählt sie als Gefährtin. Mira lässt er stehen: Beim vierten Besuch in Kolmsfurt kommt er nicht mehr, ohne es zu sagen. Der Kanon vermerkt das als **Bruch**, nicht als Ereignis, bei dem Mira dabei wäre.

**Was in der Welt geschieht, während P1 weg ist.** Die Weltuhr läuft, die Figuren werden weiter fortgeschrieben, aber nur grob und nur so weit, wie es Folgen hat. Mira ist gekränkt, hat Schulden (sie hatte ihm Hoffnung gemacht, ihren Mann zu suchen) und kennt Brand, den Zollwächter aus Szene 4. Das Modell prüft ihre Werte, ihr Ziel und ihre Möglichkeiten und lässt sie handeln:

```yaml
~ beziehung Mira → P1   vertrauen: 5 → -2   gefühl: gekränkt → verbittert   anlass: Bruch (kein Abschied)
+ ziel Mira  „P1 soll fühlen, was Zurücklassen heißt“   art: Rache   offenheit: verdeckt
+ intrige I1 (Trägerin Mira)   mittel: [Wissen aus Szene 7b, Kontakt Brand, Gerüchte]
    plan: „Brand erfährt, dass P1 die Lüge mit Odas Namen erzählt hat und an der Fähre war“
    status: läuft   sichtbar_für_P1: nein   nächste_schritte: [Brief, Gerüchte, Hinweis an Oda]
```

Entscheidend: Mira handelt nur mit dem, was sie weiß. Der Kanon unterscheidet, was sie weiter erzählen **kann** (sie war dabei, sie hat ihm zugehört) und was sie nicht weiß. So bleibt die Intrige glaubwürdig und wird nicht zur Allmacht.

**Wie P1 davon erfährt, ohne Mira zu begegnen.** Ein Weg zur Kenntnis muss durch die Welt laufen, nie durch ein Hinweisfenster. Drei Kanäle:

| Kanal | Wie es aussieht | Warum er es erfährt |
| --- | --- | --- |
| Folge | In Vessin hält ihn ein Zollknecht an: „Du bist der, der Odas Namen missbraucht hat.“ | Die Intrige hat Wirkung; Brand hat die Nachricht weitergegeben |
| Bote | Oda schickt einen Jungen mit einem Brief: „Ich habe von dir gehört, und es war nicht nett.“ | Oda ist Beziehungspartnerin mit Erinnerung und will Aufklärung |
| Gerücht | Am Lagerfeuer erzählen Händler vom „Mann, der Frauen im Stich lässt und mit Lügen reist“ | Gerüchte laufen über Orte; sein Ruf hat sich geändert |

Der Spieler spürt zuerst eine **Folge**, noch ohne Namen. Erst nach und nach, durch Nachforschen (Zeugen befragen, Oda aufsuchen, einen Brief lesen), fällt der Name Mira. Das ist Spannung aus Beziehung und nicht aus Auftrag.

> Erzähler: „Der Knecht lacht nicht. Er sagt nur: ‚Eine Frau aus Kolmsfurt lässt dich grüßen.‘ Du hast niemandem in Kolmsfurt Grüße aufgetragen.“

```yaml
+ gerücht R3 „P1 lügt und lässt Leute stehen“   verbreitet_von: [Brand, Händler]   wahrheit: teilweise wahr
~ ruf P1  region Schilfland: -2   region Vessin: -1
+ spannungsfrage S3 „Wer arbeitet gegen P1?“   quelle: Folge der Intrige   aufgelöst_durch: [Nachforschen, Oda, Brief]
~ intrige I1  sichtbar_für_P1: teilweise
```

**Was P1 dann tun kann.** Er kann sich entschuldigen, ihr schreiben, es ignorieren oder Mira gezielt widersprechen: „Sagen“ an Brand, „Erinnern“ an den Erzähler. Eine Rache, die ankommt, ist auch eine Beziehung, und sie wird nicht einfach gelöscht. Wer sie ernst nimmt, kann sie wenden: Mira ist später vielleicht wieder ansprechbar, aber nicht mehr dieselbe.

**Warum das nicht beliebig wirkt.** Die Intrige folgt aus Werten und Gefühl der Figur, hat begrenzte Mittel und lässt Spuren, die der Spieler lesen kann. Die Beziehungen aus Szene 7b sind damit nicht nur Gewinn, sondern auch Haftung. Wer Vertrauen aufbaut und bricht, zahlt später.

## Szene 8: Die Weltlage, eine Ebene zwischen Episode und ewigem Bogen

Bisher gab es zwei Ebenen: die Episode (Wochen, abschließbar) und den ewigen Bogen (Finsternis gegen Licht, nie zu Ende). Dazwischen fehlt, was im echten Leben unseren Alltag am stärksten verändert: **Zeitgeschehen**. Gesetze, Erlasse, Ernten, Hungersnöte, Bündnisse, Drohungen, Kriege, Naturkatastrophen, Klimawandel. Es ist weder Auftrag noch Mythos, sondern der Rahmen, in dem alle Figuren leben.

| Ebene | Dauer | Wer sie treibt | Beispiel in Kolmsfurt |
| --- | --- | --- | --- |
| Ewiger Bogen | endlos | Mythos, Seed | Die Finsternis kehrt zurück |
| **Weltlage (Zeitgeschehen)** | Monate bis Jahre, wandelbar | Fraktionen, Natur, Wirtschaft, Zufall | Der Damm: neuer Zoll, Dürre, Streit zwischen Flussvolk und Zollherren |
| Episodenbogen | Stunden bis Wochen | Muster, Spieleraktion | Die Fähre von Kolmsfurt |

**Wie die Weltlage entsteht.** Sie wird nicht erzählt, sondern aus dem Geschäft der Welt geschaltet: Fraktionen haben Interessen, Orte haben Vorräte, die Natur hat Zyklen. Pro Spielzeit-Monat „würfelt“ das System innerhalb von Regeln, was geschieht, und schreibt es als **Zeitgeschehen** in den Kanon.

In Kolmsfurt sieht das so aus:

```yaml
+ zeitgeschehen Z1 „Der Zollherr am Damm erließ einen neuen Zoll auf Flüsse“
    art: erlass   träger: Fraktion Zollherren   ort: Region Schilfland
    laufzeit: unbefristet   wirkt_auf: [Handel, Fähre, Preise]   sichtbar: gerücht → aushänge
+ zeitgeschehen Z2 „Dürre am Oberlauf, Wasserstand sinkt“
    art: natur   träger: Klima   dauer: 3 Monate   wirkt_auf: [Ernte, Schiffbarkeit, Preise]
+ zeitgeschehen Z3 „Flussvolk droht mit Blockade“   art: drohung   träger: Flussvolk   hebel: Wasserwege
~ fraktion Zollherren   interesse: Einnahmen   haltung: hart
~ fraktion Flussvolk   interesse: freie Fahrt   haltung: gereizt
~ ort Kolmsfurt   wohlstand: mittel → niedrig   stimmung: geängstigt
```

**Wie der Spieler es erlebt (Hörphase).** Zeitgeschehen kommt als Hintergrund, nicht als Mission: Preise steigen, im Wirtshaus sinkt die Stimmung, Mira schenkt weniger aus, die Heschs reden über die Ernte. Der Erzähler gibt dazu nur einen Satz:

> „Der Winter kommt früh, und der Fluss ist niedrig wie lange nicht. Am Damm hängt seit gestern ein neuer Aushang.“

Der Spieler muss nichts tun. Das System passt Figuren an: Mira ist angespannter, Torwen predigt Gleichgewicht, Brand hat weniger Geduld. Die Weltlage **färbt** alle Szenen, ohne sie zu lenken.

**Wechselwirkung mit den anderen Ebenen.**

- **Weltlage → Episode:** Der Zoll macht die Fähre zum Streitfall. Die Episode „Fähre“ wäre ohne Z1 nur ein Rätsel.
- **Episode → Weltlage:** Gewinnt P1 die Fähre zurück, ändert das die Lage: Der Zoll wird gelockert oder die Fronten verhärten sich.
- **Weltlage → ewiger Bogen:** Not und Streit sind Futter für die Finsternis; Frieden und gute Ernten schwächen sie.
- **Beziehung → Weltlage:** Wer Torwen, Brand und Mira zusammenbringt, verändert vielleicht die Haltung einer Fraktion.

Das Zeitgeschehen hat ein eigenes Gedächtnis: Ein Krieg endet, hinterlässt aber Narben, Legenden und neue Grenzen. Auch das wird Kanon.

```yaml
~ bogen_episode B1  rückwirkung_von: [Z1, Z3]
~ bogen_ewig B0  nährstoff: Not (Z2) + Streit (Z1/Z3)  trend: wachsend
+ zeitgeschehen_archiv Z1–Z3   status: aktiv   folgen_erinnert_von: [Oda, Brand, Mira]
```

**Wie der ewige Bogen die Weltlage prägt.** Er wirkt als Druck, nicht als Befehl. Der ewige Bogen hat einen Pegel mit Ober- und Untergrenze. Steigt er, werden bestimmte Zeitgeschehen wahrscheinlicher (Dürre, Seuche, harte Erlasse, Misstrauen); sinkt er, werden Ernten, Bündnisse und Frieden wahrscheinlicher. Die Fraktionen entscheiden weiterhin selbst, aber vor anderem Hintergrund. Die Weltlage hat Trägheit, ein einzelnes Ereignis kippt sie nicht, und der Bogen bestimmt zudem, welche Episodenmuster zur Lage passen (bei steigender Finsternis eher „Überwindung des Ungeheuers“, bei sinkender eher „Wiedergeburt“).

```yaml
~ bogen_ewig B0   pegel: 0.55 (finsternis)   grenzen: [0.2, 0.9]   tendenz: steigend
    neigung: {dürre: +, seuche: +, harte_erlasse: +, bündnis: -, gute_ernte: -}
    gegenkraft: licht_träger (offen)
```

**Wie der Protagonist und seine Verbündeten die Bögen beeinflussen.** Sie wirken auf jeder Ebene anders, nie durch Befehl:

| Ebene | Wie P1 wirkt | Wie Verbündete wirken | Beispiel |
| --- | --- | --- | --- |
| Episode | direkt: Entscheidungen, Taten, Lügen, einlösen | mit eigenen Fähigkeiten und Zielen; sie können Wege öffnen oder verschließen | Asche lenkt ab, Mira kennt den Damm |
| Weltlage | indirekt: Ruf, Pakte, Beziehungen zwischen Fraktionen | mit ihren Bindungen: Mira über die Dorfgemeinschaft, Torwen über den Orden | P1 bringt Brand und Oda zusammen, der Zoll wird gelockert |
| Ewiger Bogen | nur über Summen: viele Episoden, Lichtträger, Legenden | Verbündete können Lichtträger werden oder der Finsternis dienen | Träger Torwen stärkt das Licht, Rache von Mira nährt Dunkelheit |

Grundsätze dahinter:

- **Einfluss wird gewogen und nicht gesetzt.** Jede Tat bekommt ein Gewicht für jede Ebene (klein, mittel, groß). Der Pegel des ewigen Bogens bewegt sich nur durch viele Gewichte über lange Zeit.
- **Verbündete bringen eigene Hebel mit.** Ihre Bindungen (Heimat, Orden, Familie) sind Kanäle in die Weltlage, die P1 allein nicht hat. Dafür haben sie eigene Ziele, die Konflikte erzeugen können.
- **Folgen kommen zeitversetzt.** Eine Tat in Episode 1 zeigt sich vielleicht in der Weltlage nach Monaten und im ewigen Bogen nach Jahren.
- **Der Spieler sieht Wirkung, nicht Zahlen.** Er erlebt sie als Gerüchte, Legenden und geänderte Orte, auch als Chronik: „Das Jahr der Fähre“.

```yaml
+ wirkung W1 (Quelle: ereignis E7 „Asche lenkt ab“)
    episode B1: +1 (flucht gelungen)   weltlage Z1: 0   ewig B0: 0
+ wirkung W2 (Quelle: pakt/beziehung P1 ↔ Torwen)
    episode B1: 0   weltlage Z3: -1 (Entschärfung)   ewig B0: -0.01 (licht +)
+ wirkung W3 (Quelle: bruch P1 → Mira, intrige I1)
    episode B1: -1   weltlage: ruf -2   ewig B0: +0.01 (finsternis +)
~ bogen_ewig B0   pegel: 0.55 → 0.55   (kleine Gewichte, Verzögerung: 30 Tage)
```

## Szene 9: Unsichtbare Mächte, die verlässliche Hintergrundordnung

Gottheiten, Geister, Ideologien, Weltanschauungen und magische Kräfte treten selten direkt auf, formen aber alles: was Menschen glauben, fürchten, verbieten und für möglich halten. Damit die Welt glaubwürdig bleibt, brauchen sie ein **Kontinuum**: feste Regeln, ein Gedächtnis und eine Linie, die der Erzähler nicht nach Laune ändert.

**Was der Kanon festhält.** Aus dem Seed (Mythologie, Götter, Völker) entstehen Mächte mit klaren Eigenschaften. Sie sind nicht nur Namen, sondern haben Wesen, Grenzen und Preise:

| Macht | Art | Wesen (fest) | Grenze (fest) | Wie sie wirkt |
| --- | --- | --- | --- | --- |
| Der Stille Herr | Geist des Flusses | Sammelt Erinnerungen der Ertrunkenen; Gleichgewicht | Handelt nur am Wasser, nur gegen Preis | Pakte, Träume, Pegel des Flusses |
| Der Ort-Glaube der Zollherren | Ideologie | Ordnung durch Abgabe; jeder Weg gehört jemandem | Gilt nur, solange Fraktion trägt | Erlasse, Gerüchte, Haltung der Wachen |
| Das Licht | Kosmische Kraft | Sucht Träger und Bündnisse | Nie allein wirksam; braucht Menschen | Gegenpol im ewigen Bogen |
| Der Orden Torwens | Weltanschauung | Gleichgewicht von Wald und Mensch | Heißt Gewalt nur zur Abwehr | Färbt Torwens Antworten und Entscheidungen |

**Drei Regeln für Verlässlichkeit.**

- **Feste Natur, wandelbare Erscheinung.** Wesen und Grenzen einer Macht ändern sich nie spontan. Wie sie erlebt wird (Traum, Zeichen, Traditionen) darf variieren, aber nur innerhalb des Wesens.
- **Jedes Eingreifen hat einen Preis.** Ein Wunder, ein Pakt oder ein Fluch kostet etwas, das der Kanon notiert. So bleibt Magie verlässlich statt beliebig.
- **Glaube ist nicht Wahrheit.** Die Menschen glauben viel über ihre Götter (Wahrheit gegen Glauben wie in Szene 4). Der Kanon kennt, was eine Macht wirklich ist; Figuren, Orden und Erlasse haben ihre eigene Deutung.

**Wie der Spieler sie erlebt.** Selten direkt:

> Erzähler: „Am Ufer riecht es nach nassem Stein. Du weißt nicht, warum du plötzlich an Lenja denkst.“

Ein Zeichen, ein Traum, eine Wendung in einem Gespräch. Erst wenn der Spieler nachforscht, den Namen erfährt oder einen Pakt eingeht, tritt die Macht näher. Ruft P1 den Stillen Herrn (Szene 6), läuft das nach dessen festen Regeln: Er fordert eine Erinnerung, nicht Gold.

```yaml
+ macht M1 „Der Stille Herr“   art: geist   domäne: Fluss Grauwasser
    wesen: [sammelt Erinnerungen, hält Gleichgewicht]   grenzen: [nur am Wasser, nur gegen Preis]
    gedächtnis: [P1 hat noch keinen Pakt, Hinweis: Traum an Lenja]
    wirkt_durch: [pakt, traum, pegel]   sichtbarkeit: verborgen   haltung_zu_P1: neugierig
+ glaube[Torwen → M1] „Ein Geist, der warnt“   sicherheit: mittel   weicht_ab_von: wahrheit
+ glaube[Zollherren → M1] „Aberglaube des Flussvolks“   sicherheit: hoch   weicht_ab_von: wahrheit
~ weltlage Z2 (Dürre)   deutung: [Torwen: Zeichen des Gleichgewichts; Zollherren: Zufall]
~ bogen_ewig B0   verbunden_mit: [M1 (Gleichgewicht), M2 Licht]
```

**Mächte ziehen nicht nur in eine Richtung.** Manche Mächte motivieren, gegen die Neigung des Bogens zu glauben und zu kämpfen: Hoffnung, Trotz, Treue, ein Glaube an Gerechtigkeit, ein Schutzgeist. Sie wirken nicht über Zufall, sondern über Menschen: Wer an sie glaubt, hält durch, widersetzt sich und findet Verbündete. Steigt die Finsternis, wächst in manchen Regionen auch der Gegenglaube. Der Kanon führt deshalb zwei Größen je Macht: Zug (verstärkt die Neigung) und Gegenzug (stärkt Widerstand), und beides hängt an Trägern, die glauben. Verlieren die Träger den Glauben, etwa durch Verrat oder Not, schwindet auch die Wirkung.

**Gefühle als gemeinsame Währung.** Liebe, Freundschaft, Treue, Hilfsbereitschaft und Mut auf der einen Seite, Ehrgeiz, Eifersucht, Rache, Zorn und Angst auf der anderen sind zugleich ganz normales menschliches Handeln und mögliches Werkzeug der Mächte. Dieselbe Regung kann aus der Figur selbst kommen oder von außen verstärkt werden, etwa wenn Populisten Angst und Zorn schüren oder ein Orden Treue und Opferbereitschaft weckt. Der Kanon bildet das ab, indem er bei Gefühlen **Ursache und Verstärkung getrennt** führt:

```yaml
~ gefühl Brand   art: zorn   gegen: Flussvolk   stärke: 0.7
    ursache_eigen: 0.3 (verlorener Bruder an der Furt)
    verstärkt_durch: [M3 Zollglaube (+0.3), Aushänge/Gerüchte Z1 (+0.1)]
    gegenmittel: [vertrauen ↑, Gegenglaube ↑, persönliche Begegnung]
~ gefühl Mira   art: rache   gegen: P1   stärke: 0.6
    ursache_eigen: 0.6 (Bruch)   verstärkt_durch: []   → echte Rache, nicht gesteuert
```

Daraus folgt Verschiedenes für das Erleben. Brands Zorn ist nicht nur seine Sache: Wer das Zollglaubenssystem im Dorf schwächt, indem er etwa Oda und Brand zusammenbringt, senkt auch seinen Zorn. Miras Rache dagegen lässt sich nicht wegreden, nur durch P1s Verhalten ändern. Der Spieler lernt, zwischen **eigener Motivation und Einflussnahme** zu unterscheiden, und kann gezielt dort ansetzen.

Dabei gilt: Machtwirkung ist **kein Freibrief gegen Verantwortung**. Eine Figur bleibt für ihr Handeln verantwortlich, auch wenn sie manipuliert wurde (Schuld, Reue, Vergebung bleiben möglich). Und Mächte dürfen **nur Gefühle verstärken, die schon da sind**; sie erfinden keine Liebe oder Treue aus dem Nichts. So bleibt die Figur glaubwürdig.

**Verbindung zu den anderen Ebenen.** Unsichtbare Mächte wirken auf den ewigen Bogen (Szene 8) in beide Richtungen und färben das Zeitgeschehen: Eine Macht, die sich verärgert zeigt, wird nicht durch Zufall erklärt, sondern durch ihre eigene Haltung. Auch Beziehungen zu ihnen haben Gedächtnis: Wer den Stillen Herrn einmal betrogen hat, wird nicht vergessen, egal wie viele Monate vergehen.

```yaml
+ beziehung P1 ↔ M1   vertrauen: 0   schulden: []   erinnerung[M1]: „P1 dachte an Lenja am Ufer“
~ ewig B0   kräfte: {zug: [M1 (Gleichgewicht, bei Dürre), M3 Zollglaube], gegenzug: [M2 Licht, M4 Trotz der Flussleute]}
```

## Szene 10: Die unausweichliche Herausforderung

Eine Episode wird spannend, wenn am Ende etwas steht, dem der Protagonist trotz aller Versuche nicht ausweichen kann und das sein Leben bedroht. Das ist kein Zufall, sondern ein Aufbau: Die Episode muss **zeigen, dass Ausweichen versucht wurde und scheiterte**, sonst wirkt die Gefahr erzwungen.

**Aufbau in vier Stufen.**

| Stufe | Was geschieht | Was der Spieler merkt |
| --- | --- | --- |
| 1. Bedrohung wird greifbar | Das Klopfen im Wrack (V1) und die Rache aus Szene 7c zeigen: Etwas kommt auf P1 zu | Neugier, leichte Unruhe |
| 2. Ausweichen wird angeboten | Fliehen, Verhandeln, Verbündete schicken, Abwarten sind mögliche Optionen | Das Gefühl, es gebe einen Ausweg |
| 3. Jeder Ausweg schließt sich | Der Fluss fällt durch Dürre, Brand sperrt den Damm, Mira hat den Weg verraten, der Stille Herr fordert seinen Preis | Wachsender Druck, keine einfache Wahl mehr |
| 4. Die Herausforderung steht | Der Wassergeist der Fähre (oder die Zolltruppe) kommt, und P1 muss ihr begegnen | Es geht um das Leben, und alles Aufgebaute zählt |

**Wichtig:** Die Unausweichlichkeit entsteht aus den Beziehungen und der Weltlage der Szenen davor, nicht aus einem Erzählerbefehl. Jede geschlossene Tür hat einen Grund im Kanon (Lüge aus Szene 4, Bruch aus 7c, Dürre aus Szene 8). So fühlt es sich wie eine Folge des eigenen Handelns an.

**In der Szene.** Hörphase endet, die Glocke läutet anders (tiefer, länger). Der Erzähler stellt klar, dass dies keine Wegmarke wie die anderen ist:

> „Es gibt keinen Pfad mehr, der nicht hierher führt. Du hast ihn selbst gebaut, Schritt für Schritt.“

**\[Klick\]** Haltung wählen: **Standhalten** · List · Opfer bringen · Bund rufen

Die Optionen kommen aus den Ressourcen, die P1 aufgebaut hat: Beziehungen (Asche, Torwen, Oda, Kaira oder Mira), Pakte (Stiller Herr), Fähigkeiten (Schilfwege lesen), Wissen (Z1). Fehlt etwas, fehlt auch die Option. Wer vorher alle Beziehungen verbrannt hat, kommt allein hierher.

**Der Einsatz.** Im Modus „Abenteuer“ kostet ein Scheitern Verluste (Vertrauen, ein Gefährte, ein Ort), im Modus „Hardcore“ das Leben der Figur. Auch die automatische Entscheidung greift hier nicht: Eine Entscheidung mit Todesfolge wird nie automatisch getroffen, die Geschichte wartet.

```yaml
+ herausforderung H1 „Der Wassergeist der Fähre“   episode: B1   akt: 3/3
    unausweichlich: ja   gründe: [Z2 Dürre, L1 Lüge, I1 Intrige, Bruch Mira]
    ausweichversuche: [fliehen (gescheitert: Damm gesperrt), verhandeln (gescheitert: Brand), abwarten (gescheitert: Pegel sinkt)]
    gefahr: leben   modus: abenteuer → verlust, hardcore → tod
    verfügbare_optionen: aus [Beziehungen, Pakte, Fähigkeiten, Wissen] von P1
    automatisch_entscheidbar: nein
~ bogen_episode B1   status: höhepunkt   ausgang: offen
+ ereignis E12 „Keine Wege mehr“   auslöser: H1
```

**Nach der Entscheidung.** Das Ergebnis geht in alle drei Ebenen: Episode (beendet, Erfolg oder Verlust), Weltlage (Z1 und Z3 ändern sich) und ewiger Bogen (der Pegel bewegt sich kaum, aber spürbar). Der Spieler bekommt dazu den passenden Eintrag in der Chronik und eine Vorschau auf die nächste Episode. Der Preis, den er gezahlt hat, bleibt Teil der Welt.

## Szene 10b: Wenn der Spieler lernt, immer draufzuhauen

Nach einigen Episoden begreift der Protagonist: Der Bogen ist unausweichlich, also stellt er sich auf Gewalt ein und löst jede Herausforderung mit demselben Griff. Dann wird die Spannung billig. Der Kanon verhindert das nicht durch Verbote, sondern dadurch, dass die Welt auf Strategien **reagiert** und das Muster jede Herausforderung neu mischt.

**Wie das System es erkennt.** Das Mustergedächtnis speichert nicht nur erlebte Muster, sondern auch das **Spielerprofil**: welche Handlungsart bei Herausforderungen dominiert.

```yaml
+ profil P1.herausforderungen   (letzte 5 Episoden)
    lösung: {gewalt: 4, verhandlung: 1, list: 0, bund: 0, verzicht: 0}
    dominant: gewalt (0.8)   trend: einseitig
```

**Sechs Gegenmittel in den Mustern.**

| Gegenmittel | Was sich ändert | Beispiel |
| --- | --- | --- |
| 1. Gegner lernen | Gegner und Mächte haben Gedächtnis und passen sich an | Brand baut Fallen, Zollknechte kommen zu zehnt, der Wassergeist ist über Gewalt hinaus |
| 2. Gewalt hat Preis | Folgen bleiben: Ruf, Verletzungen, Rache, Verlust von Beziehungen | Wer Brand niederschlägt, hat die Zollherren und Oda gegen sich (Weltlage) |
| 3. Das Muster wechselt die Art | Herausforderungen sind nicht nur Kämpfe: Rätsel, Verhandlung, Geduld, Verzicht, Rettung, Entscheidung | Der Stille Herr verlangt eine Erinnerung, Gewalt ist hier sinnlos |
| 4. Gewalt ist nicht möglich | Manche Gegner sind immun oder unerreichbar | Ein Fluch, eine Idee, ein Hunger, eine Naturgewalt |
| 5. Gewalt ist falsch | Die richtige Lösung ist Nichtstun, Schonen oder Rückzug | Das Monster verteidigt nur sein Gelege; wer angreift, verliert den Pakt |
| 6. Mehr Einsatz erzwingt mehr | Die Herausforderung wächst mit der Stärke des Spielers | Stufe H2 braucht mehrere Mittel zugleich: Wissen, Bund, Opfer |

**So bleibt „unausweichlich“ spannend.** Die Herausforderung selbst bleibt unausweichlich, aber **nicht der Weg**. Das System wählt den Typ bewusst so, dass die bisherige Strategie nicht ausreicht, und es prüft gegen das Profil:

```yaml
~ herausforderung H2 (nächste Episode)
    typ: verzicht + bund   begründung: profil P1 gewalt=0.8 → variieren
    gewalt_wirksam: nein   (Gegner: Fluch der Ertrunkenen)
    benötigt: [Vertrauen Torwen ≥ 3, Wissen Z1, Opfer: Erinnerung an Lenja]
+ mustergedächtnis P1 += [gewalt_löst_alles (gebrochen)]
```

**Was der Spieler daraus lernt, ohne dass es gesagt wird.** Dass Gewalt kein Allheilmittel ist, sondern eine Option unter vielen. Das erhalten Spieler als Erzählung: „Du schlägst zu, aber der Fluch lacht darüber. Du merkst, dass dies kein Gegner ist, den man besiegt.“ Wer längere Zeit alles anders löst, erlebt gelegentlich wieder eine Herausforderung, bei der ein klarer Kampf richtig ist, denn sonst wäre das Gegenteil ebenso eine Masche.

**Grenze.** Die Anpassung darf nicht wie eine Bestrafung wirken. Gewalt bleibt eine gültige, manchmal kluge Wahl; das System verhindert nur, dass sie **immer** reicht.

## Szene 11: Spannung aufbauen, ohne nur zu verzögern

Ein Sprachmodell geht gern direkt aufs Ziel zu: Frage, Antwort, Lösung. Spannung entsteht aber aus **Information, die dem Spieler fehlt oder die ihm nicht reicht**, und aus Dingen, die auf dem Spiel stehen. Bloßes Hinauszögern ist Streckung und wirkt wie Stillstand. Der Kanon liefert dafür die Mittel; das LLM bekommt keine Aufgabe „mach es spannend“, sondern konkrete Bausteine.

**Techniken, die der Kanon tragen kann.**

| Technik | Wie sie funktioniert | Was der Kanon dafür hält |
| --- | --- | --- |
| 1. Dramatische Ironie | Der Spieler weiß mehr als P1 oder umgekehrt (Szene 4: Glaube ≠ Wahrheit) | `weiß` je Figur und Spieler, `sichtbar_für_P1` |
| 2. Gesetzte Erwartung | Das Modell kennt die Erwartung und erfüllt, bricht oder dreht sie | Liste der gelegten Hinweise (`versprechen`), Zähler „eingelöst / offen“ |
| 3. Einsatz steigt | Jede Stufe kostet mehr (Szene 10: schließende Türen) | `einsatz`-Stufe je Bogen, Verluste als Einträge |
| 4. Zeitdruck aus der Welt | Frist, Wetter, Schritte Dritter (Intrige, Dürre) | `frist`, laufende Pläne, Weltuhr |
| 5. Wendung durch Wissen | Eine Information verändert die Bedeutung des Bisherigen | Verstecktes mit Auffündigungszeitpunkt (`schicht`, `aufdeckbar_ab`) |
| 6. Rhythmus aus Anspannung und Ruhe | Spannung braucht Luft; Szene 7 macht die Gipfel erst spürbar | `spannung_kurve` je Episode, Phase hören/handeln |
| 7. Falsche Lösungen | Der Weg zum Ziel führt über plausible Irrtümer | `irrweg` mit Preis und Grund |

**Gegen bloßes Hinauszögern.** Jede Verzögerung muss **etwas verschieben**. Das System prüft vor jeder Szene eine einfache Regel: *Hat sich nach dieser Szene mindestens eine dieser Größen verändert: Wissen, Einsatz, Beziehung, Zeitdruck, Erwartung?* Wenn nicht, wird die Szene verworfen oder verdichtet (kurze Antworten, Tiefe in Schichten, wie in der Skizze).

**Wer die Kurve führt.** Der Kanon legt den Spannungsbogen der Episode fest (nicht das LLM, das nur erzählt):

```yaml
+ spannung_kurve B1   (Muster: Prüfung → Übertretung → Rückkehr)
    punkte: [
      {t: 0.10, art: rätsel,        ziel: 0.3, inhalt: Klopfen im Wrack}
      {t: 0.30, art: ironie,        ziel: 0.4, inhalt: Spieler weiß von Brands Glaube, P1 nicht}
      {t: 0.50, art: wendung,       ziel: 0.7, inhalt: Z1 = Zeichen der Ertrunkenen}
      {t: 0.65, art: ruhe,          ziel: 0.3, inhalt: Abend in der Schenke}
      {t: 0.80, art: einsatz+zeit,  ziel: 0.9, inhalt: Türen schließen sich, Dürre}
      {t: 0.95, art: gipfel,        ziel: 1.0, inhalt: H1}
    ]
    aktuell: {t: 0.50, spannung: 0.6}   abweichung: -0.1  → Szene braucht mehr Einsatz oder Wissen
+ versprechen V2 „Klopfen im Wrack“   gelegt_bei: t0.10   status: offen   einlösung_geplant: t0.50–0.95
+ irrweg X1 „Brand ist der Feind“   preis: Zeit, Beziehung zu Oda   aufgelöst_bei: t0.50
```

Das LLM bekommt pro Szene nur die nächste Stelle der Kurve und die offenen Versprechen als Vorgabe: „Heute: Wendung durch Wissen, ohne Lösung. Brand darf Z1 nicht erkennen.“

**Weitere Schutzmaßnahmen gegen Plattheit.**

- **Information zurückhalten, nicht die Handlung.** Der Spieler darf handeln und Fortschritte machen, nur der Gesamtzusammenhang bleibt verborgen. Wer nichts tut, fährt nicht fort; wer handelt, bekommt etwas, aber nie alles.
- **Antworten kosten.** Jede Auskunft einer Figur hat einen Preis oder eine Schicht (Skizze: Vertiefen in Schichten).
- **Variable Verstärkung.** Nicht jede Mühe führt zum Erfolg; Misserfolge sind ebenfalls Information.
- **Spannung wird gemessen.** Aus Klickverhalten (zögern, schnell klicken, zurückfragen) und Phase lässt sich abschätzen, ob der Spieler gepackt ist; das System passt die Kurve sanft an.
- **Das Ende ist vor dem Anfang bekannt.** Das Modell kennt die Auflösung (`auflösung`) und baut darauf hin, damit jede Szene eine Richtung hat und nicht im Kreis läuft.

## Szene 12: Jede Figur hat eine eigene Geschichte

Wer in einer Geschichte vorkommt, soll nicht nur Funktion sein. Jede beteiligte Figur braucht ein **inneres Profil**: ein paar prägende Erlebnisse, etwas, wofür sie steht, woran sie glaubt, und oft eine verborgene Mission. Daraus entstehen Gespräche, Entscheidungen und Intrigen, ohne dass der Erzähler sie erfinden muss. Aber nicht jede Figur braucht dieselbe Tiefe, sonst wäre die Welt unbezahlbar und die Hauptfiguren verwässert.

**Das Profil im Kanon.** Beispiel Mira, aus Szene 7 und 7c:

```yaml
+ figur Mira   tiefe: 3 (Beziehungsfigur)
    herkunft: Kolmsfurt, Tochter eines Fährmanns
    prägende_erlebnisse: [
      {alter: 9,  „Vater bringt sie bei Hochwasser über den Fluss“, wirkt: Flussvolk = Verlässlichkeit},
      {alter: 27, „Mann ertrinkt an der Fähre“, wirkt: Misstrauen gegen Zoll, Angst vor Wasser}
    ]
    wofür_sie_steht: Treue zu denen, die da waren
    glaubt: [„Ein Versprechen ist eine Fessel und ein Geschenk“, M1 Stiller Herr (ambivalent)]
    stärken: [Menschenkenntnis, Gelassenheit]   schwächen: [Stolz, Kränkbarkeit]
    geheime_mission: „herausfinden, wer ihren Mann übersetzte“   offenbarung: Schicht Kern
    wunde: Verlust   verhalten_unter_druck: zieht sich zurück, handelt verdeckt
```

Die geheime Mission treibt sie, auch wenn der Spieler nichts davon weiß: Sie erklärt, warum Mira in 7b zusagt (Anlass), warum sie in 7c rachsüchtig wird (Verrat an der Mission) und warum sie später wieder ansprechbar ist, wenn P1 ihr hilft.

**Gestufte Tiefe.** Das System vergibt Tiefe nach Rolle:

| Tiefe | Figur | Was festliegt | Erzeugung |
| --- | --- | --- | --- |
| 0 | Statist (Zollknecht, Marktfrau) | Name, Stimme, eine Eigenschaft | sofort, nicht gespeichert nach Verlassen |
| 1 | Bekannter (Familie Hesch) | Beruf, Sorge, ein Wert | beim ersten Auftritt, bleibt |
| 2 | Wiederkehrer (Oda, Brand) | Vergangenheit in 1–2 Erlebnissen, Glauben, Wunsch | beim zweiten Auftritt |
| 3 | Beziehungsfigur (Mira, Torwen, Asche) | volles Profil mit geheimer Mission | sobald Beziehung wächst |
| 4 | Schicksalsfigur (Kaira, Gegenspieler) | alles, plus Verbindung zu einem Bogen | beim Aufbau der Episode |

**Erzeugung erst bei Bedarf.** Wie bei Orten und Herkunft gilt: Ein Profil wird in Schichten gefüllt, **wenn jemand hinschaut**. Eine „geheime Mission“ steht oft schon als Platzhalter (`offen`) da und wird erst festgelegt, wenn die Beziehung tief genug ist oder die Geschichte sie braucht. Was einmal festgelegt wurde, gilt dann dauerhaft. Das schützt vor Widersprüchen und hält die Kosten klein.

**Konsistenz.** Das Profil dient als **Gerüst für das LLM**, nicht als Vorgabe für jeden Satz: Es spricht und handelt innerhalb davon. Wißen, Glauben und Wunsch ergeben die Grenzen: Was Mira nie sagen würde, was sie verheimlicht, wann sie lügt.

**Verbindung zu Mustern.** Geheime Missionen sind das Rohmaterial für Episoden und Intrigen. Die Muster können sie aufgreifen („Mira sucht den Übersetzer“ als Nebenbogen), und mehrere Missionen können sich kreuzen oder widersprechen, etwa Miras Wunsch und Brands Auftrag.

```yaml
+ mission Mira  „Übersetzer finden“   status: verborgen   verbunden_mit: [Z1, Brand, Stiller Herr]
    kreuzung: Brand (Amt: Damm schließen)   konflikt: möglich
+ nebenbogen N1 „Der Übersetzer“   träger: Mira   aktivierbar_ab: vertrauen ≥ 4
```

**Missionen wandeln sich durch Beziehungen.** Eine geheime Mission ist kein fester Auftrag, sondern der aktuelle Kern dessen, was eine Figur antreibt. Sie kann sich ändern, aber nicht beliebig und nicht auf Zuruf des Spielers. Es gibt fünf Wege:

| Weg | Was geschieht | Beispiel Mira |
| --- | --- | --- |
| Vertiefung | Die Mission wird klarer oder persönlicher | Aus „Übersetzer finden“ wird „herausfinden, ob ihr Mann gerettet werden konnte“ |
| Verschiebung | Ein neuer Mensch oder eine Erkenntnis gibt ein anderes Ziel | P1 zeigt ihr Z1; sie will nicht mehr Rache, sondern Gerechtigkeit |
| Erfüllung | Die Mission wird erreicht | Sie erfährt, wer ihn übersetzte; was ist danach ihr Antrieb? |
| Verrat oder Bruch | Eine Beziehung zerstört das Fundament der Mission | Bruch aus 7c: Miras Mission wird zu Rache an P1 (Szene 7c) |
| Ersatz oder Aufgabe | Eine stärkere Bindung überschreibt die alte Mission | Mira bleibt bei Torwen und gibt die Suche auf |

Entscheidend ist, dass die Mission sich **durch Erlebtes** ändert, mit Ursache im Kanon, und dass die Figur ihre frühere Mission nicht vergisst. Eine alte Mission bleibt als Narbe oder als ruhender Antrieb erhalten und kann wieder aufleben, etwa wenn der Anlass zurückkehrt.

```yaml
~ mission Mira  „Übersetzer finden“
    wandlung: [
      {t: Besuch 4, art: vertiefung, ursache: Hinweis Z1 von P1,
       neu: „erfahren, ob er zu retten war“},
      {t: nach 7c,  art: bruch,      ursache: P1 lässt sie stehen,
       neu: „P1 zur Rechenschaft ziehen“  alt: ruhend}
    ]
    aktuell: „P1 zur Rechenschaft ziehen“   ruhend: [„Übersetzer finden“]
    reaktivierbar_durch: [Entschuldigung, Beweis, Z1 vollständig]
```

**Wer sie verändert.** Der Spieler kann Missionen **beeinflussen**, nicht setzen: durch Taten, Hilfe, Verrat, Wissen oder Gesellschaft. Auch andere Figuren, Weltlage und Mächte wirken mit (Szene 9: eine verstärkte Angst kann die Mission verschieben). Der Erzähler erfindet keinen Wechsel; das System prüft, ob Schwelle (Vertrauen, Wissen, Wunde) und Anlass erfüllt sind.

**Was das für das Erleben bedeutet.** Figuren fühlen sich lebendig an, weil sie sich verändern. Wer eine Figur gut kennt, kann spüren, dass sie sich verändert hat, und die Geschichte kann sich auf diese Veränderung stützen.

## Szene 13: Der Staffelbogen, eine Reise über Jahre

Episoden sind abgeschlossen, der ewige Bogen endet nie. Für ein Werk, das man als Ganzes erinnert, fehlt eine Ebene dazwischen: die **Staffel**, eine Reise von etwa 10 bis 30 Episoden mit Auftakt, Mittelteil, Krise und Finale. Sie trägt Thema, Gegenspieler und die Entwicklung des Protagonisten. Sie ist die Ebene, auf der Geschichten wie Eragon tatsächlich Wirkung entfalten.

| Ebene | Dauer | Aufgabe |
| --- | --- | --- |
| Ewiger Bogen | endlos | Hintergrundordnung, Kräfte |
| Weltlage | Monate bis Jahre | Rahmen, der sich wandelt |
| **Staffelbogen** | 10–30 Episoden | **Thema, Gegenspieler, Wandlung des Protagonisten** |
| Episodenbogen | Stunden bis Wochen | Herausforderung mit Auflösung |

**Bestandteile.**

- **Thema:** eine Frage, die alles bündelt. Beispiel für Kolmsfurt: „Kann man Schuld zurückzahlen, ohne neue zu schaffen?“ Sie färbt Episoden (Zoll, Pakt, Mira), Figuren und Optionen.
- **Gegenspieler mit Gesicht:** nicht die Finsternis allgemein, sondern jemand, der P1 kennt, spiegelt und sich entwickelt. Hier: Brands Vorgesetzter Veyra, Vogt des Damms, der „Schuld“ als Herrschaftsmittel nutzt. Er ist kein Bösewicht, sondern überzeugt.
- **Schicksalsgefährte:** eine Beziehung, die das Leben des Protagonisten umbaut. Hier Asche, der Hund, dessen Herkunft sich als Bindung zum Stillen Herrn entpuppt. Ein Schicksalsband verbindet ihre Wege, auch wenn man sich trennt.
- **Wandlung des Protagonisten:** Wer ist P1 nach 20 Episoden? Aus „ich schulde niemandem“ wird „ich trage, was ich schulde“. Das ist keine Zahl, sondern ein Selbstbild.
- **Geplante Verluste:** ein Mentor, ein Ort, ein Gefährte, deren Verlust später wirkt. Sie werden früh gesetzt und später eingelöst.
- **Stimme und Stil:** eine feste Handschrift der Welt (Bilder, Rhythmus, Tonlage), damit sie nach Jahren noch wiedererkennbar ist.

```yaml
+ bogen_staffel S1 „Die Schuld des Flusses“   episoden: 24   fortschritt: 2/24
    thema: „Kann man Schuld zurückzahlen, ohne neue zu schaffen?“
    gegenspieler: Veyra (Vogt des Damms)   spiegel: P1 (beide tragen fremde Schuld)
    schicksalsgefährte: Asche   band: Fluss/Stiller Herr   offenbarung: Episode 9
    wandlung_protagonist: {start: „ich schulde niemandem“, ziel: „ich trage, was ich schulde“}
    gliederung: {auftakt: 1–4, mittelteil: 5–16, krise: 17–21, finale: 22–24}
    wendepunkte: [{ep: 8, art: mentor_verlust: Torwen}, {ep: 12, art: wahrheit: Veyras Motiv}, {ep: 18, art: verrat}]
    geplante_verluste: [{figur: Torwen, ep: 8, wirkt_in: [16, 20, 23]}]
    stil: {ton: herb, bildwelt: Wasser/Schilf/Nebel, erzählerstimme: ruhig, rau}
    verbunden_mit: [B0 ewig, Z1 Weltlage, B1 Episode 1]
~ bogen_episode B1  staffel: S1   nr: 2   beitrag: [Thema (Schuld), Gegenspieler eingeführt (Veyra, indirekt)]
```

**Wie sie wirkt.** Der Kanon hält die Staffel als langen Faden. Jede Episode bekommt ihren Beitrag zugewiesen (Thema vertiefen, Gegenspieler zeigen, Wendepunkt vorbereiten). Das Mustergedächtnis variiert die Mittel, aber nicht die Richtung. Die Spannungskurve (Szene 11) hat damit zwei Ebenen: Episode und Staffel. Der Spieler erlebt weiterhin Freiheit, aber die großen Entscheidungen haben Gewicht, weil sie auf dem Weg dorthin liegen.

**Freiheit und Planung.** Die Staffel ist ein **Rahmen**, kein Skript. Wendepunkte haben Bedingungen statt Daten, und der Spieler kann sie verschieben oder umlenken: Rettet P1 Torwen in Episode 8, wird aus dem geplanten Verlust ein anderer (Preis, Gefährte, Ort). Das System hat dann die Wahl, einen gleichwertigen Verlust zu setzen oder die Struktur zu verändern, jedes Mal mit Folgen im Kanon.

**Ende der Staffel.** Sie schließt mit einer Antwort auf die Themenfrage (nicht einheitlich, aber spürbar), mit dem Ausgang des Gegenspielers und einer veränderten Welt. Danach beginnt eine neue Staffel, in der Figuren, Verluste und Legenden fortleben. So entstehen Generationen und Epochen, nicht nur Episoden.

## Szene 14: Plausible, nachvollziehbare Ereignisse

Eine Geschichte wirkt glaubwürdig, wenn ihre Ereignisse aus dem folgen, was vorher gesetzt wurde: aus Zielen, Wissen, Mitteln und Umständen der Beteiligten. Ein Sprachmodell erzählt dagegen gern, was gerade gut klingt. Deshalb entstehen Ereignisse im Kanon **nicht aus Erzählerlaune, sondern aus Ursachen**, die das System prüft, bevor erzählt wird.

**Ereignisse haben Ursachen.** Jedes Ereignis trägt Verweise, warum es geschieht:

```yaml
+ ereignis E15 „Brand lässt die Zollknechte den Steg sperren“
    ursachen: [
      {id: I1,  art: intrige,    anteil: 0.4},   # Miras Nachricht
      {id: Z1,  art: erlass,     anteil: 0.3},   # neuer Zoll
      {id: G_B, art: gefühl,     anteil: 0.2},   # Brands Zorn
      {id: L1,  art: lüge,       anteil: 0.1}    # Passierschein-Lüge
    ]
    akteur: Brand   möglich_weil: [Amt, Mittel: 3 Knechte, Wissen: Szene 4]
    absicht: Flüchtling stellen   erwartet: P1 kommt zum Steg
    zeit: Tag 14 (nach Dürrebeginn)
```

Ein Ereignis ohne Ursache wird nicht zugelassen. Der Erzähler darf keine Zufallsbegegnung erfinden, die niemand begründen kann; Zufall ist erlaubt, aber als eigene Ursache mit Wahrscheinlichkeit (Wetter, Krankheit, Verirren) und in Maßen.

**Sieben Prüfungen vor jedem Ereignis.**

| Prüfung | Frage | Beispiel |
| --- | --- | --- |
| 1. Motiv | Warum tut die Figur das? | Brand: Zorn, Amt, Befehl von Veyra |
| 2. Mittel | Hat sie die Möglichkeit? | Er hat drei Knechte, keinen Zauber |
| 3. Wissen | Weiß sie, was sie dafür wissen muss? | Er kennt die Lüge, weil Oda es sagte |
| 4. Gelegenheit | Passt Ort und Zeit? | Brand ist am Damm, der Steg ist zwei Stunden entfernt |
| 5. Folgerichtigkeit | Folgt es aus Früherem? | Nach Szene 6 ist Bruch mit Brand offen |
| 6. Verhältnismäßigkeit | Passt die Wirkung zum Anlass? | Eine Absperrung, kein Mord |
| 7. Weltregeln | Verstößt es gegen Mächte, Natur, Geld? | Wasser-Geist wirkt nur am Wasser |

Schlägt eine Prüfung fehl, wird das Ereignis **korrigiert** (anderer Akteur, andere Stärke, später) oder verworfen. Das Sprachmodell darf Ereignisse vorschlagen, aber der Kanon entscheidet.

**Ereignisketten statt Einzelfälle.** Große Ereignisse entstehen aus kleinen Vorstufen, die der Spieler wenigstens teilweise gesehen hat:

- **Vorzeichen:** Hinweise vor dem Ereignis (Gerede, Spuren, Briefe). Ein Ereignis ohne Vorzeichen wirkt unfair.
- **Eskalation in Stufen:** Streit, Drohung, Aktion, Folge. Niemand springt von null auf Krieg.
- **Rückverfolgbarkeit:** Der Spieler kann später fragen „Warum ist das passiert?“ und bekommt eine Antwort aus der Kette (Chronik, Zeugen, Erzähler).

**Zufälle mit Stil.** Zufall bleibt Teil der Welt, aber als **Zufall mit Herkunft**: Wetter aus der Weltlage, Begegnungen aus Tagesabläufen, Glück oder Pech aus einem Pegel. Wichtig ist die Faustregel: Zufall darf Probleme **erzeugen**, aber keine lösen (Deus ex machina). Rettung kommt aus dem, was der Spieler aufgebaut hat.

**Stapeln von Episoden.** Plausibilität heißt auch, dass Episoden zusammenpassen:

- **Kontinuität:** Folgen aus Episode 1 sind in Episode 5 noch da (Verletzungen, Ruf, Schulden, Orte).
- **Zeitlogik:** Reisen, Heilung, Jahreszeiten brauchen Zeit; die Weltuhr läuft für alle.
- **Keine Widersprüche:** Neue Fakten werden gegen den Kanon geprüft; kollidiert eines, wird es angepasst oder als Glaube einer Figur (Szene 4) geführt, nicht als Wahrheit.
- **Gleiche Welt, gleiche Regeln:** Magie, Wirtschaft, Politik folgen denselben Gesetzen in jeder Episode.

**Nachvollziehbarkeit für den Spieler.** Wenn Ereignisse unerwartet sind, sollen sie sich im Rückblick richtig anfühlen. Das schützt Spannung (Szene 11) und Plausibilität zugleich: Der Spieler sieht die Fäden, wenn er sie sucht.

```yaml
+ prüfung P_E15   ergebnis: bestanden   hinweise: [Vorzeichen V3: Aushänge, Gespräch mit Oda (Szene 6)]
    mangel: keines   anpassung: Stärke von 5 Knechten auf 3 reduziert (Mittel)
+ rückverfolgung E15   kette: [Z1 → Zorn Brand → L1 → I1 → E15]   sichtbar_für_P1: teilweise
```

## Abschluss: Episodenbogen und ewiger Bogen

Die ganze Zeit liefen zwei Bögen parallel. Der Spieler hat sie nie benannt bekommen; sie steckten in den Mustern hinter den Szenen.

| Ebene | Eintrag | Muster | Stand nach dieser Sitzung |
| --- | --- | --- | --- |
| Episodenbogen | „Die Fähre von Kolmsfurt“ | Prüfung → Übertretung → Rückkehr (nach Propp), Plot: Rätsel | Akt 2 von 3: Wrack entdeckt, Lüge aufgeflogen, erste Flucht |
| Ewiger Bogen | „Die Finsternis kehrt zurück“ | Licht und Finsternis, nie abgeschlossen | Neuer Hinweis: Die Ritzzeichnung Z1 und der Fluss gehören zusammen |

**Wie sie zusammenhängen.** Die Episode ist abschließbar: Am Ende wird sie als beendet und erfolgreich oder gescheitert markiert. Ihr Ausgang wirkt auf den ewigen Bogen zurück, ohne ihn zu beenden. Gewinnt der Spieler die Fähre zurück, weicht die Finsternis in Kolmsfurt, kommt aber an anderer Stelle wieder. Verliert er, fällt der Damm den Zollherren und der Fluss gehört ihnen.

Das Mustergächtnis sorgt für Abwechslung: Es hat vermerkt, dass der Spieler „Freundin verrät ihn“ und „Verfolgungsjagd“ schon erlebt hat. Die nächste Episode vermeidet beides oder variiert es gezielt.

**Schluss der Sitzung (Hörphase).** Nach der Flucht läuft der Erzähler ruhig aus. Dann die Vorschau:

> „In der Nacht hörst du vom Wrack her ein Klopfen. Es klingt wie jemand, der zu lange gewartet hat. Morgen, wenn du bereit bist.“

Die Chronik zeigt, was heute geschah, als Tagebuchblatt oder als Lied, das Oda im Dorf singt, und dazu die erlernte Fähigkeit „Schilfwege lesen“.

```yaml
+ bogen_episode B1 „Die Fähre von Kolmsfurt“   muster: [Prüfung, Übertretung, Rückkehr]   status: läuft   akt: 2/3
    verknüpft_mit: bogen_ewig B0
~ bogen_ewig B0 „Die Finsternis kehrt zurück“   hinweise += [Z1]   status: läuft (nie abgeschlossen)
+ mustergedächtnis P1 += [verrat_durch_freundin, verfolgungsjagd]
+ fähigkeit P1 „Schilfwege lesen“   quelle: E7
~ chronik P1 [3–6]  einträge: Wrack, Brand, Lüge, Flucht
+ vorschau V1 „Klopfen im Wrack“   gebunden_an: B1
```

## Anforderungen an das Datenmodell des Kanons

Die Sitzung braucht einen Kanon, der Wahrheit und Glauben trennt, Beziehungen mit Gedächtnis führt und Details erst beim Hinschauen erzeugt. Daraus folgen diese Anforderungen, nach Themen geordnet:

| Nr. | Anforderung | Gezeigt in | Folge für das Modell |
| --- | --- | --- | --- |
| A1 | Jeder Eintrag hat Typ, stabile ID und einen Status „offen / festgelegt“ je Feld | Szene 1, 4 | Felder können `offen` sein und werden einmalig gefüllt; danach nur über definierte Wege änderbar |
| A2 | Wahrheit und Glaube sind getrennte Ebenen | Szene 4 | Glaube als eigener Eintrag: Träger, Inhalt, Sicherheit, Herkunft (gesehen, Behauptung, Gerücht) |
| A3 | Herkunft jeder Aussage ist gespeichert (Quelle: Spieler, Erzähler, Figur) | Szene 4 | Feld `quelle` plus Vorrangregel (Spieler gewinnt bei offenen Feldern) |
| A4 | Lügen sind Einträge mit Prüfstatus | Szene 4, 6 | Sprecher, Adressat, Wahrheit, Status (ungeprüft, geglaubt, aufgeflogen), Auslöser des Auffliegens |
| A5 | Beziehung ist ein Eintrag zwischen zwei Partnern, unabhängig vom Partnertyp | Szene 2 | NPC, Tier, Monster, Macht nutzen dasselbe Schema, nur das Muster unterscheidet sich |
| A6 | Beziehung hat Stand und Gedächtnis | Szene 2, 6 | Vertrauen als Zahl, offene Schicht, Liste von Erinnerungen *aus Sicht des Partners* |
| A7 | Beziehung ist einlösbar (Ressource) mit Kosten | Szene 6 | Eingelöstes Kapital, Kosten, Schuld mit Ablauf, Wirkung auf den Stand |
| A8 | Pakte haben Preis und Fälligkeit | Szene 6 | `pakt`: Partner, Gabe, Preis, `fällig_wenn` |
| A9 | Geheimnisse und Spannungsfragen sind eigene Einträge | Szene 2, 4 | Halter, Schicht (Oberfläche, Geheimnis, Kern), Bedingung zum Öffnen |
| A10 | Gerüchte sind Glaube ohne gesicherte Wahrheit | Szene 3 | Gerücht mit Verbreiter und optionalem Wahrheitsbezug |
| A11 | Orte sind hierarchisch (Welt → Land → Region → Ort → Szene) mit Detailgrad | Szene 5 | Eltern-Kind-Beziehung, `detail` von Nebel bis hoch, Marker „gesehen / erwähnt“ |
| A12 | Nichts Erzeugtes geht verloren; unbesuchtes bleibt grob | Szene 5 | Lazy Generation mit Seed pro Ort, damit Regeneration gleich bleibt |
| A13 | Nicht gewählte Wege laufen weiter | Szene 3 | Parallele Stränge mit eigenem Stand und Hinweisen für die Rückkehr (Bote, Gegenstand) |
| A14 | Wegmarken und Entscheidungen werden protokolliert | Szene 3 | Optionen, gewählte, Modus (Klick, frei, automatisch), Haltung |
| A15 | Unumkehrbares wird markiert | Szene 3 | Flag `unumkehrbar`; nie automatisch, bei Hardcore endgültig |
| A16 | Chronik des Protagonisten | Szene 1, 6, Abschluss | Geordnete Einträge mit Verweis auf Ereignisse; als Tagebuch, Lied oder Legende darstellbar |
| A17 | Zustand von Figuren und Gefährten | Szene 6 | Gesundheit, Verletzungen, Veränderung durch Ereignisse |
| A18 | Zwei Bogenebenen: ewig und Episode | Abschluss | Bogen mit Muster, Akt, Status; Episode verweist auf ewigen Bogen, Rückwirkung des Ausgangs |
| A19 | Mustergedächtnis pro Spieler | Abschluss | Liste erlebter Muster mit Zähler, damit Wiederholungen vermieden oder variiert werden |
| A20 | Medien gehören zum Eintrag | Szene 1 | Referenzbild und Stimme je Figur, Szenenbild je Ort, einmal erzeugt und wiederverwendet |
| A21 | Phase und Einstellungen | Szene 3 | Aktuelle Phase (hören, handeln), Verhältnis, Schwierigkeit, Rolle |
| A22 | Fähigkeiten und Vorschau | Abschluss | Fähigkeit mit Quelle; Vorschau, gebunden an einen Bogen |
| A23 | Änderungen sind nachvollziehbar | alle | Jede Änderung als Ereignis mit Zeit, Auslöser und altem Wert, damit Konflikte prüfbar sind |

**Zusätzlich aus Szene 7 (Leben in der Welt):**

- **A24 Figuren ohne Auftrag.** Jede Figur hat eigene Ziele und einen leeren oder gefüllten `auftrag_für_P1`; Aufträge sind optional, Gespräche entstehen aus Werten und Laune der Figur.
- **A25 Weltuhr und Tagesabläufe.** Tageszeit, Wetter und Jahreszeit sind Kanon-Zustand; Figuren haben Tagesablauf und Aufenthaltsort je Zeit, die auch ohne Spieler fortgeschrieben werden.
- **A26 Haltungen des Spielers als Einträge.** Wie P1 denkt („Fluss = Schuld"), wird gespeichert und von Figuren erinnert; sie färbt spätere Gespräche und Pakte.
- **A27 Gespräche ohne Ziel enden durch Welt.** Abbruchüber Ereignisse (Abräumen, Kind weint) statt über Auftrag; das Modell braucht `geduld` und `störungen` je Szene.
- **A28 Heimat und Gewohnheit.** Orte können zum Stammort werden (Besuchszähler, Stammplatz, Figuren, die den Spieler vermissen), damit Wiederkehr Bindung statt nur Ziel ist.
- **A29 Reine Hörmodi.** „Nur zuhören" ist eine gültige Wahl; Nachbargespräche und Gerüchte entstehen aus dem Kanon, ohne Eingabe zu verlangen.

**Zusätzlich aus Szene 7b (Vertrauen über Zeit, Gefährten):**

- **A30 Status einer Figur ist wechselbar.** Ortsgebunden, Freundin, Gefährtin, Gegnerin sind Zustände derselben Figur mit Bedingungen für den Wechsel, kein eigener Figurentyp.
- **A31 Heimatbindung als Wert.** `heimat` mit Ort und Stärke; sie bestimmt, ob und unter welcher Bedingung eine Figur geht und wann sie zurückkehrt.
- **A32 Vertrauen braucht Anlass.** Zusage entsteht aus Vertrauen plus eigenem Grund; das Modell speichert beides getrennt und begründet Absagen („noch nicht“, Grund, Zeitpunkt).
- **A33 Vertrauen wächst über Besuche.** Besuche, Erinnerungen und eingelöste Gesten sind Ereignisse mit Zeitstempel; geschlossene Schichten öffnen sich anhand von Schwellen und Taten.
- **A34 Gruppen mit Rollen.** Begleiter bilden eine Gruppe mit Rollen und eigenen Zielen; Gruppenmitglieder haben Beziehungen untereinander (Mira ↔ Torwen, Mira ↔ Asche).
- **A35 Die Region reagiert auf Abwesenheit.** Ein Wegzug erzeugt Vertretung, Gerüchte und Erinnerungen bei anderen Figuren; Absagen und Zusagen wirken auf den Ort.

**Zusätzlich aus Szene 7c (Intrige im Hintergrund):**

- **A36 Figuren handeln ohne Spieler.** Figuren mit Ziel, Mitteln und Wissen führen Pläne (`intrige`) mit nächsten Schritten, die grob fortgeschrieben werden, solange sie Folgen für den Spieler haben können.
- **A37 Wissensgrenze je Figur.** Jede Figur hat nur, was sie erlebt oder gehört hat (`weiß`); Intrigen dürfen nur darauf aufbauen.
- **A38 Bruch als Ereignis.** Dass der Spieler jemanden fallen lässt, ist ein Eintrag mit Zeitpunkt; er ändert Vertrauen und Gefühl und kann Rache auslösen.
- **A39 Sichtbarkeit für den Spieler.** Jeder Plan und jedes Geheimnis hat `sichtbar_für_P1` (nein, teilweise, ja); Wissen erreicht ihn nur über Folge, Bote oder Gerücht.
- **A40 Ruf je Region.** Ruf und Gerüchte sind pro Region geführt und breiten sich über Orte und Zeit aus.
- **A41 Spannungsfrage aus Wirkung.** Eine Folge ohne bekannte Ursache erzeugt automatisch eine Spannungsfrage, die durch Nachforschen aufgelöst wird.

**Zusätzlich aus Szene 8 (Weltlage):**

- **A42 Dritte Bogenebene.** Neben ewigem Bogen und Episode gibt es `zeitgeschehen` mit Art (Erlass, Natur, Wirtschaft, Drohung, Krieg, Bund), Träger, Ort oder Region, Laufzeit und Wirkung.
- **A43 Fraktionen und Natur als Akteure.** Fraktionen haben Interesse, Haltung und Ressourcen; Natur hat Zyklen (Wetter, Dürre, Klima); beide erzeugen Zeitgeschehen nach Regeln statt nach Erzählerlaune.
- **A44 Wirkung auf Orte und Figuren.** Zeitgeschehen ändert Wohlstand, Preise, Stimmung und Verfügbarkeit von Ressourcen; Figuren passen Laune und Ziele daran an.
- **A45 Wechselwirkung der Ebenen.** Jede Ebene verweist auf die anderen (`wirkt_auf`, `rückwirkung_von`); der Ausgang einer Episode kann Zeitgeschehen ändern, Zeitgeschehen nährt oder schwächt den ewigen Bogen.
- **A46 Weltzeit-Takt.** Eine grobe Simulation je Spielzeit-Monat schreibt Zeitgeschehen fort; nur was einen Ort oder Spieler betrifft, wird fein ausgearbeitet.
- **A47 Narben und Legenden.** Beendetes Zeitgeschehen bleibt als Archiv mit Folgen und Erinnerung bei Figuren und Orten.

**Zusätzlich zur Wirkung zwischen den Ebenen:**

- **A48 Pegel und Neigung des ewigen Bogens.** Wert mit Grenzen und Tendenz; er verschiebt Wahrscheinlichkeiten für Zeitgeschehen und Episodenmuster, setzt sie aber nie fest.
- **A49 Wirkungseinträge.** Taten, Pakte und Brüche erzeugen `wirkung` mit Quelle und Gewicht je Ebene (Episode, Weltlage, ewig); der Pegel bewegt sich nur durch Summe und Verzögerung.
- **A50 Hebel der Verbündeten.** Bindungen einer Figur (Heimat, Orden, Familie) sind Kanäle, über die ihre Taten in die Weltlage wirken; auch Gefährten können Lichtträger oder Gegner des Bogens sein.
- **A51 Gegenkräfte und Trägheit.** Pegel hat Ober- und Untergrenzen, Gegenkräfte (Lichtträger) und Trägheit gegen einzelne Ereignisse.
- **A52 Verzögerte Folgen.** Wirkung trägt eine Verzögerung; sie erscheint für den Spieler als Gerücht, Legende oder Chronikeintrag, nicht als Zahl.

**Zusätzlich aus Szene 9 (Unsichtbare Mächte):**

- **A53 Macht als Eintrag mit festem Kern.** Wesen und Grenzen sind unveränderlich oder nur durch benannte Ereignisse änderbar; Erscheinung und Deutung dürfen variieren.
- **A54 Preisregel.** Jedes Eingreifen (Wunder, Pakt, Fluch) hat einen Preis im Kanon; Magie ist damit bilanzierbar.
- **A55 Gedächtnis der Macht.** Auch Mächte haben Beziehungen mit Erinnerung und Folgen über lange Zeit.
- **A56 Glaube über Mächte.** Figuren, Orden und Fraktionen haben abweichende Deutungen als eigene Glaubenseinträge (Wahrheit gegen Glauben).
- **A57 Sichtbarkeit und Wirkkanäle.** Jede Macht hat `sichtbarkeit` und erlaubte Kanäle (Traum, Zeichen, Pegel, Pakt); direkte Auftritte sind selten und markiert.
- **A58** Zug und Gegenzug. Mächte wirken auf Pegel und Neigung des ewigen Bogens in beide Richtungen, über ihre Träger (Glaube, Trotz, Hoffnung), nie linear und färben Zeitgeschehen; Ideologien und Weltanschauungen sind ebenfalls Mächte mit Trägern.

**Zusätzlich zu Gefühlen und Einfluss:**

- **A59 Gefühl als Eintrag mit Ursache.** Art, Gegenstand, Stärke, `ursache_eigen` und `verstärkt_durch` (Mach, Gerücht, Ereignis) werden getrennt geführt.
- **A60 Nur Verstärkung, keine Erfindung.** Ein Einfluss benötigt eine vorhandene Anlage in der Figur (Wert, Wunde, Beziehung); er schafft keine Gefühle aus dem Nichts.
- **A61 Verantwortung bleibt.** Handlungen einer manipulierten Figur bleiben ihre; Schuld, Reue und Vergebung sind weiterhin möglich.
- **A62 Gegenmittel sind anwendbar.** Jedes verstärkte Gefühl nennt Wege, es zu senken (Vertrauen, Gegenglaube, Begegnung); P1 kann gezielt dort ansetzen.

**Zusätzlich aus Szene 10 (Unausweichliche Herausforderung):**

- **A63 Herausforderung als Eintrag.** Episode, Akt, Gefahr (Leben, Verlust), Modus-Folgen und `unausweichlich` mit Gründen.
- **A64 Ausweichversuche werden protokolliert.** Jeder Fluchtweg ist ein Eintrag mit Grund des Scheiterns, der auf Kanon-Ereignisse verweist (Lüge, Intrige, Weltlage).
- **A65 Optionen aus Ressourcen.** Verfügbare Handlungen werden aus den Beziehungen, Pakten, Fähigkeiten und dem Wissen des Spielers abgeleitet; Fehlendes ist nicht wählbar.
- **A66 Keine automatische Entscheidung bei Lebensgefahr.** Das Flag `unumkehrbar` greift für jede Option mit Todesfolge.
- **A67 Ausgang wirkt auf drei Ebenen.** Ergebnis erzeugt `wirkung` auf Episode, Weltlage und ewigen Bogen; Preis und Verluste bleiben als Einträge bestehen.

**Zusätzlich aus Szene 10b (Strategien entwerten):**

- **A68 Spielerprofil.** Das Mustergedächtnis führt auch, wie der Spieler Herausforderungen löst (Gewalt, Verhandlung, List, Bund, Verzicht), mit Zähler und Trend.
- **A69 Herausforderungstypen.** Jede Herausforderung hat einen Typ und eine Liste wirksamer und unwirksamer Lösungsarten (`gewalt_wirksam`, `benötigt`); das Muster wählt den Typ gegen das Profil.
- **A70 Lernende Gegner.** Gegner und Mächte speichern, wie P1 sie bisher bezwungen hat, und passen Verhalten und Mittel an.
- **A71 Folgen aller Lösungsarten.** Gewalt und jede andere Strategie erzeugen Folgen (Ruf, Rache, Verlust, Preis) als Wirkungseinträge.
- **A72 Variation statt Bestrafung.** Das System variiert nur, wenn eine Strategie einseitig dominiert, und lässt gelegentlich Herausforderungen zu, in denen die bekannte Strategie richtig ist.

**Zusätzlich aus Szene 11 (Spannungsbogen):**

- **A73 Spannungskurve je Episode.** Geplante Punkte (Zeit, Art, Zielwert, Inhalt) plus aktueller Stand und Abweichung; der Kanon führt die Kurve, das LLM erzählt nur die nächste Stelle.
- **A74 Versprechen und Irrwege.** Gelegte Hinweise mit Status (offen, eingelöst, gebrochen) und geplantem Einlösezeitraum; Irrwege mit Preis und Auflösezeitpunkt.
- **A75 Wissensgefälle als Spannung.** `weiß` je Figur und Spieler getrennt, damit dramatische Ironie planbar ist.
- **A76 Auflösung ist vorab festgelegt.** Jede Episode kennt ihr Ziel (`auflösung`), damit Verzögerungen eine Richtung haben.
- **A77 Verschiebungsregel pro Szene.** Nach jeder Szene muß sich mindestens Wissen, Einsatz, Beziehung, Zeitdruck oder Erwartung geändert haben; sonst wird die Szene verworfen oder verdichtet.
- **A78 Messung und Anpassung.** Spielerverhalten (Zeit, Klicks, Rückfragen) wird als Signal gespeichert und führt die Kurve sanft nach.

**Zusätzlich aus Szene 12 (Figurenprofil):**

- **A79 Inneres Profil je Figur.** Herkunft, prägende Erlebnisse (mit Alter und Wirkung), Wert (wofür sie steht), Glauben, Stärken, Schwächen, Wunde, Verhalten unter Druck.
- **A80 Geheime Mission.** Eigenes Feld mit Status (verborgen, bekannt, erfüllt, aufgegeben), Offenbarungsschicht und Verknüpfung zu Bogen, Ort oder anderen Missionen; sie treibt Handlungen auch ohne Spieler.
- **A81 Gestufte Tiefe.** `tiefe` 0 bis 4 nach Rolle; höhere Tiefe wird nachgeladen, wenn die Beziehung wächst oder die Geschichte es braucht.
- **A82 Platzhalter und Festlegung.** Offene Profilfelder werden bei Bedarf einmalig gefüllt und gelten danach dauerhaft (wie bei Herkunft und Orten).
- **A83 Profil als Gerüst.** Das LLM handelt innerhalb von Werten, Glauben und Grenzen (was die Figur nie sagt, was sie verheimlicht, wann sie lügt); das Profil schreibt keine Sätze vor.
- **A84 Missionen kreuzen sich.** Missionen mehrerer Figuren können sich verstärken oder widersprechen; daraus entstehen Nebenbögen mit Aktivierungsbedingung.

**Zusätzlich zu Missionen im Wandel:**

- **A85 Missionsverlauf.** Mission hat `aktuell`, `ruhend` und eine Liste von Wandlungen (Zeitpunkt, Art, Ursache, alt, neu); keine Mission wird überschrieben, sondern fortgeschrieben.
- **A86 Wandlungsarten.** Vertiefung, Verschiebung, Erfüllung, Bruch, Ersatz, jeweils mit Schwelle und Anlass (Vertrauen, Wissen, Wunde).
- **A87 Reaktivierung.** Ruhende Missionen nennen Auslöser, die sie wieder wecken.
- **A88 Einflussnahme ohne Setzen.** Spieler, Figuren, Weltlage und Mächte wirken über Ereignisse; das System prüft Schwelle und Anlass, der Erzähler erfindet keine Wechsel.

**Zusätzlich aus Szene 13 (Staffelbogen):**

- **A89 Vierte Bogenebene.** `bogen_staffel` mit Episodenzahl, Fortschritt, Gliederung (Auftakt, Mittelteil, Krise, Finale) und Verweis auf Episoden, Weltlage und ewigen Bogen.
- **A90 Thema als Eintrag.** Eine Frage, die Episoden, Figuren und Optionen färbt; jede Episode vermerkt, wie sie das Thema vertieft.
- **A91 Gegenspieler mit Entwicklung.** Figur mit Motiv, Spiegel zum Protagonisten, Auftrittsplan und eigenem Verlauf über Episoden; kein bloßes Etikett.
- **A92 Schicksalsband.** Beziehungsart mit dauerhafter Bindung, Offenbarungszeitpunkt und Wirkung auf Wege beider Seiten.
- **A93 Selbstbild des Protagonisten.** `wandlung_protagonist` (Start, Ziel, Zwischenstände); Wendepunkte verändern ihn.
- **A94 Geplante Verluste mit Wirkung.** Verlust mit Zeitpunkt, Bedingungen und späteren Auswirkungen; ersetzbar, wenn der Spieler ihn abwendet.
- **A95 Wendepunkte mit Bedingungen.** Sie hängen an Zuständen, nicht an Daten, und können verschoben oder umgelenkt werden, mit Folgen im Kanon.
- **A96 Stil der Welt.** Ton, Bildwelt und Erzählerstimme als feste Handschrift je Welt oder Staffel.

**Zusätzlich aus Szene 14 (Plausibilität):**

- **A97 Ursachenpflicht.** Jedes Ereignis trägt Ursachen mit Art und Anteil (Intrige, Erlass, Gefühl, Zufall); ohne Ursache wird es nicht zugelassen.
- **A98 Akteursprüfung.** Prüffelder je Ereignis: Motiv, Mittel, Wissen, Gelegenheit, Folgerichtigkeit, Verhältnismäßigkeit, Weltregeln; Ergebnis und Anpassung werden gespeichert.
- **A99 Zufall mit Herkunft.** Zufall ist eigene Ursache mit Quelle und Wahrscheinlichkeit; er darf Probleme erzeugen, aber nicht lösen.
- **A100 Vorzeichen und Eskalation.** Große Ereignisse haben Vorstufen und Vorzeichen, die für den Spieler sichtbar sein können; Eskalation läuft in Stufen.
- **A101 Rückverfolgbarkeit.** Kausalkette je Ereignis, abfragbar durch Erzähler, Chronik oder Zeugen; Sichtbarkeit für den Spieler wird je Glied geführt.
- **A102 Kontinuität über Episoden.** Folgen bleiben aktiv, Zeit ist global (Weltuhr), neue Fakten werden gegen den Kanon geprüft und bei Konflikt angepasst oder als Glaube geführt.
- **A103 Kanon entscheidet.** Das Sprachmodell schlägt Ereignisse vor; der Kanon prüft, korrigiert oder verwirft sie.

**Drei Grundentscheidungen, die sich aus der Sitzung ergeben.**

- **Einträge statt Text.** Alles, was gilt, steht als typisierter Eintrag im Kanon; das Sprachmodell schreibt nur auf dieser Grundlage und schlägt Änderungen vor, die das System prüft.
- **Ereignisse als Quelle.** Änderungen entstehen aus Ereignissen (E7, W1), nicht aus freien Überschreibungen. Das macht Wahrheit, Glaube und Chronik zugleich nachvollziehbar.
- **Sicht statt Allwissen.** Gedächtnis und Glaube gehören dem Träger, nicht dem Kanon im Ganzen. Der Kanon kennt die Wahrheit; jede Figur hat ihre eigene Sicht darauf.

**Offen** (für den nächsten Schritt): wie Vertrauen skaliert (Zahl oder mehrere Achsen), wie lange Figuren ohne Spieler weiter simuliert werden, und wie Medien invalidiert werden, wenn sich ein Eintrag ändert.

## Das Weltmodell: aus 100 Regeln werden acht Bausteine

Die Anforderungen A1 bis A103 sind keine hundert unabhängigen Regeln. Sie folgen aus einem kleinen Weltmodell, in dem alles entweder ein **Wesen** oder ein **Ereignis** ist und jede Änderung als Ereignis geschieht. Das Modell hat acht Bausteine:

| Nr. | Baustein | Was er ist | Beispiele aus der Sitzung |
| --- | --- | --- | --- |
| 1 | **Wesen** | Alles, was existiert, mit Typ, ID, Profil, Tiefe und Medien. Orte sind Wesen und zugleich der Raum, in dem Ereignisse geschehen | P1, Mira, Asche, Stiller Herr, Kolmsfurt, Laderaum, Z1 |
| 2 | **Beziehungen** | Gerichtete Verbindungen mit Stand, Gedächtnis, Schicht, Schuld; auch „befindet sich in“ und Heimat | P1 ↔ Oda, Mira → Schenke, Bund, Pakt, Schicksalsband |
| 3 | **Sicht** | Was ein Wesen weiß, glaubt, verbirgt; die Wahrheit ist die Sicht des Kanons | Brands Glaube, Lüge L1, Gerücht R1, Ruf, Karte des Spielers |
| 4 | **Antriebe** | Ziele, Werte, Gefühle, Missionen, Pläne; sie wandeln sich | Miras Mission, Brands Zorn, Intrige I1 |
| 5 | **Vermögen** | Fähigkeiten mit Wirkung, Voraussetzung, Preis, Herkunft und Verlauf; bei Spieler, NPCs, Tieren und Mächten gleich gebaut | Schilfwege lesen, Erinnerungen sammeln |
| 6 | **Ereignisse** | Alles, was geschieht, mit Ursachen, Beteiligten, Ort und Wirkung. Die Chronik ist die Ereignisliste | E7, E12, E15 |
| 7 | **Zeit und Kräfte** | Weltuhr, Zyklen, Zeitgeschehen, Fraktionen, Pegel und Zug/Gegenzug der Mächte; sie erzeugen Ereignisse auch ohne Spieler | Dürre Z2, Zoll Z1, Pegel B0 |
| 8 | **Fäden** | Muster, die Ereignisse zu Bedeutung ordnen: Episode, Staffel, ewiger Bogen, mit Thema, Spannungskurve und Mustergedächtnis | B1, S1, B0 |

**Vier Grundprinzipien, aus denen die Regeln folgen.**

1. **Alles ist ein Wesen oder ein Ereignis.** Jede Änderung ist ein Ereignis (Nachvollziehbarkeit, Rückverfolgung, Chronik, Ursachenpflicht).
2. **Jede Sicht hat einen Träger.** Wahrheit, Glaube, Wissen und Sichtbarkeit sind keine Sonderfälle, sondern derselbe Mechanismus (Szene 4, 7c, 9).
3. **Ereignisse brauchen Antrieb, Mittel und Gelegenheit.** Motiv, Vermögen und Ort bestimmen, was geschehen kann (Szene 12, 14).
4. **Neues entsteht beim Hinsehen und bleibt.** Tiefe, Orte, Profile, Medien und Herkunft werden bei Bedarf gefüllt und dann festgelegt (Szene 1, 5, 12).

**Wie die Anforderungen zugeordnet sind.**

| Baustein | Anforderungen |
| --- | --- |
| 1 Wesen und Orte | A1, A5, A11, A12, A17, A20, A24, A30, A31, A53, A79, A81, A82, A83 |
| 2 Beziehungen | A6, A7, A8, A28, A32, A33, A34, A50, A55, A92 |
| 3 Sicht | A2, A3, A4, A9, A10, A37, A39, A40, A56, A75 |
| 4 Antriebe | A26, A36, A38, A59, A60, A61, A62, A80, A84, A85, A86, A87, A88 |
| 5 Vermögen | A22 sowie der neue Abschnitt unten |
| 6 Ereignisse | A13, A14, A15, A16, A23, A41, A49, A52, A63 bis A67, A71, A97 bis A103 |
| 7 Zeit und Kräfte | A25, A35, A42 bis A48, A51, A54, A57, A58 |
| 8 Fäden | A18, A19, A68 bis A70, A72 bis A78, A89 bis A96 |
| Erleben (Schicht darüber) | A21, A27, A29: Phase, Einstellungen, Gesprächsführung, reines Hören |

**Vermögen (neu).** Fähigkeiten sind ein eigener Baustein, weil sie bei allen Wesen vorkommen und Ereignisse erst möglich machen:

- **V1 Fähigkeit als Eintrag.** Träger, Wirkung, Voraussetzung, Preis, Grenze, Herkunft, Stufe und Sichtbarkeit; bei Spielern, NPCs, Tieren, Monstern und Mächten gleich.
- **V2 Entwicklung überall.** Lernen, Üben, Verlernen und Verlust laufen bei allen Wesen über Ereignisse (Lehrer, Anlass, letzter Gebrauch) und folgen den Antrieben.
- **V3 Verleihen.** Pakte können Fähigkeiten auf Zeit geben, mit Preis und Rückruf.
- **V4 Bedingung statt Wurf.** Ereignisprüfungen (Mittel, Gelegenheit) lesen Fähigkeiten aus; Optionen entstehen daraus.
- **V5 Wenige, benannte Fähigkeiten.** Details entstehen beim Gebrauch; Gegner und Mächte haben Gegenfähigkeiten.

**Ort als Wesen und Raum.** Ein Ort hat Zustand, Geschichte, Zugehörigkeit, Gewohnheiten und Beziehungen wie jedes Wesen. Als Raum bestimmt er, wo Ereignisse möglich sind, wer anwesend ist, was man sieht und wie Wissen wandert. Er hat zwei Sichten: wie er ist (Wahrheit) und wie er gilt (Ruf, Karte).

**Ereigniskarten und Weitergabe.** Ereignisse lassen sich als Karten denken, die der Erzähler vor jeder Szene zieht und in die Erzählung einbauen muss. So bleibt die Welt lebendig, ohne dass der Erzähler sie erfindet, und der Kanon behält die Kontrolle.

- **Gezogen wird aus dem Kanon, nicht aus einem festen Stapel.** Kandidaten liefern Zeit und Kräfte (Weltuhr, Zeitgeschehen), Antriebe (Missionen, Intrigen), Fäden (nächste Stelle der Kurve) und Zufall mit Herkunft. Prüfung und Gewichtung folgen Szene 14 und 11; die gezogene Karte ist verbindlich.
- **Karten betreffen jeden Baustein:** ein Wesen (Ort, Figur, Macht), eine Beziehung (Bruch, Pakt), einen Faden (Wendepunkt, Verlust), die Weltlage (Erlass, Dürre) oder eine Sicht (Gerücht, Enthüllung).
- **Weitergabe an die Betroffenen.** Jede Karte hat `betrifft` und schreibt nach der Szene in deren Attribute und Verlauf: Eigenschaften werden geändert, ein History-Eintrag mit Ursache wird angelegt, abhängige Beziehungen, Sichten und Fäden werden benachrichtigt. Ohne Weitergabe wäre die Chronik nur Text.
- **Tempo.** Karten werden im Hintergrund gezogen und vorbereitet (z. B. beim Rasten oder in der Hörphase); die Erzählung bekommt nur die nächste Karte und ihre Pflichtpunkte.

```yaml
+ karte K9 „Brand sperrt den Steg“   quelle: [I1, Z1, Brand-Zorn]   art: ereignis
    betrifft: [Brand (Zustand), P1↔Brand (Beziehung), Ort Steg (Zugang), B1 (Faden), R3 (Gerücht)]
    pflicht: [im nächsten Abschnitt zeigen, nicht auflösen]
    weitergabe: {Brand.history += E15, Beziehung.vertrauen -1, Steg.zugang = gesperrt, B1.einsatz += 1}
```

**Weltuhr, Pause und Rückkehr.** Ja, es braucht eine Weltuhr mit mehreren Zeitskalen: Jahr, Jahreszeit, Monat, Tag, Tageszeit. Ereigniskarten hängen an ihr: Jede Karte hat `gültig_ab` und `gültig_bis` (oder eine Bedingung), und der Kanon zieht sie, wenn die Uhr den Zeitpunkt erreicht. Ist der Spieler pausiert, läuft die Uhr nicht in Echtzeit, sondern in Spielzeit: Beim Wiedereinstieg wird die vergangene Spielzeit (z. B. 20 Tage) in Schritten simuliert, und die Karten, deren Zeit abgelaufen ist, werden gezogen, grob ausgeführt und an die Betroffenen weitergegeben. Der Erzähler fasst das als Rückblick zusammen und vertieft nur, was P1 betrifft. Wichtige Karten können vor Ablauf nicht übersprungen werden (Lebensgefahr, Szene 10).

```yaml
+ weltuhr   jahr: 3   jahreszeit: herbst   monat: 2   tag: 14   tageszeit: abend
    skalen: {szene: Minuten, reise: Stunden, pause: Tage, weltlage: Monate, staffel: Jahre}
    pause: {modus: spielzeit, max_simulation: 30 Tage, danach: Zusammenfassung}
+ karte K11 „Frist der Zollherren läuft ab“   gültig_ab: Jahr 3, Monat 3, Tag 1   unvermeidbar: ja
```

**Wegmarke im Weltmodell.** Eine Wegmarke ist kein eigener Baustein, sondern ein **Ereignistyp**: eine Karte, bei der die Erzählung anhält und dem Spieler eine Entscheidung gibt. Sie verbindet drei Bausteine: einen Ort (wo), einen Faden (warum jetzt) und Optionen, die aus Vermögen, Beziehungen und Wissen von P1 entstehen. Ihre Wahl wird selbst zum Ereignis und schreibt sich in History und Verläufe. Wegmarken sind selten und bewusst gesetzt (Glocke, Szene 3); unumkehrbare Wegmarken (Tod, Verrat) werden nie automatisch entschieden.

```yaml
+ karte K4 art: wegmarke   ort: Schilfrand   faden: B1 (Akt 2)
    optionen: aus [Vermögen, Beziehungen, Wissen, Wegentscheidung]   dauer_bis_auto: 30 s (nicht bei unumkehrbar)
    ergebnis: Ereignis E4 „P1 wählt das Wrack“   weitergabe: [P1.history, Faden B1, Pfad Damm läuft weiter]
```

**Prototyp-Stufen.**

| Stufe | Inhalt | Bausteine |
| --- | --- | --- |
| Muss | Wesen, Beziehungen mit Gedächtnis, Sicht (Wahrheit gegen Glaube), Ereignisse mit Ursachen, Orte mit Detailgrad, eine Episode mit Wegmarken | 1, 2, 3, 6 und eine einfache Episode aus 8 |
| Soll | Antriebe und Missionen, Vermögen, Weltuhr und einfache Weltlage, Spannungskurve | 4, 5, 7 (klein), 8 |
| Später | Staffelbogen, Mächte mit Zug/Gegenzug, Zeitgeschehen mit Fraktionen, Mehrspieler, vollständige Medien | 7, 8 |

**Offene Punkte.**

- **Kosten und Tempo:** Was läuft synchron (Erzählung), was im Hintergrund (Weltlage, Intrigen, Profile)?
- **Pause und Rückkehr:** Beim Login ein Intro „Was inzwischen geschah“, als Hörstück mit Bildern (Slideshow) und nach Länge der Abwesenheit abgestuft: wenige Stunden bis Tage, ein Satz und ein Bild; Wochen, drei bis fünf Bilder mit den wichtigsten Karten, die P1 betreffen; Monate oder mehr, ein kurzer Rückblick mit großen Veränderungen (Weltlage, Orte, Beziehungen, Verluste). Inhalt kommt aus den abgelaufenen Ereigniskarten, Wichtiges zuerst, danach geht die Geschichte an der nächsten Wegmarke weiter.
- **Inhalt und Schutz:** Grenzen für Gewalt und Verlust, Hinweise bei starker emotionaler Bindung, Missbrauchsschutz.
- **Modellfehler:** Erkennen, Reparieren und Rücknahme von Kanonverletzungen, ohne dass der Spieler es merkt.
- **Spielerkontrolle:** kein Rückgängig, denn Entscheidungen sollen zählen. Ein Speicherstand ist möglich, hat aber keine Priorität.
- **Mehrspieler und geteilte Welten: bewusst zurückgestellt, aber nicht ausgeschlossen, da ein zweiter Protagonist im Modell nur ein weiteres Wesen mit eigener Sicht wäre.**
- **Langzeit-Ermüdung:** Zwei Ansätze gegen Gleichförmigkeit nach Hunderten Stunden: (1) ein Einstieg wie eine Zeitmaschine, bei dem Zeit, Inhaltskategorien (Zeitgeschichte, Fiktion, Genre) und ein Seed die Welt bestimmen, und (2) ein Repertoire an Erzählmustern, Wesen und Stilen, das durch Updates wächst. Das Mustergedächtnis (A19, A68) sorgt zusätzlich für Variation.
- **Eingaben außerhalb der Regeln:** Unmögliches, Austricksen des Erzählers, Zerstörung der Welt. Statt starrer Regeln ein Manifest der Welt: wenige Leitsätze, die Wesen der Welt und Haltung des Erzählers beschreiben (etwa „Die Welt antwortet, aber sie biegt sich nicht“, „Entscheidungen haben Gewicht“). Das Sprachmodell ordnet Eingaben dem Manifest zu und antwortet in dessen Geist; harte Prüfungen bleiben nur für Kanon und Sicherheit.
- **Zugänglichkeit und Sprache:** Hörmodus, Lesen, Stimme. Mehrsprachigkeit nur als Option im Hinterkopf: Inhalte im Kanon sprachneutral halten (IDs, Attribute), Texte und Stimmen erst bei der Ausgabe erzeugen.
- **Messbarkeit:** Messgrößen für Spannung, Konsistenz und Kosten; Tests: (1) Invarianten im Kanon, die nie verletzt werden dürfen (jedes Ereignis hat Ursache und Ort, keine Figur weiß, was sie nicht erlebt hat, Zeit läuft nie rückwärts); (2) Replay mit festem Seed und Skript-Spielern (Haudrauf-, Diplomat-, Nichtstuer-Bot) über Hunderte Episoden, mit Messung von Verteilung, Spannung und Widersprüchen; (3) die Beispielsitzung als goldenes Szenario, dessen Kanon-Änderungen Eintrag für Eintrag geprüft werden; (4) Szenenprüfung (hat sich Wissen, Einsatz, Beziehung, Zeitdruck oder Erwartung geändert?); (5) Kosten pro Szene und pro Spielstunde.
- **Vertrauen als Zahl oder mehrere Achsen**, mehrere Achsen sind wahrscheinlicher: Vertrauen hängt an einer Beziehung, aber je Hinsicht getrennt, etwa Wahrhaftigkeit (sagt sie die Wahrheit?), Verlässlichkeit (hält sie Versprechen?), Schutz (kann und will sie mich schützen?), Loyalität (steht sie zu mir gegen andere?) und Nähe (offen, persönlich). Die Gesamtzahl bleibt als Zusammenfassung, Handlungen wie Mitkommen oder Pakt fragen die passende Achse. Dauer der Weltsimulation ohne Spieler, Invalidierung von Medien bei Änderungen.
