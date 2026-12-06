# Liberação do noindex, lote 1: orçamento e medições

**Data:** 2026-12-05 · **Estado:** EXECUTE_NOW (cinco guias reescritos e liberados) e VALIDATE (quatro consolidações propostas, duas decisões de dono)
**Frente:** INBOUND ENGINE · **Alavancas:** distribuição e confiança · **ADR afetada:** nenhuma.
A mudança não cruza fronteira: reescreve páginas que já existem em `/conteudos/` e muda o estado de indexação delas pelo caminho que as ondas 1 e 2 (26 e 27/11) usaram.

## Origem da decisão

O dono pediu, em 05–06/12/2026, a implementação em PRs da estratégia de conteúdo do site consolidada em 05/12. O item M1 dessa estratégia manda reescrever e liberar, por pilar, os guias de `/conteudos/` que a matriz de disposição mantém em `RETAIN_NOINDEX` "até a onda de reescrita", começando por orçamento e medições, com uma regra por guia: uma intenção, exemplo numérico refeito, fonte primária, ponte para o pilar e conferência de canibalização; onde o guia parado disputa a consulta de uma página indexável, fundir e redirecionar em vez de liberar os dois (decisão 6 do fundador em `docs/seo/2026-11-29-decisoes-do-fundador.md`).

Não existe aprovação humana por guia para `/conteudos/`: o registro de `scripts/editorial/approve_cli.py` cobre só as doze páginas de `data/editorial/EDITORIAL-REGISTRY.json`. Onde o repositório exige decisão humana por URL (ver "Fora deste lote"), nada foi alterado.

## Tarefa do visitante e hipótese

Quem chega tem uma medição, um pagamento ou uma planilha em discussão e precisa de uma regra e de uma conta para conferir o próprio caso. A hipótese é que um guia com uma única intenção, resposta nas primeiras linhas, exemplo recalculável e fonte primária passa a receber impressões qualificadas para a sua consulta sem tirar impressões da página dona vizinha.

## O lote na main

A matriz lista 18 guias dos dois pilares como `RETAIN_NOINDEX`. Sete já estavam indexáveis na main (liberados nas ondas 1 e 2) e a matriz estava desatualizada; as linhas foram reconciliadas. Onze estavam de fato em `noindex`.

| URL | Decisão | Motivo |
| --- | --- | --- |
| `/conteudos/juros-atraso-pagamento-contrato-administrativo/` | Reescrito e liberado | Intenção própria: calcular juros e correção. A página dona de "atraso de pagamento pode suspender a obra" continua sendo `atraso-pagamento-contrato-publico-suspender`. |
| `/conteudos/pagamento-contrato-publico-certidao-vencida/` | Reescrito e liberado | Intenção própria: retenção de pagamento por certidão vencida. |
| `/conteudos/criterio-de-medicao-nao-previsto-contrato/` | Reescrito e liberado | Intenção própria: regra de quantificação por item e mudança unilateral. A comparação entre medir por evento ou por quantidade continua em `medicao-por-evento-obra-publica`. |
| `/conteudos/preco-unitario-acima-referencia-proposta-global/` | Reescrito e liberado | Intenção própria: preço unitário acima do referencial em proposta global e manutenção do desconto nos aditivos. |
| `/conteudos/produtividade-sinapi-obra-publica/` | Reescrito e liberado | Intenção própria: leitura do coeficiente de produtividade da composição. |
| `/conteudos/proposta-inexequivel-obra-publica-lei-14133/` | Segue `noindex`. Proposta: 301 para `/conteudos/comprovacao-exequibilidade-proposta-obra/` | Mesma intenção (art. 59, § 4º) da página indexável. |
| `/conteudos/desagio-licitacao-obra-publica/` | Segue `noindex`. Proposta: 301 para `/conteudos/comprovacao-exequibilidade-proposta-obra/` | Os limites de 75% e 85% já estão respondidos na página indexável. |
| `/conteudos/glosa-de-medicao-obra-publica/` | Segue `noindex`. Proposta: 301 para `/medicoes-glosas-obras-publicas/` | O pilar é o dono declarado de "glosa de medição". Rota protegida, ver abaixo. |
| `/conteudos/medicao-de-obra-publica-rejeitada/` | Segue `noindex`. Proposta: 301 para `/medicoes-glosas-obras-publicas/` | Mesma intenção do pilar. Rota protegida, ver abaixo. |
| `/conteudos/parcela-incontroversa-medicao-contrato-publico/` | Segue `noindex`. Decisão do dono | Duplica `/lei-14133-obras/parcela-incontroversa-medicao-pagamento/`, que aguarda aprovação humana no registro editorial. |
| `/conteudos/servico-executado-sem-projeto-aprovado/` | Segue `noindex`. Vai com o lote de aditivos | Sem sinal de procura distinta; sobrepõe guias do pilar de aditivos. |

## Fora deste lote

- **Redirecionamentos não implementados.** O 301 de consolidação mexe em `_redirects`, `data/organic/legacy-url-inventory.json`, `SUPERSEDED_URLS`, canônica e matriz (padrão do commit 8641a5688). As quatro propostas da tabela ficam para decisão por URL do dono.
- **Rotas protegidas.** `data/organic/medicoes-glosas-query-ownership.v1.json` marca `/conteudos/glosa-de-medicao-obra-publica/` e `/conteudos/medicao-de-obra-publica-rejeitada/` com `mutation_allowed: false` até aprovação editorial humana (issue 127) e veda redirecioná-las para o pilar sem essa decisão. Não foram tocadas.
- **Parcela incontroversa.** Há duas páginas para a mesma consulta, as duas em `noindex`. Escolher a dona depende da aprovação pendente da página de `/lei-14133-obras/`.
- Páginas alteradas pelos PRs 960 e 948 não foram editadas.

## Sinais disponíveis e lacuna

- Search Console, 05/11 a 02/12/2026: o pilar de medições teve 314 impressões e 4 cliques na posição 5,5; "glosa de pagamento", 11 impressões na posição 9,3; "proposta inexequível", 1 impressão na posição 51. A família de orçamento é a de mais impressões do site.
- Os cinco guias liberados estavam em `noindex`: não há impressão própria para servir de linha de base.
- A consulta ao autocomplete do Google feita em 05/12 para os temas do lote foi recusada (HTTP 403). Não há sinal de procura por consulta registrado para estes cinco guias; a liberação se apoia na ordem do item M1 e na conferência de intenção distinta, e a medição abaixo decide se o guia fica.

## O que cada guia entrega

| Guia | Artefato | Conta do exemplo (hipotético) |
| --- | --- | --- |
| Juros por atraso | Fórmula, tabela de onde está a regra e checklist do pedido | Parcela de R$ 248.000,00 paga 90 dias depois: encargos moratórios de R$ 3.669,04 a 6% ao ano e correção de R$ 2.480,00 com índices do exemplo |
| Certidão vencida | Tabela do que pode e do que não pode ser retido e roteiro de resposta | Nota de R$ 186.500,00, multa de R$ 4.200,00: liberar R$ 182.300,00; 45 dias de atraso a 6% ao ano dão R$ 1.379,59 |
| Critério de medição | Tabela de onde o critério está escrito e checklist do pedido | Pano de 12,00 m × 2,80 m com dois vãos: 33,20 m² pela regra do contrato e 29,31 m² pela regra do fiscal; em 85 panos a R$ 96,50/m², R$ 31.907,73 |
| Preço unitário acima do referencial | Tabela item a item e conta do desconto depois do aditivo | Desconto global cai de 7,09% para 5,28% com o aditivo; ajuste de R$ 15.348,84 para manter o desconto |
| Coeficiente de produtividade | Leitura da composição e conversão em prazo e custo | 0,62 h/m² e 0,31 h/m²: R$ 24,15/m² e 1,61 m²/h; com 0,78 h/m² medido na obra, R$ 30,38/m² e diferença de R$ 14.952,00 em 2.400 m² |

`scripts/site/test_rewrite_noindex_lote1.py` refaz as cinco contas e confere que os números estão na página.

## Fontes conferidas em 05/12/2026

- Lei nº 14.133/2021, texto compilado no Planalto: art. 6º, LVI e LVII; art. 46, § 9º; art. 59, §§ 2º a 5º; art. 68; art. 91, § 4º; art. 92, V, VI, XVI e § 5º; art. 104, § 1º; art. 117, § 1º; art. 121, § 3º; art. 123; art. 124; arts. 127 e 128; art. 137; art. 139; art. 141; art. 143.
- Decreto nº 7.983/2013 no Planalto: arts. 1º, 2º, 8º, 11, 13, 14 e 16.
- Instrução Normativa Seges/ME nº 77/2022, arts. 5º a 8º, e Instrução Normativa Seges/MP nº 5/2017, Anexo XI, item 5 (fórmula dos encargos moratórios), no portal de compras do governo federal.
- TCU, manual de licitações e contratos: itens 4.3.7, 5.4.1 e 6.1.7; Acórdão 964/2012-Plenário; Súmula 259.
- CAIXA, SINAPI: Metodologias e Conceitos, 11ª edição.
- Código Tributário Nacional, art. 206.

## Caminho de liberação aplicado

`robots` para `index,follow` e canônica própria em cada página; `seo/content-disposition-2026-08-02.json` (`manter`); cartão no hub `/conteudos/` e esquema do diretório; sitemaps pelo gerador oficial (`close_graph`); `data/organic/sitemap-hygiene.json`; contrato de consultas de medições (três intenções novas com dono único e dois conflitos encerrados) com o hash refixado no mapa de decisão do comprador; nota de governança do `noindex`; matriz de disposição; censo de `test_search_metadata.py` (264 indexáveis).

O gerador de sitemaps também alinhou o `lastmod` da home e de `/profissionais/` à data que as páginas já declaravam (30/11); a divergência existia na main.

## Medição

Search Console por página, em janelas de 7 e 28 dias depois da indexação: impressões e posição de cada guia liberado e da página dona vizinha (`atraso-pagamento-contrato-publico-suspender`, `medicao-por-evento-obra-publica`, `comprovacao-exequibilidade-proposta-obra`, pilar de orçamento). O guia se sustenta se ganhar impressões nas consultas da sua intenção sem que a vizinha perca posição nas dela. Visita, ação de intenção e pedido continuam medidos em separado.

## Rollback

Por URL: devolver `noindex,follow` ao guia, retirá-lo do hub e do sitemap, voltar a disposição para `noindex` e, nos três de medições, restaurar a linha `RETAIN_NOINDEX` do contrato de consultas. Não há mudança de rota, canônica de terceiros, redirecionamento ou dado de lead.
