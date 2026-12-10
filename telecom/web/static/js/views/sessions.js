"use strict";

/* Pauta: tela principal "Minhas aulas" (#/). */

import { api } from "../api.js";
import { folder, h, mount, svgIcon, tabColor, view } from "../dom.js";
import { formatDate, formatDuration } from "../format.js";
import { navigate } from "../router.js";

const TRASH_ICON = ["M3 6h18M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"];

const FILTERS = [
  ["all", "Todas", () => true],
  ["done", "Prontas", (s) => s.status === "done"],
  ["active", "Em andamento", (s) => s.status === "queued" || s.status === "processing"],
  ["failed", "Falhas", (s) => s.status === "failed"],
];

const STATUS_COLORS = { done: "var(--green)", processing: "var(--teal)", queued: "var(--teal)", failed: "var(--orange)" };

const STATUS_LABELS = {
  queued: "Na fila",
  processing: "Processando",
  done: "Pronta",
  failed: "Falhou",
};

export function renderSessions({ me, onNavigate }) {
  const v = view();
  let pollTimer = null;
  let loading = true;
  let errorMessage = "";
  let sessions = [];
  let retryingId = null;
  let filter = "all";

  function cleanup() {
    if (pollTimer) {
      clearTimeout(pollTimer);
      pollTimer = null;
    }
  }

  async function loadSessions(silent = false) {
    if (!silent) {
      loading = true;
      render();
    }
    try {
      sessions = await api.sessions();
      errorMessage = "";
    } catch (err) {
      errorMessage = err.message || "Não foi possível carregar as aulas.";
    } finally {
      loading = false;
      render();
    }

    const hasActive = sessions.some((s) => s.status === "queued" || s.status === "processing");
    cleanup();
    if (hasActive) {
      pollTimer = setTimeout(() => loadSessions(true), 3000);
    }
  }

  async function handleRetry(session) {
    if (retryingId) return;
    retryingId = session.id;
    render();
    try {
      await api.retrySession(session.id);
      await loadSessions(true);
    } catch (err) {
      alert(err.message || "Falha ao reenviar aula para processamento.");
    } finally {
      retryingId = null;
      render();
    }
  }

  async function handleDelete(session) {
    const ok = window.confirm("Excluir esta aula e todo o material? Não dá para desfazer.");
    if (!ok) return;

    try {
      await api.deleteSession(session.id);
      sessions = sessions.filter((s) => s.id !== session.id);
      render();
    } catch (err) {
      alert(err.message || "Falha ao excluir a aula.");
    }
  }

  function renderRow(s) {
    const open = (path) => (e) => {
      e.preventDefault();
      cleanup();
      navigate(path);
    };
    const path = `/aulas/${s.id}`;
    const duration = s.audio_seconds ? formatDuration(s.audio_seconds) : "";

    return h("li", { class: "session", style: { "--tab": STATUS_COLORS[s.status] || "var(--sand)" } },
      h("span", { class: "session-mark", "aria-hidden": "true" }),
      h("div", {},
        h("a", { class: "session-name", href: `#${path}`, onClick: open(path) }, s.file_name),
        h("div", { class: "session-meta" },
          h("span", { class: "pill", "data-status": s.status }, STATUS_LABELS[s.status] || s.status),
          s.has_lesson ? h("span", { class: "pill", "data-status": "done" }, "Material pronto") : null,
          h("span", {}, `Enviada em ${formatDate(s.created_at)}`),
          duration ? h("span", {}, duration) : null
        )
      ),
      h("div", { class: "session-actions" },
        s.status === "failed"
          ? h("button", { class: "button button-sm button-primary", disabled: retryingId === s.id, onClick: () => handleRetry(s) },
              retryingId === s.id ? "Reenviando..." : "Tentar novamente")
          : null,
        s.has_lesson
          ? h("a", { class: "button button-sm button-primary", href: `#${path}/atividades`, onClick: open(`${path}/atividades`) }, "Ver atividades")
          : null,
        h("a", { class: "button button-sm", href: `#${path}`, onClick: open(path) }, "Abrir aula"),
        h("button", { class: "button button-sm button-ghost", title: "Excluir aula", "aria-label": `Excluir aula ${s.file_name}`, onClick: () => handleDelete(s) },
          svgIcon(TRASH_ICON))
      ),
      s.error ? h("div", { class: "session-error" }, s.error) : null
    );
  }

  function render() {
    const usedMin = Math.round(me?.used_minutes_month || 0);
    const billingSuspended = Boolean(me && me.billing_status && me.billing_status !== "active");
    let quotaText = "";
    if (me) {
      quotaText = me.billing_mode === "usage" && me.monthly_audio_minutes === 0
        ? `${usedMin} minutos usados este mês (cobrança por uso)`
        : `${usedMin} de ${me.monthly_audio_minutes} minutos usados este mês`;
    }

    const head = h(
      "div",
      { class: "page-head" },
      h(
        "div",
        {},
        h("h1", {}, "Minhas aulas"),
        quotaText
          ? h("p", { class: "hint", style: { marginTop: "4px", fontWeight: "600" } }, quotaText)
          : null
      ),
      billingSuspended
        ? null
        : h(
            "a",
            {
              class: "button button-primary",
              href: "#/nova",
              onClick: (e) => {
                e.preventDefault();
                cleanup();
                navigate("/nova");
              },
            },
            "Nova aula"
          )
    );

    const billingBanner = billingSuspended
      ? h("div", { class: "alert", role: "alert", style: { marginBottom: "20px" } }, "O acesso da sua escola está suspenso por pendência de pagamento ou faturamento. Entre em contato com o administrador.")
      : null;

    let content;
    if (loading && sessions.length === 0) {
      content = h(
        "div",
        { class: "card state" },
        h("div", { class: "spinner", "aria-hidden": "true" }),
        h("p", {}, "Carregando suas aulas...")
      );
    } else if (errorMessage) {
      content = h(
        "div",
        { class: "card state" },
        h("div", { class: "alert" }, errorMessage),
        h(
          "button",
          {
            class: "button button-primary",
            style: { marginTop: "12px" },
            onClick: () => loadSessions(),
          },
          "Tentar novamente"
        )
      );
    } else if (sessions.length === 0) {
      content = h(
        "div",
        { class: "state" },
        h("h2", {}, "Nenhuma aula ainda. Envie a primeira gravação."),
        h("p", { class: "hint" }, "Suas gravações processadas e materiais individuais aparecerão aqui."),
        h(
          "a",
          {
            class: "button button-primary",
            style: { marginTop: "16px" },
            href: "#/nova",
            onClick: (e) => {
              e.preventDefault();
              cleanup();
              navigate("/nova");
            },
          },
          "Enviar a primeira gravação"
        )
      );
    } else {
      const [, , match] = FILTERS.find(([key]) => key === filter);
      const items = sessions.filter(match).map(renderRow);
      content = items.length
        ? h("ul", { class: "session-list" }, items)
        : h("div", { class: "state" }, h("p", {}, "Nenhuma aula nesta aba."));
    }

    const tabs = FILTERS.map(([key, label, match], index) =>
      h("button", {
        type: "button",
        class: "folder-tab",
        "aria-pressed": filter === key ? "true" : "false",
        style: { "--tab": tabColor(index) },
        onClick: () => { filter = key; render(); },
      }, label, h("small", {}, String(sessions.filter(match).length)))
    );

    mount(v, folder(tabs, head, billingBanner, content));
  }

  loadSessions();

  return cleanup;
}
