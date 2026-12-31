# Oferta nacional de avaliação de imóveis urbanos

## Decisão e escopo

Decisão do fundador de 10/12/2026, **EXECUTE_NOW**. "Qualquer imóvel urbano no Brasil por R$599 incluindo Laudo e ART com entrega em 10 dias úteis." A agenda é confirmada via WhatsApp, onde são solicitados os documentos necessários. A página comunica prazo a partir do início confirmado, depois do recebimento da documentação. Antes do aceite, confirmar condições de campo, responsável e habilitação na jurisdição. Não afirmar aceitação automática por terceiros nem prometer preço variável, venda automática ou modalidade de vistoria.

**Atualização de preço, 23/12/2026, EXECUTE_NOW.** O fundador reajustou o valor de R$ 599 para **R$ 899 por imóvel**. Laudo e ART incluídos, prazo de 10 dias úteis, cobertura nacional e agenda pelo WhatsApp seguem iguais. O reajuste não altera o relatório de licitações, que é outra oferta e continua em R$ 599, nem valida margem ou autoriza checkout.

**Entrega em 24 horas, 29/12/2026, EXECUTE_NOW.** O fundador autorizou uma segunda opção de prazo, em todo o Brasil: laudo e ART em 24 horas pelo dobro do preço publicado, **R$ 1.798 por imóvel**. Os R$ 899 em 10 dias úteis continuam. As 24 horas contam a partir da confirmação da agenda, dos documentos completos e da vistoria realizada, quando necessária. Hipótese: quem tem prazo correndo paga pela rapidez e hoje desiste ao ler 10 dias úteis. Tempo até a evidência: 28 dias, pelos contatos que pedem a opção. Alavanca: receita. Margem segue não validada.

**Compra online, 29/12/2026, EXECUTE_NOW.** O fundador autorizou a compra do laudo de ponta a ponta no site, com pagamento pelo Mercado Pago, como nos projetos. A página cobra pela oferta versionada em `data/commercial/urban-property-valuation-checkout.v1.json`; preço, condições e estado do pagamento vêm do servidor. As 24 horas contam dos documentos completos e da vistoria, quando necessária, e cada envio é conferido em até um dia útil. Os guias passam a levar à compra. Hipótese: quem tem prazo correndo compra sem esperar conversa. Evidência em 28 dias, por pedidos iniciados e pagos. Reversão: `buyable` e `checkout_authorized` em `false`, regenerar a página e promover. Margem segue não validada. Esta decisão substitui, abaixo, o que descreve a rota como sem compra.

- Frente Inbound Engine, com distribuição e receita como alavancas. A oportunidade qualificada é de `property_valuation`, com imóvel urbano, município, finalidade e condições de agenda reconhecidas. Abrir o WhatsApp não é oportunidade recebida.
- A rota comercial permanece `/avaliacao-imoveis-urbanos/`. O destaque na home e no diretório leva a ela. Os guias respondem a decisões distintas e não publicam novamente a oferta. Não há rotas clonadas por município nem mudança nas rotas B2G.
- O registro versionado `data/commercial/urban-property-valuation-public-price.v1.json` autoriza exibição e proposta manual. O catálogo permanece fixado na mesma revisão, sem publicar preço ou SLA nem validar margem. Esta rota autoriza exclusivamente o laudo com ART. Não há compra no site. Warmbly continua dono da proposta, faturamento e resultado.
- A mensagem inicial contém tipo de imóvel, município/UF, finalidade e origem. Não pede dados pessoais ou anexos. O evento `whatsapp_click` mede a abertura. Documentos são orientados na conversa, fora de analytics.

## Cobertura de busca

Ubersuggest, Brasil, português, 10/12/2026. Volumes mensais estimados e dificuldade (SD) de `keyword_suggestions` e `match_keywords`; não somar sinônimos. Os resultados para "laudo de avaliação de imóvel" e "modelo de laudo" exibiam vários PDFs de referência, enquanto "avaliação de imóveis" misturava guias, comparadores e prestadores. Por isso, há uma página de contratação e dois guias com resultados úteis por si mesmos.

| Intenção | Termos representativos (volume / SD) | Resposta |
| --- | --- | --- |
| Contratar avaliação | avaliação de imóveis (4.400 / 34), avaliação imobiliária (390 / 26), avaliação de imóveis urbanos (90 / 22), empresas de avaliação de imóveis (170 / 6) | `/avaliacao-imoveis-urbanos/`, escopo, preço, prazo, cobertura e agenda |
| Obter laudo ou profissional | laudo avaliação de imóveis (1.600 / 9), laudo de avaliação de imóvel (1.300 / 10), laudos de avaliação de imóveis (1.000 / 13), perito em avaliação de imóveis (880 / 13), laudo de avaliação imobiliária (110 / 7), laudo técnico de avaliação de imóveis (70 / 8) | Rota comercial, com entregáveis, responsabilidade e distinção entre contratação particular e assistência em perícia |
| Custo e contratação online | avaliação de imóveis valor (140 / 24), tabela de preço de avaliação de imóveis (140 / 23), quanto custa um laudo de avaliação de imóvel (50 / 19), avaliação de imóveis online (320 / 34) | Preço fixo em destaque, início do prazo, WhatsApp e condições de vistoria. Não anunciar avaliação gratuita ou vistoria remota como padrão |
| Modelo e documentos | modelo de laudo de avaliação de imóveis (390 / 12), modelo laudo de avaliação de imóvel Word (320 / 10), laudo de avaliação de imóvel simples PDF (210 / 16), modelo de laudo de avaliação de imóvel urbano (90 / 11) | `/conteudos/modelo-laudo-avaliacao-imovel/`, tabela comentada e roteiro Word/PDF intencionalmente sem conclusão nem assinatura |
| Venda e método | avaliação de imóveis para venda (480 / 28), como fazer avaliação de imóveis (260 / 15), métodos de avaliação de imóveis (110 / 12), laudo de avaliação de imóvel para venda (50 / 27) | `/conteudos/como-avaliar-imovel-para-venda/`, referências, exemplo calculado, critérios por tipo e limites do preço por m² |
| Quem pode fazer e qual documento | quem faz avaliação de imóveis (170 / 19), quem pode emitir laudo de avaliação de imóveis (140 / 16), corretor pode fazer avaliação de imóveis (90 / 9), avaliação de imóveis NBR (210 / 17) | `/conteudos/ptam-ou-laudo-de-avaliacao/` e FAQ da rota comercial, sem confundir ART, PTAM, RRT ou exigência de destinatário |
| Uso específico | laudo para inventário (20 / 18), laudo para locação (40 / 17), e consultas de partilha, desapropriação, financiamento e garantia | Seções na rota comercial e instruções no guia de modelo. O destinatário define o que aceita |
| Ferramenta para amostras | avaliação de imóveis por inferência estatística (70 / 16), software avaliação de imóveis (70 / 36) | `/avaliacao-imoveis-urbanos/inferencia/`, ferramenta separada e ligada aos guias sem substituir o laudo |

Consultas com cidade são atendidas pela página nacional, sem fingir sede local. Curso, credenciamento bancário, avaliação rural, estimativa gratuita, produtos de terceiros e busca por um laudo particular publicado não são a compra anunciada. A comparação entre estimativa e laudo atende a dúvida pertinente sem alterar a oferta.

## Publicação, medição e reversão

O rastreamento Ubersuggest por URL confirmou 100/100, zero questões e uma página rastreada para a canônica e o guia PTAM antes da mudança. A ferramenta Modela Pro marcou 91/100 por título longo, tratado separadamente na PR #992. A rota comercial não retornou termos ranqueados no relatório de palavras da URL no Brasil. Isso não comprova desindexação. A auditoria técnica se repete nas rotas publicadas após a promoção e é separada de posição no Google.

Evidência imediata no HTML de produção: canônica e resposta 200, indexabilidade, sitemap, H1, descrição, estrutura de laudo e ART, mensagem contextual, links de navegação, guia Word/PDF e ausência de checkout. Em D+28, comparar consultas, impressões, cliques e posição por URL no Search Console. Confrontar os cliques no WhatsApp com oportunidades efetivamente qualificadas. Revisar o tempo de trabalho, desembolso de registro e campo e margem em casos reais antes de escalar a oferta.

Fronteiras preservadas em ADR-STRAT-002 e ADR-STRAT-004, sem runtime, nova marca ou novo sistema comercial. Reversão pelo revert desta entrega e promoção regular no Netcup. A URL da avaliação e os percursos existentes permanecem estáveis.
