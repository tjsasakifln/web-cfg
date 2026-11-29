# Preço de entrada do plano de reforma: pesquisa de concorrentes

Observação em **29/11/2026**, pesquisa web em português com consultas genéricas
("laudo de reforma apartamento preço", "a partir de R$", "plano de reforma NBR
16280 valor", capitais e Santa Catarina) e leitura das páginas públicas abaixo.
Decisão do fundador em 29/11/2026: "preço na mediana dos concorrentes"
([registro](2026-11-29-decisoes-do-fundador.md)). Estado de preço resultante:
`PUBLICATION_AUTHORIZED` na rota `/conteudos/laudo-de-reforma/`; checkout não
autorizado ([projeção de rota](../../data/commercial/renovation-plan-public-price.v1.json)).

## Valores de entrada observados

| # | Fonte | Local | Valor de entrada | O que a página diz que inclui |
| ---: | --- | --- | ---: | --- |
| 1 | [RGS Laudos](https://www.rgslaudos.com/) | São Paulo e outras regiões | a partir de R$ 99,99 | Laudo ART para reforma; "não incluso taxa do sistema"; visita não mencionada. |
| 2 | [EAB Engenharia](https://www.eabengenharia.com.br/laudo-art-porto-alegre-rs-valor) | Porto Alegre e RS | a partir de R$ 199,00 | Laudo ART para reforma de apartamento; "não incluso a taxa de emissão". |
| 3 | [Laudo ART](https://www.laudoart.com.br/duvidas/norma-para-reforma-de-apartamento) | São Paulo (Tatuapé) | a partir de R$ 199,90 | Laudo ART em 24 h; conteúdo do pacote não detalhado. |
| 4 | [Art Laudo Engenharia](https://www.artlaudoengenharia.com/) | Rio de Janeiro e Niterói | a partir de R$ 199,90 | Laudo e ART; visita ao imóvel no processo; taxa do CREA não inclusa. |
| 5 | [Checklist Vistorias](https://www.checklistvistorias.eng.br/laudo-art-para-reforma) | São Paulo (Pinheiros) | a partir de R$ 250,00 | Laudo de reforma com ART (descrito como plano de reforma), entrega em 24 h; taxa do CREA não inclusa. |
| 6 | [Especifica Engenharia](https://www.especificaengenharia.com/art-rrt) | São Paulo (DDD 11) | R$ 280,00 | ART ou RRT e laudo técnico, "entrega 24H"; inclusões não detalhadas. |
| 7 | [Anúncio no oHub](https://www.ohub.com.br/anuncio/laudo-e-art-de-engenheiro-para-apartamento-22093) | São Paulo (Brooklin) | a partir de R$ 750,00 | "Laudo e ART básico", "taxa inclusa". |
| 8 | [GetNinjas, laudos técnicos](https://www.getninjas.com.br/reformas-e-reparos/engenheiro/laudos-tecnicos) | Nacional (marketplace) | a partir de R$ 900,00 | Estimativa da plataforma para laudo de reforma. |
| 9 | [Tarieng](https://tarieng.com.br/laudo-tecnico-de-reforma/) | São Paulo | R$ 1.000 a R$ 2.500 (piso usado: R$ 1.000) | Laudo para apartamento em condomínio com vistoria; ART à parte, R$ 150 a R$ 500 segundo a página. |

Sem valor publicado e não usados no cálculo: [ANR Engenharia](https://www.anrengenharia.com.br/laudo-estrutural-para-reforma)
(Santa Catarina, laudos estruturais para reforma no estado, execução e reforço na Grande
Florianópolis), [LD Regulariza](https://ldregulariza.com.br/laudos/laudo-reforma) (Baixada
Santista e Grande SP) e [RAF Engenharia](https://www.rafengenharia.com/page2) (São Paulo).
Anúncios do Mercado Livre citados por buscadores não puderam ser lidos (acesso negado) e não
entram no cálculo.

## Cálculo

Valores de entrada ordenados (nove ofertas comparáveis de laudo ou plano de reforma de
apartamento com ART): 99,99; 199,00; 199,90; 199,90; **250,00**; 280,00; 750,00; 900,00;
1.000,00. A mediana é o quinto valor: **R$ 250,00**, já redondo. Preço público:
**plano de reforma de uma unidade a partir de R$ 250**.

## O que o preço publicado inclui e o que muda o valor

- **Unidade-base:** apartamento ou sala com a intervenção descrita pelo proprietário; análise a
  distância de plantas, fotos e regras do condomínio; plano de reforma conforme a NBR 16280:2024;
  ART da atividade de engenharia.
- **À parte:** taxa de registro da ART, pela tabela do sistema Confea/Crea (a maioria das ofertas
  observadas também a exclui).
- **Adicionais discriminados na proposta:** vistoria presencial e deslocamento; avaliação
  estrutural com laudo; projetos e cálculos; ambientes e sistemas além do recorte; assistência
  durante a obra e termo de encerramento; urgência com acréscimo de 50% (regra taxativa da
  [política de preços](../../data/commercial/pricing-policy.v1.json)).

## Limites da comparação

- A amostra é dominada por São Paulo e por ofertas remotas com entrega em 24 h. Não foi
  encontrado preço publicado em Santa Catarina.
- As páginas raramente detalham o pacote; a comparação é pelo nome do serviço e pela presença
  de ART, não por escopo normalizado.
- A mediana fica abaixo do piso da faixa `entrada_factual` da escada de #341 (R$ 599). A
  exibição segue a decisão explícita do fundador; a política não reprecifica entregas B2G e
  o estado `MARGIN_VALIDATED` continua não observado.
- Os valores dos concorrentes não aparecem na página pública e não são apresentados como
  preço de mercado.

## Como medir

Pedidos pelo `#contratar` (eventos `cta_click` com `data-cta-id` `guia-laudo-reforma-*`) e
propostas registradas no Warmbly com origem `CONFENGE_WEB`. Após três propostas comparáveis,
a política de #341 permite manter ou ajustar de 10% a 15% com hipótese escrita.
