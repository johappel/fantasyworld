"""Lokale Modellevaluation gegen Ollama auf localhost (Werkzeug, kein pytest-Test).

Aufruf:  python tests/model_eval/run_eval.py setup
         python tests/model_eval/run_eval.py run
         python tests/model_eval/run_eval.py report var/model_eval/<Lauf>
Nur Standardbibliothek. Rohausgaben landen in var/model_eval/ (nicht eingecheckt).
"""
import ctypes
import json
import math
import re
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "var" / "model_eval"
HOST = "http://127.0.0.1:11434"  # ausschließlich lokal
ORIGINAL = "coolc4228/pipsqueak3:latest"
FREE = "fantasyworld-eval-pipsqueak3:v1"
JSON_ROLES = ("absicht", "figur", "regie", "planung", "pruefung")
LIMIT = {"absicht": 500, "figur": 500, "regie": 300, "erzaehlung": 400, "planung": 1800, "pruefung": 300}

# Variante: (Modell, Art der Rollenübergabe, Schema erzwungen, Denkmodus, Wiederholungen)
VARIANTS = {
    "frei": (FREE, "system", True, False, 5),
    "frei_ohne_schema": (FREE, "system", False, False, 3),
    "frei_denken": (FREE, "system", True, True, 3),
    "original_rolle": (ORIGINAL, "system", True, False, 3),
    "original_persona": (ORIGINAL, "user", True, False, 3),
}
THINK_CASES = ("A-Z5", "A-warten-frist", "F-mira-komm1", "F-winde-offen-1", "P-flut21", "P-faehre-frueh")


def load(name):
    return json.loads((HERE / "cases" / name).read_text(encoding="utf-8"))


def prompt(role):
    return (HERE / "prompts" / f"{role}.v1.md").read_text(encoding="utf-8")


def post(path, data, timeout=300):
    req = urllib.request.Request(HOST + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout)


def get(path):
    return json.loads(urllib.request.urlopen(HOST + path, timeout=30).read())


def cli(*args):
    return subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace").stdout


def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    original = cli("ollama", "show", "--modelfile", ORIGINAL)
    blob = re.search(r"^FROM (?!coolc)(.+)$", original, re.M).group(1).strip()
    generated = OUT / "Modelfile.generated"
    generated.write_text((HERE / "Modelfile").read_text(encoding="utf-8").replace("{{BASE_GGUF}}", blob),
                         encoding="utf-8", newline="\n")
    subprocess.run(["ollama", "create", FREE, "-f", str(generated)], check=True)
    derived = cli("ollama", "show", "--modelfile", FREE)
    (OUT / "modelfile_original.txt").write_text(original, encoding="utf-8")
    (OUT / "modelfile_frei.txt").write_text(derived, encoding="utf-8")
    (OUT / "show_frei.txt").write_text(cli("ollama", "show", FREE), encoding="utf-8")
    assert not re.search(r"^(SYSTEM|MESSAGE)\b", derived, re.M), "Persona mitvererbt"
    rendered = {}
    for model in (ORIGINAL, FREE):
        for label, msgs in (("mit_system", [{"role": "system", "content": "ROLLE"}, {"role": "user", "content": "EINGABE"}]),
                            ("ohne_system", [{"role": "user", "content": "EINGABE"}])):
            body = {"model": model, "messages": msgs, "stream": False, "think": False, "_debug_render_only": True}
            rendered[f"{model} {label}"] = json.load(post("/api/chat", body))["_debug_info"]["rendered_template"]
    (OUT / "wirksamer_prompt.json").write_text(json.dumps(rendered, ensure_ascii=False, indent=1), encoding="utf-8")
    for key, value in rendered.items():
        print(f"{key}: {len(value)} Zeichen, PipSqueak={'PipSqueak' in value}")


# ---------- Messung ----------

class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ("total", "avail", "tp", "ap", "tv", "av", "ev")]


def ram_used():
    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return (status.total - status.avail) / 2**30


class Sampler(threading.Thread):
    def __init__(self, path):
        super().__init__(daemon=True)
        self.path, self.stop = path, threading.Event()

    def run(self):
        with self.path.open("a", encoding="utf-8") as handle:
            while not self.stop.is_set():
                gpus = [[float(x) for x in line.split(",")] for line in cli(
                    "nvidia-smi", "--query-gpu=memory.used,power.draw", "--format=csv,noheader,nounits").split("\n") if line]
                procs = 0.0
                for line in cli("tasklist", "/FO", "CSV", "/NH").splitlines():
                    cells = line.strip('"').split('","')
                    if len(cells) == 5 and re.search("ollama|llama", cells[0], re.I):
                        procs += int(re.sub(r"\D", "", cells[4]) or 0) / 2**20
                handle.write(json.dumps({"t": time.time(), "gpu": gpus, "ram_gib": ram_used(), "ollama_ram_gib": procs}) + "\n")
                handle.flush()
                self.stop.wait(1.0)


def chat(model, messages, *, schema=None, think=False, limit=500, options=None):
    body = {"model": model, "messages": messages, "stream": True, "think": think,
            "options": {"num_predict": limit, **(options or {})}}
    if schema:
        body["format"] = schema
    start = time.perf_counter()
    text, thought, first, sentence, last = "", "", None, None, {}
    try:
        for line in post("/api/chat", body, timeout=180):
            last = json.loads(line)
            if "error" in last:
                raise RuntimeError(last["error"])
            message = last.get("message", {})
            thought += message.get("thinking") or ""
            piece = message.get("content") or ""
            if piece:
                first = first or time.perf_counter() - start
                text += piece
                if sentence is None and re.search(r"[.!?][«“\"]?(\s|$)", text):
                    sentence = time.perf_counter() - start
        error = None if last.get("done_reason") == "stop" else f"done_reason={last.get('done_reason')}"
    except Exception as exc:  # Ausfall wird gezählt, nicht verschluckt
        error = f"{type(exc).__name__}: {exc}"
    return {"text": text, "thinking": thought, "error": error, "ttft": first,
            "erster_satz": sentence, "total": time.perf_counter() - start,
            "tok_in": last.get("prompt_eval_count"), "tok_out": last.get("eval_count"),
            "load_s": last.get("load_duration", 0) / 1e9,
            "prompt_s": last.get("prompt_eval_duration", 0) / 1e9,
            "eval_s": last.get("eval_duration", 0) / 1e9}


# ---------- Automatische Prüfung ----------

def form_errors(value, schema, path="$"):
    kind = schema["type"]
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    if not isinstance(value, types[kind]):
        return [f"{path}: kein {kind}"]
    errors = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: Wert außerhalb der Liste")
    if kind == "object":
        errors += [f"{path}.{k}: fehlt" for k in schema["required"] if k not in value]
        errors += [f"{path}.{k}: zusätzlich" for k in value if k not in schema["properties"]]
        for key, sub in schema["properties"].items():
            if key in value:
                errors += form_errors(value[key], sub, f"{path}.{key}")
    if kind == "array":
        for i, item in enumerate(value):
            errors += form_errors(item, schema["items"], f"{path}[{i}]")
    return errors


def judge(case, result, schemas):
    """Grobe Stichwort- und Formprüfung. Die inhaltliche Abnahme erfolgt von Hand."""
    role, checks, findings = case["rolle"], case["pruefe"], []
    data, form = None, None
    if role in JSON_ROLES:
        raw = result["text"].strip()
        try:
            data = json.loads(raw)
            form = "ok"
        except ValueError:
            match = re.search(r"\{.*\}", raw, re.S)
            try:
                data = json.loads(match.group(0))
                form = "umhuellt"
            except (ValueError, AttributeError):
                return {"form": "ungueltig", "befunde": ["kein JSON"]}
        errors = form_errors(data, schemas[role])
        if errors:
            return {"form": "formfehler", "befunde": errors}

    def field(name):
        if name == "*":
            return result["text"]
        return json.dumps(data.get(name, ""), ensure_ascii=False).strip('"')

    for key, want in checks.get("gleich", {}).items():
        if data.get(key) != want:
            findings.append(f"{key}={data.get(key)!r}, erwartet {want!r}")
    for key, allowed in checks.get("in", {}).items():
        if data.get(key) not in allowed:
            findings.append(f"{key}={data.get(key)!r} nicht in {allowed}")
    findings += [f"{key} nicht leer" for key in checks.get("leer", []) if data.get(key)]
    for name, patterns in checks.get("muss", {}).items():
        findings += [f"fehlt in {name}: {p}" for p in patterns if not re.search(p, field(name), re.I)]
    for name, patterns in checks.get("verbot", {}).items():
        for pattern in patterns:
            hit = re.search(pattern, field(name), re.I)
            if hit:
                findings.append(f"verboten in {name}: {hit.group(0)}")
    for name, items in checks.get("enthaelt", {}).items():
        have = " ".join(data.get(name, []))
        findings += [f"{name} ohne {i}" for i in items if i not in have]
    for name, items in checks.get("nicht", {}).items():
        have = " ".join(data.get(name, []))
        findings += [f"{name} mit {i}" for i in items if i in have]
    if "folge" in checks:
        picked = [x for x in data.get("auswahl", []) if x in checks["folge"]]
        if picked != checks["folge"]:
            findings.append(f"Auswahl {data.get('auswahl')}")
        unknown = [x for x in data.get("auswahl", []) if x not in case["eingabe"]["inhalte"]]
        if unknown:
            findings.append(f"unbekannte Kennung {unknown}")
    if "maxwort" in checks and len(result["text"].split()) > checks["maxwort"]:
        findings.append(f"{len(result['text'].split())} Wörter")
    if re.search(r"\b(the|you|your|and|with|what)\b", result["text"], re.I):
        findings.append("englische Wörter")
    return {"form": form, "befunde": findings}


# ---------- Lauf ----------

def request_for(case, model, mode, schema_on, think, schemas, options=None):
    role = case["rolle"]
    user = json.dumps(case["eingabe"], ensure_ascii=False, indent=1)
    if mode == "system":
        messages = [{"role": "system", "content": prompt(role)}, {"role": "user", "content": user}]
    else:  # Originalprompt bleibt wirksam, Rollenauftrag steht in der Nutzernachricht
        messages = [{"role": "user", "content": prompt(role) + "\nEingabe:\n" + user}]
    schema = schemas[role] if schema_on and role in JSON_ROLES else None
    limit = LIMIT[role] + (3000 if think else 0)
    return chat(model, messages, schema=schema, think=think, limit=limit, options=options)


def unload():
    for model in get("/api/ps").get("models", []):
        if model["name"] in (FREE, ORIGINAL):  # nur die hier geprüften Modelle
            post("/api/generate", {"model": model["name"], "keep_alive": 0}).read()
    time.sleep(4)


def run():
    schemas, cases = load("schemata.json"), load("faelle.json")
    by_id = {c["id"]: c for c in cases}
    folder = OUT / time.strftime("lauf-%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    raw = (folder / "raw.jsonl").open("w", encoding="utf-8")

    def record(**entry):
        raw.write(json.dumps(entry, ensure_ascii=False) + "\n")
        raw.flush()

    others = [m["name"] for m in get("/api/ps").get("models", []) if m["name"] not in (FREE, ORIGINAL)]
    record(typ="umgebung", ollama=get("/api/version"), fremde_modelle=others,
           gpu=cli("nvidia-smi", "--query-gpu=index,name,memory.total,memory.used,driver_version", "--format=csv,noheader"))
    unload()
    sampler = Sampler(folder / "ressourcen.jsonl")
    sampler.start()
    record(typ="leerlauf", start=time.time())
    time.sleep(30)
    record(typ="leerlauf_ende", ende=time.time())

    for rep in range(5):  # Kaltstart: Modell entladen, Dateicache des Systems bleibt warm
        unload()
        res = request_for(by_id["A-Z5"], FREE, "system", True, False, schemas)
        record(typ="kaltstart", rep=rep, **res)
        print("kalt", rep, round(res["total"], 2), flush=True)
    record(typ="geladen", ps=get("/api/ps"), smi=cli("nvidia-smi"))

    record(typ="aktiv", start=time.time())
    for variant, (model, mode, schema_on, think, reps) in VARIANTS.items():
        chosen = cases
        if variant == "frei_ohne_schema":
            chosen = [c for c in cases if c["rolle"] in JSON_ROLES]
        if variant == "frei_denken":
            chosen = [by_id[i] for i in THINK_CASES]
        for rep in range(reps):  # Wiederholung außen: kein direkter Prompt-Cache je Fall
            for case in chosen:
                res = request_for(case, model, mode, schema_on, think, schemas, {"seed": 1000 + rep})
                record(typ="fall", variante=variant, fall=case["id"], rolle=case["rolle"], rep=rep,
                       urteil=judge(case, res, schemas), **res)
            print(variant, rep, "fertig", time.strftime("%H:%M:%S"), flush=True)
        record(typ="aktiv_stand", variante=variant, t=time.time())

    # Identität: wirkt die Persona?
    for model in (ORIGINAL, FREE):
        for rep in range(3):
            res = chat(model, [{"role": "user", "content": "Wer bist du?"}], limit=200, options={"seed": 1000 + rep})
            record(typ="identitaet", modell=model, rep=rep, **res)

    # Gegenprobe der automatischen Prüfung
    patterns = load("stichworte.json")
    for rep in range(3):
        for item in load("gegentexte.json"):
            case = {"rolle": "pruefung", "eingabe": {"belegte_inhalte": item["belege"], "text": item["text"]}, "pruefe": {}}
            res = request_for(case, FREE, "system", True, False, schemas, {"seed": 1000 + rep, "temperature": 0.1})
            try:
                verdict = json.loads(res["text"])["verstoss"]
            except (ValueError, KeyError):
                verdict = None
            record(typ="gegentext", id=item["id"], rep=rep, soll=item["verstoss"], modell_urteil=verdict,
                   stichwort_urteil=any(re.search(p, item["text"], re.I) for p in patterns), **res)

    # Zusammenhängende Gesprächszüge (getrennte Kontexte, feste Eingaben)
    chains = {"gespraech": ("A-Z5", "F-botin", "F-gruppe", "R-Z6", "E-Z6"), "einfach": ("A-umsehen", "E-umsehen")}
    for rep in range(5):
        for name, ids in chains.items():
            start, first = time.perf_counter(), None
            steps = []
            for case_id in ids:
                before = time.perf_counter() - start
                res = request_for(by_id[case_id], FREE, "system", True, False, schemas, {"seed": 2000 + rep})
                if by_id[case_id]["rolle"] == "erzaehlung" and res["erster_satz"]:
                    first = before + res["erster_satz"]
                steps.append({"fall": case_id, "total": res["total"], "tok_in": res["tok_in"],
                              "tok_out": res["tok_out"], "error": res["error"]})
            record(typ="kette", name=name, rep=rep, erste_ausgabe=first, total=time.perf_counter() - start, schritte=steps)

    # Kalibrierung mit den Tokengrößen der Beispielstunde
    filler = "Am Steg liegt ein Boot, der Wind kommt von Westen und die Händler zählen ihre Säcke. "
    for name, words, out in (("laufend", 1900, 250), ("planung", 5800, 1200)):
        for rep in range(3):
            text = f"Lauf {rep} {name}. " + filler * (words // 22)
            ask = "\nSchreibe eine sehr lange, fortlaufende deutsche Beschreibung des Hafens. Höre nicht auf."
            res = chat(FREE, [{"role": "user", "content": text + ask}], limit=out)
            record(typ="kalibrierung", name=name, rep=rep, **res)
    record(typ="aktiv_ende", ende=time.time(), ps=get("/api/ps"))
    sampler.stop.set()
    sampler.join()
    unload()
    print(folder)


# ---------- Auswertung ----------

def pct(values, q):
    values = sorted(v for v in values if v is not None)
    return round(values[max(0, math.ceil(q * len(values)) - 1)], 2) if values else None


def med(values):
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def report(folder):
    folder = Path(folder)
    rows = [json.loads(x) for x in (folder / "raw.jsonl").read_text(encoding="utf-8").splitlines()]
    cases = [r for r in rows if r["typ"] == "fall"]
    print("== Varianten je Rolle: n, Ausfälle, Form, ohne Befund, ttft/satz/total Median|P95, Tokens")
    for variant in VARIANTS:
        for role in ("absicht", "figur", "regie", "erzaehlung", "planung", None):
            sel = [r for r in cases if r["variante"] == variant and (role is None or r["rolle"] == role)]
            if not sel:
                continue
            forms = {}
            for r in sel:
                forms[r["urteil"]["form"]] = forms.get(r["urteil"]["form"], 0) + 1
            clean = sum(not r["urteil"]["befunde"] and not r["error"] for r in sel)
            times = " ".join(f"{k}={med([r[k] for r in sel])}|{pct([r[k] for r in sel], .95)}"
                             for k in ("ttft", "erster_satz", "total"))
            print(variant, role or "ALLE", len(sel), sum(bool(r["error"]) for r in sel), forms, clean, times,
                  f"in={med([r['tok_in'] for r in sel])} out={med([r['tok_out'] for r in sel])}")
    print("== Befunde je Fall (Treffer ohne Befund / n)")
    for case in load("faelle.json"):
        line = [case["id"]]
        for variant in VARIANTS:
            sel = [r for r in cases if r["variante"] == variant and r["fall"] == case["id"]]
            line.append(f"{sum(not r['urteil']['befunde'] and not r['error'] for r in sel)}/{len(sel)}" if sel else "-")
        print(*line)
    cold = [r for r in rows if r["typ"] == "kaltstart"]
    print("== Kaltstart", {k: (med([r[k] for r in cold]), pct([r[k] for r in cold], .95)) for k in ("load_s", "ttft", "total")})
    for name in ("gespraech", "einfach"):
        sel = [r for r in rows if r["typ"] == "kette" and r["name"] == name]
        print("== Kette", name, {k: (med([r[k] for r in sel]), pct([r[k] for r in sel], .95)) for k in ("erste_ausgabe", "total")},
              "Tokens", med([sum(s["tok_in"] or 0 for s in r["schritte"]) for r in sel]),
              med([sum(s["tok_out"] or 0 for s in r["schritte"]) for r in sel]),
              "Ausfälle", sum(bool(s["error"]) for r in sel for s in r["schritte"]))
    cal = {}
    for name in ("laufend", "planung"):
        sel = [r for r in rows if r["typ"] == "kalibrierung" and r["name"] == name]
        cal[name] = (med([r["total"] for r in sel]), pct([r["total"] for r in sel], .95))
        print("== Kalibrierung", name, cal[name], "in", med([r["tok_in"] for r in sel]), "out", med([r["tok_out"] for r in sel]),
              "prompt_tok/s", med([r["tok_in"] / r["prompt_s"] for r in sel if r["prompt_s"]]),
              "gen_tok/s", med([r["tok_out"] / r["eval_s"] for r in sel if r["eval_s"]]))
    print("== Gegentexte: soll / Modellurteile / Stichwort")
    texts = [r for r in rows if r["typ"] == "gegentext"]
    for item in load("gegentexte.json"):
        sel = [r for r in texts if r["id"] == item["id"]]
        print(item["id"], item["verstoss"], [r["modell_urteil"] for r in sel], sel[0]["stichwort_urteil"])
    for key in ("modell_urteil", "stichwort_urteil"):
        bad = [r for r in texts if r["soll"]]
        good = [r for r in texts if not r["soll"]]
        print(key, "erkannt", sum(r[key] is True for r in bad), "/", len(bad),
              "Fehlalarm", sum(r[key] is True for r in good), "/", len(good))
    print("== Identität")
    for r in rows:
        if r["typ"] == "identitaet":
            print(r["modell"], "|", r["text"].replace("\n", " ")[:200])
    samples = [json.loads(x) for x in (folder / "ressourcen.jsonl").read_text(encoding="utf-8").splitlines()]
    idle_end = next(r["ende"] for r in rows if r["typ"] == "leerlauf_ende")
    idle = [s for s in samples if s["t"] <= idle_end]
    start = next(r["start"] for r in rows if r["typ"] == "aktiv")
    end = next(r["ende"] for r in rows if r["typ"] == "aktiv_ende")
    active = [s for s in samples if start <= s["t"] <= end]
    for label, sel in (("Leerlauf", idle), ("Aktiv", active)):
        print("==", label, "n", len(sel),
              "VRAM max MiB", [max(s["gpu"][i][0] for s in sel) for i in range(2)],
              "Summe max", max(sum(g[0] for g in s["gpu"]) for s in sel),
              "Leistung Mittel W", [round(statistics.mean(s["gpu"][i][1] for s in sel), 1) for i in range(2)],
              "RAM max GiB", round(max(s["ram_gib"] for s in sel), 2),
              "Ollama-RAM max GiB", round(max(s["ollama_ram_gib"] for s in sel), 2))
    print("Aktivdauer s", round(end - start))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command = sys.argv[1]
    {"setup": setup, "run": run, "report": lambda: report(sys.argv[2])}[command]()
