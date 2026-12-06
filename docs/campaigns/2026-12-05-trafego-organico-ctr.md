# Tráfego orgânico: converter impressões existentes em visitas

**Data:** 2026-12-05 · **Estado:** EXECUTE_NOW (P0, snippets) e VALIDATE (P1–P3)
**Frente:** distribuição orgânica · **Alavancas:** distribuição e dados · **ADR afetada:** nenhuma.
A mudança não cruza fronteira: altera só metadados de páginas existentes.

## Evidência (Search Console e GA4, leitura de 05/12/2026)

- Em 90 dias (05/09 a 03/12) foram 1.569 impressões por consulta e 85 cliques, dos quais 75 vieram da marca "confenge". As impressões diárias subiram de cerca de 7 em setembro para 172 em 28/11. O Google já mostra o site, mas quase ninguém clica.
- Cliques perdidos por página, comparando com o CTR esperado de `data/organic/serp-ctr-config.json`:

| Página | Impressões | Cliques | CTR | Posição | Cliques perdidos |
| --- | ---: | ---: | ---: | ---: | ---: |
| /conteudos/sinapi-desonerado-nao-desonerado/ | 3.924 | 16 | 0,4% | 5,7 | ~141 |
| /medicoes-glosas-obras-publicas/ | 796 | 13 | 1,6% | 5,0 | ~51 |
| /conteudos/empreitada-preco-global-preco-unitario/ | 791 | 4 | 0,5% | 7,9 | ~28 |

- Só as três páginas somam cerca de 220 cliques perdidos em 90 dias, 2,6 vezes todo o tráfego orgânico atual.
- O snippet do SINAPI foi reescrito em 26/11 (d62491219) para "responder de imediato" a dúvida. Em 27/11–03/12 a posição melhorou de 5,9 para 4,8 e o CTR continuou em 0,4%. Consultas como "não desonerado é o mesmo que onerado" (posição 1, 0 cliques) indicam busca sem clique: quando a descrição traz a resposta, o visitante não precisa entrar.
- Pela pesquisa Antares (autocomplete do YouTube, outliers e busca web), a demanda é real ("sinapi desonerado ou não desonerado", "empreitada por preço global e unitário"). O topo é ocupado por definições (Orçafascio, Sienge, CNMP), e nenhum concorrente mostra a transição de 2025–2027 nem uma conta de quantitativo.

## Hipótese

Um snippet que **promete o artefato que só a página tem** (tabela, exemplo com números, ferramenta, ressalva recente) gera mais cliques do que um snippet que entrega a definição. Para um visitante que já leu a definição no Google, o clique vale pelo que vem depois.

## P0: feito nesta mudança

| Página | Descrição nova |
| --- | --- |
| SINAPI | "Em 2026, o SINAPI desonerado não zera a contribuição patronal. Veja a transição até 2027, a tabela lado a lado, um exemplo e o alinhador do edital." |
| Empreitada | "Exemplo: 640 m² no contrato, 768 m² no campo. O que muda na empreitada global e na unitária? Veja a conta, as peças do edital e os erros de regime." |

Os títulos e o corpo das páginas não mudam, para isolar o efeito da descrição. Cada promessa existe na página: resposta executiva com a transição de 2025–2027, tabela comparativa, exemplo, alinhador de base, exemplo reproduzível de 640 → 768 m², peças do regime e erros de regime. O gerador `apply_orcamento_cluster_rewrite.py` foi sincronizado.

**Medição:** CTR por página no GSC com janelas de 7 e 28 dias após a indexação da descrição nova, comparado com a mesma posição. Linha de base de 27/11 a 03/12: SINAPI 0,4% na posição 4,8 e empreitada 0,4% na 8,7. A hipótese se sustenta com CTR ≥ 2% no SINAPI e ≥ 1,5% na empreitada sem queda de posição. O Google pode reescrever a descrição. Nesse caso, registrar o snippet exibido antes de concluir.
**Rollback:** reverter o commit. Não há mudança de rota, canonical ou dado.

## Próximas alavancas (VALIDATE)

1. **P1, snippets seguintes:** /medicoes-glosas-obras-publicas/ tem descrição de cerca de 190 caracteres, cortada na SERP, e é pilar congelado em `data/bofu-dominance/frozen-specs`, por isso a mudança passa pela spec. Depois vêm sinapi-ou-sicro, tributos-bdi e limite-aditivo-25-50. Aplicar o mesmo princípio só depois da leitura de 7 dias do P0.
2. **P1, ponte Antares → site:** cada Short ou post da CONFENGE aponta, com UTM (`medicao-site-confenge.sh link`), para a página que responde a mesma pergunta. Dois itens foram abertos no backlog do Antares com pesquisa: `2026-12-05-sinapi-desonerado-ou-nao-desonerado-qual-base-vai` e `2026-12-05-empreitada-global-ou-unitaria-quem-paga-os-128-m-a`. Os vídeos levam à ferramenta ou ao exemplo, sem substituir a página.
3. **P2, posição 13–45 com demanda:** curva ABC (101 impressões, posição 16,5), cronograma físico-financeiro, projeto de estrutura metálica e capacidade técnica. Para subir, melhorar a página existente: resposta, exemplo e links internos do cluster. Não criar página nova.
4. **P3, intenção divergente, não perseguir:** "geoportal florianópolis" (78 impressões, 0 cliques). Quem busca isso quer o geoportal da prefeitura, e a ferramenta compara malhas do IBGE.

## Mapa consulta → página (GSC 05/09–03/12/2026)

Pergunta: que consultas ainda não têm uma página que responda? Resposta: quase todas já têm. As consultas que trazem impressões caem em páginas existentes, e o que limita os cliques é o CTR ou a posição.

| Tema das consultas | Impressões | Posição | Página que já responde | Ação |
| --- | ---: | ---: | --- | --- |
| desonerado / SINAPI | 600 | 7,4 | /conteudos/sinapi-desonerado-nao-desonerado/ | Snippet (P0) |
| abrir / editar DWG online, IFC para DWG | 261 | 8,5 | /cad/ e /ferramentas/plantas-cortes-ifc/ | Página existe; lacuna só em "IFC para DWG" |
| geoportal florianópolis | 78 | 7,1 | nenhuma (busca a prefeitura) | Não perseguir |
| empreitada global / unitária | 57 | 22,8 | /conteudos/empreitada-preco-global-preco-unitario/ | Snippet (P0) e posição |
| projeto estrutural / metálica | 40 | 24,8 | /projeto-estrutural-concreto-armado/, /projeto-estrutura-metalica/ | Posição |
| terceirização SST / projetos | 33 | 25,1 | /terceirizacao-documentacao-sst/, /terceirizacao-projetos-engenharia/ | Posição |
| perícia de engenharia em condomínio | 30 | 39,8 | nenhuma específica (/engenharia-condominios/ não trata perícia) | **Lacuna** |
| curva ABC | 28 | 45,1 | /conteudos/curva-abc-orcamento-obra/ | Posição |
| AVCB | 27 | 4,0 | produto aposentado (410, REJECT no demand engine) | Não reabrir |
| glosa | 27 | 7,1 | /medicoes-glosas-obras-publicas/ | Snippet (P1) |
| medição / boletim de medição (obra privada) | 14 | 33,6 | só a versão de obra pública | **Lacuna** |
| cronograma físico-financeiro (geral) | 15 | 57,5 | só a versão de obra pública | **Lacuna** |

As lacunas somam cerca de 60 impressões em 90 dias, contra cerca de 1.100 nas páginas que já existem. Página nova só entra pela família declarada em `data/organic/public-family-registry.json` e pelos gates de conversão.

## Observação de dados

`data/bofu-dominance/core/gsc-live-overlay.v1.json` e `data/organic/demand-control-queue.json` têm dados de 2026-08-17/19. A leitura viva está no coletor do Antares (`search-console-confenge.sh consultar`). Decisões de CTR devem usar dado fresco.
