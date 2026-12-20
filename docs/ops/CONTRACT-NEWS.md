# Notícias de contratos públicos

Decisão de produto: ADR-NEWS-001. A superfície pública é
`https://confenge.com.br/noticias/contratos-publicos/`.

## Execução

O workflow `Contract news publication` é solicitado doze vezes por dia: às
02:55, 06:55, 10:55, 14:55, 18:55 e 22:55 e às 00:40, 04:40, 08:40, 12:40, 16:40
e 20:40 no horário de São Paulo. O agendamento do GitHub não é garantido: entre
26/11 e 03/12/2026 ele entregou duas ou três das seis rodadas diárias, com horas
de atraso, e em 02/12 a única rodada do dia falhou. As doze solicitações mantêm
várias rodadas reais por dia. O gasto não muda: tentativas, chamadas e
publicações continuam limitadas pelo ledger, e uma rodada sem novidade não faz
chamada paga. A rotina também é solicitada depois que `netcup-release` termina
com sucesso e pode ser disparada manualmente em `main`.

O job usa o ambiente protegido `netcup-production`. Uma branch de trabalho não
está autorizada a utilizar esse ambiente. A verificação inicial confere que o
commit esperado de `main` está realmente no link `current` da Netcup. Se ainda
não estiver, registra `waiting_for_release`, sem apresentar isso como publicação.

O código executado no servidor vem do pacote imutável da release vigente.
`data/editorial/contract-news-source.json` fixa o commit aprovado do `extra-cli`.
O runner obtém esse checkout público e empacota somente seu fechamento Python.
O servidor verifica digest, manifesto, commit e todos os arquivos antes de
executá-los em diretório privado temporário. A projeção Radar existente é lida
sem alteração. A confirmação na API PNCP pertence a esse produtor.

Nenhum coletor, timer de ingestão, serviço de banco, permissão PostgreSQL ou
checkout operacional de `extra-cli` é modificado pelo workflow editorial.

## Configuração privada

Usa os mesmos segredos de SSH da publicação Netcup, com `known_hosts` fixado.
A chave da Anthropic é obtida de `ANTHROPIC_API_KEY` no ambiente protegido
`netcup-production` do GitHub ou no arquivo privado
`/etc/confenge-web/runtime.env`, quando legível pelo usuário de publicação. A
chave não é argumento de processo, não entra no repositório e não aparece em
saídas ou snapshots. Quando transmitida por SSH, usa arquivo temporário privado,
removido ao término. Para cadastrar ou trocar (o valor é pedido sem eco):

```sh
gh secret set ANTHROPIC_API_KEY --env netcup-production --repo tjsasakifln/web-cfg
```

Sem chave disponível, a rotina termina com `missing_anthropic_api_key`; isso não
é uma publicação concluída. Não há texto fictício como substituição.

As configurações opcionais no arquivo privado são `CONFENGE_NEWS_MODEL`, que
substitui o modelo das quatro etapas (padrão em `agent_profiles.py`), e
`CONFENGE_NEWS_NODE`, padrão `node`. O modelo precisa aceitar saída estruturada
na Messages API.

Saldo esgotado ou chave recusada aparecem em `rejections` como
`anthropic_credit_exhausted` ou `anthropic_http_401/402/403`. Nesses casos a
rodada termina na primeira falha, sem gastar a tentativa do contrato nem a cota
do dia: reposto o saldo, a rodada seguinte retoma os mesmos contratos.

## Estado durável e limites

| Item | Caminho ou limite |
| --- | --- |
| Estado editorial privado | `/var/lib/confenge-web/contract-news/private/` |
| Projeção para o servidor | `/var/lib/confenge-web/contract-news/public/` |
| Fonte existente | `/var/lib/confenge-market-radar/current.json` |
| Confirmações PNCP por execução | até 20, incluindo até 5 rechecagens |
| Novidades | publicadas no PNCP nos últimos 7 dias e pertinentes à engenharia |
| Geração por execução | até 2 tentativas |
| Geração por dia em São Paulo | até 6 tentativas e 6 publicações |
| Chamadas de inferência por dia | até 12, reservadas antes do pedido pago |
| Repetição automática do mesmo conteúdo | uma tentativa por impressão digital material |
| Geração e revisão | duas chamadas separadas; sem ferramentas do modelo |
| Publicação | validação do HTML real, snapshot imutável e ponteiro atômico |

O diretório pai e a projeção pública precisam ser atravessáveis pelo usuário do
runtime. A pasta privada permanece `0700`; ledger e credenciais permanecem
`0600`. Somente a projeção pública é lida pelo handler. A quantidade de chamadas
é limitada; o custo monetário depende do modelo e dos tokens efetivamente usados.

Uma falha do produtor sem causa duradoura (`export_dependency_failed`,
`export_already_running`, `worker_invalid_response`) é repetida uma vez na mesma
rodada, depois de 60 segundos; o resultado traz `producer_retried`. Essa
repetição pode consultar o PNCP uma segunda vez, dentro do mesmo limite por
tentativa. Causas duradouras, como `stale_or_invalid_radar_clock`, não são
repetidas.

A coleta de contratos roda em horário próprio e seu atraso não impede a geração.
A base coletada serve só para propor candidatos e é aceita com até sete dias;
cada contrato é confirmado no PNCP na própria rodada. `stale_or_invalid_radar_clock`
passa a indicar coleta parada há mais de uma semana.

Falhas da fonte ou da Anthropic conservam as notícias já publicadas. Mudanças
materiais aceitas conservam URL e data original, atualizando a data de
modificação. O acervo não expira quando uma notícia deixa de ser recente.

## Contingência no host

`confenge-news-reserve.timer` (21h40 de São Paulo) libera uma notícia da reserva
sem produtor, sem chave da API e sem GitHub. As unidades ficam em
`deploy/netcup/news/` e não fazem parte do pacote de release: precisam ser
instaladas uma vez, como root, a partir de um checkout revisado. Em 03/12/2026
elas ainda não estavam instaladas no host.

```sh
for unit in confenge-news-reserve.service confenge-news-reserve.timer; do
  sudo install -o root -g root -m 0644 "deploy/netcup/news/$unit" "/etc/systemd/system/$unit"
done
sudo systemctl daemon-reload
sudo systemctl enable --now confenge-news-reserve.timer
```

Código de saída 75 na unidade significa dia encerrado sem notícia inédita, com
a reserva vazia. Para desligar: `sudo systemctl disable --now confenge-news-reserve.timer`.

## Espaço em disco do host

A rotina depende do coletor do `extra-cli`, que para de gravar abaixo de 50 GiB
livres; o radar envelhece e a publicação para (23 a 25/11/2026). O `host_storage`
de cada resultado informa a folga. A retenção dos pacotes do site está em
`deploy/netcup/README.md` (seção de retenção): ela limita os pacotes por
quantidade e por espaço livre. Imagens Docker sem uso, dados do `extra-cli` e
PostgreSQL não pertencem a este repositório e não são removidos por ela.

## Verificação e operação

O resumo da execução informa tentativas, chamadas, publicações e rejeições por
código. `published` só conta aceitações; `verified_articles` corresponde à
validação da projeção. O passo seguinte consulta o domínio público, verifica o
índice, sitemap do acervo, sitemap de notícias recentes, RSS e uma notícia real.
Arquivo vazio recebe `noindex` e contagem zero. Uma execução vazia não comprova
geração real pela Anthropic.

`producer_summary` permite diagnosticar uma rodada vazia sem abrir registros
privados: `official_requests` conta detalhes consultados no PNCP,
`verified_records` conta fatos confirmados, incluindo rechecagens, e
`excluded_count` soma as exclusões do produtor. Esses totais não equivalem a
novidades elegíveis nem a publicações. `source_as_of`, quando válido, informa o
corte original da projeção. Somente inteiros limitados e esse horário em UTC são
expostos; nomes, objetos, documentos, URLs e mensagens de erro do produtor não
são copiados para o resumo. Metadados ausentes ou inválidos são omitidos, sem
alterar os gates editoriais.

```sh
python3 -m scripts.contract_news check --input /var/lib/confenge-web/contract-news/public/current.json
python3 deploy/contract-news/verify_public.py --base https://confenge.com.br
```

Durante a implantação, o controlador preserva os hashes físicos dos quatro
documentos incluídos no pacote e acrescenta uma prova do conteúdo dinâmico,
vinculada ao commit, ao código de renderização e ao snapshot. O índice, os dois
sitemaps, o RSS e seus endereços alternativos são consultados no domínio público.
Os demais documentos do site continuam sujeitos à comparação integral com o
artefato aprovado. O conteúdo recente do sitemap é conferido contra os fatos do
snapshot e a janela de 48 horas, com tolerância temporal limitada ao cache.

O estado `bootstrap` só admite a resposta inicial `503` com `noindex` quando
não há ponteiro nem arquivos de publicação anteriores. Ponteiro inválido,
arquivo corrompido ou resíduos sem ponteiro impedem a aceitação. Um acervo já
inicializado exige respostas `200` com os mesmos bytes, cabeçalhos e identidade
de snapshot atestados. A propagação de cache tem prazo limitado e não transforma
uma divergência persistente em aprovação. O relatório distingue
`infrastructure_published` de `archive_initialized`; nenhum deles, isoladamente,
comprova que uma notícia real foi gerada.

As respostas com corpo preservam `Cache-Control: no-transform`, inclusive os
erros `404`, `405` e `503`, que também mantêm `no-store`. Isso impede que a
[ofuscação de e-mail da Cloudflare](https://developers.cloudflare.com/waf/tools/scrape-shield/email-address-obfuscation/)
reescreva o rodapé e altere os bytes atestados. O verificador continua exigindo
o hash integral da resposta, sem desfazer transformações da borda ou aceitar
um `503` apenas pelo status. A ausência de `no-transform` reprova a prova de
`bootstrap` antes da conferência pública.

O workflow `Contract news readiness`, disparado em `main`, faz inspeção de
presença e acesso sem expor valores de credenciais. Seus resultados devem ser
consultados antes de solicitar mudanças de configuração.

A rotina editorial consulta o estado da implantação antes de empacotar o
produtor ou acessar credenciais. A execução mais recente de `netcup-release`
para o mesmo repositório, `main` e commit precisa ter concluído com sucesso,
incluindo o job `Authorized atomic promote` da tentativa atual. Qualquer
execução correspondente ainda em andamento impede o início da rodada. Uma
execução que apenas empacotou ou preparou a versão não atende essa condição.
O resumo registra a espera, sem indicar que houve publicação.

Para suspender novas publicações, definir a variável GitHub
`CONFENGE_NEWS_ENABLED=0`, a mesma opção no arquivo privado, ou criar
`private/STOP`. O acervo continua disponível. Não remover o ledger para repetir
uma tentativa: ele conserva os limites de gasto, identidade e histórico.

A correção editorial usa o canal existente em `/triagem-tecnica/#corrigir-o-site`.
Uma indisponibilidade de fonte avança o cursor de rechecagem e mantém o relato
histórico com sua data de consulta. Não equivale a afirmar que os dados continuam
inalterados. O cancelamento de publicação exige ação editorial deliberada.

Rollback do código usa o procedimento Netcup existente. Os arquivos editoriais
duráveis ficam fora das releases. A versão de contrato do acervo deve continuar
compatível com a release de destino; o handler rejeita uma projeção incompatível.

## Aceitação e acompanhamento

Antes da integração, executar `npm run test:contract-news`, os testes do pacote
Netcup e os gates completos da PR. A versão de produção requer as mesmas
validações e a qualificação Netcup já existente. Nenhum gate é desabilitado para
publicar esta seção.

Confirmar em produção: commit servido, execução real com fonte atual, ao menos
uma notícia aceita, URL 200, conteúdo e JSON-LD correspondentes, fonte PNCP
acessível, sitemap e RSS atualizados, índice sem duplicação e repetição sem nova
cobrança para fatos inalterados.

O resultado comercial é acompanhado por origem de tráfego, leitura, passagem
para serviço e contato pelo WhatsApp. Os eventos não devem tratar clique como
lead, proposta, contrato ou recebimento. A análise posterior cruza conversões e
resultado econômico no sistema proprietário. Volume de notícias e impressões
isoladas não são critérios de sucesso comercial.
