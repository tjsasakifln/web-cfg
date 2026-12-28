# Da busca ao serviço certo: páginas de serviço, guias e contato

**Decisão:** EXECUTE_NOW, pedido do fundador de 28/12/2026. **Prioridade:** P1. **Frente:** INBOUND ENGINE.
**Alavancas:** receita, distribuição e dados. **Tempo até evidência:** contato em 7 dias; busca em 28 dias depois de o
Google reler as páginas. **ADR afetada:** nenhuma; rotas, ofertas, preços e a fronteira com o Warmbly não mudam.

**Tarefa do visitante:** entender o problema no guia e chegar a quem projeta, inspeciona, avalia, orça ou defende.

**Hipótese:** os guias recebem quase toda a busca, mas quase não ligavam aos serviços, e o contato aparecia no fim do
texto. Ligar o guia ao serviço, no ponto em que o leitor precisa dele, melhora a descoberta das páginas de serviço e
gera pedidos com assunto definido.

## O que muda

1. **Links no corpo:** 78 links de guias e ferramentas para 21 serviços, em `scripts/site/service_links.py`.
2. **Convite no começo dos guias:** serviço e WhatsApp logo após o sumário, em `scripts/site/guide_invites.py`.
3. **Páginas de serviço:** o termo que o comprador usa entra no título, na abertura e nas dúvidas. Hubs `/servicos/` e
   `/projetos/` passam a ligar às especialidades.
4. **Contato:** a mensagem leva o assunto do guia; o laudo estrutural abre o formulário no tipo certo; o compartilhar sai
   da frente do contato.
5. **Medição:** compartilhamento e download deixam de contar como contato ou ida a serviço. A série tem quebra em
   28/12/2026, registrada no dicionário de eventos: não comparar os totais de antes e depois sem esse ajuste.

Páginas com leitura de título aberta mantêm título, descrição e H1. A fila com datas está em
`2026-12-28-snippets-guias-ferramentas.md`.

## Medição e reversão

- Cliques `servico-*` e `convite-*` por guia; pedidos com o serviço identificado.
- Search Console por serviço, 28 dias depois da releitura: exibições, posição e cliques.
- `/aditivos-obras-publicas/` é página congelada e não muda aqui.
- Depois de publicar, pedir indexação de `/projeto-de-fundacoes/`, `/aditivos-obras-publicas/` e
  `/defesa-tecnica-contratos-publicos/`.

**Dono:** web-cfg. **Reversão:** desfazer o merge e regerar as páginas; não há dado persistido.
