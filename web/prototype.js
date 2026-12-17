"use strict";

const app = document.querySelector("#app");
const statuses = {open: "Offen lassen", expand: "Vom Autor ergänzbar", fixed: "Festgelegt"};
const profiles = {youth: "Jugendliche", adult: "Erwachsene"};
let work;
let variants = [];
let draft;
let checked;
let routeVersion = 0;

const escapeText = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[char]);

class RequestError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, data, headers = {}, method = data ? "POST" : "GET") {
  const options = {method, cache: "no-store", headers: {...headers}};
  if (data) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(data);
  }
  const response = await fetch("/api/" + path, options);
  if (response.status === 204) return;
  const result = await response.json();
  if (!response.ok) {
    throw new RequestError(
      typeof result?.detail === "string" ? result.detail : "Die Anfrage ist fehlgeschlagen.",
      response.status
    );
  }
  return result;
}

function display(content) {
  app.innerHTML = content;
  document.title = (app.querySelector("h1")?.textContent || "Bücherregal") + " · Geschichtenwelt";
  app.focus({preventScroll: true});
  window.scrollTo(0, 0);
}

function heading(title, badge = "Lokaler Prototyp") {
  return `<div class="page-head"><h1>${escapeText(title)}</h1><span class="badge">${escapeText(badge)}</span></div>`;
}

function back(page = "shelf", label = "Zum Bücherregal") {
  return `<button class="back" data-page="${page}">← ${label}</button>`;
}

function paragraphs(text) {
  return text.split(/\n+/).filter(Boolean).map(line => `<p>${escapeText(line)}</p>`).join("");
}

function shelf() {
  const stories = variants.map(({id, title, character}, index) => `
    <button class="card" data-page="story/${encodeURIComponent(id)}">
      <span class="eyebrow">Geschichte ${index + 1}</span>
      <strong>${escapeText(character.name)}</strong>
      <span>${escapeText(title)}</span>
      <span class="link">Geschichte öffnen →</span>
    </button>`).reverse().join("");
  display(heading("Mein Bücherregal") + `
    <article class="hero">
      <div class="hero-copy">
        <div class="eyebrow">Gegenwartsfantasy</div>
        <h2>${escapeText(work.title)}</h2>
        <p class="meta">${escapeText(work.setting)}</p>
        <p class="teaser">Vor der Buchhandlung steht ein Junge mit einem Stadtplan. Er möchte wissen, warum die Straße fehlt, in der ihr beide steht.</p>
        <button class="primary" data-page="preview">Werk ansehen →</button>
      </div>
      <div class="hero-art" aria-hidden="true"></div>
    </article>
    <section class="shelf">
      <div class="section-head"><h2>Meine Geschichten</h2><span class="count">${variants.length}</span></div>
      ${stories ? `<div class="grid">${stories}</div>` : `
        <div class="empty">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor"
               stroke-width="1.5" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 5h6v22H3zM12 9h5v18h-5zM19 7l5-1 5 20-5 1zM3 11h6M3 22h6M12 13h5M12 23h5"/>
          </svg>
          <p>Hier findest du deine Geschichten, sobald du eine Figur gewählt und die Geschichte begonnen hast.</p>
        </div>`}
    </section>`);
}

function preview() {
  display(back() + heading(work.title, "Werkvorschau") + `
    <article class="panel reading">
      <div class="eyebrow">Gegenwartsfantasy · ${escapeText(work.setting)}</div>
      ${paragraphs(work.preview)}
      <p>Übernimm eine Figur aus der Geschichte oder bringe eine eigene mit. Jeder Start eröffnet eine eigene Variante.</p>
      <div class="actions"><button class="primary" data-page="roles">Figur wählen →</button></div>
    </article>`);
}

function roles() {
  display(back("preview", "Zur Werkvorschau") + heading("Wer bist du?", "Figurenwahl") + `
    <div class="grid">
      ${work.characters.map(person => `
        <button class="card" data-role="${escapeText(person.id)}">
          <span class="initial">${escapeText(person.name[0])}</span>
          <strong>${escapeText(person.name)}</strong>
          <span>${person.age} Jahre · ${escapeText(person.occupation)}</span>
          <span class="link">Figur übernehmen →</span>
        </button>`).join("")}
      <button class="card" data-role="custom">
        <span class="initial">+</span><strong>Eigene Figur</strong>
        <span>Du kommst neu hinzu. Jona und Hannah bleiben Teil der Geschichte.</span>
        <span class="link">Figur erstellen →</span>
      </button>
    </div>`);
}

function choose(role) {
  if (draft?.role === role) {
    location.hash = "sheet";
    return;
  }
  const person = work.characters.find(item => item.id === role);
  draft = {
    request_id: crypto.randomUUID(), role, name: person?.name ?? "", age: person?.age ?? "",
    occupation: person?.occupation ?? "", status: "open", profile: "youth", romance: false
  };
  checked = null;
  location.hash = "sheet";
}

function select(name, label, options) {
  return `<label>${label}<select name="${name}">${Object.entries(options).map(([key, text]) =>
    `<option value="${key}" ${String(draft[name]) === key ? "selected" : ""}>${text}</option>`
  ).join("")}</select></label>`;
}

function field(name, label, length = 1000, required = false) {
  const fixed = required && draft.role !== "custom";
  return `<label>${label}${required && !fixed ? " *" : ""}<input name="${name}"
    ${name === "age" ? 'type="number" min="1" max="120"' : `maxlength="${length}"`}
    ${required ? "required" : ""} ${fixed ? "readonly" : ""} value="${escapeText(draft[name])}"></label>`;
}

function sheet() {
  const person = work.characters.find(item => item.id === draft.role);
  display(back("roles", "Zur Figurenwahl") + heading("Charakterbogen", work.title) + `
    <form class="panel" autocomplete="off">
      <h2>Deine Figur</h2>
      <p>Verwende erfundene Angaben. Charakterbogen, Prolog und Spielzüge werden auf dem lokalen Server gespeichert. Alle Browser mit Zugriff auf diesen Server teilen sich das Regal.</p>
      <p>Erzählt wird mit einem externen Modell: Deine Eingaben, der jüngste Verlauf und deine Angaben aus diesem Bogen werden dafür an OpenRouter gesendet.</p>
      ${person ? `<p>Das Werk legt Name, Alter und Beruf bereits fest.</p>
        <ul>${person.facts.map(text => `<li>${escapeText(text)}</li>`).join("")}</ul>` :
        "<p>Erfinde eine Person für diese Geschichte. Felder mit * sind erforderlich.</p>"}
      <div class="fields">
        ${field("name", "Name", 80, true)}
        ${field("age", "Alter", null, true)}
        ${field("occupation", "Beruf oder Ausbildung", 120, true)}
        ${field("address", "Gewünschte Anrede", 80)}
        ${field("traits", "Eigenschaften")}
        ${field("skills", "Fähigkeiten und ihre Herkunft")}
        ${field("relationships", "Bestehende Beziehungen")}
        ${select("status", "Eigene Vorgeschichte", statuses)}
        <label class="wide">Ergänzende Vorgeschichte<textarea name="background" maxlength="1000" rows="3">${escapeText(draft.background)}</textarea></label>
      </div>
      <h2>Deine Erzählwünsche</h2>
      <p>Diese Angaben gehören zu deinem Leseprofil und sind unabhängig vom Alter der Figur.</p>
      <div class="fields">
        ${select("profile", "Erzählprofil", profiles)}
        ${select("romance", "Romantik", {false: "Ohne Romantik", true: "Darf sich entwickeln"})}
        ${field("limits", "Inhaltliche Grenzen")}
      </div>
      <div role="alert"></div>
      <div class="actions"><button class="primary" type="submit">Angaben prüfen →</button></div>
    </form>`);
  const form = app.querySelector("form");
  const updateHistory = () => {
    const input = form.elements.background;
    input.disabled = form.elements.status.value === "open";
    input.required = form.elements.status.value === "fixed";
    input.closest("label").hidden = input.disabled;
  };
  form.elements.status.onchange = updateHistory;
  updateHistory();
  form.oninput = () => {
    checked = null;
    draft = readDraft(form);
    draft.request_id = crypto.randomUUID();
  };
  form.onsubmit = validate;
}

function showError(message) {
  const box = app.querySelector('[role="alert"]');
  box.className = "error";
  box.textContent = message;
  box.scrollIntoView({block: "nearest"});
}

async function submit(button, operation) {
  const version = routeVersion;
  button.disabled = true;
  try {
    await operation(() => version === routeVersion);
  } catch (error) {
    if (version === routeVersion) {
      showError(error instanceof TypeError ? "Der lokale Server antwortet nicht. Bitte versuche es erneut." : error.message);
    }
  } finally {
    button.disabled = false;
  }
}

function readDraft(form) {
  const values = Object.fromEntries(new FormData(form));
  return {...draft, ...values, romance: values.romance === "true",
    background: values.status === "open" ? "" : values.background || ""};
}

function validate(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const candidate = readDraft(form);
  for (const [key, value] of Object.entries(candidate)) {
    if (typeof value === "string") candidate[key] = value.trim();
  }
  candidate.age = Number(candidate.age);
  draft = candidate;
  submit(form.querySelector("button"), async current => {
    const result = await request("check", candidate);
    if (!current() || candidate !== draft) return;
    if (!result.valid) return showError(result.errors.join(" "));
    checked = result;
    location.hash = "review";
  });
}

function facts(person) {
  const entries = [
    ["Figur", person.name + " · " + person.age + " Jahre"],
    ["Beruf oder Ausbildung", person.occupation],
    ["Quelle", person.role === "custom" ? "Eigene Figur" : "Übernahme aus dem Werk"],
    ["Anrede", person.address], ["Eigenschaften", person.traits],
    ["Fähigkeiten", person.skills], ["Beziehungen", person.relationships],
    ["Eigene Vorgeschichte", [statuses[person.status], person.background].filter(Boolean).join(" · ")],
    ["Erzählprofil", profiles[person.profile]],
    ["Romantik", person.romance ? "Darf sich entwickeln" : "Ohne Romantik"],
    ["Inhaltliche Grenzen", person.limits]
  ];
  return `<dl class="facts">${entries.filter(([, value]) => value).map(([label, value]) =>
    `<div><dt>${label}</dt><dd>${escapeText(value)}</dd></div>`).join("")}</dl>`;
}

function review() {
  display(back("sheet", "Zum Charakterbogen") + heading("Dein Spielstart", "Angaben geprüft") + `
    <section class="panel">
      <h2>${escapeText(work.title)}</h2>
      ${facts(draft)}
      <div class="notice">${checked.notes.map(paragraphs).join("")}</div>
      <div role="alert"></div>
      <div class="actions">
        <button class="secondary" data-page="sheet">Angaben ändern</button>
        <button class="primary" id="start">Geschichte beginnen →</button>
      </div>
    </section>`);
  document.querySelector("#start").onclick = event => submit(event.currentTarget, async current => {
    const result = await request("start", draft);
    if (!current()) return;
    draft = checked = null;
    location.hash = "story/" + encodeURIComponent(result.id);
  });
}

function story({title, character, opening}, play, path) {
  const version = routeVersion;
  const labels = {
    bereit: "Bereit zum Spielen",
    bestaetigt: "Zug gespeichert",
    klaerung: "Rückfrage",
    kontakt_bestaetigen: "Bestätigung erforderlich",
    absprache_bestaetigen: "Absprache zur Bestätigung",
    schutz: "Zug angehalten"
  };
  const confirmations = [
    {token: "contact_token", field: "confirm_contact", label: "Bekanntschaft bestätigen"},
    {token: "agreement_token", field: "confirm_agreement", label: "Absprache bestätigen"},
    {token: "time_token", field: "confirm_time", label: "Zeit verstreichen lassen"}
  ];
  let state = play;
  let pending;
  let busy = false;
  let action;
  display(back() + heading(title, "Lokales Spiel") + `
    <div class="play-layout">
      <article class="panel play-reading" aria-labelledby="chronicle-title">
        <div class="play-reading-head">
          <h2 id="chronicle-title">Deine Geschichte</h2>
          <button type="button" class="play-jump">Zum Eingabefeld ↓</button>
        </div>
        <section class="play-prose" aria-label="Prolog">
          <h3>Prolog</h3>
          ${paragraphs(opening)}
        </section>
        <ol class="play-chronicle" id="play-chronicle" aria-label="Gespeicherte Spielzüge"></ol>
        <div class="play-response" id="play-response" tabindex="-1" hidden></div>
        <form class="play-form" autocomplete="off">
          <label for="play-text">Was tust oder sagst du?</label>
          <p class="meta" id="play-help"></p>
          <textarea id="play-text" name="text" rows="4" maxlength="2000"
                    aria-describedby="play-help" required></textarea>
          <div class="actions">
            <button type="submit" class="primary">Zug senden</button>
            <button type="button" class="secondary" id="play-confirm" hidden></button>
          </div>
          <p class="meta" id="play-progress" role="status"></p>
          <p class="error" id="play-error" role="alert" hidden></p>
        </form>
      </article>
      <aside class="panel play-context" aria-labelledby="play-context-title">
        <h2 id="play-context-title">Dein Spielstand</h2>
        <p class="play-character">${escapeText(character.name)}</p>
        <dl class="play-position" id="play-position"></dl>
        <details><summary>Charakterbogen ansehen</summary>${facts(character)}</details>
        <details>
          <summary>Über diese Spielprobe</summary>
          <p>Der Server verarbeitet deine Züge mit einem lokalen Modell in Ollama. Alle Personen mit Zugang zu diesem Server teilen das Bücherregal. Verwende erfundene Angaben.</p>
          <p>Die Spielprobe deckt einen begrenzten Abschnitt ab. Die Spielzeit vergeht durch bestätigte Züge.</p>
        </details>
      </aside>
    </div>`);
  const form = app.querySelector(".play-form");
  const input = form.elements.text;
  const send = form.querySelector('[type="submit"]');
  const confirm = form.querySelector("#play-confirm");
  const help = form.querySelector("#play-help");
  const progress = form.querySelector("#play-progress");
  const errorNote = form.querySelector("#play-error");
  const response = app.querySelector("#play-response");
  const chronicle = app.querySelector("#play-chronicle");
  const position = app.querySelector("#play-position");
  app.querySelector(".play-jump").onclick = () => input.focus();

  function renderPlay() {
    chronicle.innerHTML = state.chronicle.map(entry => `
      <li class="play-turn" tabindex="-1">
        <div class="play-turn-head"><span>Dein Zug</span><span>${escapeText(entry.time_label)}</span></div>
        <p class="play-input">${escapeText(entry.input)}</p>
        <div class="play-prose" aria-label="Erzählung">${paragraphs(entry.text)}</div>
      </li>`).join("");
    const showResponse = !["bereit", "bestaetigt"].includes(state.status);
    action = state.pending_input ? confirmations.find(item => state[item.token]) : undefined;
    response.hidden = !showResponse;
    response.innerHTML = showResponse
      ? `<h3>${labels[state.status]}</h3>${paragraphs(state.text)}${action
        ? `<p class="play-input"><strong>Dein Zug</strong><br>${escapeText(state.pending_input)}</p>` : ""}` : "";
    const figures = state.visible_figures.map(figure => figure.name).join(", ");
    const contacts = state.available_contacts.map(contact => contact.name).join(", ");
    const fields = [
      ["Status", labels[state.status]],
      ["Spielzeit", state.time_label],
      ["Szene", state.scene],
      ["Figuren vor Ort", figures],
      ["Telefonkontakte", contacts]
    ];
    position.innerHTML = fields.filter(([, value]) => value).map(([label, value]) =>
      `<div><dt>${label}</dt><dd>${escapeText(value)}</dd></div>`).join("");
    help.textContent = state.status === "klaerung"
      ? "Beantworte die Rückfrage im nächsten Zug. Formuliere den ganzen Zug mit der Ergänzung."
      : "Beschreibe frei, was deine Figur versucht, sagt oder beobachtet. Bis zu 2.000 Zeichen.";
    confirm.hidden = !action;
    confirm.textContent = action?.label || "";
  }

  function updateControls() {
    input.readOnly = busy || Boolean(pending);
    send.disabled = busy;
    send.formNoValidate = Boolean(pending);
    send.textContent = busy ? "Zug wird geprüft …" : pending ? "Erneut versuchen" : "Zug senden";
    confirm.disabled = busy || Boolean(pending);
  }

  async function sendTurn(confirmation) {
    if (busy) return;
    if (!pending) {
      if (confirmation && !action) return;
      const text = confirmation ? state.pending_input : input.value.trim();
      if (!text) {
        input.setCustomValidity("Bitte gib einen Zug ein.");
        input.reportValidity();
        return;
      }
      pending = {text, expected_head: state.head, request_id: crypto.randomUUID()};
      if (confirmation) pending[action.field] = state[action.token];
    }
    busy = true;
    updateControls();
    errorNote.hidden = true;
    progress.textContent = "Der Zug wird geprüft. Das lokale Modell kann beim ersten Start etwas länger brauchen.";
    try {
      const next = await request(path, pending);
      if (version !== routeVersion) return;
      input.value = next.status === "klaerung" ? next.pending_input || pending.text : "";
      pending = undefined;
      state = next;
      progress.textContent = labels[state.status] || "";
      renderPlay();
      const target = response.hidden ? chronicle.lastElementChild : response;
      (target || input).focus();
    } catch (error) {
      if (version !== routeVersion) return;
      if (error.status === 409) {
        try {
          const current = await request(path);
          if (version !== routeVersion) return;
          input.value = pending.text;
          pending = undefined;
          state = current;
          renderPlay();
          errorNote.textContent = "Der Spielstand hat sich geändert. Lies den aktuellen Verlauf und entscheide dann über deinen nächsten Zug.";
          (response.hidden ? chronicle.lastElementChild || input : response).focus();
        } catch {
          errorNote.textContent = "Der aktuelle Spielstand konnte nicht geladen werden. Versuche es erneut.";
        }
      } else if (error instanceof RequestError && (error.status < 500 ||
          (error.status === 503 && error.message.startsWith("Das lokale Modell")))) {
        pending = undefined;
        errorNote.textContent = error.message;
      } else {
        errorNote.textContent = "Der Server hat den Zug noch nicht bestätigt. Mit „Erneut versuchen“ prüfst du denselben Zug.";
      }
      progress.textContent = "";
      errorNote.hidden = false;
    } finally {
      busy = false;
      updateControls();
    }
  }

  form.onsubmit = event => {
    event.preventDefault();
    sendTurn(false);
  };
  input.oninput = () => {
    input.setCustomValidity(input.value && !input.value.trim() ? "Bitte gib einen Zug ein." : "");
  };
  confirm.onclick = () => sendTurn(true);
  renderPlay();
  if (state.status === "klaerung") input.value = state.pending_input || "";
  const latest = response.hidden ? chronicle.lastElementChild : response;
  latest?.focus();
}

// Erzählmodus: Vorschläge, „Erzähl weiter“ und freie Eingabe, ohne Rückfragen.
function narrated({title, character, opening}, play, path) {
  const version = routeVersion;
  let state = play;
  let failed; // zuletzt nicht bestätigter Zug, für „Erneut versuchen“
  let busy = false;
  display(back() + heading(title, "Erzählte Geschichte") + `
    <div class="play-layout">
      <article class="panel play-reading" aria-labelledby="chronicle-title">
        <div class="play-reading-head">
          <h2 id="chronicle-title">Deine Geschichte</h2>
          <button type="button" class="play-jump">Zu den Möglichkeiten ↓</button>
        </div>
        <section class="play-prose" aria-label="Prolog">
          <h3>Prolog</h3>
          ${paragraphs(opening)}
        </section>
        <ol class="play-chronicle" aria-label="Gespeicherte Spielzüge"></ol>
        <p class="notice play-end" hidden>Die erste Episode ist abgeschlossen. Dein Verlauf bleibt im Bücherregal.</p>
        <div class="play-form">
          <p class="notice play-key" hidden></p>
          <div class="play-choices" role="group" aria-label="Vorschläge"></div>
          <button type="button" class="primary play-proceed">Erzähl weiter</button>
          <form autocomplete="off">
            <label for="play-text">Oder schreib selbst, was du tust oder sagst</label>
            <textarea id="play-text" name="text" rows="3" maxlength="2000" required></textarea>
            <div class="actions"><button type="submit" class="secondary">Zug senden</button></div>
          </form>
          <p class="meta play-progress" role="status"></p>
          <div class="play-failure" hidden>
            <p class="error" role="alert"></p>
            <button type="button" class="secondary play-retry">Erneut versuchen</button>
          </div>
        </div>
      </article>
      <aside class="panel play-context" aria-labelledby="play-context-title">
        <h2 id="play-context-title">Dein Spielstand</h2>
        <p class="play-character">${escapeText(character.name)}</p>
        <dl class="play-position"></dl>
        <details><summary>Charakterbogen ansehen</summary>${facts(character)}</details>
        <details>
          <summary>Über das Erzählen</summary>
          <p>Ein externes Modell erzählt. Deine Eingaben, der jüngste Verlauf und deine Angaben aus dem Charakterbogen werden an OpenRouter gesendet. Verwende erfundene Angaben.</p>
        </details>
      </aside>
    </div>`);
  const find = selector => app.querySelector(selector);
  const panel = find(".play-form");
  const form = panel.querySelector("form");
  const input = form.elements.text;
  const choices = find(".play-choices");
  const progress = find(".play-progress");
  const failure = find(".play-failure");
  const chronicle = find(".play-chronicle");
  find(".play-jump").onclick = () => {
    panel.scrollIntoView({block: "start"});
    (choices.querySelector("button") || find(".play-proceed")).focus({preventScroll: true});
  };

  function render() {
    chronicle.innerHTML = state.chronicle.map(entry => `
      <li class="play-turn" tabindex="-1">
        <div class="play-turn-head"><span>${entry.input ? "Dein Zug" : "Weiter erzählt"}</span><span>${escapeText(entry.time_label)}</span></div>
        ${entry.input ? `<p class="play-input">${escapeText(entry.input)}</p>` : ""}
        <div class="play-prose" aria-label="Erzählung">${paragraphs(entry.text)}</div>
      </li>`).join("");
    choices.innerHTML = state.suggestions.map(text =>
      `<button type="button" class="play-choice">${escapeText(text)}</button>`).join("");
    const ended = state.status === "ende";
    panel.hidden = ended;
    find(".play-end").hidden = !ended;
    find(".play-jump").hidden = ended;
    find(".play-key").hidden = !state.notice;
    find(".play-key").textContent = state.notice || "";
    find(".play-position").innerHTML = [
      ["Spielzeit", state.time_label],
      ["Szene", state.scene],
      ["Figuren vor Ort", state.visible_figures.map(figure => figure.name).join(", ")],
      ["Telefonkontakte", state.available_contacts.map(contact => contact.name).join(", ")]
    ].filter(([, value]) => value).map(([label, value]) =>
      `<div><dt>${label}</dt><dd>${escapeText(value)}</dd></div>`).join("");
  }

  function setBusy(value, message = "") {
    busy = value;
    input.readOnly = value;
    panel.querySelectorAll("button").forEach(button => { button.disabled = value; });
    panel.setAttribute("aria-busy", String(value));
    progress.textContent = message;
  }

  function fail(error) {
    failure.querySelector(".error").textContent = error instanceof RequestError ? error.message
      : "Der lokale Server antwortet nicht. Deine Eingabe bleibt erhalten.";
    failure.hidden = false;
  }

  async function send(move) {
    if (busy) return;
    failed = undefined;
    failure.hidden = true;
    setBusy(true, "Es wird erzählt … Das dauert einige Sekunden.");
    try {
      const next = await request(path, move);
      if (version !== routeVersion) return;
      // Eine noch nicht gesendete eigene Eingabe bleibt stehen, wenn ein Knopf gewählt wurde.
      if (move.text && input.value.trim() === move.text) input.value = "";
      state = next;
      render();
      setBusy(false);
      chronicle.lastElementChild?.focus();
    } catch (error) {
      if (version !== routeVersion) return;
      setBusy(false);
      if (error.status === 409) {
        try {
          const current = await request(path.replace(/story$/, "play"));
          if (version !== routeVersion) return;
          state = current;
          render();
        } catch { /* Die Meldung unten erklärt den Fehler. */ }
      } else {
        failed = move;
      }
      fail(error);
      failure.querySelector(".play-retry").hidden = !failed;
    }
  }

  const turn = fields => ({request_id: crypto.randomUUID(), expected_head: state.head, ...fields});
  choices.onclick = event => {
    const button = event.target.closest("button");
    if (button) send(turn({text: button.textContent}));
  };
  find(".play-proceed").onclick = () => send(turn({proceed: true}));
  find(".play-retry").onclick = () => failed ? send(failed) : suggest();
  form.onsubmit = event => {
    event.preventDefault();
    const text = input.value.trim();
    if (text) return send(turn({text}));
    input.setCustomValidity("Bitte gib einen Zug ein.");
    input.reportValidity();
  };
  input.oninput = () => input.setCustomValidity("");

  // Vorschläge zur Eröffnung werden nachgeladen. Spielen geht auch ohne sie.
  async function suggest() {
    failure.hidden = true;
    progress.textContent = "Vorschläge werden erzählt …";
    try {
      const next = await request(path + "/suggestions", null, {}, "POST");
      if (version !== routeVersion || busy || state.head) return;
      state = next;
      render();
      progress.textContent = "";
    } catch (error) {
      if (version !== routeVersion || busy || state.head) return;
      progress.textContent = "";
      fail(error);
      failure.querySelector(".play-retry").hidden = false;
    }
  }

  render();
  chronicle.lastElementChild?.focus();
  if (!state.head && !state.suggestions.length && !state.notice) suggest();
}

function archivedStory({title, character, opening}, message) {
  display(back() + heading(title, "Gespeicherter Prolog") + `
    <article class="panel reading">
      <div class="eyebrow">${escapeText(character.name)}</div>
      ${paragraphs(opening)}
      <details><summary>Charakterbogen ansehen</summary>${facts(character)}</details>
      <p class="notice">${escapeText(message)}</p>
    </article>`);
}

function access(page) {
  display(back() + heading(page === "author" ? "Autorenansicht" : "Developeransicht", "Geschützt") + `
    <form class="panel" autocomplete="off">
      <h2>Lokaler Zugang</h2>
      <p>Diese Ansicht kann Geheimnisse der Geschichte verraten. Gib den Code ein, der beim Serverstart über FANTASY_PREVIEW_CODE festgelegt wurde.</p>
      <div class="fields"><label>Zugangscode<input type="password" required autocomplete="off"></label></div>
      <div role="alert"></div>
      <div class="actions"><button class="primary">Ansicht öffnen →</button></div>
    </form>`);
  app.querySelector("form").onsubmit = event => {
    event.preventDefault();
    const form = event.currentTarget;
    const input = form.querySelector("input");
    const headers = {"X-Preview-Code": input.value};
    input.value = "";
    submit(form.querySelector("button"), current => openRestricted(page, headers, current));
  };
}

async function openRestricted(page, headers, current) {
  if (page === "developer") {
    const result = await request(page, null, headers);
    if (current()) developer(result);
    return;
  }
  const [catalog, plan, documents] = await Promise.all([
    request("author/cuts", null, headers),
    request("author", null, headers),
    // Fehlt ein Dokument, bleiben die Testzweige trotzdem benutzbar.
    request("author/documents", null, headers).catch(() => null)
  ]);
  if (current()) author(catalog, plan, headers, documents);
}

function author({episodes, cuts, perspectives, branches}, plan, headers, documents) {
  const option = (id, label) => `<option value="${escapeText(id)}">${escapeText(label)}</option>`;
  const labelFor = (items, id) => items.find(item => item.id === id)?.label ?? id;
  const shortId = id => id.slice(-8);
  const open = !headers["X-Preview-Code"];
  display(back() + heading("Autorenansicht", open ? "Spoiler" : "Geschützt") + `
    ${open ? '<p class="notice">Diese Ansicht kann Geheimnisse der Geschichte verraten.</p>' : ""}
    <div class="author-workspace">
      <section class="panel author-setup" aria-labelledby="author-setup-title">
        <h2 id="author-setup-title">Testzweig einrichten</h2>
        <p>Wähle einen belegten Einstieg aus der J1-Chatprobe. Jeder Testzweig hat einen eigenen lokalen Speicherstand.</p>
        <form id="author-start">
          <label>Episode<select name="episode">${episodes.map(({id, title}) => option(id, `${id} · ${title}`)).join("")}</select></label>
          <p class="notice" id="episode-gap" role="status" hidden></p>
          <fieldset id="author-cut-fields">
            <label>Ausgangsschnitt<select name="cut" required>${cuts.map(({id, label}) => option(id, label)).join("")}</select></label>
            <label>Perspektive<select name="perspective" required>${perspectives.map(({id, label}) => option(id, label)).join("")}</select></label>
            <div class="actions"><button class="primary">Testzweig starten</button></div>
          </fieldset>
        </form>
        <form id="author-load" class="author-load">
          <h3>Gespeicherte Testzweige</h3>
          <p class="meta" id="author-empty">Es gibt noch keine gespeicherten Testzweige.</p>
          <fieldset>
            <label>Testzweig<select name="branch" required></select></label>
            <div class="actions"><button class="secondary">Testzweig laden</button></div>
          </fieldset>
        </form>
      </section>
      <section class="panel author-run" aria-labelledby="author-run-title">
        <h2 id="author-run-title" tabindex="-1">Verlauf der Chatprobe</h2>
        <p id="author-status" role="status"></p>
        <p class="error" id="author-error" role="alert" hidden></p>
        <div id="author-position"><p class="meta">Starte einen Testzweig oder lade einen gespeicherten Stand.</p></div>
      </section>
    </div>
    ${authorDocs.view(documents)}
    <details class="panel author-plan">
      <summary>${escapeText(plan.title)}</summary>
      ${plan.sections.map(({title, text}) => `<h3>${escapeText(title)}</h3>${paragraphs(text)}`).join("")}
    </details>`);

  authorDocs.wire(app);
  const workspace = app.querySelector(".author-workspace");
  const start = workspace.querySelector("#author-start");
  const load = workspace.querySelector("#author-load");
  const stage = workspace.querySelector("#author-position");
  const status = workspace.querySelector("#author-status");
  const errorNote = workspace.querySelector("#author-error");
  const version = routeVersion;
  const saved = new Map(branches.map(branch => [branch.id, branch]));
  let active;
  let showRecap = false;
  let stepRequest;
  let busy = false;

  const authorRequest = (path, data, method) => request(`author/${path}`, data, headers, method);
  const branchPath = id => `branches/${encodeURIComponent(id)}`;
  const updateBranches = selected => {
    const list = load.elements.branch;
    list.innerHTML = [...saved.values()].map(({id, cut, perspective, position}) => option(id,
      `${shortId(id)} · ${labelFor(perspectives, perspective)} · ${labelFor(cuts, cut)}${position ? ` · ${position.label}` : ""}`
    )).join("");
    if (selected) list.value = selected;
    load.querySelector("fieldset").hidden = !saved.size;
    load.querySelector("#author-empty").hidden = Boolean(saved.size);
  };
  const updateEpisode = () => {
    const episode = episodes.find(item => item.id === start.elements.episode.value);
    const gap = start.querySelector("#episode-gap");
    const available = Boolean(episode?.available && cuts.length && perspectives.length);
    gap.hidden = available;
    gap.textContent = episode?.reason || "Für diese Episode fehlt ein belegter Einstieg aus der Chatprobe.";
    start.querySelector("#author-cut-fields").hidden = !available;
  };
  start.elements.episode.value = episodes.find(episode => episode.available)?.id ?? episodes[0]?.id ?? "";
  start.elements.episode.onchange = updateEpisode;
  updateEpisode();
  updateBranches();

  function renderBranch(branch) {
    active = branch;
    if (!branch) {
      stage.innerHTML = '<p class="meta">Starte einen Testzweig oder lade einen gespeicherten Stand.</p>';
      return;
    }
    const {id, cut, perspective, position, next, recap} = branch;
    stage.innerHTML = `
      <dl class="facts author-facts">
        <div><dt>Testzweig</dt><dd>${escapeText(shortId(id))}</dd></div>
        <div><dt>Perspektive</dt><dd>${escapeText(labelFor(perspectives, perspective))}</dd></div>
        <div><dt>Ausgangsschnitt</dt><dd>${escapeText(labelFor(cuts, cut))}</dd></div>
      </dl>
      <div class="author-stop">
        <span class="meta">Bestätigter Stand</span>
        <h3>${escapeText(position.label)}</h3>
      </div>
      <section class="author-recap" aria-labelledby="author-recap-title">
        <h3 id="author-recap-title">Rückblick</h3>
        <div id="author-recap-body" ${showRecap ? "" : "hidden"}>
          ${recap.length ? `<ol>${recap.map(({text, source}) =>
            `<li>${escapeText(text)}<small>Beleg ${escapeText(source)}</small></li>`).join("")}</ol>`
            : '<p class="meta">Für diese Perspektive liegt bis hier kein Rückblickbeleg vor.</p>'}
        </div>
        <button class="author-link" id="author-recap-toggle" type="button" aria-controls="author-recap-body"
          aria-expanded="${showRecap}">${showRecap ? "Rückblick überspringen" : "Rückblick wiederholen"}</button>
      </section>
      <div class="author-next">
        ${next ? `<p><strong>Nächster Beleg</strong> · ${escapeText(next.label)}</p>
          <button class="primary" data-author-action="advance">Schritt bestätigen →</button>`
          : '<p class="notice">Hier endet die belegte Chatprobe.</p>'}
      </div>
      <div class="actions author-branch-actions">
        <button class="secondary" data-author-action="restart">Neu ab Ausgangsschnitt</button>
        <button class="secondary author-delete" data-author-action="discard">Testzweig verwerfen</button>
      </div>`;
    stage.querySelector("#author-recap-toggle").onclick = event => {
      showRecap = !showRecap;
      stage.querySelector("#author-recap-body").hidden = !showRecap;
      event.currentTarget.setAttribute("aria-expanded", String(showRecap));
      event.currentTarget.textContent = showRecap ? "Rückblick überspringen" : "Rückblick wiederholen";
    };
  }

  async function run(operation, message, revealRecap = true) {
    if (busy) return;
    busy = true;
    const controls = [...workspace.querySelectorAll("button, select")].filter(control => !control.disabled);
    controls.forEach(control => { control.disabled = true; });
    status.textContent = "";
    errorNote.hidden = true;
    try {
      const branch = await operation();
      if (version !== routeVersion) return;
      showRecap = revealRecap;
      stepRequest = null;
      if (branch) saved.set(branch.id, branch);
      updateBranches(branch?.id);
      renderBranch(branch);
      status.textContent = message;
      workspace.querySelector("#author-run-title").focus();
    } catch (error) {
      if (version !== routeVersion) return;
      if (error.status === 401 || error.status === 403) {
        access("author");
        showError("Der Zugang ist abgelaufen. Gib den Zugangscode erneut ein.");
        return;
      }
      errorNote.textContent = error instanceof RequestError ? error.message
        : "Der lokale Server antwortet nicht. Bitte versuche es erneut.";
      errorNote.hidden = false;
    } finally {
      controls.forEach(control => { control.disabled = false; });
      busy = false;
    }
  }

  start.onsubmit = event => {
    event.preventDefault();
    if (start.querySelector("#author-cut-fields").hidden) return;
    const {cut, perspective} = start.elements;
    run(() => authorRequest("branches", {cut: cut.value, perspective: perspective.value}), "Testzweig gestartet.");
  };
  load.onsubmit = event => {
    event.preventDefault();
    run(() => authorRequest(branchPath(load.elements.branch.value)), "Testzweig geladen.");
  };
  stage.onclick = event => {
    const action = event.target.closest("button")?.dataset.authorAction;
    if (!active || busy) return;
    const {id, head} = active;
    const path = branchPath(id);
    if (action === "advance") {
      stepRequest ??= crypto.randomUUID();
      run(() => authorRequest(`${path}/advance`, {head, request_id: stepRequest}),
        "Schritt bestätigt.", showRecap);
    }
    if (action === "restart") {
      run(() => authorRequest(`${path}/restart`, {}), "Neuer Zweig am Ausgangsschnitt gestartet.");
    }
    if (action === "discard" && window.confirm("Diesen Testzweig und seine bestätigten Schritte endgültig verwerfen?")) {
      run(async () => {
        await authorRequest(path, null, "DELETE");
        saved.delete(id);
      }, "Testzweig verworfen.");
    }
  };
}


function developer({title, sections}) {
  display(back() + heading(title, "Beispieldaten") + `
    <section class="panel">
      <h2>Beispielzug auswählen</h2>
      <button class="secondary" id="turn">${escapeText(sections[0].title)} →</button>
      <div id="diagnosis"></div>
    </section>`);
  function showSection(index) {
    const section = sections[index];
    const diagnosis = document.querySelector("#diagnosis");
    diagnosis.innerHTML = `<nav class="tabs" aria-label="Beispielzug">
      ${["Text", "Objekt", "Kostenrechnung"].map((label, number) =>
        `<button data-index="${number}" ${index === number ? 'aria-current="page"' : ""}>${label}</button>`
      ).join("")}</nav>
      <h3>${escapeText(section.title)}</h3>
      ${index === 1 ? `<pre>${escapeText(JSON.stringify(JSON.parse(section.text), null, 2))}</pre>` : paragraphs(section.text)}`;
    for (const button of diagnosis.querySelectorAll("button")) {
      button.onclick = () => showSection(Number(button.dataset.index));
    }
    diagnosis.querySelector("[aria-current]").focus();
  }
  document.querySelector("#turn").onclick = () => showSection(0);
}

async function route() {
  const version = ++routeVersion;
  const [page, id] = location.hash.slice(1).split("/");
  const restricted = page === "author" || page === "developer";
  for (const tab of document.querySelectorAll(".topbar nav button")) {
    if (tab.dataset.page === (restricted ? page : "shelf")) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  }
  app.replaceChildren();
  try {
    if (restricted) {
      // Erst ohne Code versuchen. Nur ein Server mit Code verlangt das Formular.
      try {
        await openRestricted(page, {}, () => version === routeVersion);
      } catch (error) {
        if (error.status !== 403) throw error;
        if (version === routeVersion) access(page);
      }
      return;
    }
    if (page !== "story") work ??= await request("work");
    if (version !== routeVersion) return;
    if (page === "preview") return preview();
    if (page === "roles") return roles();
    if (page === "sheet") return draft ? sheet() : roles();
    if (page === "review") return checked ? review() : roles();
    const list = await request("variants");
    if (version !== routeVersion) return;
    variants = list;
    if (page === "story") {
      const current = variants.find(item => encodeURIComponent(item.id) === id);
      if (current) {
        const path = `variants/${encodeURIComponent(current.id)}/play`;
        try {
          const play = await request(path);
          const show = play.mode === "story" ? narrated : story;
          if (version === routeVersion) show(current, play, path.replace(/play$/, play.mode === "story" ? "story" : "play"));
        } catch (error) {
          if (error.status !== 409) throw error;
          if (version === routeVersion) archivedStory(current, error.message);
        }
        return;
      }
      return display(back() + heading("Geschichte nicht verfügbar") +
        '<p class="notice">Diese Variante ist auf dem lokalen Server nicht mehr vorhanden.</p>');
    }
    shelf();
  } catch (error) {
    if (version !== routeVersion) return;
    const message = error instanceof RequestError
      ? error.message
      : "Bitte prüfe, ob der lokale Server läuft, und versuche es erneut.";
    display(heading(restricted ? "Ansicht nicht verfügbar" : "Regal nicht verfügbar") +
      `<p class="error" role="alert">${escapeText(message)}</p><button class="primary" id="retry">Erneut versuchen</button>`);
    app.querySelector("#retry").onclick = route;
  }
}

document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (button?.dataset.role) choose(button.dataset.role);
  if (!button?.dataset.page) return;
  if (location.hash === "#" + button.dataset.page) route();
  else location.hash = button.dataset.page;
});
window.addEventListener("hashchange", route);
route();
