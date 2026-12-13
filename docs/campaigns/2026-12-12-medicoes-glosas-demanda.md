# Medições e glosas: tráfego orgânico que vira pedido de atendimento

**Data:** 12/12/2026 · **Estado:** EXECUTE_NOW (P1) · **Frente:** distribuição orgânica e conversão
**Alavancas:** distribuição, dados e cliente · **Tempo até a evidência:** 7 dias para o snippet, 28 para decidir
**ADR afetada:** nenhuma. A mudança não cruza fronteira: só metadados e abertura de uma página existente, mais um bloco de agregação sem dado pessoal.

## Tarefa do visitante e hipótese

- **Visitante:** empresa contratada em obra pública que teve serviço glosado ou pagamento retido e precisa decidir se contesta, e com qual documento.
- **Hipótese de aquisição:** o título "Glosa de medição em obra pública" não usa o termo das buscas. Com "glosa de pagamento" no título e uma descrição que define glosa e promete a contestação item a item, o CTR na mesma faixa de posição sobe.
- **Hipótese de conversão:** quem chega da busca sabe na primeira tela quais casos são atendidos e o que separar. Por isso mais visitas viram WhatsApp ou formulário com caso concreto.

## Evidência da escolha (Search Console, leitura de 12/12/2026)

Propriedade `sc-domain:confenge.com.br`, pesquisa Web, dados finais. O último dia final disponível é 10/12/2026.

| Janela | Site: impressões | Site: cliques | Brasil: impressões / cliques |
|---|---:|---:|---:|
| 28 dias (13/11–10/12) | 12.705 | 269 | 12.042 / 264 |
| 7 dias (04/12–10/12) | 5.544 | 110 | 5.242 / 107 |
| 28 dias anteriores (16/10–12/11) | 3.148 | 92 | 3.058 / 90 |

**Limite do filtro de país.** No corte por página, a API devolve só 2.180 das 13.038 impressões quando se filtra Brasil. O Brasil soma 95% do total do site, então a leitura por página e por consulta usa os dados sem filtro.

`/medicoes-glosas-obras-publicas/`:

| Janela | Impressões | Cliques | CTR | Posição |
|---|---:|---:|---:|---:|
| 28 dias anteriores | 280 | 2 | 0,7% | 4,6 |
| 28 dias | 340 | 6 | 1,8% | 6,1 |
| 7 dias | 118 | 1 | 0,8% | 6,1 |

Consultas visíveis que caem na página nos 28 dias somam só 25 das 340 impressões; o restante o Google não identifica.

| Consulta | Impressões | Cliques | Posição | Grupo |
|---|---:|---:|---:|---|
| glosa de pagamento | 14 | 0 | 9,1 | dúvida técnica com tarefa de contestação |
| medições de obras | 9 | 0 | 40,0 | dúvida técnica |
| medição de obra para pagamento | 1 | 0 | 44,0 | dúvida técnica |
| o que é glosa de pagamento | 1 | 0 | 29,0 | dúvida técnica |

Ubersuggest (Brasil, pt): "o que é glosa de pagamento", 260 buscas por mês; "glosa de pagamento", 40; "medição de obra pública", 10.

**Por que esta página e não outra.** As consultas visíveis do site foram separadas em quatro grupos:

| Grupo | Impressões | Cliques |
|---|---:|---:|
| Marca ("confenge") | 264 | 27 |
| Ferramenta (DWG, IFC, calculadoras, planilhas) | 551 | 15 |
| Dúvida técnica | 1.358 | 4 |
| Intenção de contratar | 75 | 0 |

Nenhuma consulta de contratação visível teve clique. As maiores foram "terceirização sst" (9 impressões, posição 18), "perícia de engenharia de condomínio" (8, posição 40) e "consultoria de engenharia para condomínios" (4, posição 65). Nenhuma outra página de serviço tem intenção mais clara e posição melhor que medições: é uma página de serviço com preço e prazo publicados, na posição 6. Os cliques no `/cad/` (59) e no guia de SINAPI (10) são procura por ferramenta e por dúvida técnica e não entram como procura por consultoria.

**Diagnóstico.** A página indexa, tem canônica própria e aparece na primeira página, mas com CTR de 1,8% contra 4% esperado na posição 6 (`data/organic/serp-ctr-config.json`). O irmão `/conteudos/glosa-de-medicao-obra-publica/` é `noindex`, então não há canibalização. O gargalo está entre a promessa do resultado e a intenção da busca, e não na indexação.

## O que mudou

1. **Título:** de "Glosa de medição em obra pública: como contestar item a item" para "Glosa de pagamento em obra pública: como contestar".
2. **Descrição:** "Glosa é o corte do valor medido pela fiscalização. Veja como contestar item a item pelo critério do contrato, receber a parcela incontroversa e o que enviar." Cada promessa existe na página: a definição, os quatro passos, o art. 143 e a seção "O que precisamos receber".
3. **Primeira dobra:** a abertura passa a começar por "A fiscalização glosou parte do pagamento". Abaixo dos botões entra uma linha com os casos atendidos (glosa por quantidade, qualidade, critério ou falta de documento) e o que separar para o primeiro contato. Botões, preço (R$ 4.900), prazo (5 dias úteis), formulário, eventos, URL, canônica e robots não mudaram. Medição no Chrome: 28 rotas PASS; em 390×844, botão principal de y=552 a y=596.
4. **Links internos:** nenhum novo. Os guias de prova de medição (8 links), as built (8), diário de obra (4), boletim (3) e atraso na medição (2) já levam ao serviço, e a home leva por Menu → Obras públicas → Medições e glosas. Não foi aberta página para sinônimo.

## Medição: o que cada número prova

| Etapa | Fonte | Onde aparece | O que não prova |
|---|---|---|---|
| Clique da busca para a página | Search Console, consulta × página | `search-console-confenge.sh consultar --corte pagina` | Não liga uma busca a uma pessoa nem a uma conversa |
| Entrada por origem | `page_view.referrer_host` no coletor próprio | `entries_by_source` em `analytics-agg.cjs`, por página: google, other_search, youtube, social, whatsapp, other_referral, unknown | Só o canal. Sem referrer, a entrada é `unknown`, e isso não é zero de canal |
| Clique no WhatsApp | `whatsapp_click` com `asset_id=medicoes-glosas-obras-publicas` (atributo do `<body>`) | `contact_by_asset.contact_clicks.whatsapp` | Não é conversa nem contrato |
| Formulário recebido | `lead_persisted` | `contact_by_asset.contacts_received.form` | Não é conversa qualificada |
| Conversa qualificada | Registro manual abaixo | Esta campanha | — |

**Achado lateral (não corrigido nesta PR).** O GA4 recebe `page_location` reescrito sem a query (`js/modules/analytics.js`, `gaLocation`) e `page_referrer` vazio. Por isso as UTMs dos links do Antares nunca chegam ao GA4 e `medicao-site-confenge.sh campanhas` não tem como mostrar campanha. O arquivo é protegido por hash nos pilares congelados, e a correção fica para uma PR própria.

### Registro de conversas por origem (manual, sem dado pessoal)

Uma conversa é **qualificada** quando reúne três condições: serviço compatível (medição, glosa ou pagamento de obra pública), caso concreto (contrato e boletim identificáveis) e informação suficiente para propor o próximo passo. A origem só é preenchida com evidência: a pessoa disse, o formulário trouxe UTM ou o protocolo CFG-WA casa com o clique. Sem evidência, a origem é `desconhecida`. Nome, telefone, e-mail, órgão e empresa não entram aqui; o caso fica na Warmbly.

| Data | Canal de entrada | Evidência da origem | Serviço compatível | Caso concreto | Informação suficiente | Qualificada | Referência Warmbly |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

Canais: `google`, `youtube`, `whatsapp`, `outro`, `desconhecida`.

## Remedição

| Quando | O que comparar |
|---|---|
| 7 dias após a publicação | CTR e posição de `/medicoes-glosas-obras-publicas/` e cliques de "glosa de pagamento" contra a janela de 7 dias acima (118 impressões, 1 clique, posição 6,1). Registrar o snippet exibido se o Google reescrever. |
| 28 dias após a publicação | Cliques na página (linha de base 6 em 340), cliques de consultas com glosa ou medição, `entries_by_source` da página (google × unknown), `contact_by_asset` (cliques × recebidos) e conversas qualificadas por canal. |

**Decisão.** A troca se sustenta se o CTR na mesma faixa de posição passar de 1,8% para 3% ou mais em 28 dias. Abaixo de 30 impressões numa janela, a leitura é inconclusiva. Se a página receber visitas e não houver pedido, investigar intenção e contato antes de escalar conteúdo ou vídeo. Se a posição cair junto com o CTR, reverter o título.

**Rollback:** reverter os commits desta PR e a recaptura de hash (`git revert`). Não há mudança de rota, canônica, preço ou formulário.

## Ponte do YouTube

O piloto de Short "Glosa na medição: executou 120 m² e recebeu por 90?" ficou numa pasta Antares isolada (`~/confenge-antares-piloto-glosa`), com pauta validada pela oficina, roteiro, legenda, primeiro quadro e duas prévias renderizadas. O link na descrição de Short não é clicável. O caminho dito e mostrado é confenge.com.br → Menu → Obras públicas → Medições e glosas, conferido no celular em produção em 12/12/2026. Esse caminho só distingue o canal: a entrada aparece como `youtube` em `entries_by_source` da home e nunca é atribuída a um Short específico. O piloto só é ativado depois da voz, da revisão do MP4 e da autorização de Tiago, num espaço de publicação já autorizado.

### Linha de base do canal @confengeengenharia (YouTube Studio, leitura de 12/12/2026)

A API de Analytics devolveu `sem_linhas` para 14/11–11/12, o que não equivale a zero. Os números abaixo foram lidos no Studio (Insights → Conteúdo), com Shorts e vídeos longos separados.

| Formato | Janela | Visualizações | Outras métricas |
|---|---|---|---|
| Shorts | 28 dias (14/11–11/12) | 1.500 | 355 visualizações intencionais, 8 marcações "Gostei", 0 inscritos; 22,7% continuaram assistindo e 77,3% ignoraram; origem: feed dos Shorts 82,4% e pesquisa do YouTube 15,8% |
| Shorts | 7 dias (05–11/12) | 880 | 148 visualizações intencionais, 1 marcação "Gostei", 0 inscritos |
| Longos | 28 dias | 2 | 0 impressões de miniatura, CTR 0,0%, duração média de 2:34; as 2 visualizações vieram em 11/12, portanto também estão nos 7 dias |

Comparação do piloto: Shorts com a mesma idade, usando a taxa "continuaram assistindo" (base de 22,7%) e as visualizações intencionais. Os Shorts com melhor desempenho em 28 dias são Infiltração na janela (350), Muro de arrimo (288) e Quantidade de piso (254). Entrada no site vinda do YouTube é lida em `entries_by_source`, só no nível do canal.

## Atribuição no GA4 (consolidada do PR #1007)

Com consentimento, o GA4 passa a receber no `page_location` só `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `utm_id` e `gclid`. No `page_referrer`, recebe só o domínio do site externo de origem. Um valor de campanha precisa usar letras sem acento, dígitos, espaço e `.~+-`, ter até 100 caracteres e passar pelo filtro de dado pessoal. **Links de campanha devem usar valores sem acento**: `utm_term=medicao` chega, `utm_term=medição` é descartado. O `gclid` é validado como token. O referrer do próprio site, de localhost ou de IP fica vazio.
