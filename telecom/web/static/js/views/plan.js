"use strict";

/* Pauta: tela de plano da próxima aula (#/aulas/<id>/proxima). */

import { api } from "../api.js";
import { folder, h, sessionTabs, view } from "../dom.js";
import { printDocuments } from "../print.js";
import { navigate } from "../router.js";

export function renderPlan({ id }) {
  const v = view();

  let session = null;
  let loading = true;
  let errorMessage = "";

  async function loadData() {
    try {
      session = await api.session(id);
    } catch (err) {
      errorMessage = err.message || "Erro ao carregar o plano da aula.";
    } finally {
      loading = false;
      render();
    }
  }

  function handlePrintPlan() {
    const plan = session?.lesson?.plan;
    if (!plan) return;
    printDocuments(`Plano da próxima aula, ${session.file_name}`, [renderPlanPaper(plan)]);
  }

  function renderPlanPaper(plan) {
    const blockItems = (plan.blocks || []).map((block) =>
      h("li", { class: "plan-block" },
        h("div", { class: "plan-min" },
          `${block.minutes}`,
          h("small", {}, "min")
        ),
        h("div", {},
          h("h4", {}, block.title),
          h("p", {}, block.description)
        )
      )
    );

    const topics = (plan.topics || []).map((t) => h("li", {}, t));

    return h("div", { class: "paper" },
      h("div", { class: "paper-head" },
        h("h3", {}, "Plano da próxima aula"),
        h("span", { class: "hint" }, session.file_name)
      ),
      plan.objective
        ? h("div", { style: { marginBottom: "16px" } },
            h("strong", {}, "Objetivo: "),
            h("p", { class: "lead" }, plan.objective)
          )
        : null,
      topics.length > 0
        ? h("div", { style: { marginBottom: "20px" } },
            h("h4", {}, "Tópicos a retomar"),
            h("ul", { class: "topic-list", style: { marginTop: "8px" } }, topics)
          )
        : null,
      blockItems.length > 0
        ? h("div", { style: { marginBottom: "20px" } },
            h("h4", {}, "Etapas da aula"),
            h("ul", { class: "plan-blocks", style: { marginTop: "8px" } }, blockItems)
          )
        : null,
      plan.homework
        ? h("div", { style: { marginTop: "16px" } },
            h("h4", {}, "Tarefa de casa"),
            h("p", {}, plan.homework)
          )
        : null
    );
  }

  function render() {
    if (loading) {
      v.replaceChildren(h("div", { class: "card state" }, h("div", { class: "spinner" }), h("p", {}, "Carregando...")));
      return;
    }

    if (errorMessage) {
      v.replaceChildren(folder(sessionTabs(id, "proxima", session), h("div", { class: "alert" }, errorMessage)));
      return;
    }

    const plan = session?.lesson?.plan;
    let content;
    if (!plan) {
      content = h(
        "div",
        { class: "state" },
        h("h2", {}, "Nenhum plano gerado ainda"),
        h("p", { class: "hint" }, "Gere as atividades da aula primeiro para criar o plano da próxima aula."),
        h("a", {
          class: "button button-primary",
          style: { marginTop: "16px" },
          href: `#/aulas/${id}/atividades`,
          onClick: (e) => { e.preventDefault(); navigate(`/aulas/${id}/atividades`); },
        }, "Ir para Atividades")
      );
    } else {
      content = renderPlanPaper(plan);
    }

    v.replaceChildren(folder(sessionTabs(id, "proxima", session), h("div", { class: "page-head" }, h("h1", {}, "Próxima aula"),
      plan ? h("button", { class: "button button-primary", onClick: handlePrintPlan }, "Imprimir plano") : null), content));
  }

  loadData();
}
