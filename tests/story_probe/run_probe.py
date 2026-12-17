"""Modellprobe für das freie Spiel über OpenRouter. Nur Standardbibliothek, ohne Zugriff auf Spielstände.

Aufruf: python tests/story_probe/run_probe.py [--only ID ...] [--runs N]
Der Schlüssel kommt ausschließlich aus OPENROUTER_API_KEY und wird nie ausgegeben oder gespeichert.
"""
import argparse
import http.client
import json
import os
import statistics
import sys
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HOST = "openrouter.ai"
PATH = "/api/v1/chat/completions"
MODELS = ("deepseek/deepseek-v4.1-flash-1214", "anthropic/claude-haiku-5.5")
PROMPT_FILE = "erzaehler.v1.txt"
CASES_FILE = "cases.v1.json"
TIMEOUT = 60
MAX_TOKENS = 2000
MAX_BODY = 1024 * 1024
FIELDS = ("lesart", "erzaehltext", "minuten", "vorschlaege")
CHOICES = ("erster", "zweiter", "dritter")


def _object(properties):
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


# Drei benannte Felder erzwingen genau drei Vorschläge, auch ohne minItems/maxItems.
SCHEMA = _object({
    "lesart": {"type": "string"},
    "erzaehltext": {"type": "string"},
    "minuten": {"type": "integer"},
    "vorschlaege": _object({key: {"type": "string"} for key in CHOICES}),
})


def post(key: str, payload: dict) -> tuple[int, str]:
    # Direkte Verbindung: keine Umgebungs-Proxys, keine Weiterleitungen.
    with closing(http.client.HTTPSConnection(HOST, timeout=TIMEOUT)) as connection:
        connection.request("POST", PATH, body=json.dumps(payload).encode("utf-8"), headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        })
        with connection.getresponse() as response:
            raw = response.read(MAX_BODY)
            return response.status, raw.decode("utf-8", errors="replace").replace(key, "***")


def validate(content: str) -> dict:
    data = json.loads(content)
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError("Felder passen nicht zum Schema")
    if not isinstance(data["minuten"], int) or not 0 <= data["minuten"] <= 1440:
        raise ValueError("minuten außerhalb des Bereichs")
    choices = data["vorschlaege"]
    if not isinstance(choices, dict) or set(choices) != set(CHOICES):
        raise ValueError("nicht genau drei Vorschläge")
    return data


def call(key: str, model: str, prompt: str, request: dict) -> dict:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(request, ensure_ascii=False)},
        ],
        "response_format": {"type": "json_schema", "json_schema": {"name": "zug", "strict": True, "schema": SCHEMA}},
        "reasoning": {"effort": "none"},
        "max_tokens": MAX_TOKENS,
        "usage": {"include": True},
        # Nur Anbieter, die Schema und Denkmodus-Einstellung wirklich beachten.
        "provider": {"require_parameters": True},
    }
    record = {"model": model, "request": request, "errors": [], "output": None, "seconds": None, "usage": {}}
    for _ in range(2):
        started = time.monotonic()
        retry = False
        try:
            status, raw = post(key, payload)
            record["seconds"] = round(time.monotonic() - started, 2)
            body = json.loads(raw)
            if status != 200 or "error" in body:
                record["errors"].append(f"HTTP {status}: {raw[:600].strip()}")
                retry = status in (408, 429) or status >= 500
            else:
                record["provider"] = body.get("provider")
                record["served_model"] = body.get("model")
                record["usage"] = body.get("usage") or {}
                choice = body["choices"][0]
                record["finish_reason"] = choice.get("finish_reason")
                record["raw_content"] = choice["message"].get("content")
                record["output"] = validate(record["raw_content"])
                return record
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as error:
            record["seconds"] = round(time.monotonic() - started, 2)
            record["errors"].append(f"{type(error).__name__}: {error}")
            retry = True
        if not retry:
            break
        time.sleep(3)
    return record


def clock(start: str, minutes: int) -> str:
    hour, minute = map(int, start.split(":"))
    total = hour * 60 + minute + minutes
    return f"{total // 60 % 24}:{total % 60:02}"


def request_for(base: dict, place: str, when: str, history: list, move: dict) -> dict:
    return {**base, "ort": place, "uhrzeit": when, "verlauf": history, "zug": move}


def run_case(key, model, prompt, base, case, run):
    request = request_for(base, case["ort"], case["uhrzeit"], case.get("verlauf", []), case["zug"])
    record = call(key, model, prompt, request)
    record.update(case=case["id"], title=case["titel"], run=run)
    return [record]


def run_chain(key, model, prompt, base, chain, run):
    history, records, when, previous = [], [], chain["uhrzeit"], None
    for index, step in enumerate(chain["zuege"], 1):
        move = dict(step)
        if move.get("eingabe") == "$vorschlag1":
            move["eingabe"] = previous["vorschlaege"]["erster"] if previous else "Ich sehe mich um."
        # Das Schema führt keinen Ort. Nach dem ersten Zug ergibt er sich aus dem Verlauf.
        place = chain["ort"] if index == 1 else f"ergibt sich aus dem Verlauf, zu Beginn: {chain['ort']}"
        record = call(key, model, prompt, request_for(base, place, when, list(history), move))
        record.update(case=f"{chain['id']}-{index}", title=f"{chain['titel']}, Zug {index}", run=run)
        records.append(record)
        previous = record["output"]
        if previous is None:
            break
        when = clock(when, previous["minuten"])
        history.append({"eingabe": move.get("eingabe") or "(Erzähl weiter)", "erzaehltext": previous["erzaehltext"]})
    return records


def cost(record) -> float:
    return record["usage"].get("cost") or 0.0


def describe_move(record) -> str:
    request = record["request"]
    move = request["zug"]
    lines = [f"Ort: {request['ort']} · Uhrzeit: {request['uhrzeit']} · Art: `{move['art']}`"]
    if move.get("eingabe"):
        lines.append(f"\n**Eingabe:** `{move['eingabe']}`")
    if move.get("klarstellung"):
        lines.append(f"\nVerworfen: {move['verworfene_fassung']}\n\nKlarstellung: {move['klarstellung']}")
    for turn in request["verlauf"][-1:]:
        lines.append(f"\nVorher ({turn['eingabe']}): {turn['erzaehltext']}")
    return "\n".join(lines)


def describe_output(record) -> str:
    usage = record["usage"]
    reasoning = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
    meta = (
        f"{record['seconds']} s · {usage.get('prompt_tokens')} + {usage.get('completion_tokens')} Tokens"
        f" (Denken: {reasoning}) · {cost(record):.6f} $ · Anbieter: {record.get('provider')}"
    )
    parts = [f"#### {record['model']}", meta]
    if record["errors"]:
        parts.append("Fehler: " + " | ".join(record["errors"]))
    output = record["output"]
    if output is None:
        parts.append("Keine gültige Ausgabe." + (f"\n\n```\n{record['raw_content']}\n```" if record.get("raw_content") else ""))
    else:
        parts.append(f"*Lesart:* {output['lesart']}")
        parts.append(output["erzaehltext"] or "*(kein Erzähltext)*")
        parts.append(f"*Minuten:* {output['minuten']}")
        parts.append("\n".join(f"{n}. {output['vorschlaege'][k]}" for n, k in enumerate(CHOICES, 1)))
    return "\n\n".join(parts)


def report(records: list) -> str:
    lines = [
        "# Modellprobe Erzählzug", "",
        f"Prompt `{PROMPT_FILE}`, Fälle `{CASES_FILE}` (hypothetische Prüfszenen). Denkmodus: `reasoning.effort = none`.", "",
        "| Modell | Aufrufe | gültig | mit Fehler | Median s | Max s | Eingabe-Tokens | Ausgabe-Tokens | Kosten $ | je Zug $ |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model in MODELS:
        own = [r for r in records if r["model"] == model]
        times = [r["seconds"] for r in own if r["output"]]
        total = sum(map(cost, own))
        lines.append(
            f"| {model} | {len(own)} | {sum(bool(r['output']) for r in own)} | {sum(bool(r['errors']) for r in own)}"
            f" | {statistics.median(times) if times else '-'} | {max(times, default='-')}"
            f" | {sum(r['usage'].get('prompt_tokens') or 0 for r in own)}"
            f" | {sum(r['usage'].get('completion_tokens') or 0 for r in own)}"
            f" | {total:.5f} | {total / max(1, len(own)):.6f} |"
        )
    groups: dict = {}
    for record in records:
        groups.setdefault((record["case"], record["run"]), []).append(record)
    for (case, run), group in groups.items():
        lines += ["", "---", "", f"## {case}: {group[0]['title']} (Lauf {run})"]
        # In der Kette hat jedes Modell seinen eigenen Verlauf.
        if case.startswith("kette"):
            for record in group:
                lines += ["", f"### {record['model']}: Zug", "", describe_move(record), "", describe_output(record)]
        else:
            lines += ["", describe_move(group[0])]
            for record in group:
                lines += ["", describe_output(record)]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="Fall-Kennungen oder 'kette'")
    parser.add_argument("--runs", type=int, default=1)
    args = parser.parse_args()
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        print("OPENROUTER_API_KEY fehlt.", file=sys.stderr)
        return 2
    prompt = (HERE / "prompts" / PROMPT_FILE).read_text(encoding="utf-8")
    cases = json.loads((HERE / CASES_FILE).read_text(encoding="utf-8"))
    out = ROOT / "var" / "story_probe" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    jobs = [(run_case, case) for case in cases["faelle"]] + [(run_chain, cases["kette"])]
    records = []
    with open(out / "raw.jsonl", "w", encoding="utf-8") as raw:
        for run in range(1, args.runs + 1):
            for function, case in jobs:
                if args.only and case["id"] not in args.only:
                    continue
                for model in MODELS:
                    for record in function(key, model, prompt, cases["lage"], case, run):
                        records.append(record)
                        raw.write(json.dumps(record, ensure_ascii=False) + "\n")
                        raw.flush()
                        print(record["case"], model, record["seconds"], "ok" if record["output"] else record["errors"][-1][:300], flush=True)
                (out / "vergleich.md").write_text(report(records), encoding="utf-8")
    print(out / "vergleich.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
