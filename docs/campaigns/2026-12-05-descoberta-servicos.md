# Descoberta das páginas de serviço existentes: títulos, snippets e malha de links

**Data:** 2026-12-05 · **Estado:** EXECUTE_NOW · **Frente:** distribuição orgânica
**Alavancas:** distribuição e dados · **Tempo até a evidência:** 7 e 28 dias após a reindexação
**ADR afetada:** nenhuma. A mudança altera metadados e links de páginas existentes; não cria rota,
não muda canônica, robots, sitemap, preço, formulário nem evento.

Continuação de [2026-12-05-trafego-organico-ctr.md](2026-12-05-trafego-organico-ctr.md) (P1 e P2).

## Tarefa do visitante

Quem já pesquisa o serviço ou o tema no Google precisa reconhecer, no resultado, a página que
resolve a sua situação. Quem já está num guia, numa planilha ou numa página de serviço precisa
achar a contratação vizinha sem voltar ao menu.

## Evidência (Search Console, 05/11 a 02/12/2026, e HTML da `main`)

- 106 títulos de páginas indexáveis passam de 60 caracteres e 47 descrições passam de 160.
- `/medicoes-glosas-obras-publicas/`: 314 impressões, 4 cliques, posição 5,5, título de 71
  caracteres e descrição de 184, cortados no resultado.
- Primeira página com CTR abaixo de 2%: orçamento sigiloso (102 impressões, 1 clique),
  composição de preço (75 e 1), BDI de obra pública (190 e 5) e geoportal (81 e 1).
- Segunda página: curva ABC (83 impressões, posição 17), capacidade técnica (48, 13),
  cronograma físico-financeiro (44, 18) e contratação integrada (24, 17), com 3 ou 4 links de
  entrada cada.
- `/edificacoes/` não recebia nenhum link de dentro do conteúdo de outra página. As quatro
  páginas de SST recebiam de 2 a 4, e `/parcerias-engenharia/`, 3.

## Hipóteses

1. Título que cabe inteiro no resultado e começa pelo termo da consulta recebe mais cliques na
   mesma posição.
2. Descrição que promete o artefato da página (tabela, conta, exemplo) recebe mais cliques do que a
   que resume a resposta. É o critério do PR 960.
3. Página de serviço e guia com mais links contextuais de páginas pertinentes são rastreados e
   entendidos melhor, e sobem dentro da segunda página.

## O que mudou

### Títulos e descrições

| Página | Título antes | Título depois | Descrição antes | Descrição depois |
| --- | ---: | ---: | ---: | ---: |
| `/defesa-margem-contratos-publicos/` | 92 | 49 | 156 | 156 |
| `/defesa-tecnica-contratos-publicos/` | 78 | 59 | 158 | 158 |
| `/acompanhamento-contratos-obras/` | 75 | 56 | 151 | 151 |
| `/atrasos-prorrogacao-obras-publicas/` | 72 | 56 | 146 | 146 |
| `/elaboracao-pgr/` | 49 | 49 | 165 | 150 |
| `/pgr-documentacao-sst-obras/` | 47 | 47 | 162 | 157 |
| `/conteudos/orcamento-sigiloso-licitacao-obra/` | 55 | 55 | 153 | 154 |
| `/conteudos/composicao-propria-preco-obra-publica/` | 55 | 55 | 143 | 154 |
| `/conteudos/bdi-obra-publica/` | 59 | 59 | 141 | 158 |
| `/ferramentas/geoportal/` | 53 | 53 | 138 | 158 |
| `/conteudos/curva-abc-orcamento-obra/` | 47 | 60 | 147 | 150 |
| `/conteudos/cronograma-fisico-financeiro-obra-publica/` | 58 | 60 | 144 | 150 |
| `/conteudos/capacidade-tecnica-operacional-profissional-licitacao/` | 52 | 58 | 143 | 152 |
| `/conteudos/contratacao-integrada-semi-integrada-obra/` | 57 | 57 | 155 | 148 |

Contagem com o sufixo ` | CONFENGE`. No site, os títulos acima de 60 caem de 106 para 102 e as
descrições acima de 160, de 47 para 45.

Títulos novos:

- `Defesa de margem em contratos públicos | CONFENGE`
- `Defesa técnica de multa e sanção em obra pública | CONFENGE`
- `Acompanhamento de contratos de obras públicas | CONFENGE`
- `Atraso e prorrogação de prazo em obra pública | CONFENGE`
- `Curva ABC do orçamento de obra: como montar e ler | CONFENGE`
- `Cronograma físico-financeiro de obra: como montar | CONFENGE`
- `Capacidade técnica na licitação: atestado e CAT | CONFENGE`

Cada promessa de descrição existe na página: a tabela das linhas de 75% e 85% no orçamento sigiloso; a CPU de exemplo na composição
de preço; a tabela de faixas do Acórdão 2622/2013 e a conta de R$ 2 milhões no BDI; a tabela de 40
itens na curva ABC; o exemplo de R$ 1,2 milhão em 6 meses no cronograma; a tabela comparativa e o
exemplo numérico na capacidade técnica; o quadro comparativo e a fundação nos dois regimes na
contratação integrada. H1 e corpo não mudam. Nos quatro guias de CTR o título fica como está, para
isolar o efeito da descrição.

O geoportal continua descrito como o que é: os limites de Florianópolis e São José pela malha do
IBGE. A consulta "geoportal florianopolis" procura o geoportal da prefeitura; a descrição nova não
tenta capturar essa intenção.

### Links de entrada (dentro de `<main>`, vindos de páginas indexáveis)

| Destino | Antes | Depois | Origens novas |
| --- | ---: | ---: | --- |
| `/edificacoes/` | 0 | 5 | guias de contratar engenheiro, de projetos complementares e de orçamento de reforma; planilha de escada; parcerias |
| `/elaboracao-pgr/` | 3 | 5 | PGR de obras; terceirização de SST |
| `/revisao-atualizacao-pgr/` | 4 | 5 | terceirização de SST |
| `/pgr-documentacao-sst-obras/` | 2 | 5 | elaboração de PGR; revisão de PGR; terceirização de SST |
| `/terceirizacao-documentacao-sst/` | 2 | 5 | elaboração de PGR; revisão de PGR; PGR de obras |
| `/parcerias-engenharia/` | 3 | 8 | guias de contratação de complementares, compatibilização e revisão; documentos para quantitativos; calculadora de beiral |
| `/assistencia-tecnica-pericia-trabalhista/` | 4 | 6 | revisão de PGR; terceirização de SST |
| `/projeto-estrutura-metalica/` | 8 | 10 | planilhas de viga biapoiada e de carga concentrada |
| `/assistencia-tecnica-pericial-engenharia/` | 12 | 12 | sem origem pertinente fora dos arquivos em revisão |
| `/inspecao-diagnostico-edificacoes/` | 15 | 15 | idem |
| `/projetos-complementares-engenharia/` | 11 | 11 | idem |
| `/conteudos/curva-abc-orcamento-obra/` | 3 | 7 | guias de BDI, cotação de mercado, orçamento sigiloso e cálculo do reequilíbrio |
| `/conteudos/cronograma-fisico-financeiro-obra-publica/` | 4 | 8 | guias de medição por evento, pagamento parcial e caminho crítico; planilha de valor agregado |
| `/conteudos/capacidade-tecnica-operacional-profissional-licitacao/` | 4 | 5 | preparação de propostas |
| `/conteudos/contratacao-integrada-semi-integrada-obra/` | 3 | 6 | guias de orçamento incompleto, medição por evento e projeto básico |

São 35 links em 26 páginas, cada um numa frase do ponto em que o assunto aparece. Não há bloco
repetido. Nenhuma página de obras públicas passou a anunciar serviço de outro núcleo: os links
entre guias e pilares de obras públicas ficam dentro do próprio conjunto, e os serviços privados
recebem links só de páginas privadas, de planilhas e de guias de contratação.

A medição é reproduzível com
[2026-12-05-descoberta-servicos-medir.py](2026-12-05-descoberta-servicos-medir.py):
`python3 docs/campaigns/2026-12-05-descoberta-servicos-medir.py <raiz> --quem`.

## Dono do dado e contratos

- Título e descrição pertencem ao HTML de cada página (`data/site/search-metadata.v1.json`
  projeta as prévias) e, no geoportal, a `data/site/tool-showcase.json`.
- A expectativa vigente da auditoria de 13/11 (`docs/audits/2026-11-13-copy-seo/seo-findings.json`,
  S11 a S14) registra título, data e motivo.
- `tests/bofu_dominance/safe_execution/test_bofu_safe_execution.py` guarda a frase de tarefa que
  precisa aparecer em título, H1, `WebPage.name` e primeira dobra de três páginas; as frases
  acompanham os títulos curtos.
- Os seis pilares de `data/bofu-dominance/frozen-specs` não mudam.

## Medição

CTR e posição por página no Search Console, janelas de 7 e 28 dias depois da reindexação,
comparadas com a mesma posição. Linha de base de 05/11 a 02/12:
orçamento sigiloso 1,0% na 6,3; composição 1,3% na 8,7; BDI 2,6%; curva ABC na posição 17,3;
cronograma na 17,9; capacidade técnica na 13,4; contratação integrada na 17,2. As quatro páginas
de serviço que não tinham impressão (defesa de margem, defesa técnica, PGR de obras e revisão de
PGR) contam como evidência quando passarem a ter. O Google pode reescrever título e descrição;
registrar o snippet exibido antes de concluir.

## Rollback

Reverter os commits. Nenhum hash protegido, rota, sitemap ou evento muda.

## Pendências

- **`/medicoes-glosas-obras-publicas/` (título de 71, descrição de 184).** É pilar congelado: o
  teste `runtime/test/contract-news-analytics.test.mjs` só aceita a mudança de hash com ponto de
  verificação autorizado pelo fundador, como o de 03/12/2026. A proposta foi montada e validada
  pela cadeia `recapture_chain.py` e depois desfeita nesta branch (commit de recaptura seguido do
  commit que devolve o pilar), por falta dessa autorização. Proposta: título "Glosa de medição em
  obra pública: como contestar" (59) e descrição "Glosa no boletim: 120 m² executados, 90 m²
  medidos, 80 m² com prova. Veja a mesma parede em quatro números, a memória pelo critério do
  contrato e o dossiê." (155). Convém decidir depois da leitura de 7 dias do PR 960.

Os itens seguintes dependem de arquivos em revisão nos PRs 948 e 961.

1. **Títulos gerados por contrato em revisão no PR 948.** `/projeto-estrutura-metalica/` (77),
   `/projeto-eletrico/` e `/projeto-hidrossanitario/` (65) saem de
   `data/projects/project-pages.v1.json`; `/assistencia-tecnica-pericia-trabalhista/` (74, descrição
   de 190) sai de `data/services/institutional-service-pages.v1.json`. Sugestões que cabem em 60:
   "Projeto de estrutura metálica: galpão e mezanino", "Projeto elétrico: dimensionamento e
   diagramas", "Projeto hidrossanitário: água, esgoto e pluvial" e "Assistente técnico em perícia
   de insalubridade".
2. **Links a partir de páginas em revisão.** Treliças e pórticos e propriedades de seções →
   estrutura metálica; relatório fotográfico de vistoria → inspeção; hub de SST, `/servicos/`,
   `/projetos/` e `/engenharia-condominios/` → serviços órfãos; blocos "relacionadas" das páginas
   geradas pelos dois contratos acima. Depois da mesclagem do 961, conferir se os guias novos
   (PGR na construção civil, APR, treliça pelo método dos nós, inspeção predial, perícia em
   condomínio) já entregam esses links.
3. **`/aditivos-obras-publicas/` (64).** O título é o canônico de um experimento de SERP
   (`scripts/organic/bofu_exposure.py`, `data/organic/bofu-intent-matrix.json`). Só a marca é
   cortada. Fica para a próxima intervenção registrada do experimento.
4. **Conteúdo.** Perguntas de contratação nas páginas de oferta e ampliação de
   `/terceirizacao-documentacao-sst/` (672 palavras) ficam fora deste PR, que não altera corpo de
   oferta além dos links.
5. **Inventário de disposição.** `seo/content-disposition-2026-08-02.json` guarda os títulos
   antigos de três guias; o arquivo está no PR 961 e nenhum gate compara esse campo.
