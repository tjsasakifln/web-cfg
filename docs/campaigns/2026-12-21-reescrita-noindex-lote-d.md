# Reescrita dos artigos noindex, lote D: sanções, extinção, subcontratação e proposta

- Data: 21/12/2026. Decisão: EXECUTE_NOW. Frente: Inbound Engine. Alavancas: distribuição e confiança.
- Branch: `claude/seo-reescrita-lote-d-54aea3`. Só commit local: a sessão de origem integra os quatro lotes, e o merge depende do OK de Tiago.
- Trabalho do visitante: resolver uma dúvida de edital ou de contrato de obra pública com conta, prova e texto pronto.
- Hipótese: guia com intenção própria, exemplo recalculável e modelo atrai a construtora no momento da decisão e leva ao serviço do pilar. É hipótese, não previsão de tráfego.
- Dono dos dados: volumes e dificuldade (SD) do Ubersuggest, Brasil, consultados em 21/12/2026. Contratos de dados e ADRs: nenhum afetado.

## 1. Triagem dos 15 artigos

### Reescritos (9), com `index,follow`

| URL (`/conteudos/…/`) | Termo principal | Volume/mês | SD | Título novo (sem a marca) | Página dona vizinha |
|---|---|---:|---:|---|---|
| `subcontratacao-obra-publica-autorizacao` | subcontratação lei 14133 | 170 | 10 | Subcontratação na Lei 14.133: limite e pedido | pilar `defesa-tecnica-contratos-publicos`; `capacidade-tecnica-operacional-profissional-licitacao` |
| `manutencao-habilitacao-contrato-publico` | documentos de habilitação lei 14133 | 40 | 6 | Documentos de habilitação na Lei 14.133: lista | `capacidade-tecnica-operacional-profissional-licitacao`; `recurso-inabilitacao-tecnica-licitacao` |
| `extincao-contrato-obra-publica-pelo-contratado` | rescisão de contrato administrativo | 20 | 6 | Rescisão de contrato administrativo pela empresa | `rescisao-unilateral-contrato-obra-publica`; `atraso-pagamento-contrato-publico-suspender` |
| `dosimetria-multa-contrato-administrativo` | infrações e sanções administrativas lei 14133 | 20 | 6 | Infrações e sanções na Lei 14.133: tabela completa | `impedimento-de-licitar-construtora`; `defesa-processo-sancionador-contrato-publico` |
| `multa-atraso-parcial-contrato-publico` | multa de mora em contrato público | sem volume registrado | | Multa de mora em contrato público: base de cálculo | `resposta-notificacao-atraso-obra-publica` |
| `troca-responsavel-tecnico-contrato-publico` | substituição de responsável técnico | sem volume registrado | | Substituição de responsável técnico: modelo de pedido | `cat-acervo-tecnico-empresa-ou-profissional` |
| `consorcio-subcontratacao-obra-publica` | consórcio de empresas licitação | 10 | 5 | Consórcio de empresas em licitação: como formar | pilar `diagnostico-pre-licitacao` |
| `visita-tecnica-licitacao-obra-publica` | visita técnica em licitação | sem volume registrado | | Visita técnica em licitação: modelo de declaração | pilar `diagnostico-pre-licitacao` |
| `analise-edital-obra-publica-construtora` | análise de edital | 40 | 22 | Análise de edital de obra pública: passo a passo | `/diagnostico-pre-licitacao/`; `/bid-room-licitacoes-obras/` |

Termos de apoio com volume: documentos de habilitação 210 (SD 18); qualificação econômico-financeira 320 (SD 16); documentos de habilitação licitação 90 (SD 10); rescisão contrato administrativo 40 (SD 14); subcontratação licitação 30 (SD 18); como analisar edital de licitação 10 (SD 31). "Multa de mora" sozinho tem 480 (SD 20), mas é genérico e não foi tratado como demanda de obra pública. "Multa por atraso na obra" (10, SD 21) ficou para o lote C.

### Consolidação proposta (6), que continuam `noindex,follow`

| Origem (`/conteudos/…/`) | Destino 301 proposto | Motivo |
|---|---|---|
| `extincao-contrato-culpa-administracao` | `/conteudos/extincao-contrato-obra-publica-pelo-contratado/` | Mesmas hipóteses do art. 137, § 2º |
| `suspensao-execucao-contrato-publico-contratado` | `/conteudos/atraso-pagamento-contrato-publico-suspender/` | Destino já responde como suspender |
| `multa-contrato-obra-publica-defesa` | `/conteudos/defesa-processo-sancionador-contrato-publico/` | Mesma defesa |
| `culpa-sancao-atraso-contrato-publico` | `/conteudos/resposta-notificacao-atraso-obra-publica/` | Mesma prova de causa do atraso |
| `consultoria-b2g-engenharia-construtora` | `/diretoria-b2g/` | Intenção comercial, já atendida pelo serviço |
| `consultoria-contrato-obra-publica-construtora` | `/acompanhamento-contratos-obras/` | Intenção comercial, já atendida pelo serviço |

O primeiro redirecionamento só deve entrar junto com a página de destino reescrita.

### Pesquisa

Foram usadas 20 de 20 consultas do Ubersuggest: 16 de termos e 4 de resultados de busca, estas quatro sem dados. Os concorrentes foram então lidos por busca comum. Subcontratação, habilitação e rescisão são dominadas por textos legais; faltavam conta refeita e modelo, que é o que as páginas entregam.

Oportunidades fora deste lote:

- "atestado de capacidade técnica" 5.400 (SD 13), "modelo de atestado de capacidade técnica" 1.300 (SD 12) e "atestado de capacidade técnica para licitação" 480 (SD 13): reforçar com um modelo o guia já indexável de capacidade técnica.
- "consultoria em licitações" 480 (SD 10): intenção de contratar, própria de página de serviço, não de artigo.

## 2. Exemplos recalculados pelo teste

Todos são hipotéticos e rotulados como tal na página.

| Página | Conta |
|---|---|
| Subcontratação | Teto de 30% de R$ 4,8 milhões, saldo por pacote e efeito da base (31,41% ou 28,25%) |
| Habilitação | LG, SG, LC, patrimônio de até 10%, corte de 4% e atestado de até 50% |
| Extinção | Dois e três meses de data a data, 92 dias úteis, 25% de supressão e acerto de R$ 872.050,00 |
| Sanções | Piso e teto da multa, proporção sobre a parcela e ordem de desconto |
| Multa de mora | A mesma multa em quatro bases, de R$ 2.688,00 a R$ 179.200,00 |
| Responsável técnico | Cobertura por serviço: 116,67%, 112,50% e 65,00% |
| Consórcio | Soma de contas do balanço, acréscimo de 20% e efeito da ponderação |
| Visita técnica | Transporte não previsto de R$ 119.600,00 contra visita de R$ 1.480,00 |
| Análise de edital | Três dias úteis antes da abertura, garantia, capital de giro e diferença de concreto |

## 3. Fontes

Lei nº 14.133/2021, LC nº 123/2006, Lei nº 6.404/1976 e Decreto nº 8.538/2015 (Planalto); Resolução Confea nº 1.137/2023; IN Seges/ME nº 73/2022 e IN nº 3/2018; manual de licitações e contratos do TCU e jurisprudência nele selecionada. Artigos e enunciados citados foram lidos no texto baixado dessas fontes. Limites de leitura:

- os acórdãos foram conferidos pelo enunciado ou trecho reproduzido no manual do TCU, não pelo inteiro teor;
- o Acórdão 472/2017-Plenário trata de contrato de serviços, e a página diz isso;
- a proporcionalidade do Acórdão 2158/2015-Plenário está no relatório, e a página diz isso.

Nas páginas de sanção e extinção, a CONFENGE cobre cronologia, prova técnica e cálculo; a etapa jurídica é indicada à assessoria jurídica da empresa.

## 4. Verificação

| Checagem | Resultado |
|---|---|
| `scripts/site/test_rewrite_noindex_lote_d.py` | 55 testes passam |
| Integral, autodepreciação e gates de texto | passam |
| Vocabulário interno na superfície pública e `lint_editorial_copy.py` | passam |
| `scripts/site/test_article_word_counts.py` | o censo final falha por falta de `_site`, que só existe após `build:site`, não rodado por orientação da pauta; a contagem das nove páginas é conferida no teste do lote |
| Navegador em 360 e 1280 px | nove páginas sem estouro horizontal nem erro de console; tabelas cabem em 1280 px e rolam dentro da moldura em 360 px |

A conferência visual achou e corrigiu dois defeitos: modelos de texto espremidos por `article-callout` (grade de ícone e texto) e tabelas largas demais em `table-wrap`. As páginas usam `article-decision` e `table-scroll`. As tabelas dos guias que seguem em `table-wrap` ainda forçam cada célula em uma linha, por causa de `.article-main .table-wrap>table{min-width:max-content}` em `assets/editorial-article.css`; o CSS comum não foi alterado.

## 5. O que os arquivos compartilhados precisam receber

1. Sitemaps e `lastmod`: incluir as nove URLs reescritas, com 21/12/2026.
2. Hub `/conteudos/`, `content-index.json` e índices de busca: incluir as nove, com título e descrição novos.
3. `docs/seo/URL-DISPOSITION-MATRIX.*`, `seo/content-classification.json` e `data/site/archetype-gate-rollout.json`: passar as nove a indexáveis; registrar as seis consolidações após decisão.
4. `_redirects`: as seis regras 301 da seção 1, se aprovadas. Antes, trocar os links que ainda apontam para as origens: `impedimento-de-licitar-construtora` (culpa-sancao), `seguro-garantia-execucao-contrato-publico` (multa-defesa e extinção por culpa) e `rescisao-unilateral-contrato-obra-publica` (extinção por culpa).
5. Hashes, `data/site/control-vocabulary-baseline.json`, manifesto público e demais relatórios gerados: regenerar pelos comandos do repositório.
6. `package.json`: incluir `scripts/site/test_rewrite_noindex_lote_d.py` na lista de testes, se ela for explícita.
7. Depois da integração: `build:site`, censo de contagem de palavras e `npm run inbound:gates`.

## 6. Medição e reversão

- Search Console em 14 e 28 dias após a publicação: indexação, impressões, consultas e posição por URL; comparar o termo principal com o da página dona vizinha para detectar canibalização.
- Analytics: cliques em WhatsApp e formulário com `data-origem` da página. Nenhum evento novo.
- Reversão por URL: voltar a `noindex,follow`, retirar do hub e dos sitemaps e, se preciso, restaurar o `index.html` anterior pelo Git. Se a página da extinção for revertida, remover também o 301 que aponta para ela.

## 7. Depende de Tiago

1. OK para o merge e a publicação das nove páginas.
2. Aprovar ou recusar cada uma das seis consolidações por 301.
3. Decidir sobre as duas oportunidades: modelo de atestado de capacidade técnica e página de serviço para consultoria em licitações.
