"""Guias de 22/12/2026: AVCB e CLCB, hidrante, laudo de SPDA e NBR 9050.

Ver docs/seo/2026-12-22-temas-vidiq-ubersuggest.md.
"""

from __future__ import annotations

from search_gap_demanda_pecas import COMUM, decisao, figura, fontes, meio, tabela

INCENDIO = "/projeto-prevencao-incendio/#contato-projetos"
SPDA = "/projeto-spda/#contato-projetos"
REVISAO = "/revisao-tecnica-projetos-engenharia/#contato-revisao"
DEC_SP = "https://www.al.sp.gov.br/repositorio/legislacao/decreto/2024/decreto-69118-09.12.2024.html"
GSI = "https://guiasegci.com.br/legislacoes"
OBRA = {**COMUM, "journey": "obra"}

GUIDES = [
    {
        **OBRA,
        "slug": "avcb-clcb-o-que-e",
        "bridge": "projeto-prevencao-incendio",
        "theme": "Instalações prediais",
        "stage": "antes",
        "reason": "AVCB tem 18,1 mil buscas mensais no Ubersuggest Brasil com dificuldade 7 e 17 mil no vidIQ. Entrega o enquadramento AVCB ou CLCB com exemplo e leva ao projeto de prevenção de incêndio.",
        "title": "AVCB e CLCB: diferença, validade e regras",
        "h1": "AVCB: o que é, quando basta o CLCB e o que pode travar a vistoria",
        "description": "AVCB ou CLCB? Veja a diferença, os limites de área em São Paulo, a validade por ocupação, os nomes em outros estados e o que trava a vistoria.",
        "image": "/assets/guias/avcb-clcb-o-que-e.jpg",
        "image_alt": "Prédio em corte com saídas, hidrantes, extintores e alarme conferidos para o AVCB",
        "search": "avcb o que é auto de vistoria do corpo de bombeiros clcb diferença avcb e clcb validade renovação projeto de incêndio pts projeto técnico simplificado 750 m² alvará bombeiros condomínio empresa",
        "toc": [("o-que-e", "O que é AVCB"), ("diferenca", "AVCB ou CLCB"), ("exemplo", "A ampliação que muda tudo"), ("validade", "Validade"), ("estados", "Outros estados"), ("vistoria", "O que trava a vistoria"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é AVCB</h2>
<p><strong>AVCB é o Auto de Vistoria do Corpo de Bombeiros, documento que certifica, depois de uma vistoria, que a edificação atende às exigências de segurança contra incêndio.</strong> Em São Paulo ele é emitido pelo Corpo de Bombeiros da Polícia Militar. Sem a licença em dia, o alvará de funcionamento também pode ficar em risco. Em locais de reunião de público, a Lei federal 13.425/2017 condiciona a validade do alvará à do laudo dos bombeiros; nos demais, vale a regra do município e do estado.</p>
{figura("avcb-clcb-o-que-e", "Corte de um prédio de três pavimentos com escada, rotas de saída, extintores, hidrantes e detectores ao lado de uma lista de conferência do AVCB", "A vistoria confere no local o que o projeto prometeu. Os sistemas exigidos dependem da classificação.")}
</section>
<section id="diferenca">
<h2>Diferença entre AVCB e CLCB</h2>
<p>O AVCB depende de vistoria. O CLCB, Certificado de Licença do Corpo de Bombeiros, sai com a apresentação de documentos, e o Bombeiro pode fiscalizar depois. Os limites abaixo são de São Paulo, pela Instrução Técnica 42/2026.</p>
{tabela("Caminhos de licenciamento em São Paulo", ["Situação", "Processo", "Licença"], [
    ("Até 750 m² e até 3 pavimentos, sem as exclusões da norma", "Simplificado, por documentos", "CLCB"),
    ("Até 750 m² e 3 pavimentos, com uma das exclusões do CLCB", "Simplificado, se os demais limites forem atendidos, com vistoria", "AVCB"),
    ("Até 1.500 m² e no máximo 6 m de altura", "Simplificado, se os demais limites forem atendidos, com vistoria", "AVCB"),
    ("Acima desses limites", "Projeto técnico com análise prévia", "AVCB"),
])}
<p>A área não decide sozinha. Entre as exclusões do CLCB estão público acima de 250 pessoas em vários usos, mais de 190 kg de GLP, mais de 1.000 litros de líquidos combustíveis ou inflamáveis e presença de produtos perigosos. Um salão pequeno pode exigir mais que um escritório grande.</p>
<p>Pequenos comércios podem estar dispensados da licença. A mesma instrução prevê o caso de até 100 m², em pavimento térreo único, com saída direta para a rua e sem abertura para edificações vizinhas, cumpridas as demais condições.</p>
</section>
<section id="exemplo">
<h2>De 740 para 900 m²: a ampliação que troca o processo</h2>
<p>Uma loja térrea de 740 m² em São Paulo, sem exclusões, segue o caminho do CLCB. O dono fecha um pátio lateral e chega a 900 m². O que muda:</p>
{tabela("A mesma loja antes e depois da ampliação", ["Item", "740 m²", "900 m²"], [
    ("Licença", "CLCB", "AVCB"),
    ("Vistoria antes da licença", "Não", "Sim"),
    ("Tabela de exigências do decreto", "Até 750 m² e 12 m de altura", "Acima de 750 m²"),
    ("Hidrantes", "Em regra, fora da lista básica", "Em regra, exigidos"),
])}
<p>São 160 m² a mais de loja e, provavelmente, uma reserva de incêndio, uma bomba e uma rede inteira que não estavam no orçamento. Descobrir isso antes da obra permite reservar espaço para o reservatório, rever a área ou negociar o prazo.</p>
{meio("Vai ampliar, mudar o uso ou renovar a licença?", INCENDIO, "Peça a análise das exigências do seu imóvel", "avcb-clcb-o-que-e")}
</section>
<section id="validade">
<h2>Validade do AVCB e do CLCB</h2>
{tabela("Prazos em São Paulo, Instrução Técnica 01/2025", ["Ocupação", "Validade"], [
    ("Residencial, hotel, comércio, escritório, escola, hospital, indústria e depósito, em geral", "3 anos"),
    ("Estações, teatros, cinemas, clubes e salões de festa", "2 anos"),
    ("Boates e estádios de futebol", "1 ano"),
    ("Imóvel desabitado sem atestado de brigada", "1 ano"),
])}
<p>O prazo segue a ocupação predominante. Comece a renovação com folga: testar bomba, trocar mangueira e corrigir alarme leva mais tempo que preencher o pedido.</p>
</section>
<section id="estados">
<h2>O nome e a regra mudam conforme o estado</h2>
{tabela("Como o documento é chamado", ["Estado", "Documento", "Ponto a conferir"], [
    ("São Paulo", "AVCB e CLCB", "Decreto 69.118/2024 e instruções técnicas de 2026"),
    ("Minas Gerais", "AVCB e CLCB", "Renovação pelo sistema dos bombeiros, com laudo do responsável técnico"),
    ("Santa Catarina", "Atestados, como os de habite-se e de funcionamento", "Instrução Normativa 1 do CBMSC"),
    ("Rio Grande do Sul", "Alvará (APPCI) e CLCB", "Lei Complementar 14.376/2013; alvará de 2 ou 5 anos, conforme a ocupação"),
])}
<p>A tabela de um estado não serve para outro. A classificação e as exigências vêm da legislação do local do imóvel.</p>
</section>
<section id="vistoria">
<h2>Sete pontos que travam a vistoria</h2>
<ol>
<li>Uso real diferente do declarado, como depósito no lugar de loja.</li>
<li>Área ampliada que não aparece no projeto aprovado.</li>
<li>Porta de saída estreita ou abrindo para o lado errado.</li>
<li>Bomba que não parte ou hidrante sem pressão na ponta.</li>
<li>Saída trancada, extintor vencido ou iluminação de emergência descarregada.</li>
<li>Material de acabamento sem comprovação da reação ao fogo.</li>
<li>ART e atestados em desacordo com o que foi instalado.</li>
</ol>
<p>Os três primeiros são de projeto e pedem prazo para resolver. Se a dúvida é o combate, veja como conferir a <a href="/conteudos/hidrante-de-incendio/">pressão do hidrante</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre AVCB</h2>
<h3>Condomínio residencial precisa de AVCB?</h3>
<p>Prédios de apartamentos precisam de licença dos bombeiros. O tipo depende da área, da altura e das instalações, como a central de gás.</p>
<h3>Quem emite o AVCB?</h3>
<p>O Corpo de Bombeiros. O engenheiro elabora o projeto, os laudos e a ART que sustentam o pedido.</p>
<h3>Quanto custa tirar o AVCB?</h3>
<p>São três contas: taxa do estado, projeto e responsabilidade técnica, e adequação das instalações. A terceira varia mais, por isso o levantamento vem antes do orçamento da obra.</p>
<h3>Preciso de projeto novo para renovar?</h3>
<p>Se o uso, a área e a planta continuam iguais ao projeto aprovado, a renovação confere os sistemas. Se algo mudou, o projeto precisa ser atualizado.</p>
</section>
""" + fontes([
            (DEC_SP, "São Paulo, Decreto nº 69.118/2024"),
            (f"{GSI}/it-42-2026-projeto-tecnico-simplificado-pts/", "Corpo de Bombeiros de SP, IT 42/2026, transcrição"),
            (f"{GSI}/it-01-2025-procedimentos-administrativos/", "Corpo de Bombeiros de SP, IT 01/2025, transcrição"),
            ("https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13425.htm", "Lei nº 13.425/2017"),
            ("https://documentoscbmsc.cbm.sc.gov.br/uploads/0138c0c5be84d32acf84167d9e0367f3.pdf", "Santa Catarina, IN 1 do CBMSC"),
            ("https://www.mg.gov.br/servico/renovar-o-avcb-ou-clcb", "Minas Gerais, renovação de AVCB ou CLCB"),
            ("https://www.normasbrasil.com.br/norma/lei-complementar-14376-2013-rs_263647.html", "Rio Grande do Sul, Lei Complementar nº 14.376/2013"),
        ], "O exemplo da loja é demonstrativo."),
        "decision": decisao(
            "Saiba o que o Corpo de Bombeiros vai exigir antes de gastar com obra",
            "O projeto de prevenção e combate a incêndio da CONFENGE começa pela classificação do imóvel e pelo que já atende. Você recebe plantas, memoriais e ART para o processo no Corpo de Bombeiros. Para pedir, basta dizer município, uso, área, pavimentos e o que mudou no imóvel. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            INCENDIO, "Solicitar proposta de projeto de incêndio", "avcb-clcb-o-que-e",
            "Olá, CONFENGE. Li o guia de AVCB e quero uma proposta. Município: ___. Uso do imóvel: ___. Área: ___. Pavimentos: ___."),
        "aside": [("/conteudos/hidrante-de-incendio/", "Hidrante: pressão e reserva"), ("/conteudos/laudo-spda/", "Laudo de SPDA"), ("/conteudos/alvara-de-construcao-como-tirar/", "Alvará de construção")],
    },
    {
        **OBRA,
        "slug": "hidrante-de-incendio",
        "bridge": "projeto-prevencao-incendio",
        "theme": "Instalações prediais",
        "stage": "antes",
        "reason": "Hidrante tem 18,1 mil buscas mensais no Ubersuggest Brasil com dificuldade 13 e 'hidrante de recalque', 1,9 mil com dificuldade 9. Entrega pressão, vazão, reserva e um exemplo de prédio com reservatório no telhado, e leva ao projeto de incêndio.",
        "title": "Hidrante: pressão, vazão e reserva",
        "h1": "Hidrante de incêndio: tipos, pressão mínima, reserva de água e quando a bomba é necessária",
        "description": "Hidrante predial: veja vazão, pressão e reserva por tipo, a função do recalque e o exemplo em que o reservatório no telhado não dá pressão.",
        "image": "/assets/guias/hidrante-de-incendio.jpg",
        "image_alt": "Prédio com reserva de incêndio, hidrantes por pavimento, hidrante mais desfavorável e recalque",
        "search": "hidrante hidrante de incêndio sistema de hidrante predial pressão mínima vazão reserva técnica de incêndio bomba hidrante de recalque passeio mangotinho mangueira nbr 13714 it 22 abrigo",
        "toc": [("o-que-e", "O que é e quais partes tem"), ("tipos", "Pressão e vazão"), ("reserva", "Reserva de incêndio"), ("exemplo", "Tanque no telhado"), ("posicao", "Posição e recalque"), ("manutencao", "Testes"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é hidrante e como funciona o sistema</h2>
<p><strong>Hidrante é o ponto de tomada de água, com válvula, usado para combater incêndio com mangueira e esguicho.</strong> No prédio ele depende de um conjunto: reserva de água, tubulação, bomba quando necessária, abrigo com mangueira e recalque voltado para a rua. Ter a caixa vermelha na parede mostra que existe um ponto. O que importa é a água que chega à ponta, no pior lugar do prédio.</p>
{figura("hidrante-de-incendio", "Corte de prédio com reservatório na cobertura, coluna de incêndio, um hidrante por pavimento e recalque voltado para a rua", "Com reservatório na cobertura, o hidrante do último andar costuma ser o mais desfavorável.")}
</section>
<section id="tipos">
<h2>Pressão e vazão mínimas do hidrante</h2>
<p>Em São Paulo, a Instrução Técnica 22/2026 mede a vazão e a pressão na válvula do hidrante mais desfavorável. Em outros estados, confira a regra local. Cada 10 metros de coluna de água (mca) equivalem a cerca de 1 bar.</p>
{tabela("Tipos de sistema, IT 22/2026", ["Tipo", "Mangueira", "Vazão por saída", "Pressão na válvula"], [
    ("1, mangotinho", "25 mm", "100 L/min", "80 mca"),
    ("2", "40 mm", "150 L/min", "30 mca"),
    ("3", "40 mm", "200 L/min", "40 mca"),
    ("4", "40 mm", "300 L/min", "65 mca"),
    ("4, alternativa", "65 mm", "300 L/min", "30 mca"),
    ("5, expedição dupla", "65 mm", "600 L/min", "60 mca"),
])}
<p>Quando há mais de um hidrante, o cálculo considera <strong>dois jatos ao mesmo tempo</strong>, nos pontos mais desfavoráveis. Pressão menor só é aceita com cálculo e catálogo que comprovem vazão e alcance.</p>
</section>
<section id="reserva">
<h2>Quantos litros deve ter a reserva de incêndio</h2>
{tabela("Exemplos de reserva mínima, em m³, pela IT 22/2026", ["Área", "Grupo 1, tipo 2", "Grupo 2, tipo 3", "Grupo 3, tipo 4"], [
    ("Até 2.500 m²", "8", "12", "28"),
    ("De 2.500 a 5.000 m²", "12", "18", "32"),
    ("De 5.000 a 10.000 m²", "18", "25", "48"),
    ("De 10.000 a 20.000 m²", "25", "35", "64"),
])}
<p>O grupo vem da ocupação e da carga de incêndio. Prédio de apartamentos fica no grupo 1. Um depósito com a mesma área pode passar ao grupo 3 e precisar de mais que o dobro de água. Essa reserva soma-se ao consumo diário, como mostra o guia de <a href="/conteudos/dimensionamento-caixa-dagua/">dimensionamento da caixa-d’água</a>.</p>
</section>
<section id="exemplo">
<h2>Reservatório no telhado: por que o último andar fica sem pressão</h2>
<p>Um prédio de escritórios de 3.000 m² usa sistema tipo 3 e reserva de 18 m³ na cobertura. O fundo do reservatório está 3 m acima da válvula do último pavimento.</p>
{tabela("Verificação do hidrante mais desfavorável", ["Verificação", "Conta", "Resultado"], [
    ("Pressão por gravidade", "3 m de desnível, antes das perdas", "No máximo <strong>3 mca</strong>"),
    ("Pressão exigida", "Tipo 3", "<strong>40 mca</strong>"),
    ("Vazão de dois jatos", "2 × 200", "400 L/min"),
    ("Duração da reserva", "18.000 ÷ 400", "45 minutos"),
])}
<p>A água é suficiente e a pressão, não. Seriam necessários mais de 40 m de altura para dispensar a bomba nesse ponto. No térreo a água sai com mais força e engana quem testa só ali.</p>
<p>Com bomba, considere 45 mca de altura manométrica, já incluídas as perdas e descontado o desnível, e rendimento de 55%. A potência no eixo é (1.000 × 9,81 × 0,00667 × 45) ÷ 0,55 = 5,4 kW, perto de 7,3 cv. O projeto escolhe a bomba pela curva, confere a perda real nos tubos e define a alimentação elétrica independente.</p>
{meio("Não sabe qual pressão chega ao último hidrante?", INCENDIO, "Peça o cálculo do sistema de hidrantes", "hidrante-de-incendio")}
</section>
<section id="posicao">
<h2>Onde fica o hidrante e para que serve o recalque</h2>
<ul>
<li><strong>Posição:</strong> a até 5 m das portas externas, das escadas ou do acesso principal, fora de escadas e antecâmaras.</li>
<li><strong>Altura da válvula:</strong> entre 1,0 e 1,5 m do piso.</li>
<li><strong>Cobertura:</strong> a mangueira precisa alcançar todos os ambientes pelo caminho real, contornando paredes.</li>
<li><strong>Recalque:</strong> é a entrada por onde a viatura injeta água na rede do prédio. Em São Paulo fica na fachada ou no muro da divisa, entre 0,60 e 1,50 m de altura; no passeio, só com impossibilidade técnica comprovada. O acesso da viatura precisa ficar livre.</li>
</ul>
<p>O trajeto da mangueira explica muita reprovação depois de reforma: uma divisória nova pode deixar uma sala fora do alcance sem que ninguém toque no hidrante.</p>
</section>
<section id="manutencao">
<h2>O que testar no sistema de hidrantes</h2>
<ol>
<li>Partida automática e manual da bomba, com registro de pressão.</li>
<li>Vazão e pressão no hidrante mais desfavorável, com esguicho aberto.</li>
<li>Nível da reserva exclusiva de incêndio.</li>
<li>Registros abertos, identificados e sem vazamento.</li>
<li>Mangueiras com inspeção e ensaio em dia, esguichos e chaves no abrigo.</li>
<li>Recalque acessível, com tampões e sentido de fluxo corretos.</li>
</ol>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre hidrante</h2>
<h3>Quando o hidrante é obrigatório?</h3>
<p>Em São Paulo, em regra, quando a edificação passa de 750 m² ou de 12 m de altura, conforme a ocupação. Veja como a área muda o processo no guia de <a href="/conteudos/avcb-clcb-o-que-e/">AVCB e CLCB</a>.</p>
<h3>Posso usar a água do hidrante para lavar o pátio?</h3>
<p>Não. O uso reduz a reserva, desgasta a mangueira e pode deixar válvulas fora de posição.</p>
<h3>Qual é a diferença entre hidrante e mangotinho?</h3>
<p>O mangotinho usa mangueira semirrígida de menor diâmetro, já conectada, que uma pessoa opera sozinha. O hidrante entrega mais vazão e exige montagem e treinamento.</p>
</section>
""" + fontes([
            (f"{GSI}/it-22-2026-hidrantes-e-mangotinhos/", "Corpo de Bombeiros de SP, IT 22/2026, transcrição"),
            (f"{GSI}/it-14-2026-carga-de-incendio/", "Corpo de Bombeiros de SP, IT 14/2026, transcrição"),
            (DEC_SP, "São Paulo, Decreto nº 69.118/2024"),
        ]),
        "decision": decisao(
            "Tenha água e pressão onde o incêndio pode começar",
            "Informe o município, o uso, a área, o número de pavimentos e onde fica o reservatório. A CONFENGE calcula reserva, bomba e tubulação, posiciona os hidrantes e entrega o projeto de incêndio com memorial e ART, coordenado com a estrutura e a hidráulica. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            INCENDIO, "Solicitar proposta de projeto de hidrantes", "hidrante-de-incendio",
            "Olá, CONFENGE. Li o guia de hidrantes e quero uma proposta. Município: ___. Uso: ___. Área: ___. Pavimentos: ___."),
        "aside": [("/conteudos/avcb-clcb-o-que-e/", "AVCB e CLCB"), ("/conteudos/dimensionamento-caixa-dagua/", "Dimensionamento da caixa-d’água"), ("/projeto-hidrossanitario/", "Projeto hidrossanitário")],
    },
    {
        **OBRA,
        "slug": "laudo-spda",
        "bridge": "projeto-spda",
        "theme": "Instalações elétricas",
        "stage": "antes",
        "reason": "SPDA tem 12,1 mil buscas mensais no Ubersuggest Brasil e 14,3 mil no vidIQ; 'laudos spda' tem mil com dificuldade 13 e anúncio caro. Entrega o que o laudo prova na NBR 5419:2026, o mito dos 10 ohms e a conta das descidas, e leva ao projeto de SPDA.",
        "title": "Laudo de SPDA: validade e o que exigir",
        "h1": "Laudo de SPDA: quando fazer, o que precisa conter e por que 10 ohms não bastam",
        "description": "Laudo de SPDA pela NBR 5419:2026: prazo de inspeção, itens do relatório, conta das descidas e por que a medição de 10 ohms não prova a proteção.",
        "image": "/assets/guias/laudo-spda.jpg",
        "image_alt": "Edifício com malha de captação, condutores de descida e anel de aterramento",
        "search": "laudo spda laudos spda laudo de spda validade nbr 5419 2026 para-raios inspeção 10 ohms medição aterramento continuidade descidas malha esfera rolante avcb nr 10",
        "toc": [("o-que-e", "O que o laudo prova"), ("prazo", "Prazo de inspeção"), ("ohms", "O mito dos 10 ohms"), ("descidas", "A conta das descidas"), ("exigir", "O que exigir no laudo"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é o laudo de SPDA</h2>
<p><strong>O laudo de SPDA registra se o Sistema de Proteção contra Descargas Atmosféricas, o para-raios da edificação, está conforme o projeto e a NBR 5419, e aponta o que corrigir.</strong> Ele é pedido por bombeiros, seguradoras, auditorias e condomínios. A versão mais comum no mercado, uma folha com a medição do aterramento, responde a uma parte pequena dessa pergunta.</p>
{figura("laudo-spda", "Prédio em perspectiva com malha na cobertura, descidas nas fachadas e anel de aterramento enterrado", "Um raio percorre o sistema inteiro. A inspeção precisa fazer o mesmo caminho: captação, descidas e aterramento.")}
<p>A norma mudou: a <strong>NBR 5419:2026</strong> foi publicada em março e substituiu a edição de 2015. Se o seu laudo cita a versão antiga, não o renove por cópia: a transição, contada em 180 dias da publicação, terminou em setembro, e a edição antiga só cabe em projeto protocolado até lá.</p>
</section>
<section id="prazo">
<h2>Validade do laudo de SPDA e prazo de inspeção</h2>
{tabela("Quando inspecionar", ["Situação", "Prazo"], [
    ("Áreas classificadas, explosivos, corrosão atmosférica severa e serviços essenciais", "A cada 1 ano"),
    ("Demais edificações", "A cada 3 anos"),
    ("Depois de reforma ou alteração na cobertura e nas fachadas", "Ao terminar a alteração"),
    ("Suspeita de descarga no sistema", "Assim que possível"),
])}
<p>Antena, ar-condicionado, placas solares e troca de telhado contam como alteração. Um equipamento novo no topo do prédio pode ficar fora do volume protegido ou perto demais de um condutor.</p>
</section>
<section id="ohms">
<h2>Por que 10 ohms não provam que o para-raios funciona</h2>
<p>A edição de 2026 trata a medição da resistência de aterramento como desnecessária para verificar a eficácia do SPDA. O foco passa à <strong>continuidade elétrica</strong>, da captação ao solo. O motivo é simples: um aterramento excelente não ajuda se a descida estiver interrompida na altura do terceiro andar.</p>
{tabela("O que cada ensaio responde", ["Ensaio", "Mostra", "Não mostra"], [
    ("Resistência de aterramento", "A relação do eletrodo com o solo", "Se captação e descidas estão ligadas e bem posicionadas"),
    ("Continuidade elétrica", "Se há caminho metálico contínuo entre os pontos", "Se a malha cobre toda a edificação"),
    ("Inspeção com projeto", "Posição, conexões, corrosão e distâncias", "Trechos ocultos, que dependem de ensaio"),
])}
<p>A resistência continua útil no projeto do aterramento e ainda pode ser solicitada por bombeiros ou seguradoras. Peça os três resultados no mesmo relatório. Para entender o restante da instalação, veja os <a href="/conteudos/aterramento-eletrico-tn-tt/">esquemas de aterramento</a>.</p>
</section>
<section id="descidas">
<h2>A conta que revela falta de descidas</h2>
<p>Um prédio retangular de 20 × 30 m tem perímetro de 100 m e quatro descidas, uma em cada canto. O projeto exige classe III.</p>
{tabela("Referências por classe de SPDA e resultado no exemplo", ["Classe", "Malha da captação", "Distância média entre descidas", "Descidas para 100 m"], [
    ("I", "5 × 5 m", "10 m", "10"),
    ("II", "10 × 10 m", "10 m", "10"),
    ("III", "15 × 15 m", "15 m", "<strong>7</strong>"),
    ("IV", "20 × 20 m", "20 m", "5"),
])}
<p>100 ÷ 15 = 6,7, portanto 7 descidas. Com quatro, a distância média é de 25 m, bem acima da referência. Esse prédio pode apresentar <strong>8 ohms no aterramento e ainda estar com três descidas a menos</strong>. Você mesmo pode fazer a primeira checagem: meça o contorno do prédio e conte os condutores.</p>
<p>Antes de instalar cabos novos, verifique se pilares e armaduras foram projetados como descidas naturais. Nesse caso, elas não aparecem na fachada e precisam de prova de continuidade.</p>
{meio("Contou menos descidas do que a tabela indica, ou não encontrou o projeto?", SPDA, "Peça o projeto de adequação do SPDA", "laudo-spda")}
</section>
<section id="exigir">
<h2>O que exigir em um laudo de SPDA</h2>
<ol>
<li><strong>Identificação:</strong> edificação, data, responsável técnico e ART.</li>
<li><strong>Análise de risco:</strong> necessidade de proteção, classe e premissas usadas.</li>
<li><strong>Projeto conferido:</strong> plantas de captação, descidas e aterramento comparadas com o local.</li>
<li><strong>Ensaios:</strong> pontos medidos, aparelho, calibração e valores.</li>
<li><strong>Proteção interna:</strong> equipotencialização e dispositivos contra surtos nos quadros.</li>
<li><strong>Não conformidades:</strong> foto, localização, prioridade e prazo de correção.</li>
<li><strong>Conclusão:</strong> diz se atende e em quais condições.</li>
</ol>
<p>Empresas com carga instalada acima de 75 kW têm mais um motivo para organizar isso: a NR-10 em vigor exige, no prontuário, a documentação das inspeções e medições do SPDA e dos aterramentos. A nova redação, que vale a partir de 1º de junho de 2027, muda quem precisa do prontuário.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre laudo de SPDA</h2>
<h3>Todo prédio precisa de para-raios?</h3>
<p>A análise de risco da NBR 5419 responde, considerando dimensões, localização, uso e linhas que chegam à edificação. O Corpo de Bombeiros do estado também pode exigir o sistema.</p>
<h3>O SPDA protege os aparelhos eletrônicos?</h3>
<p>O sistema externo protege a edificação. Os equipamentos dependem de proteção contra surtos coordenada nos quadros e da equipotencialização.</p>
<h3>Prédio sem projeto de SPDA pode ter laudo?</h3>
<p>Pode ser inspecionado, mas falta a referência para afirmar que o sistema atende. O caminho é levantar o que existe, fazer a análise de risco e projetar a adequação necessária.</p>
<h3>O laudo serve para o AVCB?</h3>
<p>Ele compõe a documentação quando o SPDA é exigido no processo. Veja os <a href="/conteudos/avcb-clcb-o-que-e/">pontos que travam a vistoria</a>.</p>
</section>
""" + fontes([
            ("https://www.osetoreletrico.com.br/revisao-da-nbr-5419-e-publicada-pela-abnt/", "O Setor Elétrico, publicação da NBR 5419:2026"),
            ("https://www.osetoreletrico.com.br/versao-corrigida-da-nova-nbr-54192026-em-alguns-casos-permite-manter-a-versao-de-2015/", "O Setor Elétrico, regra de transição da NBR 5419:2026"),
            ("https://www.udesc.br/arquivos/udesc/id_cpmenu/9731/spda3_v6_26_17810007112952_9731.pdf", "Udesc, SPDA externo pela edição de 2026"),
            ("https://www.osetoreletrico.com.br/inspecao-no-spda/", "O Setor Elétrico, inspeção do SPDA"),
            ("https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-10-atualizada-2019-1.pdf", "Ministério do Trabalho e Emprego, NR-10 em vigor"),
        ]),
        "decision": decisao(
            "Descubra se o seu para-raios protege o prédio inteiro",
            "Laudo com não conformidades pede projeto para corrigi-las. A CONFENGE levanta o sistema existente, faz a análise de risco e entrega o projeto de SPDA novo ou de adequação, com captação, descidas, aterramento, equipotencialização e ART. Envie o último laudo, se houver, com município, uso, dimensões e altura do prédio. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            SPDA, "Solicitar proposta de SPDA", "laudo-spda",
            "Olá, CONFENGE. Li o guia de laudo de SPDA e quero uma proposta. Município: ___. Uso do prédio: ___. Dimensões e altura: ___. Data do último laudo: ___."),
        "aside": [("/conteudos/aterramento-eletrico-tn-tt/", "Esquemas de aterramento"), ("/conteudos/avcb-clcb-o-que-e/", "AVCB e CLCB"), ("/projeto-eletrico/", "Projeto elétrico")],
    },
    {
        **OBRA,
        "slug": "nbr-9050-acessibilidade",
        "bridge": "revisao-tecnica-projetos-engenharia",
        "theme": "Aprovação e regularização",
        "stage": "antes",
        "reason": "NBR 9050 tem 22,2 mil buscas mensais no Ubersuggest Brasil com dificuldade 14 e 'banheiro pcd nbr 9050', 590. Entrega as medidas do sanitário e a conta completa da rampa com patamares, e leva à revisão técnica de projetos.",
        "title": "NBR 9050: rampa, banheiro e medidas",
        "h1": "NBR 9050: medidas de rampa e banheiro acessível, com a conta que evita refazer a obra",
        "description": "NBR 9050 na prática: inclinação e comprimento da rampa com patamares, medidas do banheiro acessível, portas, barras e os erros que reprovam.",
        "image": "/assets/guias/nbr-9050-acessibilidade.jpg",
        "image_alt": "Rampa acessível com desnível de 0,50 metro, projeção de 6 metros e corrimãos em duas alturas",
        "search": "nbr 9050 acessibilidade banheiro pcd medidas banheiro acessível rampa de acessibilidade inclinação cálculo 8,33 corrimão porta 80 cm barra de apoio altura bacia sanitária patamar",
        "toc": [("rampa", "Rampa: inclinação"), ("conta", "A conta completa"), ("banheiro", "Banheiro acessível"), ("portas", "Portas e circulação"), ("lei", "Quando a lei exige"), ("erros", "Erros que reprovam"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="rampa">
<h2>NBR 9050: inclinação máxima da rampa</h2>
<p><strong>Em projeto novo, a NBR 9050 admite rampa com inclinação de até 8,33%, ou 1 metro de altura para 12 de comprimento.</strong> O limite muda conforme o desnível, e o comprimento final inclui patamares que muita planta esquece. É por isso que a rampa “cabe” no desenho e não cabe na obra.</p>
{tabela("Limites para rampas, NBR 9050:2020", ["Inclinação", "Desnível máximo por segmento", "Segmentos"], [
    ("5,00% (1:20)", "1,50 m", "Sem limite"),
    ("Acima de 5,00% até 6,25% (1:16)", "1,00 m", "Sem limite"),
    ("Acima de 6,25% até 8,33% (1:12)", "0,80 m", "Até 15"),
    ("Acima de 8,33% até 10,00% (1:10), só em reforma", "0,20 m", "Até 4"),
    ("Acima de 10,00% até 12,5% (1:8), só em reforma", "0,075 m", "1"),
])}
{figura("nbr-9050-acessibilidade", "Rampa em vista lateral com desnível de 0,50 metro e projeção horizontal de 6 metros", "O comprimento usado na conta é a projeção horizontal, e não a medida inclinada do piso.")}
</section>
<section id="conta">
<h2>Como calcular o espaço total da rampa</h2>
<p>A fórmula da norma é i = h × 100 ÷ c, em que h é o desnível e c, a projeção horizontal. Para achar o comprimento a 8,33%, multiplique o desnível por 12. Depois some patamares de pelo menos 1,20 m no início, no fim e entre os segmentos.</p>
{tabela("Do degrau à rampa, a 8,33%", ["Desnível", "Rampa", "Patamares", "Espaço total em linha"], [
    ("0,17 m, um degrau", "2,04 m", "2 × 1,20 m", "<strong>4,44 m</strong>"),
    ("0,50 m", "6,00 m", "2 × 1,20 m", "<strong>8,40 m</strong>"),
    ("1,00 m, em dois segmentos", "12,00 m", "3 × 1,20 m", "<strong>15,60 m</strong>"),
])}
<p>Em projeto novo, um único degrau na porta da loja pede quase quatro metros e meio. Na última linha, o desnível passa de 0,80 m e obriga um patamar intermediário. Quando esse espaço não existe, plataforma elevatória, mudança da cota do piso ou outro acesso entram no estudo, <strong>antes</strong> de o piso ser executado.</p>
<p>Complete com largura mínima de 1,20 m, sendo 1,50 m a recomendada, e corrimãos dos dois lados, a 0,70 m e 0,92 m do piso, com prolongamento de pelo menos 0,30 m.</p>
{meio("A rampa ou o banheiro do seu projeto está apertado?", REVISAO, "Peça a revisão técnica do projeto", "nbr-9050-acessibilidade")}
</section>
<section id="banheiro">
<h2>Banheiro PCD: medidas da NBR 9050</h2>
{tabela("Medidas do sanitário acessível", ["Elemento", "Medida", "Conferência rápida"], [
    ("Giro da cadeira", "Círculo de 1,50 m de diâmetro", "Livre, com avanço limitado sob a bacia e o lavatório"),
    ("Área de transferência", "Faixa lateral de 0,80 m ao lado da bacia", "Sem lixeira, ducha ou armário"),
    ("Altura da bacia", "0,43 a 0,45 m; até 0,46 m com assento", "Sem abertura frontal"),
    ("Eixo da bacia até a barra lateral", "0,40 m", "Medir até a face da barra"),
    ("Barras horizontais", "Mínimo de 0,80 m, a 0,75 m do piso", "Fixação para pelo menos 150 kg"),
    ("Barra vertical", "Mínimo de 0,70 m", "A 0,30 m da borda frontal da bacia"),
    ("Lavatório", "Borda superior de 0,78 a 0,80 m", "Sem coluna até o piso"),
    ("Alarme de emergência", "A 0,40 m do piso", "Alcançável por quem caiu"),
])}
<p>A norma não estabelece um tamanho único de cômodo. A medida 1,50 × 1,70 m, muito usada como padrão, só funciona se bacia, lavatório, porta e giro couberem juntos com as peças escolhidas. Confira com o modelo real da bacia: a posição e a profundidade dela mudam o espaço livre.</p>
</section>
<section id="portas">
<h2>Portas, maçanetas e circulação</h2>
<ul>
<li>Vão livre de pelo menos <strong>0,80 m</strong>, medido com a porta aberta. Uma folha de 80 cm entrega menos que isso depois de descontados o batente e a própria folha.</li>
<li>No sanitário acessível, a porta de eixo vertical abre para fora e tem puxador horizontal interno de pelo menos 0,40 m. A porta de correr também é admitida.</li>
<li>Maçaneta de alavanca, entre 0,80 e 1,10 m do piso.</li>
</ul>
</section>
<section id="lei">
<h2>Quando a acessibilidade é obrigatória</h2>
<p>A Lei Brasileira de Inclusão exige acessibilidade em construção, reforma, ampliação ou mudança de uso de edificações abertas ao público, de uso público ou privadas de uso coletivo (art. 56). A emissão do alvará de funcionamento e do habite-se também depende do atendimento às regras (art. 60).</p>
<p>Na prática, trocar o uso de um imóvel antigo pode acionar a exigência mesmo sem aumentar a área. Confira isso antes de assinar o aluguel do ponto comercial. Veja também <a href="/conteudos/habite-se-como-tirar/">o que o habite-se pede</a>.</p>
</section>
<section id="erros">
<h2>Seis erros que fazem refazer a obra</h2>
<ol>
<li>Calcular a rampa sem os patamares.</li>
<li>Usar inclinação de reforma em prédio novo.</li>
<li>Comprar porta de 80 cm achando que o vão livre será de 80 cm.</li>
<li>Fixar barra em parede leve sem reforço interno.</li>
<li>Colocar lixeira ou trocador dentro da área de transferência.</li>
<li>Deixar um degrau de poucos centímetros no box, na soleira ou na entrada.</li>
</ol>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NBR 9050</h2>
<h3>Qual é a versão atual da NBR 9050?</h3>
<p>A edição de 2020, na versão corrigida de janeiro de 2021.</p>
<h3>Por que o banheiro acessível tem entrada independente?</h3>
<p>Para que a pessoa possa receber ajuda de acompanhante de outro sexo. A quantidade por pavimento depende do uso da edificação.</p>
<h3>Empresa pequena está dispensada?</h3>
<p>O Decreto 9.405/2018 prevê adaptação razoável para micro e pequenas empresas, com limite de custo ligado à receita. O microempreendedor que trabalha em casa ou não atende o público no local é dispensado.</p>
<h3>Quantas vagas reservadas são necessárias?</h3>
<p>A lei prevê 2% do total para pessoas com deficiência, com no mínimo uma vaga.</p>
</section>
""" + fontes([
            ("https://drive.prefeitura.sp.gov.br/cidade/secretarias/upload/NBR9050_20(1).pdf", "ABNT NBR 9050:2020, versão corrigida, cópia da Prefeitura de São Paulo"),
            ("https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13146.htm", "Lei nº 13.146/2015, arts. 47, 56, 57 e 60"),
            ("https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/decreto/d5296.htm", "Decreto nº 5.296/2004"),
            ("https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9405.htm", "Decreto nº 9.405/2018"),
        ]),
        "decision": decisao(
            "Corrija a acessibilidade no papel, antes do piso pronto",
            "Mande as plantas que tiver, com o município, o uso do imóvel e a fase da obra. Rampas, sanitários, portas e percursos são conferidos junto com a estrutura e as instalações, e o relatório da CONFENGE localiza cada ajuste na prancha.",
            REVISAO, "Solicitar proposta de revisão do projeto", "nbr-9050-acessibilidade",
            "Olá, CONFENGE. Li o guia da NBR 9050 e quero revisar um projeto. Município: ___. Uso do imóvel: ___. Fase da obra: ___."),
        "aside": [("/conteudos/habite-se-como-tirar/", "Habite-se: como tirar"), ("/conteudos/alvara-de-construcao-como-tirar/", "Alvará de construção"), ("/conteudos/declividade-terreno-calculo/", "Cálculo de declividade")],
    },
]
