# Projeto estrutural residencial: página para quem vem dos vídeos

Decisão: EXECUTE_NOW, pedido do fundador de 19/12/2026, a partir de uma auditoria externa de conversão.
Frente executiva: Receita, Conversão. Alavancas: receita, distribuição, confiança.
Tempo até evidência: 28 dias depois da troca dos links nos vídeos.

## Tarefa do visitante

Quem assistiu a um vídeo sobre steel frame, laje, fundação ou reforma chega com uma dúvida de casa. A página reconhece o tema, mostra as duas ofertas e abre o contato sem passar pela página inicial.

## O que cada recomendação virou

| Recomendação | Entrega |
|---|---|
| Continuidade com o vídeo | `/projeto-estrutural-residencial/`, com sete temas em âncoras. `utm_content` escolhe o tema, a mensagem e o campo do formulário. |
| Oferta e preço de entrada | Duas ofertas na abertura. O projeto completo mostra preço por m², mínimo, prazo e critérios lidos de `data/projects-ready/service-offer.v1.json`. A segunda opinião mostra entrega e critérios e segue por proposta. Nos temas fora da tarifa por m², a abertura troca o valor por "Preço por proposta". |
| Contato sem fricção | WhatsApp direto com mensagem do tema e formulário de três passos. |
| Prova técnica | Dois comparativos calculados, duas figuras 3D, um projeto demonstrativo e a linha de credenciais do registro. |
| Links nos vídeos | Links completos abaixo, para descrição e comentário fixado. |

## Limites de publicação

- Depoimentos: `data/site/permissioned-proof-registry.json` não tem nenhum aprovado. A página não publica depoimento.
- Número do CREA: o registro de credenciais autoriza "registro profissional ativo no CREA", sem o número.
- Preço da segunda opinião: não há valor autorizado. Quando houver, entra na oferta e o gerador passa a lê-lo.

## Links rastreáveis

A descrição abre no topo, com a abertura já adaptada ao vídeo e as duas ofertas visíveis. O comentário fixado abre direto na âncora do tema. `utm_term` separa os dois na leitura. O teste `tests/projects/structural-residential.test.mjs` lê esta lista e confere cada destino.

### Steel frame vale a pena?

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=steel-frame-longo&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=steel-frame-longo&utm_term=comentario-fixado#steel-frame`

### Laje de isopor: por que ela não cai?

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=laje-de-isopor-longo&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=laje-de-isopor-longo&utm_term=comentario-fixado#laje-trelicada`

### Laje com isopor (Short)

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=laje-de-isopor-short&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=laje-de-isopor-short&utm_term=comentario-fixado#laje-trelicada`

### Planta de casa 3 quartos

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=casa-terrea-3-quartos-longo&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=casa-terrea-3-quartos-longo&utm_term=comentario-fixado#casa-terrea`

### Sapata ou estaca?

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=sapata-ou-estaca-longo&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=sapata-ou-estaca-longo&utm_term=comentario-fixado#fundacao`

### Prédios tortos de Santos

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=predios-tortos-santos-short&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=predios-tortos-santos-short&utm_term=comentario-fixado#fundacao`

### Pode tirar uma parede do apartamento?

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=tirar-parede-short&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=tirar-parede-short&utm_term=comentario-fixado#parede`

### Muro de arrimo em declive

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=muro-de-arrimo-short&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=shorts&utm_content=muro-de-arrimo-short&utm_term=comentario-fixado#muro-de-arrimo`

### Casa container

- Descrição: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=casa-container-longo&utm_term=descricao`
- Comentário fixado: `https://confenge.com.br/projeto-estrutural-residencial/?utm_source=youtube&utm_medium=video&utm_campaign=longos&utm_content=casa-container-longo&utm_term=comentario-fixado#casa-container`

A troca nos vídeos é uma ação pública e só acontece com a página em produção e com autorização do fundador.

## Dados e medição

- O formulário usa o contrato `shared_lead_form_v1`. As respostas dos passos 1 e 2 entram no campo `mensagem`, já existente. Nenhum campo novo é gravado.
- Eventos: `whatsapp_click`, `project_cta_click`, `lead_form_start`, `lead_form_step`, `lead_form_submit` e `lead_persisted`, com `route_family=structural-residential`.
- Sinal de sucesso: pedidos e conversas de WhatsApp por tema, e não visitas.

## Reversão

Reverter o commit remove a página, os dois links internos e os registros. Se os vídeos já apontarem para ela, crie antes um redirecionamento para `/projetos/estruturas/`.
