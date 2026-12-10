"use strict";

/* Pauta: caneta viva. Enquanto o áudio toca, a transcrição acompanha a fala e a
   correção é escrita quando a gravação chega ao erro. O momento do erro é uma
   estimativa pela posição dele na frase: o contrato só tem tempo por fala. */

const SCROLL_PAUSE_MS = 5000;
const WRITE_LEAD = 0.1;
const USER_SCROLL_EVENTS = ["wheel", "touchstart", "keydown", "pointerdown"];

/* Fração da frase (0 a 1) em que cada correção começa, sem contar o texto das notas. */
function fixPositions(textEl) {
  const found = [];
  let length = 0;
  for (const node of textEl.childNodes) {
    if (node.nodeName === "RUBY") {
      found.push({ ruby: node, offset: length });
      length += node.firstChild.textContent.length;
    } else {
      length += node.textContent.length;
    }
  }
  return found.map(({ ruby, offset }) => ({ ruby, at: offset / (length || 1) }));
}

export function followPlayback(media, list, segments) {
  let userScrolledAt = 0;
  let lastCurrent = -1;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const noteScroll = () => { userScrolledAt = Date.now(); };

  const currentIndex = (time) => {
    let found = -1;
    segments.forEach((s, i) => {
      if ((s.segundos_inicio || 0) <= time + 0.05) found = i;
    });
    return found;
  };

  function sync() {
    const time = media.currentTime;
    const current = media.paused && !time ? -1 : currentIndex(time);  // antes de tocar, nada destacado
    const seg = segments[current];
    const length = seg ? Math.max(0.5, (seg.segundos_fim || 0) - (seg.segundos_inicio || 0)) : 1;
    const progress = seg ? (time - (seg.segundos_inicio || 0)) / length : 0;

    for (const turn of list.querySelectorAll(".turn")) {
      const index = Number(turn.dataset.index);
      const isCurrent = index === current;
      turn.classList.toggle("is-current", isCurrent);
      for (const { ruby, at } of fixPositions(turn.querySelector(".turn-text"))) {
        ruby.classList.toggle("is-written", index < current || (isCurrent && progress + WRITE_LEAD >= at));
      }
    }

    if (current === lastCurrent) return;
    lastCurrent = current;
    const turn = list.querySelector(`.turn[data-index="${current}"]`);
    if (!turn || media.paused || Date.now() - userScrolledAt < SCROLL_PAUSE_MS) return;
    turn.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
  }

  const start = () => {
    userScrolledAt = 0;
    lastCurrent = -1;
    list.classList.add("is-following");
    sync();
  };
  /* Pausado, o professor está lendo: todas as correções voltam a aparecer. */
  const rest = () => list.classList.remove("is-following");

  media.addEventListener("play", start);
  media.addEventListener("pause", rest);
  media.addEventListener("timeupdate", sync);
  media.addEventListener("seeked", sync);
  USER_SCROLL_EVENTS.forEach((name) => window.addEventListener(name, noteScroll, { passive: true }));

  return {
    sync,
    stop: () => USER_SCROLL_EVENTS.forEach((name) => window.removeEventListener(name, noteScroll)),
  };
}
