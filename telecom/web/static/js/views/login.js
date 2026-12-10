"use strict";

/* Pauta: tela de login (#/entrar). */

import { api } from "../api.js";
import { h, view } from "../dom.js";

export function renderLogin({ onSuccess }) {
  const v = view();
  let loading = false;
  let errorMessage = "";

  function render() {
    const errorAlert = errorMessage
      ? h("div", { class: "alert", role: "alert" }, errorMessage)
      : null;

    const emailInput = h("input", {
      type: "email",
      name: "email",
      id: "login-email",
      class: "search",
      required: true,
      autocomplete: "username",
      placeholder: "exemplo@escola.com.br",
      disabled: loading,
    });

    const passwordInput = h("input", {
      type: "password",
      name: "password",
      id: "login-password",
      class: "search",
      required: true,
      autocomplete: "current-password",
      placeholder: "Sua senha de acesso",
      disabled: loading,
    });

    const submitBtn = h(
      "button",
      {
        type: "submit",
        class: "button button-primary button-block",
        disabled: loading,
      },
      loading ? "Entrando..." : "Entrar"
    );

    const form = h(
      "form",
      {
        class: "folder-page login-form",
        onSubmit: async (e) => {
          e.preventDefault();
          const email = emailInput.value.trim();
          const password = passwordInput.value;
          if (!email || !password) return;

          loading = true;
          errorMessage = "";
          render();

          try {
            const user = await api.login({ email, password });
            onSuccess(user);
          } catch (err) {
            errorMessage = err.message || "E-mail ou senha incorretos.";
            loading = false;
            render();
          }
        },
      },
      h("div", { class: "page-head", style: { marginBottom: "0" } }, h("h1", {}, "Entrar na Pauta")),
      h("p", { class: "hint" }, "Use o e-mail e a senha cadastrados pelo administrador da sua escola."),
      errorAlert,
      h("div", { class: "field" },
        h("label", { for: "login-email" }, "E-mail"),
        emailInput
      ),
      h("div", { class: "field" },
        h("label", { for: "login-password" }, "Senha"),
        passwordInput
      ),
      submitBtn
    );

    const tabs = h("div", { class: "login-tabs", "aria-hidden": "true" },
      ["--mustard", "--rose", "--teal"].map((c) => h("span", { style: { "--tab": `var(${c})` } })));
    v.replaceChildren(h("div", { class: "login" }, form, tabs));
    setTimeout(() => emailInput.focus(), 50);
  }

  render();
}
