# Benchmark de concorrentes: copy e gatilhos de conversão

Pesquisa de 16/12/2026, feita a pedido do fundador. Objetivo: achar o que os
sites de engenharia brasileiros que vendem o mesmo que a CONFENGE têm e nós não
temos, ou temos com qualidade inferior, e propor PRs para alcançá-los.

**Método.** Leitura do HTML público de cada site (WebFetch e curl), sem enviar
formulário nem criar conta. As empresas vieram de buscas do Google e do SERP
Brasil do Ubersuggest para as consultas de cada segmento. A extração não executa
JavaScript: contadores animados e widgets podem não ter sido captados. Posição
de ranking não foi auditada.

## Quem foi lido

| Segmento | Empresas |
|---|---|
| Projetos complementares e casas | Eng Online, OnProject, Projetos Complementares, Delta Projetos, BR Engenharia Integrada, Projeto Pronto, Modo Projetos (PPCI), ArchShop |
| Perícias, laudos, avaliação e condomínios | Periton Engenharia, Terka Engenharia, Estrutural Perícias, Homrich Engenharia (SC), Nero Avaliação de Imóveis, Gabinete Gomide |
| Contratos de obras públicas | Áddita Engenharia, Exxata, ALD Perícias, LicitaObra, Effecti |
| PGR e SST | Climec, Valida SST, MN&A Consultoria, Scaletec, SSTSegura |

## Padrões que se repetem nos melhores

1. **Responsável técnico nomeado acima da dobra**, com titulação e registro
   (Periton: "Engenheiro Perito · CREA/CE · Laudos com ART"; OnProject e Eng
   Online com o número do CREA).
2. **Prazo de resposta declarado junto do botão** (Terka: resposta em 1 h;
   Projetos Complementares: orçamento em 24 h; Delta: proposta em 2 dias úteis;
   Áddita: resposta em até 24 h).
3. **Volume em números no herói** (Áddita: R$ 2 bi+ em contratos gerenciados;
   Homrich: +15.000 laudos; Exxata: 1.200 projetos).
4. **Preço ou simulador** (Eng Online: R$ 8,80/m² com mínimo; BR Engenharia:
   "Simular valor em 2 minutos"; Climec e Valida SST: tabela e prazo por
   documento).
5. **Promessa ligada ao momento da decisão** (Periton: "Antes de assinar, chame
   um engenheiro"; Nero: antes de comprar ou vender).
6. **Prova social verificável**: nota do Google com avaliações nomeadas (Terka),
   logos de clientes (ALD, Homrich), depoimento com resultado (Effecti).
7. **FAQ de objeção de compra**, não só técnica (Áddita: "O valor é alto",
   "Vale a pena?").
8. **Isca por público e escala de SEO**: e-book de quesitos para advogados
   (Gomide), páginas por cidade (Periton, 54 cidades; Nero), calculadora de fato
   regulatório novo (Exxata, escala 6x1).

**Lacunas do mercado, que são abertura para a CONFENGE.** Nos sites da amostra,
lidos sem executar JavaScript, nenhuma empresa de perícia publica preço ou faixa, orçamento instantâneo, laudo de exemplo ou
agendamento online. Nenhuma consultoria de pleitos publica caso com valor
recuperado nem isca baixável (planilha de reequilíbrio, checklist de pleito).
Nos complementares, contadores aparecem zerados e seções de depoimento vazias.

## Onde estamos à frente

- Preço publicado e checkout: avaliação de imóvel a R$ 599 em 10 dias úteis;
  reequilíbrio a R$ 7.900; projetos de casa com calculadora, ancoragem por prazo
  e Mercado Pago. Nenhum concorrente de perícia faz isso.
- Ferramentas gratuitas, guias, jurisprudência e inteligência de mercado com
  fonte: só a BR Engenharia e a LicitaObra têm algo comparável.

## Onde estamos atrás (auditoria do confenge.com.br, mesma data)

| # | Lacuna | Evidência | Tratamento |
|---|---|---|---|
| 1 | Prova social: zero depoimentos, avaliações, logos e casos reais | `/casos/` só tem demonstrativos; `data/commercial/real-proof-registry.v1.json` com 0 em todas as categorias | Depende de cliente real autorizado. Não se preenche com ficção. |
| 2 | Único número de autoridade escondido | "Mais de R$ 700 milhões em obras e projetos analisados" só em `/especialista/tiago-jun-sasaki/` e `/confianca/` | **Este PR**, nas 17 páginas da família de projetos (projetos, laudo estrutural, edificações e como trabalhamos; `/empresa/` já tem seção de liderança) |
| 3 | Quem conduz o trabalho fora do herói das páginas de serviço | Formação e registro só no rodapé da página ou em `/especialista/` | **Este PR**: "Coordenação técnica de Tiago Jun Sasaki", o papel que `/empresa/` declara |
| 4 | Nenhum prazo de resposta antes do formulário | "A CONFENGE retorna com as perguntas necessárias" | **Este PR**: "Retorno em até 2 dias úteis com a leitura do caso, o que será entregue e o que falta para a proposta", o prazo e o conteúdo que `/obrigado.html` já promete |
| 5 | Página de disciplina não aproveita a calculadora | Concreto armado, elétrico e hidrossanitário só citam a oferta de casa na FAQ | **Este PR**: chamada no herói para a calculadora, com as condições da oferta (unifamiliar nova, até dois pavimentos, 50 a 1.000 m², terreno plano ou de declividade suave) e sem repetir o preço |
| 6 | Texto de projeto vazando no laudo e ressalva de região repetida | `/laudo-estrutural/`: "decisão que o projeto precisa sustentar" e "fase" nos insumos, no WhatsApp e no e-mail; Grande Florianópolis 2 vezes | **Este PR**: insumos e mensagens próprios de laudo; a região fica na resposta sobre vistoria |
| 7 | `/especialista/` responde 403 | nginx sem índice no diretório | **Este PR**: 301 para a página do especialista. O nginx da Netcup é gerado de `_redirects`; a regra exata vira `^/especialista/?$` e cobre o caminho sem barra |
| 8 | H1 descritivo, sem resultado | Home: "Projetos, laudos e revisão técnica."; `/reequilibrio-obras-publicas/` só nomeia o serviço | Próximo PR |
| 9 | Sem preço nem prazo em PGR, laudo estrutural e inspeção | FAQ do PGR responde "Quanto custa?" com "o orçamento considera…" | Depende de autorização de preço do fundador |
| 10 | Perícia e avaliação sem as credenciais que já temos | CPTEC/TJSC e pós-graduação em avaliações e perícias estão VERIFIED no registro, sem superfície | Próximo PR |
| 11 | Copy defensiva em páginas de dinheiro | `/reequilibrio-obras-publicas/`: "não presta advocacia… não promete resultado" | Próximo PR, com a decisão de 03/10/2026 |
| 12 | Sem amostra baixável de entregável e sem isca por público | Concorrentes: modelo em PDF (Eng Online), e-book de quesitos (Gomide) | Próximo PR |

## Limites que este PR respeita

- `AIDA-STANDARD.md`: nenhum número, credencial ou prazo sem fonte. Cada
  credencial vem de `data/site/credential-registry.json` e só aparece nas rotas
  listadas em `projection_surfaces`. O prazo é o de `/obrigado.html`.
- O número do CREA-SC e o RNP continuam fora das páginas: são identificadores
  privados por regra do registro (`PRIVATE_PERSONAL_CREDENTIAL_IDS`).
- A linha diz "Coordenação técnica", o papel que `/empresa/` já declara. Não
  afirma que Tiago assina disciplinas de outros engenheiros.
- A oferta de casa mantém o preço na própria página. As páginas de disciplina só
  apontam para a calculadora e não entram no perfil de oferta com preço.

## Próximos PRs propostos

1. **Perícia e avaliação com autoridade judicial.** Projetar o cadastro no
   CPTEC/TJSC e a pós-graduação em avaliações e perícias em
   `/assistencia-tecnica-pericial-engenharia/`, `/assistencia-tecnica-pericia-trabalhista/`
   e `/avaliacao-imoveis-urbanos/`, com a mesma linha de herói e prazo.
2. **H1 de resultado na home e nos pilares B2G**, no padrão dos melhores títulos
   do próprio site (`/elaboracao-pgr/`, `/projetos-prontos/`) e da promessa
   ligada ao momento da decisão.
3. **FAQ de objeção de compra e corte da copy defensiva** em
   `/reequilibrio-obras-publicas/`, `/elaboracao-pgr/` e `/servicos/`.
4. **Iscas por público**: laudo estrutural demonstrativo para baixar, checklist
   de pleito de reequilíbrio e guia de quesitos para advogados.
5. **Preço ou faixa de PGR e laudo estrutural**, só depois da autorização de
   preço público do fundador.
6. **Prova social real**: pedir a primeira autorização de caso e abrir a coleta
   de avaliações no Perfil da Empresa no Google. Ação externa, fora do código.
