# Páginas de oferta da onda 1: recortes de serviços já declarados

`EXECUTE_NOW` na frente `INBOUND ENGINE`, por decisão do fundador de 05/12/2026 sobre a estratégia de conteúdo do site. Alavancas: distribuição e confiança. Evidência de implementação no release; evidência de resultado em 28 dias de Search Console por rota. Preserva as [ADR-STRAT-002](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md) e [ADR-STRAT-004](../architecture/ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md): não cria núcleo, intenção, família, SKU, preço, prazo público nem formulário.

## Regra aplicada

A decisão de 28/11 ([intenções e catálogo](../seo/2026-11-28-intencoes-catalogo.md), item 3) adia páginas que só reempacotam a mesma compra. Uma rota nova só entra quando a entrega já está declarada em um contrato público do repositório **e** tem norma, peças ou decisão de compra próprias. A página diz como se combina com o serviço-mãe.

## Classificação das 12 rotas propostas

| # | Rota | Onde a entrega está declarada | Decisão |
| --- | --- | --- | --- |
| E1 | `/projeto-de-fundacoes/` | `/projetos/estruturas/` ("Fundações e blocos"; "A CONFENGE dimensiona estruturas e fundações") | **Criada.** Insumo (sondagem), peças (locação, cargas) e compra próprios. |
| E2 | `/reforco-estrutural/` | `/projetos/estruturas/` ("Reforço e recuperação"; "verificação estrutural e o eventual projeto de reforço") | **Criada.** Oferta de projeto; a execução é de empresa contratada pelo cliente. |
| E3 | `/laudo-estrutural/` | `/projetos/estruturas/` ("Verificação da estrutura existente") e `/inspecao-diagnostico-edificacoes/` (laudo técnico) | **Criada.** Vistoria presencial na Grande Florianópolis; fora dela, a proposta confirma viabilidade e logística. A autorização de litoral catarinense de 29/11 é específica à oferta de reforma, não a estes recortes. |
| I1 | `/projeto-prevencao-incendio/` | `/projetos/instalacoes/` ("Prevenção e combate a incêndio") | **Criada.** Não promete aprovação nem documento do Corpo de Bombeiros. |
| I3 | `/projeto-spda/` | `/projetos/instalacoes/` e `/projeto-eletrico/` ("SPDA, aterramento") | **Criada.** Norma (NBR 5419) e peças próprias. |
| F1 | `/projeto-de-loteamento/` | `/projetos/infraestrutura/` declara terraplenagem, vias, drenagem, água e esgoto | **Pendente.** A consulta pede projeto urbanístico do parcelamento e estudo de viabilidade, que nenhum contrato declara. |
| G1 | `/as-built/` | `/inspecao-diagnostico-edificacoes/` ("Documentação do construído") | **Pendente.** A decisão de 28/11 registra o as built como intenção já atendida naquela rota. |
| N1 | `/vistoria-cautelar-de-vizinhanca/` | Nenhum contrato cita vistoria cautelar ou de vizinhança | **Pendente.** Seria oferta nova. |
| N2 | `/laudo-de-fachada-marquise-sacada/` | `/inspecao-diagnostico-edificacoes/` declara inspeção predial e laudo técnico, sem citar fachada, marquise ou sacada | **Pendente.** Depende de confirmar acesso em altura e ensaios. |
| A1 | `/avaliacao-imovel-inventario-partilha/` | `/avaliacao-imoveis-urbanos/` já abre com inventário, partilha e divórcio | **Não criada.** Mesma norma, mesmas peças e mesma compra da rota-mãe. |
| S3 | `/ltcat/` | `sst-remote-portfolio.v1.json`, classe `REMOTO_CONDICIONAL` | **Pendente.** O portfólio fixa cinco rotas comerciais e trata o LTCAT como módulo condicional. |
| S4 | `/laudo-insalubridade-periculosidade/` | Portfólio: `REMOTO_CONDICIONAL`; catálogo: `CAPACITY_UNKNOWN` / `WITHHELD_CAPACITY` | **Pendente.** Capacidade retida no catálogo. |

## Perguntas ao fundador

1. **F1.** A CONFENGE elabora o projeto urbanístico do parcelamento (traçado de quadras, lotes e áreas públicas) e o estudo de viabilidade do loteamento, ou só a infraestrutura? Se for só a infraestrutura, a rota deve se chamar projeto de infraestrutura de loteamento.
2. **G1.** O as built deve sair de `/inspecao-diagnostico-edificacoes/` para uma rota própria, revendo a decisão de 28/11? O levantamento é presencial, com a mesma regra de território.
3. **N1.** A CONFENGE faz vistoria cautelar de vizinhança antes de obra como serviço, e em qual território?
4. **N2.** Laudo de fachada, marquise e sacada entra como recorte da inspeção, com que limite de acesso em altura e de ensaios?
5. **A1.** Mantém-se a intenção de inventário e partilha na rota-mãe, com um guia de decisão no lugar da página de oferta?
6. **S3.** O LTCAT com evidências existentes passa a ser sexta rota comercial do portfólio de SST (emenda ao contrato e ao teste que fixa cinco rotas)?
7. **S4.** A análise de insalubridade e periculosidade com dados existentes sai de `WITHHELD_CAPACITY`? Com qual profissional e atribuição?

## Fatos conferidos

- Lei 13.425/2017, art. 3º: cabe ao Corpo de Bombeiros Militar planejar, analisar, avaliar, vistoriar, aprovar e fiscalizar as medidas de prevenção e combate a incêndio. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13425.htm), conferido em 05/12/2026.
- A ABNT NBR 5419 teve revisão publicada em 2026. As páginas citam a norma "na edição vigente", sem ano, número de partes ou item.
- As demais normas aparecem só por número e assunto (NBR 6118, 6120, 6122, 6484, 8800 e 5410), como nas páginas de disciplina já publicadas. Nenhuma página cita item, valor ou prazo de norma.

## Medição e rollback

Família `engineering-projects-commercial-architecture`, com os eventos existentes (`project_cta_click`, `whatsapp_click`, `email_click`) e `asset_id` por rota. Rollback: reverter o PR remove as cinco rotas, os links de entrada e os registros; nenhuma URL anterior muda de endereço.
