# Da busca ao serviço certo: páginas de serviço, guias e contato

**Decisão:** EXECUTE_NOW, pedido do fundador de 28/12/2026. **Prioridade:** P1. **Frente:** INBOUND ENGINE.
**Alavancas:** receita, distribuição e dados. **Tempo até evidência:** contato em 7 dias; busca em 28 dias depois de o
Google reler as páginas. **ADR afetada:** nenhuma; rotas, ofertas, preços e a fronteira com o Warmbly não mudam.

**Tarefa do visitante:** entender o problema no guia e chegar a quem projeta, inspeciona, avalia, orça ou defende.

**Hipótese:** os guias recebem quase toda a busca, mas citavam o serviço e o contato quase só no bloco
final. Ligar o guia ao serviço, no ponto em que o leitor precisa dele, melhora a descoberta das páginas de serviço e
gera pedidos com assunto definido.

## O que muda

1. **Links no corpo:** 78 links de guias e ferramentas para 21 serviços, em `scripts/site/service_links.py`.
2. **Um contato no meio da leitura:** depois da resposta, uma frase própria do guia liga ao serviço e ao WhatsApp. Vem
   junto da primeira frase de serviço ou, nos guias sem ela, no fim da primeira seção (`scripts/site/guide_invites.py`).
   Sete guias de arquivo ou conceito ficam sem contato no meio.
3. **Páginas de serviço:** o termo que o comprador usa entra no título, na abertura e nas dúvidas. Hubs `/servicos/` e
   `/projetos/` passam a ligar às especialidades.
4. **Contato:** a mensagem leva o assunto do guia; o laudo estrutural abre o formulário no tipo certo; o compartilhar sai
   da frente do contato.
5. **Medição:** compartilhamento e download deixam de contar como contato ou ida a serviço. A série tem quebra em
   28/12/2026, registrada no dicionário de eventos: não comparar os totais de antes e depois sem esse ajuste.

Páginas com leitura de título aberta mantêm título, descrição e H1; nelas só mudam corpo, dúvidas e links, que não
aparecem no resultado da busca. Exceção: `/projeto-de-fundacoes/`, ainda fora do índice do Google. A fila com datas está em
`2026-12-28-snippets-guias-ferramentas.md`.

## Medição e reversão

- Cliques `servico-*` e `convite-*` por guia; pedidos com o serviço identificado.
- O resultado que decide é a oportunidade qualificada por núcleo, ligada a proposta e receita, não o número de cliques.
- Os identificadores de evento levam só rota e posição, sem dado pessoal; origem e atribuição seguem o contrato
  `CONFENGE_WEB` já em uso.
- Repetição: o vínculo entre guia e serviço tem fonte única e teste; um guia novo só passa com frase própria ou exceção
  declarada. Cem guias a mais não exigem cem ajustes manuais nas páginas de serviço.
- Search Console por serviço, 28 dias depois da releitura: exibições, posição e cliques.
- `/aditivos-obras-publicas/` é página congelada e não muda aqui.
- Depois de publicar, pedir indexação de `/projeto-de-fundacoes/`, `/aditivos-obras-publicas/` e
  `/defesa-tecnica-contratos-publicos/`.

**Dono:** web-cfg. **Reversão:** desfazer o merge e regerar as páginas; não há dado persistido.

## Revisão adversarial

Crítica do Gemini sobre os textos, julgada item a item em 28/12/2026.

- **Aceito:** convite padronizado antes da resposta (refeito); serviço errado em perícia, infiltração, as built e SPDA;
  LTCAT separado de insalubridade; causa única para disjuntor que desarma; chuva comum como justificativa de atraso;
  condições da contratação online em fundações; lei estadual de inspeção predial; ART ou RRT; títulos em medição
  devolvidos à fila.
- **Não aceito:** limite rígido de 60 caracteres com a marca, porque o termo buscado vem no começo e o corte só atinge a
  marca; retirar links dos guias com medição de título aberta, porque o corpo não altera o resultado exibido na busca.
- **Limite:** as normas citadas não foram abertas nesta revisão. O texto técnico das páginas de serviço espera a leitura
  do responsável técnico.
