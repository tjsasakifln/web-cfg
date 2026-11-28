# Censo de indexabilidade pública da CONFENGE

**Decisão operacional.** Preservar a política vigente e as exclusões intencionais. Nenhuma URL elegível apresentou lacuna de sitemap, rastreio, canônica, conteúdo HTML ou links internos. O achado de legado abaixo fica fora desta publicação. Este censo não mede tráfego, confirma indexação nem autoriza pedidos de rastreamento.

## Escopo e resultados

Medição de 28/11/2026, das 15h58m22 às 15h59m31 BRT, em `confenge.com.br`, no perfil `netcup-production`, SHA `74f8b1e909e0294b30ff56cbb6de1a642ef30db0`. O SHA foi conferido antes e depois. A #920 é referência metodológica histórica em `3dd1943c`, quando observou 261 URLs nos seis conjuntos. [Publicação anterior aceita](https://github.com/tjsasakifln/web-cfg/actions/runs/46132795484) · [PR #920](https://github.com/tjsasakifln/web-cfg/pull/920).

O inventário exportado pelo CI tem 373 caminhos `index.html` ou documentos aninhados explicitamente registrados. Somam-se cinco HTML de raiz e 11 documentos encontrados no diretório da ZIP pública exata do workflow, dos quais dez workbenches BIM e um frame CAD. Foram lidos os nomes no diretório ZIP, sem baixar o conteúdo do pacote. São 389 documentos no pacote, incluindo o shell estático substituído pelo arquivo dinâmico de notícias, mais rotas de runtime, aliases finitos, retiradas e amostras de variantes. Não se contam ativos binários, APIs, áreas autenticadas, todas as combinações de query string ou URLs inventadas em massa como páginas.

A [matriz sanitizada por rota](2026-11-28-censo-publico-74f8b1e90.json) conserva fonte, família técnica, estado observado, data e evidência pública de descoberta. O [mapa de intenções](2026-11-28-intencoes-catalogo.md) liga as famílias a trabalho, perfil, prova e próximo passo. O [registro de medição](2026-11-28-medicao-busca-e-contato.md) separa o censo dos estados do Search Console.

| Estado observado e mutuamente exclusivo | Caminhos |
| --- | ---: |
| Tecnicamente elegíveis, canônica própria sem query | 262 |
| `noindex` ativo, fora dos mapas anunciados | 140 |
| Redirecionamento HTTP | 25 |
| `410 Gone` | 43 |
| `404 Not Found` | 5 |
| `403` do diretório do frame CAD, não sua porta de acesso | 1 |
| Shell operacional `200` bloqueado em robots | 1 |
| Variantes `200` com canônica para a URL-base oficial | 3 |
| **Total de caminhos e amostras** | **480** |

Os seis `urlset` ativos anunciaram 253 páginas estáticas e nove de notícias (hub e oito artigos). Foram 191 no sitemap principal, quatro no editorial, dez no de inteligência, duas no de análises, 46 no de planilhas e nove no de notícias. As 262 URLs distintas responderam `200` direto no endereço oficial, tinham canônica própria única, não estavam bloqueadas para Googlebot nem tinham `noindex` efetivo e retornaram conteúdo, sem sinal de soft 404 na amostra ou na heurística. Cada URL tinha ao menos uma âncora de outra página tecnicamente elegível e um caminho por links desde a home. `sitemap.txt` anuncia exatamente as 253 URLs estáticas. Cada um dos cinco XML estáticos coincidiu byte a byte com o arquivo no SHA. Os cinco mais o mapa de notícias mantiveram o mesmo hash antes/depois. Nenhuma rota marcada `RETAIN_NOINDEX` na matriz histórica foi observada indexável. [Índice publicado](https://confenge.com.br/sitemap-index.xml) · [Mapa de notícias publicado](https://confenge.com.br/noticias/contratos-publicos/sitemap.xml) · [Robots publicado](https://confenge.com.br/robots.txt).

Os catálogos reconciliaram, após deduplicar âncoras e parâmetros, 61 destinos de ferramentas (50 elegíveis e 11 utilitários noindex), oito páginas institucionais de serviços elegíveis, 20 hubs (18 elegíveis e dois noindex), 32 destinos comerciais canônicos e 33 destinos principais do mapa de compras, além de 13 pilares da matriz BOFU. Cada destino já existia no pacote exato ou em um sitemap ativo. São recortes sobrepostos, não parcelas somáveis. Na matriz individual, `família` usa a precedência rota exata/prefixo mais longo da autoridade em `data/organic/public-family-registry.json`. `perfil_gate` é o perfil técnico do gate, não uma declaração do público/comprador. As fontes são `data/site/tool-showcase.json`, `data/services/institutional-service-pages.v1.json`, `data/site/public-ia-map.json`, `data/site/canonical-destination-map.v1.json`, `data/bofu-dominance/core/purchase-route-map.v1.json`, `data/organic/bofu-intent-matrix.json` e `data/organic/noindex-governance-registry.json` no SHA de referência.

## Regras dinâmicas e exclusões

| Classe | Regra observada e amostra |
| --- | --- |
| Notícias | O snapshot atestado do runtime define quais slugs existem. O mapa permanente tem hub e artigos válidos. A página 1 é um alias `308` do hub. Como o snapshot tinha oito artigos e a paginação é de 12, `pagina/2/`, uma página distante e slug inexistente responderam `404`. O mapa recente `news-sitemap.xml` era um subconjunto de duas notícias, não um sétimo conjunto de URLs distintas. |
| Oportunidades | O overlay de produção decide publicação, não as fixtures no Git. O hub respondia `200 noindex`; slug inexistente `404`; fixtures retiradas declaradas `410`. O `sitemap-oportunidades.xml` era vazio e não pertencia ao índice ativo. O mapa de jurisprudência também era vazio e fora do índice. |
| Atribuição e interfaces | Query sintética UTM da medição, query sintética do Radar e alias estático `index.html` retornaram `200` com canônica limpa da página-base. A variação sem barra da ferramenta redirecionou para a canônica. Não se executou a busca do Radar. |
| Resultados individuais e sessão | O resultado CNPJ com token sintético inválido devolveu o shell `noindex`; não foi enviada consulta nem lido resultado autêntico. Os shells sem sessão de área do cliente e portal interno responderam `200 noindex`; não houve autenticação ou acesso a dados. `/ops/` está fora de aquisição e bloqueado em robots. |
| Utilitários incorporados | Os workbenches BIM, runtimes auxiliares e o frame CAD preservam `noindex`; as páginas de entrada elegíveis, como `/bim/` e `/cad/`, são as que aparecem nos mapas. `/cad/editor/` é apenas diretório de recursos (`403`), e o frame real é `/cad/editor/frame.htm` (`200 noindex`). |
| Legado | A regra pSEO antiga para o slug prefixado de Caxias do Sul ainda emite `301` quando tanto o alvo base quanto a amostra histórica `/engenharia/` retornam `404` real. Não há sitemap nem âncora interna detectada para o alias no censo. A amostra consta como `reject` em `seo/pseo-editorial-report.json`. Sem substituto equivalente ou autoridade de republicação demonstrada, preservar fora deste lote. Reavaliar se houver destino aprovado ou evidência de tráfego/backlink que justifique tratamento próprio. |

A comparação dos links usa `href` HTTP apontando ao grafo público, exclui `rel=nofollow`, conteúdo inerte e URLs externas e separa a trilha desde a home da indicação em sitemap. Robots foi avaliado com o classificador efetivo de Googlebot de #920, incluindo metatags e cada cabeçalho `X-Robots-Tag`. A requisição que simula o agente não vem de um endereço autenticado do Google. A heurística de conteúdo compara o HTML servido e não substitui o diagnóstico de soft 404 ou a canônica escolhida pelo Google. [Requisitos técnicos Google](https://developers.google.com/search/docs/essentials/technical?hl=pt-br) · [Links rastreáveis](https://developers.google.com/search/docs/crawling-indexing/links-crawlable?hl=pt-br) · [Canônicas](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls?hl=pt-br) · [Meta e cabeçalhos robots](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag?hl=pt-br) · [Sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap?hl=pt-br).

## Renderização e distinção de evidência

Chrome renderizou 14 rotas em desktop e em viewport móvel de 390 px (28 observações). Foram quatro páginas de projeto/revisão/compatibilização/elaboração, quatro de inteligência, três ferramentas prioritárias, o hub de notícias e dois workbenches deliberadamente excluídos. Todas tiveram `200`, H1 visível, texto principal, zero overflow horizontal e nenhum recurso interno HTTP 400 ou superior observado. É um recorte de integridade, não um teste de Core Web Vitals de campo, fluxo de captação ou toda a matriz de aparelhos. Não foram enviados lead, arquivo, evento analítico ou mensagem.

Passaram 109 testes locais nos módulos `scripts/organic/tests/test_sitemap_graph.py`, `scripts/organic/tests/test_contract_news_sitemap.py`, `tests/discovery/test_probe.py` e `tests/discovery/test_observatory.py`. São verificações de grafo, notícias e observação que não executam a indexação nem substituem os gates remotos do candidato.

Uma URL pode ser indicada por mapa ou link, ser rastreável pelas regras atuais e tecnicamente elegível sem constar no índice do Google. Qualquer conclusão sobre rastreamento real, última leitura, canônica escolhida ou presença no índice fica restrita à evidência separada de Search Console. Não houve alteração em sitemaps, `robots.txt`, exclusões, produção ou automações nesta frente de censo.
