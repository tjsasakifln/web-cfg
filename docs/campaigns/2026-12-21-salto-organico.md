# Salto orgânico: links internos, seis guias e calculadora de traço

**Decisão:** EXECUTE_NOW (pedido de Tiago em 21/12/2026). **Frente:** Inbound
Engine. **Alavancas:** distribuição e confiança. **Tempo até evidência:** 14 dias
para a indexação e 28 dias para cliques, contados da publicação.

**Tarefa do visitante.** Resolver a dúvida técnica na própria página (quantas
latas de areia, o que o filtro faz, se o piso estufado é perigoso) e chegar ao
projeto, laudo ou ferramenta do assunto.

## Diagnóstico

Fontes: Ubersuggest, Search Console (20/11 a 19/12/2026) e inspeção de índice de
356 URLs do sitemap em 21/12/2026.

| Achado | Evidência |
|---|---|
| 314 URLs indexadas e 42 fora do índice | API de inspeção de URL |
| Das 42, 18 detectadas, 12 desconhecidas, 7 rastreadas sem indexar e 5 com leitura antiga de `noindex` | Mesma inspeção |
| Páginas fora do índice com poucos links internos, em geral de 1 a 6 | Rastreio do HTML publicado |
| Nota 86 no Ubersuggest, puxada por 50 páginas `noindex` | Rastreio de 21/12/2026 |
| Autoridade 12 e 165 domínios de referência | Ubersuggest |

A ligação entre poucos links e a falta de indexação é a hipótese deste trabalho,
não um fato provado. A nova inspeção é o teste.

## Mudanças

1. **Links internos.** `scripts/site/related_guide_links.py` liga 37 guias fora
   do índice, mais 6 já exibidos pelo Google e pouco ligados, a guias indexados
   do mesmo assunto. O gerador de guias, o render editorial e a reescrita do
   cluster de orçamento usam o mesmo mapa.
2. **Seis guias reforçados.** Traço de concreto, fossa séptica, piso estufado,
   aterramento, taxa de aço e leitura de projeto estrutural.
3. **Calculadora de materiais para concreto** sem função estrutural, com a
   distinção entre resistência média e fck.
4. **Links para `noindex`.** Cinco páginas passam a apontar para o guia
   indexável equivalente. As páginas-pilar protegidas não mudaram.

O guia de SINAPI desonerado e o `/cad/`, em medição desde 12/12, mantêm título e
descrição. O de SINAPI ganha só o cartão de links na lateral.

## Fontes e método

- Traços: Barboza e Bastos, UNESP Bauru, tabelas 3 e 5. As resistências são
  médias de dosagem. O fck usa `média − 1,65 × 7 MPa`, com o desvio da condição
  de preparo C.
- Filtro anaeróbio: NBR 17076:2024, Anexo D, pelo TCC do IFSC de 2025.
- Juntas de piso: NBR 13753 de 1996, citada por artigo da Cerâmica Industrial.
- Peso do aço: área da barra × 7.850 kg/m³.

## Medição

Search Console por URL: indexação, impressões, cliques e posição. Na calculadora,
`tool_start` e `tool_complete` com `tool=traco-concreto-materiais`, sem as
medidas digitadas.

**Contratos.** Rotas, canônicas, família `editorial-library` e pontes comerciais
sem mudança. Sem preço ou oferta nova. ADR-STRAT-002 e ADR-STRAT-004 preservadas.

## Reescrita dos artigos em noindex

A pedido de Tiago, 34 artigos foram reescritos em quatro lotes, com termos
pesquisados no Ubersuggest, e passam a `index`. O sitemap vai de 356 para 390
URLs. Registros: `2026-12-21-reescrita-noindex-lote-a.md` a `-lote-d.md`; pauta:
`2026-12-21-pauta-reescrita-noindex.md`.

- Biblioteca, sitemaps, matriz de disposição, imagens de compartilhamento e
  contagem de palavras acompanham os textos novos.
- Cada guia novo recebe pelo menos três links de guias já indexáveis.
- O boletim de medição de obra pública entra no contrato de posse de consultas do
  grupo de medições.
- A trava da issue 127 foi encerrada por Tiago só para a página de vigência.

**Fora deste PR.** Os 301 propostos pelos lotes, as três páginas da Lei 14.133
que dependem de aprovação editorial e as páginas ainda travadas.

**SmartLic.** Decisão de Tiago em 21/12/2026: a data de revisão das URLs retidas
registra a última decisão e não vence. As URLs seguem fechadas, sem destino.

**Reversão.** Reverter o merge. Não há dado persistido nem migração.
