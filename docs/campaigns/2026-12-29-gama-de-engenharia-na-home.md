# A gama completa de engenharia na abertura da home

Decisão do fundador, 29/12/2026. Estado: **EXECUTE_NOW**. Frente: Inbound Core.

## O que muda para quem visita

- **Trabalho do visitante:** descobrir em segundos se a CONFENGE faz o serviço de que precisa.
- **Antes:** uma ilustração da laje treliçada e sete palavras de escopo.
- **Agora:** uma foto grande que alterna entre as áreas e uma régua com 18 áreas sempre visíveis, cada uma com o seu link. A régua é o conteúdo; a foto que alterna é complemento. Por isso ninguém precisa esperar o carrossel para encontrar a sua área.
- **Setores:** licitações, contratos e inteligência de mercado valem para empresas de qualquer setor (nota de 29/12/2026 no ADR-STRAT-002).
- **Fim da página:** contato, data de atualização, aviso das ferramentas e rodapé formam um bloco contínuo.
- **Foto do responsável técnico:** recorte sem moldura nem fundo. A limpeza tirou só o resíduo branco da borda; o rosto não foi alterado. As orelhas já faltam no arquivo de origem; só uma foto nova resolve.

## Hipótese

Mais visitantes da home chegam a uma página de serviço no primeiro minuto. A comparação usa a proporção de visitas com clique em `cta_click` cuja posição é `hero_areas`, por área, contra os cliques de `home_services` das quatro semanas anteriores.

- **Tempo até evidência:** 28 dias depois da publicação.
- **Alavanca:** confiança e receita.
- **Cem repetições melhoram o sistema?** Sim. O clique por área mostra que demanda chega pela home e orienta a próxima página a melhorar.

## Regras do componente

- Exceção à regra que proíbe carrossel registrada em `data/site/design-system.json` (`performance_budget.carousel_exceptions`), com as condições.
- Pausa sempre visível, setas, gesto no celular. Sem troca automática com movimento reduzido ou economia de dados.
- Sem JavaScript, a régua e a primeira foto continuam na página.
- O painel "O que você precisa resolver?" passa para logo depois da abertura, em `.home-guia`, para a abertura respeitar o teto de 1,5 tela no celular (1.219 de 1.266 px). Os contratos continuam exigindo o mesmo conteúdo e que nada fique entre os dois.
- No celular, a régua vem antes da foto: as primeiras áreas aparecem com miniatura sem rolar. As demais fotos só são baixadas depois da primeira rolagem.
- Orçamento inalterado: 153.600 bytes de conteúdo, LCP de 2.000 ms e 800 elementos na home. Medição local de 29/12/2026, três passadas do Lighthouse: LCP de 1.418 a 1.611 ms, desempenho 99 a 100, CLS 0, 794 elementos.
- Para caber no orçamento, saíram de `assets/home-10x.css` as regras de componentes que já não existem na home (62 para cerca de 36 KB) e as setas dos links passaram a ser CSS. Comparação pixel a pixel da remoção em 390, 820 e 1366 px: nenhuma diferença.

## Imagens

Fotos ilustrativas geradas no Google Flow em 29/12/2026, sem pessoa identificável, sem marca e sem representar obra da CONFENGE. A home traz o aviso "Imagens ilustrativas". Origem e conferência técnica de cada uma: `assets/areas/manifest.json`.

## Revisão adversarial

Duas revisões independentes em 29/12/2026, de engenharia e de design. Da primeira saíram as fotos refeitas de concreto, instalações, aeroportos, inspeção e contratos, as áreas novas (fundações e contenções; reforço estrutural), os textos corrigidos e as âncoras em `/projetos/infraestrutura/`. Da segunda saíram a troca de foto por foco de teclado, a régua compacta no celular, as colunas que nunca cortam rótulo e o fim da página sem emendas.

## Dono, dados e reversão

- **Dono:** superfície pública (`web-cfg`). Nenhum dado novo de `extra-cli` ou `warmbly`.
- **Análise:** `cta_click` com `data-cta-id="home-area-<área>"` e `data-cta-position="hero_areas"`. Sem dado pessoal.
- **Reversão:** reverter o commit desta campanha. Não há mudança de URL, preço, formulário ou contrato de dados.
- **Publicação:** somente depois que o commit `ee071785c` (PR 1057) estiver em produção, conferido em `/.well-known/build-info.json`.
