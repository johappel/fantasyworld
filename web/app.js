"use strict";
// Schlanke Oberfläche ohne Build-Schritt. Alle Texte kommen per textContent in die Seite (kein innerHTML).
const $ = (id) => document.getElementById(id);
let zustand = null;
let timer = null;
let beschaeftigt = false;

async function api(pfad, methode = "GET", body) {
  const r = await fetch(pfad, {
    method: methode,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const daten = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(daten.detail || `Fehler ${r.status}`);
  return daten;
}

function el(tag, text, klasse) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (klasse) e.className = klasse;
  return e;
}

function meldung(text) {
  const m = $("meldung");
  m.hidden = !text;
  m.textContent = text || "";
}

async function aktion(f) {
  if (beschaeftigt) return;
  beschaeftigt = true;
  document.querySelectorAll("button").forEach((b) => (b.disabled = true));
  meldung("");
  try { await f(); } catch (e) { meldung(e.message); }
  beschaeftigt = false;
  document.querySelectorAll("button").forEach((b) => (b.disabled = false));
}

function zeige(z) {
  zustand = z;
  clearInterval(timer);
  $("weltuhr").textContent = z.weltuhr.text;
  $("erzaehler").textContent = "Erzähler: " + z.erzaehler;
  const k = $("kanon-status");
  k.textContent = z.kanon_ok ? "Kanon: geprüft" : "Kanon: Verstoß!";
  k.className = "badge " + (z.kanon_ok ? "ok" : "fehler");

  const rb = $("rueckblick");
  rb.hidden = !z.rueckblick;
  if (z.rueckblick) {
    let t = z.rueckblick.text;
    if (z.rueckblick.gekuerzt) t += ` (Vergangen sind ${z.rueckblick.tage} Tage.)`;
    if (z.rueckblick.stopp_karte) t += " Etwas lässt sich nicht überspringen.";
    rb.querySelector("p").textContent = t;
  }

  const ag = $("ausgang");
  ag.hidden = !(z.ausgang && (z.ausgang.text || z.ausgang.hinweis));
  if (!ag.hidden) {
    const ps = ag.querySelectorAll("p");
    ps[0].textContent = z.ausgang.text;
    ps[1].textContent = z.ausgang.hinweis || "";
  }

  const sz = $("szene");
  sz.hidden = !z.szene;
  if (z.szene) zeigeSzene(z.szene);

  $("ruhe").hidden = !(z.phase === "ruhe" && !z.szene);
  $("pause").hidden = z.phase !== "pause";
  $("tage-max").textContent = ` (höchstens ${z.weltuhr.max_simulation_tage} werden simuliert)`;

  if (z.book) {
    rb.hidden = ag.hidden = $("szene-text").hidden = $("szene-titel").hidden = true;
    $("ziehen").textContent = z.book.entries.length ? "Weitererzählen" : "Den Nassen Hund betreten";
    $("ruhe-text").textContent = z.book.entries.length ? "Wie geht es weiter?" : "Ein Abend in Kolmsfurt";
    const pages = $("pages");
    const entries = z.book.entries;
    $("book").hidden = !entries.length;
    if (pages.childElementCount > entries.length || ((z.version === 3 || z.prompt === "v3") && entries.length === 2)) pages.replaceChildren();
    for (const entry of entries.slice(pages.childElementCount)) {
      const row = el(entry.kind === "heading" ? "h2" : "p", entry.text, entry.kind);
      if (entry.source === "kanon-fallback") row.append(el("small", " · Ersatztext"));
      pages.append(row);
      if (entry.kind === "prose" || entry.kind === "recap") pages.scrollTop = row.offsetTop;
    }
  }
  if (z.version === 3 || z.prompt === "v3") {
    document.querySelector("h1 small").textContent = "Prototyp III";
    document.querySelector(".book-tools strong").textContent = z.place;
    $("ruhe").hidden = true;
    $("action").hidden = z.phase === "pause";
    $("present").textContent = "Anwesend · " + z.cast.join(", ");
    $("tage").max = z.weltuhr.max_simulation_tage;
    $("tage-max").textContent = " (bis zu " + z.weltuhr.max_simulation_tage + " Tage)";
    $("pause").querySelector("p").textContent = "Während du wartest, verfolgen die anderen ihre Pläne.";
    $("hints").replaceChildren(...z.hints.map(text => {
      const button = el("button", text, "leise");
      button.type = "button";
      button.onclick = () => {
        $("intent").value = text;
        $("intent").focus();
      };
      return button;
    }));
  } else if (z.book && z.rueckblick?.stopp_karte) {
    $("ruhe-text").textContent = z.rueckblick.text;
  }
  zeigeSeitenleiste(z);
}

$("rest").onclick = () => $("pause-oeffnen").click();
$("action").onsubmit = event => {
  event.preventDefault();
  const field = $("intent");
  const text = field.value.trim();
  if (!text) return;
  aktion(async () => {
    field.readOnly = true;
    try {
      zeige(await api("/api/handlung", "POST", { text }));
      field.value = "";
    } finally {
      field.readOnly = false;
      field.focus();
    }
  });
};

$("latest").addEventListener("click", () => {
  $("pages").scrollTop = $("pages").scrollHeight;
});

function zeigeSzene(s) {
  $("szene-titel").textContent = s.titel;
  const text = $("szene-text");
  text.replaceChildren(...s.text.split(/\n{2,}/).map((p) => el("p", p)));
  $("szene-quelle").textContent = s.quelle === "kanon-fallback"
    ? "Der Erzähltext wurde vom Kanon ersetzt (siehe „Vom Kanon verworfen“)."
    : "";
  const box = $("optionen");
  box.replaceChildren();
  for (const o of s.optionen) {
    const b = el("button", o.label);
    b.type = "button";
    if (o.haltung) b.append(el("span", o.haltung, "haltung"));
    b.addEventListener("click", () => waehle(o.id));
    box.append(b);
  }
  const cd = $("countdown");
  cd.hidden = true;
  if (s.dauer_bis_auto_sek && !s.unumkehrbar) {
    let rest = s.dauer_bis_auto_sek;
    cd.hidden = false;
    const tick = () => {
      cd.textContent = `Wählst du nicht, wählt die Welt in ${rest} s für dich (nie bei Unumkehrbarem).`;
      if (rest-- <= 0) { clearInterval(timer); aktion(() => waehleAuto()); }
    };
    tick();
    timer = setInterval(tick, 1000);
  }
}

function waehle(id) {
  return aktion(async () => { const r = await api("/api/wahl", "POST", { option_id: id }); zeige(r.zustand); await ladeVerworfen(); });
}
async function waehleAuto() { const r = await api("/api/wahl", "POST", { auto: true }); zeige(r.zustand); }

function zeigeSeitenleiste(z) {
  const bz = $("beziehungen");
  bz.replaceChildren(...z.beziehungen.map((b) => {
    const li = el("li");
    li.append(el("strong", b.name));
    if (b.anwesend && (z.szene || z.cast)) li.append(el("span", "hier", "dabei"));
    li.append(document.createTextNode(` · ${b.art} · `));
    const v = Math.round(b.vertrauen);
    const bar = el("span", v === 0 ? "0" : (v > 0 ? "+" : "−") + "●".repeat(Math.abs(v)), "vertrauen " + (v > 0 ? "pos" : v < 0 ? "neg" : ""));
    bar.title = `Vertrauen ${b.vertrauen}`;
    li.append(bar, document.createTextNode(` · Schicht: ${b.schicht}`));
    for (const e of b.erinnerungen.slice(-2)) li.append(el("span", "„" + e + "“", "erinnerung"));
    return li;
  }));
  const ch = $("chronik");
  ch.replaceChildren(...z.chronik.slice().reverse().map((c) => {
    const li = el("li");
    li.append(el("span", c.zeit + " · " + c.ort, "zeit"), el("strong", c.titel));
    if (c.wahl) li.append(el("span", (z.cast ? "" : "Haltung: ") + c.wahl, "wirkung"));
    for (const w of c.wirkung) li.append(el("span", w, "wirkung"));
    return li;
  }));
}

async function ladeVerworfen() {
  const z = zustand;
  const liste = [];
  for (const q of [z.szene, z.ausgang]) {
    for (const v of (q && q.verworfen) || []) liste.push(v.grund + (v.vorschlag ? ` (${v.vorschlag.op})` : ""));
  }
  if (z.rueckblick) for (const v of z.rueckblick.verworfen || []) liste.push(v.grund);
  $("pruefung").hidden = liste.length === 0;
  $("verworfen").replaceChildren(...liste.map((t) => el("li", t)));
}

$("ziehen").addEventListener("click", () => aktion(async () => {
  const z = await api("/api/szene", "POST");
  zeige(z);
  await ladeVerworfen();
  if (z.welt_ruht) {
    meldung("Die Welt ruht: Gerade ist keine Karte fällig. Lass über „Pause“ Zeit vergehen.");
  }
}));
$("pause-oeffnen").addEventListener("click", () => aktion(async () => zeige(await api("/api/pause", "POST"))));
$("pause-zu").addEventListener("click", () => aktion(async () => { zeige(await api("/api/rueckkehr", "POST", { tage: 0 })); }));
$("rueckkehr").addEventListener("click", () => aktion(async () => {
  const tage = Math.max(0, parseInt($("tage").value, 10) || 0);
  zeige(await api("/api/rueckkehr", "POST", { tage }));
  await ladeVerworfen();
}));
$("neu").addEventListener("click", () => {
  if (!confirm("Neu beginnen? Der gespeicherte Spielstand geht verloren.")) return;
  aktion(async () => zeige(await api("/api/neu", "POST")));
});

aktion(async () => { zeige(await api("/api/zustand")); await ladeVerworfen(); });
