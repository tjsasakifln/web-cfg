# Calculadora de fossa séptica, filtro e sumidouro

**Decisão:** EXECUTE_NOW (pedido de Tiago em 28/12/2026). **Frente:** Inbound Engine. **Alavancas:** distribuição e
confiança. **Tempo até evidência:** uso da calculadora em 7 dias; busca em 28 dias depois de o Google reler a página.
**ADR afetada:** nenhuma. Sem rota, canônica, preço, formulário de contato ou oferta nova.

**Tarefa do visitante.** Saber o tamanho da fossa, do filtro e do sumidouro da própria casa e ver a conta aberta.

**Hipótese de aquisição.** Quem busca dimensionamento quer o número do seu caso. Uma conta com os dados da casa dá motivo
para abrir a página mesmo quando a busca já mostra a fórmula.

**Hipótese de conversão.** Sem a taxa do teste de percolação não há área de sumidouro. Essa falta, somada às distâncias no
lote, leva ao projeto hidrossanitário, já ligado no guia.

## Método

Só fórmulas, tabelas e limites que o guia já publicava (NBR 17076:2024, itens 5.11 e Anexos A, D e K).

| Parte | Conta | Casa de 5 pessoas, padrão médio |
|---|---|---:|
| Fossa | V = 1.000 + N × (q × T + K × Lf) | 1.975 L |
| Filtro | Vu = 1,6 × N × q × T, até 1.500 L/dia | 1.040 L |
| Sumidouro | A = Q ÷ Tx, com Tx do ensaio | 13 m² com Tx de 0,05 |

- Acima de 1.500 L por dia o filtro não recebe número: o guia não publica o tempo de detenção dessas faixas.
- Sem a taxa do ensaio, o sumidouro mostra "Falta o teste" e nenhuma área.
- Acima de 12.000 L por dia a calculadora recusa a conta. O limite de DBO é avisado no texto, porque o guia não traz a
  carga por pessoa.
- O teto de 1 m³/m²/dia no campo da taxa só pega troca de unidade. Não é limite da norma.
- O filtro é o volume da fórmula. Um eventual volume mínimo do Anexo D não consta do guia e precisa ser conferido na norma.

As casas de 4 e 6 pessoas resolvidas no estudo do IFSC citado no guia dão os mesmos resultados e estão nos testes.

## Dono, medição e reversão

Texto e campos em `scripts/site/search_gap_onda7.py`, gerados por `publish_search_gap_guides.py`. Conta em
`assets/modelos/fossa-septica.mjs`. Testes em `tests/fossa-septica.test.mjs`, dentro de `npm run test:tool-compute`.

`tool_start` e `tool_complete` com `tool=fossa-septica-nbr-17076`. Os dados digitados ficam no navegador e não entram nos
eventos. Para reverter, desfazer o merge: não há dado persistido nem migração.
