# Medição confiável de visitas, comportamento e contato

**Decisão:** `EXECUTE_NOW`, pedido do fundador em 31/12/2026. **Alavancas:** dados e receita. **Frente:** conversão do site. **Tempo até a evidência:** primeira semana completa depois da publicação.

- **Trabalho do visitante:** pedir uma proposta sem ficar preso no formulário.
- **Hipótese:** separar visita real de acesso automático e mostrar onde o contato para permite corrigir as páginas que mais perdem pedidos.
- **Dono e contrato dos dados:** coletor próprio (`netlify/functions/lib/event-registry.json`). O Clarity é amostra de comportamento, só com consentimento.

## O que muda

1. Microsoft Clarity (projeto `101htbw88t5`) e aviso visível, com a mesma força para permitir e recusar. O aviso sai da tela de quem usa um formulário. O desenho dele fica em `assets/js/measurement-notice.mjs`, baixado só quando vai aparecer, para as páginas críticas ficarem abaixo de 150 KB.
2. `page_view` leva os códigos curtos do link (`entry_source`, `entry_medium`, `entry_campaign`, `entry_content`). O coletor grava tipo de aparelho, aplicativo e robô declarado, sem o user-agent.
3. Formulário válido retido pela verificação antirrobô passa a ser `antibot_pending`. Na segunda tentativa, a página oferece WhatsApp e e-mail. A verificação não foi afrouxada.
4. O e-mail semanal existente passa a trazer visitas, origem, páginas, etapas até o pedido e falhas do formulário.
5. O simulador de projetos residenciais passa a registrar as etapas (`project_order_step`) e a faixa de área.

## Evidência de partida

A linha de base de visitas, contatos e pedidos fica fora deste repositório público e sai pelo relatório autenticado (`visit_report`). Os registros mostraram duas lacunas: formulário válido retido pela verificação antirrobô sem outra saída e nenhuma etapa registrada dentro do simulador de projetos.

## Verificação e retorno

- Testes: `npm run test:attribution`, `npm run test:ga4-consent-browser`, `node seo/scripts/test_third_party_analytics_gate.mjs`.
- Medir em 28/01/2027: adesão ao aviso, sessões do Clarity contra as do coletor e casos de `antibot_pending`.
- Reverter o PR desfaz tudo. Os eventos já gravados continuam legíveis.
- ADR: nenhum muda. O coletor próprio segue como fonte de contagem.
