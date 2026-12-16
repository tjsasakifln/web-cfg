# Projeto de casa nas buscas de quem vai contratar

Decisão **EXECUTE_NOW** do fundador em 15/12/2026, na frente Inbound Engine. Alavancas: receita e distribuição. Tempo até evidência: leitura do Search Console em D+28 e D+56 depois do recrawl. Em 15/12, o fundador escolheu projeto de edificações de pequeno e médio porte como a oferta para gerar caixa e contatos qualificados. A revisão externa de medição foi descartada: construtoras pequenas tratam a medição internamente, e as grandes não contratam uma empresa deste porte para isso.

## Evidência (15/12/2026)

- **Pedidos do site.** De 15/09 a 14/12, o formulário recebeu pedidos de 3 pessoas reais, e as 3 pediram projeto de casa em `/projetos-prontos/`. Nenhum desses pedidos veio do Google: chegaram pelo ChatGPT ou por acesso direto. Os outros registros eram testes.
- **Google.** No Search Console, `/projetos-prontos/` teve 4 impressões em 90 dias. As consultas de contratação de projeto quase não aparecem.
- **Demanda.** Volume mensal no Brasil, segundo o Ubersuggest:

  | Consulta | Volume | Dificuldade | Observação |
  | --- | ---: | ---: | --- |
  | "projeto estrutural residencial" | 720 | 8 | Custo por clique de R$ 19,79 |
  | "quanto custa (um) projeto de casa" | 640 | 14 | Duas grafias somadas |
  | "projeto de casa online" | 390 | 31 | |

- **Oferta.** A página já publica preço por m², mínimo, prazo de 15 a 90 dias, simulador e pagamento. O título e o H1 não usavam as palavras dessas buscas.

## O que muda

| Página | Mudança |
| --- | --- |
| `/projetos-prontos/` | O título passa a ser "Projeto de casa online: preço por m² e prazo". A descrição mostra o preço de cada disciplina, e o H1 passa a dizer "Projeto de casa online". A pergunta de preço vira "Quanto custa o projeto de uma casa?", com exemplos pela fórmula publicada: 100 m² em 90 dias, R$ 4.160,00; 150 m² em 90 dias, R$ 6.240,00; 150 m² em 30 dias, R$ 8.112,00. A URL, a canônica, o simulador e as condições não mudam. |
| `/projeto-estrutural-concreto-armado/` | A pergunta que já levava ao simulador passa a responder "Quanto custa o projeto estrutural de uma casa?". A descrição cita casas e edifícios e o preço por m² no simulador. O preço continua publicado só na oferta da casa, regra de `tests/projects/test_project_pages.py`. |
| `/conteudos/quanto-custa-construir-casa/` | Nova seção "Quanto custa o projeto da casa", com os quatro projetos da casa de 120 m² do exemplo (R$ 4.992,00 em 90 dias), link para o simulador e aviso de que as taxas da prefeitura ficam à parte. |

O gerador de guias passa a ter o texto atual do link da ferramenta de plantas IFC. O texto tinha sido alterado só no HTML em 11/12, e o gerador o duplicaria.

## Tarefa, hipótese e medição

- **Tarefa do visitante.** Quem vai construir descobre quanto custa o projeto e contrata a disciplina de que precisa, sem esperar orçamento.
- **Hipótese.** Com o título e as respostas usando as palavras de quem compra, a oferta entra nas primeiras páginas de "projeto estrutural residencial" e de "quanto custa projeto de casa". Isso deve gerar pedidos de projeto vindos do Google, onde hoje não há nenhum.
- **Dados.** Os preços vêm de `data/projects-ready/service-offer.v1.json`, os mesmos já publicados e já autorizados. Não há contrato de dados novo.
- **Analytics.** Eventos `project_cta_click` e `ready-projects-*` no coletor próprio, por origem. Pedidos persistidos com `route_family=ready_projects`.
- **Medição.** Leituras D+28 e D+56: impressões, posição e cliques das três páginas e das três consultas, e pedidos de projeto por origem.
- **ADR.** Nenhuma fronteira cruzada. Valem ADR-STRAT-002, ADR-STRAT-004 e ADR-PROJECTS-001. Não há rota, família, canônica, preço ou campo de formulário novo.
- **Reversão.** Reverter os commits.

## Próximos passos fora deste PR

1. Contatar escritórios de arquitetura e pequenas construtoras da Grande Florianópolis, que contratam estrutural e instalações a cada obra.
2. Testar Google Ads nas três consultas. O valor da verba é decisão do fundador.
3. Gravar vídeos Antares sobre quanto custa o projeto da casa, com link rastreado para o simulador.
4. Ligar o alerta de pedido no celular (ntfy), hoje desligado. Os avisos por e-mail chegam a uma caixa com muitas mensagens automáticas.
