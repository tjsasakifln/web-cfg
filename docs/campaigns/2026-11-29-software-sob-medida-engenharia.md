# Desenvolvimento de software sob medida para engenharia

Decisão do fundador em 29/11/2026. `EXECUTE_NOW` na frente `INBOUND_ENGINE`
para publicar a oferta e `VALIDATE` para avaliar sua procura. Alavancas de
distribuição e receita. A hipótese é que quem testa uma ferramenta pública
reconheça um trabalho que precisa repetir com critérios próprios e relate um
caso viável. O mesmo percurso atende cada nova visita sem criar trabalho
manual até haver consulta.

## Percurso público

- `/servicos/software-sob-medida-engenharia/` explica aplicações, escopo,
  teste e entrega. A oferta é por proposta, sem preço ou checkout publicados.
- `/conteudos/automatizar-planilhas-de-engenharia/` ajuda a escolher entre
  melhorar o Excel, automatizar uma etapa e contratar um aplicativo.
- `/conteudos/automacao-cad-bim/` trata de arquivos em lote, exceções e
  conferência de propriedades. Não duplica os guias operacionais de formato.
- Os três textos usam exemplos demonstrativos e apontam para ferramentas
  prontas. Serviços e Biblioteca ligam as páginas novas. No catálogo e na
  biblioteca de planilhas, o convite aparece depois da busca e antes dos
  resultados. CAD, BIM, orçamento e vigas têm convites contextuais, sem
  mudar a execução das ferramentas.
- Usar os canais institucionais de WhatsApp e e-mail. A mensagem identifica
  a oferta e a página e ajuda a descrever tarefa, frequência, saída e uso.
  O endereço de e-mail também é legível sem um aplicativo configurado.
  Não solicitar arquivo nem cobrar pelo contato. O visitante decide enviar
  a mensagem em seu aplicativo.

## Responsabilidade, medição e reversão

Aplicam-se as emendas de ADR-STRAT-002 e ADR-STRAT-004. O web-cfg publica o
conteúdo e a descoberta em HTML. Não grava conversa externa, não envia
mensagens e não cria origem comercial paralela. A carteira, a proposta e os
resultados pertencem ao fluxo comercial existente.

Os cliques usam identificadores estáticos por ponto de entrada. A visita
ao bloco de consulta é navegação por âncora. A transição do guia identifica
o destino canônico do serviço, sem contar contato. Abertura de WhatsApp ou
e-mail não comprova envio, recebimento ou persistência. Não
registrar conteúdo de mensagem, arquivo, fórmula ou dados pessoais nas
medições do site. Na carteira, contar separadamente consultas recebidas,
oportunidades com rotina e entrega definidas, propostas, contratos e valores
recebidos. Qualificar frequência, esforço atual, disponibilidade dos dados e
capacidade de entrega antes de propor prazo e valor. Se uma solução pronta
atender, indicar a ferramenta adequada antes de propor desenvolvimento.

Evidência técnica após release: SHA público, links de ida e volta, citações
canônicas e sitemap, além dos canais com assunto certo e sem envio automático.
A primeira leitura de demanda usa 28 dias completos após publicação, com o
Search Console e a carteira quando disponíveis. Uma amostra pequena não
sustenta concluir ganho ou ausência de demanda. Sem gerar variações de URL por
palavra-chave, disciplina ou local.

O censo de fontes passou a incluir as três páginas. As medições apontaram
a mesma fonte local, com 41,25 KB gzip por rota e nenhum novo arquivo de
fonte. A atualização do baseline registrou somente essas URLs, sem mudar
os limites nem a evidência histórica de deslocamento de layout.

## Revisão adversarial do PR #935

A busca das ferramentas continua antes do convite. Na biblioteca de
planilhas, o convite deixou o fim dos 45 modelos e agora é visível antes
deles. O guia de planilhas inclui um exemplo de como estimar o tempo poupado
sem confundir a estimativa com uma promessa. O canal de consulta oferece um
rascunho editável e não envia nenhuma mensagem.

As contraprovas em navegador conferem que a âncora não registra acesso a
formulário, que os guias identificam o serviço de destino e que WhatsApp
e e-mail não produzem eventos de lead nem expõem o texto da mensagem. O
Lighthouse passa a medir a oferta e um representante dos dois guias, sem
mudar nenhum limiar.

A recaptura usa os 17 blobs protegidos do commit
`249355c84905d5d135839b43b53e8fe4d2fd6554`. Os dois sitemaps recebem
somente as três URLs desta entrega. O módulo de analytics e seu bundle
recebem a rota canônica; os outros 13 blobs e o histórico do checkpoint
permanecem intactos.

Reverter pelo fluxo canônico da Netcup com a release anterior ou pelo revert
desta alteração. A entrega não muda credenciais, preços, créditos, pedidos,
exportações nem coleta entradas das ferramentas ou dados da mensagem.

## Convite no carregamento do editor de DWG (10/12/2026)

Decisão do fundador: convidar quem usa o editor a contratar um software
personalizado, junto do logotipo exibido enquanto a área de desenho carrega.
`EXECUTE_NOW`, frente `INBOUND_ENGINE`, alavancas de distribuição e receita.
Tarefa do visitante: abrir o desenho; o convite não a atrasa nem a condiciona.

- A tela de carregamento fica em `/cad/`, e não no quadro do editor, para o
  clique usar a medição existente (`whatsapp_click`, posição `cad_loading`).
- O convite sai quando o editor responde ou falha e não volta ao abrir outro
  desenho no editor já carregado. A página alinha o editor no início da carga, como já fazia no fim.
- O WhatsApp abre em outra aba. O prazo de espera pelo editor é suspenso com a
  aba oculta e recomeça no retorno, para que a conversa não cancele o carregamento.

Evidência inicial em 28 dias: cliques em `cad_loading` e consultas recebidas.
Reverter pelo revert desta alteração. ADRs 002 e 004 preservados.
