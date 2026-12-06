# Recursos de busca orgânica em Google Brasil

**Decisão** · EXECUTE_NOW para as tarefas abaixo, VALIDATE para escalar.
**Frente** · Inbound Engine. **Alavancas** · distribuição e dados.

As oportunidades vêm da rodada Antares de 06/12, reconciliada com o SHA
servido, sitemaps e 15 PRs abertos no início da pesquisa. O Search Console
registrou 170 cliques na propriedade em 05/11–02/12, dos quais 38 em
`/cad/` no corte por página. O autocomplete Google BR mostrou a linguagem
das tarefas. Não foi medido volume nacional de pesquisa por termo.

| PR de entrega | Tarefa | URL pública |
| --- | --- | --- |
| [#967](https://github.com/tjsasakifln/web-cfg/pull/967) | Converter DWG ↔ DXF ou mudar a versão | `/cad/`, sem nova canônica |
| [#967](https://github.com/tjsasakifln/web-cfg/pull/967) | Baixar RDO de obra privada em Excel | `/conteudos/diario-de-obra-excel/` |
| [#968](https://github.com/tjsasakifln/web-cfg/pull/968) | Levantar quantidades de materiais antes dos preços | `/conteudos/planilha-quantitativo-materiais/` |
| [#969](https://github.com/tjsasakifln/web-cfg/pull/969) | Preencher um memorial descritivo em Word | `/conteudos/modelo-memorial-descritivo-obra/` |
| [#970](https://github.com/tjsasakifln/web-cfg/pull/970) | Comparar avanço físico previsto e realizado em Excel | `/conteudos/cronograma-de-obra-excel/` |
| [#971](https://github.com/tjsasakifln/web-cfg/pull/971) | Levantar cargas residenciais e comparar cenários em Excel | `/conteudos/planilha-demanda-eletrica-residencial/` |
| [#972](https://github.com/tjsasakifln/web-cfg/pull/972) | Estimar peças para alvenaria de vedação | `/conteudos/calculadora-de-tijolos-por-m2/` |
| [#973](https://github.com/tjsasakifln/web-cfg/pull/973) | Converter KML, Shapefile e GeoJSON no navegador | `/conteudos/converter-kml-shp/` |
| [#974](https://github.com/tjsasakifln/web-cfg/pull/974) | Consultar código no XLSX oficial do SINAPI sem criar orçamento | `/conteudos/consultar-composicao-sinapi-online/` |
| [#975](https://github.com/tjsasakifln/web-cfg/pull/975) | Plotar DWG em PDF e conferir a escala | `/conteudos/converter-dwg-para-pdf/` |

## Aquisição, autoria e limites

Os PRs separam a intenção e a revisão de cada recurso. A integração entrega
as mudanças de biblioteca, sitemap e roteiro de release em um único estado
consistente, com os mesmos gates obrigatórios de main. Não há pacote de
checkout, canal, tratamento de dados pessoais ou fonte comercial nova.

Os modelos são de autoria da CONFENGE e os exemplos são identificados como
didáticos. Planilhas, Word, calculadora, GIS e CAD passaram por provas do
arquivo ou da tarefa. A prancha de QA foi medida em 120 mm físicos para uma
cota de 6.000 mm, em A4 e 1:50. KML → SHP → KML foi conferido com coordenada
e atributo de exemplo. A consulta SINAPI usa o arquivo oficial selecionado
pelo visitante, sem catálogo pré-carregado. Não replica coleta do extra-cli
nem promete preço atual fora do relatório aberto.

As rotas pertencem à biblioteca existente. A captura contextual usa a via
de contato institucional já operante. Não há novo formulário. A ativação de
uma ação não equivale a pedido, oportunidade ou contrato. ADR-STRAT-002 e
ADR-STRAT-004 preservadas.

## Pós-publicação e reversão

Provar SHA servido, HTTP 200, canônica, sitemap e download ou uso no
navegador. Inspecionar cada URL no Search Console em D0 e após rastreamento.
No CAD, proteger os cliques existentes para abrir e editar em uma comparação
de 28 dias por consulta e URL. Nos novos recursos, separar clique de busca,
ação de download ou execução, recibo e oportunidade. Não tratar sitemap
ou inspeção da versão antiga como indexação da release.

A reversão pode ser por tarefa. Remova seu conteúdo, ativo, card e entradas
de descoberta, mantenha canônicas alheias e valide a regressão dos downloads
e da captura. Para o CAD, reverta somente o destaque e o roteiro adicionado.
