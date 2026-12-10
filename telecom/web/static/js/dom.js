"use strict";

/* Pauta: manipulação segura do DOM sem framework.
   Texto de aluno e da IA é sempre renderizado como textNode. */

export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith("on")) {
      el.addEventListener(key.slice(2).toLowerCase(), value);
    } else if (key === "class") {
      el.className = value;
    } else if (key === "style" && typeof value === "object") {
      for (const [prop, val] of Object.entries(value)) {
        el.style.setProperty(prop.startsWith("--") ? prop : prop.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`), val);
      }
    } else if (key in el && typeof value !== "string") {
      el[key] = value;
    } else {
      el.setAttribute(key, value === true ? "" : value);
    }
  }
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

export function svgIcon(paths, className = "dropzone-icon") {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("class", className);
  svg.setAttribute("aria-hidden", "true");
  for (const d of paths) {
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", d);
    svg.append(path);
  }
  return svg;
}

const SVG_NS = "http://www.w3.org/2000/svg";

/* Logo: folha pautada de fichário com três abas. */
export function brandMark() {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 48 48");
  svg.setAttribute("class", "brand-mark");
  svg.setAttribute("aria-hidden", "true");
  const shapes = [
    ["rect", { x: 3, y: 4, width: 35, height: 40, rx: 6, fill: "#34462f" }],
    ["rect", { x: 36, y: 9, width: 9, height: 9, rx: 2, fill: "#e4b85d" }],
    ["rect", { x: 36, y: 20, width: 9, height: 9, rx: 2, fill: "#cd9280" }],
    ["rect", { x: 36, y: 31, width: 9, height: 9, rx: 2, fill: "#b1c9c3" }],
    ["path", { d: "M10 16h21M10 24h21M10 32h12", stroke: "#fff", "stroke-width": 3, "stroke-linecap": "round" }],
  ];
  for (const [tag, attrs] of shapes) {
    const shape = document.createElementNS(SVG_NS, tag);
    for (const [name, value] of Object.entries(attrs)) shape.setAttribute(name, value);
    svg.append(shape);
  }
  return svg;
}

const TAB_COLORS = ["--mustard", "--rose", "--sand", "--orange"];

export function tabColor(index) {
  return `var(${TAB_COLORS[index % TAB_COLORS.length]})`;
}

/* A mesma pessoa tem a mesma cor em todas as telas: ordem da primeira fala. */
export function speakerColor(session, label) {
  const labels = [...new Set((session?.result?.segmentos || []).map((s) => s.quemfala || "Desconhecido"))];
  return `var(--s${Math.max(0, labels.indexOf(label)) % 6})`;
}

export function folder(tabs, ...content) {
  return h("div", { class: "folder" },
    h("div", { class: "folder-page" }, content),
    h("nav", { class: "folder-tabs", "aria-label": "Abas do fichário" }, tabs)
  );
}

export function sessionTabs(id, active, session) {
  const tabs = [
    ["aula", "Aula", `#/aulas/${id}`],
    ["atividades", "Atividades", `#/aulas/${id}/atividades`],
    ["proxima", "Próxima aula", `#/aulas/${id}/proxima`],
  ];
  return tabs.map(([key, label, href], index) =>
    h("a", { class: "folder-tab", href, "aria-current": key === active ? "page" : null, style: { "--tab": tabColor(index) } },
      label,
      key === "atividades" && session?.has_lesson ? h("span", { class: "tab-badge" }, "pronto") : null
    )
  );
}

export function view() {
  return document.getElementById("view");
}

export function topbar() {
  return document.getElementById("topbar");
}

export function clear(el) {
  if (el) el.replaceChildren();
}

export function mount(el, ...children) {
  if (!el) return;
  const clean = children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false);
  el.replaceChildren(...clean);
}
