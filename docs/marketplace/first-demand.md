# Primeiras demandas e perfis

**Decisão** · EXECUTE_NOW no produto, VALIDATE para liquidez. Frente INBOUND ENGINE.
Alavancas de distribuição, dados e confiança. Autoridade: [ADR-MARKETPLACE-001](../architecture/ADR-MARKETPLACE-001-engineering-services.md).

## O que destravar

Em 26/11, o diagnóstico registrado no ADR encontrou cadastro aberto, zero perfis publicados e pagamentos desligados. A busca vazia já oferecia uma saída, mas levava à triagem genérica em outra página, e o processo de primeira publicação esperava pelo Stripe. A hipótese é que dá para colher demanda real antes de ter densidade no diretório e, em paralelo, dar ao profissional algo útil assim que passar pela revisão: um perfil que ele próprio pode compartilhar.

## O que adaptar dos casos de mercado

- O iFood recebia pedidos por telefone como DiskCook antes de lançar site e aplicativo. A aplicação aqui é registrar a intenção pelo canal que já funciona, sem esperar pelo ciclo transacional completo. [Histórico institucional](https://institucional.ifood.com.br/wp-content/uploads/2024/01/Relato-de-Impacto-iFood-2021-4.pdf#page=7)
- O GetNinjas recebe categoria, detalhes e local antes de encaminhar o pedido. A adaptação para engenharia é aceitar uma situação ainda incompleta, pedir cidade/UF ou remoto quando o cliente souber e receber a solicitação em privado, sem prometer distribuição. [Como fazer um pedido](https://www.getninjas.com.br/central-de-ajuda/cliente/pedidos-sou-cliente/como-fazer-um-pedido)
- O Airbnb guia o novo anfitrião da configuração até a primeira reserva. Aqui a interface explicita conta, envio e revisão. O link do perfil aprovado entrega valor antes da primeira proposta, sem reduzir a conferência de habilitação. [Airbnb Setup](https://news.airbnb.com/the-2022-winter-release-introducing-airbnb-setup)
- A Uber avalia oferta por área, tipo de viagem e tempo até o pareamento. Em engenharia a resposta é assíncrona. A aplicação é observar a primeira proposta por especialidade e região, sem prometer disponibilidade instantânea ou construir um algoritmo antes de haver demanda. [Como a Uber faz o pareamento](https://www.uber.com/us/en/marketplace/matching/)

## O que entra nesta mudança

1. Cliente abre `/profissionais/#contratar` e registra a necessidade sem conta nem prestador selecionado. O formulário reutiliza a validação, o antispam, a idempotência, a persistência e o recibo de `/api/web/lead`. O WhatsApp continua como alternativa quando o formulário não puder ser usado. A origem `CONFENGE_WEB`, a família `marketplace-engenharia`, o ativo `engineering-marketplace` e o CTA `marketplace-demand-submit` distinguem o formulário na captação já existente. Nome, contato e mensagem só vão para o registro privado. Confirmação de envio não é promessa de proposta, prazo, profissional ou pagamento.
2. Profissional cria ou retoma a conta, envia os dados essenciais e acompanha a revisão. A fila privada da aplicação mostra os perfis prontos para revisão. Somente a operação, com evidência, pode publicar. O link direto consulta a mesma API pública do diretório, portanto perfil pendente, editado ou retirado não aparece pelo link. O conhecimento técnico exigido na revisão não muda. Stripe e a comissão continuam sujeitos aos controles existentes.
3. O perfil pode gerar indicação e levar a um pedido direcionado no marketplace ou a uma triagem com a CONFENGE. São fluxos distintos. A triagem não cria uma contratação no Mercur nem é enviada a prestadores automaticamente. Warmbly mantém a responsabilidade pela operação comercial própria da CONFENGE. Web e Mercur mantêm suas respectivas persistências atuais.

## Evidência e critério para ampliar

- D0. Conferir no SHA servido o caminho do cliente (incluindo catálogo vazio e alternativa por WhatsApp) e o do profissional (cadastro, estado pendente e publicação de perfil real revisado). Recibo e idempotência devem ser provados em ambiente isolado. Não registrar demanda, conta, perfil ou pagamento fictícios em produção.
- D14. Contar submissões de perfil, publicados e pendentes, além de demandas persistidas pelo CTA e oportunidades qualificadas atribuídas a ele. Segmentar pelo tipo do pedido e pela UF ou modalidade quando informada. Tratar origem ou local ausentes como desconhecidos e manter denominadores explícitos.
- D28. Acompanhar oportunidades qualificadas com primeira proposta e tempo até essa proposta. Separar o funil assistido, acompanhado na operação comercial, de `pedido → proposta → aceite` no Mercur. Não deduzir proposta, contratação ou liquidez a partir de cadastros, clique no botão de envio ou recibo. Se um recorte mostrar demandas repetidas com oferta insuficiente, priorizar a ativação naquela especialidade e região. Sem evidência repetida de encaixe, não escalar distribuição automática.

A cada repetição o perfil aprovado se torna um ponto de aquisição que não depende da busca. Os pedidos registram onde há procura real e tornam a próxima priorização menos especulativa. Reverter a versão pública e, se necessário, a imagem da aplicação conforme o [runbook](operations.md#8-pausa-e-rollback). Não há migração nesta mudança. Perfis, registros de lead e pedidos existentes são preservados.
