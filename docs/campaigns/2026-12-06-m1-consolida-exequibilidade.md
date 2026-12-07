# M1 · Consolidar deságio e exequibilidade na resposta existente

**Decisão:** EXECUTE_NOW (primeiro lote residual da [matriz da estratégia de conteúdo](2026-12-06-matriz-estrategia-conteudo.md)). **Frente:** INBOUND ENGINE. **Alavancas:** distribuição e confiança. **Tempo até evidência:** HTTP e HTML no deploy, inspeção em 14 dias e comparação em 28 dias.

Quem prepara um desconto ou recebe uma diligência quer saber se o preço da obra pode ser comprovado, quanto da garantia precisa prever e que evidência deve extrair da planilha. A mesma conta resolve as duas entradas, e a mesma proposta e peças sustentam o próximo passo. A hipótese é manter a intenção já rastreada no endereço dono e entregar uma resposta melhor sem disputar com outra URL.

| Origem | Resultado esperado | O que vai para a canônica |
| --- | --- | --- |
| `/conteudos/desagio-licitacao-obra-publica/` | 301 direto | Comparação entre o deságio, o valor que acionaria garantia e o teste de margem que sustenta o preço |
| `/conteudos/proposta-inexequivel-obra-publica-lei-14133/` | 301 direto | Linha de 75%, interpretação do TCU sobre diligência e sequência de documentos para demonstrar o preço |
| `/conteudos/comprovacao-exequibilidade-proposta-obra/` | 200, indexável e canônica própria | Quadro dos dois limiares, três propostas conferíveis sobre o mesmo orçamento e ponte para a auditoria de orçamento |

## Contas e limites das fontes

- O art. 59, §§ 2º a 5º da [Lei 14.133/2021](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm) é a fonte das condições legais. O [Acórdão 987/2026-TCU-Plenário](https://pesquisa.apps.tcu.gov.br/doc/acordao-completo/987/2026/Plen%C3%A1rio) registra a interpretação dos 75% como presunção relativa e a oportunidade de demonstração. A página não promete aceitação, nem transforma interpretação do TCU em regra judicial universal.
- O quadro, ilustrativo, segue a leitura do [manual do TCU, item 5.4.4, Quadro 253](https://licitacoesecontratos.tcu.gov.br/5-4-4-garantia-adicional-2/) para garantia adicional: em orçamento de 4.800.000 reais, 85% correspondem a 4.080.000. Uma proposta de 3.840.000 corresponde a 80% do orçamento, com 20% de deságio e garantia adicional ilustrativa de 240.000 reais se vencer. Não se afirma que o precedente determina o instrumento, o prêmio ou o custo financeiro de cada certame. As três linhas são recalculadas pelo teste de orçamento.
- A utilidade aparece antes da oferta. A primeira dobra separa a decisão sobre o preço e a garantia. A seção de dossiê associa a composição às peças que confirmam a execução. O próximo passo pede certame, etapa e dúvida pelo canal contextual de pré-licitação existente. O pilar de auditoria de orçamento fica como aprofundamento para conferir as composições.

## Implementação e reversão

A resposta sai de `scripts/organic/apply_orcamento_cluster_rewrite.py --slug comprovacao-exequibilidade-proposta-obra`, em `editorial-library` e com passagem para o pilar de auditoria. O destino preserva a URL e recebe `lastmod` da revisão. As duas origens ficam no repositório atrás das regras 301 de `_redirects`, com fallback `noindex`, canônica convergente e registros sincronizados. Nenhuma rota entra ou sai do conjunto de URLs do sitemap. Não foram alterados corpos congelados, rotas de medição protegidas, preços, captura, política de robôs, fontes tipográficas ou logos. As [ADR-STRAT-002](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md) e [ADR-STRAT-004](../architecture/ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md) permanecem vigentes sem emenda.

Antes do merge, revisar a sequência AIDA e a distinção entre lei, entendimento e exemplo segundo o [padrão editorial](../editorial/AIDA-STANDARD.md). Gates verificam a resposta renderizada, as contas, a família, as três URLs, a integridade de links/sitemaps e que um 301 não volta a ser candidato a indexação por regeneração.

Em 06/12, na inspeção oficial do Search Console, a canônica estava enviada e indexada (último rastreamento em 05/12 UTC); as duas origens estavam excluídas por `noindex`. Base por página de 05/11 a 02/12: 70 impressões, 2 cliques, posição 5,7 na canônica; sem linha nas origens. A janela anterior (08/10 a 04/11) teve 27 impressões, 1 clique, posição 7,1 na mesma canônica. Após o deploy, confirmar um salto para o destino, canônica e robots, sitemap e links por GET. Depois medir página, consulta e passagem ao serviço conforme D+14/D+28 da matriz. A verificação não cria evento ou pedido em produção.

Rollback: reverter este lote preserva a versão anterior da resposta e volta a servir as origens com suas canônicas anteriores e `noindex`. Reverter fonte do gerador, regras 301 e registros juntos. Se a promoção não passar na aceitação pública, usar a reversão atômica do [runbook Netcup](../../deploy/netcup/README.md).
