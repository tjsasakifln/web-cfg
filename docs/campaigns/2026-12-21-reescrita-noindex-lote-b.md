# Reescrita dos artigos em noindex, lote B: aditivos, medição e prova documental

**Data:** 2026-12-21 · **Estado:** EXECUTE_NOW (dez guias reescritos) e VALIDATE (nove consolidações e duas páginas de lei, à espera de Tiago)
**Frente:** INBOUND ENGINE · **Alavancas:** distribuição e confiança · **ADR afetada:** nenhuma
**Branch:** `claude/seo-reescrita-lote-b-205aa5` · **Pauta:** `docs/campaigns/2026-12-21-pauta-reescrita-noindex.md` (sessão de origem)

## Tarefa do visitante e hipótese

Quem chega é engenheiro, orçamentista ou gestor de construtora com contrato público em andamento: um serviço novo, um corte, uma medição ou um pedido parado. Precisa de regra, conta e modelo para resolver o próprio caso.

A hipótese: uma página com um termo só, resposta nas primeiras linhas, exemplo recalculável, modelo preenchido e fonte primária recebe impressões em termos de baixa dificuldade, sem tirar impressões da página vizinha. A primeira página do Google para esses termos traz sobretudo normas e modelos de órgãos públicos e planilhas genéricas, sem a conta explicada.

## Resultado da triagem: 24 páginas

| Decisão | Quantidade |
| --- | --- |
| Reescrita, com `index,follow` | 10 |
| Consolidação por 301 proposta, segue `noindex` | 9 |
| Travada pela issue 127, segue `noindex` | 3 |
| Página de lei com aprovação editorial pendente, segue `noindex` | 2 |

### Reescritas

Volume mensal e dificuldade de SEO (SD) no Ubersuggest, Brasil, em 21/12/2026.

| URL (`/conteudos/…`) | Termo principal | Volume | SD | Título novo | Página vizinha, dona de outra intenção |
| --- | --- | --- | --- | --- | --- |
| `compensacao-acrescimo-supressao-aditivo/` | supressão contratual | 40 | 18 | Supressão contratual: limite de 25% e conta \| CONFENGE | `/conteudos/limite-aditivo-25-50-obra-publica/` |
| `servico-nao-previsto-na-planilha-obra-publica/` | justificativa técnica de aditivo de obra | 10 | 5 | Justificativa técnica de aditivo de obra: modelo \| CONFENGE | `/guias-contratos-obras/checklist-pedido-aditivo/` |
| `servico-executado-sem-termo-aditivo/` | serviço executado sem termo aditivo | sem dado | sem dado | Serviço executado sem termo aditivo: como receber \| CONFENGE | `/conteudos/fiscal-mandou-executar-sem-aditivo/` |
| `erro-de-projeto-gera-aditivo-obra-publica/` | erro de projeto | 70 | 13 | Erro de projeto em obra pública: quem paga \| CONFENGE | `/conteudos/aditivo-empreitada-por-preco-global/` |
| `mudanca-metodo-construtivo-obra-publica-aditivo/` | método construtivo | 170 | 13 | Método construtivo: quem paga a mudança \| CONFENGE | nenhuma |
| `controle-mudancas-obra-publica/` | controle de mudanças em projetos | 10 | 12 | Controle de mudanças em projetos: planilha \| CONFENGE | `/conteudos/gestao-contrato-obra-publica-indicadores/` |
| `ata-reuniao-ordem-servico-obra-publica/` | ordem de serviço de obra | 20 | 7 | Ordem de serviço de obra: modelo e prazos \| CONFENGE | `/conteudos/fiscal-mandou-executar-sem-aditivo/` |
| `comunicacao-fiscal-contrato-obra-publica/` | fiscal de contrato | 480 | 14 | Fiscal de contrato: funções e quem pode ser \| CONFENGE | `/conteudos/fiscal-nao-assina-medicao-obra-publica/` |
| `pleito-tecnico-obra-publica/` | pleito contratual de obra | 0 | 12 | Pleito contratual de obra: como montar \| CONFENGE | `/conteudos/diario-de-obra-pleito-contrato-publico/` |
| `auditoria-contrato-obra-publica-mensal/` | boletim de medição de obra pública | 70 | 6 | Boletim de medição de obra pública: modelo \| CONFENGE | `/conteudos/boletim-medicao-obra-privada/` |

Termos secundários com volume, cobertos na mesma página:

- **Fiscal de contrato:** "gestor e fiscal de contrato" 70/11; "podem ser a mesma pessoa" 70/5; "quem não pode ser fiscal" 70/5; "comissionado" 70/6; "fiscal de contrato lei 14133" 140/19.
- **Ordem de serviço:** "ordem de serviço construção civil" 50/12; modelo em Word 30/9; em PDF 20/9.
- **Boletim de medição:** "planilha de medição de obra" 170/14; "o que é medição de obra" 70/6; "medição de obra para pagamento" 40/10.

Pontos que a tabela não mostra:

- "Método construtivo" e "fiscal de contrato" são termos amplos. Parte de quem busca é estudante ou servidor. As páginas respondem à definição e levam ao caso da construtora.
- "Pleito contratual de obra" e "serviço executado sem termo aditivo" não têm volume medido. Foram mantidas porque o assunto é o mais próximo do serviço contratado e recebem três das consolidações abaixo.
- `auditoria-contrato-obra-publica-mensal/` mudou de assunto e de pilar, de gestão contratual para medições. O endereço ficou o mesmo, para não criar redirecionamento.
- `servico-executado-sem-termo-aditivo/` constava como `consolidar` em `fiscal-mandou-executar-sem-aditivo`. As intenções agora são distintas: a vizinha trata do que fazer antes de executar; esta, de como pedir o pagamento depois. Ela já é destino do 301 de `/lei-14133-obras/servico-executado-sem-termo-aditivo/`.

### Consolidações propostas, não executadas

Nenhuma página indexável aponta hoje para estas nove.

| Origem (`/conteudos/…`) | Destino do 301 | Motivo |
| --- | --- | --- |
| `preco-de-item-novo-aditivo-obra-publica/` | `/lei-14133-obras/preco-item-novo-desconto-proposta/` | Mesma pergunta e mesma regra do art. 127 |
| `quantitativo-insuficiente-planilha-obra-publica/` | `/conteudos/erro-de-projeto-gera-aditivo-obra-publica/` | Virou uma seção com exemplo no guia de erro de projeto |
| `servico-executado-sem-projeto-aprovado/` | `/conteudos/servico-executado-sem-termo-aditivo/` | Virou uma seção do guia |
| `indenizacao-servico-extracontratual-obra-publica/` | `/conteudos/servico-executado-sem-termo-aditivo/` | Mesmo pedido, com outro nome |
| `parcela-incontroversa-medicao-contrato-publico/` | `/lei-14133-obras/parcela-incontroversa-medicao-pagamento/` | Mesma pergunta. Só depois de o destino ser aprovado e indexado |
| `erros-comunicacao-contrato-publico-construtora/` | `/conteudos/comunicacao-fiscal-contrato-obra-publica/` | Mesma dúvida sobre ofícios |
| `divergencia-diario-obra-fiscalizacao/` | `/conteudos/prova-de-medicao-diario-de-obra-fotos/` | Prova da medição já tem dona |
| `registro-contemporaneo-pleito-obra/` | `/conteudos/diario-de-obra-pleito-contrato-publico/` | Registro no diário já tem dona |
| `cronologia-contrato-obra-publica/` | `/conteudos/pleito-tecnico-obra-publica/` | A cronologia virou uma seção do guia |

### Travadas pela issue 127

`/conteudos/aditivo-qualitativo-quantitativo/`, `/conteudos/glosa-de-medicao-obra-publica/` e `/conteudos/medicao-de-obra-publica-rejeitada/` não foram alteradas. Dependem de decisão de Tiago.

## O que cada guia entrega

| Guia | Material pronto para usar | Conta do exemplo (hipotético) |
| --- | --- | --- |
| Supressão contratual | Duas somas separadas e checklist | R$ 660.000,00 de acréscimos (27,50%) e R$ 360.000,00 de supressões (15,00%) em R$ 2.400.000,00 |
| Justificativa técnica | Justificativa preenchida em nove itens | Item novo a R$ 164,03/m³; aditivo de R$ 79.308,60, ou 2,82% |
| Serviço sem termo | Requerimento preenchido | 214 m provados de 260 m: R$ 25.252,00 pelo contrato e R$ 20.330,00 de custo |
| Erro de projeto | Tabela por regime de execução | 296 m² de forma: R$ 27.380,00 em preço unitário e R$ 18.823,75 com tolerância de 5% |
| Método construtivo | Comparação de dois métodos | Diferença de R$ 135.720,00 e 15 dias |
| Controle de mudanças | Planilha com cinco casos | R$ 36.750,00 executados sem termo; acréscimos de 7,34% |
| Ordem de serviço | Ordem preenchida e modelo de ata | 150 dias mais 18 de suspensão: término em 29/06/2026 |
| Fiscal de contrato | Ofício preenchido e frases reescritas | Três dias parados: R$ 14.550,00; decisão até 09/03/2026 |
| Pleito contratual | Cronologia e matriz | 20 + 15 − 8 = 27 dias; R$ 68.418,00 |
| Boletim de medição | Boletim preenchido e seis testes | R$ 91.422,00 no mês; parcela sem divergência de R$ 87.673,20 |

## Fontes conferidas em 21/12/2026

- **Lei nº 14.133/2021**, texto compilado no Planalto: arts. 6º (XXV e XXVII), 7º, 46, 92, 115, 117, 118, 123 a 133, 136, 137, 140, 143, 149 e 183.
- **Decreto nº 11.246/2022**, com as mudanças do Decreto nº 13.031/2026, e **Decreto nº 7.983/2013**, art. 13.
- **TCU:** Acórdãos 1977/2013, 2296/2014, 2619/2019, 2699/2019, 66/2021, 3266/2022, 831/2023, 266/2024 e 1753/2026, do Plenário, e 3576/2019, da Primeira Câmara. O 1977/2013 foi lido nos itens 9.1.5 a 9.1.9; os demais, nos enunciados do manual do TCU.
- **AGU:** Orientações Normativas nº 4/2009 e nº 50/2014.
- **Ubersuggest:** 19 consultas `match_keywords` das 20 permitidas, sem `refresh` nem `keyword_metrics`.

## Verificações

| Verificação | Resultado |
| --- | --- |
| `scripts/site/test_rewrite_noindex_lote_b.py` | aprovado: contas, cabeça, dados estruturados, links, um termo por página, estado das 14 não liberadas e contas do anexo |
| `scripts/site/test_rewrite_noindex_lote1.py` | aprovado |
| `scripts/site/test_article_word_counts.py` | aprovado, exceto `test_complete_published_article_census`, que lê `_site`. O site não foi gerado aqui, por regra da pauta. A contagem dos dez guias é conferida no teste do lote |
| `test_integral_solution_copy.py`, `test_self_deprecating_copy.py`, `test_copy_gates.py` e `lint_editorial_copy.py` | aprovados |
| Telas de 360 e 1280 px, no Chrome | sem rolagem horizontal da página nem erro de JavaScript nas dez. Em 1280 px, só o quadro de quantidades do boletim rola dentro da própria moldura (721 px em 699). No celular, as tabelas rolam na moldura |

A suíte completa e o `build:site` não foram executados, por regra da pauta. Ficam para a integração.

**AIDA (autoavaliação de 0 a 2 por etapa).** As dez páginas têm 2 em atenção, interesse e ação. Em desejo, 2 nas que trazem modelo preenchido com conta (justificativa, serviço sem termo, fiscal, pleito, boletim, ordem de serviço e controle de mudanças) e 1 em supressão, erro de projeto e método construtivo, que trazem conta e checklist sem documento preenchido.

**Correções da releitura adversarial.** O guia de método construtivo atribuía à contratada o risco das "frações de meio"; o art. 6º, XXVII, dá liberdade de inovar nas obrigações de resultado, e a linha foi refeita. O bloco de modelo quebrava em duas colunas no computador, e as tabelas de texto ficavam largas demais; as duas falhas foram corrigidas.

## O que a integração precisa fazer

1. **Hub `/conteudos/` e esquema do diretório:** incluir os dez cartões. O boletim entra em medições.
2. **Sitemaps:** gerar `sitemap.xml` e `sitemap-index.xml` pelo caminho oficial e atualizar `data/organic/sitemap-hygiene.json`.
3. **Disposição:** `seo/content-disposition-2026-08-02.json`, dez itens para `manter`. Em `servico-executado-sem-termo-aditivo`, retirar também `consolidate_into`.
4. **Matriz de URLs:** `docs/seo/URL-DISPOSITION-MATRIX.csv` e `.json`.
5. **Contrato de medições:** em `data/organic/medicoes-glosas-query-ownership.v1.json`, criar a intenção `boletim_medicao_obra_publica`, com dona em `/conteudos/auditoria-contrato-obra-publica-mensal/`, e refixar o hash no mapa de decisão do comprador.
6. **Governança e censos:** `data/organic/noindex-governance-registry.json`, censo de metadados de busca e imagens sociais, que ainda trazem os títulos antigos.
7. **Conferir os hashes:** nenhum hash foi alterado neste lote.
8. **Rótulo em `scripts/pseo/render.py`, linha 206:** ainda chama o guia de "Serviço não previsto na planilha". O endereço segue válido; o teste `test_production_audit.py` fixa esse rótulo.
9. **Consolidações, se aprovadas:** `_redirects`, `data/organic/legacy-url-inventory.json` e `SUPERSEDED_URLS`. O teste `test_rewrite_noindex_lote1.py` exige hoje que duas delas sigam em `noindex`, e `scripts/site/test_ui_geometry.mjs`, linha 2531, abre `preco-de-item-novo-aditivo-obra-publica`. Os dois testes precisam mudar junto.
10. **Termo "apostilamento":** pertence ao lote C, em `/conteudos/reprogramacao-cronograma-obra-publica/`. Aqui a apostila só é citada.

## O que depende de Tiago

1. OK para o merge.
2. Aprovar ou recusar cada um dos nove 301.
3. Decidir as três páginas travadas pela issue 127.
4. Aprovar, como revisor nomeado, os textos das duas páginas de lei e incluí-las em uma coorte (anexo).

## Medição

- **Analytics:** nada novo foi instrumentado. Valem os eventos já existentes nos links de WhatsApp e formulário.
- **Search Console:** impressões, posição e cliques por página, 14 e 28 dias depois da indexação, para o guia e para a página vizinha.
- **Critério:** o guia fica se ganhar impressões no próprio termo sem que a vizinha perca posição no dela. Se as duas aparecerem para a mesma consulta, a mais fraca é consolidada.
- **Tempo até a evidência:** 28 dias depois da indexação.
- **Dono dos dados:** Search Console e GA4 da CONFENGE. Nenhum dado pessoal foi tratado.

## Reversão

Por página: voltar `robots` para `noindex,follow`, retirar do hub e do sitemap e devolver a disposição para `noindex`. Para desfazer o lote inteiro, reverter o commit. Nenhuma rota, redirecionamento ou dado de lead mudou.

## Anexo: textos propostos para as duas páginas de lei

As páginas e os arquivos em `data/editorial/pages/` **não foram alterados**, e nenhuma aprovação foi registrada.

### O que falta para aprovar e indexar

1. Aplicar o texto em `data/editorial/pages/<page_id>.json`. Título, descrição, corpo, fontes e dispositivos entram no hash material; qualquer mudança leva a página a `REVIEW_REQUIRED`.
2. Rodar `npm run editorial:build` e `npm run editorial:truth:write`, e gerar o preview.
3. Incluir as duas páginas em uma coorte. Hoje `scripts/editorial/cohort.py` só libera `guia-checklist-aditivo` e `lei-item-novo-desconto`; com `--indexable`, o CLI recusa qualquer outra com `outside_first_cohort_not_indexable`.
4. Tiago revisa o preview e roda `scripts/editorial/approve_cli.py`, uma página por vez, com o hash novo, as fontes e a lista de conferência. Agente e CI não aprovam.
5. Só então retirar o `noindex`, incluir no sitemap e executar o 301 de `parcela-incontroversa-medicao-contrato-publico/`.

### `lei-art124-alteracao-obra` · `/lei-14133-obras/art-124-alteracao-contratual-obra/`

- **Termo:** art 124 lei 14133 (320/19). Secundários: "alteração contratual lei 14133" 30/5 e "aditivo de contrato lei 14133" 40/5.
- **Vizinhas:** o limite percentual fica em `/conteudos/limite-aditivo-25-50-obra-publica/`; a justificativa, em `/conteudos/servico-nao-previsto-na-planilha-obra-publica/`.
- **Título:** `Art. 124 da Lei 14.133: quem pode alterar o contrato`
- **Descrição:** `Art. 124 da Lei 14.133 explicado para obras: alteração unilateral e por acordo, limites do art. 125, exemplo com conta e documentos do termo aditivo.`
- **Dispositivos:** arts. 124, 125, 126, 127, 128, 130, 132 e 136.

**Resposta direta.** O art. 124 da Lei nº 14.133/2021 permite alterar o contrato, com justificativa, de duas formas. A Administração altera sozinha quando modifica o projeto ou as especificações, ou quando aumenta ou diminui quantidades. As partes alteram por acordo para trocar a garantia, mudar o regime de execução ou a forma de pagamento e restabelecer o equilíbrio econômico-financeiro. Em obra, a mudança é formalizada por termo aditivo antes da execução, salvo antecipação justificada, com formalização em até um mês (art. 132).

**Tabela nova: qual hipótese se aplica**

| Situação na obra | Hipótese | O que juntar |
| --- | --- | --- |
| O projeto ou a especificação mudou | Inciso I, alínea "a", unilateral | Projeto revisado, justificativa e planilha comparativa |
| Só a quantidade mudou | Inciso I, alínea "b", unilateral, nos limites do art. 125 | Memória de quantidades e percentual acumulado |
| O regime de execução deixou de servir | Inciso II, alínea "b", por acordo | Verificação técnica de que os termos originais são inaplicáveis |
| O custo subiu por fato imprevisível | Inciso II, alínea "d", por acordo | Evento, matriz de riscos e cálculo do desequilíbrio |
| Passou a data-base do reajuste | Não é alteração. Apostila, art. 136 | Índice e data-base do contrato |

**Exemplo novo (hipotético).** Reforma de escola, contrato de R$ 1.800.000,00. O órgão troca a impermeabilização de 640 m². O sistema antigo custava R$ 78,00/m²; o novo tem referência de R$ 131,00/m², e a proposta equivale a 90% do orçamento-base.

| Conta | Memória | Resultado |
| --- | --- | --- |
| Supressão do sistema antigo | 640 × R$ 78,00 | R$ 49.920,00, ou 2,77% |
| Valor unitário do sistema novo | R$ 131,00 × 0,90 | R$ 117,90 |
| Acréscimo do sistema novo | 640 × R$ 117,90 | R$ 75.456,00, ou 4,19% |
| Efeito no valor do contrato | R$ 75.456,00 − R$ 49.920,00 | R$ 25.536,00 |

É mudança de especificação: inciso I, alínea "a". As duas somas entram separadas no art. 125. Como a obra é reforma de edifício, o limite de acréscimos é de 50%; o de supressões continua em 25%.

**Outras mudanças no corpo**

- Incluir o § 1º: falha de projeto que leve à alteração exige apurar a responsabilidade do responsável técnico.
- Incluir o Acórdão nº 1753/2026-Plenário: alterações qualitativas e consensuais também se sujeitam ao art. 125, com exceção motivada.
- Retirar a seção "Ressalva" e a menção à data de verificação no meio do texto.
- Corrigir a pontuação solta em "outras atualizações listadas .  não é atalho".
- Trocar "Roteiro de ação (48–72h)" por "Passo a passo", sem prazo sem fonte.
- Trocar "Item sem preço unitário demanda regra própria (art. 127 e seguintes)", nas perguntas, por "O art. 127 aplica ao preço de referência a relação entre a proposta e o orçamento-base".

### `lei-parcela-incontroversa` · `/lei-14133-obras/parcela-incontroversa-medicao-pagamento/`

- **Termo:** parcela incontroversa (90/19).
- **Vizinhas:** o boletim fica em `/conteudos/auditoria-contrato-obra-publica-mensal/`; a contestação da glosa, no pilar `/medicoes-glosas-obras-publicas/`.
- **Título:** `Parcela incontroversa na medição: cálculo e pedido`
- **Descrição:** `Parcela incontroversa é a parte da medição que ninguém contesta. Veja o art. 143 da Lei 14.133, a conta por item e o modelo de pedido de liberação.`
- **Dispositivos:** arts. 141 e 143.

**Resposta direta.** Parcela incontroversa é a parte da medição sobre a qual não há divergência. O art. 143 da Lei nº 14.133/2021 manda liberá-la no prazo previsto para pagamento quando a controvérsia for sobre dimensão, qualidade ou quantidade do que foi executado. Para pedir, separe a medição item a item, some os valores contestados, subtraia do total e peça o processamento do restante. A parte contestada segue em discussão própria.

**Exemplo novo (hipotético).** Medição de R$ 386.400,00, com dois itens contestados.

| Conta | Memória | Resultado |
| --- | --- | --- |
| Revestimento contestado por qualidade | 48 m² × R$ 112,50 | R$ 5.400,00 |
| Aterro contestado por quantidade | 35 m³ × R$ 214,00 | R$ 7.490,00 |
| Total em discussão | Soma | R$ 12.890,00 |
| Parcela incontroversa | R$ 386.400,00 − R$ 12.890,00 | R$ 373.510,00, ou 96,66% da medição |

**Modelo novo de pedido.** "Na medição nº [número], de R$ 386.400,00, a fiscalização contestou 48 m² de revestimento e 35 m³ de aterro, que somam R$ 12.890,00. Os demais itens não foram contestados. Com base no art. 143 da Lei nº 14.133/2021, requer-se a liberação de R$ 373.510,00 no prazo contratual de pagamento. Os dois itens contestados serão tratados em documento próprio, com a memória e as provas complementares."

**Outras mudanças no corpo**

- Trocar a abertura "A medição inteira trava por 8% de divergência" por "A medição inteira para por causa de dois itens. O art. 143 manda liberar o resto.", coerente com o exemplo.
- Retirar "Marque contestados versus aceitos (explícita ou tacitamente…)": a lei não trata de aceite tácito. Usar "Marque os itens que a fiscalização contestou por escrito".
- Incluir a pergunta "O que é parcela incontroversa?", com a definição da resposta direta.
- Retirar a seção "Ressalva" e o parágrafo final solto; corrigir a pontuação solta em "prova técnica .  em trilha" e "não impugnadas .  tende".
