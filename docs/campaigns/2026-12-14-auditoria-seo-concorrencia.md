# Auditoria SEO de 14/12/2026: nota técnica, Search Console e disputa por palavra

Decisão **EXECUTE_NOW** na frente Inbound Engine, com alavancas de distribuição e dados. Em 14/12, o fundador pediu uma auditoria com Ubersuggest e Search Console e um PR com o necessário para chegar à nota máxima e superar a concorrência nas palavras disputadas.

## Leitura técnica (Ubersuggest, rastreio novo de 14/12)

| Quesito | Resultado |
| --- | --- |
| Nota geral | **87/100** (anterior: 87). Foram 431 URLs rastreadas, 381 com sucesso, 0 quebradas, 0 redirecionadas e 50 bloqueadas para indexação |
| Erros, exceto bloqueio | 0: sitemap, SSL, palavras por página, títulos e descrições duplicados e vazios, tempo de carga |
| Avisos | **0 em 10 quesitos**: H1, compressão, links quebrados, 4xx, título longo ou curto, URL não amigável, URL longa e descrição vazia ou duplicada |
| Recomendações | **0 em 4 quesitos**: doctype, codificação, redirecionamento temporário e validade do SSL |
| PageSpeed (Ubersuggest) | Desktop com LCP de 0,43 s, CLS 0 e TBT 0 ms. Celular com LCP de 1,4 s, CLS 0 e TBT 0 ms. A única oportunidade apontada é o redirecionamento `http://` → `https://`, de um salto só |

**Os 13 pontos que faltam para 100 vêm de um único quesito, `page_allowed`.** Ele lista 50 páginas com `noindex` no meta ou no cabeçalho `X-Robots-Tag`, todas fora dos sitemaps:

- **Aplicativos e áreas privadas (22).** São `/bim/web/*` (12), `/cad/freecad/*` (2), `/ferramentas/geoportal/runtime/views/*` (3), a bancada do medidor de PDF, o ambiente leve do modelador 3D, `/area-do-cliente/`, `/portal-interno/` e `/nurture/sair/`. Essas telas não têm conteúdo de busca. A página de cada ferramenta é que fica indexada.
- **Conteúdos consolidados ou em reescrita (28).** São 19 artigos em `/conteudos/`, 2 aplicações da Lei 14.133, 4 cenários de inteligência, `/radar/`, `/analise-cnpj/`, `/comercial/radar-decisorio/` e `/ferramentas/analises-de-obra/`. O `noindex,follow` desses endereços é decisão editorial registrada. Alguns estão ligados a aprovações humanas com hash, como o par erro de projeto e aditivo no checklist de aditivo.

O Ubersuggest conta como erro qualquer página que encontra sem permissão de indexação, intencional ou não. Para chegar a 100 haveria três caminhos:

1. Indexar as 50. Isso põe telas de aplicativo e páginas que canibalizam os pilares no índice. **Rejeitado.**
2. Tirar os links que levam a elas. Isso piora a navegação do visitante só para mudar a nota de uma ferramenta. **Rejeitado.**
3. Bloquear os 22 aplicativos no `robots.txt`, com nota estimada de 91 a 92. O Google deixaria de ler o `noindex` dessas URLs, e a política de rastreio é versionada em `data/organic/robots-policy-baseline.v1.json`. **Não aplicado sem decisão do fundador.**

**Nos quesitos que medem defeito, a nota técnica está no máximo:** 0 aviso e 0 recomendação no Ubersuggest. Os 100 no Lighthouse em desempenho, acessibilidade, boas práticas e SEO foram medidos em 12/12. Os 13 pontos restantes vêm de páginas mantidas fora do índice de propósito.

## Leitura de busca (Search Console, 14/11 a 11/12, dados finais)

- 281 cliques e 14.603 impressões por página, contra 93 e 3.579 de 17/10 a 13/11. As impressões quadruplicaram. Os cliques triplicaram.
- O site já aparece. O que limita os cliques é a posição nas consultas de volume e a autoridade do domínio: autoridade 11 e 118 domínios de referência no Ubersuggest.

## Onde a concorrência vence e por quê

| Consulta (volume/mês, dificuldade) | CONFENGE | Quem está no topo | O que o topo oferece |
| --- | --- | --- | --- |
| cronograma físico-financeiro (1.600, 15), "de obra" (720, 13), "de obras" (590, 15) | Posição 42 a 66. Grupo com 51 impressões e 0 cliques | blog.obraprima, Scribd ("Cronograma Físico-Financeiro de Obras – Planilha") | **Planilha para baixar** |
| curva abc obra (110, 16), curva abc orçamento, "curva abc xls" (390, 13), "curva abc excel" (210, 15) | Posição 32 a 35. Grupo com 88 impressões e 0 cliques | Scribd ("Curva ABC no Orçamento de Obras", PDF), AI Overview, vídeo | **Arquivo para baixar** |
| abrir dwg online (1.900, 20) | Posição 8,7. 106 impressões e 0 clique | sharecad.org (autoridade 37), Autodesk (91), filestash (33) | Visualizador gratuito. O `/cad/` já tem o mesmo e mais. Snippet ajustado em 12/12, em medição |
| desonerado e não desonerado (260, 10) | Posição 8,3. 147 impressões e 0 clique | AI Overview e blogs de economia geral | Intenção majoritária de economia, não de SINAPI. Snippet ajustado em 12/12, em medição |
| empreitada global (320, 17) | Posição 41 a 55 | TCU, CNMP e pareceres (autoridade 35 a 71) | Fonte oficial. Subir depende de autoridade |

Nas duas primeiras linhas, o conteúdo da CONFENGE é mais completo que o do topo, com passo a passo, exemplo calculado, leitura para revisão, compra e reequilíbrio, e fontes. **Faltava o artefato que o buscador quer levar: a planilha pronta.**

## O que este PR muda

| Página | Mudança |
| --- | --- |
| `/conteudos/curva-abc-orcamento-obra/` | Botão de download do **modelo de curva ABC em Excel**. A planilha vem com os 40 itens do exemplo do guia. A aba de curva ordena, calcula o percentual e o acumulado, classifica em A, B e C com cortes editáveis, resume por classe, confere o total e desenha a curva |
| `/conteudos/cronograma-fisico-financeiro-obra-privada/` | Botão de download do **modelo de cronograma físico-financeiro em Excel**, com o exemplo da casa de R$ 300 mil. Tem 20 etapas e 12 meses, confere se cada etapa foi distribuída por inteiro, calcula desembolso, acumulado e avanço, mostra o mês de maior desembolso, compara medido com previsto e desenha a curva S |
| `/conteudos/cronograma-fisico-financeiro-obra-publica/` | Link para o modelo e para os dois guias irmãos (obra privada e cronograma físico em Excel), que antes não recebiam link desta página. Ela tem 89 impressões e está na posição 28 |

Os arquivos são gerados por `scripts/site/build_modelos_curva_abc_cronograma.py`, que é determinístico e grava as datas fixas. Os cálculos foram conferidos no LibreOffice e conferem com as tabelas dos guias:

- curva ABC: 6 itens A com 75,3%, 5 itens B com 19,6% e 29 itens C com 5,1%;
- cronograma: desembolso de R$ 30, 45, 69, 63, 54 e 39 mil, avanço de 10% a 100% e diferença de R$ −7,5 mil no mês 3.

As datas `dateModified`, `article:modified_time`, a data visível e o `lastmod` do sitemap das três páginas passam para 14/12.

**Tarefa do visitante:** quem busca a planilha leva um modelo que funciona e encontra no mesmo endereço a explicação para usá-lo. **Hipótese:** a página com o arquivo passa a responder à intenção dominante da SERP. Isso deve subir a posição das consultas de cronograma e de curva ABC para a primeira página em 28 a 56 dias e gerar cliques onde hoje há zero. **Dados:** os exemplos são ilustrativos e já publicados nos guias. Não há contrato de dados novo. **Analytics:** `cta_click` com `curva-abc-baixar-modelo`, `cronograma-fisico-financeiro-baixar-modelo` e `cronograma-fisico-financeiro-publica-baixar-modelo`. **ADR:** nenhuma fronteira cruzada, sem rota, família, canonical ou robots novos. Aplicam-se ADR-STRAT-002 e ADR-STRAT-004. **Rollback:** reverter o commit.

## Medição

- Search Console, por página e pelas consultas "cronograma físico financeiro*" e "curva abc*", em D+28 e D+56 após o recrawl, comparadas com a linha de base deste documento.
- Eventos de download por `cta_id` no coletor próprio.
- Nova auditoria do Ubersuggest depois da produção. A nota esperada continua 87 enquanto os 50 `noindex` intencionais existirem.

## Próximas frentes (fora deste PR)

1. **Autoridade.** É o limite estrutural nas consultas de "empreitada global", "abrir dwg online" e "desonerado", em que o topo tem autoridade de 33 a 91. Vale buscar citações legítimas em comunidades de orçamento e CAD, materiais de cursos e vídeos Antares com link para a página que responde à pergunta. Sem compra de links.
2. **Pré-carregamento HSTS.** O cabeçalho já tem `max-age=31536000; includeSubDomains; preload`, mas o domínio não está na lista (`hstspreload.org`: status `unknown`). A inscrição elimina o redirecionamento `http://` do primeiro acesso. É um envio externo, feito pelo dono do domínio.
3. **Decisão sobre `robots.txt` para os 22 aplicativos**, se a nota do Ubersuggest em si for meta. Ganho estimado de 4 a 5 pontos, sem efeito no Google.
4. **Reescrita dos 28 conteúdos em `noindex`**, pelo fluxo editorial com aprovação humana. É a forma correta de transformar esses endereços em páginas indexáveis.
