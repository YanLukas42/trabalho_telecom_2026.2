# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Professor de inglês no Brasil, depois da aula, no notebook (em casa ou na sala dos professores). Quer sair com
atividades individuais e o plano da próxima aula, e leva o resultado impresso para os alunos. O dono da escola
administra os acessos e acompanha o consumo.

## Product Purpose

Transforma a gravação de uma aula em transcrição por falante, folha de atividades por aluno e plano da próxima
aula. Sucesso: o professor revisa, corrige o que a IA errou e imprime em poucos minutos.

## Positioning

Cada atividade nasce de um erro que o aluno disse de fato na aula: a citação precisa existir na transcrição.

## Operating Context

Envio de áudio ou vídeo, espera do processamento, conferência de quem é quem, geração do material, edição e
impressão pelo navegador (PDF). Várias escolas no mesmo servidor, cada uma vê só os próprios dados.

## Capabilities and Constraints

HTML, CSS e JS puros em módulos ES, sem build e sem dependência nova. CSP `default-src 'self'`: fontes e imagens
são locais. Contraste mínimo 4,5:1, sem rolagem horizontal a partir de 375 px, sem tema escuro. Impressão em
preto sobre branco. A IA não ouve o áudio no material: o professor precisa conferir.

## Brand Commitments

Nome "Pauta". Textos em português; nomes fixos: aula, aluno, atividades, folha, gabarito, plano da próxima aula.
Paleta pedida pelo usuário (2026-12-10): #B1C9C3, #576F56, #4F828F, #E4B85D, #CD9280, #D7945D, #E0D4B9.
Um vermelho fora da paleta fica reservado só para correção de erro de inglês. Logo novo.

## Product Principles

- O material impresso é o produto; a tela serve à folha.
- Nada que a IA escreveu é apresentado como certo.
- O professor sempre sabe o que fazer em seguida.
- Dados de uma escola nunca aparecem para outra.

## Accessibility & Inclusion

Foco visível, uso por teclado, nenhuma informação só por cor.
