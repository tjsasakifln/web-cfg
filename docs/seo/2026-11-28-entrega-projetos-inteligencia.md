# Encaminhamento de projetos e pedidos de inteligência

**EXECUTE_NOW · INBOUND ENGINE.** As situações são de compra, não novas famílias. O visitante precisa distinguir elaboração, revisão, compatibilização e coordenação, ou descrever uma pesquisa sob encomenda sem que o formulário assuma uma demanda anterior. As alavancas são confiança, distribuição e qualidade do contato. O comportamento é verificável antes da integração e na publicação. A evidência de exposição e oportunidades só é comparável depois do rastreamento.

## Mudança delimitada

| Rota ou alcance | Evidência no SHA de base | Ação e prova verificável |
| --- | --- | --- |
| `/projetos/` e `/servicos/` | A diferença entre os trabalhos existia no texto, sem link contextual direto para cada oferta. Em Serviços o CTA adjacente era o de elaboração. | Links HTML dentro da pergunta e nos fragmentos de serviço existentes, para ofertas já canônicas. Nenhum novo destino, formulário ou evento. |
| `/projetos/coordenacao-multidisciplinar/` | Abria pelo mesmo problema da compra de compatibilização. No corpo já havia plano, responsabilidades, emissões e revisões. | Distinguir coordenação ao longo do trabalho de uma rodada entre peças existentes. Encaminhar à oferta de compatibilização quando for o caso. |
| `/projetos-complementares-engenharia/` | A abertura dizia organizar disciplinas. As duas pranchas demonstrativas já existiam, sem um caminho direto da abertura. | Explicar a elaboração e o pacote contratável. Vincular as duas pranchas, explicitamente demonstrativas, à própria seção da página. |
| `/inteligencia/acompanhamento/` | A abertura parecia pesquisa entre fornecedores. A amostra mostrava assinaturas e vigências, não acompanhamento ao longo do tempo. | Explicar linha de base e cortes comparados para quem vende ao setor público. Distinguir estudo, consulta autônoma no Radar e compras abertas. A prova existente ilustra somente a linha de base. |
| `/inteligencia/pesquisa-sob-encomenda/` | O CTA de contratar abria uma solicitação de proposta. A primeira tela não apresentava fonte, público e formatos de forma conjunta. | Chamar a conversão de proposta, explicitar origem documental e formatos previstos e mostrar uma análise pública como exemplo de método. Os dois formulários de inteligência conservam seus campos, finalidade e contexto nos canais diretos. |
| Captura existente de inteligência | Após Estruturas → contato → Inteligência, o FormData herdava o assunto do projeto e a página abria rolada no formulário. A reprodução foi confirmada por teclado e toque sem submeter nada. | Preservar jornada, assunto informado e evidência da própria rota. Conservar atribuição do primeiro toque e correlação sem transplantar o contexto técnico anterior. A contraprova usa o fluxo real de navegação e o gate de jornadas existente. |

Os metadados e dados estruturados continuam derivados das fontes proprietárias. O delta de sitemap registra datas de alteração material, sem trocar componentes, locs ou canônicas. Não há alteração nos preços, créditos, emissão, checkout, consentimento, `robots.txt`, regras de IA, exclusões, artigo e canário protegidos. A [#916](https://github.com/tjsasakifln/web-cfg/pull/916) já resolveu outras entradas e não foi reaplicada. O [censo](2026-11-28-censo-tecnico.md) não identificou lacuna que justificasse edição da política de indexação. O [mapa de intenções](2026-11-28-intencoes-catalogo.md) descreve a cobertura, a evidência de busca e as decisões de preservação.

## Triagem de PRs já abertas

Triagem antes da edição em 28/11 contra `main` e produção em `74f8b1e90`. Os heads e bases foram confrontados com o diff, threads e checks. A triagem não alterou essas PRs.

| PR | Disposição |
| --- | --- |
| #923, #856 | Mudanças no pipeline editorial de notícias. A #923 tinha CI em andamento e foi tratada como release concorrente possível, sem incorporar ou alterar sua automação. |
| #637 | Rascunho de uma mudança ampla de casca de setembro, com 33 arquivos. Não aborda a contaminação do formulário de inteligência. A navegação da base já tinha os caminhos principais verificados. |
| #635 | Rascunho de rótulos de oito exemplos antigos, com gates históricos reprovados. Não muda a oferta, a escolha de prova ou a captura das rotas em questão. Preservar rótulos e condições atuais. |
| #633, #696 | Reabilitação de outras landings B2G e evidência histórica do fluxo nos pilares, respectivamente. A primeira tinha gates históricos reprovados. Nenhuma contém a correção destas compras. |
| #600, #843, #863 | Protocolo separado de pesquisa de audiência, documentação de portfólio e reputação do marketplace. Nenhuma resolve as lacunas observadas. Não iniciar pesquisa com pessoas nem ampliar escopo. |
| #835, #845, #846, #621, #622, #623 | Dependências e workflows sem relação causal com as lacunas. Deixar como estão. |

## Verificação e reversão

Web e captação ficam em `web-cfg`, fatos e proveniência em `extra-cli`, oportunidade e resultados no Warmbly. Permanecem [ADR-STRAT-002](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md), [ADR-STRAT-004](../architecture/ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md) e [autoridade de runtime](../architecture/RUNTIME-AUTHORITY.md). Não há mudança de dados privados ou migração de armazenamento.

A aceitação exige build, contratos de link e metadados, HTML e caminhos de contato em desktop e celular, controles de privacidade e teste sintético no ambiente autorizado. Como o módulo de navegação é compartilhado, executar regressões de ETP, editor estrutural e Projetos Prontos sem compra ou emissão reais. Conferir execução real dos checks atuais e a sequência de estágio, qualificação, promoção e aceite em Netcup. Em produção, validar SHA, saúde, conteúdo, sitemaps e destinos, sem acionar envio. [Linha de base e comparação de 28 dias](2026-11-28-medicao-busca-e-contato.md).

O produtor de integridade recapturou o snapshot Git alcançável `d1348fe053905368272930c4d4df276c5932eab3` em uma árvore descartável. Das 23 entradas de hash verificadas, mudaram somente `script.js` e `sitemap.xml`. As 85 entradas históricas do manifesto foram preservadas e o checkpoint substituído foi acrescentado. Nenhuma aprovação editorial, hash de pilar ou proteção do canário foi atualizada. [Manifesto](../../data/bofu-dominance/frozen-specs/hashes.json).

Se houver regressão, reverter a unidade de mudança com seu derivado e novo registro de integridade e publicar pelo fluxo canônico. Para falha no aceite, seguir a recuperação documentada para a `main` atual em [Runbook Netcup](../../deploy/netcup/README.md). Não alterar a VPS manualmente.

Referências aplicadas em 28/11 para relações entre título, snippet, conteúdo efetivo e elegibilidade. [Títulos do Google](https://developers.google.com/search/docs/appearance/title-link) · [Snippets](https://developers.google.com/search/docs/appearance/snippet) · [Links rastreáveis](https://developers.google.com/search/docs/crawling-indexing/links-crawlable) · [Política de dados estruturados](https://developers.google.com/search/docs/appearance/structured-data/sd-policies) · [Mobile-first](https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing) · [PCA, editais e contratos no PNCP](https://www.gov.br/pncp/pt-br).
