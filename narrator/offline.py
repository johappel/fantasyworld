"""Handgeschriebene Übergänge für die Offline-Demo von Kolmsfurt."""


def tell(data):
    card, action = data["card"], data["transition"]
    key = action.get("option")
    lead = {
        "o_geschenk": "„Ein Geschenk“, sagst du. Torwen nickt. „Und was bleibt man einem Geschenk schuldig?“",
        "o_schuld": "„Ein Schuldschein.“ Torwen schüttelt den Kopf. „Dann müsste der Wald für jeden Baum bezahlen.“ Ihr redet noch eine Weile darüber.",
        "o_glaeubiger": "„Ein Fluss ist kein Gläubiger.“ Torwen hebt die Brauen. Der Zweig ruht in seiner Hand.",
        "o_trinken": "Du trinkst. Mira wartet, bis du den Becher absetzt. Dann füllt sie ihn noch einmal, ohne zu fragen.",
        "o_fragen": "„Frag ruhig.“ Mira legt das Tuch weg. „Wie weit bist du heute gelaufen?“",
        "o_zurueck": "„Und du?“, fragst du. Mira lächelt. „Einer muss anfangen. Heute bist du dran.“",
        "o_nacht": "„Gute Nacht.“ Mira nickt dir über den Rand des letzten Glases zu.",
        "leave": "Du schlüpfst zur Tür hinaus. Hinter dir fällt die Klinke leise ins Schloss.",
    }.get(key, action.get("reaction", ""))
    if key == "o_komm" and action.get("hint", "").startswith("Noch nicht"):
        lead = "„Komm mit mir.“\n\nMira hält inne. „Nach einem Abend? Ich kenne dich nicht mal von nass bis trocken.“ Sie sieht dich an. „Noch nicht. Komm wieder, wenn du weißt, wohin du gehst.“"
    points = data["pflicht"]
    parts = [lead]
    motifs, pending = [], []
    if not data["end"]:
        body = {
            "K_abend1": "Erst als die Tür hinter dir zufällt, lässt du die Schultern sinken. Drinnen riecht es nach Bier und nassem Fell. Asche kriecht unter den Tisch, dicht ans Feuer.\n\nAm Fenster schnitzt Torwen an einem Zweig. Die Heschs streiten leise über die Ernte. Mira spült Gläser. Niemand will etwas von dir.",
            "K_hoeren1": "Du bleibst sitzen. „Wenn der Regen …“ Ein Glas klirrt. Von weiter hinten dringt ein halber Satz über den Fluss zu dir, dann lacht jemand.",
            "K_hesch1": "„Und wenn die Ernte wieder so klein ausfällt?“ Am Nebentisch schiebt jemand die Schüssel zu den Kindern. Bald müssen sie ins Bett.",
            "K_torwen1": "Du setzt dich ans Fenster. Eine dünne Locke Holz fällt auf dein Knie. „Was ist ein Fluss, der niemanden mehr ertränkt?“, fragt Torwen. „Ein Geschenk oder ein Schuldschein?“",
            "K_mira1": ("Auf dem Weg zum Tresen fällt dir der Klang der Stimmen erst auf, als sie hinter dir leiser werden. "
                        if key in {"o_spaeter1", "o_spaeter2"} else "Du gehst zum Tresen. ")
                       + "Mira stellt einen Becher vor dich. „Soll ich fragen oder trinkst du erst?“",
            "K_abschied1": "Als du schließlich an der Tür stehst, räumt Mira die letzten Gläser ab.",
            "K11": "Am Fluss lässt Brand die Boote anhalten. Die Zollknechte kassieren jetzt den neuen Zoll. An dir geht der Blick des nächsten Knechts vorbei.",
            "K_abend2": "Asche folgt dir in die Schenke. " + (points[-1] if points else ""),
            "K_abend3": "Nach dem letzten Gast setzt sich Mira zu dir. " + (points[-1] if points else "") + " Sie lässt dir Zeit.",
        }.get(card, data["beschreibung"])
        parts.append(body)
        if card == "K_mira1":
            motifs, pending = ["Becher auf dem Tresen"], ["Erst trinken oder reden?"]
        if card == "K_torwen1":
            motifs, pending = ["Holzspan"], ["Geschenk oder Schuldschein?"]
    return dict(erzaehlung="\n\n".join(filter(None, parts)) or action.get("choice", "Weiter"),
                pflicht_erfuellt=list(range(len(points))), vorschlaege=[], motifs=motifs, open=pending)
