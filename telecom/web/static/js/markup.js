"use strict";

/* Pauta: marcações sobre a transcrição (caneta vermelha e sugestões). */

import { h } from "./dom.js";

const MAX_FIX_NOTE_CHARS = 28;

/* Aplica as marcações sem sobrepor: a primeira que encontrar o trecho vence. */
export function markup(text, notes) {
  const lower = text.toLowerCase();
  const ranges = notes
    .filter((note) => note.find)
    .map((note) => ({ ...note, start: lower.indexOf(note.find.toLowerCase()) }))
    .filter((note) => note.start >= 0)
    .sort((a, b) => a.start - b.start);
  const parts = [];
  let cursor = 0;
  for (const note of ranges) {
    if (note.start < cursor) continue;
    const end = note.start + note.find.length;
    parts.push(text.slice(cursor, note.start), note.render(text.slice(note.start, end)));
    cursor = end;
  }
  parts.push(text.slice(cursor));
  return parts;
}

/* Erro do aluno: a forma certa em vermelho acima do trecho. */
export const fixNote = (mistake) => ({
  find: mistake.quote,
  render: (text) => {
    const fix = mistake.correction;
    const note = fix.length > MAX_FIX_NOTE_CHARS ? `${fix.slice(0, MAX_FIX_NOTE_CHARS - 1)}…` : fix;
    return h("ruby", { class: "fix", title: `${fix}\n${mistake.explanation}`, tabindex: "0" }, text, h("rt", {}, note));
  },
});

/* Sugestão da revisão por IA sobre a transcrição (não é erro do aluno). */
export const reviewNote = (review) => ({
  find: review.trecho,
  render: (text) => h("span", { class: "suggestion", title: `Sugestão: ${review.sugestao}\n${review.motivo}` }, text),
});
