# Gerador de Estudo Técnico Preliminar

Decisão de 26/11/2026: EXECUTE_NOW para implementação e PR, sem merge ou publicação nesta etapa. Frente INBOUND ENGINE. Alavancas de distribuição, confiança e automação. Receita e margem em VALIDATE.

Trabalho do visitante: levantar as informações de uma contratação pública, verificar lacunas e obter uma minuta em Word e PDF para a equipe de planejamento revisar. A hipótese de aquisição é que uma página útil para “gerador de ETP”, “modelo de ETP Lei 14.133” e “como fazer um Estudo Técnico Preliminar” converte parte da demanda em entrevistas e gerações válidas. Não criar versões de página por município, tipo de compra ou variação de palavra-chave.

A rota canônica reaproveita a família `ferramentas` e a carteira do ADR-TOOLS-001. O catálogo, sitemap, página da Lei 14.133, guia HTML e arquivos próprios residem no mesmo domínio. O sitemap contém somente a página pública. A API e os resultados exigem conta verificada e mesmo domínio, não permitem cache e não entram em busca. A origem comercial dos movimentos permanece `CONFENGE_WEB`. Não levar respostas, anexos, nomes de arquivos, identificadores ou conteúdo da minuta para analytics.

## Modelo e escopo

A sequência de identificação, diagnóstico, prospecção e solução é uma adaptação da estrutura do modelo de referência fornecido para o trabalho. Não reproduz dados do caso, brasão, nomes, profissão, matrícula, logotipo nem o sistema de processo eletrônico. Referência opcional de processo e campos de equipe em branco na minuta.

- [Lei nº 14.133/2021, art. 18](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm#art18): 13 elementos. I, IV, VI, VIII e XIII não podem ser omitidos. Os demais exigem conteúdo ou omissão motivada. Valores e quantidades mantêm memória e referência informada.
- [IN SEGES nº 58/2022](https://www.gov.br/compras/pt-br/acesso-a-informacao/legislacao/instrucoes-normativas/instrucao-normativa-seges-no-58-de-8-de-agosto-de-2022): orientações de acordo com a esfera e a transferência voluntária, sem aplicar a norma federal indistintamente.
- [IN SGD/ME nº 94/2022, art. 11](https://www.gov.br/governodigital/pt-br/contratacoes-de-tic/legislacao/instrucao-normativa-sgd-me-no-94-de-23-de-dezembro-de-2022): recorte de TIC quando informado SISP. A minuta não substitui instrução, registro ou assinatura no rito do órgão.

Os arquivos são abertos localmente. O servidor recebe apenas respostas e trechos que o visitante escolheu para análise. Sigilo orçamentário desativa anexos e exclui o item VI da redação externa. O orçamento e sua memória permanecem sob custódia do órgão. O documento geral registra apenas a motivação pública e a referência.

## Processamento e cobrança

As funções de entrevista e redação são agentes distintos, com instruções versionadas, sem busca, ferramentas externas ou capacidade de alterar o processo oficial. Usam a Messages API da Anthropic com saída estruturada e a mesma chave das notícias. A promoção do release copia o segredo `ANTHROPIC_API_KEY` do ambiente `netcup-production` para `/var/lib/confenge-web/etp/anthropic-key` (modo 0600), e o runtime lê o arquivo a cada pedido, sem reinício quando a chave muda. As respostas e os PDFs/DOCX finais são minutas, não pareceres ou certificações. O fornecedor pode reter as requisições, conforme a [documentação de retenção da Anthropic](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention).

Decisão do fundador de 29/12/2026, EXECUTE_NOW: a inferência passa da OpenAI para a Anthropic, porque a falta de saldo na OpenAI deixou a ferramenta inutilizável. Instruções, cotas, conferência da minuta e cobrança não mudam. Reversão: reverter o commit; `OPENAI_API_KEY` continua no `runtime.env` da Netcup e volta a funcionar se houver saldo.

O servidor exige uma entrevista recente no mesmo contexto e valida a cobertura antes da cotação de um crédito. Só emite o débito após formar e cifrar os dois arquivos. A transação da carteira publica a disponibilidade e debita em conjunto. O mesmo pedido e os downloads repetidos não consomem novo crédito. Se o saldo ou a origem mudarem entre a confirmação e o débito, os arquivos ficam indisponíveis até novo aceite da origem atual, sem repetir a chamada de redação. A janela de download é de 24 horas. Registros vencidos são apagados pelo timer horário `confenge-tools-etp-purge` (`ops.cjs etp-purge`) e no momento em que uma leitura os encontra vencidos. O acesso já é recusado no vencimento, mesmo antes da remoção física. Uma política de TTL do Firestore pode complementar, mas exige projeto com faturamento ativo. O texto submetido não é salvo no Firestore. O resultado cifrado usa a chave operacional da carteira com domínio criptográfico distinto e não deve ser migrado para armazenamento público.

Créditos de carteira e cortesias seguem a política existente. Ciclos Pro são elegíveis somente quando sua política econômica vinculada inclui `gerador-etp:bundle`. Ciclos antigos mantêm os direitos e o custo da política original, sem ativação retroativa desse produto. Se o operador testar a inclusão no Pro, o relatório econômico deve cobrir as seis emissões possíveis da competência e o custo das entrevistas, tentativas malsucedidas, armazenamento, tráfego e suporte atribuível. ETP não é elegível ao crédito experimental.

## Recuperação, tentativas e conferência

- A conta guarda as cinco emissões mais recentes (`etp-recent`). O usuário recupera arquivos prontos ou preparados em outra aba, navegador ou dispositivo, sem depender do identificador da aba.
- Uma minuta preparada e ainda não debitada é confirmada por `etp-requote` e `etp-confirm`, a partir do resumo guardado, sem o formulário original e sem nova chamada de redação.
- A janela de download de 24 horas começa no débito, na mesma transação que libera os arquivos. A minuta não paga expira 24 horas depois de preparada.
- Um processo interrompido (por exemplo, numa publicação) deixa a tentativa como `ETP_INTERRUPTED` depois do lease de 150 s. A retomada não consome uma das duas tentativas. A redação recomeça com uma nova chamada, sem consumir outra redação da cota diária, dentro do teto mensal.
- Uma minuta barrada pela conferência ou sem resposta do provedor é redigida mais uma vez no mesmo lease, se a primeira chamada levou até 60 s. As duas chamadas contam no limite de duas tentativas por emissão, então o custo máximo por emissão não muda.
- Na entrevista, uma pergunta inválida é descartada sem perder as demais. Uma resposta inteira inválida é pedida de novo uma vez, se houver tempo no limite de 25 s da requisição.
- Falha nossa devolve a cota diária (6 revisões e 4 redações), até o mesmo número de vezes por dia e por conta. O teto mensal de gasto continua valendo para todas as chamadas.
- Uma recusa HTTP do provedor não é cobrada e libera a reserva. Sem resposta alguma, a reserva conservadora permanece.
- Queda de rede ou reinício do servidor não encerra o acompanhamento na página: a consulta continua até o prazo de acompanhamento, maior que o lease de redação. O pedido só é dado como perdido depois de 30 s sem registro no servidor.
- A confirmação precisa valer por mais tempo que o lease de redação. Do contrário, a resposta pede nova cotação antes de qualquer chamada ao provedor.
- No plano Pro com política fixada, o limite diário de emissões é conferido já na cotação.
- A conferência da minuta compara normas por espécie, número e ano. Números, datas e valores são comparados com o conjunto das respostas confirmadas, e não só com o inciso. Recusa quantidades grandes por extenso, empresas, normas citadas só pelo nome, aprovações, endereços e numerais não ASCII ausentes das respostas. Trechos de anexos nunca autorizam um fato sozinhos.
- O orçamento sigiloso recusa, fora do inciso VI, valores no formato brasileiro, magnitudes como "450 mil" e expressões de valor seguidas de número.

## Custo e medição

Modelo fixo `claude-sonnet-5-5`, o mesmo das notícias, com esforço `low`. Cada entrevista pede somente os trechos necessários para sugerir perguntas, roda sem raciocínio estendido e tem até 1.800 tokens de saída. Redação usa uma chamada com até 12.000 tokens de saída incluindo raciocínio. O servidor reserva o custo conservador antes de cada chamada, usando bytes UTF-8 como limite conservador dos tokens de entrada e a tarifa pública de US$ 2,00 entrada/US$ 10,00 saída por milhão de tokens. Confira a tarifa na [página de preços](https://platform.claude.com/docs/en/about-claude/pricing) ao homologar.

No limite de 84 KiB de corpo da chamada, a reserva de uma redação é de aproximadamente US$ 0,29. Referência ilustrativa de 11 mil tokens de entrada e 4 mil de saída: cerca de US$ 0,062, antes de eventuais entrevistas, tentativas e demais custos, sem representar uso medido. O teto mensal é persistente e a fatia de entrevistas é limitada a 25%. Cada reserva é conciliada uma única vez pelo uso que o provedor informar, inclusive em respostas rejeitadas. Sem informe de uso, a reserva conservadora permanece. Há cotas diárias por conta e no máximo uma redação simultânea por conta. O fluxo não busca novos clientes, gerencia leads ou emite nota fiscal.

Acompanhar Search Console por URL e entrevista/geração agregadas. `node runtime/tools-commerce/ops.cjs etp-cost-usage AAAA-MM` mostra custo reservado, custo informado pelo provedor e volume por mês. Contagens do relatório não são o número de documentos efetivamente emitidos. Compare separadamente usos confirmados no ledger por `toolId: gerador-etp`, impressões e cliques orgânicos, taxa de conclusão, recuperação e pedidos de ajuda. Primeira leitura depois de 30 dias ou 100 emissões, o que vier primeiro. Reportar custo observado por emissão e margem em reais, com câmbio, tributos e taxas do checkout aplicáveis.

## Homologar e publicar quando autorizado

1. Conferir que o segredo `ANTHROPIC_API_KEY` existe no ambiente `netcup-production` do GitHub. A promoção o entrega ao servidor. Conferir disponibilidade do modelo, saldo e limites de API, que são compartilhados com as notícias.
2. Instalar e habilitar `deploy/netcup/tools-commerce/confenge-tools-etp-purge.{service,timer}` e confirmar uma execução sem erro. Opcionalmente, em projeto com faturamento ativo, habilitar também TTL no grupo `etpJobs`, campo `deleteAfter`. Manter as regras Admin-only existentes. Não abrir leitura de dados ao navegador.
3. Configurar `CONFENGE_ETP_ENABLED=1`, `CONFENGE_ETP_MONTHLY_BUDGET_USD_CENTS` (inteiro de 10 a 20000) e, no ambiente live, `CONFENGE_ETP_RETENTION_READY=1` após verificar o expurgo. Sem essas condições a ferramenta pública não afirma que o processamento está disponível.
4. Em um ambiente de homologação, verificar login real e amostras sintéticas de bens, obras, serviços e TIC. Conferir a prosa e os arquivos lado a lado, a falha sem débito, o replay sem recobrança, o consumo observado, a leitura em celular e a disponibilidade na origem. Não utilizar documentos institucionais reais para esse teste.
5. O merge dispara o fluxo normal de publicação Netcup. Depois da autorização, verifique o SHA publicado em `/.well-known/build-info.json`, a rota do gerador, o sitemap e o início da entrevista. Desligar `CONFENGE_ETP_ENABLED` suspende novas entrevistas e emissões, preservando a leitura antes do vencimento para quem já recebeu os documentos. Para rollback de código, seguir o runbook da Netcup e considerar a janela de recuperação antes de retirar o endpoint.

Verificação automatizada: `npm run test:tools-commerce`, verificador da vitrine, verificação do sitemap e CI normal do site. Testes locais usam respostas sintéticas, sem gastar créditos ou chamar o provedor real.
