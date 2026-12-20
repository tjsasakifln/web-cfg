# Notícias de contratos públicos

Decisão: EXECUTE_NOW, autorizada pelo fundador em 19/11/2026 e ampliada em
20/11/2026 para apuração documental, análise técnica e agentes salvos na OpenAI.
Frente: INBOUND ENGINE. Alavancas: distribuição, dados, confiança e automação.
Evidência inicial: notícia real acessível e rotina repetida sem duplicação.
Avaliação comercial: 30 dias de aquisição, transição para serviços e pedidos
atribuíveis; publicação, proposta, contratação e recebimento são estados distintos.

## Objetivo e responsabilidades

A seção `/noticias/contratos-publicos/` informa contratações recentes relacionadas
a obras e engenharia e oferece continuidade para pesquisa e serviços da CONFENGE.
O valor ordena os contratos elegíveis depois da conferência dos fatos oficiais.
Não se publica uma cópia integral do acervo nem se cria uma página por palavra-chave.

`extra-cli` continua responsável por aquisição, identidade e procedência. Um
exportador de leitura seleciona registros recentes da base e confirma a semântica
na fonte oficial, preservando a distinção entre valor global e inicial. O site
consome o contrato `confenge.contract-news-facts/v1`; não recebe credenciais do
banco operacional nem implementa coletor PNCP.

O produtor também entrega contexto da contratação de origem e anexos vinculados
ao contrato, com identidade, fontes, hashes e estado da leitura documental.
Extrair um texto não comprova leitura completa: anexos indisponíveis ou parciais
precisam conservar esse estado. O texto extraído permanece privado; a projeção
pública conserva apenas referências e metadados necessários à conferência.

`web-cfg` responde pela seleção editorial, redação pela API da Anthropic, verificações,
publicação, navegação e atribuição. O pedido atual autoriza a rotina automática;
não se atribui revisão humana a cada texto. A conferência automática combina
limites determinísticos e revisão independente do texto contra os fatos.

## Revisão editorial de 20/11/2026

O fundador rejeitou a reprodução burocrática do cadastro como notícia. A pauta
precisa acrescentar informação documental e uma leitura técnica específica,
com português correto, acentuação e apresentação natural dos nomes. O objetivo
é explicar a contratação e o que merece acompanhamento por quem trabalha com
engenharia e contratos públicos.

Quatro configurações versionadas são salvas na plataforma OpenAI: apuração,
análise técnica, redação e revisão editorial. O cliente consulta as configurações
remotas antes da primeira sessão e conserva IDs e hashes em registro privado.
Cada etapa usa uma sessão independente. Nenhum agente tem ferramenta de
publicação; a aplicação valida fontes, estrutura e veredicto antes de publicar.
O revisor recebe as fontes originais, além dos resultados anteriores, e só
aprova se exatidão factual, qualidade editorial, valor técnico, rastreabilidade
e prontidão forem verdadeiros. Não há aprovação automática por tamanho do texto
ou mera presença de seções.

A apuração exige achados além da linha cadastral. A análise liga premissas
documentadas a consequências para projeto, orçamento, execução, medição ou
acompanhamento. Deve ser identificada como interpretação, sem transformar
inferência em fato observado, vistoria, parecer profissional ou entrevista.
A redação pode reescrever o objeto e normalizar sua apresentação, preservando
os fatos originais e as fontes. A evidência de criação e uso dos agentes depende
da execução e da consulta dos IDs; implantar código não basta para comprová-la.

## Troca de provedor em 19/12/2026

Decisão do fundador, EXECUTE_NOW: a inferência passa da OpenAI para a Anthropic,
depois que a falta de saldo interrompeu as publicações a partir de 13/12/2026.
As quatro etapas, as instruções, os esquemas, as cotas e as travas editoriais não
mudam. Deixam de existir agentes salvos na plataforma, seus IDs e o registro
privado: cada etapa é uma requisição independente à Messages API, com prazo de
180 segundos. Esta seção prevalece sobre as menções a agentes salvos e sessões
acima e abaixo. Falha de conta (saldo ou chave) não consome a tentativa do
contrato nem a cota do dia. Reversão: reverter o commit e repor `OPENAI_API_KEY`.

## Publicação e recuperação

O código passa pelos controles normais de PR e pelo deploy Netcup. Os artigos
aprovados são uma projeção durável fora dos releases: snapshots imutáveis por
SHA-256 e um ponteiro `current.json` substituído atomicamente. O leitor valida
contrato, bytes e conteúdo antes de servir HTML completo. Datas históricas não
expiram. Dados antigos ou incompletos impedem novas publicações.

A meta é pelo menos uma nova notícia por dia civil de São Paulo, dentro das
condições de evidência. A rotina tenta até dois contratos por execução e seis por dia.
O teto de doze sessões de inferência por dia permite até três notícias aprovadas,
com quatro etapas por artigo. Rejeições e revisões consomem as mesmas cotas.
Cota de sessões, prazo de resposta, tamanho de saída e tentativas
impedem consumo indefinido. Um lock serializa as execuções. Repetir a mesma entrada
não duplica notícia nem chama novamente a API para conteúdo já aceito. Correção
material conserva URL e data original e atualiza a data de modificação.

`EDITORIAL_VERSION` permite corrigir uma notícia sem exigir mudança artificial
dos fatos. A chave de tentativa combina versão editorial e impressão digital
factual. A migração prioriza artigos antigos, preserva gastos e tentativas e
conserva `slug` e `published_at`. Uma revisão rejeitada deixa o artigo anterior
no ar. A ordem de revisão documental tem um cursor privado próprio, que avança
também após uma tentativa frustrada. A seleção documental reserva espaço para
novas notícias e alterna essas candidatas por janela de quatro horas. Leitores
aceitam o formato legado durante a migração. O prazo por sessão
é de até 120 segundos, com cancelamento do trabalho incompleto; subprocessos
e o job do Actions também limitam a duração da rotina completa.

A falha de aquisição, redação ou validação conserva o último snapshot aceito.
Parar a rotina impede novas publicações e preserva o acervo. A reversão do código
segue o controlador Netcup; a reversão de conteúdo restaura um ponteiro válido.
O estado privado de cotas e verificações não é exposto pelo servidor HTTP.

## Fatos e experiência pública

Valores não são pagamentos; vigência não é prazo de execução; município do órgão
não comprova localização da obra. O contrato registrado não é uma oportunidade
aberta de licitação. Títulos, descrições e texto obedecem às mesmas restrições.
Não se inventam benefícios, empregos, entrevistas, irregularidades ou vínculos
com a CONFENGE. A publicação identifica fonte oficial, datas e responsabilidade
editorial da organização e oferece canal para correções.

Uma URL representa um contrato. O índice tem paginação rastreável; cada artigo
tem canonical próprio, metadados específicos, `NewsArticle`, acesso à fonte e
chamada contextual. O sitemap do acervo conserva artigos históricos; o sitemap
de notícias inclui apenas as últimas 48 horas. Eventos de transição utilizam
identificadores opacos, sem nomes, documentos fiscais ou textos dos contratos.

O visitante chega a serviços existentes e à captura canônica. Warmbly permanece
responsável pela ação comercial, proposta, faturamento e recebimento. Esta
decisão aplica ADR-STRAT-002 e ADR-STRAT-004 sem alterar seus planos de autoridade.

## Critérios de aceite

Testar fonte tipada, datas, conteúdo não sustentado, injeção no objeto, falhas da
API, cotas em concorrência, repetição, correções, migração editorial, referência
a documentos, veredicto editorial, registro remoto dos agentes, integridade do
snapshot, HTML sem JavaScript, navegação móvel, metadados, sitemaps e contato.
Conferir a versão editorial no artigo servido após reprocessar. Liberar a rotina
somente após verificar seus insumos reais e uma publicação controlada. O relatório
de implantação deve distinguir código publicado, rotina habilitada e execução
real comprovada.

## Ajuste de 28/11/2026: diversidade de pauta e constância

Decisão: EXECUTE_NOW (pedido do fundador). Frente: INBOUND ENGINE. Alavancas:
distribuição e confiança. Evidência em 30 dias: distribuição de categorias, órgãos
e UFs publicados e dias civis sem notícia inédita. A seleção deixa de ordenar só por
valor: tema, órgão e UF menos publicados em 14 dias vêm primeiro, e uma contratação
nova precede a migração editorial até a meta diária ser cumprida. Sem mudança de
contrato, fonte ou categoria; ampliar além de contratos do PNCP exige nova família
em `data/organic/public-family-registry.json` e ADR próprio. Reversão: reverter o PR.

## Contingências de 30/11/2026: uma notícia inédita por dia

Decisão: EXECUTE_NOW (pedido do fundador em 30/11/2026: "garantir que vamos ter
sempre notícias diariamente publicadas"). Frente: INBOUND ENGINE. Alavancas:
distribuição, confiança e automação. Evidência: dias civis sem notícia inédita
nos 30 dias seguintes e uso de reparo, retentativa e reserva nos resultados.
Reversão: reverter o PR; no host, desligar `confenge-news-reserve.timer`.

Entre 20 e 30/11, metade das tentativas foi reprovada por validação ou revisão,
três reprovações esgotavam o teto diário de doze sessões, e qualquer falha da
fonte (PNCP, coletor, radar com mais de 48 horas) ou do agendador deixava o dia
sem notícia. Cada falha passa a ter uma contingência própria, dentro do mesmo
teto de doze sessões e sem afrouxar nenhuma verificação:

| Falha | Contingência |
| --- | --- |
| Rascunho reprovado pela validação determinística ou pela revisão | Uma nova redação a partir da mesma apuração e análise, com o código da violação, uma orientação fixa e os apontamentos da revisão. Custa duas sessões em vez de quatro; a segunda reprovação é final. Só ocorre se as duas sessões couberem no teto |
| Falha transitória da API (5xx, 429, tempo esgotado, saída vazia) | A mesma etapa é repetida uma vez, consumindo outra sessão do teto. Erros permanentes (4xx) não são repetidos |
| Fonte indisponível ou desatualizada, falha da API ou da redação o dia todo, falta de candidatas | Reserva: depois da primeira notícia inédita do dia, até três notícias aprovadas ficam guardadas em vez de publicadas. Se às 18h de São Paulo o dia não tiver notícia inédita, a mais antiga é publicada com a data e a hora da liberação |
| Falha do GitHub Actions, de credencial ou do produtor | `confenge-news-reserve.timer` no host, às 21h40, libera a reserva sem produtor, sem chave da API e sem GitHub. Uma execução que falha na fonte também tenta a reserva |
| Dia que termina sem notícia | O timer termina com código 75 (unidade falha à vista) e a execução das 22h55 falha o workflow com erro de cadência |

Complemento de 03/12/2026 (EXECUTE_NOW, mesma frente e alavancas; evidência em
14 dias: rodadas reais por dia e dias civis sem notícia inédita). Depois das
contingências acima, 02/12 ficou sem notícia: o GitHub entregou uma única
rodada agendada, ela terminou em `export_dependency_failed`, a reserva estava
vazia e o timer do host não estava instalado. Três ajustes: o workflow passa a
ser solicitado doze vezes por dia, sem alterar os tetos do ledger; uma falha do
produtor sem causa duradoura é repetida uma vez na mesma rodada; a instalação
do timer passa a constar em `docs/ops/CONTRACT-NEWS.md`. A oferta de
contratações com documentos suficientes continua a cargo do produtor no
`extra-cli`. Reversão: reverter o PR.

Complemento de 20/12/2026 (decisão do fundador, EXECUTE_NOW, mesma frente e
alavancas; evidência em 14 dias: rodadas perdidas por idade da base). A coleta
de contratos é assíncrona e não condiciona a geração de notícias. A base
coletada, que só propõe candidatos, é aceita com até sete dias, em vez de 26
horas. A confirmação de cada contrato no PNCP, na própria rodada, continua
obrigatória e com o prazo de 26 horas. Reversão: reverter o PR.

A reserva não publica dado velho. Cada notícia guardada foi aprovada contra
fatos verificados há menos de 26 horas, pelas mesmas quatro etapas e pelo
mesmo gate de renderização. Ela expira cinco dias após a aprovação, sai
quando a contratação deixa a janela editorial de 14 dias e é descartada se
os fatos mudarem ou a versão editorial mudar. O produtor recebe os IDs
guardados como conhecidos, para não oferecê-los de novo como inéditos. A
liberação respeita `private/STOP`, `CONFENGE_NEWS_ENABLED=0` e a identidade
do release atual. O texto liberado preserva as datas da fonte e da
contratação; só `published_at` e `modified_at` registram a liberação.

Fica fora desta decisão a causa das falhas de aquisição (PNCP fora do ar,
coletor e radar), que pertence ao `extra-cli`. A reserva absorve até três
dias dessas falhas; uma interrupção mais longa continua visível e exige a
correção na origem.

## Migração pontual da notícia de Conquista em 13/12/2026

O contrato 329/2026 do CIMINAS tem como endereço público a iluminação do
Cemitério Madre Paulina. O slug longo da primeira publicação continua no
snapshot e redireciona com 301 e com os parâmetros da consulta. A canônica, o
índice, os sitemaps e o link do RSS usam o novo caminho. O identificador do
item no RSS e o identificador de atribuição continuam estáveis. Essa projeção
exata aplica-se à notícia da contratação indicada. A reversão acompanha o
revert do PR que introduz a projeção.
