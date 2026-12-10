---
name: Pauta
description: O fichário do professor - mesa verde-água, folha branca, abas coloridas e caneta vermelha só para corrigir.
colors:
  desk: "#b1c9c3"
  paper: "#ffffff"
  paper-soft: "#f6f2e8"
  green: "#576f56"
  green-deep: "#34462f"
  teal: "#4f828f"
  mustard: "#e4b85d"
  rose: "#cd9280"
  orange: "#d7945d"
  sand: "#e0d4b9"
  ink: "#1f2b25"
  ink-soft: "#44544a"
  rule-strong: "#758c72"
  pen: "#b3261e"
  ok: "#3d5a3c"
  ok-soft: "#e3ece0"
  warn-ink: "#5f4017"
  warn-soft: "#f7ead9"
  highlight: "#f3d58f"
  notice-soft: "#fbefd0"
  notice-ink: "#5b4306"
  focus: "#245f70"
  speaker-0: "#2f6573"
  speaker-1: "#4a6349"
  speaker-2: "#7a5708"
  speaker-3: "#8f4a38"
  speaker-4: "#8a4a12"
  speaker-5: "#3b645b"
typography:
  headline:
    fontFamily: "Bricolage Grotesque, Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "36px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  title:
    fontFamily: "Bricolage Grotesque, Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  subtitle:
    fontFamily: "Bricolage Grotesque, Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.3
  section:
    fontFamily: "Bricolage Grotesque, Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.2
  body:
    fontFamily: "Atkinson Hyperlegible Next, ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 700
  hint:
    fontFamily: "Atkinson Hyperlegible Next, ui-sans-serif, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  mark: "4px"
  sm: "8px"
  tab: "12px"
  md: "16px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "40px"
components:
  topbar:
    backgroundColor: "{colors.green}"
    textColor: "{colors.paper}"
    height: "68px"
    padding: "8px 32px"
  folder-page:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "32px 32px 36px"
  folder-tab:
    backgroundColor: "{colors.sand}"
    textColor: "{colors.ink}"
    rounded: "{rounded.tab}"
    padding: "14px 18px"
  folder-tab-active:
    backgroundColor: "{colors.paper}"
    padding: "10px 14px 10px 18px"
  button-primary:
    backgroundColor: "{colors.green}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0 18px"
    height: "42px"
  button-primary-hover:
    backgroundColor: "{colors.green-deep}"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.green-deep}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0 18px"
    height: "42px"
  button-secondary-hover:
    backgroundColor: "{colors.ok-soft}"
  input:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0 12px"
    height: "40px"
  pill:
    backgroundColor: "{colors.sand}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "2px 12px"
  pill-done:
    backgroundColor: "{colors.ok-soft}"
    textColor: "{colors.ok}"
  pill-processing:
    backgroundColor: "{colors.highlight}"
  pill-failed:
    backgroundColor: "{colors.warn-soft}"
    textColor: "{colors.warn-ink}"
---

# Design System: Pauta

## Overview

**Creative North Star: "O fichário do professor"**

Uma folha branca de fichário sobre uma mesa verde-água, com uma lombada verde no alto e abas coloridas na borda direita. A tela é a mesma folha que o professor imprime: o conteúdo é separado por pautas, não por caixas, e as seções do produto são as abas.

O tom é calmo, físico e legível: o fichário é um objeto sobre a mesa. A cor tem função (aba, pessoa, situação) e o vermelho é caneta de correção, nunca alarme. Contra o que o contrato de direção recusa: o painel com barra lateral e cartões.

O guia em português `docs/identidade-visual/README.md` explica marca, voz e uso. Os valores vivem em `telecom/web/static/styles.css`.

**Key Characteristics:**
- Uma folha por tela, com abas que filtram ou navegam.
- Linhas de 2 px cor areia no lugar de caixas dentro da folha.
- Profundidade de papel: folha levantada, folha de baixo, furos e abas por trás.
- Bricolage Grotesque nos títulos, Atkinson Hyperlegible Next no resto.
- Cada aluno mantém a mesma cor em todas as telas.
- Impressão em preto sobre branco.

## Colors

Paleta de papelaria: verdes de mesa e lombada, abas quentes e uma tinta quase preta esverdeada.

### Primary
- **Verde lombada** (`green`): barra superior, botão principal, bordas de botão, interruptor ligado, progresso. `green-deep` é o hover do principal, o texto do botão secundário e o corpo do logo.

### Secondary
- **Cores de aba** (`mustard`, `rose`, `sand`, `orange`): abas, nessa ordem por índice. `mustard` também marca o item atual da barra e borda o aviso; `orange` borda o alerta de erro do sistema e marca a aula que falhou.
- **Azul-petróleo** (`teal`): terceira aba decorativa do login e marcador de aula na fila ou processando.

### Tertiary
- **Tons de pessoa** (`speaker-0` a `speaker-5`): a paleta escurecida para ler como texto. Atribuídos pela ordem da primeira fala.

### Neutral
- **Mesa** (`desk`): fundo da página.
- **Papel** (`paper`) e **papel creme** (`paper-soft`): folha e campos; área de envio, consentimento e trilho de progresso.
- **Areia** (`sand`): pautas e divisórias.
- **Pauta forte** (`rule-strong`): borda de campos, linhas de resposta escrita, interruptor desligado.
- **Tinta** (`ink`) e **tinta suave** (`ink-soft`): texto; dicas, metadados e fala do professor.
- **Estados** (`ok`, `ok-soft`, `warn-ink`, `warn-soft`, `notice-ink`, `notice-soft`, `highlight`, `focus`): pronto e resposta certa; falha; aviso de conferência; destaque de busca; anel de foco.

### Named Rules
**The Red Pen Rule.** `pen` só risca um erro de inglês. Botões, falhas do sistema e exclusão usam os tons de aviso ou o verde.

**The Same Person, Same Color Rule.** A cor de uma pessoa vem de `speakerColor` e não muda entre transcrição, chips e folha.

## Typography

**Display Font:** Bricolage Grotesque (cai para Atkinson e a fonte do sistema)
**Body Font:** Atkinson Hyperlegible Next (cai para a fonte do sistema)

**Character:** títulos com personalidade e entrelinha apertada; texto desenhado para distinguir letras parecidas, o que importa numa folha em inglês. Ambas são servidas localmente (`fonts.css`).

### Hierarchy
- **Headline** (700, 36px, 1.2): título da página; 24px até 640px.
- **Title** (700, 24px, 1.2): nome do aluno na folha. A marca usa a mesma família a 26px.
- **Section** (700, 20px, 1.2): seções da folha (`h2`, `h3`) e nome da aula na lista.
- **Subtitle** (700, 17px, 1.3): subseções (`h4`).
- **Body** (400, 16px, 1.6): texto. Enunciado usa 600; transcrição usa entrelinha 2; o texto de apoio do título vai até 62ch.
- **Label** (700, 15px): botões. Abas usam Atkinson 700 a 16px.
- **Hint** (400, 14px): dicas e notas em tinta suave.

Os degraus são os tokens `--text-*` do `styles.css`, em rem. Nada abaixo de 14px; texto corrido vai até 68ch.

### Named Rules
**The Mixed Case Rule.** Rótulos em caixa mista, sem versalete e sem texto miúdo acima de títulos.

**The Tabular Time Rule.** Tempos, minutos, contagens e percentuais usam `tabular-nums`.

## Layout

Coluna central de até 1120px com margem de 40px 32px 72px. O fichário é uma grade de folha fluida mais coluna de abas fixa (`sticky`). Nova aula é uma folha estreita de 720px sem abas; o login tem 500px.

Dentro da folha, blocos se separam por uma linha areia no topo e respiro de 12 a 24px. Linhas de aula usam marcador, texto e ações.

- Até 860px: margem 20px 12px; as abas vão para o topo da folha, em largura igual; o nome da escola some.
- Até 640px: barra superior em duas linhas, player deixa de ser fixo, ações e falas empilham.

Sem rolagem horizontal a partir de 375px.

## Elevation & Depth

Camadas de papel (`depth.css`). Mesa com grão de papel (`texture.svg`) e luz do alto; folha levantada (`--lift-3`) sobre uma segunda folha um pouco torta, com três furos no computador; abas fechadas por baixo da folha e a aberta contínua com ela. Botões levantam e afundam (`--lift-1`, `--lift-2`), campos são rebaixados (`--sink`), o player flutua. Sombras são verde-tinta, com deslocamento para baixo e desfoque macio; nunca duras nem em halo. Dentro da folha continuam as pautas, sem cartões. A impressão não tem sombra. Movimento só indica espera (giro de carregamento, ponto pulsante) ou acompanha o áudio: a caneta viva (`js/follow.js`) destaca a fala atual na cor da pessoa e escreve a correção quando a gravação chega ao erro. `prefers-reduced-motion` desliga tudo. O hover tem resposta curta (até 180ms): botão sobe 1px, aba alarga, linha da aula ganha fundo.

### Named Rules
**The No Box In A Box Rule.** Cartão ou folha dentro do fichário perde borda lateral e raio e vira um trecho separado por pauta.

## Shapes

Cantos de 16px na folha e na área de envio, 8px em botões, campos e avisos, 12px na ponta externa das abas, 4px em marcadores e amostras de cor, 999px em pílulas, chips, interruptores e progresso. A folha de fichário é reta no canto onde as abas começam (superior direito). Bordas de 2px; a área de envio usa tracejado.

## Components

Quietos e diretos: papel, pauta e um verde para agir.

### Buttons
- **Shape:** cantos suaves (8px), mínimo 42px de altura; `button-sm` 36px; `button-block` 48px.
- **Primary:** verde com texto branco; hover em `green-deep`. Uma ação principal no topo direito da folha.
- **Secondary:** papel, borda verde de 2px; hover `ok-soft`.
- **Ghost:** sem borda nem fundo; sobre a barra verde ganha borda branca a 55%.
- **Focus / Disabled:** anel de 3px `focus` (branco na barra); desativado a 50% de opacidade.

### Chips
- **Pílula de situação:** texto mais uma forma (anel, ponto cheio, quadrado para falha), para não depender de cor.
- **Chip de aluno:** borda de 2px e quadradinho na cor da pessoa; rola até a folha.

### Cards / Containers
- Fora do fichário: papel, borda areia de 2px, 16px. Dentro: só a pauta superior.

### Inputs / Fields
- **Style:** borda `rule-strong` (2px nos campos de linha; 1,5px nos do formulário de material), raio 8px, rótulo em 700 acima.
- **Focus:** anel de 3px `focus` com folga de 2px.
- **Alternância:** interruptor de 42 por 24px; papel de cada pessoa em seletor segmentado Professor / Aluno com borda verde.
- **Alerta e aviso:** `alert` (fundo `warn-soft`, borda laranja) para falha; `notice` (fundo `notice-soft`, borda mostarda) para o pedido de conferência.

### Navigation
- Barra verde flutuante, de cantos 16px e `--lift-3`, com marca, links em pílula (o atual em branco, 700) e Sair em ghost.

### Fichário e abas (assinatura)
A aba inativa é preenchida com sua cor; a ativa fica branca, contornada com 4px da mesma cor, aberta para a folha e mais larga (148, 156 no hover, 164 ativa). Na lista, são filtros com contagem (`aria-pressed`); na aula, links (`aria-current`).

### Folha do aluno (assinatura)
Nome e arquivo sobre uma linha de 3px na cor do aluno, ponto forte em verde, erros riscados em vermelho seguidos de seta e forma certa em verde, atividades numeradas com duas linhas para escrever ou opções com letras, resposta em faixa `ok-soft`. Na impressão: preto e branco, uma folha por página, respostas só no gabarito.

## Do's and Don'ts

### Do:
- **Do** separar conteúdo dentro da folha com pautas areia de 2px.
- **Do** usar as abas para filtrar ou trocar de seção.
- **Do** acompanhar toda cor de significado com texto ou forma.
- **Do** avisar que o material da IA precisa de conferência onde ele é gerado.
- **Do** conferir a impressão em preto sobre branco ao mudar a folha.

### Don't:
- **Don't** usar `pen` fora de correção de inglês.
- **Don't** montar barra lateral com grade de cartões.
- **Don't** usar sombra dura, halo ou gradiente decorativo (o único é a luz da mesa).
- **Don't** colocar caixa dentro de caixa no fichário.
- **Don't** criar tema escuro.
