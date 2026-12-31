# AIDA e conversão nas páginas mais visitadas (30/11/2026)

> Revogado em 31/12/2026: os impedimentos por aprovação com hash, corpo congelado
> e janela de medição citados abaixo não valem mais. Ver `AGENTS.md`.

## Decisão

`EXECUTE_NOW`, por pedido do fundador: todo conteúdo público segue a estrutura
AIDA, e a revisão começa pelas páginas mais visitadas. Padrão em
[AIDA-STANDARD](../editorial/AIDA-STANDARD.md).

- Frente: INBOUND ENGINE.
- Alavancas: cliente, receita e confiança.
- Trabalho do visitante: reconhecer a própria situação, obter a resposta útil,
  entender o que a CONFENGE entrega e dar um próximo passo.
- Hipótese: passagem mais específica da resposta ao serviço aumenta o início de
  contato a partir das páginas revisadas. Nenhum efeito está medido.
- Prazo para evidência: 28 dias completos após a publicação, lidos por rota. O
  volume é pequeno; ausência de diferença visível não comprova ausência de efeito.

## Escopo desta rodada

- Entrada: home, serviços, obras públicas, triagem técnica, empresa, projetos e
  profissionais.
- Serviços: projetos prontos, quantitativos, segurança do trabalho, condomínios,
  avaliação de imóveis e terceirização.
- Artigos: aditivo em preço global, BDI diferenciado, SINAPI, mobilização,
  empreitada, revisão ou compatibilização, limite de 25/50%, SINAPI ou SICRO,
  administração local e revisar ou refazer orçamento.
- Ferramentas: vitrine, CAD e aplicativos, orçamento, inferência, ETP, radar e
  conversor UTM.

O restante do site não foi revisado nesta rodada.

`/profissionais/` foi reformulada pela #945 antes da integração. Desta campanha
resta nela apenas o link para o cadastro; a nova versão não recebeu nota AIDA.

## O que ficou fora e por quê

- Aprovação por hash ou corpo congelado, inclusive
  `/auditoria-orcamento-licitacao/`, `/aditivos-obras-publicas/` e
  `/medicoes-glosas-obras-publicas/`: exigem decisão humana antes de editar.
- `/inspecao-diagnostico-edificacoes/` e
  `/revisao-tecnica-projetos-engenharia/`: teste de aquisição em curso.
- `/bim/`, perícia e especialista: avaliados sem alteração.
- Notícias: conteúdo de runtime com publicação própria.

## Etapas abaixo da nota 2

- `/servicos/` (Atenção): H1 e abertura vêm de `data/site/brand.json` e são
  fixados por teste.
- `/empresa/` (Atenção): H1 e abertura não foram alterados nesta rodada.
- Quantitativos e condomínios (Atenção): abertura em janela de medição.
- Segurança do trabalho (Desejo): a seção de limites ainda precede as entregas e
  depende de decisão.
- Limite de 25/50% (Ação): o botão principal continua levando ao diagnóstico, por
  causa de experimento em curso.
- `/medicoes-glosas-obras-publicas/` (Ação): corpo congelado.
- `/especialista/tiago-jun-sasaki/` (Interesse): avaliada e não editada.
- SINAPI e limite de 25/50% continuam com mais de uma interrupção no meio da
  leitura, como já estavam.

## Janelas de medição

Title, meta description, H1 e abertura das páginas em janela aberta foram
preservados. O corpo e as chamadas mudaram em páginas dessas janelas: home
(#936); SINAPI e empreitada (#907); quantitativos, avaliação de imóveis e
condomínios (#922 e #926); o artigo de revisão ou compatibilização, passagem
contextual do teste #939; o cartão de software em `/servicos/` (#935); e as
pontes de orçamento, ETP e conversor UTM, de 28/11. Anotar a data de publicação
nas leituras dessas janelas e nos cliques `tool-service-*` e `tool-contact-*`.

## Dados, analytics e arquitetura

ADR-STRAT-002 e ADR-STRAT-004 permanecem aplicáveis. Marca, domínio, rotas,
preços, campos de formulário, nomes de eventos, `data-cta-id` e donos dos dados
não mudam. `extra-cli` segue dono dos fatos e `warmbly` da ação comercial.

Mudam rótulos de botões e mensagens preenchidas do WhatsApp, e o link do ETP
passa a pré-selecionar o evento no formulário de obras públicas. Os links
internos novos não têm `data-cta-id`; os que apontam para o bloco de contato
(avaliação, condomínios e segurança do trabalho) registram `cta_click` com
destino formulário, sem identificar o link, o que afeta a comparação desse
estágio. Nos artigos de limite, BDI e SINAPI, o parágrafo de público do bloco de
resposta ficou oculto; no de limite também saíram três linhas de metadado
interno.

A priorização usou visitas do analytics próprio e a exportação do Search Console.
Os números ficam fora do repositório, que é público.

## Gates e revisão

Cada lote foi escrito e revisado por agentes distintos, com correção dos achados
impeditivos antes da integração. Valem os gates de copy, SEO, conversão, primeira
dobra, integridade do artefato e os checks protegidos do GitHub.

## Rollback

Reverter o merge desta campanha. Para falha de publicação, aplicar a recuperação
atômica de `deploy/netcup/README.md`. Não há exclusão de dados, mudança de URL
nem de configuração.
