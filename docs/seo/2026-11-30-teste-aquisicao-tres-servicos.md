# Teste de aquisição para três situações de compra

**Decisão:** `EXECUTE_NOW` para editar três URLs existentes, `VALIDATE` para a resposta comercial. **Frente:** Inbound Engine. **Alavancas:** distribuição, confiança e receita. Primeira evidência em 14 dias completos depois da publicação. Leitura comercial em 28 dias, com registro de limitações. Sem custo novo, nova URL, novos termos de venda ou redução do portfólio.

## O que cada página deve alcançar

| URL canônica | Consulta de contratação a testar, não volume demonstrado | Decisão que a página facilita | Passagem contextual existente |
| --- | --- | --- | --- |
| `/projetos/estruturas/` | Contratar projeto estrutural, proposta de projeto estrutural e fundações | Definir fase, local e peças entregues para obra nova ou intervenção | Hub `/projetos/` |
| `/inspecao-diagnostico-edificacoes/` | Contratar inspeção predial ou laudo técnico para um problema na edificação | Registrar situação e finalidade para delimitar vistoria e documento | Guia `/conteudos/laudo-de-reforma/` |
| `/revisao-tecnica-projetos-engenharia/` | Contratar revisão técnica ou conferência de projeto recebido | Decidir o que pode avançar e o que precisa ser corrigido | Guia `/conteudos/revisao-compatibilizacao-ou-elaboracao-projetos/` |

Os termos são hipóteses coerentes com o [mapa de intenções](2026-11-28-intencoes-catalogo.md). A primeira rota é uma amostra de projetos, não um recorte da capacidade da empresa. A inspeção não substitui assistência pericial, laudo de avaliação nem plano de reforma. A revisão de uma peça não toma a rota de compatibilização ou a de quantitativos e orçamento. O catálogo, as páginas vizinhas, os links de navegação e o B2G continuam disponíveis.

**Descoberta:** títulos, descrições e links HTML no contexto da decisão procuram tráfego com intenção de contratar. **Conversão:** a primeira leitura esclarece o que a pessoa recebe e o que informar. As provas são existentes ou explicitamente ilustrativas. Um exemplo não é caso de cliente. Formulário, contato direto e identificadores existentes foram mantidos.

## Como ler o resultado no registro interno existente

1. **D0 após promoção:** registrar data e SHA servido. Conferir 3/3 rotas no sitemap, canônicas próprias e caminho até o formulário no celular e desktop, sem enviar um pedido real. Anotar outros deploys e o último rastreamento visível. Salvar, no registro interno, os 28 dias completos anteriores do Search Console por URL exata. A linha de base não é o total do site. Quando a publicação não for imediata, renovar a janela sem apagar a observação inicial.
2. **D+14:** para as três rotas, comparar os primeiros 14 dias completos que o Search Console já finalizou com os 14 anteriores ao D0. Anotar data da janela, situação de indexação, último rastreamento visível e totais da página. Separar consultas **observáveis** em contratação, informativas e ambíguas. Uma consulta omitida fica desconhecida, e não zero. Se o Google ainda não rastreou o conteúdo novo ou o período não está completo, registrar evidência insuficiente e a data da próxima leitura. Não há promessa de ranking ou de data de rastreamento.
3. **D+28:** comparar janelas de 28 dias completos. Por demanda, reconciliar pedido recebido, qualificação humana, proposta e sinal no registro comercial existente. Separar formulário, WhatsApp e e-mail. Usar `landing_page`, `origem`, família do CTA e fonte existentes quando disponíveis. No contato direto, usar contexto da conversa se confirmado e deixar a origem como desconhecida no restante. Contabilizar uma vez por demanda, excluir QA e não atribuir consulta individual a um contato. Clique em WhatsApp, e-mail ou formulário não é pedido recebido.
4. **Decisão:** se as consultas de contratação seguem sem exposição após rastreamento, testar outro título/ligação contextual ou distribuição em página existente. Com entrada aderente e nenhum pedido, investigar prova e caminho de contato. Com pedidos sem proposta ou sinal, investigar escopo, resposta e condições comerciais. Se a amostra for pequena, manter os contadores absolutos e repetir a observação. Não declarar ganho causal em comparação antes/depois, nem priorizar oferta sem sinal, margem e repetição independentes.

Campos mínimos por rota e período: datas, estado de rastreamento, impressões e cliques da página, impressões e cliques das consultas de contratação expostas, pedidos recebidos por canal, qualificados, propostas, sinais e limitações. Uma demanda vinda por dois canais é uma só. Identificadores, dados de clientes, valores recebidos e a linha de base analítica ficam no registro privado.

## Responsabilidade e recuperação

`web-cfg` mantém HTML e captura com origem `CONFENGE_WEB`. Comercial verifica qualificação, proposta e dinheiro no seu registro existente. Não se cria CRM, formulário adicional, novo evento ou automação de envio. São aplicáveis as [ADR-STRAT-002](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md) e [ADR-STRAT-004](../architecture/ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md). Não se alteram a autoridade, o runtime, os dados ou a configuração de produção.

Verificações: fonte e HTML gerado, canônicas e metadados, links editoriais, rótulo da amostra, captura e navegação. Uso repetido aproveita as mesmas páginas e a leitura de coortes, sem abrir uma rota por termo. Se o caminho de contato ou a canônica regredir, reverter este PR e conferir as três rotas no próximo artefato canônico. A reversão não altera solicitações já registradas.
