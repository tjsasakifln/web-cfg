# Demanda de busca pela pesquisa Antares: ondas 7 e 8 com 9 guias (07 e 08/12/2026)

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
(`scripts/site/search_gap_onda7.py`). A onda 8 (`scripts/site/search_gap_onda8.py`,
08/12/2026) publica os três grupos que a onda 7 deixou para o lote seguinte:
habite-se, alvará de construção e aterramento TN/TT.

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
| fossa séptica (22/22), sumidouro (21/21) | **Publicado**: `/conteudos/fossa-septica-sumidouro-dimensionamento/`, pela NBR 17076:2024, que cancelou e substituiu a NBR 7229 e a NBR 13969 |
| habite-se (18/18) | **Publicado na onda 8**: `/conteudos/habite-se-como-tirar/` (G6 da matriz). Caminho geral com fontes federais; documentos, taxas e prazos remetidos ao município |
| alvará (7/7) | **Publicado na onda 8**: `/conteudos/alvara-de-construcao-como-tirar/` (G8). Parâmetros urbanísticos e sequência do pedido; valores por zona remetidos à lei municipal |
| aterramento TN/TT (24/24) | **Publicado na onda 8**: `/conteudos/aterramento-eletrico-tn-tt/`, ligado ao projeto elétrico |
| drywall, steel frame, impermeabilização, porcelanato, pintura | **Não publicar**: intenção de execução (faça você mesmo) sem serviço dono no site |

## Mapa intenção → página → serviço

| Guia | Artefato | Serviço dono | Ferramentas |
|---|---|---|---|
| traço de concreto | classe mínima por ambiente, condições de preparo, conta de cimento/areia/brita/água por m³ e rendimento de um saco | `/projeto-estrutural-concreto-armado/` | planilha de volume de concreto, seção de concreto armado |
| como ler projeto estrutural | ordem das pranchas, decodificação de armaduras, notas e lista antes de executar | `/revisao-tecnica-projetos-engenharia/` e projeto estrutural | seção de concreto armado, viga contínua |
| sondagem SPT | leitura do boletim, faixas de compacidade e consistência, limites | `/projeto-de-fundacoes/` | CPT e estacas, pressão na sapata |
| fundação de casa | quadro de escolha, papel da viga baldrame, declive e umidade, insumos do projeto | `/projeto-de-fundacoes/` | radier, CPT e estacas, pressão na sapata |
| dimensionar disjuntor | regra Ib ≤ In ≤ Iz, capacidade dos cabos, agrupamento, exemplo do chuveiro, DR | `/projeto-eletrico/` | diagrama unifilar, queda de tensão |
| fossa séptica e sumidouro | fórmula e tabelas do tanque, exemplo de 5 pessoas, medidas mínimas, área do sumidouro, distâncias | `/projeto-hidrossanitario/` | vazão de esgoto, consumo do reservatório |
| habite-se (onda 8) | o que a vistoria confere, documentos técnicos, Corpo de Bombeiros, CNO, SERO, CND e averbação, obra diferente do projeto | `/projetos-complementares-engenharia/` e prevenção de incêndio | prontidão técnica (com link de volta), relatório fotográfico |
| alvará de construção (onda 8) | consulta de viabilidade, parâmetros urbanísticos, pedido, reforma, deveres depois do alvará | `/projetos/` e revisão técnica | organizar pranchas em PDF (com link de volta), medir planta |
| aterramento TN/TT (onda 8) | letras e esquemas, qual a casa usa, tabela 58, eletrodo nas fundações, condição do TT com DR, erros comuns | `/projeto-eletrico/` e SPDA | diagrama unifilar, queda de tensão; link de volta na ferramenta de energia solar |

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
- **NBR 17076:2024** (versão corrigida de 06/05/2025, cópia fornecida pelo
  fundador em 08/12/2026, lida página a página): prefácio (cancela e
  substitui a NBR 7229:1993 e a NBR 13969), escopo (até 12.000 L/dia e
  3,80 kg DBO/dia), 4.7.2, 5.1.2, 5.11.3, tabela 1, Anexo A (fórmula, tabelas
  A.1 a A.3, A.3 a A.6) e Anexo K (K.1, K.3, K.3.1.3 a K.3.1.8, K.3.2). O
  texto da norma não foi versionado nem reproduzido além dos valores citados.
- **Onda 8, habite-se e alvará**: Constituição, art. 30, VIII; Estatuto da
  Cidade, art. 41, I; Lei 6.015/1973, arts. 167, II, item 4, e 169 (texto lido
  no Planalto); Lei 6.496/1977, art. 1º (lido no Planalto); Lei 12.378/2010;
  Lei 5.194/1966, art. 16; páginas da Receita Federal sobre CNO, CND de obra e
  o caminho do cadastro à averbação (CNO em até 30 dias do início, IN RFB
  2.061/2021, art. 18); página do CBMSC com o habite-se pelo e-SCI, citada
  como exemplo estadual. Nenhum prazo, taxa ou lista municipal foi publicado:
  a página de alvará de Florianópolis lida era a de funcionamento, e as de São
  Paulo não confirmaram os nomes dos atos, por isso nenhuma cidade é citada
  como regra.
- **Onda 8, aterramento**: tabela 58 da NBR 5410 (seção mínima do PE: S, 16 e
  S/2) e mínimos do PE fora do conduto (2,5 e 4 mm²) conferidos na reprodução
  do guia Prysmian; 5.1.2.2.4 (proteção por seccionamento automático) e 6.4
  (aterramento e equipotencialização) citados pela seção. Os limites de RA do
  exemplo TT são contas da condição RA × Idn ≤ 50 V. A fonte do site não tem
  os glifos Ω e Δ: o texto escreve "ohms" e "Idn".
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

Linha de base: nenhuma das 6 rotas existe no índice em 07/12/2026. Em D+28
da indexação: impressões, cliques e posição por rota
(`search-console-confenge.sh consultar --corte pagina`), cliques nas
ferramentas e no serviço (`cta_click` com `data-cta-id` `guia-traco-*`,
`guia-ler-estrutural-*`, `guia-sondagem-*`, `guia-fundacao-casa-*`,
`guia-disjuntor-*`, `guia-fossa-*`; na onda 8, `guia-habite-se-*`,
`guia-alvara-*` e `guia-aterramento-*`). Linha de base da onda 8: nenhuma das 3 rotas
existe no índice em 08/12/2026. Rota sem impressões em 60 dias entra em revisão de
título e conteúdo, não em expansão de volume. Oportunidade, proposta e
resultado pertencem ao Warmbly.

## Rollback

Reverter o merge. Para retirar um guia isolado: remover o dicionário de
`search_gap_onda7.py` ou `search_gap_onda8.py`, apagar a pasta em `conteudos/`, o card do diretório,
o parágrafo de guia relacionado na ferramenta e as entradas dos inventários.
Rota retirada responde 410 ou redireciona ao guia mais próximo do tema, nunca
à home.

ADR afetada: nenhuma fronteira cruzada (ADR-STRAT-002: superfície única
confenge.com.br; família editorial existente; ADR-STRAT-004 sem nova oferta).
