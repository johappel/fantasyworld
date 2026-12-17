"use strict";

// Kleiner Renderer für die Autorendokumente. Er kennt nur, was diese verwenden:
// Überschriften, Absätze, Tabellen, einfache Listen, Zitate, fett, Code und Links.
// Jeder Text wird maskiert, Links führen nur zu den mitgelieferten Dokumenten.
const authorDocs = (() => {
  const escape = value => String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
  const slug = text => text.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, "").trim().replace(/\s/g, "-");
  const plain = text => text.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/\*\*|`/g, "");

  function inline(text, ids) {
    const pattern = /`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)|\*\*(.+?)\*\*/g;
    let html = "";
    let last = 0;
    for (const match of text.matchAll(pattern)) {
      const [token, code, label, target, strong] = match;
      html += escape(text.slice(last, match.index));
      last = match.index + token.length;
      if (code !== undefined) html += `<code>${escape(code)}</code>`;
      else if (strong !== undefined) html += `<strong>${inline(strong, ids)}</strong>`;
      else {
        const [file, anchor = ""] = target.split("#");
        const id = file.replace(/\.md$/, "");
        html += file.endsWith(".md") && ids.has(id)
          ? `<button type="button" class="doc-link" data-doc="${escape(id)}" data-anchor="${escape(anchor)}">${inline(label, ids)}</button>`
          : inline(label, ids);
      }
    }
    return html + escape(text.slice(last));
  }

  const cells = line => line.trim().replace(/^\||\|$/g, "").split("|").map(cell => cell.trim());

  function table(lines, ids) {
    const [head, rule, ...rows] = lines.map(cells);
    const align = rule.map(cell => cell.endsWith(":") ? ' class="doc-right"' : "");
    const row = (items, tag) => `<tr>${items.map((cell, index) =>
      `<${tag}${align[index] ?? ""}>${inline(cell, ids)}</${tag}>`).join("")}</tr>`;
    return `<div class="doc-table" tabindex="0"><table><thead>${row(head, "th")}</thead>` +
      `<tbody>${rows.map(items => row(items, "td")).join("")}</tbody></table></div>`;
  }

  // Liefert HTML und die Überschriften für das Inhaltsverzeichnis.
  function render(markdown, docId, ids) {
    const lines = markdown.split(/\r?\n/);
    const headings = [];
    const used = new Map();
    let html = "";
    let index = 0;
    const take = test => {
      const taken = [];
      while (index < lines.length && test(lines[index])) taken.push(lines[index++]);
      return taken;
    };
    while (index < lines.length) {
      const line = lines[index];
      const heading = line.match(/^(#{1,6})\s+(.*)$/);
      const item = line.match(/^(-|\d+\.)\s+/);
      if (!line.trim()) index++;
      else if (heading) {
        index++;
        const level = heading[1].length;
        const title = plain(heading[2]);
        const base = slug(title);
        const count = used.get(base) ?? 0;
        used.set(base, count + 1);
        const anchor = count ? `${base}-${count}` : base;
        headings.push({level, title, anchor});
        const tag = `h${Math.min(level + 2, 6)}`;
        html += `<${tag} id="doc-${escape(docId)}-${escape(anchor)}" tabindex="-1">${inline(heading[2], ids)}</${tag}>`;
      } else if (line.startsWith("|") && /^\|[\s:|-]+$/.test(lines[index + 1] ?? "")) {
        html += table(take(next => next.startsWith("|")), ids);
      } else if (line.startsWith(">")) {
        const quoted = take(next => next.startsWith(">")).map(next => next.replace(/^>\s?/, ""));
        html += `<blockquote>${render(quoted.join("\n"), docId, ids).html}</blockquote>`;
      } else if (item) {
        const ordered = item[1] !== "-";
        const marker = ordered ? /^\d+\.\s+/ : /^-\s+/;
        const items = [];
        while (marker.test(lines[index] ?? "")) {
          const first = lines[index++].replace(marker, "");
          items.push([first, ...take(next => /^\s+\S/.test(next))].map(part => part.trim()).join(" "));
        }
        const tag = ordered ? "ol" : "ul";
        const start = ordered && item[1] !== "1." ? ` start="${parseInt(item[1], 10)}"` : "";
        html += `<${tag}${start}>${items.map(text => `<li>${inline(text, ids)}</li>`).join("")}</${tag}>`;
      } else {
        const text = [lines[index++], ...take(next => next.trim() && !/^(#{1,6}\s|\||>|-\s|1\.\s)/.test(next))];
        html += `<p>${inline(text.map(part => part.trim()).join(" "), ids)}</p>`;
      }
    }
    return {html, headings};
  }

  const jump = (doc, anchor, label) =>
    `<button type="button" class="doc-jump" data-doc="${escape(doc)}" data-anchor="${escape(anchor)}">${escape(label)}</button>`;

  function view(documents) {
    if (!documents) {
      return `<section class="panel author-docs"><h2>Bögen und Autorenpläne</h2>
        <p class="error" role="alert">Die Dokumente konnten nicht geladen werden.</p></section>`;
    }
    const ids = new Set(documents.map(({id}) => id));
    const rendered = documents.map(({id, label, text}) => ({id, label, ...render(text, id, ids)}));
    const episodes = rendered.flatMap(({id, headings}) => headings
      .filter(({title}) => /^E\d+\s·/.test(title))
      .map(({title, anchor}) => `<button type="button" class="doc-jump" data-doc="${escape(id)}"
        data-anchor="${escape(anchor)}" title="${escape(title)}">${escape(title.split(/\s/)[0])}</button>`));
    return `<section class="panel author-docs" aria-labelledby="author-docs-title">
      <h2 id="author-docs-title">Bögen und Autorenpläne</h2>
      <p class="meta">Vollständige Dokumente, Stand der Dateien beim Öffnen der Ansicht.</p>
      ${episodes.length ? `<nav class="doc-jumps" aria-label="Episoden der Staffel"><span>Episoden</span>${episodes.join("")}</nav>` : ""}
      ${rendered.map(({id, label, html, headings}) => {
        const sections = headings.filter(({level}) => level > 1);
        return `<details class="doc" id="doc-${escape(id)}">
          <summary>${escape(label)}</summary>
          ${sections.length ? `<nav class="doc-toc" aria-label="Inhalt von ${escape(label)}">${sections.map(({level, title, anchor}) =>
            `<span class="doc-level-${level}">${jump(id, anchor, title)}</span>`).join("")}</nav>` : ""}
          <div class="doc-body">${html}</div>
          <button type="button" class="doc-jump" data-doc="${escape(id)}" data-anchor="">↑ Zum Anfang des Dokuments</button>
        </details>`;
      }).join("")}
    </section>`;
  }

  function wire(root) {
    const section = root.querySelector(".author-docs");
    if (section) section.onclick = event => {
      const button = event.target.closest("button[data-doc]");
      if (!button) return;
      const {doc, anchor} = button.dataset;
      const details = document.getElementById(`doc-${doc}`);
      details.open = true;
      const target = (anchor && document.getElementById(`doc-${doc}-${anchor}`)) || details.querySelector("summary");
      target.scrollIntoView({block: "start"});
      target.focus({preventScroll: true});
    };
  }

  return {view, wire};
})();
