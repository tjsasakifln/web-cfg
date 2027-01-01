# Contratação direta com preço e prazo publicados

Decisão do fundador, 30/12/2026. Estado: **EXECUTE_NOW**. Frente: receita (Inbound Core).

## O que muda para quem visita

- **Trabalho do visitante:** contratar um serviço técnico pequeno em poucos minutos, enviando os documentos da lista e pagando pelo site.
- **Antes:** só a avaliação de imóvel e os projetos residenciais eram contratados online. Os demais serviços pediam proposta, mesmo com preço publicado.
- **Agora:** 20 serviços em `/contratar/`, com escopo dentro e fora, preço, prazo, lista curta de documentos, formulário curto, envio de arquivos e pagamento no Mercado Pago. Os dois serviços que já vendiam online aparecem na mesma lista.
- **Conferência prévia:** quesitos, parecer, reforma com parede ou estrutura, notificação com menos de cinco dias úteis, contratação por órgão público, visita fora da região e relatórios que dependem de análise anterior. O cliente vê o preço, envia o pedido sem pagar e recebe resposta em até um dia útil.
- **Páginas de serviço:** cada uma ganha, logo depois da abertura, uma faixa com nome, preço, prazo e botão. O contato para proposta continua.

## Hipótese e medição

Mais visitas de serviço chegam a um pedido registrado quando o preço e o botão estão na página. Medir por oferta: pedidos registrados, solicitações respondidas em um dia útil e pagamentos confirmados, em `service-ops.cjs orders`. Tempo até evidência: 28 dias depois da publicação. Alavancas: receita e automação. Cem repetições melhoram o sistema, porque cada pedido usa o mesmo catálogo, o mesmo aviso e o mesmo registro.

## Fonte única

`data/commercial/button-offers.v1.json` tem escopo, preço, prazo, documentos e condições. O servidor cobra desse arquivo, e `scripts/site/button_offers.py` gera as páginas e as faixas dele. Um teste compara as condições mostradas com as condições gravadas no pedido.

`MARGIN_VALIDATED` continua falso. Preço publicado e cobrança pelo site foram autorizados; a margem será medida nos primeiros pedidos.

## Regras de cobrança

- Até R$ 4.900, o valor inteiro na contratação. A partir de R$ 4.900, metade na contratação e metade na entrega. O pacote de R$ 8.000 mantém o pagamento único já publicado.
- O saldo é um segundo pedido do mesmo cliente, criado pelo link assinado que chega no aviso de compra.
- Deslocamento só é somado quando o cliente informou outra cidade e aceitou o pedido por esse caminho.

## Avisos

- Todo pedido novo avisa a CONFENGE por e-mail no momento do registro, pago ou não. Solicitação sem resposta gera lembrete em três horas.
- O cliente recebe e-mail na solicitação, na resposta, no pagamento e na cobrança do saldo. Pedido não pago não gera e-mail ao cliente, para ninguém usar o site para escrever a um endereço alheio.
- Nome iniciado por "TESTE" marca o assunto com `[TESTE]`.

## Arquivos do cliente

Até 10 arquivos de 20 MB, em partes de 256 KB, na área privada do servidor. A equipe abre por link assinado, sempre como anexo. Pedido não pago, recusado ou devolvido tem os arquivos apagados em cerca de 30 dias. `/privacidade/` descreve isso.

## Indexação

Decisão do fundador de 31/12/2026: `/contratar/` e as 20 páginas de oferta são indexáveis e entram no `sitemap.xml`. As páginas de serviço mantêm URL, título e canônica. `/contratar/decisao/`, resposta interna aberta por link assinado, continua `noindex,nofollow`.

Medição: comparar, em 30 dias, as consultas das páginas de serviço e das páginas de oferta. Se uma oferta tomar cliques da página de serviço sem gerar pedido, ajustar o título da oferta.

Reversão: voltar o valor padrão de `robots` em `_document` (`scripts/site/button_offers.py`), rodar `--write` e tirar as URLs do mapa do site.

## Reversão

Reverter o commit. Pedidos já registrados continuam consultáveis, porque cada um guarda condições, preço e escopo próprios. Para parar só a venda, o interruptor de compras do Mercado Pago já existente mostra o contato no lugar do pagamento.

## Atraso e correção de erro (01/01/2027)

Decisão EXECUTE_NOW do fundador em 01/01/2027, para os 20 serviços de
`/contratar/`: devolução de 10% do preço do serviço quando a entrega atrasa por
causa da CONFENGE e correção de erro sem custo, sem limite de rodadas. Fonte
única: `commitments` em `data/commercial/button-offers.v1.json`. O laudo de
avaliação de imóvel e os projetos residenciais por m² não entram. Custo só
existe quando há atraso ou erro; a margem por serviço não foi medida. Para
reverter, retirar o bloco e publicar nova versão do catálogo: os pedidos já
feitos mantêm a condição aceita.
