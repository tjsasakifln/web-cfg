# Demanda de busca pela pesquisa Antares: onda 7 com 5 guias (07/12/2026)

Decisão: **EXECUTE_NOW** (pedido do fundador em 07/12/2026: aplicar a esteira
Antares só no que serve ao site, para saber o que está sendo buscado agora em
engenharia e construção e cobrir o que falta). Frente executiva: aquisição
orgânica. Alavancas: **distribuição** (consultas novas com página própria) e
**dados** (cada grupo de consulta passa a ter URL medida no Search Console).
Tempo até evidência: HTML e sitemap no deploy, inspeção do Google em D+14,
impressões por rota em D+28.

Continuação de `docs/campaigns/2026-12-05-paginas-lacunas-busca.md` e da
matriz `docs/campaigns/2026-12-06-matriz-estrategia-conteudo.md`. As ondas 1
a 6 não foram alteradas; esta é a onda 7 do mesmo gerador
(`scripts/site/search_gap_onda7.py`).

## O que foi usado do Antares

O Antares é feito para vídeo. Nesta execução entrou apenas a parte de
pesquisa de demanda, sem roteiro, produção ou publicação em redes:

1. **`antares-pesquisa`, autocomplete do YouTube** (`demanda.mjs sugestoes`,
   pt-BR, Brasil): 99 sementes de engenharia e construção × 4 modificadores
   (vazio, "como", "quanto custa", "o que é"), 396 consultas, 1.954 sugestões
   únicas. Guardadas só as contagens por grupo; nenhum dado da YouTube Data
   API foi persistido.
2. **Cobertura**: cada sugestão foi cruzada com título, H1, descrição e H2 das
   307 páginas indexáveis dos sitemaps. Sugestões fora do tema (jogos, música,
   automotivo, saúde) foram descartadas por leitura.
3. **Search Console** (05/11–05/12/2026, coletor somente leitura): 1.453
   impressões e 37 cliques em 263 consultas. Os três maiores volumes (SINAPI
   desonerado, empreitada, editor de DWG) já tiveram título e descrição
   reescritos em 05/12 (#960); reescrever de novo antes de D+28 apagaria a
   medição. Nenhum snippet foi alterado neste PR.
4. **Comentários do canal** (`_antares/comentarios/pendentes.json`) e
   **estratégia** (`_antares/canal.yaml`): lidos para confirmar público e tom;
   não mudaram a escolha.

## Grupos sem página e decisão

| Grupo (sugestões sem página / total) | Decisão |
|---|---|
| traço de concreto (31/31) | **Publicado**: `/conteudos/traco-de-concreto/` (E13 da matriz) |
| projeto estrutural (17/19), projeto de fundação (13/13) | **Publicado**: `/conteudos/como-ler-projeto-estrutural/` (E6) |
| sondagem (19/19, filtradas as de saúde e educação) | **Publicado**: `/conteudos/sondagem-spt-como-ler/` (E4) |
| fundação de casa (11/15), sapata (22/23), viga baldrame, radier | **Publicado**: `/conteudos/fundacao-de-casa-qual-escolher/` |
| disjuntor (26/26), quadro de distribuição (26/26) | **Publicado**: `/conteudos/como-dimensionar-disjuntor/` |
| fossa séptica (22/22), sumidouro (21/21) | **Próximo PR**: a NBR 7229 e a NBR 13969 foram substituídas pela NBR 17076:2024; o guia sai quando os coeficientes da norma vigente forem conferidos no texto (o fundador vai disponibilizar a norma) |
| habite-se (18/18), alvará (7/7) | **Próximo lote** (G6 e G8 da matriz, confirmados em 06/12): dependem de regra municipal; exigem fonte por município |
| aterramento TN/TT (24/24) | **Próximo lote**: seção ou guia próprio ligado ao projeto elétrico |
| drywall, steel frame, impermeabilização, porcelanato, pintura | **Não publicar**: intenção de execução (faça você mesmo) sem serviço dono no site |

## Mapa intenção → página → serviço

| Guia | Artefato | Serviço dono | Ferramentas |
|---|---|---|---|
| traço de concreto | classe mínima por ambiente, condições de preparo, conta de cimento/areia/brita/água por m³ e rendimento de um saco | `/projeto-estrutural-concreto-armado/` | planilha de volume de concreto, seção de concreto armado |
| como ler projeto estrutural | ordem das pranchas, decodificação de armaduras, notas e lista antes de executar | `/revisao-tecnica-projetos-engenharia/` e projeto estrutural | seção de concreto armado, viga contínua |
| sondagem SPT | leitura do boletim, faixas de compacidade e consistência, limites | `/projeto-de-fundacoes/` | CPT e estacas, pressão na sapata |
| fundação de casa | quadro de escolha, papel da viga baldrame, declive e umidade, insumos do projeto | `/projeto-de-fundacoes/` | radier, CPT e estacas, pressão na sapata |
| dimensionar disjuntor | regra Ib ≤ In ≤ Iz, capacidade dos cabos, agrupamento, exemplo do chuveiro, DR | `/projeto-eletrico/` | diagrama unifilar, queda de tensão |

## Fontes conferidas

- **NBR 5410:2004**, tabelas 36 (método B1, PVC 70 °C, 2 condutores
  carregados: 17,5 / 24 / 32 / 41 / 57 / 76 A), 42 (agrupamento em feixe:
  0,80 / 0,70 / 0,65) e 47 (seções mínimas 1,5 e 2,5 mm²), conferidas na
  reprodução do guia de dimensionamento da Prysmian.
- **NBR 6118** tabela 7.1 e **NBR 12655** (condições de preparo A, B e C):
  texto pago não aberto; citadas pelo tema e pela edição vigente. A limitação
  das condições B e C foi conferida em material técnico que reproduz a edição
  de 2015.
- **NBR 6484**: ensaio (martelo de 65 kg, queda de 75 cm, N-SPT nos 30 cm
  finais) e tabela de estados da edição de 2001, conferida em material de
  ensino; o guia nomeia a edição.
- **NBR 8036**: fontes secundárias divergem quanto ao número mínimo de furos;
  o guia não publica números e remete à norma.
- Contas dos exemplos (consumo de cimento 357,9 kg/m³; rendimento de 0,14 m³
  por saco; chuveiro de 34,1 A e cabos agrupados) refeitas em script.

## Implementação e gates

- `scripts/site/search_gap_onda7.py` (conteúdo), `search_gap_ondas.py`
  (agregação), `publish_search_gap_guides.py` (páginas, cards do diretório,
  ItemList e links das ferramentas) e `register_search_gap_guides.py`
  (sitemaps, disposição, baseline de desempenho, teste de metadados, contrato
  de logo). `python3 -m scripts.organic sitemap-audit` sem pendências.
- Família `editorial-library`, já registrada em
  `data/organic/public-family-registry.json`. Nenhuma rota comercial, preço,
  formulário, consentimento ou marca alterados.

## Analytics

Linha de base: nenhuma das 5 rotas existe no índice em 07/12/2026. Em D+28
da indexação: impressões, cliques e posição por rota
(`search-console-confenge.sh consultar --corte pagina`), cliques nas
ferramentas e no serviço (`cta_click` com `data-cta-id` `guia-traco-*`,
`guia-ler-estrutural-*`, `guia-sondagem-*`, `guia-fundacao-casa-*`,
`guia-disjuntor-*`). Rota sem impressões em 60 dias entra em revisão de
título e conteúdo, não em expansão de volume. Oportunidade, proposta e
resultado pertencem ao Warmbly.

## Rollback

Reverter o merge. Para retirar um guia isolado: remover o dicionário de
`search_gap_onda7.py`, apagar a pasta em `conteudos/`, o card do diretório,
o parágrafo de guia relacionado na ferramenta e as entradas dos inventários.
Rota retirada responde 410 ou redireciona ao guia mais próximo do tema, nunca
à home.

ADR afetada: nenhuma fronteira cruzada (ADR-STRAT-002: superfície única
confenge.com.br; família editorial existente; ADR-STRAT-004 sem nova oferta).
