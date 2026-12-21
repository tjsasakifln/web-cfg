# Pauta: reescrita dos artigos em noindex por procura de busca

**Data:** 2026-12-21 · **Estado:** EXECUTE_NOW, a pedido de Tiago · **Frente:** Inbound Engine · **Alavancas:** distribuição e confiança
**ADR afetada:** nenhuma. **Merge:** só com OK explícito de Tiago.

Volumes do Ubersuggest, Brasil, português, lidos em 21/12/2026. "Vol." é a média mensal de buscas e "SD" a dificuldade orgânica (0 a 100). O volume nacional inclui buscas fora de engenharia: a coluna "Leitura" diz quando isso pesa. Termo sem volume registrado não vira promessa de tráfego.

## Regras comuns a todos os lotes

1. **Conferir a base.** A branch parte de `origin/main` atualizada. Ler `AGENTS.md`, `docs/editorial/AIDA-STANDARD.md`, `docs/campaigns/2026-12-05-reescrita-noindex-lote1.md` (método) e `docs/campaigns/2026-12-06-matriz-estrategia-conteudo.md`.
2. **Triar antes de escrever.** Para cada artigo, achar a página indexável que já responde à mesma busca. Decidir: `REESCREVER` (intenção própria), `CONSOLIDAR` (mesma intenção; proposta de 301 para a dona, sem executar) ou `MANTER` (sem procura nem utilidade própria). Vários artigos fracos podem virar um guia forte. Não liberar página que dispute consulta com um pilar ou com outro guia.
3. **Escolher o termo.** Um termo principal por página, com os secundários naturais. Completar a pesquisa no Ubersuggest (`match_keywords`, até 3 sementes por chamada, `locId` 2076, `language` `pt`). A conta tem 150 relatórios por dia, divididos entre quatro sessões: até 20 consultas por lote. `refresh` e `keyword_metrics` gastam cota: não usar.
4. **Superar quem está na primeira página.** Conferir os resultados atuais do termo e entregar o que falta neles: resposta nas primeiras linhas, exemplo numérico recalculável, tabela, modelo de texto pronto para uso ou checklist, fonte primária com artigo da lei. Título até 65 caracteres com a marca, descrição de 140 a 160, um H1.
5. **Verdade.** Conferir cada artigo de lei e acórdão no texto oficial. Exemplo é rotulado como hipotético. Sem caso, cliente, número ou promessa inventados. CONFENGE é serviço de engenharia, não advocacia: tratar prova técnica, cálculo e documento, e indicar assessoria jurídica quando o passo for jurídico.
6. **Ponte comercial.** Cada guia leva ao serviço do assunto, com contato contextual já existente. Sem reverificação por calendário e sem ressalva defensiva.
7. **Páginas travadas.** Não alterar e registrar como decisão de Tiago: `aditivo-qualitativo-quantitativo`, `glosa-de-medicao-obra-publica` e `medicao-de-obra-publica-rejeitada` (issue 127), `custos-indiretos-atraso-administracao-obra` e `jogo-de-planilha-aditivo-obra-publica` (bytes presos a `scripts/organic/tests/test_inb08_owned_routes.py`). Também não tocar nos pilares de `data/bofu-dominance/frozen-specs/hashes.json`.
8. **Arquivos do lote.** Cada lote altera só os `index.html` dos seus artigos, um teste próprio que refaz as contas (`scripts/site/test_rewrite_noindex_lote_<letra>.py`) e o registro `docs/campaigns/2026-12-21-reescrita-noindex-lote-<letra>.md`. Deixar cada artigo reescrito com canônica própria e `index,follow`.
9. **Arquivos compartilhados ficam com a integração.** Não alterar sitemaps, `_redirects`, hub `/conteudos/`, matriz e disposição de URLs, contratos de consulta, hashes, `package.json` ou relatórios gerados. Descrever no registro do lote o que cada um precisa receber. Assim os quatro lotes não conflitam.
10. **Máquina.** Há pouca memória livre. Rodar só o teste do lote, `scripts/site/test_article_word_counts.py` e as checagens de texto da página. Não rodar a suíte completa nem `build:site`: isso é da integração. Conferir a página em 360 e 1280 px.
11. **Entrega.** Commit na branch do lote, sem push e sem PR. O relatório final traz a tabela URL, decisão, termo, volume, SD, título novo e página dona vizinha, e o que depende de Tiago.

## Lote A: reequilíbrio, custos e riscos

| Termo | Vol. | SD | Leitura |
| --- | ---: | ---: | --- |
| fato do príncipe | 2.900 | 19 | Público de direito e concurso; vale como seção com exemplo de obra |
| teoria da imprevisão | 1.000 | 18 | Idem |
| reequilíbrio econômico financeiro do contrato | 590 | 17 | Intenção central; conferir a página dona |
| empreitada por preço global | 590 | 16 | Intenção central |
| reequilíbrio econômico financeiro | 390 | 24 | Conferir o pilar |
| fato da administração e fato do príncipe | 260 | 17 | Comparação |
| matriz de riscos lei 14133 | 210 | 15 | Intenção central |
| reequilíbrio econômico financeiro do contrato lei 14.133 modelo | 70 | 6 | Quem busca quer modelo |
| administração local de obra tcu | 70 | 5 | Qualificado |
| pedido de reequilíbrio econômico financeiro | 50 | 6 | Muito qualificado |
| empreitada por preço global ou unitário | 50 | 5 | Comparação |
| teoria da imprevisão contratos administrativos | 50 | 6 | Qualificado |
| administração local de obra | 40 | 6 | Qualificado |
| justificativa para reequilíbrio econômico financeiro | 30 | 6 | Muito qualificado |
| jogo de planilha licitação | 30 | 8 | Página travada |
| como calcular o reequilíbrio econômico financeiro do contrato | 20 | 7 | Muito qualificado |
| planilha reequilíbrio econômico financeiro xls | 20 | 7 | Quem busca quer planilha |

Artigos em `/conteudos/`: `pedido-de-reequilibrio-negado`, `documentos-reequilibrio-obra-publica`, `notas-fiscais-reequilibrio-contrato`, `curva-abc-reequilibrio-contrato`, `aumento-material-reequilibrio-contrato-publico`, `evento-previsivel-consequencias-incalculaveis-reequilibrio`, `reequilibrio-antes-da-prorrogacao-contrato`, `reequilibrio-apos-fim-do-contrato`, `reequilibrio-empreitada-preco-global`, `custos-indiretos-atraso-administracao-obra` (travada), `administracao-local-prolongada-obra-publica`, `aceleracao-obra-publica-custo-adicional`, `prova-custos-adicionais-obra-publica`, `jogo-de-planilha-aditivo-obra-publica` (travada), `clausula-matriz-risco-abusiva-edital`, `demora-decisao-administracao-contrato-obra`.

## Lote B: aditivos, medição e prova documental

| Termo | Vol. | SD | Leitura |
| --- | ---: | ---: | --- |
| diário de obra | 14.800 | 17 | Busca de navegação e aplicativo; conferir a página dona |
| termo aditivo | 2.400 | 20 | Inclui estágio, FIES e aluguel |
| aditivo de contrato | 2.400 | 18 | Inclui aluguel e trabalho |
| aditivo contratual | 1.600 | 14 | Genérico, dificuldade baixa |
| fiscal de contrato | 480 | 14 | Público também é o servidor |
| boletim de medição | 390 | 12 | Intenção central; conferir a página dona |
| como fazer aditivo de contrato | 390 | 13 | Genérico |
| art 124 lei 14133 | 320 | 19 | Intenção central de `art-124-alteracao-contratual-obra` |
| o que é glosa de pagamento | 260 | 15 | Pertence ao pilar de medições |
| medição de obra | 210 | 12 | Intenção central; conferir a página dona |
| planilha de medição de obra | 170 | 14 | Quem busca quer planilha |
| fiscal de contrato lei 14133 | 140 | 19 | Qualificado |
| glosa contratual | 110 | 18 | Pertence ao pilar de medições |
| como fazer medição de obra | 70 | 21 | Qualificado |
| exemplo de diário de obra preenchido | 50 | 12 | Quem busca quer exemplo |
| aditivo de contrato lei 14133 | 40 | 5 | Muito qualificado |
| aditivo contratual lei 14133 | 30 | 6 | Muito qualificado |
| ordem de serviço obra | 20 | 7 | Qualificado |

Artigos em `/conteudos/`: `aditivo-qualitativo-quantitativo` (travada), `compensacao-acrescimo-supressao-aditivo`, `preco-de-item-novo-aditivo-obra-publica`, `quantitativo-insuficiente-planilha-obra-publica`, `servico-nao-previsto-na-planilha-obra-publica`, `servico-executado-sem-termo-aditivo`, `servico-executado-sem-projeto-aprovado`, `indenizacao-servico-extracontratual-obra-publica`, `erro-de-projeto-gera-aditivo-obra-publica`, `mudanca-metodo-construtivo-obra-publica-aditivo`, `controle-mudancas-obra-publica`, `parcela-incontroversa-medicao-contrato-publico`, `glosa-de-medicao-obra-publica` (travada), `medicao-de-obra-publica-rejeitada` (travada), `ata-reuniao-ordem-servico-obra-publica`, `comunicacao-fiscal-contrato-obra-publica`, `erros-comunicacao-contrato-publico-construtora`, `divergencia-diario-obra-fiscalizacao`, `registro-contemporaneo-pleito-obra`, `pleito-tecnico-obra-publica`, `cronologia-contrato-obra-publica`, `auditoria-contrato-obra-publica-mensal`. Em `/lei-14133-obras/`: `art-124-alteracao-contratual-obra`, `parcela-incontroversa-medicao-pagamento` (estas duas dependem da aprovação do registro editorial).

## Lote C: atraso, prazo e paralisação

| Termo | Vol. | SD | Leitura |
| --- | ---: | ---: | --- |
| cronograma de obra | 1.600 | 16 | Já há guias de cronograma: conferir antes |
| modelo de cronograma de obra | 390 | 12 | Idem |
| obra paralisada | 210 | 18 | Inclui notícia |
| como fazer um cronograma de obra | 110 | 27 | Conferir a página dona |
| atraso na obra | 50 | 22 | Inclui comprador de imóvel na planta |
| parecer jurídico prorrogação de prazo contratual lei 14133 | 30 | 7 | Qualificado, passo jurídico |
| atraso na obra construtora | 20 | 21 | Misto |
| multa por atraso na obra | 10 | 21 | Qualificado |

Sem volume registrado: "prazo de vigência e prazo de execução", "prorrogação de prazo contratual", "reprogramação de obra". Ampliar a pesquisa com outras sementes antes de decidir.

Artigos em `/conteudos/`: `como-provar-atraso-obra-publica`, `atraso-projeto-executivo-obra-publica`, `frente-de-servico-nao-liberada-obra`, `interferencia-concessionaria-obra-publica-atraso`, `ordem-paralisacao-obra-publica-custos`, `reprogramacao-cronograma-obra-publica`, `prazo-vigencia-prazo-execucao-contrato-obra`, `pedido-prorrogacao-prazo-antes-vencimento`, `plano-recuperacao-obra-atrasada`, `recuperar-contrato-obra-publica-problematico`, `notificacao-impacto-prazo-custo-obra`. Em `/lei-14133-obras/`: `atraso-imputavel-administracao` (depende da aprovação do registro editorial).

## Lote D: sanções, extinção, subcontratação e proposta

| Termo | Vol. | SD | Leitura |
| --- | ---: | ---: | --- |
| subcontratação | 880 | 11 | Inclui frete e CT-e |
| multa contratual | 880 | 17 | Dominado por aluguel e consumo |
| o que é subcontratação | 260 | 13 | Inclui frete |
| subcontratação lei 14133 | 170 | 10 | Muito qualificado |
| consórcio de empresas | 170 | 31 | Genérico |
| análise de edital | 40 | 22 | Inclui concurso e leilão |
| documentos de habilitação lei 14133 | 40 | 6 | Muito qualificado |
| subcontratação licitação | 30 | 18 | Muito qualificado |
| rescisão de contrato administrativo unilateral | 30 | 7 | Qualificado |
| infrações e sanções administrativas lei 14133 | 20 | 6 | Muito qualificado |
| rescisão de contrato administrativo | 20 | 6 | Qualificado |
| constituição de consórcio de empresas para licitação | 10 | 5 | Muito qualificado |

Sem volume registrado: "visita técnica licitação", "substituição de responsável técnico", "dosimetria lei 14133". Ampliar a pesquisa com outras sementes antes de decidir.

Artigos em `/conteudos/`: `culpa-sancao-atraso-contrato-publico`, `dosimetria-multa-contrato-administrativo`, `multa-atraso-parcial-contrato-publico`, `multa-contrato-obra-publica-defesa`, `extincao-contrato-culpa-administracao`, `extincao-contrato-obra-publica-pelo-contratado`, `suspensao-execucao-contrato-publico-contratado`, `troca-responsavel-tecnico-contrato-publico`, `manutencao-habilitacao-contrato-publico`, `subcontratacao-obra-publica-autorizacao`, `consorcio-subcontratacao-obra-publica`, `visita-tecnica-licitacao-obra-publica`, `analise-edital-obra-publica-construtora`, `consultoria-b2g-engenharia-construtora`, `consultoria-contrato-obra-publica-construtora`.

## Fora dos lotes

Nove endereços em `noindex` já têm 301 para a página dona em `_redirects` e não voltam.

## Medição e reversão

Search Console por página em 14 e 28 dias depois da publicação: indexação, impressões, posição e efeito na página dona vizinha. Reversão por URL: devolver o `noindex,follow` e retirar do hub e dos sitemaps.
