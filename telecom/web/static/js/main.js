"use strict";

/* Pauta: ponto de entrada da aplicação (módulo ES puro, sem bundler). */

import { api } from "./api.js";
import { brandMark, h, topbar, view } from "./dom.js";
import { navigate, parseRoute } from "./router.js";
import { renderLogin } from "./views/login.js";
import { renderPlan } from "./views/plan.js";
import { renderSession } from "./views/session.js";
import { renderSessions } from "./views/sessions.js";
import { renderSheets } from "./views/sheets.js";
import { renderUpload } from "./views/upload.js";

const state = {
  user: null,
  config: null,
  currentCleanup: null,
};

function renderTopbar() {
  const tb = topbar();
  if (!tb) return;

  const brand = h(
    "a",
    {
      class: "brand",
      href: state.user ? "#/" : "#/entrar",
      onClick: (e) => {
        e.preventDefault();
        navigate(state.user ? "/" : "/entrar");
      },
    },
    brandMark(),
    h("span", {}, "Pauta")
  );

  if (!state.user) {
    tb.replaceChildren(brand);
    return;
  }

  const currentHash = window.location.hash || "#/";

  const navLink = (href, label) =>
    h("a", { class: "topbar-link", href, "aria-current": currentHash === href ? "page" : null }, label);

  const navLeft = h("div", { class: "nav nav-main" }, brand, navLink("#/", "Minhas aulas"), navLink("#/nova", "Nova aula"));

  const schoolName = h("span", { class: "school" }, state.user.school || "");

  const logoutBtn = h(
    "button",
    {
      class: "button button-ghost button-sm",
      onClick: async () => {
        try {
          await api.logout();
        } catch (e) {
          console.error("Erro ao deslogar:", e);
        }
        state.user = null;
        renderTopbar();
        navigate("/entrar");
      },
    },
    "Sair"
  );

  const navRight = h(
    "div",
    { class: "nav" },
    schoolName,
    logoutBtn
  );

  tb.replaceChildren(navLeft, navRight);
}

async function handleRoute() {
  if (state.currentCleanup) {
    try {
      state.currentCleanup();
    } catch {}
    state.currentCleanup = null;
  }

  renderTopbar();

  const route = parseRoute(window.location.hash);

  // Se não estiver autenticado e não for a tela de login, tenta buscar perfil ou manda pro login
  if (!state.user && route.name !== "login") {
    try {
      state.user = await api.me();
      if (!state.config) {
        state.config = await api.config().catch(() => null);
      }
      renderTopbar();
    } catch {
      navigate("/entrar");
      return;
    }
  }

  // Se já estiver autenticado e tentar ir para /entrar, redireciona para a home
  if (state.user && route.name === "login") {
    navigate("/");
    return;
  }

  switch (route.name) {
    case "login":
      renderLogin({
        onSuccess: async (user) => {
          try {
            state.user = await api.me();
          } catch {
            state.user = user;
          }
          try {
            state.config = await api.config();
          } catch {}
          renderTopbar();
          navigate("/");
        },
      });
      break;

    case "sessions":
      state.currentCleanup = renderSessions({
        me: state.user,
        onNavigate: navigate,
      });
      break;

    case "upload":
      renderUpload({ config: state.config, me: state.user });
      break;

    case "session":
      state.currentCleanup = renderSession({ id: route.params.id, activeTab: "aula" });
      break;

    case "sheets":
      renderSheets({ id: route.params.id });
      break;

    case "plan":
      renderPlan({ id: route.params.id });
      break;

    default:
      view().replaceChildren(
        h(
          "div",
          { class: "card state", style: { padding: "40px" } },
          h("h2", {}, "Página não encontrada"),
          h("p", { class: "hint" }, "O endereço acessado não existe."),
          h(
            "a",
            {
              class: "button button-primary",
              style: { marginTop: "16px" },
              href: "#/",
              onClick: (e) => {
                e.preventDefault();
                navigate("/");
              },
            },
            "Voltar para Minhas aulas"
          )
        )
      );
      break;
  }
}

async function init() {
  window.addEventListener("hashchange", handleRoute);

  // Tenta verificar sessão ativa no boot
  try {
    state.user = await api.me();
    state.config = await api.config().catch(() => null);
  } catch {
    state.user = null;
  }

  renderTopbar();
  handleRoute();
}

init();
