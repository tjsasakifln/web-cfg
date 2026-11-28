# Linha de base de busca e contato da CONFENGE

Evidência observada em 28/11/2026 com `main` e Netcup em `74f8b1e909e0294b30ff56cbb6de1a642ef30db0`. A entrega anterior foi [aceita às 08h54 BRT](https://github.com/tjsasakifln/web-cfg/actions/runs/46132795484). O censo atual está em [Censo de indexabilidade](2026-11-28-censo-tecnico.md). Os dados abaixo são agregados e verificações pontuais de URLs públicas, sem arquivos privados, identificadores pessoais ou exportações brutas.

## Exposição própria antes desta entrega

A sessão autorizada do [Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=sc-domain%3Aconfenge.com.br) mostrou **92 cliques e 4.818 impressões**, CTR de **1,91%** (cliques/impressões) e posição média de **6,4**. São 28 dias completos, de **28/10 a 24/11/2026**, tipo Web por texto, todos os países e dispositivos. A divisão por dispositivo reconcilia com o total.

| Dispositivo | Cliques | Impressões |
| --- | ---: | ---: |
| Computador | 80 | 3.908 |
| Celular | 12 | 905 |
| Tablet | 0 | 5 |

O [mapa de intenções](2026-11-28-intencoes-catalogo.md#cruzamento-prioritário-do-search-console) cruza a exposição com consultas por URL exata. A tabela de consultas omite termos e a agregação por URL não substitui o total da propriedade. Os resultados não estimam demanda, não são um recorte exclusivamente brasileiro e não isolam a entrega anterior. A janela de [20/10 a 16/11](2026-11-18-search-performance.md) continua somente como histórico. O conector reconheceu a propriedade, mas não pôde ler os relatórios pelo limite do plano. A sessão direta forneceu a evidência sem mudar contas ou permissões.

## Cobertura efetivamente observada no Google

No [relatório de páginas](https://search.google.com/search-console/index?resource_id=sc-domain%3Aconfenge.com.br), a última atualização era **22/11/2026**, anterior à publicação tomada como base. Entre as páginas conhecidas, o Google informava **138 indexadas e 328 não indexadas**. O recorte de todas as enviadas informava **129 indexadas e 37 não indexadas**. Esses denominadores são do relatório, não do inventário de URLs servido em 28/11.

| Estado de não indexação | Conhecidas | Enviadas |
| --- | ---: | ---: |
| Excluída por `noindex` | 126 | 4 |
| Alternativa com canônica adequada | 87 | — |
| Rastreada, não indexada | 66 | 10 |
| Detectada, não indexada | 23 | 23 |
| Não encontrada (404) | 12 | — |
| Com redirecionamento | 12 | — |
| Cópia sem canônica declarada | 1 | — |
| Bloqueada por robots | 1 | — |

`—` significa que o relatório não mostrou essa linha no recorte. O [relatório de sitemaps](https://search.google.com/search-console/sitemaps?resource_id=sc-domain%3Aconfenge.com.br) marcava quatro entradas como processadas. O índice e o mapa principal mostravam 253 e 191 páginas encontradas, ambos lidos em 27/11. Os mapas permanente e recente de notícias mostravam 7 e 2, lidos em 26/11. As entradas se sobrepõem e as contagens não são estados de indexação. O mapa permanente ao vivo já trazia nove URLs, em outro corte. Nenhuma validação existente foi repetida e nenhuma solicitação de indexação foi enviada.

Inspeção de 12 URLs em 28/11, com a hora conforme exibida pelo Search Console. O Googlebot registrado foi Smartphone onde havia último rastreamento. `Própria` significa que o Google apresentou a URL inspecionada como canônica escolhida.

| Rota | Estado na inspeção | Último rastreamento | Canônica Google |
| --- | --- | --- | --- |
| `/projetos/` | Detectada, não indexada | N/D | N/D |
| `/inteligencia/` | Excluída por `noindex` na cópia rastreada | 13/09, 23:20:15 | Própria |
| `/inteligencia/acompanhamento/` | Indexada | 23/11, 01:44:29 | Própria |
| `/inteligencia/pesquisa-sob-encomenda/` | Indexada | 21/11, 22:58:33 | Própria |
| `/inteligencia/mercados/` | Indexada | 18/10, 20:06:19 | Própria |
| `/projetos-complementares-engenharia/` | Indexada | 24/11, 12:58:28 | Própria |
| `/compatibilizacao-projetos-engenharia/` | Indexada | 21/11, 20:58:27 | Própria |
| `/revisao-tecnica-projetos-engenharia/` | Indexada | 03/11, 14:40:56 | Própria |
| `/medicoes-glosas-obras-publicas/` | Indexada | 21/11, 21:07:52 | Própria |
| `/avaliacao-imoveis-urbanos/` | Indexada | 13/11, 06:37:56 | Própria |
| `/ferramentas/radar-mercado-publico/` | Detectada, não indexada | N/D | N/D |
| `/ferramentas/analise-de-viga-continua/` | Detectada, não indexada | N/D | N/D |

O HTML atual de `/inteligencia/` é tecnicamente elegível. A inspeção ainda se refere à cópia de setembro. O mesmo cuidado vale para as quatro exclusões por `noindex` no relatório de páginas enviadas. O relatório de experiência não apresentava dados de campo de Core Web Vitals móvel ou desktop. A verificação de renderização desta entrega é de laboratório, não substitui essa lacuna. [Relatório de páginas](https://support.google.com/webmasters/answer/7440203?hl=pt-BR) · [Inspeção de URL](https://support.google.com/webmasters/answer/9012289?hl=pt-BR).

## Comparação após observar o novo rastreamento

1. Registrar por URL canônica o SHA publicado, horário de aceite e o primeiro rastreamento que o Search Console confirme ter ocorrido após a publicação. Guardar a data exibida e o estado de indexação e da canônica. Se não houver rastreio confirmado, qualquer comparação provisória é pós-publicação. Se a canônica divergir, analisar a atribuição antes de comparar.
2. Para uma URL com dia de novo rastreamento `D`, comparar `D-28…D-1` com `D+1…D+28`. Usar dias completos na data do relatório de desempenho, excluindo `D` e esperando dados finais. Comparar em nível de URL no mesmo tipo Web, país e dispositivo. Para uma leitura conjunta, usar um dia de corte comum depois dos rastreios do conjunto e registrar a diferença de timing. O recorte acima é uma referência disponível, não substitui a janela `D-28…D-1` se as datas não coincidirem.
3. Guardar a mesma definição de propriedade, rota, segmentos e exclusão de testes. Separar série da propriedade, série por URL e cruzamento consulta × URL. Registrar novas publicações concorrentes, exposição, posição, país e dispositivo. Ausência de linha e baixa amostra são inconclusivas. Não usar janela em aberto, posição média isolada, sitemap ou `site:` como prova.
4. Reconciliar somente sinais existentes que possam ser ligados sem dados pessoais. Comparar separadamente a entrada de busca e cada etapa abaixo. Usar `CONFENGE_WEB` e a atribuição disponível para agregados, sem inferir que um clique individual do Search Console corresponde a um contato. Não introduzir evento, carteira ou ferramenta de análise. Estado não exposto ou não conciliado permanece **não observado**.

| Etapa | Sinal existente e interpretação |
| --- | --- |
| Busca orgânica | Cliques no Search Console. Impressões, CTR e posição são contexto, não conversões. |
| Uso de ferramenta | `tool_start`, `tool_complete` ou passos instrumentados da ferramenta quando existentes. `tool_view` é visita. `cta_click` com `tool_action` não prova uso concluído nem intenção de contratar. |
| Intenção de contato | `cta_click` com destino formulário, WhatsApp, e-mail ou telefone. `content_to_service` é navegação. Não somar sinais duplicados da mesma ação. `lead_form_submit` é tentativa. |
| Contato confirmado | `lead_persisted` ou recibo de servidor correlacionado, deduplicado conforme o contrato existente. Um canal direto só conta como confirmado se houver observação de contato no sistema responsável. |
| Oportunidade qualificada | `qualified` observado pelo Warmbly, sem inferência a partir de lead ou visita. |
| Proposta | `proposal` observado pelo Warmbly. |
| Contrato | `won` com evidência comercial adequada. Não é proposta nem valor recebido. |
| Recebido | Confirmação financeira existente do sistema responsável, separada da contratação. Sem evidência conciliada nesta medição. |

Não há linha de base produtiva confirmada nesta entrega para as etapas de uso, contato ou receita. O teste sintético valida comportamento e fica fora da análise. Não se leu carteira nem se enviaram mensagens ou formulários em produção. [Contrato de eventos](../../netlify/functions/lib/event-registry.json) · [Contrato de funil](../../data/revops/closed-loop-funnel.v1.json) · [Metodologia de agregação do Google](https://support.google.com/webmasters/answer/17011364?hl=pt-BR).
