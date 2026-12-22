# Onze guias de volume alto e concorrência baixa (vidIQ e Ubersuggest)

O cartão lateral do artigo-modelo, que vazava para os guias gerados, foi restrito a ele.

Decisão `EXECUTE_NOW`, frentes de distribuição e receita. Pedido do fundador em 22/12/2026: cruzar o vidIQ com o Ubersuggest e publicar no mínimo dez conteúdos que conduzam à contratação dos serviços.

Ubersuggest: Brasil (2076), português, buscas mensais e dificuldade (SD) de 0 a 100. vidIQ: procura estimada no YouTube e competição. O volume é da consulta ampla e não prevê visitas.

| Tema | Ubersuggest (volume / SD) | vidIQ (procura / competição) | Guia | Serviço |
| --- | --- | --- | --- | --- |
| Periculosidade | 27.100 / 19 | abaixo de 750 / 30 | `/conteudos/nr-16-periculosidade/` | `/assistencia-tecnica-pericia-trabalhista/` |
| NBR 9050 | 22.200 / 14 | abaixo de 750 / 24 a 32 | `/conteudos/nbr-9050-acessibilidade/` | `/revisao-tecnica-projetos-engenharia/` |
| AVCB | 18.100 / 7 | 17.013 / 28 | `/conteudos/avcb-clcb-o-que-e/` | `/projeto-prevencao-incendio/` |
| Hidrante | 18.100 / 13 | não consultado | `/conteudos/hidrante-de-incendio/` | `/projeto-prevencao-incendio/` |
| LTCAT | 18.100 / 45; “o que é o ltcat” 8.100 / 16 | 6.517 / 41; caudas de 6 a 11 | `/conteudos/ltcat-o-que-e/` | `/seguranca-trabalho-apoio-tecnico/` |
| Laje pré-moldada e tipos de laje | 18.100 / 11 e 2.400 / 9 | laje 490.623 / 64; pré-moldada 27 | `/conteudos/tipos-de-laje/` | `/projeto-estrutural-concreto-armado/` |
| SPDA | 12.100 / 41; “laudos spda” 1.000 / 13 | 14.339 / 32 | `/conteudos/laudo-spda/` | `/projeto-spda/` |
| As built | 12.100 / 11 | abaixo de 750 / 26 | `/conteudos/projeto-as-built/` | `/inspecao-diagnostico-edificacoes/` |
| Sapata | 9.900 / 19; “sapata isolada” 1.600 / 14 | 82.185 / 51; “sapata fundação” 18 | `/conteudos/sapata-de-fundacao/` | `/projeto-de-fundacoes/` |
| Laje nervurada | 6.600 / 18 | abaixo de 750 / 25 | `/conteudos/laje-nervurada/` | `/projeto-estrutural-concreto-armado/` |
| Junta de dilatação | 4.400 / 9 | abaixo de 750 / 37 | `/conteudos/junta-de-dilatacao/` | `/projeto-estrutural-concreto-armado/` |

Nos termos principais de LTCAT, SPDA e sapata a disputa é maior; os guias miram as consultas longas da tabela. Ficaram fora NR-12 (sem serviço publicado), vistoria cautelar (busca quase toda veicular), ETP (já há gerador) e NBR 15575 (SD 36).

## O que cada guia entrega

Cada página resolve uma conta ou decisão que o texto da norma não resolve: ruído em turno longo, base do adicional, ampliação que troca o CLCB pelo AVCB, reservatório que não dá pressão, descidas que faltam no para-raios, espaço total da rampa, laje mais leve que carrega mais a viga, eletroduto que muda a mesa, solo que quadruplica o concreto, abertura da junta e erro acumulado na medição. As contas foram refeitas em script. As figuras são desenhos próprios, gerados por `scripts/site/guide_technical_figures.py`.

## Separação das páginas

- NR-15 continua dona de graus e dose de ruído; o modelo de quesitos continua em página própria.
- `/conteudos/fundacao-de-casa-qual-escolher/` compara fundações; o novo guia dimensiona a sapata.
- `/conteudos/divergencia-quantitativo-medicao-as-built/` trata de medição de contrato; o novo guia trata do levantamento.
- `/conteudos/aterramento-eletrico-tn-tt/` trata da instalação de baixa tensão; o novo guia trata do SPDA.

## Fontes e limites

- Lidos no texto oficial: Lei 8.213, Decreto 3.048, IN 128, CLT, NR-16, NR-10, Decreto 69.118/2024 de SP, NBR 9050, NBR 6122 e NBR 8036.
- Lidos em transcrição de terceiros: instruções técnicas do Corpo de Bombeiros de SP.
- Lidos em fonte secundária: NBR 5419:2026 e NBR 6118:2023, por material universitário e imprensa técnica. O texto da Emenda 1:2026 da NBR 6118 não foi lido, e a página declara a edição usada nos limites.

## Publicação e medição

- Tarefa do visitante: entender a exigência, conferir o próprio caso e pedir proposta do serviço correspondente.
- Hipótese: a conta resolvida retém o leitor e o contato logo depois dela converte. Três chamadas por guia: `guia-<slug>-meio`, `-proposta` e `-whatsapp`.
- Família `editorial-library`, sem preço, formulário ou coleta nova. ADRs 002 e 004 preservados. Alavanca: distribuição e receita.
- Cada guia recebe no mínimo três links internos de guias existentes (`related_guide_links.py`).
- Evidência em 28 dias: indexação, impressões e posição por consulta, cliques nas três chamadas e pedidos qualificados por serviço.
- Reversão: reverter o commit e promover pelo fluxo canônico. URL com tráfego recebe decisão individual.
