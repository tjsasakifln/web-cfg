# Fechamento dos avisos da auditoria SEO em 13/12/2026

Decisão **EXECUTE_NOW** na frente Inbound Engine, com alavancas de distribuição e confiança. O visitante deve reconhecer na busca o artigo, a metodologia, o serviço ou a inscrição e chegar à mesma entrega por links já divulgados. O fundador pediu em 13/12 «Corrige o título da página da Lei 14.133 e os avisos das 5 URLs» e autorizou o fluxo normal de publicação e o novo rastreamento após a entrada em produção.

O Ubersuggest registrou 86/100 após a PR #1012 em 430 URLs. Foram 380 páginas bem-sucedidas, 50 exclusões intencionais já previstas em robots e sete avisos. O teste de formato inclui a correspondência entre as palavras do caminho e as do título. [Critério do Ubersuggest](https://help.ubersuggest.com/hc/en-us/articles/18632365885851-SEO-Issues-Poorly-Formatted-URLs)

## Evidência para a decisão por endereço

O Search Console usou pesquisa Web, propriedade de domínio e dados finais. Os números por página são cliques / impressões. Sem linha indica ausência no corte consultado. A consulta com filtro exato por página devolveu “confenge” para Profissionais e Projetos prontos. A cobertura de consultas é menor que a de páginas.

| Página | 17/10 a 13/11 | 14/11 a 11/12 | Decisão |
| --- | --- | --- | --- |
| Item novo na Lei 14.133 | 2 / 6 | 0 / 4 | Reduzir somente o título de busca de 72 para 53 caracteres |
| Metodologia de inteligência | Sem linha | Sem linha | Nomear a metodologia no título e manter o endereço institucional |
| Profissionais | Sem linha | 10 / 73 | Manter o endereço e a expressão arquiteto e engenheiro freelancer |
| Projetos prontos | Sem linha | 0 / 4 | Manter a entrada da oferta e identificar no título a contratação de projeto de casa online |
| Inscrição em sequências técnicas | Sem linha | Sem linha | Usar o nome em português no caminho. Migrar somente a página de inscrição |
| Notícia de Conquista | Sem linha | 0 / 1 | Corrigir o caminho genérico de praças para o assunto apurado, a iluminação do Cemitério Madre Paulina |

No coletor próprio, as duas janelas tiveram eventos gravados em todos os 28 dias. Em 14/11 a 11/12, houve 113 eventos `page_view` em Profissionais, 147 em Projetos prontos e 29 na notícia. Na janela anterior só Projetos prontos teve registros entre essas três páginas, com 58 eventos `page_view`. A inscrição não teve eventos observados nas duas janelas. No GA4, o corte por página de entrada contabilizou uma sessão para Profissionais, duas para Projetos prontos e quatro para a notícia na janela recente. No corte anterior, retornou sete sessões para Projetos prontos. O relatório diário do fluxo web GA4 teve linhas em 22 das 28 datas recentes.

No armazenamento de recibos do site, a janela recente trouxe um pedido real com entrada em Profissionais e três em Projetos prontos, além de 57 provas sintéticas excluídas da contagem de pedidos reais nessa última rota. Esses recibos sustentam a preservação das entradas comerciais. A situação no Warmbly não foi consultada para esse recorte de metadados e rotas.

## Complemento solicitado para Projetos prontos

Na revisão do PR #1013, o fundador solicitou o aviso por e-mail para a qualificação dos pedidos e a contratação online até 1.000 m². A caixa operacional recebeu todos os três avisos anteriores. Dois estavam no spam e foram movidos para a caixa de entrada. O novo aviso tem assunto próprio e direciona ao painel autenticado com o protocolo. Os dados de contato e a mensagem ficam disponíveis na aba Projetos prontos.

A produção já tinha checkout ativo com o teto de 250 m². A oferta revisada permite de 50 a 1.000 m² no mesmo enquadramento de residência unifamiliar nova até dois pavimentos e nas tarifas e prazos vigentes. Orçamentos novos são vinculados à revisão atual das condições. Pedidos já gravados continuam com os valores e as condições que o comprador aceitou. A prova de publicação é a disponibilidade e o orçamento no limite. Os ensaios de checkout usam um provedor controlado.

## Alterações e verificação

- A autorização do título de busca da Lei 14.133 cobre a substituição exata registrada em `data/editorial/search-title-amendment.v1.json`. O renderer verifica o hash material vigente, o original aprovado e a decisão editorial válida. A aprovação original, a prévia revisada, a manchete, o texto, as fontes, os dispositivos, os dados estruturados e a canônica continuam sendo os da versão editorial.
- O caminho canônico da inscrição é `/sequencias-tecnicas/`. O antigo `/nurture/` e o alias com `index.html` redirecionam diretamente com a consulta. O formulário usa a mesma inscrição com confirmação e guarda a origem da nova landing. O descadastro `/nurture/sair/` e o endpoint de e-mail continuam operacionais.
- A notícia usa `/noticias/contratos-publicos/iluminacao-cemiterio-madre-paulina-bc4185bb6865f0de/` como caminho público. A transição é exclusiva da notícia da contratação 329/2026 do CIMINAS. O identificador de analytics, as fontes e o snapshot são preservados. O índice, o sitemap e o link do RSS apontam para a canônica. O identificador RSS anterior continua reconhecível.
- `web-cfg` responde pelos metadados, pelas URLs públicas e pela medição de navegação. A identidade factual da notícia continua no contrato de `extra-cli`. As provas usam o mesmo artefato publicado para conferir status, parâmetros, canônicas, links, sitemaps e os contratos de formulário e atribuição. Aplicam-se ADR-STRAT-002, ADR-STRAT-004, ADR-MARKETPLACE-001, ADR-PROJECTS-001 e ADR-NEWS-001.
- Após a promoção, verificar o SHA público, repetir o rastreamento completo e as auditorias individuais. A janela comparável de aquisição abre na publicação. Reversão pelo revert do merge, com o snapshot de notícias e os registros operacionais fora do release.
