# Decisões do fundador de 29/11/2026

Resposta literal do fundador, em 29/11/2026, às seis perguntas abertas pela campanha de
busca e conversão de 28/11/2026:

> "Pode publicar litoral catarinense como área de atuação, preço na mediana dos
> concorrentes. pode mostrar crea. item 4: sim. 5: equipe coordenada. 6: redirecionar."

Cada estado é registrado separadamente. Preço público não autoriza checkout, e capacidade
de campo não é atribuição profissional.

| # | Pergunta | Decisão | O que muda | Onde |
| ---: | --- | --- | --- | --- |
| 1 (recorte regional substituído em 30/12/2026 por `FD-20261230-ATUACAO-NACIONAL`) | Capacidade da oferta de plano ou laudo de reforma e área de vistoria | "Pode publicar litoral catarinense como área de atuação" | A vistoria presencial de reforma passa a ser declarada no litoral catarinense; fora dele, a proposta confirma visita, logística e registro profissional antes do aceite técnico. `renovation_plan_condo_review` sai de `CAPACITY_UNKNOWN`/`WITHHELD_CAPACITY` para `MODELED`/`MODEL_ONLY`, com `field_area` e o registro da decisão. Avaliação e demais ofertas mantêm a área atual. | `/conteudos/laudo-de-reforma/#contratar`, situação `reforma-condominio` de `/inspecao-diagnostico-edificacoes/`, `data/offers/multivertical/catalog.v2.json`. Branch `seo/dec-reforma-20261129`. |
| 2 | Preço "a partir de" para o plano ou laudo de reforma | "preço na mediana dos concorrentes" | Plano de reforma de uma unidade a partir de R$ 250 (mediana de nove ofertas, [pesquisa](2026-11-29-preco-laudo-reforma.md)), com unidade-base, taxa da ART à parte e adicionais na mesma tela. Estado `PUBLICATION_AUTHORIZED` na rota; checkout não autorizado. | `data/commercial/renovation-plan-public-price.v1.json`, família `laudo-de-reforma` em `data/organic/public-family-registry.json`, `/conteudos/laudo-de-reforma/#preco`. Branch `seo/dec-reforma-20261129`. |
| 3 | Mostrar o CREA nas páginas de reforma, perícia e avaliação | "pode mostrar crea" | A credencial `person-crea-active` ("Registro profissional ativo no CREA") passa a ter como superfícies de projeção o guia de reforma, a assistência técnica pericial, a assistência em perícia trabalhista e a avaliação de imóveis, com a redação permitida do registro. O número de registro continua fora da projeção pública (`never_project`). | `data/site/credential-registry.json`, itens "Responsabilidade" de `data/services/institutional-service-pages.v1.json` e `#contratar` do guia. Branch `seo/dec-reforma-20261129`. |
| 4 | Preço nos pilares B2G | "item 4: sim" | Publicação de preço nos pilares de obras públicas. | Outro agente, outro branch. |
| 5 | Atuação em média tensão e subestação no projeto elétrico | "5: equipe coordenada" | A comunicação do projeto elétrico apresenta média tensão e subestação conduzidas por equipe coordenada. | Outro agente, outro branch. |
| 6 | Duplicatas de guias e da Lei 14.133 | "6: redirecionar" | Redirecionamento 301 URL a URL das duplicatas para a rota canônica, sem redirecionamento em bloco para a home. | Outro agente, outro branch. |

## Estados preservados

- `checkout_authorized` continua `false` para o plano de reforma. Nenhuma marcação de oferta
  com preço (`Offer`, `price`) foi publicada.
- `MARGIN_VALIDATED` continua não observado; a regra de três propostas comparáveis de #341
  segue valendo para revisão do preço.
- Atendimento fora do litoral catarinense continua condicional a escopo, local, logística,
  atribuição e registro profissional ou visto e ART.
- Perícia: a redação continua sem "perito do TJSC", "perito oficial" ou nomeação.

## Rollback

Reverter os commits do branch `seo/dec-reforma-20261129`. Para retirar só o preço, remover
`#preco` e as frases de preço do guia e marcar `public_display_authorized=false` na projeção
de rota. Para retirar o CREA de uma superfície, removê-la de `projection_surfaces` e da copy.
