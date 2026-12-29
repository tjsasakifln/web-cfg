# Gerador de ETP: exposição na busca por "gerar ETP online"

**Decisão:** EXECUTE_NOW, pedido do fundador de 29/12/2026. **Frente:** INBOUND ENGINE.
**Alavanca:** distribuição. **Tempo até evidência:** 28 dias depois de o Google reler a página.
**ADR afetada:** nenhuma. Sem rota, canônica, preço, crédito, limite ou lógica nova.

**Tarefa do visitante.** Gerar a minuta do Estudo Técnico Preliminar no navegador, ou ver um modelo preenchido antes de começar.
**Hipótese de aquisição.** Nomear a tarefa ("gerador de ETP online") e responder a "modelo de ETP preenchido" com os 13 incisos faz a página
concorrer com os geradores que hoje ocupam a primeira página. **Hipótese de conversão.** Quem lê o modelo segue para a entrevista.

## Demanda (Ubersuggest, Brasil, português, lida em 29/12/2026)

| Termo | Buscas/mês | Dificuldade |
|---|---|---|
| etp | 6.600 | 20 |
| etp licitação | 1.000 | 17 |
| etp digital | 1.000 (busca pelo sistema federal) | 17 |
| estudo técnico preliminar | 880 | 17 |
| modelo de etp | 170 | 16 |
| modelo de etp preenchido | 170 | 13 |
| estudo técnico preliminar lei 14133 | 170 | 15 |
| etp lei 14133 | 40 | 16 |
| etp com ia | 10 | 15 |
| como fazer etp | 20 | 17 |
| gerador de etp, gerar etp online | sem volume registrado | 12 |

Os termos de "gerador" têm pouca busca e intenção direta; os de "modelo" têm mais busca e pedem um exemplo completo.

## O que mudou

| Fragilidade | Correção |
|---|---|
| Título, H1 e descrição não diziam que a geração é online nem que usa IA, termo comum entre os concorrentes | H1 e descrição dizem "online com IA"; o título diz "com IA"; a descrição anuncia o modelo preenchido |
| O "modelo preenchido" eram três parágrafos de raciocínio | Exemplo fictício nos 13 incisos, com tabela de alternativas e memória de cálculo |
| Nenhuma resposta curta sobre como gerar online | Pergunta nova, visível e no `FAQPage`, com conta e crédito declarados |
| O visitante só sabia do fornecedor de redação na etapa de emissão | Abertura e pergunta própria dizem o que a IA faz e o que ela não faz |
| Poucos links internos | Dois guias que tratam de decisões do órgão e duas ferramentas passam a apontar para a página |
| Data de atualização parada em 26/11 | Data da página e do sitemap em 29/12/2026 |

O título anterior é de 10/12/2026. A troca antes de 28 dias faz parte da decisão de 29/12/2026; a linha de base fica registrada fora do repositório.
Nos dois guias, título, descrição e H1 não mudam.

## Menção a IA

O fundador autorizou em 29/12/2026 citar o uso de IA nesta ferramenta. A regra de 19/09/2026 (nenhuma menção no site) continua valendo para
todas as outras páginas. A exceção está em `data/site/copy-exceptions.json`, só para a sigla e só para esta rota: negação, comparação e
contraste continuam reprovando no `test:ai-mention`.

## Canibalização

`/conteudos/termo-de-referencia-projeto-basico-obra/` responde qual peça usar em obras, e `/lei-14133-obras/` é o hub da lei. Nenhuma disputa
"gerador" ou "modelo de ETP". O modelo fica na própria ferramenta: uma página separada dividiria a mesma intenção.

## Medição e reversão

**Dono:** web-cfg; texto de busca em `data/site/tool-showcase.json`, corpo no HTML da ferramenta. Search Console pela página e pelas consultas
da tabela; na página, os eventos de ferramenta já existentes. **Reversão:** desfazer o commit; não há dado persistido.
