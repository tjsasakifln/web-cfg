# Reescrita do noindex, lote A: reequilíbrio, custos e riscos

**Data:** 2026-12-21 · **Estado:** EXECUTE_NOW (oito guias reescritos) e VALIDATE (cinco consolidações propostas, duas travadas)
**Frente:** INBOUND ENGINE · **Alavancas:** distribuição e confiança · **ADR afetada:** nenhuma.
**Tempo até a evidência:** 14 e 28 dias depois da indexação.

## Origem

Tiago pediu em 21/12/2026 que os artigos em `noindex` fossem reescritos com termos pesquisados no Ubersuggest, para trazer tráfego orgânico qualificado. A pauta divide 67 artigos em quatro lotes. Este registro cobre o lote A, com 16 artigos de `/conteudos/`.

## Tarefa do visitante e hipótese

Quem chega tem um contrato de obra pública com custo alterado, prazo estendido, pedido recusado ou edital com erro. Precisa de um modelo, um prazo ou uma conta. A hipótese é que um guia com uma intenção, resposta no início, exemplo recalculável e fonte primária ganhe impressões nos termos de baixa dificuldade sem tirar posição da página vizinha.

## Decisões

Volume mensal no Brasil e dificuldade (SD) do Ubersuggest, consultados em 21/12/2026. "Sem dado" indica termo sem volume registrado.

| URL em `/conteudos/` | Decisão | Termo principal | Vol. | SD | Título novo | Página dona vizinha |
| --- | --- | --- | ---: | ---: | --- | --- |
| `documentos-reequilibrio-obra-publica` | Reescrita | reequilíbrio econômico financeiro do contrato lei 14.133 modelo; pedido de reequilíbrio econômico financeiro | 70; 50 | 6; 6 | Modelo de pedido de reequilíbrio econômico-financeiro | `reequilibrio-economico-financeiro-obra-publica` |
| `evento-previsivel-consequencias-incalculaveis-reequilibrio` | Reescrita | teoria da imprevisão contratos administrativos; teoria da imprevisão | 50; 1.000 | 6; 18 | Teoria da imprevisão em contratos administrativos | `matriz-de-riscos-reequilibrio-economico-financeiro` |
| `demora-decisao-administracao-contrato-obra` | Reescrita | fato da administração e fato do príncipe | 260 | 17 | Fato da administração e fato do príncipe: diferença | `atraso-obra-culpa-administracao` |
| `administracao-local-prolongada-obra-publica` | Reescrita | administração local de obra tcu; administração local de obra | 70; 40 | 5; 6 | Administração local de obra: percentuais do TCU | `administracao-local-orcamento-obra-publica` |
| `clausula-matriz-risco-abusiva-edital` | Reescrita | impugnação ao edital; impugnação edital erro de planilha | 390; 10 | 16; 5 | Impugnação ao edital de obra: prazo e modelo | `matriz-de-riscos-obra-publica` |
| `reequilibrio-antes-da-prorrogacao-contrato` | Reescrita | reequilíbrio econômico financeiro retroativo | 10 | 5 | Prazo para pedir reequilíbrio e efeito retroativo | `reequilibrio-economico-financeiro-obra-publica` |
| `pedido-de-reequilibrio-negado` | Reescrita | pedido de reequilíbrio econômico financeiro negado | 0 | 4 | Pedido de reequilíbrio negado: o que fazer | `reequilibrio-economico-financeiro-obra-publica` |
| `curva-abc-reequilibrio-contrato` | Reescrita | curva abc reequilíbrio (Search Console: posição 4,4) | sem dado | sem dado | Curva ABC no reequilíbrio de contrato: cálculo | `curva-abc-orcamento-obra` |
| `notas-fiscais-reequilibrio-contrato` | Segue `noindex`; propor 301 | | | | | `documentos-reequilibrio-obra-publica` |
| `prova-custos-adicionais-obra-publica` | Segue `noindex`; propor 301 | | | | | `documentos-reequilibrio-obra-publica` |
| `aumento-material-reequilibrio-contrato-publico` | Segue `noindex`; propor 301 | | | | | `evento-previsivel-consequencias-incalculaveis-reequilibrio` |
| `reequilibrio-empreitada-preco-global` | Segue `noindex`; propor 301 | | | | | `evento-previsivel-consequencias-incalculaveis-reequilibrio` |
| `reequilibrio-apos-fim-do-contrato` | Segue `noindex`; propor 301 | | | | | `reequilibrio-antes-da-prorrogacao-contrato` |
| `aceleracao-obra-publica-custo-adicional` | Segue `noindex` | aceleração de obra | sem dado | sem dado | | nenhuma |
| `custos-indiretos-atraso-administracao-obra` | Travada; decisão de Tiago | | | | | `administracao-local-prolongada-obra-publica` |
| `jogo-de-planilha-aditivo-obra-publica` | Travada; decisão de Tiago | jogo de planilha licitação | 30 | 8 | | nenhuma |

Três guias têm volume baixo ou não registrado (prazo, negado e curva ABC). Entraram porque a consulta é de quem já tem o problema e porque completam o caminho do pedido. São os primeiros a rever se não ganharem impressões.

O guia de impugnação mudou de foco. A cláusula de risco abusiva, sem procura registrada, virou uma seção dele. Não havia página indexável sobre impugnação de edital.

## O que cada guia entrega

Todos os exemplos são hipotéticos e refeitos por `scripts/site/test_rewrite_noindex_lote_a.py`.

| Guia | Artefato | Conta do exemplo |
| --- | --- | --- |
| Modelo de pedido | Texto para copiar, anexos por pergunta do órgão | Só notas: R$ 276.000,00. Efeito líquido: R$ 172.500,00 |
| Teoria da imprevisão | Requisitos, quadro de áleas | Alta de 12%: R$ 46.920,00. Alta de 47%: R$ 320.620,00 |
| Fato da Administração | Quadro comparativo, oito situações de obra | 50 dias de espera: R$ 119.500,00. Alíquota de 3% para 5%: R$ 50.526,32 |
| Administração local | Faixas do Acórdão 2622/2013, critério de medição | 6,23% de R$ 5.000.000,00: R$ 311.500,00. Quatro meses extras: R$ 87.200,00 |
| Impugnação | Contagem do prazo, modelo de texto | 270 m³ a menos: R$ 165.348,00, ou 3,41% do orçamento |
| Prazo e retroatividade | Prazo por situação, cláusula de ressalva | Retroativo R$ 198.400,00 e saldo R$ 345.600,00 |
| Pedido negado | Motivo e resposta, modelo de reconsideração | De R$ 412.000,00 para R$ 216.000,00 |
| Curva ABC | Duas curvas e impacto líquido | R$ 320.484,00 depois do reajuste de 5% |

## Fontes conferidas em 21/12/2026

- Lei nº 14.133/2021, texto compilado no Planalto: arts. 22, 55, 92, 103, 107, 111, 115, 123, 124, 131, 134, 137, 151, 164, 165, 170 e 183.
- Manual de licitações e contratos do TCU, itens 5.1.1, 5.6, 6.2.2.1.1 e 6.4.3.3. Os acórdãos sobre reequilíbrio foram conferidos nos enunciados desse manual, não no inteiro teor.
- Acórdão nº 2622/2013-Plenário, texto no portal do TCU, itens 9.2.2 e 9.3.2.
- OT-IBR 009/2024 do Ibraop.

O cabimento do pedido de reconsideração contra a negativa de reequilíbrio é leitura do art. 165: o ato não está no inciso I, então se aplica o inciso II. O guia diz isso e manda conferir o contrato e o regulamento do órgão.

## O que a integração precisa fazer

1. **Hub `/conteudos/`:** incluir os oito guias, com os títulos novos.
2. **Sitemaps:** incluir as oito URLs pelo gerador oficial. Até lá, `test_acquisition_delta.py::test_sitemap_hygiene_and_robots` falha com oito `indexable_missing_from_sitemap`.
3. **Censo:** `test_search_metadata.py` espera 356 páginas indexáveis; com este lote são 364, antes de somar os outros lotes.
4. **Disposição:** `seo/content-disposition-2026-08-02.json` para `manter` nos oito, matriz de disposição, `data/organic/sitemap-hygiene.json` e `content-index.json`.
5. **Imagens sociais:** os oito JPG de `/assets/conteudos/` trazem o título antigo gravado. Regenerar com o título novo e atualizar `og:image:alt`, que ainda descreve a imagem atual.
6. **Consultas:** registrar os donos dos termos da tabela. `curva-abc-reequilibrio-contrato` já é dona de "curva abc reequilíbrio".
7. **Links de páginas vizinhas**, hoje com âncora do tema antigo: `matriz-de-riscos-obra-publica` aponta para o guia de impugnação; `calculo-reequilibrio-economico-financeiro` aponta para `notas-fiscais-reequilibrio-contrato`; `termo-recebimento-provisorio-definitivo-obra` aponta para `reequilibrio-apos-fim-do-contrato`.
8. **301, só com o OK de Tiago por URL:** as cinco consolidações da tabela. `reequilibrio-empreitada-preco-global` aparece no mapa de decisão do comprador e no teste dele, que precisam mudar junto.

## Decisões que dependem de Tiago

- Aprovar os cinco redirecionamentos.
- `custos-indiretos-atraso-administracao-obra`: bytes presos por `test_inb08_owned_routes.py`. Recomendação: consolidar no guia de administração local.
- `jogo-de-planilha-aditivo-obra-publica`: mesma trava. Recomendação: destravar e reescrever, porque tem procura e intenção próprias.
- Autorizar o merge.

## Medição

Search Console por página, 14 e 28 dias depois da indexação: impressões e posição de cada guia e da vizinha da tabela. O guia se sustenta se ganhar impressões na sua intenção sem que a vizinha perca nas dela. Clique no WhatsApp, abertura do formulário e pedido persistido seguem medidos em separado, pelos eventos existentes.

## AIDA

Avaliação editorial própria, de 0 a 2 por etapa: atenção 2, interesse 2, desejo 1, ação 2. O desejo fica em 1 porque não há caso de cliente autorizado para citar.

## Rollback

Por URL: restaurar o `index.html` anterior, que volta a `noindex,follow`, e desfazer as entradas da integração. Nenhuma rota, redirecionamento, preço ou dado de lead mudou.

## Conferência local

- Passaram: teste do lote, linguagem pública, vocabulário interno, solução integral, contratos de rota travada e leitura visual em 360 e 1280 px, sem transbordo da página.
- Falham até a integração: higiene do sitemap e censo de indexáveis (itens 2 e 3).
- Não rodados: suíte completa, `build:site` e `test_complete_published_article_census`, que exige `_site`. O `wordCount` foi conferido pela mesma rotina, nos oito arquivos.
- As tabelas com texto longo rolam na horizontal dentro da moldura, também no desktop. É o estilo do site para `compare-table`, e não foi alterado aqui.
