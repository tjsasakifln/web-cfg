# Ferramentas: aviso de venda e convite de software no momento de valor

**Decisão** · Fundador, 11/12/2026: EXECUTE_NOW para publicar; VALIDATE para
avaliar a procura. **Frente** · Inbound Engine. **Alavancas** · receita,
distribuição e dados.

As ferramentas passaram a ter compras reais de crédito. O plano revisado por
três modelos concluiu que o crédito avulso valida o produto, mas a mudança de
escala vem de pedidos de software sob encomenda. Esta entrega faz três coisas:

1. **Aviso de venda.** Cada pagamento de créditos confirmado ou estornado em
   produção envia um e-mail ao endereço operacional já configurado
   (`LEAD_NOTIFY_EMAIL`, via Resend). O texto leva só pacote, meio, valor e o
   identificador do pedido, sem conta ou dados do pagador. A chave de
   idempotência por pedido e estado evita duplicar o aviso entre webhook e
   consulta. Falha de envio nunca afeta o pagamento
   (`runtime/tools-commerce/http.cjs`, `tests/tools-commerce/sale-alert.test.cjs`).
2. **Convite no momento de valor.** Depois de uma exportação entregue e no
   recibo de pagamento, a carteira mostra uma pergunta curta sobre a rotina do
   visitante, com link para `/servicos/software-sob-medida-engenharia/` e um
   WhatsApp com o nome da ferramenta. O texto varia por família (CAD e BIM,
   planilhas, orçamento, cálculo). Ferramentas de obras públicas (ETP, radar,
   aditivos, reequilíbrio, atraso, margem, CNPJ, análises de obra) não mostram
   o convite e continuam levando aos serviços da vertical `public_works_b2g`
   (`assets/js/tool-credits.mjs`, `tests/tools-commerce/software-invite.test.mjs`).
3. **Convite fixo em cada ferramenta.** O gerador da vitrine passa a incluir,
   nas páginas de ferramentas fora da vertical de obras públicas, uma pergunta
   própria de cada ferramenta antes do bloco de compartilhamento
   (`SOFTWARE_CONTEXT` em `scripts/site/render_tool_showcase.py`). O `/cad/`
   não muda: há janelas de medição abertas na rota.

## Medição

- Exposição do convite pós-exportação = eventos `tool_commerce_step`
  `export_delivered`; do recibo = `payment_confirmed`.
- Cliques: `cta_click` com `cta_id` `tool-export-software-<família>-<page|whatsapp>`,
  `tool-receipt-software-…` e `tool-<ferramenta>-engineering-software`. São
  novos identificadores; os sete pontos medidos desde 29/11 ficam intactos e a
  janela de 28 dias deles segue até 27/12.
- Abertura de WhatsApp não comprova envio. Consulta recebida, oportunidade,
  proposta e contrato são contados no Warmbly, com origem `CONFENGE_WEB`.
- Primeira leitura: 28 dias completos após a publicação.

## Contrato, fronteiras e reversão

O web-cfg publica conteúdo e descoberta; não envia mensagem ao visitante nem
cria carteira comercial. O aviso de venda é operacional e interno. Não há preço,
plano, condição ou termo novo. Sem mudança nas fronteiras das ADR-STRAT-002 e
ADR-STRAT-004.

Para reverter: remover `alertSale` de `http.cjs`, o parâmetro `software` do
aviso de exportação e o trecho do recibo em `tool-credits.mjs`, e as entradas
novas de `SOFTWARE_CONTEXT`, regenerando a vitrine com
`python3 scripts/site/render_tool_showcase.py --write`.

## Pontos de falha e frustração corrigidos

Auditoria de uso em 11/12/2026, sem login nem pagamento, no editor DWG e na
seção de ferramentas. Corrigido nesta mudança:

- **Editor DWG.** O botão "Abrir DWG" e a área de soltar arquivo sobem para logo
  abaixo do título; o aviso de exportação e o atalho BIM vão para depois do
  editor. Abrir um desenho não marca mais "Alterações em edição" nem pede
  confirmação ao sair; o evento `edited` passa a contar só edição real. DWG
  anterior ao R13 ou posterior ao 2018 recebe instrução de conversão antes de
  carregar o motor, e falha de leitura indica a versão e oferece ajuda pelo
  WhatsApp (`cta_id` `cad-open-failed-help`). O carregamento avisa o tamanho do
  motor na primeira visita; o motor versionado passa a ficar 30 dias no cache do
  navegador. Salvar avisa a regra de cortesia e crédito antes do pedido de conta,
  e login pendente não aparece mais como "Exportação cancelada".
- **Ferramentas de contrato** (limite de acréscimos, reequilíbrio, atraso): os
  botões de exportar ficam ocultos até haver resultado, e a carteira recusa
  exportação vazia sem abrir login nem gastar cortesia.
- **Planilhas:** o destaque deixa de dizer só "por 1 crédito" e informa as 2
  cortesias mensais da conta, como nos termos publicados.
- **Conversor UTM:** aceita pares colados de aplicativos de mapa
  (`-27.59, -48.55`) e separados por espaço.
- **Catálogo:** a busca encontra a calculadora psicrométrica pelo nome.
- **SHP para GeoJSON:** concordância em "coordenadas geográficas".

Ficam para mudanças próprias: prévia antes do pagamento no conversor SHP,
rascunho local no gerador de ETP, exemplo em um clique e aviso de crédito nos
aplicativos BIM (servidos de outra origem), busca no topo do catálogo no celular
e a página 404 com scripts bloqueados pela CSP.

## Indicação com crédito sem custo (termos `ferramentas-creditos-v4`)

Decisão do fundador em 11/12/2026: quem indica recebe 1 crédito cortesia
quando a conta indicada confirma o e-mail e conclui a primeira exportação, de
cortesia ou paga. O teto cai de 10 para 5 por mês. Antes, só a primeira
exportação com crédito comprado gerava a recompensa, e nenhum link tinha sido
usado.

- **Servidor:** `ledger.cjs` concede a recompensa na primeira exportação de
  qualquer origem; `policy.cjs` passa a `ferramentas-creditos-v4`, com o hash
  da seção publicada em `/termos-de-uso/#creditos-ferramentas`. Contas já
  vinculadas e pendentes passam a receber pela regra nova na próxima
  exportação do indicado.
- **Estorno:** só reverte a cortesia quando a primeira exportação usou crédito
  comprado e esse pagamento é estornado.
- **Reforço do compartilhamento:** o aviso após exportar chama "Indique um
  colega e ganhe 1 crédito", e o painel de compra mostra o caminho sem custo
  ao lado dos pacotes.
- **Medição:** `usage` do `ops.cjs` (coorte de indicados, `referral_earned`,
  `referral_reversed`) e `tool_referral_panel_view` / `tool_referral_action`.
  Revisar abuso e custo em 28 dias.
- **Reversão:** voltar `pendingRef` a exigir `bucket === 'paid'`, o teto a 10,
  os termos e o hash à v3 e os textos ao estado anterior.
