# Tabela de projetos complementares, primeira contratação e cobertura de proposta

Decisão do fundador de 31/12/2026, EXECUTE_NOW. Frente: receita de projetos.
Alavancas: receita e confiança. Tempo até evidência: 30 dias após a publicação.

## O que mudou

- Estrutural a R$ 8,36/m² (mínimo de R$ 836). Elétrico e hidrossanitário a
  R$ 5,60/m² cada (mínimo de R$ 560). Tetos por faixa de área no contrato.
- Complementares com o mesmo preço de 28 a 90 dias e acréscimo abaixo de 28.
  Arquitetônico e laudo de avaliação sem mudança.
- Primeira contratação de complementares até 31/05/2027: 10%, 30% ou 50%, com a
  garantia da prévia.
- Cobertura de proposta formal com 5% a menos, para projetos e laudos, com
  conferência manual.

## Onde fica cada regra

| Regra | Lugar |
| --- | --- |
| Preços, tetos, percentuais, data e condições | `data/projects-ready/service-offer.v1.json` |
| Valor cobrado | `runtime/project-commerce/service-policy.cjs` |
| Prévia do valor na tela | `assets/js/ready-project-services.mjs` |
| Textos de preço, FAQ, JSON-LD, condições, chamada da página inicial e `llms.txt` | `scripts/site/project_offer.py --write` |
| Conferência do CPF ou CNPJ e operação | `runtime/project-commerce/SERVICE-ORDERS.md` |

Depois de mudar o JSON ou o módulo da calculadora, rode `project_offer.py --write`,
`button_offers.py --write` e `render_structural_residential.py --write`.

## Hipótese e medida

Quem busca projeto de casa vê preço, prazo e garantia antes de falar com alguém.
Medir visitas às páginas de disciplina, cálculos iniciados, pedidos criados e
pagos, e propostas enviadas para cobertura. Comparar com a base de dezembro:
55 sessões no simulador e 7 com ação.

## Arredondamento

O preço normal de cada disciplina é arredondado ao centavo depois do prazo. O
desconto é arredondado ao centavo e subtraído. O total é a soma das disciplinas.

## Reversão

Reverter o commit devolve a tabela anterior. Pedidos já criados guardam o preço e
as condições aceitos. Para encerrar só a oferta, antecipar `lastDay` e `endsAt`.
