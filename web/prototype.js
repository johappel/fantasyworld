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

async function request(path, data, headers = {}) {
  const response = await fetch("/api/" + path, data ? {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
  } : {cache: "no-store", headers});
  const result = await response.json();
  if (!response.ok) {
    throw new Error(typeof result.detail === "string" ? result.detail : "Bitte prüfe deine Angaben.");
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
  const stories = variants.map(({id, character}, index) => `
    <button class="card" data-page="story/${encodeURIComponent(id)}">
      <span class="eyebrow">Geschichte ${index + 1}</span>
      <strong>${escapeText(character.name)}</strong>
      <span>${escapeText(work.title)}</span>
      <span class="link">Prolog lesen →</span>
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
      <p>Verwende erfundene Angaben. Alle Browser an diesem lokalen Server teilen sich das Regal.</p>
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

function story(variant) {
  const {character, opening} = variant;
  display(back() + heading(work.title, "Beispielprolog") + `
    <article class="panel reading">
      <div class="eyebrow">${escapeText(character.name)} · ${escapeText(work.setting)}</div>
      ${paragraphs(opening)}
      <details><summary>Charakterbogen ansehen</summary>${facts(character)}</details>
      <p class="notice">Hier endet die Leseprobe. Im Prototyp kannst du den Einstieg mit einer anderen Figur erleben.</p>
      <div class="actions"><button class="secondary" data-page="shelf">Zum Bücherregal</button>
      <button class="primary" data-page="roles">Andere Figur wählen →</button></div>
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
    submit(form.querySelector("button"), async current => {
      const result = await request(page, null, headers);
      if (!current()) return;
      if (page === "developer") return developer(result);
      display(back() + heading(result.title, "Beispieldaten") +
        result.sections.map(section => `<section class="panel"><h2>${escapeText(section.title)}</h2>
          ${paragraphs(section.text)}</section>`).join(""));
    });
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
  if (restricted) return access(page);
  try {
    work ??= await request("work");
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
      if (current) return story(current);
      return display(back() + heading("Geschichte nicht verfügbar") +
        '<p class="notice">Diese Variante ist auf dem lokalen Server nicht mehr vorhanden.</p>');
    }
    shelf();
  } catch {
    if (version === routeVersion) display(heading("Regal nicht verfügbar") +
      '<p class="error">Bitte prüfe, ob der lokale Server läuft.</p><button class="primary" data-page="shelf">Erneut versuchen</button>');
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
