# Título e descrição de guias e ferramentas: seis páginas agora e fila com data

**Decisão:** EXECUTE_NOW nas seis páginas com janela fechada; VALIDATE na fila. **Frente:** distribuição orgânica.
**Alavancas:** distribuição e dados. **Tempo até evidência:** 28 dias depois de o Google reler cada página.
**ADR afetada:** nenhuma. Sem rota, canônica, preço ou oferta nova.

**Tarefa do visitante.** Reconhecer no resultado da busca a conta, a comparação ou a decisão que procura.
**Hipótese de aquisição.** O termo buscado no começo e uma entrega que existe na página rendem mais cliques na mesma
posição. **Hipótese de conversão.** Revisão, compatibilização e orçamento levam aos serviços; as chamadas não mudam.

## Critério

A janela conta 28 dias desde a última mudança de título, descrição ou H1, lida no histórico do HTML. Regravação em massa
sem troca de texto não reabre a janela.

## Mudou agora

| Página | Última mudança | Título anterior | Título novo |
|---|---|---|---|
| `/ferramentas/analise-de-viga-continua/` | 19/11 | Cálculo estrutural grátis: análise de vigas contínuas | Viga contínua: cálculo online grátis de até seis vãos |
| `/ferramentas/orcamento-de-obras/` | 19/11 | Orçamento de obra grátis: planilha SINAPI online | Orçamento de obras online grátis: planilha com SINAPI |
| `/ferramentas/calculadora-bdi/` | 19/11 | sem troca | só a descrição |
| `/conteudos/revisao-compatibilizacao-ou-elaboracao-projetos/` | 13/11 | Revisão, compatibilização ou projeto novo? | Revisão ou compatibilização de projetos: diferença |
| `/conteudos/revisar-ou-refazer-orcamento-obra/` | 13/11 | Revisar ou refazer o orçamento da obra | Orçamento de obra antigo: atualizar, revisar ou refazer? |
| `/conteudos/planilha-orcamento-reforma-passo-a-passo/` | 23/11 | Planilha de orçamento de reforma passo a passo | Orçamento de reforma: planilha online com exemplo |

As seis descrições mudam. Na viga contínua, o H1 também muda, para nomear a tarefa. No orçamento de reforma, a linha de
apoio e o cartão da biblioteca acompanham a descrição. O teste de links do #939 na página de revisão completa 28 dias em
28/12; publicar depois dessa data. As páginas de revisão e de orçamento antigo passam a mostrar a data da última revisão
do conteúdo, 30/11/2026, exigida pelo registro de auditoria `docs/audits/2026-11-13-copy-seo/seo-findings.json`.

## Fila: só entra depois da data

Antes de cada troca, refazer a leitura. A página que já responde bem com o texto atual sai da fila.

| Página em `/conteudos/` | A partir de | Título proposto | Descrição proposta |
|---|---|---|---|
| `empreitada-preco-global-preco-unitario` | 02/01/2027 | Empreitada por preço global e unitário: diferença e exemplo | manter |
| `cat-acervo-tecnico-empresa-ou-profissional` | 03/01/2027 | Acervo técnico (CAT e CAO): empresa ou profissional? | Compare CAT e CAO em uma tabela, veja o que a Lei 14.133 aceita na habilitação e use a lista de conferência antes do edital. |
| `capacidade-tecnica-operacional-profissional-licitacao` | 03/01/2027 | Atestado de capacidade técnica em licitação de obra | O que o edital pode exigir da empresa e do engenheiro? Veja a tabela comparativa, um exemplo com números e os erros que levam à inabilitação. |
| `orcamento-sigiloso-licitacao-obra` | 03/01/2027 | Orçamento sigiloso: quando pode e como estimar o valor | manter |
| `pgr-construcao-civil-nr-18` | 03/01/2027 | PGR de obra pela NR-18: documentos e quem pode elaborar | manter |
| `calha-telhado-dimensionamento` | 03/01/2027 | Dimensionamento de calha de telhado (NBR 10844): exemplo | manter |
| `dimensionamento-caixa-dagua` | 03/01/2027 | Cálculo da caixa d'água: quantos litros para a casa | manter |
| `infiltracao-apartamento-vizinho` | 07/01/2027 | Infiltração do apartamento de cima: responsabilidade e laudo | manter |
| `preco-laudo-tecnico` | 07/01/2027 | Laudo técnico de engenharia: preço e como comparar propostas | Seis fatores que mudam o valor do laudo, dois exemplos de escopo e o que conferir na proposta: visita, ensaios, deslocamento e ART. |
| `pgr-obrigatorio` | 07/01/2027 | PGR é obrigatório? Tabela por porte: MEI, ME, EPP e obra | Confira a linha da sua empresa: com empregados, MEI, ME ou EPP e canteiro. Veja quem pode elaborar, o que entra no PGR e quando revisar. |

Páginas de serviço cujo título, descrição ou H1 mudou há menos de 28 dias entram na mesma fila:

| Página | A partir de | Título proposto | Descrição proposta | H1 proposto |
|---|---|---|---|---|
| `/projeto-prevencao-incendio/` | 02/01/2027 | Projeto de prevenção e combate a incêndio (PPCI) | Projeto de prevenção e combate a incêndio (PPCI): saídas, sinalização, extintores, hidrantes, alarme e memoriais para análise do Corpo de Bombeiros do estado. | Projeto de prevenção e combate a incêndio (PPCI) para o Corpo de Bombeiros. |
| `/projeto-spda/` | 02/01/2027 | Projeto de SPDA (para-raios) conforme a NBR 5419 | Projeto de SPDA, o sistema de para-raios, conforme a ABNT NBR 5419: análise de risco, captação, descidas, aterramento, equipotencialização e ART. Peça proposta. | Projeto de SPDA (para-raios): da análise de risco ao aterramento. |
| `/reforco-estrutural/` | 03/01/2027 | manter | Projeto de reforço estrutural para laje, viga, pilar e fundação: verificação do que existe, escolha da técnica, detalhes e sequência de execução. | manter |
| `/laudo-estrutural/` | 03/01/2027 | Laudo estrutural e avaliação estrutural com ART | Laudo e avaliação estrutural de casa, prédio e galpão: vistoria, levantamento e verificação por cálculo para fissuras, nova carga ou exigência de terceiros. | Laudo estrutural: avaliação da estrutura existente, com vistoria e ART. |
| `/pgr-documentacao-sst-obras/` | 03/01/2027 | PGR para construção civil e documentação de SST | PGR para construção civil conforme a NR-18, mais APR, Ordens de Serviço e registros de SST. Elaboração remota por etapa da obra, com responsável técnico. | PGR para construção civil e documentação de SST da obra |
| `/diretoria-b2g/` | 05/01/2027 | Consultoria mensal em licitações de obras públicas | manter | manter |
| `/assistencia-tecnica-pericia-trabalhista/` | 07/01/2027 | Assistente técnico: insalubridade e periculosidade | manter | manter |
| `/assistencia-tecnica-pericial-engenharia/` | 09/01/2027 | Assistente técnico em perícia de engenharia | manter | manter |
| `/projeto-estrutural-concreto-armado/` | 13/01/2027 | manter | Projeto estrutural de concreto armado para edifícios, comércios e casas: cálculo de lajes, vigas, pilares e fundações, com formas, armações e memória. | manter |

`/projeto-de-fundacoes/` mudou em 06/12, mas não está no índice do Google: não há leitura a proteger, e a troca entra agora.

`aterramento-eletrico-tn-tt`, `piso-ceramico-soltando`, `traco-de-concreto` e `taxa-de-aco-concreto-armado` mudaram em
22/12. A leitura fecha em 19/01/2027 e não há texto novo proposto antes dela.

## Medição e reversão

Search Console por par página e consulta, na mesma faixa de posição e no mesmo aparelho. No site, os eventos de
ferramenta e de contato já existentes. **Dono:** web-cfg; ferramentas em `data/site/tool-showcase.json`, guias no
próprio HTML. **Reversão:** desfazer o commit; não há dado persistido.
