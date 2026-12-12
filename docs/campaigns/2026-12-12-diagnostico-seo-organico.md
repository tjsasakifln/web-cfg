# Diagnóstico de SEO orgânico: onde o clique se perde

**Data:** 2026-12-12 · **Estado:** EXECUTE_NOW (snippets de SINAPI e editor DWG) e VALIDATE (autoridade e posição)
**Frente:** distribuição orgânica · **Alavancas:** distribuição, receita (créditos do editor DWG) e dados · **ADR afetada:** nenhuma.
A mudança altera metadados de páginas existentes, sem rota, canonical ou família nova.

## Leitura (Search Console, 12/11 a 10/12/2026, dados finais, coletor somente leitura)

- **A visibilidade cresce, mas o clique não acompanha.** As impressões diárias passaram de cerca de 200 no meio de novembro para 1.660 em 10/12. O CTR caiu para cerca de 1% nesse dia. O gargalo é o clique, não a indexação.
- **Celular e desktop.** O desktop concentra 9.517 impressões e 240 cliques na posição média de 6,6. O celular soma 3.373 impressões e 31 cliques na posição de 9,6.
- **A técnica está no teto.** O Lighthouse em modo celular dá 100 em desempenho, acessibilidade, boas práticas e SEO na home, no SINAPI, no `/cad/` e na curva ABC (LCP de 1,1 a 1,3 s, CLS de 0 a 0,006). A inspeção de URL do Search Console confirma indexação e canonical do Google igual ao declarado. Os quatro sitemaps não têm erro. Das 285 URLs com impressão em 90 dias, só 4 não respondem 200: o 301 de `http://` e de `/privacidade`, o 404 de `/medicoes-obras-publicas/` com 1 impressão e o 410 de `/uso-de-ia/`, todos esperados. Canonical, robots e H1 estão corretos nas demais. O noindex aparece só nas páginas consolidadas de propósito.
- **Autoridade é o limite estrutural.** O Ubersuggest mostra domínio com autoridade 11 e 118 domínios de referência. Nas consultas genéricas, o topo é de domínios com autoridade de 33 a 91 e de AI Overview.

## O que foi medido do lote de 05/12

A descrição que prometia o artefato no SINAPI ("Em 2026, o SINAPI desonerado não zera a contribuição patronal…") **piorou o CTR**. De 05/12 a 11/12 foram 0 cliques em 814 impressões, na posição de 4,9 a 5,8. Antes, a página tinha cerca de 1 clique a cada 150 impressões. A hipótese do documento de 05/12 não se sustentou nessa página e a descrição foi substituída.

As consultas visíveis da página usam outro vocabulário: "desonerado e não desonerado", "com desoneração e sem desoneração", "sem desoneração é o mesmo que não desonerado" e "… diferença". O SERP de "desonerado e não desonerado" abre com AI Overview e resultados de economia geral, sem relação com o SINAPI.

## Mudanças deste lote

| Página | Antes | Depois | Evidência |
| --- | --- | --- | --- |
| `/conteudos/sinapi-desonerado-nao-desonerado/` | Desonerado e não desonerado no SINAPI: qual usar / "Em 2026, o SINAPI desonerado não zera…" | Desonerado e não desonerado no SINAPI: diferença e qual usar / "Com desoneração ou sem desoneração? A diferença está nos encargos da mão de obra. Veja a tabela lado a lado, um exemplo com números e qual base usar no edital." | 3.273 impressões e 10 cliques em 28 dias; 0 cliques depois de 05/12 |
| `/cad/` (só a descrição) | "Abra e edite DWG online. Converta…" | "Abra DWG ou DXF online grátis, sem cadastro e sem instalar. Edite camadas e medidas no navegador e, ao exportar, converta para DXF, DWG ou versão anterior." | "abrir dwg online": 105 impressões, 0 cliques, posição 8,7. Os quatro primeiros orgânicos prometem "grátis" ou "gratuito" |

A promessa de "grátis" é verdadeira e limitada a abrir e editar. A página diz que abrir e conferir não exige cadastro, e a exportação segue as condições de conta e créditos, com 2 cortesias por mês por conta verificada. O título do `/cad/` não muda, para isolar o efeito da descrição na página que mais traz cliques.

**Medição:** CTR por página no Search Console em 7 e 28 dias após o recrawl, na mesma faixa de posição. O SINAPI sustenta a mudança com CTR de pelo menos 1% sem perda de posição. No `/cad/`, a meta é 1 clique ou mais em "abrir dwg online" e CTR da página igual ou maior que 6,8%. Se o Google reescrever a descrição, registrar o snippet exibido antes de concluir.
**Rollback:** reverter o commit. Não há mudança de rota, canonical ou dado.

## Próximas frentes (VALIDATE)

1. **Autoridade:** citações e links legítimos em canais onde o público já está (comunidades de orçamento e de CAD, materiais de cursos, perfis profissionais e vídeos Antares que apontam para a página que responde à pergunta). Sem compra de links nem rede de sites.
2. **Posição 13 a 45 com demanda:** curva ABC (posição 32 a 35 em "curva abc obra" e "curva abc orçamento"), cronograma físico-financeiro (42 a 66), projeto de concreto armado (17), editor IFC (13 a 20) e traço de concreto (17). Para subir, a página existente precisa de uma resposta mais forte e links internos do cluster. Não criar página nova.
3. **Descrições longas:** 67 páginas com impressão têm descrição acima de 165 caracteres, quase todas planilhas de `/ferramentas/planilhas/`. O impacto por página é pequeno. Corrigir no gerador da vitrine, não página a página.
4. **Não perseguir:** "geoportal florianópolis" (a intenção é o portal da prefeitura) e "AVCB" (produto aposentado).
