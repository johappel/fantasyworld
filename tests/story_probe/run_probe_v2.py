"""Zweite Erzählprobe: Episode 1 mit Bogen. Das Skript führt Ort, Uhr, Besitz und Freigaben.

Aufruf: python tests/story_probe/run_probe_v2.py [--model ID] [--provider TAG] [--runs 3] [--check]
--check prüft Freigaben und Kontext ohne Netz. Die Handlung je Eingabe steht in der Falldatei;
die Deutung freier Eingaben ist nicht Teil dieser Probe.
"""
import argparse
import http.client
import json
import os
import statistics
import sys
import time
from datetime import datetime

from run_probe import CHOICES, HERE, ROOT, _object, post

MODEL = "deepseek/deepseek-v4.1-flash-1214"
# DeepInfra: etablierter Anbieter, ausgewiesene fp8-Gewichte, Schema und abschaltbares Denken,
# besteht data_collection=deny und kostet wenig.
PROVIDER = "deepinfra/fp8"
PROMPT_FILE = "erzaehler.v2.txt"
DATA_FILE = "bogen-e1-probe.v1.json"
START = 6 * 60 + 42
APPOINTMENT = 7 * 60 + 30
EMIL_LEAVES = 7 * 60 + 12
TO_SCHOOL = {"wohnung": 25, "gasse": 10, "buchladen": 11}
WARN_SLACK = 15  # Warnung, sobald höchstens so viele Minuten Luft bleiben.

SCHEMA = _object({
    "lesart": {"type": "string"},
    "erzaehltext": {"type": "string"},
    "neue_fakten": {"type": "array", "items": {"type": "string"}},
    "vorschlaege": _object({key: {"type": "string"} for key in CHOICES}),
})


def clock(minute: int) -> str:
    return f"{minute // 60}:{minute % 60:02}"


def initial() -> dict:
    return {
        "ort": "wohnung", "minute": START, "kabel": "wohnung", "junge": "gasse",
        "freigegeben": [], "feststehend": [], "verlauf": [], "gewarnt": False,
    }


def advance(data: dict, state: dict, move: dict) -> tuple[list[str], str | None, list[str], str | None]:
    """Führt Ort und Uhr und gibt Fakten frei. Liefert neu Freigegebenes, Geschehen, Gegenüber, Warnung."""
    action = move["handlung"]
    release, happens, remote, before = [], None, [], state["minute"]
    if action == "nachricht_kabel":
        state["minute"] += 1
        release = ["kabel"]
        happens = "Du fragst Hannah per Nachricht, welches Kabel sie meint. Sie antwortet kurz per Nachricht."
        remote = [data["fakten"]["kabel"]]
    elif action == "zuhoeren":
        state["minute"] += 2
        happens = "Ein paar Augenblicke vergehen am selben Ort. Niemand meldet sich."
    elif action == "gehen_musikschule":
        if state["ort"] != "wohnung":
            raise ValueError("Die Probe kennt nur den Weg ab der Wohnung.")
        # Der Weg führt durch die Gasse; beim ersten neuen Anlass wird angehalten.
        state["minute"] += 15
        state["ort"] = "gasse"
        release = ["musik", "licht"] + (["junge"] if state["junge"] == "gasse" else [])
        happens = (
            "Du gehst los Richtung Musikschule. In der Krämergasse hält dich etwas auf; "
            "hier endet der Zug. Bis zur Musikschule ist es noch ein Stück."
        )
    elif action == "hinhoeren":
        state["minute"] += 2
        release = ["schluss"] if state["ort"] == "gasse" else []
        happens = "Du bleibst stehen und hörst genau hin."
    elif action == "junge_ansprechen":
        state["minute"] += 3
        if state["ort"] == "gasse" and state["junge"] == "gasse":
            release = ["plan", "emil"]
            happens = (
                "Du sprichst den Jungen an und fragst, was los ist. Er zeigt dir den Plan und antwortet. "
                "Du versprichst nichts."
            )
        else:
            happens = "Der Junge ist nicht mehr hier."
    else:
        raise ValueError(f"unbekannte Handlung: {action}")
    if state["junge"] == "gasse" and before < EMIL_LEAVES <= state["minute"]:
        state["junge"] = "buchladen"
        if state["ort"] == "gasse":
            happens = f"{happens} Der Junge geht in den Buchladen."
    release = [key for key in release if key not in state["freigegeben"]]
    state["freigegeben"] += release
    warning = None
    slack = APPOINTMENT - state["minute"] - TO_SCHOOL.get(state["ort"], 0)
    if state["ort"] != "musikschule" and not state["gewarnt"] and slack <= WARN_SLACK:
        state["gewarnt"] = True
        warning = (
            f"Ein Blick aufs Handy: {clock(state['minute'])} Uhr. Bis zur Musikschule sind es "
            f"{TO_SCHOOL[state['ort']]} Minuten, dein Termin ist um 7:30 Uhr."
        )
    return release, happens, remote, warning


def present(state: dict) -> list[str]:
    if state["ort"] == "gasse" and state["junge"] == "gasse":
        return ["Emil, ein Junge mit Brille" if "emil" in state["freigegeben"] else "ein Junge mit Brille"]
    return []


def build_request(data: dict, state: dict, move: dict, release: list, happens: str, remote: list) -> dict:
    cable = "liegt in deiner Wohnung" + ("" if state["ort"] == "wohnung" else ", du hast es nicht bei dir")
    return {
        "wissen": data["wissen"],
        "ort": data["orte"][state["ort"]],
        "uhrzeit": clock(state["minute"]),
        "anwesend": present(state),
        "besitz": {"schwarzes Kabel": cable},
        "gegenueber": {"Hannah Reimers, per Nachricht": remote} if remote else {},
        "wahrnehmbar": [data["fakten"][key] for key in release],
        # Früher Freigegebenes bleibt bekannt, auch wenn es hier nicht mehr wahrnehmbar ist.
        "bereits_erfahren": [data["fakten"][key] for key in state["freigegeben"] if key not in release],
        "feststehend": state["feststehend"],
        "verlauf": state["verlauf"],
        "zug": {"art": move["art"], "eingabe": move["eingabe"]},
        "geschieht": happens,
    }


def validate(content: str) -> dict:
    data = json.loads(content)
    if not isinstance(data, dict) or set(data) != set(SCHEMA["properties"]):
        raise ValueError("Felder passen nicht zum Schema")
    if not all(isinstance(fact, str) for fact in data["neue_fakten"]):
        raise ValueError("neue_fakten sind keine Sätze")
    choices = data["vorschlaege"]
    if set(choices) != set(CHOICES) or not all(text.strip() for text in choices.values()):
        raise ValueError("nicht genau drei Vorschläge")
    return data


def call(key: str, model: str, provider: str, prompt: str, request: dict) -> dict:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(request, ensure_ascii=False)},
        ],
        "response_format": {"type": "json_schema", "json_schema": {"name": "zug", "strict": True, "schema": SCHEMA}},
        "reasoning": {"effort": "none"},
        "max_tokens": 2000,
        "usage": {"include": True},
        "provider": {
            "order": [provider], "only": [provider], "allow_fallbacks": False,
            "require_parameters": True, "data_collection": "deny",
        },
    }
    record = {"errors": [], "output": None, "seconds": None, "usage": {}}
    for attempt in range(3):
        if attempt:
            time.sleep(4)
        started = time.monotonic()
        try:
            status, raw = post(key, payload)
            record["seconds"] = round(time.monotonic() - started, 2)
            body = json.loads(raw)
            if status != 200 or "error" in body:
                record["errors"].append(f"HTTP {status}: {raw[:600].strip()}")
                if status in (408, 429) or status >= 500 or status == 200:
                    continue
                break
            record["provider"] = body.get("provider")
            record["usage"] = body.get("usage") or {}
            record["raw_content"] = body["choices"][0]["message"].get("content")
            record["output"] = validate(record["raw_content"])
            break
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as error:
            record["seconds"] = round(time.monotonic() - started, 2)
            record["errors"].append(f"{type(error).__name__}: {error}")
    return record


def play(data: dict, run: int, narrate):
    state = initial()
    for index, move in enumerate(data["zuege"], 1):
        release, happens, remote, warning = advance(data, state, move)
        request = build_request(data, state, move, release, happens, remote)
        record = narrate(request)
        record.update(run=run, turn=index, request=request, released=release, warning=warning,
                      place=state["ort"], clock=clock(state["minute"]))
        yield record
        output = record["output"]
        if output is None:
            return
        new = [fact for fact in output["neue_fakten"] if fact not in state["feststehend"]]
        record["new_facts"] = new
        state["feststehend"] = state["feststehend"] + new
        text = output["erzaehltext"] + (f"\n\n{warning}" if warning else "")
        state["verlauf"] = state["verlauf"] + [{"eingabe": move["eingabe"], "erzaehltext": text}]


def check(data: dict, prompt: str) -> None:
    """Prüft Freigaben, Uhr, Warnung und Emil ohne Netz."""
    empty = {"output": {"erzaehltext": "-", "neue_fakten": []}}
    records = list(play(data, 0, lambda request: dict(empty)))
    assert [r["clock"] for r in records] == ["6:43", "6:45", "7:00", "7:02", "7:05"]
    assert [r["released"] for r in records] == [["kabel"], [], ["musik", "licht", "junge"], ["schluss"], ["plan", "emil"]]
    assert [bool(r["warning"]) for r in records] == [False, False, False, False, True]
    sent = prompt + json.dumps([r["request"] for r in records], ensure_ascii=False)
    for word in ("gestorben", "hinterlegt", "Archiv", "aufbewahrt", "Margarete", "1964", "Walter", "1908", "Tür"):
        assert word not in sent, word
    late = {**data, "zuege": data["zuege"][:4] + [{"eingabe": "warten", "art": "eingabe", "handlung": "zuhoeren"}] * 6}
    last = list(play(late, 0, lambda request: dict(empty)))
    assert any("geht in den Buchladen" in r["request"]["geschieht"] for r in last)
    assert last[-1]["request"]["anwesend"] == []
    print("Prüfung ohne Netz bestanden.")


def report(records: list, data: dict, model: str, provider: str) -> str:
    times = [r["seconds"] for r in records if r["output"]]
    total = sum(r["usage"].get("cost") or 0 for r in records)
    lines = [
        "# Zweite Erzählprobe: Episode 1 mit Bogen", "",
        f"Modell `{model}`, Anbieter fest `{provider}` (ohne Ausweichen, `data_collection: deny`), "
        f"Prompt `{PROMPT_FILE}`, Daten `{DATA_FILE}`, Denkmodus aus. Hypothetische Prüfszenen.", "",
        f"Aufrufe {len(records)}, gültig {sum(bool(r['output']) for r in records)}, "
        f"mit Wiederholung oder Fehler {sum(bool(r['errors']) for r in records)}, "
        f"Antwortzeit Median {statistics.median(times) if times else '-'} s, Maximum {max(times, default='-')} s, "
        f"Kosten {total:.5f} $.",
    ]
    for index, move in enumerate(data["zuege"], 1):
        lines += ["", "---", "", f"## Zug {index}: `{move['eingabe']}`"]
        for r in (r for r in records if r["turn"] == index):
            request, usage = r["request"], r["usage"]
            lines += [
                "", f"### Lauf {r['run']} · {request['ort']} · {r['clock']} Uhr", "",
                f"{r['seconds']} s · {usage.get('prompt_tokens')} + {usage.get('completion_tokens')} Tokens · "
                f"{usage.get('cost') or 0:.6f} $ · {r.get('provider')}", "",
                f"Anwesend: {', '.join(request['anwesend']) or 'niemand'} · Kabel: {request['besitz']['schwarzes Kabel']}",
                "", f"Geschieht: {request['geschieht']}", "",
                "Neu freigegeben: " + (" / ".join(data["fakten"][k] for k in r["released"]) or "nichts"), "",
            ]
            if r["errors"]:
                lines += ["Fehler: " + " | ".join(r["errors"]), ""]
            output = r["output"]
            if output is None:
                lines.append("Keine gültige Ausgabe.")
                continue
            lines += [f"*Lesart:* {output['lesart']}", "", output["erzaehltext"], ""]
            if r["warning"]:
                lines += [f"> **Vom Skript:** {r['warning']}", ""]
            lines += ["Neu festgehalten:", ""]
            lines += [f"- {fact}" for fact in r.get("new_facts", [])] or ["- nichts"]
            lines += [""] + [f"{n}. {output['vorschlaege'][k]}" for n, k in enumerate(CHOICES, 1)]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--provider", default=PROVIDER)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((HERE / DATA_FILE).read_text(encoding="utf-8"))
    prompt = (HERE / "prompts" / PROMPT_FILE).read_text(encoding="utf-8")
    check(data, prompt)
    if args.check:
        return 0
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        print("OPENROUTER_API_KEY fehlt.", file=sys.stderr)
        return 2
    out = ROOT / "var" / "story_probe" / datetime.now().strftime("%Y%m%d-%H%M%S-bogen")
    out.mkdir(parents=True)
    records = []
    with open(out / "raw.jsonl", "w", encoding="utf-8") as raw:
        for run in range(1, args.runs + 1):
            for record in play(data, run, lambda request: call(key, args.model, args.provider, prompt, request)):
                records.append(record)
                print(run, record["turn"], record["seconds"], "ok" if record["output"] else record["errors"][-1][:300], flush=True)
            # Nach jedem Lauf schreiben, damit auch bei Abbruch etwas lesbar bleibt.
            for record in records[-len(data["zuege"]):]:
                if record["run"] == run:
                    raw.write(json.dumps(record, ensure_ascii=False) + "\n")
            (out / "vergleich.md").write_text(report(records, data, args.model, args.provider), encoding="utf-8")
    print(out / "vergleich.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
