# Busca orgânica em /projeto-estrutural-residencial/

Decisão: EXECUTE_NOW, pedido do fundador de 19/12/2026. Frente: `private_projects`. Alavancas: receita e distribuição. Tempo até evidência: 28 dias depois da publicação. Complementa `2026-12-19-projeto-estrutural-residencial-youtube.md`, que criou a página.

## Trabalho do visitante

Quem vai construir já sabe que precisa do projeto estrutural e está comparando: quanto custa, o que vem, como escolher e quem assina. A página responde às quatro perguntas e leva ao simulador, à proposta ou ao WhatsApp.

**Hipótese:** preço real por área e prazo, calculado na hora, com condições e escopo visíveis, responde melhor à busca de preço do que as páginas que hoje ocupam o resultado, que publicam faixa de mercado ou nenhum valor.

## Palavras e página dona

Volumes mensais do Ubersuggest, Brasil, em 19/12/2026. São estimativas da ferramenta.

| Grupo de busca | Volume | Página dona |
|---|---:|---|
| projeto estrutural residencial | 720 | `/projeto-estrutural-residencial/` |
| valor, preço e quanto custa o projeto estrutural | cerca de 690, somadas 10 variações | `/projeto-estrutural-residencial/`, seção de preço |
| projeto estrutural de casa, casa térrea, sobrado e dois pavimentos | cerca de 760, somadas 10 variações | `/projeto-estrutural-residencial/` |
| arquiteto pode assinar ou fazer projeto estrutural | 460 | `/projeto-estrutural-residencial/`, uma dúvida curta |
| projeto estrutural, sem qualificador | 3.600 | `/projetos/estruturas/` |
| projeto estrutural de concreto armado | fora deste grupo | `/projeto-estrutural-concreto-armado/` |
| casa pronta e pacote de disciplinas | fora deste grupo | `/projetos-prontos/` |
| como ler projeto estrutural | 790, somadas 3 variações | `/conteudos/como-ler-projeto-estrutural/` |

Os títulos da página sempre dizem residencial, casa ou obra do visitante, para não disputar o termo amplo.

## O que mudou

- Título, descrição e seção de preço respondem à busca de valor, com tarifa, mínimo e prazo juntos.
- Calculadora de área e prazo, com a mesma regra de arredondamento do pedido. O servidor continua fazendo a cotação que vale.
- Tabela de 70 a 300 m², com a explicação do valor mínimo até 100 m².
- Seções novas: peças do projeto e uso na obra; casa térrea e sobrado; o que conferir antes de fechar; etapas da contratação.
- Quatro dúvidas novas. A de atribuição profissional cita a lei e a divergência entre os conselhos, sem decisão judicial.
- Dados estruturados: `Service` com `Offer` restrita à contratação online. A tarifa é `minPrice` por m² (`MTK`), com o mínimo do pedido, e nunca `Offer.price`.
- Dois links de guias com âncora "projeto estrutural residencial": leitura de projeto e escolha da fundação.
- A fonte do guia de cronograma voltou a incluir o modelo em Excel já publicado. Antes, regenerar os guias apagava o link.

Não mudaram: ofertas, preços, condições, formulário, temas dos vídeos e seus links.

## Revisão adversarial do escopo

Feita pelo Gemini 4 Neon, raciocínio xhigh, antes da implementação. Parecer: reprovado, com oito correções mínimas.

| Achado | Tratamento |
|---|---|
| Decisão judicial isolada na dúvida sobre arquiteto | Retirada |
| Tarifa sem mínimo, e "o que muda o valor" diferente da fórmula | Mínimo e prazo em todo ponto de entrada; online, só área e prazo mudam o preço |
| Promessa sobre financiamento e prefeitura | Pergunta de financiamento retirada; sondagem, taxas e aprovação aparecem como itens à parte |
| Palavras sem página dona | Matriz acima |
| JSON-LD podia informar o projeto inteiro por R$ 12,90 | `minPrice`, unidade, mínimo e limites de área |
| Seções novas enterrariam preço e temas | Preço e temas continuam primeiro; seções novas depois, com botão próprio para a proposta |
| Edição de seis outras páginas no mesmo PR | Reduzida a dois guias sem corpo congelado |
| Faltavam calculadora, sobrado, exemplo de peças e medição | Incluídos |

Uma segunda rodada revisou a implementação e apontou cinco correções: preço sem contexto quando não há JavaScript, botão da comparação fora do caminho online, pendências na etapa de início, área escrita como "1.000" e reversão isolada. Todas foram aplicadas; a última, com commits separados em vez de outro PR, porque os links só fazem sentido com a página. Terceira rodada: aprovado, sem defeito bloqueante ou importante. Os três itens menores também foram corrigidos.

Não adotado: vídeo incorporado na página, por peso e porque a página recebe quem acabou de ver o vídeo.

## Dados, analytics e ADR

- Preço: `data/projects-ready/service-offer.v1.json`, só leitura. Texto: `data/projects/structural-residential.v1.json`.
- Eventos existentes: `project_cta_click`, `whatsapp_click` e `lead_form_step`. Posição nova: `compare`. A calculadora não envia dados.
- ADR-STRAT-002 e ADR-STRAT-004 sem alteração: mesma marca, mesma rota e mesma oferta.

## Medição e reversão

- Logo após publicar: auditoria da página no Ubersuggest, com meta de 100 e nenhum problema, e validação dos dados estruturados.
- 14, 28 e 56 dias: impressões, cliques e posição por grupo de busca; WhatsApp, formulário e ida ao simulador, separando busca e YouTube.
- Reverter se houver erro de indexação ou de dados estruturados, ou se a proporção de contatos vindos do YouTube cair nas duas primeiras leituras com volume comparável.
- Reversão: `git revert` do commit da página. Ela volta à versão dos vídeos, no mesmo endereço. Os links dos guias e a correção da fonte do cronograma estão em commits próprios e podem ficar.
