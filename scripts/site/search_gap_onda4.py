"""Onda 4: instalações hidráulicas, drenagem, elétrica e climatização.

Demanda: autocomplete Google pt-BR (caixa d'água, calha, vazão, fórmula de
Manning, cálculo luminotécnico, BTU, carta psicrométrica, queda de tensão).
Ver docs/campaigns/2026-12-05-paginas-lacunas-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

HIDRO = "/projeto-hidrossanitario/"
ELET = "/projeto-eletrico/"
INST = "/projetos/instalacoes/"
INFRA = "/projetos/infraestrutura/"
COMPL = "/projetos-complementares-engenharia/"


def decision(heading: str, text: str, tool_href: str, tool_label: str, cta_id: str, service_html: str, subject: str) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(tool_href, tool_label, cta_id, primary=True)}</p>
<p>{service_html} {whatsapp_line(subject)}</p>
"""


GUIDES = [
    {
        "slug": "dimensionamento-caixa-dagua",
        "bridge": "projeto-hidrossanitario",
        "theme": "Instalações prediais",
        "stage": "antes",
        "title": "Caixa d'água: como calcular o tamanho para a casa",
        "h1": "Qual o tamanho da caixa d'água: cálculo pelo consumo e pela autonomia",
        "description": "Calcule a caixa d'água da casa: pessoas por quarto, consumo por pessoa, dias de autonomia e a divisão entre reservatório inferior e superior. Exemplo para 3 quartos.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de dimensionamento de caixa d'água",
        "search": "caixa d'água tamanho como calcular dimensionamento reservatório de água casa 3 quartos litros por pessoa consumo per capita autonomia reservatório inferior superior quantos litros",
        "toc": [("conta", "A conta"), ("exemplo", "Exemplo para 3 quartos"), ("predio", "Em prédios"), ("instalar", "Cuidados na instalação")],
        "body": """
<section id="conta">
<h2>A conta em três passos</h2>
<ol>
<li><strong>Pessoas</strong>: na falta de dado melhor, é usual considerar duas pessoas por quarto.</li>
<li><strong>Consumo diário</strong>: pessoas vezes o consumo por pessoa. Em residências, referências de projeto costumam ficar entre 150 e 200 litros por pessoa por dia, conforme o padrão da casa e a região.</li>
<li><strong>Autonomia</strong>: quantos dias a casa deve funcionar sem abastecimento. Onde falta água com frequência, a autonomia é maior. O projeto hidrossanitário define o valor conforme a NBR 5626 e as exigências da concessionária local.</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo: casa de 3 quartos</h2>
<ul>
<li>Pessoas: 3 quartos × 2 = 6 pessoas.</li>
<li>Consumo diário: 6 × 150 = 900 litros.</li>
<li>Autonomia de 2 dias: 900 × 2 = 1.800 litros.</li>
<li>Caixa comercial imediatamente acima: <strong>2.000 litros</strong>.</li>
</ul>
<p>Se a casa tem piscina, irrigação de jardim ou hidromassagem, some esses consumos à parte. Se o volume ficar grande para a laje, divida entre duas caixas interligadas ou entre um reservatório inferior e um superior.</p>
</section>
<section id="predio">
<h2>Em prédios: reservatório inferior e superior</h2>
<p>Em edifícios, o volume total costuma ser dividido entre um reservatório inferior, abastecido pela rede pública, e um superior, abastecido por bombas, com proporções definidas no projeto. A reserva técnica de incêndio, quando exigida pelo Corpo de Bombeiros, é somada ao volume de consumo e não pode ser usada no dia a dia.</p>
</section>
<section id="instalar">
<h2>Cuidados na instalação</h2>
<ul>
<li>Confira se a laje ou a estrutura suporta o peso: cada 1.000 litros pesam cerca de 1 tonelada.</li>
<li>Instale a caixa com tampa vedada, extravasor com tela e acesso para limpeza.</li>
<li>A altura da caixa em relação aos pontos de uso define a pressão. Chuveiros no pavimento logo abaixo da caixa podem ficar com pouca pressão.</li>
<li>Limpe e desinfete a caixa periodicamente, conforme a orientação da vigilância sanitária local.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Faça a conta com os seus dados na",
            [("/ferramentas/planilhas/reservatorio-consumo/", "planilha de reservatório predial por consumo e autonomia"), ("/ferramentas/planilhas/pressao-hidrostatica/", "confira a pressão nos pontos com a planilha de pressão hidrostática")],
        ),
        "decision": decision(
            "Calcule o reservatório da sua obra",
            "Informe pessoas, consumo e autonomia e veja o volume e a divisão entre reservatórios.",
            "/ferramentas/planilhas/reservatorio-consumo/", "Calcular o reservatório", "guia-caixa-dagua-planilha",
            f'O <a href="{HIDRO}">projeto hidrossanitário</a> da CONFENGE dimensiona reservatórios, rede de água fria e quente, esgoto e águas pluviais, com ART.',
            "o projeto hidráulico da sua obra",
        ),
        "aside": [("/conteudos/vazao-tubulacao-calculo/", "Como calcular a vazão em tubulação"), ("/conteudos/calha-telhado-dimensionamento/", "Dimensionamento de calhas pela NBR 10844")],
        "tool_backlinks": [],
    },
    {
        "slug": "calha-telhado-dimensionamento",
        "bridge": "projeto-hidrossanitario",
        "theme": "Instalações prediais",
        "stage": "antes",
        "title": "Calha de telhado: dimensionamento pela NBR 10844",
        "h1": "Dimensionamento de calha e condutor pela NBR 10844, com exemplo",
        "description": "Calcule a vazão da calha do telhado: área de contribuição com a inclinação, intensidade de chuva e Q = I × A ÷ 60. Exemplo com números e o diâmetro mínimo do condutor de descida.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de dimensionamento de calhas",
        "search": "calha telhado dimensionamento nbr 10844 como calcular calha área de contribuição intensidade pluviométrica vazão condutor de descida 70 mm águas pluviais tamanho da calha",
        "toc": [("area", "Área de contribuição"), ("vazao", "Vazão de projeto"), ("exemplo", "Exemplo"), ("calha", "Calha e condutores")],
        "body": """
<section id="area">
<h2>Área de contribuição</h2>
<p>A chuva cai inclinada por causa do vento, então a área que contribui para a calha não é só a projeção horizontal do telhado. Para uma superfície inclinada, a NBR 10844 usa A = (a + h ÷ 2) × b, em que a é a projeção horizontal da água do telhado, h é a altura da cumeeira em relação à calha e b é o comprimento da calha.</p>
</section>
<section id="vazao">
<h2>Vazão de projeto</h2>
<p>A vazão é Q = I × A ÷ 60, com Q em litros por minuto, I em milímetros por hora e A em metros quadrados. A intensidade pluviométrica I depende da cidade, da duração da chuva e do período de retorno. A NBR 10844 traz tabelas para cidades brasileiras e recomenda períodos de retorno conforme o tipo de área: coberturas e terraços pedem período maior que as áreas em que um empoçamento é tolerável.</p>
</section>
<section id="exemplo">
<h2>Exemplo</h2>
<p>Uma água de telhado com projeção horizontal a = 5 m, altura h = 1,5 m e comprimento da calha b = 10 m. Intensidade de 150 mm/h, valor ilustrativo; use a da sua cidade.</p>
<ul>
<li>A = (5 + 1,5 ÷ 2) × 10 = 57,5 m²</li>
<li>Q = 150 × 57,5 ÷ 60 = <strong>143,75 L/min</strong></li>
</ul>
<p>Com essa vazão, a seção da calha é escolhida pela capacidade de escoamento, calculada pela fórmula de Manning com a declividade da calha, e os condutores de descida são dimensionados pelos ábacos da norma.</p>
</section>
<section id="calha">
<h2>Calha e condutores</h2>
<ul>
<li>A declividade da calha deve ser uniforme e no mínimo a indicada na norma para o material, para não empoçar.</li>
<li>O diâmetro interno mínimo do condutor de descida de seção circular é de 70 mm.</li>
<li>Calhas longas pedem mais de uma saída. Distribuir os condutores reduz a seção da calha.</li>
<li>Prefira saídas com funil e grelha para evitar entupimento por folhas.</li>
<li>Os condutores horizontais e as caixas de areia completam o sistema até o destino da água: sarjeta, rede pública ou reservatório de aproveitamento.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Calcule a vazão e confira a seção na",
            [("/ferramentas/planilhas/drenagem-metodo-racional/", "planilha de vazão pelo método racional"), ("/ferramentas/planilhas/canal-retangular/", "verifique a calha retangular por Manning")],
        ),
        "decision": decision(
            "Dimensione as águas pluviais da obra",
            "Comece pela área de contribuição de cada água do telhado e pela intensidade de chuva da sua cidade.",
            "/ferramentas/planilhas/canal-retangular/", "Verificar a calha por Manning", "guia-calha-planilha",
            f'O <a href="{HIDRO}">projeto hidrossanitário</a> inclui o sistema de águas pluviais, com calhas, condutores e destino da água.',
            "as águas pluviais da sua obra",
        ),
        "aside": [("/conteudos/formula-de-manning-exemplo/", "Fórmula de Manning com exemplo"), ("/conteudos/dimensionamento-caixa-dagua/", "Tamanho da caixa d'água")],
        "tool_backlinks": [],
    },
    {
        "slug": "vazao-tubulacao-calculo",
        "bridge": "projeto-hidrossanitario",
        "theme": "Instalações prediais",
        "stage": "antes",
        "title": "Vazão em tubulação: como calcular com velocidade e diâmetro",
        "search_title": "Vazão em tubulação: como calcular com velocidade e diâmetro",
        "h1": "Como calcular a vazão de água em uma tubulação",
        "description": "Calcule a vazão com Q = V × A, a velocidade a partir da vazão, meça a vazão de uma torneira com balde e cronômetro e veja por que o diâmetro interno muda a conta.",
        "image": "/assets/tool-showcase/rede-de-agua.jpg",
        "image_alt": "Ilustração do simulador de rede de água da CONFENGE",
        "search": "vazão tubulação como calcular fórmula q=v×a velocidade da água no cano diâmetro litros por segundo m3/h vazão de cano 25 mm 32 mm medir vazão balde perda de carga",
        "toc": [("formula", "A fórmula"), ("exemplo", "Exemplos"), ("medir", "Medir na prática"), ("perda", "Pressão e perda de carga")],
        "body": """
<section id="formula">
<h2>A fórmula da vazão</h2>
<p>Vazão é o volume que passa por uma seção num intervalo de tempo: Q = V × A, em que V é a velocidade média da água e A é a área interna do tubo, 3,1416 × D² ÷ 4. Com V em m/s e A em m², Q sai em m³/s. Multiplique por 1.000 para litros por segundo ou por 3.600 para m³/h.</p>
<p>Use sempre o diâmetro interno. Um tubo de PVC soldável de 25 mm, por exemplo, tem diâmetro interno próximo de 21,6 mm, e a diferença muda a área em mais de 25%.</p>
</section>
<section id="exemplo">
<h2>Exemplos</h2>
<ul>
<li><strong>Vazão a partir da velocidade</strong>: tubo com 21,6 mm internos e velocidade de 2 m/s. A = 3,1416 × 0,0216² ÷ 4 = 0,000366 m². Q = 2 × 0,000366 = 0,000733 m³/s = <strong>0,73 L/s</strong>, ou 2,6 m³/h.</li>
<li><strong>Velocidade a partir da vazão</strong>: 1,0 L/s no mesmo tubo. V = 0,001 ÷ 0,000366 = 2,7 m/s. A NBR 5626 limita a velocidade da água fria em 3 m/s, para reduzir ruído e golpe de aríete.</li>
</ul>
</section>
<section id="medir">
<h2>Como medir a vazão na prática</h2>
<p>Abra a torneira totalmente, encha um balde de volume conhecido e cronometre. Um balde de 10 litros cheio em 25 segundos indica 10 ÷ 25 = 0,4 L/s, ou 24 litros por minuto. Repita três vezes e use a média. Para um chuveiro, use um balde grande e meça a vazão com o registro todo aberto.</p>
</section>
<section id="perda">
<h2>Pressão e perda de carga</h2>
<p>A vazão que chega a um ponto depende da pressão disponível e das perdas ao longo do caminho: atrito nos tubos e perdas em conexões e registros. Quanto maior a velocidade, maior a perda. Por isso, aumentar a bitola resolve muitos casos de pouca vazão em chuveiros e torneiras distantes da caixa d'água. A perda de carga é calculada pelas fórmulas de Hazen-Williams ou de Darcy-Weisbach.</p>
</section>
""",
        "tools": tools_box(
            "Faça as contas na",
            [("/ferramentas/planilhas/velocidade-tubulacao/", "planilha de velocidade em tubulação circular"), ("/ferramentas/planilhas/perda-hazen-williams/", "calcule a perda de carga por Hazen-Williams"), ("/ferramentas/rede-de-agua/", "simule a rede inteira no simulador de rede de água")],
        ),
        "decision": decision(
            "Calcule a velocidade na sua tubulação",
            "Informe a vazão e o diâmetro interno e veja a velocidade e se ela está dentro do limite.",
            "/ferramentas/planilhas/velocidade-tubulacao/", "Calcular a velocidade", "guia-vazao-planilha",
            f'O <a href="{HIDRO}">projeto hidrossanitário</a> dimensiona a rede para que todos os pontos tenham vazão e pressão adequadas.',
            "a hidráulica da sua obra",
        ),
        "aside": [("/conteudos/formula-de-manning-exemplo/", "Fórmula de Manning com exemplo"), ("/conteudos/dimensionamento-caixa-dagua/", "Tamanho da caixa d'água")],
        "tool_backlinks": [],
    },
    {
        "slug": "formula-de-manning-exemplo",
        "bridge": "projetos-infraestrutura",
        "theme": "Drenagem e saneamento",
        "stage": "antes",
        "title": "Fórmula de Manning: como calcular a vazão, com exemplo",
        "h1": "Fórmula de Manning: vazão em canais e tubos, com exemplo resolvido",
        "description": "Aplique a fórmula de Manning passo a passo: área molhada, perímetro, raio hidráulico, coeficiente n e declividade. Exemplo de canal retangular e valores usuais de n.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia da fórmula de Manning",
        "search": "fórmula de manning como calcular vazão canal retangular raio hidráulico coeficiente de rugosidade n concreto pvc tubo seção plena galeria exemplo resolvido declividade",
        "toc": [("formula", "A fórmula"), ("exemplo", "Exemplo de canal"), ("n", "Valores de n"), ("tubos", "Tubos e galerias")],
        "body": """
<section id="formula">
<h2>A fórmula</h2>
<p>Para escoamento uniforme em conduto livre, a fórmula de Manning em unidades do SI é Q = (1 ÷ n) × A × R<sup>2/3</sup> × S<sup>1/2</sup>.</p>
<ul>
<li>Q: vazão, em m³/s.</li>
<li>n: coeficiente de rugosidade de Manning, que depende do material.</li>
<li>A: área molhada, em m².</li>
<li>R: raio hidráulico, A ÷ P, em que P é o perímetro molhado, em m.</li>
<li>S: declividade do fundo, em m/m.</li>
</ul>
</section>
<section id="exemplo">
<h2>Exemplo: canal retangular de concreto</h2>
<p>Largura de 1,0 m, lâmina d'água de 0,5 m, declividade de 0,2% e n = 0,015.</p>
<ul>
<li>A = 1,0 × 0,5 = 0,50 m²</li>
<li>P = 1,0 + 2 × 0,5 = 2,0 m</li>
<li>R = 0,50 ÷ 2,0 = 0,25 m, e R<sup>2/3</sup> = 0,397</li>
<li>S = 0,002, e S<sup>1/2</sup> = 0,0447</li>
<li>Q = (1 ÷ 0,015) × 0,50 × 0,397 × 0,0447 = <strong>0,59 m³/s</strong>, ou 590 L/s</li>
</ul>
<p>A velocidade média é V = Q ÷ A = 1,18 m/s. Confira se ela fica entre o mínimo que evita depósito de sedimentos e o máximo que o revestimento suporta sem erosão.</p>
</section>
<section id="n">
<h2>Valores usuais de n</h2>
<div class="table-scroll"><table>
<caption>Coeficientes de Manning de referência</caption>
<thead><tr><th scope="col">Material</th><th scope="col">n</th></tr></thead>
<tbody>
<tr><th scope="row">PVC e PEAD</th><td>0,009 a 0,011</td></tr>
<tr><th scope="row">Concreto liso, tubo pré-moldado</th><td>0,012 a 0,014</td></tr>
<tr><th scope="row">Concreto moldado no local</th><td>0,014 a 0,017</td></tr>
<tr><th scope="row">Canal em terra limpo</th><td>0,022 a 0,030</td></tr>
<tr><th scope="row">Canal com vegetação ou pedras</th><td>0,030 a 0,050</td></tr>
</tbody></table></div>
<p>Use o valor do manual ou da norma adotada pelo órgão que vai aprovar o projeto, quando houver.</p>
</section>
<section id="tubos">
<h2>Tubos e galerias circulares</h2>
<p>Num tubo circular parcialmente cheio, a área e o perímetro dependem da lâmina. A seção plena é o ponto de partida; em drenagem e esgoto, é comum limitar a lâmina a uma fração do diâmetro para manter ventilação e folga. Curiosamente, a vazão máxima de um tubo circular acontece um pouco antes da seção plena, quando o perímetro molhado ainda não inclui o topo.</p>
</section>
""",
        "tools": tools_box(
            "Faça a conta do seu caso na",
            [("/ferramentas/planilhas/canal-retangular/", "planilha de canal retangular por Manning"), ("/ferramentas/planilhas/galeria-manning/", "verifique a galeria circular a seção plena e com lâmina de 2/3")],
        ),
        "decision": decision(
            "Calcule o seu canal ou galeria",
            "Informe a seção, o material e a declividade e veja a vazão e a velocidade.",
            "/ferramentas/planilhas/canal-retangular/", "Calcular por Manning", "guia-manning-planilha",
            f'Os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE incluem drenagem urbana, galerias e canais, com memorial e ART.',
            "a drenagem da sua obra",
        ),
        "aside": [("/conteudos/calha-telhado-dimensionamento/", "Calha de telhado pela NBR 10844"), ("/conteudos/vazao-tubulacao-calculo/", "Vazão em tubulação")],
        "tool_backlinks": [],
    },
    {
        "slug": "calculo-luminotecnico",
        "bridge": "projeto-eletrico",
        "theme": "Instalações prediais",
        "stage": "antes",
        "title": "Cálculo luminotécnico pelo método dos lúmens, com exemplo",
        "search_title": "Cálculo luminotécnico pelo método dos lúmens, com exemplo",
        "h1": "Cálculo luminotécnico pelo método dos lúmens: quantas luminárias usar",
        "description": "Calcule quantas luminárias um ambiente precisa: iluminância da NBR ISO/CIE 8995-1, fluxo luminoso, fator de utilização e de manutenção. Exemplo de escritório de 30 m².",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de cálculo luminotécnico",
        "search": "cálculo luminotécnico método dos lúmens quantas luminárias lux por ambiente nbr iso cie 8995-1 iluminância escritório 500 lux fator de utilização fator de manutenção fórmula",
        "toc": [("formula", "A fórmula"), ("lux", "Iluminância por ambiente"), ("exemplo", "Exemplo"), ("distribuir", "Distribuir as luminárias")],
        "body": """
<section id="formula">
<h2>A fórmula do método dos lúmens</h2>
<p>N = (E × A) ÷ (F × FU × FM)</p>
<ul>
<li>N: número de luminárias.</li>
<li>E: iluminância média desejada, em lux.</li>
<li>A: área do ambiente, em m².</li>
<li>F: fluxo luminoso de cada luminária, em lúmens, do catálogo do fabricante.</li>
<li>FU: fator de utilização, que depende da luminária, das dimensões do ambiente e das refletâncias de teto, paredes e piso.</li>
<li>FM: fator de manutenção, que considera a queda de fluxo com o tempo e a sujeira.</li>
</ul>
</section>
<section id="lux">
<h2>Quanta luz cada ambiente precisa</h2>
<p>A ABNT NBR ISO/CIE 8995-1 fixa a iluminância mantida por tipo de tarefa. Para escrita, digitação, leitura e processamento de dados em escritórios, o valor é de 500 lux. Circulações pedem bem menos, e tarefas de precisão pedem mais. Consulte a tabela da norma para o ambiente e a tarefa do seu projeto.</p>
</section>
<section id="exemplo">
<h2>Exemplo: escritório de 6 × 5 m</h2>
<ul>
<li>E = 500 lux, A = 30 m²</li>
<li>Luminária LED com F = 4.000 lm</li>
<li>FU = 0,60, para ambiente de teto claro e luminária de distribuição direta</li>
<li>FM = 0,80</li>
<li>N = (500 × 30) ÷ (4.000 × 0,60 × 0,80) = 15.000 ÷ 1.920 = 7,8, ou seja, <strong>8 luminárias</strong></li>
</ul>
<p>Com 8 luminárias, a iluminância média calculada fica em 8 × 1.920 ÷ 30 = 512 lux.</p>
</section>
<section id="distribuir">
<h2>Distribua as luminárias de forma uniforme</h2>
<p>Num ambiente de 6 × 5 m, 8 luminárias ficam bem em 2 fileiras de 4, ou em 4 × 2 conforme a posição das mesas. A distância até a parede costuma ser metade do espaçamento entre luminárias. Evite colocar luminárias em posição que gere reflexo nas telas. O método dos lúmens dá a média; para conferir a uniformidade e o ofuscamento, use simulação ponto a ponto em software de iluminação.</p>
</section>
""",
        "tools": tools_box(
            "Faça a conta do seu ambiente na",
            [("/ferramentas/planilhas/iluminacao-metodo-lumens/", "planilha de estimativa de luminárias pelo método dos lúmens")],
        ),
        "decision": decision(
            "Calcule a iluminação do seu ambiente",
            "Informe a área, a iluminância e os dados da luminária e veja o número de luminárias e a iluminância resultante.",
            "/ferramentas/planilhas/iluminacao-metodo-lumens/", "Calcular as luminárias", "guia-luminotecnico-planilha",
            f'O <a href="{ELET}">projeto elétrico</a> da CONFENGE inclui o cálculo luminotécnico, os circuitos e os quadros, com ART.',
            "a iluminação do seu projeto",
        ),
        "aside": [("/conteudos/queda-de-tensao-calculo/", "Queda de tensão pela NBR 5410"), ("/conteudos/btu-ar-condicionado-por-m2/", "Quantos BTUs para cada ambiente")],
        "tool_backlinks": [],
    },
    {
        "slug": "btu-ar-condicionado-por-m2",
        "bridge": "projetos-complementares-engenharia",
        "theme": "Climatização",
        "stage": "antes",
        "title": "BTU do ar-condicionado: quantos BTUs por m²",
        "h1": "Quantos BTUs de ar-condicionado por m²: a regra prática e quando ela falha",
        "description": "Estime os BTUs do ar-condicionado pela área, pessoas, sol e equipamentos, veja um exemplo para quarto de 12 m² e quando é preciso calcular a carga térmica de verdade.",
        "image": "/assets/tool-showcase/conforto-termico.jpg",
        "image_alt": "Ilustração da ferramenta de conforto térmico da CONFENGE",
        "search": "btu ar condicionado por m2 quantos btus para quarto 12m2 sala 20m2 cálculo de btu tabela 9000 12000 18000 sol da tarde pessoas carga térmica tr kw",
        "toc": [("regra", "A regra prática"), ("exemplo", "Exemplos"), ("falha", "Quando a regra falha"), ("unidades", "BTU, TR e kW")],
        "body": """
<section id="regra">
<h2>A regra prática</h2>
<p>A estimativa mais divulgada para ambientes residenciais é:</p>
<ul>
<li>600 BTU/h por m² em ambientes sem sol direto à tarde, ou 800 BTU/h por m² com sol da tarde.</li>
<li>Mais 600 BTU/h para cada pessoa além da primeira.</li>
<li>Mais 600 BTU/h para cada equipamento que gera calor, como televisor ou computador.</li>
</ul>
<p>Some tudo e escolha o aparelho de capacidade imediatamente acima: 7.000, 9.000, 12.000, 18.000, 24.000 BTU/h.</p>
</section>
<section id="exemplo">
<h2>Exemplos</h2>
<ul>
<li><strong>Quarto de 12 m², sem sol da tarde, 2 pessoas</strong>: 12 × 600 + 600 = 7.800 BTU/h, aparelho de 9.000 BTU/h.</li>
<li><strong>Sala de 20 m², com sol da tarde, 4 pessoas e um televisor</strong>: 20 × 800 + 3 × 600 + 600 = 18.400 BTU/h, aparelho de 24.000 BTU/h, ou de 18.000 se a fachada tiver proteção solar.</li>
</ul>
</section>
<section id="falha">
<h2>Quando a regra prática falha</h2>
<p>A regra serve para quartos e salas comuns. Ela erra quando o ambiente foge do padrão: grandes áreas de vidro, cobertura sem isolamento, pé-direito alto, cozinha, muitos equipamentos, lojas, escritórios com muitas pessoas, salas de servidores. Nesses casos, calcule a carga térmica considerando insolação por fachada, transmissão por paredes e cobertura, ocupação, iluminação, equipamentos e ar externo de renovação. Um aparelho superdimensionado liga e desliga demais e desumidifica mal; um subdimensionado não alcança a temperatura nos dias quentes.</p>
</section>
<section id="unidades">
<h2>BTU/h, TR e kW</h2>
<p>1 TR, tonelada de refrigeração, equivale a 12.000 BTU/h ou 3,517 kW. Um aparelho de 9.000 BTU/h tem capacidade de cerca de 2,6 kW de refrigeração. O consumo elétrico é menor que a capacidade, na proporção do coeficiente de eficiência do aparelho, informado na etiqueta.</p>
</section>
""",
        "tools": tools_box(
            "Para ir além da regra prática, use a",
            [("/ferramentas/planilhas/hvac-carga-estimativa/", "planilha de estimativa preliminar de carga térmica"), ("/ferramentas/planilhas/hvac-vazao-ar-sensivel/", "calcule a vazão de ar para a carga sensível")],
        ),
        "decision": decision(
            "Estime a carga térmica do ambiente",
            "Informe área, ocupação, iluminação, equipamentos e insolação e veja a carga em BTU/h e kW.",
            "/ferramentas/planilhas/hvac-carga-estimativa/", "Estimar a carga térmica", "guia-btu-planilha",
            f'Para climatização de escritórios, lojas e prédios, os <a href="{COMPL}">projetos complementares de engenharia</a> da CONFENGE incluem o cálculo de carga térmica e o projeto de climatização.',
            "a climatização do seu projeto",
        ),
        "aside": [("/conteudos/carta-psicrometrica-como-ler/", "Como ler a carta psicrométrica"), ("/conteudos/calculo-luminotecnico/", "Cálculo luminotécnico")],
        "tool_backlinks": [],
    },
    {
        "slug": "carta-psicrometrica-como-ler",
        "bridge": "projetos-complementares-engenharia",
        "theme": "Climatização",
        "stage": "antes",
        "title": "Carta psicrométrica: como ler, com exemplo de orvalho",
        "h1": "Como ler a carta psicrométrica: umidade, ponto de orvalho e entalpia",
        "description": "Leia a carta psicrométrica passo a passo: bulbo seco, bulbo úmido, umidade relativa e absoluta, ponto de orvalho e entalpia. Exemplo a 25 °C e 60% e como evitar condensação.",
        "image": "/assets/tool-showcase/calculadora-psicrometrica.jpg",
        "image_alt": "Ilustração da calculadora psicrométrica da CONFENGE",
        "search": "carta psicrométrica como ler diagrama psicrométrico ponto de orvalho umidade relativa absoluta bulbo seco bulbo úmido entalpia condensação exemplo ar condicionado",
        "toc": [("eixos", "As grandezas da carta"), ("ler", "Como ler um ponto"), ("orvalho", "Ponto de orvalho"), ("uso", "Para que serve")],
        "body": """
<section id="eixos">
<h2>As grandezas da carta</h2>
<ul>
<li><strong>Temperatura de bulbo seco</strong>: a do termômetro comum, no eixo horizontal.</li>
<li><strong>Umidade absoluta</strong>, ou razão de umidade: gramas de vapor por quilo de ar seco, no eixo vertical à direita.</li>
<li><strong>Umidade relativa</strong>: curvas que sobem da esquerda para a direita; a curva de 100% é a de saturação.</li>
<li><strong>Temperatura de bulbo úmido</strong>: retas inclinadas que descem para a direita.</li>
<li><strong>Entalpia</strong>: energia do ar úmido, lida numa escala inclinada.</li>
<li><strong>Volume específico</strong>: retas mais íngremes, em m³ por kg de ar seco.</li>
</ul>
<p>Duas grandezas independentes definem o estado do ar; todas as outras são lidas a partir do ponto.</p>
</section>
<section id="ler">
<h2>Como ler um ponto</h2>
<p>Ar a 25 °C e 60% de umidade relativa: suba pela linha de 25 °C até a curva de 60%. Desse ponto, siga na horizontal para a direita e leia a umidade absoluta, cerca de 12 g de vapor por kg de ar seco ao nível do mar. Siga a reta de bulbo úmido até a curva de saturação para ler a temperatura de bulbo úmido, perto de 19,5 °C.</p>
</section>
<section id="orvalho">
<h2>Ponto de orvalho e condensação</h2>
<p>A partir do mesmo ponto, siga na horizontal para a esquerda até a curva de saturação: a temperatura ali é o ponto de orvalho, cerca de 16,7 °C. Qualquer superfície mais fria que isso, como uma parede externa no inverno, uma tubulação de água gelada ou um duto sem isolamento, vai condensar umidade desse ar. É a explicação física do mofo em cantos frios e do gotejamento de dutos.</p>
</section>
<section id="uso">
<h2>Para que serve</h2>
<p>Na climatização, a carta mostra o que o equipamento faz com o ar: resfriar sem mudar a umidade absoluta é andar na horizontal para a esquerda; desumidificar é descer. A diferença de entalpia entre a entrada e a saída da serpentina, vezes a vazão de ar, dá a capacidade de refrigeração. Em edificações, ela explica e ajuda a resolver problemas de condensação em paredes, forros e janelas.</p>
</section>
""",
        "tools": tools_box(
            "Calcule as propriedades do ar sem ler a carta na",
            [("/ferramentas/calculadora-psicrometrica/", "calculadora psicrométrica e de condensação"), ("/ferramentas/conforto-termico/", "avalie o conforto com PMV e PPD")],
        ),
        "decision": decision(
            "Calcule o ponto de orvalho do seu ambiente",
            "Informe temperatura e umidade e veja todas as propriedades do ar e o risco de condensação numa superfície.",
            "/ferramentas/calculadora-psicrometrica/", "Abrir a calculadora psicrométrica", "guia-psicrometria-ferramenta",
            f'Para climatização e problemas de condensação em edificações, os <a href="{COMPL}">projetos complementares</a> e a <a href="/inspecao-diagnostico-edificacoes/">inspeção de edificações</a> da CONFENGE tratam a causa.',
            "o seu projeto de climatização",
        ),
        "aside": [("/conteudos/umidade-na-parede/", "Umidade na parede: condensação ou infiltração"), ("/conteudos/btu-ar-condicionado-por-m2/", "Quantos BTUs por m²")],
        "tool_backlinks": [],
    },
    {
        "slug": "queda-de-tensao-calculo",
        "bridge": "projeto-eletrico",
        "theme": "Instalações prediais",
        "stage": "antes",
        "title": "Queda de tensão: cálculo e limites da NBR 5410",
        "h1": "Como calcular a queda de tensão e os limites da NBR 5410",
        "description": "Calcule a queda de tensão em circuito monofásico e trifásico, veja os limites da NBR 5410 e um exemplo de chuveiro a 20 m comparando cabos de 4 e 6 mm².",
        "image": "/assets/tool-showcase/diagrama-unifilar.jpg",
        "image_alt": "Ilustração do editor de diagrama unifilar da CONFENGE",
        "search": "queda de tensão cálculo nbr 5410 limite 4% 5% 7% fórmula monofásico trifásico bitola do cabo distância chuveiro motor seção do condutor resistividade cobre",
        "toc": [("limites", "Limites da NBR 5410"), ("formulas", "As fórmulas"), ("exemplo", "Exemplo"), ("resolver", "Como reduzir")],
        "body": """
<section id="limites">
<h2>Limites da NBR 5410</h2>
<p>A NBR 5410 limita a queda de tensão entre a origem da instalação e qualquer ponto de utilização. Para instalações alimentadas diretamente pela rede de baixa tensão da distribuidora, o limite é de 5% a partir do ponto de entrega. Para instalações com subestação ou transformador próprio, ou com gerador próprio, o limite é de 7%. Em qualquer caso, a queda nos circuitos terminais não pode passar de 4%.</p>
</section>
<section id="formulas">
<h2>As fórmulas simplificadas</h2>
<p>Desprezando a reatância, adequado para cabos de seção pequena:</p>
<ul>
<li>Monofásico ou bifásico: Vq = 2 × r × L × I ÷ S</li>
<li>Trifásico equilibrado: Vq = 1,732 × r × L × I ÷ S</li>
</ul>
<p>Vq é a queda de tensão em volts e r é a resistividade do cobre, cerca de 0,0172 ohm·mm²/m a 20 °C e maior na temperatura de operação; L é o comprimento do circuito em metros; I é a corrente em ampères; S é a seção do condutor em mm². A queda percentual é Vq dividido pela tensão do circuito.</p>
</section>
<section id="exemplo">
<h2>Exemplo: chuveiro a 20 m do quadro</h2>
<p>Chuveiro de 5.500 W em 220 V: I = 5.500 ÷ 220 = 25 A.</p>
<ul>
<li>Cabo de 4 mm²: Vq = 2 × 0,0172 × 20 × 25 ÷ 4 = 4,3 V, ou 1,95%.</li>
<li>Cabo de 6 mm²: Vq = 2 × 0,0172 × 20 × 25 ÷ 6 = 2,9 V, ou 1,30%.</li>
</ul>
<p>Os dois atendem ao limite de 4% do circuito terminal, mas a queda total soma o trecho do medidor ao quadro. Lembre que a seção também precisa atender à capacidade de condução de corrente e à proteção do circuito: a queda de tensão é uma das verificações, não a única.</p>
</section>
<section id="resolver">
<h2>Como reduzir a queda de tensão</h2>
<ul>
<li>Aumentar a seção dos condutores.</li>
<li>Encurtar o circuito, aproximando o quadro das cargas.</li>
<li>Dividir cargas grandes em circuitos separados.</li>
<li>Em cargas trifásicas, equilibrar as fases.</li>
</ul>
<p>Queda de tensão excessiva aparece como chuveiro que esquenta pouco, motores que aquecem e partem com dificuldade e lâmpadas que piscam quando uma carga grande liga.</p>
</section>
""",
        "tools": tools_box(
            "Faça a conta do seu circuito na",
            [("/ferramentas/planilhas/eletrica-queda-tensao-monofasica/", "planilha de queda de tensão monofásica"), ("/ferramentas/planilhas/eletrica-queda-tensao-trifasica/", "calcule o circuito trifásico na planilha"), ("/ferramentas/diagrama-unifilar/", "desenhe o diagrama unifilar")],
        ),
        "decision": decision(
            "Calcule a queda de tensão do seu circuito",
            "Informe potência, tensão, comprimento e seção e veja a queda em volts e em porcentagem.",
            "/ferramentas/planilhas/eletrica-queda-tensao-monofasica/", "Calcular a queda de tensão", "guia-queda-tensao-planilha",
            f'O <a href="{ELET}">projeto elétrico</a> da CONFENGE dimensiona condutores, proteções e quadros pela NBR 5410, com ART.',
            "a instalação elétrica da sua obra",
        ),
        "aside": [("/conteudos/calculo-luminotecnico/", "Cálculo luminotécnico"), ("/conteudos/art-crea-o-que-e/", "ART do CREA: o que é")],
        "tool_backlinks": [],
    },
]
