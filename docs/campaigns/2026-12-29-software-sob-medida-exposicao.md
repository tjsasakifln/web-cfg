# Software sob medida: exposição da oferta e escopos

**Decisão** · Fundador, 29/12/2026: elevar a exposição da oferta de software
para engenharia e publicar com o CI verde. EXECUTE_NOW para chamadas e página;
VALIDATE para a procura pelos escopos. No mesmo dia, o fundador autorizou o
preço do diagnóstico com protótipo ("Publicar R$ 990"); os preços e prazos dos
demais escopos não foram autorizados e não aparecem. **Frente** · Inbound Engine. **Alavancas** · receita, distribuição e
dados.

## Trabalho do visitante e hipótese

Quem usa as ferramentas repete tarefas em planilha, CAD ou relatório. A chamada
anterior do editor de DWG sumia assim que o motor carregava, levava só ao
WhatsApp e não tinha exibição medida. **Hipótese:** nomear a oferta com as
mesmas palavras em um ponto permanente, e levar a uma página com escopos
concretos, aumenta os cliques qualificados e os pedidos.

## O que muda

- **Abertura do DWG.** Título da oferta, uma frase com tarefas reconhecíveis e
  um botão para a página, em outra aba. O WhatsApp fica como segunda opção.
- **Barra do editor.** Um link discreto, visível também com o desenho aberto.
  Abre em outra aba para não descartar o desenho.
- **Ferramentas, catálogo, planilhas e `/servicos/`.** O aviso existente passa
  a dizer primeiro o que a CONFENGE faz.
- **Página `/servicos/software-sob-medida-engenharia/`.** Cinco escopos
  demonstrativos e uma primeira etapa contratada de diagnóstico com protótipo.
  Cada um leva a uma mensagem de WhatsApp já identificada. O diagnóstico mostra
  R$ 990, preço fixo para uma tarefa
  (`data/commercial/engineering-software-diagnostic-public-price.v1.json`). Sem
  SKU, checkout ou formulário novo.

O menu do site não muda: ele também é gravado em `projetos-prontos/`, que está
em outra frente. Pode receber o item depois que ela terminar.

## Termos de busca

Ubersuggest, Brasil, português, consulta de 29/12/2026, buscas por mês:

| Intenção | Termos |
|---|---|
| Contratar | sistema para construtora 210; planilha personalizada 170; software sob medida 140; automação de planilhas 50; software personalizado 50; desenvolvimento de software sob medida 40 |
| Pronto ou gratuito | diário de obra 14.800; planilha orçamento de obra 880; plugin revit 480; ia para engenharia civil 320; lisp autocad 260; planilha de medição de obra 170; plugin autocad 140 |

O volume de quem quer contratar é baixo. Por isso os escopos usam o assunto
buscado por quem quer algo pronto, e a página atende só a quem quer encomendar.

Os termos com "ia" ficam fora: o adendo editorial de 19/09/2026 não admite
menção a IA nas páginas do visitante. O escopo de leitura de documentos descreve
o resultado, a extração de dados.

**Conteúdo proposto, não produzido aqui:** rotina LISP ou plugin para AutoCAD,
usar pronta ou mandar fazer; planilha de medição de obra; plugin Revit e Dynamo. Não competir com
`/conteudos/automacao-cad-bim/`, `/conteudos/automatizar-planilhas-de-engenharia/`,
`/diario-de-obra-excel/`, `/boletim-medicao-obra-privada/` e
`/planilha-orcamentaria-obra/`.

## Medição

- **Exibição:** `cta_view`, uma vez por link e por carga, depois de um segundo
  contínuo com ao menos metade do link na tela (`assets/js/offer-exposure.mjs`).
  Leva só rota, `cta_id`, posição e tipo de tela.
- **Clique:** `cta_click` e `whatsapp_click` com o mesmo `cta_id`. Os
  identificadores anteriores foram mantidos; são novos `cad-loading-software-page`,
  `cad-bar-software` e `engineering-software-scope-<escopo>`.
- **Pedido:** contado à mão entre as mensagens de WhatsApp e e-mail recebidas. A
  página mantém a consulta direta declarada no registro de famílias, sem
  formulário. Abrir o WhatsApp não comprova envio; cada mensagem já chega com o
  escopo e a página de origem.
- **Primeira leitura:** 28 dias completos após a publicação. A mudança de texto
  interrompe a comparação direta com os cliques anteriores.

## Contrato, fronteiras e reversão

O web-cfg publica conteúdo e descoberta. Dono do contato comercial, contratos
de dados e fronteiras das ADR-STRAT-002 e ADR-STRAT-004 não mudam. Para
reverter, desfazer o commit e regenerar a vitrine com
`python3 scripts/site/render_tool_showcase.py --write`.
