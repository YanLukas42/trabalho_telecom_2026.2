# Identidade visual da Pauta

A Pauta transforma a gravação de uma aula de inglês em atividades por aluno e em um plano para a próxima aula.
Quem usa é o professor, em casa ou na sala dos professores, e leva o resultado impresso para a sala de aula.
Esta identidade nasce desse objeto: a folha de papel que o professor corrige, entrega e arquiva.

A fonte única dos valores é [`telecom/web/static/styles.css`](../../telecom/web/static/styles.css). Este documento explica
as escolhas e as regras de uso. Se os dois divergirem, o CSS vale e este arquivo deve ser corrigido.

## Conceito: o fichário do professor

Mesa verde-água, uma folha branca de fichário e abas coloridas na borda. As seções do produto são as abas, cada aluno
tem uma cor fixa, e a caneta vermelha continua só para corrigir.

1. **A página é o produto.** O que o professor imprime é a folha; a tela é a mesma folha dentro do fichário.
2. **Abas fazem trabalho.** Na lista de aulas filtram por situação; dentro de uma aula levam a Aula, Atividades e Próxima aula.
3. **O vermelho é caneta, não alarme.** Só aparece onde há correção de inglês. Nunca em botões ou erros do sistema.

## Marca

O símbolo é uma folha pautada com três abas de fichário. As três linhas são a *pauta*.

| Arquivo | Uso |
|---|---|
| [`marca-pauta.svg`](marca-pauta.svg) | Padrão, sobre fundo claro |
| [`marca-pauta-sobre-escuro.svg`](marca-pauta-sobre-escuro.svg) | Sobre o verde da barra superior |
| [`marca-pauta-mono.svg`](marca-pauta-mono.svg) | Impressão em preto e branco |

**Assinatura (logotipo):** o símbolo seguido de "Pauta" em Bricolage Grotesque 700, caixa mista, espaçamento −0,02em,
com um espaço entre os dois igual a 0,35 da altura do símbolo.

**Área de respeito:** meia altura do símbolo em todos os lados. **Tamanho mínimo:** 16 px na tela, 6 mm no papel.

**Não faça:** esticar ou girar o símbolo; trocar a ordem das abas; escrever o nome em caixa alta; pôr sombra ou gradiente.

## Cor

Paleta pedida pelo usuário, com tons escuros derivados para texto. Os valores ficam em `styles.css`.

| Nome | Valor | Papel |
|---|---|---|
| Mesa (verde-água) | `#b1c9c3` | Fundo da página |
| Lombada (verde) | `#576f56` | Barra superior e botões principais |
| Azul-petróleo | `#4f828f` | Aba do login e detalhes do logo |
| Mostarda | `#e4b85d` | Aba, avisos, item ativo da barra |
| Rosa | `#cd9280` | Aba e borda de erro do sistema |
| Laranja | `#d7945d` | Aba |
| Areia | `#e0d4b9` | Pautas, bordas e aba |
| Papel | `#ffffff` | Folhas e campos |
| Tinta | `#1f2b25` | Texto |
| Caneta | `#b3261e` | **Só correção de erro de inglês** |

Cada aluno recebe, pela ordem da primeira fala, um tom escurecido da paleta (`--s0` a `--s5`), igual em todas as telas.
Não há tema escuro.

## Tipografia

Duas famílias com funções bem diferentes.

- **Bricolage Grotesque 600/700** nos títulos e na assinatura (as abas usam Atkinson). Tem personalidade nas formas e entrelinha apertada.
- **Atkinson Hyperlegible Next 400/600/700** em todo o resto. Foi desenhada para distinguir letras parecidas, o que importa
  quando o aluno lê um enunciado em inglês numa folha impressa.

Ambas vêm do Google Fonts. Sem internet, caem para a fonte do sistema e a interface continua legível.

| Uso | Tamanho | Peso | Observação |
|---|---|---|---|
| Título de página | 36 px (24 em telas estreitas) | 700 | Bricolage, −0,015em |
| Título de seção | 22 px | 700 | Bricolage |
| Nome na folha | 24 px | 700 | Bricolage |
| Subtítulo dentro da folha | 17 px | 700 | Bricolage |
| Texto | 16 px, entrelinha 1,6 | 400 | Atkinson |
| Enunciado de atividade | 16 px | 600 | Atkinson |
| Nota e dica | 14 px | 400 | Atkinson, tinta suave |

Regras: texto sempre em caixa mista, sem caixa alta em rótulos; linhas de até 70 caracteres; números de tempo e de minutos com
`font-variant-numeric: tabular-nums`; não acentuar uma palavra isolada de um título com cor ou itálico.

## Forma e espaço

- Raios: 16 px nas folhas, 8 px em botões e campos, 999 px em pílulas e interruptores.
- Profundidade de papel: folhas, abas, botões e player têm sombra macia verde-tinta (`depth.css`). Sem sombra dura nem
  gradiente decorativo; dentro da folha, a separação vem de linhas de 2 px na cor areia.
- **O fichário** (`.folder`): folha branca com abas na borda direita; abaixo de 860 px as abas vão para o topo.
- **Linhas de aula** (`.session`): marcador colorido, nome, situação com forma e texto, ações à direita.
- Conteúdo alinhado à esquerda; centralizado só em estados vazios e de carregamento.

## O elemento memorável: a correção em caneta vermelha

Na transcrição, cada erro de um aluno recebe um sublinhado ondulado vermelho e, **acima do trecho**, a forma correta em
vermelho pequeno (`<ruby>`). Passar o mouse mostra a explicação. É o único ponto da interface onde o vermelho vive solto, e
por isso a interface inteira pode ficar quieta ao redor.

Nas folhas, o mesmo gesto aparece como erro riscado em vermelho, seta, e a forma certa em verde, com a explicação em
português logo abaixo.

## Movimento

Quase nenhum. Só há movimento que responde a uma ação ou indica espera: o círculo de carregamento, o ponto pulsante de aula em
processamento, e a troca de aba. Nada de entradas deslizantes, nada de efeito ao passar o mouse em cartões.
A exceção é a **caneta viva**: com o áudio tocando, a fala atual ganha um fundo claro na cor da pessoa e a correção
em vermelho é escrita quando a gravação chega ao erro (momento estimado pela posição na frase). Pausado, todas as
correções voltam a aparecer.
`prefers-reduced-motion` desliga o que existe.

## Voz e texto

O professor é o usuário, e o texto fala com ele. Verbos simples, frases curtas, caixa mista. A interface é discreta, como
um bom colega de sala dos professores.

- **Nomes fixos:** *aula* (a gravação), *aluno*, *atividades*, *folha* (o que se imprime por aluno), *gabarito*,
  *plano da próxima aula*. Não alterne com "exercício", "ficha", "relatório" ou "job".
- **Ações dizem o que fazem:** "Transcrever a aula", "Criar atividades e plano", "Imprimir folha de Ana". Evite "Enviar" e "OK".
- **Mesma palavra no fluxo inteiro:** o botão "Criar atividades e plano" mostra "Criando o material…" e a aba ganha "pronto".
- **A IA nunca é apresentada como certa:** "A IA lê só o texto da transcrição, sem ouvir o áudio. Confira o material antes de
  entregar." Esse aviso aparece onde o professor decide gerar e onde revisa.
- **Vazio é convite:** "Nenhuma aula ainda. Envie a primeira gravação."
- **Erro explica e orienta, sem pedir desculpas:** "Formato não suportado: aula.txt. Use mp3, wav, mp4…"

| Em vez de | Escreva |
|---|---|
| Submit, Enviar | Transcrever a aula |
| Job concluído | Aula pronta |
| Erro 400 | Marque pelo menos um participante como aluno. |
| Gerar relatório de exercícios | Criar atividades e plano |

Os textos de ensino dentro do material (enunciados, opções, respostas) são em inglês. Explicações para o aluno e todo o resto
da interface são em português do Brasil.

## Impressão

O PDF sai do imprimir do navegador. Na impressão: tudo em preto sobre branco, sem cor de fundo, folha
do aluno sem respostas, uma folha por página, enunciados e itens de revisão sem quebra no meio. O título da janela vira o nome
sugerido do PDF ("Atividades, Ana, 22 de novembro de 2026").

## Acessibilidade

Anel de foco visível de 3 px azul em tudo que se clica; abas com setas do teclado; interruptores e opções com rótulo; sem
informação só por cor (o erro tem sublinhado e texto, o papel de cada pessoa tem rótulo); layout sem rolagem horizontal a
partir de 375 px; contraste mínimo 4,5:1.

## Alternativas descartadas

- **Painel escuro com roxo e gradiente** (a primeira interface do projeto): parece qualquer produto de análise de dados e não
  diz nada sobre aula.
- **Identidade "caderno" azul-tinta com margem vermelha** (a anterior): trocada pelo fichário com a paleta pedida.
- **Fonte manuscrita para as correções:** aparência de brinquedo e legibilidade pior. A caneta vermelha é sugerida pela cor e
  pela posição acima do trecho.
- **Vermelho em botões e alertas:** diluiria o único uso com significado.

## Onde isto vive no código

| Item | Arquivo |
|---|---|
| Tokens, componentes, impressão | `telecom/web/static/styles.css` |
| Logo (`brandMark`), fichário e abas | `telecom/web/static/js/dom.js` |
| Ícone da aba do navegador | `telecom/web/static/index.html` |
| Telas e textos | `telecom/web/static/js/views/` |
