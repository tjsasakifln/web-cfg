# Reescrita dos artigos em noindex, lote C: atraso, prazo e paralisação

**Data:** 2026-12-21 · **Estado:** EXECUTE_NOW (sete guias reescritos, com `index,follow`) e VALIDATE (quatro consolidações e uma aprovação editorial)
**Frente:** INBOUND ENGINE · **Tempo até a evidência:** 14 a 28 dias depois da indexação · **Alavancas:** distribuição e confiança · **ADR afetada:** nenhuma.
Pauta de origem: `docs/campaigns/2026-12-21-pauta-reescrita-noindex.md` (sessão de integração).

Este lote altera sete `index.html`, o teste `scripts/site/test_rewrite_noindex_lote_c.py`, este registro e, por decisão de Tiago em 21/12/2026, a trava da issue 127 para a página de vigência (contrato, gate e dois testes). Hub, sitemaps, `_redirects`, matriz de disposição e hashes ficam para a integração dos quatro lotes. O merge depende do OK de Tiago.

## Tarefa do visitante e hipótese

Quem chega tem uma obra pública parada, atrasada ou com prazo a vencer, e precisa de um texto para adaptar, uma regra ou uma conta para conferir. A hipótese é que cada guia, com uma intenção, resposta nas primeiras linhas e exemplo que pode ser refeito, receba impressões para a sua consulta sem tirar posição da página dona vizinha. A ação final é o contato com o contexto do caso, pelo WhatsApp ou pelo formulário que as páginas já tinham.

## Resultado

Volume mensal e dificuldade (SD) são do Ubersuggest, Brasil, 21/12/2026. "Sem volume" quer dizer que a ferramenta não devolveu volume para a consulta.

| URL | Decisão | Termo principal | Volume | SD | Título novo | Página dona vizinha |
| --- | --- | --- | --- | --- | --- | --- |
| `/conteudos/pedido-prorrogacao-prazo-antes-vencimento/` | Reescrita, `index` | justificativa para pedido de prorrogação de prazo | 170 | 14 | Justificativa para prorrogação de prazo: modelo \| CONFENGE | `prorrogacao-prazo-obra-publica-documentos` (dossiê de anexos) |
| `/conteudos/reprogramacao-cronograma-obra-publica/` | Reescrita, `index` | termo de apostilamento | 480 | 14 | Termo de apostilamento em obra: quando usar e modelo \| CONFENGE | `cronograma-fisico-financeiro-obra-publica` |
| `/conteudos/ordem-paralisacao-obra-publica-custos/` | Reescrita, `index` | obra paralisada | 210 | 18 | Obra pública paralisada: custos e direitos \| CONFENGE | `atraso-pagamento-contrato-publico-suspender` |
| `/conteudos/atraso-projeto-executivo-obra-publica/` | Reescrita, `index` | projeto executivo lei 14133 | 20 | 7 | Projeto executivo na Lei 14.133: quem faz e atraso \| CONFENGE | `projeto-basico-incompleto-obra-publica` |
| `/conteudos/interferencia-concessionaria-obra-publica-atraso/` | Reescrita, `index` | interferências em obras | Sem volume | 12 | Interferências em obras: rede no caminho e prazo \| CONFENGE | `matriz-de-riscos-obra-publica` e `atraso-obra-culpa-administracao` |
| `/conteudos/plano-recuperacao-obra-atrasada/` | Reescrita, `index` | atraso na obra | 50 | 22 | Atraso na obra: plano de recuperação com cálculo \| CONFENGE | `resposta-notificacao-atraso-obra-publica` |
| `/conteudos/prazo-vigencia-prazo-execucao-contrato-obra/` | Reescrita, `index`, trava encerrada | contrato por escopo | 390 | 14 | Contrato por escopo: vigência e prazo de execução \| CONFENGE | dossiê e `atraso-imputavel-administracao` |
| `/lei-14133-obras/atraso-imputavel-administracao/` | Texto preparado abaixo, segue `noindex` | atraso imputável à Administração | Sem volume | n/d | Proposto: Atraso imputável à Administração: Lei 14.133 \| CONFENGE | `atraso-obra-culpa-administracao` |
| `/conteudos/como-provar-atraso-obra-publica/` | Consolidação proposta, segue `noindex` | n/a | n/a | n/a | n/a | `atraso-obra-culpa-administracao` |
| `/conteudos/frente-de-servico-nao-liberada-obra/` | Consolidação proposta, segue `noindex` | n/a | n/a | n/a | n/a | `interferencia-concessionaria-obra-publica-atraso` |
| `/conteudos/notificacao-impacto-prazo-custo-obra/` | Consolidação proposta, segue `noindex` | n/a | n/a | n/a | n/a | `pedido-prorrogacao-prazo-antes-vencimento` |
| `/conteudos/recuperar-contrato-obra-publica-problematico/` | Consolidação proposta, segue `noindex` | n/a | n/a | n/a | n/a | `plano-recuperacao-obra-atrasada` |

### Termos de apoio

- Justificativa: aditivo de prazo (90, SD 13); modelo de justificativa de atraso de obra (10, SD 8); prorrogação de prazo de execução de obra (10, SD 5).
- Apostilamento: apostilamento de contrato (390, SD 17); apostilamento de contratos (480, SD 18); modelo termo de apostilamento lei 14133 (10, SD 5).
- Paralisação: obra parada (140, SD 23); obras paralisadas (210, SD 21).
- Projeto executivo: projeto executivo licitação (20, SD 17). "Projeto básico e executivo" fica com `projeto-basico-incompleto-obra-publica`.
- Plano de recuperação: plano de ação obra (10, SD 17). A consulta "atraso na obra" tem intenção mista e inclui comprador de imóvel; é a de menor confiança do lote.
- Sem volume na ferramenta: justificativa de atraso de obra, plano de recuperação de obra, notificação de atraso, interferência de concessionária, remanejamento de rede, replanejamento, frente de serviço.

A pesquisa usou cerca de 20 consultas, o teto da pauta. A página de resultados de "termo de apostilamento" (27/11) mostra modelos em PDF de órgãos, JOTA e Sollicita; a de "justificativa para pedido de prorrogação de prazo" (21/12), documentos da UFMG, do TJPA e da Finep. Nos dois casos falta uma página de obra com modelo e conta.

## O que cada guia entrega

Todos os exemplos são hipotéticos e estão rotulados assim. O teste do lote refaz as sete contas e confere os números na página.

| Guia | Artefato | Conta do exemplo |
| --- | --- | --- |
| Justificativa de prazo | Modelo de texto, tabela de frases por causa, calendário | 34 dias de espera − 9 de folga − 5 próprios = 20 dias; término de 30/11/2026 para 20/12/2026 |
| Apostilamento | Tabela apostila ou aditivo, modelo do termo, checklist | R$ 1.800.000,00, dois meses parada; 5 pontos de atraso anterior = R$ 90.000,00, mantidos à vista |
| Obra paralisada | Linha do tempo legal, roteiro do primeiro dia, tabela de custos | 64 dias = R$ 132.325,33; desmobilizar compensa a partir de 33 dias úteis |
| Projeto executivo | Tabela de responsável por regime, controle de pranchas | Atrasos de 28, 7 e 35 dias somam 70; efeito no término, 28 |
| Interferências | Tabela de leitura do risco, registro de frente não liberada | 52 dias de espera; 34 com serviço livre; impacto de 18 |
| Vigência e execução | Tabela dos dois prazos, linha do tempo, roteiro de registro | 360 dias de vigência e 270 de execução; com 75 dias de paralisação, a obra passa 13 dias da vigência original |
| Plano de recuperação | Conta de equipe, comparação de opções, meta semanal | 2.600 m² em 22 dias úteis: de 8 para 13 pedreiros, com perda de 10% |

Os textos seguem o `docs/editorial/AIDA-STANDARD.md`, sem rótulo visível: resposta e erro comum abrem, a conta sustenta o interesse, e o convite pede os documentos do caso.

## Consolidações propostas

Nenhuma foi implementada. As páginas seguem em `noindex`.

| De | Para (301) | Motivo |
| --- | --- | --- |
| `/conteudos/como-provar-atraso-obra-publica/` | `/conteudos/atraso-obra-culpa-administracao/` | Mesma pergunta: provar a causa do atraso. `/ferramentas/matriz-atraso-obra/` aponta para a origem; trocar o link junto |
| `/conteudos/frente-de-servico-nao-liberada-obra/` | `/conteudos/interferencia-concessionaria-obra-publica-atraso/` | O guia reescrito traz seção e pergunta sobre frente não liberada, com a conta dos dias |
| `/conteudos/notificacao-impacto-prazo-custo-obra/` | `/conteudos/pedido-prorrogacao-prazo-antes-vencimento/` | A comunicação do fato virou o primeiro passo do calendário |
| `/conteudos/recuperar-contrato-obra-publica-problematico/` | `/conteudos/plano-recuperacao-obra-atrasada/` | Mesmo leitor e mesma ação; o texto antigo não tinha conta nem intenção própria |

Os três últimos destinos são guias deste lote: publicar o 301 só depois que eles estiverem no ar com `index`.

## Vigência e execução: trava da issue 127 encerrada

`/conteudos/prazo-vigencia-prazo-execucao-contrato-obra/` estava em `KEEP_NOINDEX` em `data/editorial/striking-distance-noindex.v1.json` por causa da issue 127. **Em 21/12/2026, Tiago decidiu encerrar a trava para essa rota.** A página tem o maior volume do lote depois de "termo de apostilamento" e já aparecia no Search Console com 18 impressões na posição 7,0.

- **O que mudou no gate:** o teto passou de uma para duas páginas liberadas. A nova base de aprovação vale só para essa rota, e um teste impede que outra página a use. `/conteudos/aditivo-qualitativo-quantitativo/` segue retida.
- **Revisão independente:** um agente separado do autor reprovou a primeira versão em quatro pontos. Os quatro foram corrigidos, e a segunda leitura, da página inteira, aprovou o hash `sha256:39d2fee2…`. Não houve revisão humana manual, e o registro diz isso.
- **Efeito da aprovação por hash:** qualquer mudança no HTML da página, inclusive de cabeçalho, rodapé ou imagem social, exige nova revisão e novo registro. A integração não deve regravar esse arquivo.
- **Medição:** a página da chuva deixa de ser a única da família em teste. A comparação dela com o período anterior precisa considerar a entrada desta em 21/12/2026.
- **Melhorias opcionais para a próxima revisão:** trocar "Na data do contrato" por "Na assinatura ou publicação"; dizer que a multa de mora segue o edital ou o contrato; dizer que o Acórdão 1674/2014 é anterior à lei e foi mantido no manual do TCU.
- **Registros antigos:** `data/organic/post-cutover-market-capture-2026-08-27.json` é um retrato datado e ficou como estava. A issue 127 no GitHub não foi comentada.

A revisão também melhorou os outros seis guias: a condição de a contratada não ter culpa entrou onde o art. 115, § 5º, é resumido como resposta, e a primeira coluna das tabelas passou a ser cabeçalho de linha para leitor de tela.

## Texto preparado: atraso imputável à Administração

A página é gerada de `data/editorial/pages/lei-atraso-administracao.json`. Nada foi alterado no registro editorial, e nenhuma aprovação foi registrada. A intenção própria é o mapa dos dispositivos: qual artigo rege cada situação. A prova da causa fica com `atraso-obra-culpa-administracao`.

**Título:** Atraso imputável à Administração: Lei 14.133 | CONFENGE

**Descrição:** Atraso imputável à Administração na Lei 14.133: o que dizem os arts. 111, 115 e 137, com tabela por situação e exemplo de prazo de execução e vigência.

**H1:** Atraso imputável à Administração na Lei nº 14.133/2021: qual artigo usar

**Chamada:** O mesmo atraso pode mexer no cronograma, na vigência ou na continuidade do contrato. Cada efeito tem um artigo.

**Resposta direta:** O atraso é imputável à Administração quando ela deixa de cumprir uma obrigação sua, como liberar área, entregar projeto, decidir ou pagar, e isso impede a obra. Na Lei nº 14.133/2021, o art. 115, § 1º, proíbe o retardo imotivado; o § 5º prorroga o cronograma pelo tempo do impedimento, da paralisação ou da suspensão; o art. 111 prorroga a vigência do contrato por escopo; e o art. 137, § 2º, define quando a contratada tem direito à extinção.

**Tabela: situação, artigo e efeito**

| Situação | Artigo | Efeito |
| --- | --- | --- |
| Área, projeto ou decisão não chega e trava a frente | 115, §§ 1º e 5º | Cronograma prorrogado pelo tempo correspondente, por apostila |
| Ordem escrita de paralisação | 115, § 5º | Mesmo efeito; passado um mês, o órgão publica aviso (§ 6º) |
| Suspensão por ordem escrita acima de três meses | 137, § 2º, II | Direito à extinção ou opção de suspender as obrigações (§ 3º, II) |
| Suspensões repetidas que somam 90 dias úteis | 137, § 2º, III | Direito à extinção ou opção de suspender as obrigações |
| Pagamento atrasado mais de dois meses, contados da nota fiscal | 137, § 2º, IV | Direito à extinção ou opção de suspender as obrigações |
| Área, local ou objeto não liberado nos prazos contratuais | 137, § 2º, V | Direito à extinção; o § 3º, II, não inclui este inciso na opção de suspender |
| Objeto não concluído até o fim da vigência | 111 | Vigência prorrogada; se a culpa for da contratada, há mora e sanções |

**Exemplo hipotético:** recapeamento com 150 dias de execução e 180 de vigência, contados da mesma data. O projeto básico atribuiu ao órgão o remanejamento de uma adutora. A frente ficou fechada do fim do dia 40 ao fim do dia 85: 45 dias. A atividade tinha 10 dias de folga, e o impacto é de 35 dias. O prazo de execução passa de 150 para 185 dias e ultrapassa a vigência original em 5 dias. São dois registros: a apostila do cronograma, pelo art. 115, § 5º, e as novas datas da vigência, pelo art. 111. A espera de 45 dias não chega aos três meses do art. 137, § 2º, II, e não houve ordem escrita de suspensão.

**Como usar no pedido:**

1. Aponte a obrigação da Administração e a cláusula ou o documento que a cria.
2. Registre a data em que ela venceu e a data em que foi cumprida.
3. Mostre a atividade do caminho crítico que parou e desconte a folga.
4. Escolha o artigo pelo efeito pedido: cronograma, vigência ou extinção.
5. Trate o custo em pedido próprio, com memória e comprovantes.

**Perguntas:**

- *Prorrogar a vigência e prorrogar o cronograma são o mesmo ato?* Não. O art. 111 trata da vigência do contrato por escopo. O art. 115, § 5º, trata do cronograma de execução. Um registro pode não cobrir o outro.
- *Atraso da Administração gera custo a receber?* Pode gerar, com base no contrato, na matriz de riscos e na prova do valor. O art. 115, § 1º, proíbe o retardo, mas não calcula a compensação.
- *A contratada pode parar a obra por conta própria?* A opção de suspender as obrigações existe nas hipóteses do art. 137, § 3º, II. A decisão pede análise jurídica e comunicação formal.

**Ponte:** "Separar os dias e escolher o pedido" para `/atrasos-prorrogacao-obras-publicas/`.

**O que falta para aprovar:**

1. Tiago ler e aceitar este texto. O estado atual no registro é `EDITORIAL_REVIEWED`.
2. Passar o texto para o JSON da página e regenerar o registro e o HTML. O hash do material muda, e a aprovação precisa citar o novo.
3. Manter o link relacionado para a página de vigência, agora indexável, com o título novo dela.
4. Tiago aprovar, em nome próprio, por `scripts/editorial/approve_cli.py`, com as quatro fontes da página (`lei-14133-art115-prazo`, `lei-14133-art111`, `lei-14133-art137-prazo`, `lei-14133-planalto`), a lista de conferência completa e o hash novo.
5. A liberação para indexação é um passo separado (`--indexable`), sujeito ao limite de páginas em teste.

## Fontes conferidas em 21/12/2026

- Lei nº 14.133/2021, texto compilado no Planalto: arts. 6º, XV, XVII, XXV, XXVI e XXXIII; 14, § 4º; 18, § 3º; 22; 46; 91, § 4º; 96, § 2º; 97; 103; 107; 111; 115; 123; 124; 125; 131; 132; 136; 137; 162.
- TCU, manual de licitações e contratos: itens 5.11.5 e 6.3, com a transcrição da Orientação Normativa AGU nº 92/2024.
- Consolidação das Leis do Trabalho, art. 59, no Planalto: limite de duas horas extras por dia.

O PDF de orientação da CGE-CE não abriu e não foi usado como fonte.

## Verificações deste lote

- `scripts/site/test_rewrite_noindex_lote_c.py`: contas, cabeça da página, dados estruturados, links, travas e ausência de preço de oferta.
- Testes de texto público, vocabulário de controle e solução integral, além de `lint_editorial_copy.py`: passam.
- `scripts/site/test_article_word_counts.py`: o teste unitário passa; o censo dos artigos publicados exige `_site`, que este lote não gera, e fica para a integração.
- `test_acquisition_delta.py::test_sitemap_hygiene_and_robots` falha neste ramo, e só por isto: as sete páginas indexáveis ainda não estão no sitemap. Passa a valer quando a integração gerar os sitemaps.
- As sete páginas foram abertas em 360 e 1280 px: sem rolagem lateral da página e sem erro de script.

## Pendências da integração

1. `seo/content-disposition-2026-08-02.json` e matriz: sete URLs para indexável; as quatro consolidações, se aprovadas, com `_redirects`, inventário de URLs legadas e canônica.
2. Hub `/conteudos/`, esquema do diretório, sitemaps pelo gerador oficial e `data/organic/sitemap-hygiene.json`.
3. Censo de `test_search_metadata.py`, baselines de vocabulário e hashes.
4. Imagens sociais `/assets/conteudos/<slug>.jpg`: trazem impresso o título antigo. Refazer as sete, com o mesmo nome de arquivo. `content-index.json` (V057) também traz o título antigo da página de vigência.
5. "Termo de apostilamento" pertence a `reprogramacao-cronograma-obra-publica`. O lote de aditivos deve apontar para ela, e não disputar o termo.
6. Suíte completa e `build:site`, que a pauta reservou para a integração.

## Medição

Search Console por página, 14 e 28 dias depois da indexação: impressões, posição e consultas de cada guia e da dona vizinha. O guia fica se ganhar impressões na sua intenção sem que a vizinha perca posição nas dela. Contato pelo WhatsApp e pedido pelo formulário são medidos em separado.

## Reversão

Por URL: devolver `noindex,follow` ao guia e retirá-lo do hub e do sitemap. O texto anterior volta com `git revert` do commit deste lote. Não há mudança de rota, de canônica alheia nem de dado de contato.
