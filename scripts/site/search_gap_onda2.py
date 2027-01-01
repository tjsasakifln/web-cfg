"""Onda 2: custos e orçamento, responsabilidade técnica, SST e documentos de contrato.

Demanda: autocomplete Google pt-BR (CUB, quanto custa construir uma casa,
composição de custo unitário, tabela SINAPI, planilha orçamentária, BDI,
ART CREA, APR, PGR na construção civil, termo de recebimento, termo de
referência). Ver docs/campaigns/2026-12-05-paginas-lacunas-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

ORC = "/quantitativos-orcamento-obras/"
IMG_ORC = "/assets/tool-showcase/orcamento-de-obras.jpg"
ALT_ORC = "Ilustração da ferramenta de orçamento de obras da CONFENGE"
IMG_BDI = "/assets/tool-showcase/calculadora-bdi.jpg"
ALT_BDI = "Ilustração da calculadora de BDI da CONFENGE"
IMG_ETP = "/assets/tool-showcase/gerador-etp.jpg"
ALT_ETP = "Ilustração do gerador de ETP da CONFENGE"
IMG_OG = "/assets/og-confenge.jpg"
SST = "/pgr-documentacao-sst-obras/"
SST_OUTSOURCING = "/terceirizacao-documentacao-sst/"
MTE_NORMAS = (
    "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/"
    "conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/"
    "normas-regulamentadora/normas-regulamentadoras-vigentes/"
)
NR10 = MTE_NORMAS + "norma-regulamentadora-no-10-nr-10"
NR18 = MTE_NORMAS + "NR18atualizada2026I.pdf"
NR33 = MTE_NORMAS + "norma-regulamentadora-no-33-nr-33"
NR35 = MTE_NORMAS + "norma-regulamentadora-no-35-nr-35"

ORC_TOOLS = tools_box(
    "Monte a planilha no",
    [("/ferramentas/orcamento-de-obras/", "orçamento de obras com base SINAPI"), ("/ferramentas/calculadora-bdi/", "calcule o BDI na calculadora")],
)


def decision_orc(heading: str, text: str, cta_id: str, subject: str, extra: str = "") -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta('/ferramentas/orcamento-de-obras/', 'Montar o orçamento da obra', cta_id, primary=True)}</p>
<p>Se o orçamento veio pronto e você quer conferir antes de assinar ou de licitar, a <a href="{ORC}">revisão de quantitativos e orçamento</a> confere quantidades, composições e preços. {extra}{whatsapp_line(subject)}</p>
"""


def decision_sst(heading: str, text: str, cta_id: str, subject: str) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(SST, 'Solicitar a documentação de SST da obra', cta_id, primary=True)}</p>
<p>A <a href="{SST}">documentação de SST para obras</a> da CONFENGE é conduzida por engenheiro civil e de segurança do trabalho, acompanha as fases da obra e se integra ao <a href="/elaboracao-pgr/">PGR da empresa</a>. {whatsapp_line(subject)}</p>
"""


GUIDES = [
    {
        "slug": "cub-custo-unitario-basico",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "CUB: o que é, como consultar e o que fica de fora",
        "h1": "CUB/m²: o que é, como consultar e o que ele não inclui",
        "description": "O CUB do Sinduscon estima o custo do m² pelo projeto-padrão da NBR 12721. Veja como escolher o padrão, onde consultar e os itens que ficam fora do valor.",
        "image": IMG_ORC,
        "image_alt": ALT_ORC,
        "search": "cub custo unitário básico cub m2 sinduscon nbr 12721 r1 pp4 r8 padrão baixo normal alto o que não inclui cub sc cub sp como consultar valor do cub",
        "toc": [("conceito", "O que é o CUB"), ("padroes", "Projetos-padrão"), ("fora", "O que fica de fora"), ("usar", "Como usar")],
        "body": """
<section id="conceito">
<h2>O que é o CUB</h2>
<p>O Custo Unitário Básico da construção, o CUB/m², é calculado todo mês pelos sindicatos da indústria da construção, os Sinduscons, para cada estado. A obrigação vem da Lei 4.591/1964, a lei das incorporações, e a metodologia é a da ABNT NBR 12721. O CUB mede o custo por metro quadrado de projetos-padrão, a partir de lotes de insumos e de mão de obra pesquisados no mercado local.</p>
<p>Ele serve para três coisas: estimar a ordem de grandeza do custo de uma obra no início, reajustar contratos de construção e acompanhar a variação dos custos ao longo do tempo.</p>
</section>
<section id="padroes">
<h2>Escolha o projeto-padrão mais parecido com a obra</h2>
<p>A NBR 12721 define projetos-padrão por tipo e por padrão de acabamento: baixo, normal ou alto. Os mais usados são:</p>
<ul>
<li><strong>R1</strong>: residência unifamiliar.</li>
<li><strong>PP-4</strong>: prédio popular de quatro pavimentos.</li>
<li><strong>R8 e R16</strong>: residenciais multifamiliares de oito e dezesseis pavimentos.</li>
<li><strong>CSL e CAL</strong>: comerciais de salas e lojas ou de andares livres.</li>
<li><strong>GI</strong>: galpão industrial.</li>
</ul>
<p>O Sinduscon do seu estado publica a tabela do mês com o valor de cada projeto-padrão, com e sem desoneração da folha. Em Santa Catarina, por exemplo, a tabela sai no site do Sinduscon da Grande Florianópolis.</p>
</section>
<section id="fora">
<h2>O que o CUB não inclui</h2>
<p>Este é o ponto que mais causa erro de estimativa. Pela NBR 12721, o CUB não considera, entre outros itens:</p>
<ul>
<li>Fundações, submuramentos, paredes-diafragma, tirantes e rebaixamento do lençol freático.</li>
<li>Elevadores e equipamentos como bombas, aquecedores, ar-condicionado, ventilação e exaustão.</li>
<li>Obras complementares: urbanização, piscinas, ajardinamento, muros e playground.</li>
<li>Impostos, taxas e emolumentos, projetos e a remuneração do construtor e do incorporador.</li>
</ul>
<p>Por isso, multiplicar a área pelo CUB dá o custo da edificação-padrão, não o custo da obra pronta.</p>
</section>
<section id="usar">
<h2>Como usar o CUB numa estimativa</h2>
<p>Calcule a área equivalente da obra pela NBR 12721, em que áreas como garagem, varanda e áreas descobertas entram com coeficientes menores do que a área principal. Multiplique pelo CUB do padrão escolhido e some os itens que ficam de fora, estimados à parte. O guia <a href="/conteudos/quanto-custa-construir-casa/">quanto custa construir uma casa</a> faz a conta com um exemplo.</p>
<p>Quando o projeto está definido, a estimativa pelo CUB dá lugar ao orçamento por quantidades e composições, que mostra quanto custa cada serviço e permite comparar propostas item a item.</p>
</section>
""",
        "tools": ORC_TOOLS,
        "decision": decision_orc(
            "Passe da estimativa ao orçamento",
            "Com o projeto em mãos, o orçamento por serviço substitui o CUB e mostra onde o custo está concentrado.",
            "guia-cub-orcamento",
            "o orçamento da sua obra",
        ),
        "aside": [("/conteudos/quanto-custa-construir-casa/", "Quanto custa construir uma casa"), ("/conteudos/tabela-sinapi-como-consultar/", "Tabela SINAPI: como consultar")],
        "tool_backlinks": [],
    },
    {
        "slug": "quanto-custa-construir-casa",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "Quanto custa construir uma casa: como estimar",
        "h1": "Quanto custa construir uma casa: estimativa pelo CUB e pelo orçamento",
        "description": "Faça a conta da sua casa: área equivalente vezes CUB, os itens que o CUB não cobre, a reserva para imprevistos e quando trocar a estimativa por um orçamento detalhado.",
        "image": IMG_ORC,
        "image_alt": ALT_ORC,
        "modified": "2026-12-15",
        "modified_label": "15 de dezembro de 2026",
        "search": "quanto custa construir uma casa custo de construção por m2 casa 100 m2 120 m2 térrea sobrado quanto custa o metro quadrado construir casa estimativa cub orçamento quanto custa projeto de casa preço projeto arquitetônico estrutural elétrico hidrossanitário",
        "toc": [("conta", "A conta em três partes"), ("exemplo", "Exemplo de 120 m²"), ("projeto", "Quanto custa o projeto"), ("variacao", "O que mais muda o custo"), ("orcamento", "Quando orçar")],
        "body": """
<section id="conta">
<h2>A conta em três partes</h2>
<ol>
<li><strong>Edificação</strong>: área equivalente multiplicada pelo CUB do padrão R1, residência unifamiliar, do seu estado.</li>
<li><strong>Itens fora do CUB</strong>: fundações, projetos e aprovações, ligações de água, esgoto e energia, muros, calçadas e paisagismo, equipamentos.</li>
<li><strong>Reserva</strong>: uma margem para imprevistos e mudanças de escolha durante a obra.</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo: casa térrea de 120 m², padrão normal</h2>
<p>Os valores abaixo são ilustrativos, para mostrar a montagem. Use o CUB do mês do seu estado e os custos da sua cidade.</p>
<div class="table-scroll"><table>
<caption>Estimativa ilustrativa, valores em reais</caption>
<thead><tr><th scope="col">Parte</th><th scope="col">Base</th><th scope="col">Valor</th></tr></thead>
<tbody>
<tr><th scope="row">Edificação</th><td>120 m² × CUB de 2.800 por m²</td><td>336.000</td></tr>
<tr><th scope="row">Fundações</th><td>Estimativa para solo comum</td><td>25.000</td></tr>
<tr><th scope="row">Projetos, ART e aprovações</th><td>Arquitetura e complementares</td><td>18.000</td></tr>
<tr><th scope="row">Ligações, muros e calçadas</th><td>Conforme o terreno</td><td>21.000</td></tr>
<tr><th scope="row">Subtotal</th><td></td><td>400.000</td></tr>
<tr><th scope="row">Reserva de 10%</th><td>Imprevistos</td><td>40.000</td></tr>
<tr><th scope="row">Total estimado</th><td></td><td>440.000</td></tr>
</tbody></table></div>
<p>O custo por metro quadrado da casa pronta, neste exemplo, fica perto de 3.670 por m², bem acima do CUB usado na primeira linha. É a diferença que costuma pegar de surpresa quem estima só pela área.</p>
</section>
<section id="projeto">
<h2>Quanto custa o projeto da casa</h2>
<p>Na tabela, a linha de projetos usa um valor ilustrativo de mercado que inclui aprovações. Para a mesma casa térrea de 120 m², os três projetos complementares da CONFENGE custam R$ 2.347,20 em 28 dias e R$ 1.173,60 na primeira contratação, até 31/05/2027. Com o arquitetônico em 90 dias, os quatro somam R$ 4.135,20, com ART ou RRT de cada disciplina:</p>
<div class="table-scroll"><table>
<caption>Projeto da casa de 120 m² em 90 dias, valores em reais</caption>
<thead><tr><th scope="col">Disciplina</th><th scope="col">Preço por m²</th><th scope="col">Valor</th></tr></thead>
<tbody>
<tr><th scope="row">Arquitetônico</th><td>14,90</td><td>1.788,00</td></tr>
<tr><th scope="row">Estrutural e fundações</th><td>8,36</td><td>1.003,20</td></tr>
<tr><th scope="row">Elétrico</th><td>5,60</td><td>672,00</td></tr>
<tr><th scope="row">Hidrossanitário</th><td>5,60</td><td>672,00</td></tr>
<tr><th scope="row">Total</th><td>34,46</td><td>4.135,20</td></tr>
</tbody></table></div>
<p>As taxas e os prazos da prefeitura ficam à parte. Os complementares custam o mesmo de 28 a 90 dias. No arquitetônico, o prazo menor aumenta o valor: em 28 dias, os quatro projetos ficam em R$ 4.729,07. Você pode contratar uma disciplina só e ver o valor para a sua área no <a href="/projetos-prontos/#monte-seu-projeto">simulador de projeto de casa</a>.</p>
</section>
<section id="variacao">
<h2>O que mais muda o custo</h2>
<ul>
<li><strong>Terreno</strong>: declive, aterro, contenções e solo fraco mudam a fundação e podem exigir muro de arrimo.</li>
<li><strong>Forma da casa</strong>: muitos recortes aumentam perímetro de parede, cobertura e esquadrias para a mesma área.</li>
<li><strong>Sobrado ou térrea</strong>: o sobrado economiza terreno e cobertura, mas acrescenta laje, escada e estrutura.</li>
<li><strong>Acabamentos</strong>: pisos, louças, esquadrias e bancadas podem dobrar o custo dessas etapas.</li>
<li><strong>Forma de contratação</strong>: administração própria, empreitada por preço global ou administração por construtora mudam quem assume o risco.</li>
</ul>
</section>
<section id="orcamento">
<h2>Quando trocar a estimativa por um orçamento</h2>
<p>A estimativa pelo CUB serve para decidir se a obra cabe no bolso e no financiamento. Para contratar, você precisa do orçamento por serviço: quantidades tiradas do projeto, custo de cada serviço e o cronograma de desembolso. É ele que permite comparar propostas de construtoras e acompanhar a obra. O guia de <a href="/conteudos/cronograma-fisico-financeiro-obra-privada/">cronograma físico-financeiro de obra privada</a> mostra como o orçamento vira o desembolso de cada mês.</p>
</section>
""",
        "tools": ORC_TOOLS,
        "decision": decision_orc(
            "Orce a sua casa por serviço",
            "Com a planta, o orçamento por serviço mostra o custo de cada etapa e serve de base para comparar construtoras.",
            "guia-custo-casa-orcamento",
            "o custo da sua casa",
            'Se ainda não tem projeto, veja os <a href="/projetos-prontos/">projetos de casa por disciplina</a>. ',
        ),
        "aside": [("/conteudos/cub-custo-unitario-basico/", "CUB: o que é e o que não inclui"), ("/conteudos/cronograma-fisico-financeiro-obra-privada/", "Cronograma físico-financeiro de obra privada")],
        "tool_backlinks": [],
    },
    {
        "slug": "composicao-custo-unitario",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "Composição de custo unitário: como montar com exemplo",
        "h1": "Composição de custo unitário: como montar, com exemplo de alvenaria",
        "description": "Monte uma composição de custo unitário: insumos, coeficientes de consumo e de produtividade, perdas e encargos. Exemplo completo de alvenaria de bloco cerâmico por m².",
        "image": IMG_ORC,
        "image_alt": ALT_ORC,
        "search": "composição de custo unitário montar cpu exemplo coeficiente de produtividade consumo insumos mão de obra encargos alvenaria m2 composição sinapi analítica",
        "toc": [("partes", "As partes da composição"), ("exemplo", "Exemplo de alvenaria"), ("coeficientes", "De onde vêm os coeficientes"), ("erros", "Erros comuns")],
        "body": """
<section id="partes">
<h2>As partes de uma composição</h2>
<p>A composição de custo unitário diz quanto custa executar uma unidade de serviço: um metro quadrado de alvenaria, um metro cúbico de concreto, um ponto de tomada. Ela lista os insumos, cada um com o <strong>coeficiente</strong>, que é a quantidade gasta por unidade de serviço, e o custo unitário do insumo. A soma dos produtos é o custo unitário do serviço.</p>
<ul>
<li><strong>Materiais</strong>: coeficiente de consumo, já com as perdas.</li>
<li><strong>Mão de obra</strong>: coeficiente de produtividade em horas por unidade, com o custo horário já carregado dos encargos sociais.</li>
<li><strong>Equipamentos</strong>: horas produtivas e improdutivas, quando houver.</li>
</ul>
</section>
<section id="exemplo">
<h2>Exemplo: alvenaria de bloco cerâmico 14 × 19 × 39 cm</h2>
<p>Coeficientes e custos ilustrativos, por metro quadrado de parede.</p>
<div class="table-scroll"><table>
<caption>Composição ilustrativa por m², custos em reais</caption>
<thead><tr><th scope="col">Insumo</th><th scope="col">Unidade</th><th scope="col">Coeficiente</th><th scope="col">Custo do insumo</th><th scope="col">Custo por m²</th></tr></thead>
<tbody>
<tr><th scope="row">Bloco cerâmico 14 × 19 × 39</th><td>un</td><td>13,1</td><td>3,20</td><td>41,92</td></tr>
<tr><th scope="row">Argamassa de assentamento</th><td>m³</td><td>0,012</td><td>520,00</td><td>6,24</td></tr>
<tr><th scope="row">Pedreiro, com encargos</th><td>h</td><td>0,80</td><td>32,00</td><td>25,60</td></tr>
<tr><th scope="row">Servente, com encargos</th><td>h</td><td>0,40</td><td>24,00</td><td>9,60</td></tr>
<tr><th scope="row">Custo unitário do serviço</th><td>m²</td><td></td><td></td><td>83,36</td></tr>
</tbody></table></div>
<p>O coeficiente do bloco parte de 12,5 unidades por m², que é o que cabe num metro quadrado com juntas de 1 cm, e acrescenta perdas de quebra e de corte. Num pavimento com 210 m² de alvenaria, o serviço custa 210 × 83,36 = 17.505,60 reais, antes do BDI.</p>
</section>
<section id="coeficientes">
<h2>De onde vêm os coeficientes</h2>
<p>As fontes mais usadas são as composições do SINAPI, que publicam coeficientes e custos por estado, e os apontamentos da própria empresa em obras anteriores. Em obra pública, o ponto de partida é a referência oficial; uma composição própria precisa ser justificada. Em obra privada, os apontamentos de campo são a melhor fonte, porque refletem a equipe e o método reais. A planilha de <a href="/ferramentas/planilhas/obra-indice-produtividade/">produtividade e custo unitário de execução</a> transforma apontamentos em coeficientes.</p>
</section>
<section id="erros">
<h2>Erros comuns</h2>
<ul>
<li>Usar custo horário sem encargos sociais, que podem mais que dobrar o salário-base do horista.</li>
<li>Esquecer as perdas dos materiais ou contá-las duas vezes, no coeficiente e no quantitativo.</li>
<li>Usar produtividade de referência para uma condição de obra muito diferente: altura, acesso, interferências.</li>
<li>Misturar unidade da composição e unidade do quantitativo, como m² de parede com m de comprimento.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Use composições de referência no",
            [("/ferramentas/orcamento-de-obras/", "orçamento de obras"), ("/ferramentas/planilhas/obra-indice-produtividade/", "calcule a produtividade na planilha de custo unitário de execução")],
        ),
        "decision": decision_orc(
            "Monte as composições do seu orçamento",
            "Comece pelos serviços que pesam mais no custo, os da curva ABC, e confira os coeficientes deles com cuidado.",
            "guia-composicao-orcamento",
            "as composições do seu orçamento",
            'Em obra pública, veja também a <a href="/conteudos/composicao-propria-preco-obra-publica/">composição própria em obra pública</a>. ',
        ),
        "aside": [("/conteudos/curva-abc-orcamento-obra/", "Curva ABC do orçamento"), ("/conteudos/tabela-sinapi-como-consultar/", "Tabela SINAPI: como consultar")],
        "tool_backlinks": [],
    },
    {
        "slug": "tabela-sinapi-como-consultar",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "Tabela SINAPI: o que é, como consultar e baixar",
        "h1": "Tabela SINAPI: o que é, como consultar e como usar no orçamento",
        "description": "Onde baixar a tabela SINAPI, como escolher o mês, o estado e o regime de desoneração, a diferença entre insumos e composições e como achar um serviço pelo código.",
        "image": IMG_ORC,
        "image_alt": ALT_ORC,
        "search": "tabela sinapi o que é como consultar baixar sinapi caixa composições insumos código sinapi 2026 sinapi sc desonerado mês de referência como usar orçamento",
        "toc": [("conceito", "O que é o SINAPI"), ("baixar", "Como consultar e baixar"), ("ler", "Como ler a composição"), ("usar", "Como usar no orçamento")],
        "body": """
<section id="conceito">
<h2>O que é o SINAPI</h2>
<p>O Sistema Nacional de Pesquisa de Custos e Índices da Construção Civil é mantido pela Caixa e pelo IBGE. Todo mês ele publica, para cada estado, os custos de insumos pesquisados no mercado e as composições de serviços, com coeficientes de consumo e de produtividade. Em obras e serviços de engenharia contratados com recursos federais, o SINAPI é a referência de custos para edificações; para obras rodoviárias, a referência é o SICRO.</p>
</section>
<section id="baixar">
<h2>Como consultar e baixar</h2>
<ol>
<li>Acesse a página do SINAPI no site da Caixa e vá à área de downloads.</li>
<li>Escolha o estado e o mês de referência, que deve coincidir com a data-base do orçamento.</li>
<li>Escolha o regime: <strong>não desonerado</strong> ou <strong>desonerado</strong>, conforme a contribuição previdenciária da empresa. O guia <a href="/conteudos/sinapi-desonerado-nao-desonerado/">SINAPI desonerado ou não desonerado</a> explica a escolha.</li>
<li>Baixe os relatórios de insumos e de composições. As composições analíticas mostram os coeficientes de cada insumo; as sintéticas mostram só o custo total do serviço.</li>
</ol>
<p>Os cadernos técnicos, publicados junto, descrevem o que cada composição inclui e o critério de quantificação. Leia o caderno antes de usar uma composição pela primeira vez.</p>
</section>
<section id="ler">
<h2>Como ler uma composição</h2>
<p>Cada composição tem código, descrição, unidade e a lista de insumos ou de composições auxiliares, com coeficientes. O custo de mão de obra já vem com encargos sociais, que mudam conforme o regime de desoneração. Composições com origem de custo marcada como atribuída usam custos de outra praça ou estimados, e merecem conferência com cotações locais.</p>
</section>
<section id="usar">
<h2>Como usar no orçamento</h2>
<p>Procure o serviço pela descrição, confira se a unidade e o critério batem com o seu quantitativo, multiplique a quantidade pelo custo unitário e aplique o BDI. Quando nenhuma composição representa o serviço, monte uma <a href="/conteudos/composicao-custo-unitario/">composição de custo unitário</a> própria com insumos do SINAPI e cotações. O <a href="/ferramentas/orcamento-de-obras/">orçamento de obras</a> da CONFENGE já traz composições SINAPI para montar a planilha no navegador.</p>
</section>
""",
        "tools": ORC_TOOLS,
        "decision": decision_orc(
            "Monte a planilha com base SINAPI",
            "Escolha o estado, o mês e o regime e lance os serviços com as composições de referência.",
            "guia-sinapi-orcamento",
            "o seu orçamento",
            'Para escolher entre as bases, veja <a href="/conteudos/sinapi-ou-sicro-obra-publica/">SINAPI ou SICRO</a>. ',
        ),
        "aside": [("/conteudos/sinapi-desonerado-nao-desonerado/", "SINAPI desonerado ou não desonerado"), ("/conteudos/composicao-custo-unitario/", "Composição de custo unitário")],
        "tool_backlinks": [],
    },
    {
        "slug": "planilha-orcamentaria-obra",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "Planilha orçamentária de obra: estrutura e colunas",
        "h1": "Planilha orçamentária de obra: estrutura, colunas e conferência",
        "description": "O que uma planilha orçamentária de obra precisa ter: etapas, itens, códigos, unidades, quantidades, custos, BDI e totais. Veja a estrutura e as conferências antes de enviar.",
        "image": IMG_ORC,
        "image_alt": ALT_ORC,
        "search": "planilha orçamentária de obra modelo estrutura colunas orçamento de obra passo a passo planilha de orçamento construção civil excel itens etapas bdi",
        "toc": [("estrutura", "Estrutura por etapas"), ("colunas", "As colunas"), ("passo", "Passo a passo"), ("conferir", "Conferências")],
        "body": """
<section id="estrutura">
<h2>Organize por etapas</h2>
<p>A planilha orçamentária segue a sequência da obra, agrupada em etapas numeradas: serviços preliminares, movimento de terra, fundações, estrutura, alvenaria, cobertura, instalações, revestimentos, pisos, esquadrias, pintura, serviços complementares e limpeza. Cada etapa tem itens numerados, como 4.1, 4.2. A mesma numeração vai servir ao cronograma e ao acompanhamento da obra.</p>
</section>
<section id="colunas">
<h2>As colunas da planilha</h2>
<div class="table-scroll"><table>
<caption>Colunas usuais de uma planilha orçamentária</caption>
<thead><tr><th scope="col">Coluna</th><th scope="col">O que contém</th></tr></thead>
<tbody>
<tr><th scope="row">Item</th><td>Numeração por etapa</td></tr>
<tr><th scope="row">Código e fonte</th><td>Código da composição e a base: SINAPI, SICRO, própria ou cotação</td></tr>
<tr><th scope="row">Descrição</th><td>Serviço com especificação suficiente para não deixar dúvida</td></tr>
<tr><th scope="row">Unidade</th><td>m, m², m³, kg, un, conforme o critério da composição</td></tr>
<tr><th scope="row">Quantidade</th><td>Tirada do projeto, com memória de cálculo</td></tr>
<tr><th scope="row">Custo unitário</th><td>Da composição, sem BDI</td></tr>
<tr><th scope="row">Custo unitário com BDI</th><td>Custo unitário vezes (1 + BDI)</td></tr>
<tr><th scope="row">Total</th><td>Quantidade vezes o custo unitário com BDI</td></tr>
<tr><th scope="row">Peso</th><td>Participação do item no total, base da curva ABC</td></tr>
</tbody></table></div>
</section>
<section id="passo">
<h2>Passo a passo</h2>
<ol>
<li>Liste os serviços a partir dos projetos e do memorial descritivo.</li>
<li>Levante as quantidades e registre a memória de cálculo de cada uma.</li>
<li>Associe cada serviço a uma composição, de referência ou própria.</li>
<li>Defina a data-base e o regime de encargos.</li>
<li>Calcule o BDI e aplique sobre os custos.</li>
<li>Ordene pela curva ABC e revise os itens que somam a maior parte do valor.</li>
</ol>
<p>Para uma reforma pequena, o guia <a href="/conteudos/planilha-orcamento-reforma-passo-a-passo/">planilha de orçamento de reforma</a> mostra o mesmo raciocínio com três serviços.</p>
</section>
<section id="conferir">
<h2>Conferências antes de enviar</h2>
<ul>
<li>Toda quantidade tem memória de cálculo e bate com o projeto.</li>
<li>As unidades da planilha batem com as unidades das composições.</li>
<li>Nenhum serviço do memorial ficou sem item, e nenhum item aparece duas vezes.</li>
<li>Os itens de maior peso foram conferidos um a um.</li>
<li>O total por etapa faz sentido quando comparado com obras semelhantes.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Monte a planilha no",
            [("/ferramentas/orcamento-de-obras/", "orçamento de obras"), ("/ferramentas/quantitativos-dxf/", "tire quantidades do DXF"), ("/ferramentas/calculadora-bdi/", "calcule o BDI")],
        ),
        "decision": decision_orc(
            "Monte a planilha da sua obra",
            "Comece pelos projetos e pelo memorial e lance as etapas na ferramenta; a curva ABC aparece com os totais.",
            "guia-planilha-orcamentaria",
            "a planilha da sua obra",
        ),
        "aside": [("/conteudos/curva-abc-orcamento-obra/", "Curva ABC do orçamento"), ("/conteudos/documentos-para-levantamento-quantitativos/", "Documentos para levantar quantitativos")],
        "tool_backlinks": [],
    },
    {
        "slug": "bdi-obra-privada",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Custos e orçamento",
        "stage": "antes",
        "title": "BDI em obra privada: o que entra e como calcular",
        "h1": "BDI na construção civil privada: o que entra e como calcular",
        "description": "Calcule o BDI de uma obra privada: administração central, seguros, riscos, despesas financeiras, lucro e tributos, com a fórmula e um exemplo de 23,2% passo a passo.",
        "image": IMG_BDI,
        "image_alt": ALT_BDI,
        "search": "bdi construção civil o que é como calcular bdi obra privada fórmula exemplo benefícios e despesas indiretas construtora lucro presumido simples nacional percentual",
        "toc": [("conceito", "O que é o BDI"), ("formula", "A fórmula"), ("exemplo", "Exemplo passo a passo"), ("privada", "O que muda na obra privada")],
        "body": """
<section id="conceito">
<h2>O que é o BDI</h2>
<p>BDI, Benefícios e Despesas Indiretas, é o percentual aplicado sobre o custo direto da obra para chegar ao valor de venda. O custo direto é o que está nas composições: materiais, mão de obra e equipamentos de cada serviço. O BDI cobre o que não está em nenhum serviço específico: a administração central da empresa, seguros e garantias, riscos, despesas financeiras, os tributos sobre o faturamento e o lucro.</p>
<p>A administração local da obra, como engenheiro, mestre e canteiro, deve ficar no custo direto, em itens próprios da planilha, e não no BDI.</p>
</section>
<section id="formula">
<h2>A fórmula mais usada</h2>
<p>BDI = [(1 + AC + S + R + G) × (1 + DF) × (1 + L) ÷ (1 − I)] − 1</p>
<p>AC é a administração central, S os seguros, R os riscos, G as garantias, DF as despesas financeiras, L o lucro e I os tributos sobre o faturamento. A fórmula vem da prática de obras públicas consolidada pelo TCU e funciona igualmente bem na obra privada, porque trata os tributos como parte do valor de venda.</p>
</section>
<section id="exemplo">
<h2>Exemplo passo a passo</h2>
<p>Empresa no lucro presumido, com ISS de 2,5% sobre o faturamento:</p>
<ul>
<li>AC = 4,0%, S + G = 0,8%, R = 1,0%: 1 + 0,058 = 1,058</li>
<li>DF = 1,2%: 1,058 × 1,012 = 1,0707</li>
<li>L = 8,0%: 1,0707 × 1,08 = 1,1564</li>
<li>I = PIS 0,65% + Cofins 3,0% + ISS 2,5% = 6,15%: 1,1564 ÷ 0,9385 = 1,2321</li>
<li>BDI = 1,2321 − 1 = <strong>23,2%</strong></li>
</ul>
<p>Uma obra com 100 mil reais de custo direto é vendida por cerca de 123,2 mil reais. Repare que o BDI não é a soma das parcelas, que daria 21,15%: os tributos incidem sobre o valor final, inclusive sobre o próprio lucro.</p>
</section>
<section id="privada">
<h2>O que muda na obra privada</h2>
<ul>
<li><strong>Regime tributário</strong>: no Simples Nacional, os tributos federais e o ISS entram pela alíquota efetiva do DAS. No lucro real, PIS e Cofins são não cumulativos e a conta muda.</li>
<li><strong>ISS</strong>: alguns municípios permitem deduzir materiais da base de cálculo, o que reduz a alíquota efetiva.</li>
<li><strong>Forma de contratação</strong>: na administração, a construtora recebe uma taxa sobre os custos; na empreitada por preço global, assume o risco e precisa dele no BDI.</li>
<li><strong>Negociação</strong>: sem tabela oficial, o BDI é decisão da empresa. Conhecer cada parcela mostra onde há margem para negociar e onde não há.</li>
</ul>
<p>Para contratos públicos, com faixas de referência do TCU, veja <a href="/conteudos/bdi-obra-publica/">BDI em obra pública</a>.</p>
</section>
""",
        "tools": tools_box(
            "Faça a conta com as suas parcelas na",
            [("/ferramentas/calculadora-bdi/", "calculadora de BDI"), ("/ferramentas/orcamento-de-obras/", "aplique o resultado no orçamento de obras")],
        ),
        "decision": f"""
<h2>Calcule o BDI da sua empresa</h2>
<p>Lance as parcelas reais da sua empresa e do seu regime tributário e veja o valor de venda resultante.</p>
<p>{cta('/ferramentas/calculadora-bdi/', 'Calcular o BDI', 'guia-bdi-privado-calculadora', primary=True)}</p>
<p>Para conferir o orçamento completo antes de fechar uma proposta, a <a href="{ORC}">revisão de quantitativos e orçamento</a> confere custos diretos, BDI e totais. {whatsapp_line('o BDI da sua obra')}</p>
""",
        "aside": [("/conteudos/bdi-obra-publica/", "BDI em obra pública pela fórmula do TCU"), ("/conteudos/planilha-orcamentaria-obra/", "Planilha orçamentária de obra")],
        "tool_backlinks": [("ferramentas/calculadora-bdi/index.html", "Orçamento de obra privada? Veja <a href=\"/conteudos/bdi-obra-privada/\">o que entra no BDI da construção civil privada</a>.")],
    },
    {
        "slug": "art-crea-o-que-e",
        "bridge": "projetos",
        "theme": "Responsabilidade técnica",
        "stage": "antes",
        "title": "ART do CREA: o que é, quando emitir e diferença da RRT",
        "h1": "ART do CREA: o que é, quando é obrigatória e a diferença da RRT",
        "description": "Para que serve a Anotação de Responsabilidade Técnica, quando ela é obrigatória, os tipos de ART, quem emite e paga, e a diferença entre ART do CREA e RRT do CAU.",
        "image": IMG_OG,
        "image_alt": "CONFENGE: guia sobre ART do CREA",
        "search": "art crea o que é anotação de responsabilidade técnica quando é obrigatória art de obra art de projeto rrt cau diferença quem paga a art como emitir art de reforma",
        "toc": [("conceito", "O que é a ART"), ("quando", "Quando é obrigatória"), ("rrt", "ART, RRT e TRT"), ("conferir", "Como conferir")],
        "body": """
<section id="conceito">
<h2>O que é a ART</h2>
<p>A Anotação de Responsabilidade Técnica é o registro, no CREA, de que um engenheiro ou agrônomo é o responsável técnico por uma obra ou serviço. Ela foi instituída pela Lei 6.496/1977 e é regulamentada por resolução do Confea. A ART identifica o profissional, o contratante, o local, a atividade e o valor do contrato, e define quem responde tecnicamente pelo que foi feito.</p>
</section>
<section id="quando">
<h2>Quando a ART é obrigatória</h2>
<p>Todo contrato de execução de obra ou de prestação de serviço de engenharia, escrito ou verbal, está sujeito à ART. Na prática, ela é pedida em:</p>
<ul>
<li>Projetos estrutural, elétrico, hidrossanitário e demais projetos de engenharia.</li>
<li>Execução e direção de obra, inclusive reformas com mudança estrutural, elétrica ou hidráulica.</li>
<li>Laudos, perícias, vistorias, inspeções e avaliações.</li>
<li>Documentos de segurança do trabalho, como o PGR de obra.</li>
</ul>
<p>Prefeituras, condomínios, bancos e seguradoras costumam exigir a ART antes de aprovar um projeto, liberar uma reforma ou financiar uma obra.</p>
</section>
<section id="rrt">
<h2>ART, RRT e TRT</h2>
<p>Cada conselho tem o seu registro. Engenheiros emitem <strong>ART</strong> no CREA. Arquitetos e urbanistas emitem <strong>RRT</strong>, Registro de Responsabilidade Técnica, no CAU, conforme a Lei 12.378/2010. Técnicos industriais emitem <strong>TRT</strong> no CFT. Para o contratante, o efeito é o mesmo: o documento identifica o responsável técnico pela atividade dentro das atribuições da profissão dele.</p>
<p>Há ART de obra ou serviço, para um contrato específico, ART de cargo ou função, para o profissional com vínculo numa empresa, e ART múltipla, que agrupa serviços de rotina num período.</p>
</section>
<section id="conferir">
<h2>Como conferir uma ART</h2>
<p>Peça o número da ART e consulte no site do CREA do estado. Confira se o nome do profissional, a atividade, o endereço da obra e o contratante batem com o seu caso, e se a ART está registrada e paga. A taxa é recolhida ao CREA conforme a tabela de valores do contrato; quem paga é definido entre as partes, mas a emissão é do profissional.</p>
</section>
""",
        "tools": "",
        "decision": f"""
<h2>Contrate o projeto ou o laudo com ART</h2>
<p>Todos os projetos, laudos e documentos técnicos da CONFENGE são entregues com a ART do profissional responsável.</p>
<p>{cta('/projetos/', 'Ver projetos de engenharia', 'guia-art-projetos', primary=True)}</p>
<p>Para laudos e vistorias, veja a <a href="/inspecao-diagnostico-edificacoes/">inspeção e diagnóstico de edificações</a>. O guia <a href="/conteudos/como-contratar-engenheiro/">como contratar um engenheiro</a> mostra o que pedir na proposta. {whatsapp_line('o seu projeto')}</p>
""",
        "aside": [("/conteudos/laudo-tecnico-engenharia/", "Laudo técnico de engenharia"), ("/conteudos/laudo-de-reforma/", "Laudo de reforma, ART e NBR 16280")],
        "tool_backlinks": [],
    },
    {
        "slug": "apr-analise-preliminar-de-risco",
        "bridge": "pgr-documentacao-sst-obras",
        "theme": "Segurança do trabalho",
        "stage": "durante",
        "title": "APR: análise preliminar de risco na obra, com modelo",
        "h1": "APR na obra: análise preliminar de risco passo a passo, com modelo",
        "description": "Monte a APR de uma tarefa da obra: etapas, perigos, riscos, medidas de controle e responsáveis. Veja um modelo preenchido para trabalho em altura e quando a APR é exigida.",
        "image": IMG_OG,
        "image_alt": "CONFENGE: guia de análise preliminar de risco",
        "modified": "2026-12-06",
        "modified_label": "6 de dezembro de 2026",
        "citations": [NR35, NR18, NR33, NR10],
        "search": "apr análise preliminar de risco modelo exemplo obra construção civil fazer apr trabalho em altura permissão de trabalho nr 35 nr 18 preenchida",
        "toc": [("conceito", "O que é a APR"), ("passos", "Como montar"), ("modelo", "Modelo preenchido"), ("quando", "Quando é exigida")],
        "body": f"""
<section id="conceito">
<h2>O que é a APR</h2>
<p>A Análise Preliminar de Risco é feita antes de uma tarefa para identificar o que pode dar errado e definir medidas de prevenção. Quem planeja a tarefa precisa ouvir a equipe e conferir as condições no local. A APR detalha os riscos da tarefa e não substitui o PGR da obra.</p>
</section>
<section id="passos">
<h2>Como montar a APR</h2>
<ol>
<li>Descreva a tarefa, o local, a data e a equipe.</li>
<li>Divida a tarefa em etapas, na ordem em que serão executadas.</li>
<li>Para cada etapa, liste os perigos: altura, eletricidade, carga suspensa, ferramenta de corte, espaço confinado.</li>
<li>Descreva o risco: o que pode acontecer e com quem.</li>
<li>Defina as medidas de controle, primeiro as coletivas, depois as administrativas e por último os EPIs.</li>
<li>Indique o responsável por cada medida e confira tudo antes de começar.</li>
</ol>
</section>
<section id="modelo">
<h2>Modelo preenchido: instalação de rufo na platibanda</h2>
<div class="table-scroll"><table>
<caption>APR ilustrativa de trabalho em altura</caption>
<thead><tr><th scope="col">Etapa</th><th scope="col">Perigo</th><th scope="col">Risco</th><th scope="col">Medidas de controle</th></tr></thead>
<tbody>
<tr><th scope="row">Acesso temporário à cobertura por escada portátil de encosto</th><td>Altura</td><td>Queda da escada</td><td>Prever apoio estável e impedir deslocamento. Conferir se a escada ultrapassa o nível superior em pelo menos 1 m e manter três pontos de contato na subida e na descida.</td></tr>
<tr><th scope="row">Trabalho junto à borda</th><td>Altura</td><td>Queda da cobertura</td><td>Conferir a proteção coletiva de borda prevista em projeto. Se a análise exigir proteção individual complementar, usar o sistema e a ancoragem definidos. Isolar e sinalizar a área abaixo.</td></tr>
<tr><th scope="row">Corte manual da chapa</th><td>Ferramenta de corte</td><td>Corte e projeção de partículas</td><td>Tesoura adequada à chapa, luvas compatíveis com o risco de corte e proteção dos olhos.</td></tr>
<tr><th scope="row">Içamento do material</th><td>Carga suspensa</td><td>Queda de material sobre pessoas</td><td>Meio de içamento compatível com a carga e a operação planejada. Área isolada e sinalizada, sem pessoas sob a carga.</td></tr>
</tbody></table></div>
<p>O exemplo mostra como registrar as medidas. Para a tarefa real, confira as condições do local e indique quem verifica cada medida antes de autorizar o trabalho.</p>
</section>
<section id="quando">
<h2>Quando a APR é exigida</h2>
<p>A <a href="{NR35}">NR-35</a> exige análise de risco para as atividades de trabalho em altura que ela abrange. Nas rotineiras, a análise pode constar do procedimento operacional. Nas não rotineiras, a autorização prévia passa pela Permissão de Trabalho. Em obras, a <a href="{NR18}">NR-18</a> exige proteção coletiva onde há risco de queda e trata da proteção no perímetro da edificação. A <a href="{NR33}">NR-33</a> exige Permissão de Entrada e Trabalho em espaços confinados, e a <a href="{NR10}">NR-10</a> trata da análise de risco nos serviços em eletricidade.</p>
<p>Quando a dificuldade é controlar versões e pendências de várias APRs, veja como <a href="{SST_OUTSOURCING}#fila-documental">organizar a fila de documentos de SST</a>. Mesmo com apoio remoto na documentação, a obra precisa conferir as condições no local.</p>
</section>
""",
        "tools": "",
        "decision": decision_sst(
            "Organize a documentação de SST da obra",
            "A APR funciona quando a obra tem PGR atualizado, com os riscos de cada fase reconhecidos e as medidas definidas.",
            "guia-apr-sst",
            "a segurança da sua obra",
        ),
        "aside": [("/conteudos/pgr-construcao-civil-nr-18/", "PGR na construção civil pela NR-18"), ("/conteudos/art-crea-o-que-e/", "ART do CREA: o que é")],
        "tool_backlinks": [],
    },
    {
        "slug": "pgr-construcao-civil-nr-18",
        "bridge": "pgr-documentacao-sst-obras",
        "theme": "Segurança do trabalho",
        "stage": "antes",
        "title": "PGR na construção civil: o que a NR-18 exige",
        "h1": "PGR na construção civil: o que a NR-18 exige e quem pode elaborar",
        "description": "O PGR substituiu o PCMAT nas obras. Veja os documentos que a NR-18 exige no PGR do canteiro, quem pode elaborá-lo e como mantê-lo atualizado em cada fase.",
        "image": IMG_OG,
        "image_alt": "CONFENGE: guia de PGR na construção civil",
        "search": "pgr construção civil nr 18 pcmat substituído pgr obra quem pode elaborar profissional legalmente habilitado 7 metros 10 trabalhadores projeto área de vivência proteção coletiva",
        "toc": [("mudanca", "Do PCMAT ao PGR"), ("o-que-contem", "O que o PGR da obra contém"), ("quem", "Quem pode elaborar"), ("atualizar", "Manter atualizado")],
        "body": """
<section id="mudanca">
<h2>Do PCMAT ao PGR</h2>
<p>Com a revisão da NR-18, o Programa de Gerenciamento de Riscos passou a ser o documento de SST do canteiro de obras, no lugar do antigo PCMAT. O PGR da obra segue a estrutura geral da NR-01, com inventário de riscos e plano de ação, e acrescenta os documentos específicos que a NR-18 exige para a construção.</p>
</section>
<section id="o-que-contem">
<h2>O que o PGR da obra precisa conter</h2>
<p>Além do inventário de riscos e do plano de ação da NR-01, a NR-18 pede:</p>
<ul>
<li>Projeto da área de vivência do canteiro e das frentes de trabalho.</li>
<li>Projeto elétrico das instalações temporárias.</li>
<li>Projetos dos sistemas de proteção coletiva.</li>
<li>Projetos dos sistemas de proteção individual contra quedas, quando aplicáveis.</li>
<li>Relação dos EPIs com as especificações técnicas, de acordo com os riscos.</li>
</ul>
<p>Os projetos são elaborados por profissional legalmente habilitado e acompanhados de ART.</p>
</section>
<section id="quem">
<h2>Quem pode elaborar o PGR da obra</h2>
<p>Em regra, o PGR da obra é elaborado por profissional legalmente habilitado em segurança do trabalho. A NR-18 abre uma exceção: em canteiros com até 7 metros de altura e no máximo 10 trabalhadores, as duas condições juntas, o PGR pode ser elaborado por profissional qualificado em segurança do trabalho. Em todos os casos, a implementação é responsabilidade da organização.</p>
</section>
<section id="atualizar">
<h2>Mantenha o PGR acompanhando a obra</h2>
<p>A obra muda a cada fase: escavação, estrutura, alvenaria, fachada, acabamentos. Cada fase traz riscos novos, como escoramento, trabalho em altura, andaimes, içamento de cargas. O PGR precisa ser revisto quando a fase muda, quando entra um método construtivo novo ou quando ocorre um acidente. Um PGR feito no início e nunca revisto deixa de representar a obra e perde a função de proteger quem trabalha nela.</p>
</section>
""",
        "tools": "",
        "decision": decision_sst(
            "Elabore o PGR da sua obra",
            "Informe o tipo de obra, a fase atual, a altura, o número de trabalhadores e os documentos que já existem.",
            "guia-pgr-obra-sst",
            "o PGR da sua obra",
        ),
        "aside": [("/conteudos/pgr-obrigatorio/", "Quando o PGR é obrigatório pela NR-1"), ("/conteudos/apr-analise-preliminar-de-risco/", "APR na obra, com modelo"), ("/revisao-atualizacao-pgr/", "Revisão e atualização de PGR")],
        "tool_backlinks": [],
    },
    {
        "slug": "termo-recebimento-provisorio-definitivo-obra",
        "bridge": "acompanhamento-contratos-obras",
        "theme": "Contratos de obras",
        "stage": "durante",
        "title": "Recebimento provisório e definitivo de obra na Lei 14.133",
        "search_title": "Recebimento provisório e definitivo de obra na Lei 14.133",
        "h1": "Termo de recebimento provisório e definitivo de obra pela Lei 14.133",
        "description": "Quem assina o recebimento provisório e o definitivo de uma obra pública, o que cada termo comprova, onde estão os prazos e o que a construtora deve preparar para a entrega.",
        "image": IMG_OG,
        "image_alt": "CONFENGE: guia de recebimento de obra pública",
        "search": "termo de recebimento provisório definitivo obra lei 14133 art 140 prazo recebimento de obra pública modelo comissão fiscal garantia 5 anos solidez as built",
        "toc": [("dois", "Os dois recebimentos"), ("prazos", "Onde estão os prazos"), ("preparar", "O que preparar"), ("depois", "Depois do recebimento")],
        "body": """
<section id="dois">
<h2>Os dois recebimentos</h2>
<p>O art. 140 da Lei 14.133/2021 divide o recebimento de obras e serviços em duas etapas:</p>
<ul>
<li><strong>Provisório</strong>: feito pelo responsável pelo acompanhamento e pela fiscalização do contrato, mediante termo detalhado, quando verificado o cumprimento das exigências de caráter técnico.</li>
<li><strong>Definitivo</strong>: feito por servidor ou comissão designada pela autoridade competente, mediante termo detalhado que comprove o atendimento das exigências contratuais.</li>
</ul>
<p>O objeto pode ser rejeitado, no todo ou em parte, quando estiver em desacordo com o contrato. O recebimento não exclui a responsabilidade civil pela solidez e segurança da obra nem a ético-profissional.</p>
</section>
<section id="prazos">
<h2>Onde estão os prazos</h2>
<p>Diferentemente da Lei 8.666/1993, que fixava prazos de 15 dias para o provisório e de até 90 dias para o definitivo, a Lei 14.133 remete os prazos e métodos ao regulamento ou ao contrato (art. 140, § 3º). Leia o contrato e o regulamento do órgão contratante: são eles que dizem em quantos dias o fiscal e a comissão precisam se manifestar depois da comunicação de conclusão.</p>
<p>Em obras, o contratado responde objetivamente pela solidez e segurança dos materiais e serviços por prazo mínimo de 5 anos depois do recebimento definitivo, e o edital pode fixar prazo maior (art. 140, § 6º).</p>
</section>
<section id="preparar">
<h2>O que a construtora deve preparar</h2>
<ol>
<li>Comunicação formal de conclusão, protocolada, com a data.</li>
<li>Projetos como construídos, os as built, e o manual de uso e manutenção quando previstos.</li>
<li>Resultados de ensaios e testes exigidos no contrato.</li>
<li>Termos de garantia de equipamentos, notas e certificados.</li>
<li>Lista de pendências apontadas na vistoria e a comprovação de que foram resolvidas.</li>
</ol>
<p>A comunicação protocolada marca o início da contagem do prazo previsto no contrato. Sem ela, a obra pode ficar meses em uso sem recebimento formal.</p>
</section>
<section id="depois">
<h2>Depois do recebimento definitivo</h2>
<p>O recebimento definitivo é a base para a liberação da garantia contratual e o encerramento do contrato. Pendências que dependem da Administração, como aditivos não formalizados ou pleitos em análise, devem ser registradas antes, porque depois do encerramento ficam mais difíceis de discutir.</p>
</section>
""",
        "tools": "",
        "decision": f"""
<h2>Organize o encerramento do contrato</h2>
<p>O recebimento é o momento de conferir o que ficou pendente: quantidades executadas, aditivos, prazos e pleitos.</p>
<p>{cta('/acompanhamento-contratos-obras/', 'Ver acompanhamento de contratos', 'guia-recebimento-acompanhamento', primary=True)}</p>
<p>O <a href="/acompanhamento-contratos-obras/">acompanhamento de contratos de obras públicas</a> organiza a documentação durante a execução e prepara a entrega. Se ainda há reequilíbrio a discutir, veja <a href="/conteudos/reequilibrio-antes-da-prorrogacao-contrato/">prazo para pedir reequilíbrio</a>. {whatsapp_line('o encerramento do seu contrato')}</p>
""",
        "aside": [("/conteudos/reequilibrio-antes-da-prorrogacao-contrato/", "Prazo para pedir reequilíbrio"), ("/conteudos/seguro-garantia-execucao-contrato-publico/", "Seguro-garantia de execução")],
        "tool_backlinks": [],
    },
    {
        "slug": "termo-de-referencia-projeto-basico-obra",
        "bridge": "lei-14133-obras",
        "theme": "Contratos de obras",
        "stage": "antes",
        "title": "Termo de referência ou projeto básico em obras: diferença",
        "search_title": "Termo de referência ou projeto básico em obras: diferença",
        "h1": "Termo de referência ou projeto básico: qual usar em obras e serviços de engenharia",
        "description": "Na Lei 14.133, obras usam projeto básico e bens e serviços usam termo de referência. Veja o que cada um contém, onde entra o ETP e como fica o serviço comum de engenharia.",
        "image": IMG_ETP,
        "image_alt": ALT_ETP,
        "search": "termo de referência obras lei 14133 projeto básico diferença serviço comum de engenharia etp estudo técnico preliminar anteprojeto o que contém modelo",
        "toc": [("diferenca", "A diferença"), ("o-que-contem", "O que cada um contém"), ("etp", "Onde entra o ETP"), ("erros", "Erros comuns")],
        "body": """
<section id="diferenca">
<h2>Projeto básico para obras, termo de referência para bens e serviços</h2>
<p>A Lei 14.133/2021 define o <strong>termo de referência</strong> como o documento necessário para a contratação de bens e serviços (art. 6º, XXIII) e o <strong>projeto básico</strong> como o conjunto de elementos necessários para caracterizar a obra ou o serviço de engenharia (art. 6º, XXV). Na contratação integrada, o ponto de partida é o anteprojeto. Para serviços comuns de engenharia, muitos órgãos usam o termo de referência, conforme o regulamento de cada ente. O que não pode faltar, em qualquer caso, é a definição precisa do objeto.</p>
</section>
<section id="o-que-contem">
<h2>O que cada um contém</h2>
<div class="table-scroll"><table>
<caption>Conteúdo resumido dos dois documentos</caption>
<thead><tr><th scope="col">Projeto básico</th><th scope="col">Termo de referência</th></tr></thead>
<tbody>
<tr><td>Desenvolvimento da solução escolhida, com levantamentos e estudos</td><td>Definição do objeto, quantitativos e prazo</td></tr>
<tr><td>Soluções técnicas detalhadas para evitar reformulações durante a execução</td><td>Fundamentação, com referência ao ETP</td></tr>
<tr><td>Identificação de serviços, materiais e equipamentos</td><td>Descrição da solução e requisitos da contratação</td></tr>
<tr><td>Orçamento detalhado com quantitativos e custos unitários</td><td>Modelo de execução e de gestão do contrato</td></tr>
<tr><td>Subsídios para o plano de licitação e a gestão da obra</td><td>Critérios de recebimento, de seleção e estimativa de valor</td></tr>
</tbody></table></div>
</section>
<section id="etp">
<h2>Onde entra o ETP</h2>
<p>Os dois documentos vêm depois do Estudo Técnico Preliminar, que demonstra a necessidade, compara as soluções possíveis e justifica a escolhida (art. 18). O ETP define a solução; o projeto básico ou o termo de referência a detalham para a licitação. Um ETP bem feito evita o problema mais caro: licitar uma solução que não atende à necessidade.</p>
</section>
<section id="erros">
<h2>Erros comuns</h2>
<ul>
<li>Licitar obra com "projeto básico" que é só um croqui, sem levantamentos nem orçamento detalhado.</li>
<li>Copiar termo de referência de outro órgão sem adaptar quantidades e condições locais.</li>
<li>Orçamento sem data-base, sem fonte ou sem memória de cálculo das quantidades.</li>
<li>Critério de medição ausente ou diferente entre o projeto e a planilha.</li>
</ul>
<p>Esses erros aparecem depois como aditivos, pleitos e atrasos. O guia sobre <a href="/conteudos/projeto-basico-incompleto-obra-publica/">projeto básico incompleto</a> mostra as consequências na execução.</p>
</section>
""",
        "tools": tools_box(
            "Estruture o estudo antes do projeto no",
            [("/ferramentas/gerador-etp/", "gerador de ETP pela Lei 14.133")],
        ),
        "decision": f"""
<h2>Comece pelo estudo técnico preliminar</h2>
<p>Monte o ETP com a necessidade, as alternativas e a solução escolhida; ele orienta o projeto básico ou o termo de referência.</p>
<p>{cta('/ferramentas/gerador-etp/', 'Montar o ETP', 'guia-tr-projeto-basico-etp', primary=True)}</p>
<p>Para entender a lei aplicada a obras, veja <a href="/lei-14133-obras/">Lei 14.133 em obras</a>. Se o projeto ou o orçamento do edital precisam de revisão técnica, a <a href="/revisao-tecnica-projetos-engenharia/">revisão técnica de projetos</a> e a <a href="/auditoria-orcamento-licitacao/">auditoria de orçamento</a> conferem antes da licitação. {whatsapp_line('o seu projeto básico')}</p>
""",
        "aside": [("/conteudos/projeto-basico-incompleto-obra-publica/", "Projeto básico incompleto em obra pública"), ("/conteudos/contratacao-integrada-semi-integrada-obra/", "Contratação integrada e semi-integrada")],
        "tool_backlinks": [("ferramentas/gerador-etp/index.html", "Depois do ETP, vem o projeto básico ou o termo de referência. Veja <a href=\"/conteudos/termo-de-referencia-projeto-basico-obra/\">qual usar em obras</a>.")],
    },
]
