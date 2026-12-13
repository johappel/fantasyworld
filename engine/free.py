"""Prototyp III. Freie Züge und konkurrierende Pläne in Kolmsfurt."""
import re

from . import story
from .spiel import Spiel, SpielFehler
from .weitergabe import gebe_weiter

PLACES = {
    "Schenke": ("Mira", "Hesch", "Torwen"),
    "Kolmsfurt": ("Brand",),
    "Schilfland": (),
}
VIEWS = {
    "Schenke": ("Ein Scheit knackt. Unter dem Tisch zieht Asche die lahme Pfote ein. "
                "Mira deutet auf den freien Platz am Tresen. „Erst mal ankommen?“",
                "Über dem Tresen hängen die Becher mit dem Boden nach oben.",
                "Am Fenster läuft ein Tropfen quer über die blinde Scheibe."),
    "Kolmsfurt": ("Vor der Furt spannt sich eine Leine über den Weg. Brand hält das lose Ende.",
                  "Ein Rad hat eine tiefe Spur in den Uferlehm gedrückt."),
    "Schilfland": ("Unter dem hellen Saum an den Halmen liegt eine Handbreit Luft bis zum Wasser.",
                   "Zwischen zwei Schilfbänken verliert sich eine Spur im Schlamm."),
}
VOICES = {
    "Mira": ("„Frag ruhig. Ich kann spülen und zuhören.“", "„Und wenn ich jetzt Ja sage?“",
             "Mira trocknet denselben Becher ein zweites Mal. „Du zuerst.“"),
    "Torwen": ("„Wenn der Fluss dir Land schenkt, wem schuldest du es dann?“",
               "„Hörst du das Wasser noch, wenn du die Augen schließt?“",
               "Torwen dreht den Zweig um. „Von der anderen Seite sieht es anders aus.“"),
    "Hesch": ("„Die Säcke sind trocken. Noch.“", "„Drei Tage haben wir für die erste Fuhre.“",
              "„Was nützt uns Korn, wenn der Karren hier bleibt?“"),
    "Brand": ("„Name. Ladung. In der Reihenfolge.“", "„Für jeden Karren eine Zeile.“",
              "Brand tippt auf das leere Feld im Buch. „Hier.“"),
    "Asche": ("Asche hebt ein Ohr.", "Eine feuchte Nase streift deine Hand.", "Asche schnaubt leise."),
}


def change(who, key, value):
    return dict(ziel=who, op="setze", feld="zustand." + key, wert=value)


def bond(key, memory):
    return [dict(ziel=key, op="erinnerung", wert=memory),
            dict(ziel=key, op="delta", feld="vertrauen.gesamt", wert=1)]


def interpret(text, focus):
    """Nur eindeutige Absichten ändern Ort, Zeit oder Beziehungen."""
    s = text.casefold()
    names = [name for name in VOICES if re.search(r"\b" + name.lower() + r"s?\b", s)]
    target = names[0] if names else focus
    if re.match(r"^(ich )?(frage|sage|erzähle|antworte|rufe|spreche|flüstere|rede|bitte)\b", s):
        return "talk", target
    if s.startswith(("„", '"', "»")):
        return "talk", focus or target
    if re.search(r"\b(nicht|kein\w*|niemals|würde|könnte|falls|wenn)\b", s) or "?" in s:
        return "talk", target
    if re.fullmatch(r"h+m+[.!… ]*|m+h+m*[.!… ]*|aha[.!… ]*", s):
        return "pause", None
    if re.search(r"trocken|trockne|trocknen|ausbreit|breite|trag|zieh|rett|schlepp|reinhol|hole", s) and re.search("korn|säcke|sack|säcken|getreide", s):
        return "rescue", "Hesch"
    if "hesch" in s and re.search("wieg|waage|helf", s):
        return "weigh", "Hesch"
    if (re.match(r"^(?:ich (?:will |möchte )?)?(gehe?n?|laufe?n?|reise[n]?|betrete[n]?|verlasse[n]?|breche|kehre|zurück|hinaus|raus|aufbrechen)\b", s)
            or re.fullmatch(r"(?:ich (?:will|möchte) )?(?:ins?|zur?|an die|zum) .+ (?:gehen|reisen|laufen)[.!]?", s)):
        if "verlasse" in s or "hinaus" in s or "raus" in s:
            return "move", "Kolmsfurt"
        if re.search("schenke|nassen hund|taverne", s):
            return "move", "Schenke"
        if "schilf" in s:
            return "move", "Schilfland"
        if re.search("furt|dorf|ufer|fluss|zoll", s):
            return "move", "Kolmsfurt"
        if target and names:
            return "talk", target
        raise SpielFehler("Wohin möchtest du gehen? Nenne die Schenke, Kolmsfurt oder das Schilfland.")
    if re.match(r"^(ich )?(warte|schlafe|raste|warten|schlafen)\b", s):
        match = re.fullmatch(r"(?:ich )?\w+(?: (einen|ein|\d{1,3}) tage?)?[.!]?", s)
        if not match:
            raise SpielFehler("Gib die Dauer in Tagen an, etwa „Ich warte 3 Tage“.")
        n = match[1]
        return "wait", int(n) if n and n.isdigit() else 1
    if "pfote" in s and re.search("kümm|versorg|verbind|untersuch|prüf|wick", s):
        return "care", "Asche"
    if re.search("helf|abräum|räume|abwasch", s) and "mira" in s:
        return "help", "Mira"
    if "hesch" in s and re.search("zeig|beschreib|verrat", s) and "weg" in s:
        return "share", "Hesch"
    if re.search("schilfweg|spur|pfad", s) and re.search("les|such|prüf|folg|erkund", s):
        return "track", None
    if re.search("schau|seh|betracht|beobacht|umsehen|schweig|lausche|hör", s) and not names:
        return "look", None
    if names or focus or s.startswith(("„", '"')):
        return "talk", target
    return "attempt", None


class FreeGame(Spiel):
    def start(self):
        k = self.kanon
        if not all(k.hat(key) for key in (*PLACES, *VOICES, "B_abende", "v_schilf")):
            raise SpielFehler("Prototyp III benötigt abende_kolmsfurt.json.")
        for place, cast in PLACES.items():
            for actor in cast:
                k.get(actor).setdefault("zustand", {})["ort"] = place
        for actor in ("P1", "Asche"):
            k.get(actor).setdefault("zustand", {})["ort"] = "Schenke"
        k.fuege_ein("beziehungen", dict(id="r_Mira_Hesch", von="Mira", zu="Hesch",
                                         art="bekanntschaft", vertrauen={"gesamt": 0}))
        k.fuege_ein("beziehungen", dict(id="r_P1_Hesch", von="P1", zu="Hesch",
                                         art="bekanntschaft", vertrauen={"gesamt": 0}))
        for actor, plan in [("Hesch", "Korn vor dem Regen ausfahren, sonst bei Mira lagern"),
                            ("Brand", "Den Zoll sichern, bei Umgehung den Nebenweg prüfen"),
                            ("Torwen", "Pegel am Schilf messen, bei Zuhörern den Zweig erklären")]:
            k.fuege_ein("antriebe", dict(id="plan_" + actor, art="plan", traeger=actor,
                                         inhalt=plan, status="verborgen"))
        self.sitzung.update(version=3, book=story.start_book(), start=k.uhr.jetzt().ordinal,
                            focus=None, beats=[], seen=[])
        self.describe(VIEWS["Schenke"][0], "Ruhe", None)
        if k.pruefen():
            raise SpielFehler(str(k.pruefen()))

    def state(self, who):
        return self.kanon.get(who).get("zustand", {})

    @property
    def place(self):
        return self.state("P1")["ort"]

    def cast(self):
        return [actor for actor in VOICES if self.state(actor)["ort"] == self.place]

    def next_id(self):
        return f"free_{len(self.kanon.alle('ereignisse'))}"

    def record(self, title, place, actors, causes, effects, choice=None):
        k = self.kanon
        event = dict(id=self.next_id(), titel=title, ort=place,
                     zeit=k.uhr.jetzt().als_dict(), beteiligte=actors,
                     ursachen=[dict(ref=c, art="entscheidung" if c == "P1" else "Anlass") for c in causes])
        if choice:
            event["wahl"] = choice
        k.fuege_ein("ereignisse", event)
        lines = gebe_weiter(k, event, effects, set(actors), "B_abende")
        event["wirkung"] = [dict(w, aenderung=line) for w, line in zip(effects, lines)]
        return event["id"]

    def advance(self, ticks):
        k = self.kanon
        for _ in range(ticks):
            now = k.uhr.vorruecken(tageszeiten=1)
            elapsed = now.ordinal - self.sitzung["start"]
            if elapsed % 4:
                continue
            day = elapsed // 4
            if day == 2 and k.get("plan_Torwen")["status"] == "verborgen":
                self.record("Torwen geht zum Schilf", "Schenke", ["Torwen"], ["plan_Torwen", "Z2"],
                            [change("Torwen", "ort", "Schilfland")])
            if day == 3 and k.get("plan_Hesch")["status"] == "verborgen":
                route = self.state("Hesch").get("weg")
                friendly = self.kanon.get("r_P1_Mira")["vertrauen"]["gesamt"] > 0
                if route:
                    outcome = "Die erste Fuhre kam über den Schilfweg durch."
                    causes = ["plan_Hesch", route]
                    effects = [change("Hesch", "ort", "Kolmsfurt")]
                elif friendly:
                    outcome = "Mira hat Platz für die Säcke der Heschs geschaffen."
                    causes = ["plan_Hesch", "r_P1_Mira", "a_mira_ruhe"]
                    effects = bond("r_Mira_Hesch", "Wir teilten den knappen Platz.")
                else:
                    outcome = "Vor der Schenke liegen nasse Säcke. Die erste Fuhre ist ausgefallen."
                    causes = ["plan_Hesch", "Z1", "a_mira_ruhe"]
                    effects = [change("Hesch", "sorge", "Nasses Korn")]
                self.record(outcome, "Schenke", ["Hesch", "Mira"], causes,
                            effects + [change("Hesch", "ernte", outcome), change("Hesch", "fuhre", self.next_id()),
                                       dict(ziel="plan_Hesch", op="setze", feld="status", wert="erfuellt" if route or friendly else "aufgegeben")])
            if day == 8 and self.state("Hesch").get("sorge") == "Nasses Korn":
                self.record("Nasses Saatgut verdirbt", "Schenke", ["Hesch", "Mira"],
                            [self.state("Hesch")["fuhre"]], [change("Hesch", "sorge", "Saatgut verloren")])
            if day == 4 and k.get("plan_Brand")["status"] == "verborgen":
                diverted = self.state("Hesch").get("weg")
                self.record("Brand prüft die Spuren am Ufer", "Kolmsfurt", ["Brand"],
                            ["plan_Brand", "Z1", self.state("Hesch").get("fuhre", "Z1")],
                            [change("Brand", "kontrolle", "Schilfweg" if diverted else "Furt")])
            if day >= 5 and day % 7 in (5, 0):
                market = day % 7 == 5
                self.record("Markttag beginnt" if market else "Markt schließt", "Kolmsfurt",
                            ["Hesch", "Brand"], ["Z1", self.state("Hesch").get("fuhre", "Hesch")],
                            [change("Hesch", "ort", "Kolmsfurt" if market else "Schenke"),
                             change("Kolmsfurt", "markt", market), change("Hesch", "gewogen", False)])


    def market_open(self):
        return (self.place == "Kolmsfurt" and self.state("Kolmsfurt").get("markt")
                and not self.state("Hesch").get("gewogen"))

    def can_rescue(self):
        family = self.state("Hesch")
        return (self.place == "Schenke" and "Hesch" in self.cast()
                and family.get("sorge") == "Nasses Korn"
                and self.kanon.uhr.jetzt().ordinal - self.sitzung["start"] < 32)

    def next_exchange(self):
        """Die Szene setzt bei der letzten hörbaren Äußerung an, auch nach dem Laden."""
        seen = self.sitzung["seen"]
        if self.can_rescue():
            lines = [
                "Einer der Heschs stemmt sich gegen die Tür. Die Naht seines Sacks reißt. „Mira! Nur bis morgen. Dann hast du den Platz wieder.“",
                "Mira stellt den Becher ab. „Und wo sitzen meine Gäste?“ Der Mann sieht zu dir herüber. „Packst du mit an? Dann schaffen wir das Korn noch vor morgen ins Trockene.“",
                "Ein paar Körner rollen unter deinen Stuhl. Der Mann hält die Naht mit beiden Händen zu. „Den Sack zuerst. Ich kann ihn so nicht heben.“",
            ]
        elif not self.state("Hesch").get("ernte"):
            lines = [
                "„Den Zoll für einen Karren haben wir“, sagt eine Frau. „Und der zweite?“ Ihr Gegenüber streicht mit dem Daumen eine Zahl vom Tisch.",
                "„Durchs Schilf vielleicht.“ Jetzt spricht er leiser. „Aber wer von uns weiß, wo der Boden trägt?“",
                "Mira bleibt mit dem Tablett am Tisch stehen. „Wenn der Karren hierbleibt, muss ich hinten Platz schaffen. Wer hilft mir dabei?“",
            ]
        elif self.state("Hesch").get("sorge") == "Beim Trocknen":
            lines = ["Mira stößt mit dem Fuß die Tür zu. „Heute bleibt der Tisch frei.“ Einer der Heschs rückt dir seinen Stuhl hin."]
        else:
            return None
        return next((line for line in lines if line not in seen), None)

    def observe(self):
        seen = self.sitzung["seen"]
        harvest = self.state("Hesch").get("ernte")
        post = self.state("Brand").get("kontrolle")
        if self.market_open() and "offer" not in seen[-3:]:
            seen.append("offer")
            return "Die Heschs öffnen einen Sack am Marktstand. „Hilfst du uns beim Wiegen?“", "Nähe"
        if harvest and "Hesch" in self.cast() and harvest not in seen:
            return harvest, "Wendung"
        if post and self.place == "Kolmsfurt" and post not in seen:
            seen.append(post)
            return f"Brand hat eine zweite Liste angelegt. Über der ersten Spalte steht „{post}“.", "Anspannung"

        if self.place == "Schenke" and "Hesch" in self.cast():
            if self.state("Hesch").get("sorge") == "Saatgut verloren":
                loss = "Ein leerer Sack hängt über der Bank. „Das war unser Saatgut“, sagt die Frau vom Nebentisch. „Was säen wir nun?“"
                if loss not in seen:
                    return loss, "Wendung"
            if harvest or any("Am siebzehnten" in item for item in seen):
                exchange = self.next_exchange()
                if exchange:
                    return exchange, "Anspannung" if harvest else "Erkenntnis"
        if self.place == "Schenke" and not harvest and "Hesch" in self.cast():
            if "help" in seen:
                return "Mira deutet auf die freie Ecke. „Da passt doch ein Sack hin. Oder drei.“", "Nähe"
            if "share" not in seen and not any("Am siebzehnten" in item for item in seen):
                return "Am Nebentisch zählt jemand Säcke. „Am siebzehnten“, sagt einer der Heschs. „Dann muss der Karren durch.“", "Anspannung"
        views = VIEWS[self.place]
        return next((v for v in views if v not in seen), views[-1]), "Ruhe"

    def reply(self, actor, text):
        s = text.casefold()
        seen = self.sitzung["seen"]
        if actor == "Torwen":
            if "ertr" in s:
                return "„Wann zuletzt? Ich war nicht dabei.“ Der Zweig ruht auf seinen Knien.", "Ruhe"
            if self.place == "Schilfland" and "twig" in seen and "measured" not in seen:
                seen.append("measured")
                return "Torwen hält den Zweig an einen Halm. Die oberste Kerbe trifft den hellen Saum. „So hoch stand es einmal.“", "Erkenntnis"
            if "twig" not in seen:
                seen.append("twig")
                return "„Eine Kerbe für jeden Wasserstand.“ Torwen legt den Zweig quer über seine Hand. „Und was fehlt da?“", "Erkenntnis"
        if actor in ("Hesch", "Mira") and self.place == "Schenke" and "Hesch" in self.cast():
            if self.can_rescue():
                if actor == "Mira":
                    return "„Legt es auf den Tisch, wenn ihr es heute noch schafft. Morgen ist es zu spät.“", "Anspannung"
                return "„Das Korn muss raus aus den Säcken. Hilfst du uns, es auszubreiten?“", "Anspannung"
            if actor == "Hesch" and not self.state("Hesch").get("ernte"):
                if self.state("Hesch").get("weg"):
                    return "„Wir nehmen den Weg, den du uns gezeigt hast. Hoffentlich hält er.“", "Nähe"
                return "„Brand will für jeden Karren Zoll. Kennst du einen Weg durchs Schilf?“", "Erkenntnis"
        if actor == "Hesch" and self.kanon.get("r_P1_Hesch")["vertrauen"]["gesamt"]:
            return "„Lass die Waage stehen. Für dich messen wir mit der großen Schaufel.“", "Nähe"
        if actor == "Hesch" and self.state(actor).get("ernte"):
            if self.state(actor)["ernte"] not in seen:
                return self.state(actor)["ernte"], "Wendung"
            return "„Beim nächsten Markt zählen wir die Säcke noch einmal.“", "Ruhe"
        if actor == "Brand" and self.state(actor).get("kontrolle") and "list" not in seen:
            seen.append("list")
            return "„Heute kontrollieren wir hier.“ Brand unterstreicht das Wort „" + self.state(actor)["kontrolle"] + "“.", "Anspannung"
        if actor == "Mira" and "help" in seen:
            if "grain" not in seen and self.kanon.get("r_Mira_Hesch")["vertrauen"]["gesamt"]:
                seen.append("grain")
                return "„Weißt du noch, wie wir Platz gemacht haben?“ Mira streicht ein Korn vom Tresen. „Hat gereicht.“", "Nähe"
            if "thanks" not in seen:
                seen.append("thanks")
                return "Mira reicht dir das Tuch. „Du kennst dich ja schon aus.“", "Nähe"
        lines = VOICES[actor]
        count = sum(actor in e["beteiligte"] and "wahl" in e for e in self.kanon.alle("ereignisse"))
        return lines[count % len(lines)], "Anspannung" if actor == "Brand" else "Nähe"

    def describe(self, line, beat, action):
        session = self.sitzung
        book = session["book"]
        fresh = book.get("place") != self.place or book.get("time") != self.kanon.uhr.jetzt().als_dict()
        if fresh:
            story.begin(book, self.kanon, dict(ort=self.place, beteiligte=self.cast()), None)
        if line in session["seen"][-4:] and beat not in ("Wendung", "Erkenntnis") and not fresh:
            line, beat = ("Einen Atemzug lang bleibt es still." if session["beats"][-1] != "Ruhe"
                          else "Aus der Ferne dringt ein kurzes Rufen herüber."), "Ruhe"
        session["seen"].append(line)
        session["beats"] = (session["beats"] + [beat])[-5:]
        text, source = self.erzaehler.render_turn(
            self.kanon, self.place, session["focus"], action, line, session["beats"], book)
        story.append(book, "prose", text, source=source, speaker=session["focus"], action=action)

    def act(self, text):
        if not text or self.sitzung["phase"] != "ruhe":
            raise SpielFehler("Gib eine Handlung ein oder beende zuerst die Pause.")
        self._atomar(lambda: self.resolve(text))
        self.speichern()

    def resolve(self, text):
        session = self.sitzung
        kind, target = interpret(text, session["focus"])
        if kind in ("talk", "share", "help", "care") and target not in self.cast():
            raise SpielFehler("Mit wem möchtest du hier sprechen? Anwesend sind " + ", ".join(self.cast()) + ".")
        seen = session["seen"]
        actors, causes, effects = ["P1"], ["P1"], []
        ticks = 0
        session["focus"] = target if kind == "talk" else None
        if kind == "move":
            if target == self.place:
                raise SpielFehler("Du bist bereits dort.")
            actors.append("Asche")
            effects = [change(a, "ort", target) for a in actors]
            ticks = 1
            title = "Aufbruch nach " + self.kanon.name(target)
        elif kind == "wait":
            if not 1 <= target <= self.kanon.uhr.max_simulation_tage:
                raise SpielFehler("Warte zwischen einem und 30 Tagen.")
            ticks = target * 4
            title = "Warten"
        elif kind == "rescue":
            if not self.can_rescue():
                raise SpielFehler("Hier wartet gerade kein nasser Sack auf Hilfe.")
            actors += ["Hesch", "Mira"]
            causes.append(self.state("Hesch")["fuhre"])
            title, beat = "Das Saatgut ausgebreitet", "Wendung"
            line = "Mira zieht die Bänke auseinander. Das Korn rieselt über die Tischplatte. „Die Fuhre ist weg“, sagt die Frau. „Aber jetzt haben wir noch etwas zum Säen.“"
            effects = (bond("r_P1_Hesch", "Das Saatgut gemeinsam ausgebreitet.")
                       + bond("r_Mira_Hesch", "Ein Tisch für das Saatgut.")
                       + [change("Hesch", "sorge", "Beim Trocknen")])
        elif kind == "weigh":
            if not self.market_open() or target not in self.cast():
                raise SpielFehler("Das geht nur am offenen Marktstand in Kolmsfurt, einmal pro Markt.")
            actors.append(target)
            causes.append(self.kanon.get("Kolmsfurt")["history"][-1])
            title, beat = "Korn gewogen", "Nähe"
            line = "Die Waagschalen pendeln sich ein. Einer der Heschs schiebt dir die große Schaufel zu."
            effects = bond("r_P1_Hesch", "Gemeinsam Korn gewogen.") + [change("Hesch", "gewogen", True)]
        elif kind == "talk":
            actors.append(target)
            title = "Gespräch mit " + target
            line, beat = self.reply(target, text)
            if target == "Torwen" and "heard" not in seen:
                effects = bond("r_P1_Torwen", "Beim Zweig zugehört.")
                seen.append("heard")
        elif kind in ("care", "help", "share"):
            actors.append(target)
            if kind in seen:
                raise SpielFehler("Das hast du bereits getan.")
            if kind == "care":
                title, line = "Asches Pfote", "Asche lässt die Pfote in deiner Hand liegen. Beim Aufstehen schont er sie noch."
                causes.append("e_asche_lenkt_ab")
                effects = bond("r_P1_Asche", "Die schmerzende Pfote behutsam untersucht.")
            elif kind == "help":
                title, line = "Gemeinsam abräumen", "Mira reicht dir den letzten Stapel. „Da hinten. Den Platz könnten wir brauchen.“"
                effects = bond("r_P1_Mira", "Zusammen Platz geschaffen.")
            else:
                if self.state("Hesch").get("ernte"):
                    raise SpielFehler("Für die erste Fuhre ist es zu spät.")
                if not self.state("P1").get("weg"):
                    raise SpielFehler("Du musst den Weg erst im Schilfland erkunden.")
                title, line = "Den Weg beschreiben", "Einer der Heschs zeichnet die Biegung mit dem Finger nach. „Da kommt der Karren durch?“"
                causes.append(self.state("P1")["weg"])
                effects = [change("Hesch", "weg", self.next_id()),
                           dict(op="sicht_neu", ziel="Hesch", wert=dict(inhalt="Es gibt einen Schilfweg.", herkunft="behauptung"))]
            seen.append(kind)
            beat = "Nähe"
        elif kind == "track":
            if self.place != "Schilfland" or self.kanon.get("v_schilf")["stufe"] < 1:
                raise SpielFehler("Schilfwege kannst du im Schilfland lesen.")
            title, line, beat = "Schilfweg gelesen", "Zwei Spuren laufen um die Binsen. Der Boden dazwischen trägt einen Karren.", "Erkenntnis"
            causes.append("v_schilf")
            effects = [change("P1", "weg", self.next_id())]
        elif kind in ("look", "pause"):
            title = "Beobachtung" if kind == "look" else "Zögern"
        else:
            raise SpielFehler("Das kann ich noch nicht einordnen. Was möchtest du tun oder wen sprichst du an?")

        story.append(session["book"], "choice", text)
        self.record(title, self.place, actors, causes, effects, text)
        self.advance(ticks)
        if kind in ("wait", "move", "look", "pause"):
            line, beat = self.observe()
        self.describe(line, beat, text)

    def zustand(self):
        data = super().zustand()
        cast = self.cast()
        visible = {e["id"] for e in self.kanon.alle("ereignisse") if "P1" in e["beteiligte"]}
        data["chronik"] = [dict(e, wirkung=[], ursachen=[]) for e in data["chronik"] if e["id"] in visible]
        for relation in data["beziehungen"]:
            relation["anwesend"] = relation["zu"] in cast
        hints = ["Ich sehe mich um"]
        if self.can_rescue():
            hints.insert(0, "Ich breite das Korn zum Trocknen aus")
        elif self.place == "Schenke" and not self.state("Hesch").get("ernte"):
            hints.append("Ich höre genauer hin")
        if "Torwen" in cast:
            hints.append("Ich frage Torwen, was er schnitzt")
        if "Mira" in cast and "help" not in self.sitzung["seen"]:
            hints.append("Ich helfe Mira beim Abräumen")
        if self.place == "Schilfland":
            hints.append("Ich suche einen Schilfweg")
        if "Hesch" in cast and self.state("P1").get("weg") and not self.state("Hesch").get("ernte") and "share" not in self.sitzung["seen"]:
            hints.append("Ich zeige Hesch den Weg")
        if self.market_open():
            hints.append("Ich helfe Hesch beim Wiegen")
        hints += ["Ich gehe " + label for place, label in
                  zip(PLACES, ("in die Schenke", "zur Furt", "ins Schilfland")) if place != self.place]
        return data | dict(book=self.sitzung["book"], place=self.kanon.name(self.place),
                           cast=cast, hints=hints, offene_karten=0)

    def naechste_szene(self):
        raise SpielFehler("Formuliere deine eigene Handlung.")

    def rueckkehr(self, tage):
        if self.sitzung["phase"] != "pause":
            raise SpielFehler("Erst pausieren.")

        def resume():
            self.sitzung["phase"] = "ruhe"
            if tage:
                self.resolve(f"Ich warte {tage} Tage")

        self._atomar(resume)
        self.speichern()
