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
| Nota 87 no Ubersuggest, com um único quesito: 50 páginas `noindex` | Última auditoria concluída |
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

**Fora deste PR.** Os artigos em `noindex` pedem reescrita com aprovação humana.
Enquanto existirem 50 páginas `noindex` no rastreio, a nota do Ubersuggest fica
abaixo de 100.

**Reversão.** Reverter o merge. Não há dado persistido nem migração.
