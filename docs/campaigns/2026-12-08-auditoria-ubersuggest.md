# Auditoria Ubersuggest cruzada com a pesquisa Antares (08/12/2026)

Decisão: **EXECUTE_NOW** (pedido do fundador em 08/12/2026: aplicar e validar em
produção as melhorias de SEO apontadas pela integração com o MCP do Ubersuggest,
em cruzamento com o Antares). Frente executiva: aquisição orgânica.
Alavancas: **distribuição** (snippets inteiros na SERP, paginação sem
duplicidade) e **dados** (linha de base do Ubersuggest para medir o próximo
rastreamento). Tempo até evidência: HTML no deploy; nova auditoria do
Ubersuggest logo após o deploy; impressões e CTR por rota em D+28.

## Auditoria do site (Ubersuggest, 08/12/2026)

Rastreio de 411 URLs, 361 com resposta 200, nenhuma quebrada ou redirecionada.
Nota geral **82**. Sem erros de sitemap, SSL, título vazio ou duplicado, H1,
compressão, 4xx ou tempo de carga.

| Achado | URLs | Decisão |
|---|---|---|
| `page_allowed` (bloqueada para indexação) | 50 | **Mantido.** Todas são `noindex` ou `X-Robots-Tag` intencionais (aplicativos BIM/CAD/geoportal, área do cliente, conteúdos consolidados na matriz de disposição, `nurture/sair`). Nenhuma está nos sitemaps. |
| `duplicate_meta_descriptions` | 2 | **Corrigido.** `/noticias/contratos-publicos/pagina/N/` agora tem descrição própria com número da página e intervalo de datas. |
| `content_count_words` (181 palavras) | 1 | **Corrigido.** A página 2 ganhou o parágrafo do intervalo de notícias e do que cada notícia contém. |
| `title_short` | 3 | **Corrigido**: política editorial, termos de uso e solicitar proposta. |
| `title_long` (> 65 caracteres) | 86 | **Corrigido na origem para 21**: as 13 notícias (o renderizador só acrescenta a marca quando o título inteiro cabe em 65 caracteres) e 8 páginas estáticas acima de 74 caracteres ou com a marca empurrando o assunto para o corte. Os demais têm 66 a 72 caracteres, cabem em cerca de 600 px e não foram reescritos: os snippets reescritos em 05/12 (#960) estão em medição até D+28. |
| `seo_non_friendly_url`, `seo_friendly_url_relative_length_check` | 21 + 1 | **Mantido.** Mudar URL exige decisão MIGRATE/REDIRECT por URL; o ganho não paga o risco. |

Ficaram fora deste PR: o título da análise `reajuste-incc-coluna-35-...` (91
caracteres) passa por revisão editorial humana do overlay; os termos e o aviso
de privacidade do diagnóstico B2G são páginas legais; `matriz-de-riscos-...`
está presa ao gerador do cluster de orçamento.

## Cruzamento com a pesquisa Antares (volume Brasil, pt)

| Grupo (guia) | Volume/mês | Dificuldade SEO | Situação |
|---|---|---|---|
| fossa séptica | 33.100 | 36 | publicado em 07/12 |
| traço de concreto | 3.600 | 8 | publicado em 07/12 |
| projeto estrutural | 3.600 | 10 | publicado em 07/12 |
| sondagem SPT | 2.400 | 12 | publicado em 07/12 |
| fundação de casa | 1.000 | 15 | publicado em 07/12 |
| como dimensionar disjuntor | 390 | 21 | publicado em 07/12 |
| habite-se | 18.100 | 41 | próximo lote (depende de regra municipal) |
| aterramento elétrico | 4.400 | 12 | próximo lote: maior volume por dificuldade |

Título, H1 e descrição dos seis guias já contêm a consulta principal; nenhum
ajuste foi necessário. Visibilidade atual (Ubersuggest): autoridade 14, 96
domínios de referência, 12 palavras-chave ranqueadas, melhor posição 13
("relatorio fotografico de vistoria", 320/mês).

## Tarefa do visitante e hipótese

Quem chega pela busca vê o assunto inteiro no título e uma descrição que
corresponde à página. Hipótese: snippets sem corte e paginação sem
duplicidade sobem o CTR das rotas afetadas e a nota do Ubersuggest.

## Dados, gates, analytics e rollback

- Dono dos dados das notícias: snapshot do runtime `contract-news`
  (`runtime/contract-news/render.mjs`); nenhum contrato de dados alterado.
- Gates: `npm run inbound:gates` ok; testes de notícias, demonstrativos,
  metadados de busca, solução integral e paridade visível passam;
  `render_project_pages.py --check` ok.
- Analytics: nenhum evento alterado. Medir com nova auditoria do Ubersuggest
  (nota, `title_long`, `duplicate_meta_descriptions`) e CTR por rota no Search
  Console em D+28.
- Rollback: reverter o merge. Nenhuma URL, canonical, robots, preço ou
  formulário alterados.

ADR afetada: nenhuma fronteira cruzada (ADR-STRAT-002 superfície única;
família editorial e comercial existentes).

## Resultado em produção (09/12/2026)

Merge do #988 em 08/12 (`38fca6216`). O primeiro release falhou no gate de
evidência de execução, que leu como `None` o passo de exportação já concluído
com sucesso; a reexecução dos jobs que falharam passou e promoveu o pacote
(run 48078411979).

Conferido no HTML ao vivo: títulos novos das oito páginas estáticas;
descrição própria e parágrafo `news-page-range` na página 2 das notícias;
títulos de notícia acima de 65 caracteres sem o sufixo da marca.

Reauditoria do Ubersuggest com recrawl, 415 URLs rastreadas:

| Item | 08/12 | 09/12 |
|---|---|---|
| Nota geral | 82 | 83 |
| `duplicate_meta_descriptions` | 2 | 0 |
| `content_count_words` | 1 | 0 |
| `title_short` | 3 | 0 |
| `title_long` | 86 | 80 |
| `page_allowed` (noindex intencional) | 50 | 50 |
| `seo_non_friendly_url` + comprimento | 21 + 1 | 21 + 1 |

`title_long` segue alto porque o Ubersuggest marca todo título acima de 65
caracteres: os títulos editoriais das notícias passam desse limite mesmo sem
a marca, e os títulos de 66 a 72 caracteres ficaram fora deste lote, assim
como a análise de reajuste INCC, as páginas jurídicas do B2G e a matriz de
riscos. Próxima leitura: CTR por rota no Search Console em D+28 (05/01/2027).
