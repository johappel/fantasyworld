"""Laufende Erzählung. Der Spielstand hält den Text getrennt vom Kanon."""
from copy import deepcopy


def start_book():
    return {"entries": [], "scene": 0, "motifs": [], "open": []}


def append(book, kind, text, **details):
    if text:
        book["entries"].append(dict(scene=book["scene"], kind=kind, text=text, **details))


def begin(book, world, card, transition):
    now = world.uhr.jetzt().als_dict()
    fresh = not transition or book.get("place") != card["ort"] or book.get("time") != now
    if fresh:
        book.update(scene=book["scene"] + 1, place=card["ort"], time=now,
                    motifs=[], open=[], cast=[])
        append(book, "heading", world.name(card["ort"]) + " · " + world.uhr.jetzt().text())
    book["cast"] = sorted(set(book["cast"]) | set(card.get("beteiligte", [])))
    return fresh


def direction(world, card, book, fresh, transition):
    # Der Wortlaut bleibt Lesewissen. Nur die Sichten im Auszug gelten für Figuren.
    recent = []
    remaining = 4500
    for entry in reversed(book["entries"]):
        if entry["kind"] == "heading":
            continue
        if entry["scene"] != book["scene"] or not remaining:
            break
        fragment = entry["text"][-remaining:]
        recent.append([entry["kind"], fragment])
        remaining -= len(fragment)
    goals = [a["inhalt"] for a in world.daten.get("antriebe", [])
             if a["traeger"] in card.get("beteiligte", []) and a.get("status") == "bekannt"]
    # Ältere Entscheidungen nur aus gemeinsam erlebten Ereignissen übernehmen.
    shared = [e["wahl"][:160] for e in world.daten.get("ereignisse", [])
              if e.get("wahl") and "P1" in e.get("beteiligte", [])
              and set(card.get("beteiligte", [])) & set(e["beteiligte"])
              and e.get("zeit") != book["time"]]
    return dict(past_choices=shared[-6:], new_scene=fresh, recent=recent[::-1], motifs=book["motifs"],
                open=book["open"], goals=goals, transition=transition)


def active(world, key):
    return world.hat(key) and world.get(key).get("status") == "bekannt"


def options(world, card, choices):
    """Kolmsfurt: Ein ruhiger Abend und Torwens Wunsch nach Zuhörern konkurrieren."""
    if card["id"] in {"K_hoeren1", "K_hesch1"}:
        if active(world, "a_mira_ruhe"):
            choices.append(dict(id="leave", label="Leise aufbrechen",
                                reaktion="Du gehst, ohne an den Tresen zu treten.",
                                zeitaufwand={"tageszeiten": 2}))
        if active(world, "a_torwen_zuhoeren") and world.hat("K_torwen1"):
            target = world.get("K_torwen1")
            if target.get("status", "offen") == "offen" and target["ort"] == card["ort"]:
                choices.append(dict(id="listen", label="Dem Mann am Fenster zuhören",
                                    folgekarte="K_torwen1"))
    if card["id"] == "K_abend2" and invited(world):
        choices.append(dict(id="answer", label="Zugeben, dass du es noch nicht weißt",
                            reaktion="„Ich weiß es noch nicht.“ Mira rückt dir einen Stuhl zurecht. „Dann bleib heute hier.“",
                            wirkung=[dict(ziel="r_P1_Mira", op="erinnerung", wert="Gab zu, noch kein Ziel zu haben."),
                                     dict(ziel="r_P1_Mira", op="delta", feld="vertrauen.gesamt", wert=1)],
                            zeitaufwand={"tageszeiten": 2}))
    return choices


def invited(world):
    if not world.hat("e_K_abschied1"):
        return False
    event = world.get("e_K_abschied1")
    return event.get("wahl") == "Komm mit mir" and any(
        w.get("ziel") == "r_P1_Mira" and w.get("op") == "erinnerung"
        and w.get("quelle") != "erzaehler" and "noch nicht" in w["wert"]
        for w in event.get("wirkung", []))


def prepare(world):
    """Nur beim Neustart. Die Beispielkarten bleiben in der Quelldatei unverändert."""
    if not all(world.hat(key) for key in ("K_abend2", "K_abend3", "r_P1_Mira", "K_mira1")):
        return
    second = world.get("K_abend2")
    second.update(titel="Wieder im Nassen Hund", beschreibung="Du trittst mit Asche ein. Mira ist am Tresen.",
                  pflicht=["Asche folgt dir in die Schenke"])
    second["optionen"] = [dict(id="help", label="Beim Abräumen helfen",
        reaktion="Mira schiebt dir die leeren Gläser zu. Ihr räumt zusammen ab.",
        wirkung=[dict(ziel="r_P1_Mira", op="delta", feld="vertrauen.gesamt", wert=1),
                 dict(ziel="r_P1_Mira", op="erinnerung", wert="Wir räumten gemeinsam ab.")],
        zeitaufwand={"tageszeiten": 2}), second["optionen"][-1]]
    third = world.get("K_abend3")
    third.update(titel="Nach dem letzten Gast", beschreibung="Mira setzt sich nach Feierabend zu dir.",
                 pflicht=["Mira lässt dir Zeit, etwas zu erzählen."])
    third["optionen"] = [
        dict(id="stay", label="Noch eine Weile bleiben", reaktion="Ihr bleibt zusammen sitzen.",
             wirkung=[dict(ziel="r_P1_Mira", op="erinnerung", wert="Blieb nach Feierabend.")]),
        dict(id="go", label="Sich verabschieden", reaktion="Mira wünscht dir eine gute Nacht.")]
    for choice in third["optionen"]:
        choice["zeitaufwand"] = {"tageszeiten": 2}


def encounter(world, card):
    if card["id"] not in {"K_abend2", "K_abend3"} or not world.hat("r_P1_Mira"):
        return card
    card = deepcopy(card)
    relation = world.get("r_P1_Mira")
    trust = relation.get("vertrauen", {}).get("gesamt", 0)
    if card["id"] == "K_abend3":
        if world.hat("e_K_abend2") and world.get("e_K_abend2").get("wahl") == "Zugeben, dass du es noch nicht weißt":
            line = "„Manchmal dauert es, bis man sein Ziel kennt“, sagt Mira."
        else:
            line = "Mira schiebt das Geschirrtuch beiseite. „Heute habe ich Zeit.“"
    elif invited(world):
        line = "„Und? Weißt du inzwischen, wohin du willst?“, fragt Mira."
    elif trust:
        line = "Mira stellt dir schon einen Becher hin, bevor du darum bittest."
    elif world.hat("K_mira1") and world.get("K_mira1").get("status") == "weitergegeben":
        line = "Mira grüßt dich mit einem kurzen Nicken."
    else:
        line = "„Wir haben noch gar nicht miteinander gesprochen“, sagt Mira."
    card["pflicht"].append(line)
    return card
