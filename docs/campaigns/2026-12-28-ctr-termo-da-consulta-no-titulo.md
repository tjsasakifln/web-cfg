# CTR da busca: o termo da consulta no título

**Decisão:** EXECUTE_NOW (pedido de Tiago em 28/12/2026). **Frente:** distribuição orgânica.
**Alavancas:** distribuição e dados. **Tempo até evidência:** 28 dias depois de o Google reler a página.
**ADR afetada:** nenhuma. Sem rota, canonical, preço ou oferta nova.

**Tarefa do visitante.** Saber como dimensionar fossa séptica, filtro e sumidouro pela norma em vigor.

**Hipótese de aquisição.** Quem busca o número da norma reconhece no título que o guia trata dela. A revisão de 22/12
retirou "NBR 17076" do título; este PR devolve o número e o ano antes que a troca se firme no índice.

**Hipótese de conversão.** O guia leva ao projeto hidrossanitário, com teste de percolação. A chamada não muda.

## Mudança

| Data | Título do guia de fossa séptica |
|---|---|
| 08/12 | Fossa séptica e sumidouro: dimensionamento pela NBR 17076 |
| 22/12 | Fossa séptica, filtro e sumidouro: cálculo e medidas |
| este PR | Fossa séptica e sumidouro: cálculo pela NBR 17076:2024 |

A descrição cabe em 155 caracteres e a linha de apoio abaixo do H1 usa o mesmo texto. H1, corpo e datas não mudam.

## Contrato

`data/organic/search-title-terms.v1.json` registra os termos que o título de cinco páginas não pode perder. O teste
compara palavra inteira, sem acento, aceita formas equivalentes e roda em `npm run validate:seo`. Dono: web-cfg,
distribuição orgânica. Fonte da escolha: Search Console e Ubersuggest, com leitura guardada fora deste repositório.

## O que fica de fora

Páginas com janela de medição aberta. Os títulos de outros seis guias foram preparados em PR separado e só entram quando
a leitura deles fechar.

## Medição e reversão

Search Console por par página e consulta, a partir do próximo rastreio, na mesma faixa de posição e no mesmo aparelho.
No site, os eventos de contato e a passagem do guia ao serviço, já registrados. Sem ganho de CTR, o próximo passo é o
conteúdo, como uma calculadora da norma, e não outro título.

Depois da publicação, pedir a indexação da URL no Search Console. Para reverter, desfazer o merge: não há dado
persistido nem migração.
