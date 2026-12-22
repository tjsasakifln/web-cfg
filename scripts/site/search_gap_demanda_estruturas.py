"""Guias de 22/12/2026: tipos de laje, laje nervurada, sapata, junta de dilatação e as built.

Ver docs/seo/2026-12-22-temas-vidiq-ubersuggest.md.
"""

from __future__ import annotations

from search_gap_demanda_pecas import COMUM, decisao, figura, fontes, meio, tabela

CONCRETO = "/projeto-estrutural-concreto-armado/#contato-projetos"
FUNDACOES = "/projeto-de-fundacoes/#contato-projetos"
INSPECAO = "/inspecao-diagnostico-edificacoes/#contato-inspecao"
UNESP_LAJES = "https://wwwp.feb.unesp.br/pbastos/concreto1/Lajes.pdf"
CBIC = "https://cbic.org.br/wp-content/uploads/2026/04/index.pdf"
NOTA_6118 = ("As contas são exemplos demonstrativos. Os limites da NBR 6118 seguem a edição de 2023; a Emenda 1, de março de 2026, "
             "integra a verificação do projeto.")
OBRA = {**COMUM, "journey": "obra"}

GUIDES = [
    {
        **OBRA,
        "slug": "tipos-de-laje",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas",
        "stage": "antes",
        "reason": "Laje pré-moldada tem 18,1 mil buscas mensais no Ubersuggest Brasil com dificuldade 11 e 'tipos de laje', 2,4 mil com dificuldade 9; no vidIQ, 'laje' tem procura muito alta. Compara cargas de maciça e treliçada nas vigas e leva ao projeto estrutural.",
        "title": "Tipos de laje: qual usar e quanto pesa",
        "h1": "Tipos de laje: maciça, treliçada, nervurada e alveolar, e o efeito de cada uma nas vigas",
        "description": "Compare laje maciça, treliçada, nervurada e alveolar por vão, peso e espessura. Veja por que a laje mais leve pode carregar mais algumas vigas.",
        "image": "/assets/guias/tipos-de-laje.jpg",
        "image_alt": "Cortes comparados das lajes maciça, treliçada, nervurada e alveolar",
        "search": "tipos de laje laje maciça laje treliçada laje pré moldada laje nervurada laje alveolar qual a melhor laje espessura mínima peso vão isopor eps cerâmica",
        "toc": [("tipos", "Quadro comparativo"), ("vigas", "O efeito nas vigas"), ("espessura", "Espessura mínima"), ("escolha", "Como escolher"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="tipos">
<h2>Os quatro tipos de laje mais usados</h2>
<p><strong>Os tipos de laje mais usados em edificações são a maciça, a treliçada (pré-moldada), a nervurada e a alveolar protendida.</strong> O vão, a carga e as paredes apoiadas sobre a laje orientam a escolha. O preço por metro quadrado é só uma parte da conta, porque cada tipo entrega o peso às vigas de um jeito diferente.</p>
{figura("tipos-de-laje", "Quatro cortes lado a lado: maciça, treliçada com enchimento, nervurada e alveolar", "Cortes sem escala. A posição do concreto e do aço muda o peso, o vão e a direção em que a laje trabalha.")}
{tabela("Comparação dos tipos de laje", ["Tipo", "Onde costuma funcionar bem", "Peso próprio de referência", "Atenção no projeto"], [
    ("Maciça", "Vãos de 3 a 7 m apoiados nos quatro lados, balanços e formas irregulares", "3,0 kN/m² com 12 cm", "Fôrma e escoramento em toda a área"),
    ("Treliçada com EPS", "Casas e prédios baixos, com vãos em uma direção", "1,5 kN/m² com 12 cm", "Paredes sobre a laje, contraflecha e escoras"),
    ("Nervurada", "Vãos maiores, até cerca de 12 m", "2,8 kN/m² com 25 cm", "Mesa, eletrodutos e furos nas nervuras"),
    ("Alveolar protendida", "Galpões, garagens e lojas com repetição", "3,2 kN/m² com painel de 12 cm e capa, 16 cm no total", "Acesso de guindaste e apoio dos painéis"),
])}
<p>Os pesos variam por fabricante e altura. No catálogo, leia sempre a coluna do peso <strong>com a capa</strong>, que é o que chega à estrutura.</p>
</section>
<section id="vigas">
<h2>A laje mais leve pode carregar mais a viga</h2>
<p>Este é o detalhe que passa despercebido quando a obra troca de laje depois do projeto pronto. Veja um cômodo de 4 × 5 m, com as duas lajes de 12 cm, revestimentos de 1,01 kN/m² e uso residencial de 1,5 kN/m².</p>
{tabela("Mesmo cômodo, duas lajes", ["Verificação", "Maciça", "Treliçada com EPS"], [
    ("Peso próprio", "3,00 kN/m²", "1,46 kN/m²"),
    ("Carga total", "5,51 kN/m²", "3,97 kN/m²"),
    ("Como descarrega", "Nas quatro vigas", "Nas duas vigas de 5 m"),
    ("Carga nas vigas de 5 m", "6,61 kN/m", "<strong>7,94 kN/m</strong>"),
    ("Carga nas vigas de 4 m", "5,51 kN/m", "Quase nula"),
])}
<p>A treliçada pesa 28% menos no total, e mesmo assim coloca <strong>20% mais carga</strong> nas vigas de 5 m. A maciça reparte o peso entre os quatro lados; as vigotas levam tudo para os dois lados em que se apoiam. Se as vigas foram dimensionadas para a primeira situação, a troca exige novo cálculo, e girar as vigotas muda o resultado outra vez.</p>
<p>O caminho inverso também cobra: em um pavimento de 100 m², passar da treliçada para a maciça de mesma altura acrescenta quase <strong>16 toneladas</strong> a pilares e fundações.</p>
{meio("Está pensando em trocar o tipo de laje ou ainda vai definir?", CONCRETO, "Peça o projeto estrutural da laje", "tipos-de-laje")}
</section>
<section id="espessura">
<h2>Espessura mínima da laje maciça</h2>
{tabela("Mínimos da NBR 6118, item 13.2.4.1", ["Uso", "Espessura mínima"], [
    ("Cobertura que não esteja em balanço", "7 cm"),
    ("Piso que não esteja em balanço", "8 cm"),
    ("Laje em balanço", "10 cm"),
    ("Veículos com peso total de até 30 kN", "10 cm"),
    ("Veículos com peso total acima de 30 kN", "12 cm"),
])}
<p>Esses valores são o piso da norma. A espessura final sai da verificação de flecha, vibração e resistência. Sobre alvenaria, o limite de flecha é duplo: vão/500 <strong>e</strong> no máximo 10 mm depois que a parede é construída. Muita laje que resiste à carga é reprovada nesse ponto, e o sinal aparece como fissura na parede do andar de cima. Se isso já acontece no seu prédio, veja o que uma <a href="/conteudos/trinca-na-parede/">trinca na parede</a> pode indicar.</p>
</section>
<section id="escolha">
<h2>Como escolher a laje em cinco perguntas</h2>
<ol>
<li><strong>Qual é o menor vão?</strong> Até uns 5 m há concorrência entre maciça e treliçada; em vãos maiores, a nervurada ganha espaço.</li>
<li><strong>Existe parede apoiada no meio da laje?</strong> A posição e o peso dela entram no cálculo e podem pedir reforço ou outra direção de vigotas.</li>
<li><strong>Há balanço, sacada ou recorte?</strong> A maciça se adapta melhor e permite a armadura superior contínua.</li>
<li><strong>Por onde passam as instalações?</strong> Tubos de esgoto não cabem na capa da laje; o caminho deles precisa ser resolvido antes da concretagem.</li>
<li><strong>O que o canteiro consegue executar?</strong> Fôrma, escora, guindaste e prazo mudam o custo real.</li>
</ol>
<p>Compare as alternativas pelo conjunto de laje, vigas, pilares, fundação e fôrma. A <a href="/conteudos/taxa-de-aco-concreto-armado/">taxa de aço por metro cúbico</a> ajuda a checar se um quantitativo está coerente.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre tipos de laje</h2>
<h3>Qual é a melhor laje para casa?</h3>
<p>Para vãos moderados e regulares, a treliçada costuma ser competitiva por reduzir fôrma. Em cômodos quase quadrados, com balanços ou paredes sobre a laje, a maciça pode ser a melhor solução. A decisão se confirma no cálculo das vigas e da flecha.</p>
<h3>Laje treliçada com isopor é fraca?</h3>
<p>Não por causa do isopor. O EPS é enchimento e não resiste à carga: quem trabalha são a vigota, a armadura e a capa de concreto. A resistência depende do dimensionamento, da espessura da capa e do escoramento.</p>
<h3>A tabela do fabricante substitui o projeto?</h3>
<p>Ela ajuda a pré-dimensionar. O projeto confere vão, carga, paredes, flecha, apoio e a reação nas vigas da sua obra, com responsável técnico e ART.</p>
</section>
""" + fontes([
            (UNESP_LAJES, "Unesp, Lajes de concreto, conforme a NBR 6118:2023"),
            ("https://buscanormas.com.br/norma/nbr-6120-acoes-para-o-calculo-de-estruturas-de-edificacoes", "ABNT NBR 6120:2019, ações para o cálculo de estruturas"),
            ("https://buscanormas.com.br/norma/nbr-14859-1-lajes-pre-fabricadas-de-concreto-parte-1-vigotas-minipaineis-e-paineis-requisit", "ABNT NBR 14859-1, lajes pré-fabricadas"),
            ("https://www.puma.com.br/wp-content/uploads/2022/06/00-Manual-de-fabricacao-1.pdf", "Manual de laje treliçada, pesos com enchimento de EPS"),
            ("https://wwwp.feb.unesp.br/pbastos/pre-moldados/lajes_alveolares.pdf", "Catálogo de lajes alveolares, pesos com e sem capa"),
            (CBIC, "CBIC, notícia da publicação da Emenda 1:2026 da NBR 6118"),
        ], NOTA_6118),
        "decision": decisao(
            "Defina a laje junto com as vigas e a fundação",
            "Trocar a laje depois do cálculo muda a carga das vigas. No projeto estrutural da CONFENGE, laje, vigas, pilares e fundações são dimensionados juntos, e você recebe plantas de forma, armaduras e memória de cálculo com ART. Para começar, envie a arquitetura, o município e a fase da obra. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            CONCRETO, "Solicitar proposta de projeto estrutural", "tipos-de-laje",
            "Olá, CONFENGE. Li o guia de tipos de laje e quero uma proposta de projeto estrutural. Município: ___. Área: ___. Fase da obra: ___."),
        "aside": [("/conteudos/laje-nervurada/", "Laje nervurada: medidas"), ("/conteudos/trinca-na-parede/", "Trinca na parede: causas"), ("/conteudos/como-ler-projeto-estrutural/", "Como ler projeto estrutural")],
    },
    {
        **OBRA,
        "slug": "laje-nervurada",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas",
        "stage": "antes",
        "reason": "Laje nervurada tem 6,6 mil buscas mensais no Ubersuggest Brasil com dificuldade 18, e 'vão máximo' e 'espessura' aparecem com dificuldade 12 a 15. Entrega as medidas mínimas e o efeito do eletroduto na mesa, e leva ao projeto estrutural.",
        "title": "Laje nervurada: vão, espessura e medidas",
        "h1": "Laje nervurada: vão, espessura, medidas mínimas e o eletroduto que muda a mesa",
        "description": "Laje nervurada: vão usual, altura inicial, medidas da NBR 6118 e um exemplo em que um eletroduto de 25 mm muda a mesa e o volume de concreto.",
        "image": "/assets/guias/laje-nervurada.jpg",
        "image_alt": "Corte de laje nervurada com mesa, nervuras, largura e distância entre eixos",
        "search": "laje nervurada vão máximo espessura altura mesa nervura cubeta 80x80 distância entre eixos nbr 6118 eletroduto consumo de concreto peso próprio pré dimensionamento bidirecional",
        "toc": [("o-que-e", "O que é e quando usar"), ("vao", "Vão e altura"), ("medidas", "Medidas mínimas"), ("eletroduto", "O exemplo do eletroduto"), ("conferir", "Antes de concretar"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é laje nervurada</h2>
<p><strong>Laje nervurada é a que concentra o concreto e a armadura em nervuras, ligadas por uma mesa superior, e elimina o concreto que pouco contribui na parte tracionada.</strong> Ela aumenta a altura da seção sem aumentar o peso na mesma proporção. Por isso aparece em garagens, lojas, escritórios e edifícios com poucos pilares.</p>
{figura("laje-nervurada", "Corte com três nervuras, mesa superior, distância entre eixos e largura inferior da nervura", "Nervura e mesa trabalham juntas como seção T. Desenho sem escala.")}
<p>Com 25 cm de altura total, uma laje de cubeta 80 × 80 cm consome cerca de 0,114 m³ de concreto por m². Uma placa maciça da mesma altura consumiria 0,25 m³/m². São 54% a menos, mas esse ganho pode ser perdido em uma decisão de instalações, como mostra o exemplo adiante.</p>
</section>
<section id="vao">
<h2>Vão da laje nervurada e altura inicial</h2>
<p>A norma não estabelece um vão máximo. A laje nervurada comum é usada com frequência até cerca de 12 m, e a protensão amplia essa faixa. Para o estudo inicial, referências acadêmicas sugerem altura entre vão/30 e vão/25.</p>
{tabela("Altura total para começar o estudo", ["Vão", "Vão/30", "Vão/25"], [
    ("7 m", "23 cm", "28 cm"), ("8 m", "27 cm", "32 cm"), ("10 m", "33 cm", "40 cm"), ("12 m", "40 cm", "48 cm")])}
<p>Use a tabela para reservar altura na arquitetura. O cálculo confirma a seção com flecha, vibração, cisalhamento e, quando não há vigas, punção junto aos pilares.</p>
</section>
<section id="medidas">
<h2>Medidas mínimas da NBR 6118</h2>
{tabela("Limites do item 13.2.4.2", ["Parte da laje", "Exigência"], [
    ("Mesa sem tubulação embutida", "No mínimo 4 cm e 1/15 da distância livre entre nervuras"),
    ("Mesa com tubo de até 10 mm", "No mínimo 5 cm"),
    ("Mesa com tubo maior que 10 mm", "4 cm + diâmetro do tubo; 4 cm + 2 diâmetros onde há cruzamento"),
    ("Largura da nervura", "No mínimo 5 cm; abaixo de 8 cm, sem armadura de compressão"),
    ("Eixos até 65 cm", "Dispensa a verificação da flexão da mesa"),
    ("Eixos de 65 a 110 cm", "Verificar a flexão da mesa e, em regra, as nervuras ao cisalhamento como vigas"),
    ("Eixos acima de 110 cm", "Projetar a mesa como laje maciça apoiada nas nervuras"),
])}
</section>
<section id="eletroduto">
<h2>Um eletroduto de 25 mm pode mudar a laje inteira</h2>
<p>Considere cubetas com eixos a cada 80 cm e nervura de 12,5 cm na base. A distância livre é de 67,5 cm, e 67,5 ÷ 15 = 4,5 cm. Uma mesa de 5 cm atende. Agora o projeto elétrico passa eletrodutos de 25 mm por dentro dela:</p>
{tabela("Mesa necessária conforme a instalação", ["Situação", "Conta", "Mesa mínima", "Mesa de 5 cm atende?"], [
    ("Sem tubulação", "67,5 ÷ 15", "4,5 cm", "Sim"),
    ("Um eletroduto de 25 mm", "4 + 2,5", "6,5 cm", "Não"),
    ("Cruzamento de dois eletrodutos", "4 + 2 × 2,5", "<strong>9,0 cm</strong>", "Não"),
])}
<p>Se a solução for engrossar tudo para uma mesa de 10 cm, o consumo de catálogo sobe de 0,114 para 0,164 m³/m². Em um pavimento de 500 m², são <strong>25 m³ de concreto a mais</strong> e cerca de 62 toneladas adicionais sobre pilares e fundações, por andar.</p>
<p>Compatibilizar as disciplinas abre outras saídas: levar os eletrodutos pelo forro, evitar cruzamentos ou engrossar somente uma faixa prevista em cálculo. A decisão custa pouco no desenho e muito depois da fôrma montada.</p>
{meio("Já tem arquitetura e quer saber se a nervurada compensa?", CONCRETO, "Peça o projeto da laje nervurada", "laje-nervurada")}
</section>
<section id="conferir">
<h2>O que conferir antes de concretar</h2>
<ul>
<li>Altura da cubeta, da mesa e o modelo do molde iguais aos do projeto.</li>
<li>Regiões maciças junto aos pilares e apoios nas dimensões desenhadas.</li>
<li>Armadura de cada nervura e tela da mesa com espaçadores.</li>
<li>Furos e tubos nas posições aprovadas pelo projetista, sem cortar nervura.</li>
<li>Escoramento e contraflecha conforme o plano, com sequência de retirada definida.</li>
</ul>
<p>Para interpretar essas informações na prancha, veja <a href="/conteudos/como-ler-projeto-estrutural/">como ler projeto estrutural</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre laje nervurada</h2>
<h3>Laje treliçada é laje nervurada?</h3>
<p>Estruturalmente, a laje de vigotas treliçadas com enchimento funciona como nervurada, em geral em uma direção. No mercado, “nervurada” costuma indicar a moldada no local com cubetas. Compare os <a href="/conteudos/tipos-de-laje/">tipos de laje</a>.</p>
<h3>Pode furar a laje nervurada depois de pronta?</h3>
<p>Furos na mesa e nas nervuras têm efeitos diferentes. Cortar uma nervura interrompe o elemento que resiste ao vão, então a abertura precisa de verificação do projetista antes da execução.</p>
<h3>Laje nervurada é mais barata?</h3>
<p>Ela economiza concreto e peso em vãos maiores. O resultado depende do aluguel das cubetas, da repetição e da altura do pavimento. Em vãos curtos, outras soluções costumam competir melhor.</p>
</section>
""" + fontes([
            (UNESP_LAJES, "Unesp, Lajes de concreto, itens 13.2.4.2 e 14.7.7 da NBR 6118:2023"),
            ("https://impactoprotensao.com.br/wp-content/uploads/2025/01/Catalogo_Formas_2025.pdf", "Catálogo de cubetas 80 × 80, consumo e peso"),
            ("https://repositorio.ufu.br/bitstream/123456789/14186/1/Paula%20Rodrigues.pdf", "UFU, dissertação sobre sistemas de lajes e pré-dimensionamento"),
            (CBIC, "CBIC, notícia da publicação da Emenda 1:2026 da NBR 6118"),
        ], NOTA_6118),
        "decision": decisao(
            "Projete a nervurada com as instalações já resolvidas",
            "Altura, cubetas, regiões maciças e armaduras são definidas pela CONFENGE com as passagens das instalações já coordenadas. O projeto sai com plantas e memória de cálculo, com ART. Mande a arquitetura, os vãos desejados, o uso e o município. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            CONCRETO, "Solicitar proposta de projeto estrutural", "laje-nervurada",
            "Olá, CONFENGE. Li o guia de laje nervurada e quero uma proposta. Maior vão: ___. Área por pavimento: ___. Município: ___."),
        "aside": [("/conteudos/tipos-de-laje/", "Tipos de laje comparados"), ("/conteudos/como-ler-projeto-estrutural/", "Como ler projeto estrutural"), ("/compatibilizacao-projetos-engenharia/", "Compatibilização de projetos")],
    },
    {
        **OBRA,
        "slug": "sapata-de-fundacao",
        "bridge": "projeto-de-fundacoes",
        "theme": "Fundações",
        "stage": "antes",
        "reason": "Sapata tem 9,9 mil buscas mensais no Ubersuggest Brasil com dificuldade 19, 'sapata corrida' 1,9 mil e 'sapata isolada' 1,6 mil com dificuldade 14. Entrega o cálculo da área e o efeito do solo no volume, e leva ao projeto de fundações.",
        "title": "Sapata de fundação: tipos e cálculo da área",
        "h1": "Sapata: tipos, medidas mínimas e como calcular a área para a carga do pilar",
        "description": "Sapata isolada, corrida, associada ou de divisa? Veja medidas mínimas, cálculo da área com exemplo e o efeito do solo no volume de concreto.",
        "image": "/assets/guias/sapata-de-fundacao.jpg",
        "image_alt": "Corte de sapata isolada com carga do pilar e tensão no solo",
        "search": "sapata sapata isolada sapata corrida sapata associada sapata de divisa viga alavanca dimensionamento tamanho da sapata cálculo área tensão admissível spt profundidade nbr 6122",
        "toc": [("tipos", "O que é e tipos"), ("calculo", "Cálculo da área"), ("solo", "O peso do solo na conta"), ("minimos", "Medidas mínimas"), ("sondagem", "Quantos furos"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="tipos">
<h2>O que é sapata e quais são os tipos</h2>
<p><strong>Sapata é a fundação rasa de concreto armado que espalha a carga de um pilar ou de uma parede em uma área de solo maior.</strong> O tamanho sai de uma divisão simples: carga sobre tensão admissível do solo. O difícil é conhecer o segundo número, e errá-lo pela metade pode quadruplicar o concreto.</p>
{figura("sapata-de-fundacao", "Pilar apoiado em sapata, com a carga descendo e a reação do solo distribuída na base", "A mesma carga precisa de uma base maior quando o solo resiste menos. Desenho sem escala.")}
{tabela("Tipos de sapata e quando aparecem", ["Tipo", "Recebe", "Uso comum"], [
    ("Isolada", "Um pilar", "Pilares afastados, solo resistente perto da superfície"),
    ("Corrida", "Parede ou muro", "Alvenaria estrutural e muros"),
    ("Associada", "Dois ou mais pilares", "Bases que se sobreporiam"),
    ("De divisa, com viga alavanca", "Pilar junto ao vizinho", "A base não pode avançar no terreno ao lado"),
])}
</section>
<section id="calculo">
<h2>Como calcular a área da sapata</h2>
<p>Um pilar de 20 × 40 cm transmite 600 kN, cerca de 60 toneladas. A sondagem e a análise do solo levaram a uma tensão admissível de 200 kN/m².</p>
<ol>
<li><strong>Some o peso da sapata.</strong> A NBR 6122 pede o peso próprio, com mínimo de 5% da carga vertical permanente. Aqui o bloco pesa cerca de 40 kN, mais que os 5% (30 kN): 600 + 40 = 640 kN.</li>
<li><strong>Calcule a área:</strong> 640 ÷ 200 = 3,20 m².</li>
<li><strong>Escolha os lados com abas iguais:</strong> 1,70 × 1,90 m = 3,23 m². A sobra é de 75 cm para cada lado do pilar.</li>
<li><strong>Confira a tensão:</strong> 640 ÷ 3,23 = 198 kN/m², abaixo de 200.</li>
<li><strong>Estime a altura para sapata rígida:</strong> (1,90 − 0,40) ÷ 3 = <strong>50 cm</strong>. Com ela se confirma o peso: 1,70 × 1,90 × 0,50 × 25 kN/m³ = 40 kN.</li>
</ol>
<p>Falta verificar recalque, momentos, vento, armadura, ancoragem do pilar e resistência do concreto. A área é o começo do projeto, e já permite perceber quando um número recebido está fora de escala.</p>
</section>
<section id="solo">
<h2>O que muda quando o solo resiste metade</h2>
{tabela("O mesmo pilar em dois solos", ["Resultado", "200 kN/m²", "100 kN/m²"], [
    ("Peso próprio do bloco", "40 kN", "166 kN"),
    ("Área necessária", "3,20 m²", "7,66 m²"),
    ("Medidas adotadas", "1,70 × 1,90 m", "2,70 × 2,90 m"),
    ("Altura para ser rígida", "50 cm", "85 cm"),
    ("Volume, em bloco reto", "1,6 m³", "<strong>6,7 m³</strong>"),
    ("Tensão no solo", "198 kN/m²", "98 kN/m²"),
])}
<p>A área mais que dobra e o volume quadruplica, porque a altura cresce e a base passa a carregar o próprio peso. Em doze pilares iguais, são cerca de 60 m³ de diferença em bloco reto; o topo inclinado reduz esse volume. Copiar a sapata do vizinho ou adotar “um metro por um metro” é apostar esse valor sem conhecer o solo. Quando a aposta erra para menos, a conta aparece como recalque e <a href="/conteudos/trinca-na-parede/">trincas inclinadas nas paredes</a>.</p>
{meio("Tem a carga dos pilares, a sondagem ou só a arquitetura?", FUNDACOES, "Peça o projeto da sua fundação", "sapata-de-fundacao")}
</section>
<section id="minimos">
<h2>Medidas mínimas e profundidade da sapata</h2>
{tabela("Exigências da NBR 6122:2022", ["Item", "Exigência"], [
    ("Menor dimensão em planta", "60 cm em sapata isolada ou bloco"),
    ("Profundidade na divisa", "1,50 m, salvo sobre rocha; pode ser menor quando a maioria das bases tem dimensão abaixo de 1,0 m"),
    ("Lastro", "Concreto não estrutural com pelo menos 5 cm em toda a base"),
    ("Cota de apoio", "Abaixo da zona sujeita a variações de umidade e clima"),
    ("Tensão admissível", "Prova de carga em placa, método teórico ou método semiempírico, com verificação de recalque"),
])}
<p>Escavar até “encontrar terra firme” não substitui essas verificações. Uma camada dura e fina pode esconder solo mole logo abaixo, dentro da região que recebe a pressão da base.</p>
</section>
<section id="sondagem">
<h2>Quantos furos de sondagem fazer</h2>
<p>A NBR 6122 pede, para qualquer edificação, no mínimo sondagem a percussão com SPT. A NBR 8036 define a quantidade pela área de projeção:</p>
{tabela("Número mínimo de furos", ["Área de projeção", "Furos"], [
    ("Até 200 m²", "2"), ("De 200 a 400 m²", "3"), ("600 m²", "3"), ("800 m²", "4"), ("1.200 m²", "6")])}
<p>Mais de três furos não devem ficar alinhados. Se a escavação revelar um solo diferente do previsto, a norma exige investigação adicional.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre sapata</h2>
<h3>Qual é o tamanho da sapata para uma casa?</h3>
<p>Depende da carga de cada pilar e do solo, então pilares da mesma casa podem ter bases diferentes. Dois terrenos vizinhos também podem pedir soluções distintas.</p>
<h3>Sapata ou radier?</h3>
<p>Quando as sapatas ocupam grande parte da projeção da casa, o radier passa a ser comparado. Veja o <a href="/conteudos/fundacao-de-casa-qual-escolher/">quadro de escolha da fundação</a> e <a href="/conteudos/radier-o-que-e/">o que é radier</a>.</p>
<h3>A sapata de divisa pode ficar com o pilar na ponta?</h3>
<p>A excentricidade gira a base e concentra tensão em um lado. A solução usual é a viga alavanca, ligada a outro pilar, que recentraliza a carga.</p>
</section>
""" + fontes([
            ("https://buscanormas.com.br/norma/nbr-6122-projeto-e-execucao-de-fundacoes", "ABNT NBR 6122:2022, projeto e execução de fundações"),
            ("https://www.ipaam.am.gov.br/wp-content/uploads/2021/01/NBR-8036-Programacao-de-sondagens-de-simples-reconhecimento-dos-solos-para-fundacoes.pdf", "ABNT NBR 8036:1983, programação de sondagens"),
            ("https://wwwp.feb.unesp.br/pbastos/concreto3/Sapatas.pdf", "Unesp, Sapatas de fundação"),
        ], "As contas são exemplos demonstrativos e não substituem o dimensionamento."),
        "decision": decisao(
            "Dimensione a sapata com o solo do seu terreno",
            "Ainda não tem sondagem? A CONFENGE indica a investigação que falta e compara as soluções antes de dimensionar. O projeto traz locação, dimensões, armaduras e memória de cálculo com ART. Conte o município, o tipo de obra e o que já existe: arquitetura, cargas ou sondagem. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            FUNDACOES, "Solicitar proposta de projeto de fundações", "sapata-de-fundacao",
            "Olá, CONFENGE. Li o guia de sapatas e quero uma proposta de projeto de fundações. Município: ___. Tipo de obra: ___. Tenho sondagem: sim/não."),
        "aside": [("/conteudos/fundacao-de-casa-qual-escolher/", "Como escolher a fundação"), ("/conteudos/radier-o-que-e/", "Radier: o que é"), ("/conteudos/capacidade-carga-estaca/", "Capacidade de carga de estaca")],
    },
    {
        **OBRA,
        "slug": "junta-de-dilatacao",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas",
        "stage": "antes",
        "reason": "Junta de dilatação tem 4,4 mil buscas mensais no Ubersuggest Brasil com dificuldade 9. Separa os limites por sistema construtivo, corrige a regra dos 30 metros e calcula a abertura, e leva ao projeto estrutural.",
        "title": "Junta de dilatação: distância e largura",
        "h1": "Junta de dilatação: a cada quantos metros usar e como calcular a abertura",
        "description": "Junta de dilatação a cada 30 metros é regra? Veja a distância por sistema construtivo, o cálculo da abertura e os erros que travam a junta.",
        "image": "/assets/guias/junta-de-dilatacao.jpg",
        "image_alt": "Dois blocos de um edifício separados por junta de dilatação",
        "search": "junta de dilatação distância máxima a cada quantos metros 30 metros nbr 6118 junta de dilatação estrutural em prédio concreto largura selante junta de controle alvenaria estrutural fachada",
        "toc": [("distancia", "A cada quantos metros"), ("tipos", "Tipos de junta"), ("abertura", "Cálculo da abertura"), ("erros", "Erros que travam a junta"), ("sinais", "Sinais de falha"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="distancia">
<h2>Junta de dilatação: a cada quantos metros?</h2>
<p><strong>Para estrutura de concreto armado, a distância entre juntas de dilatação é definida em projeto, pela análise de temperatura e retração.</strong> A conhecida regra dos 30 metros vem da NBR 6118 antiga, de 1978 (registrada em 1980), que dispensava considerar a temperatura quando essa distância era respeitada. Outros sistemas têm distâncias de referência próprias, e trocá-las entre si é um erro comum.</p>
{tabela("Distâncias de referência por sistema", ["Sistema", "Referência", "Observação"], [
    ("Concreto armado", "Definida pelo cálculo", "30 m é regra histórica"),
    ("Alvenaria estrutural", "Até 24 m em planta", "Pode mudar com avaliação mais precisa (NBR 16868-1)"),
    ("Paredes de concreto", "Até 30 m em planta", "Referência da edição de 2022 da NBR 16055, que também admite avaliação; confira a edição de 2026"),
    ("Fachada com cerâmica", "A cada 3 m na altura e a cada 6 m na largura", "Juntas de movimentação do revestimento (NBR 13755)"),
])}
{figura("junta-de-dilatacao", "Dois blocos de um prédio com um vão contínuo entre eles e setas de dilatação em sentidos opostos", "A separação precisa ser contínua. Um único ponto rígido basta para transmitir o esforço.")}
</section>
<section id="tipos">
<h2>Dilatação, controle, movimentação e concretagem</h2>
<ul>
<li><strong>Junta de dilatação:</strong> divide a estrutura em partes que se movem de forma independente.</li>
<li><strong>Junta de controle:</strong> comanda onde a parede ou o piso vai fissurar por retração.</li>
<li><strong>Junta de movimentação:</strong> alivia o revestimento da fachada ou do piso.</li>
<li><strong>Junta de concretagem:</strong> é a emenda entre etapas de concreto e continua transmitindo esforços.</li>
</ul>
<p>Uma junta feita só na cerâmica não separa a estrutura. E a junta estrutural precisa aparecer também no revestimento, no piso, na impermeabilização e nas instalações que a atravessam.</p>
</section>
<section id="abertura">
<h2>Como calcular a abertura da junta de dilatação</h2>
<p>Um prédio de 60 m é dividido em dois blocos de 30 m. O projeto considera variação de 15 °C e coeficiente de dilatação do concreto de 0,00001 por °C.</p>
<ol>
<li><strong>Movimento de cada bloco:</strong> 30.000 mm × 0,00001 × 15 = 4,5 mm.</li>
<li><strong>Parcela que chega à junta:</strong> se cada bloco se expande igualmente para os dois lados, 2,25 mm vêm de cada um. A junta fecha <strong>4,5 mm</strong>.</li>
<li><strong>Limite do selante:</strong> com produto que aceita 25% de movimentação, a abertura mínima é 4,5 ÷ 0,25 = <strong>18 mm</strong>. Adota-se 20 mm.</li>
</ol>
{tabela("O mesmo movimento em duas aberturas", ["Abertura", "Movimento relativo", "Selante de 25%"], [
    ("10 mm", "45%", "Fora do limite; tende a romper ou descolar"),
    ("20 mm", "22,5%", "Trabalha dentro do limite"),
])}
<p>A conta mostra só a parcela térmica. Retração, vento, recalque, tolerância de execução e deslocamento lateral entre os blocos entram no projeto e podem exigir abertura maior. Se um bloco estiver travado por uma caixa de escada rígida em uma ponta, o movimento inteiro vai para a outra.</p>
{meio("Seu prédio é longo, tem formato em L ou vai receber ampliação?", CONCRETO, "Peça a análise estrutural da junta", "junta-de-dilatacao")}
</section>
<section id="erros">
<h2>Cinco erros que travam a junta</h2>
<ol>
<li>Argamassa, madeira da fôrma ou entulho esquecidos dentro da abertura.</li>
<li>Viga, laje ou tubulação rígida que atravessa de um bloco ao outro.</li>
<li>Revestimento contínuo por cima da junta estrutural.</li>
<li>Selante aderido também ao fundo, sem limitador de profundidade.</li>
<li>Rufo ou manta presos nos dois lados, sem dobra para o movimento.</li>
</ol>
<p>Em cobertura, a mesma junta também precisa impedir a entrada de água. O detalhe estrutural e a impermeabilização da laje devem ser desenhados juntos.</p>
</section>
<section id="sinais">
<h2>Como saber se a falta de junta causou a fissura</h2>
<p>Fissuras térmicas costumam ser mais intensas no último pavimento e perto das extremidades do prédio, e mudam de abertura entre o dia e a noite. Esses sinais orientam a hipótese, mas recalque e sobrecarga podem produzir desenhos parecidos. Medir a abertura e a temperatura em horários diferentes ajuda a separar as causas antes de abrir ou fechar qualquer junta. Veja também <a href="/conteudos/trinca-na-parede/">como ler uma trinca na parede</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre junta de dilatação</h2>
<h3>Prédio com mais de 30 metros precisa ter junta?</h3>
<p>Não automaticamente. É possível projetar trechos mais longos quando os esforços de temperatura e retração são calculados e absorvidos por armadura, rigidez dos pilares e sequência de concretagem.</p>
<h3>Posso fechar a junta com argamassa?</h3>
<p>Não. A argamassa é rígida e volta a ligar os blocos. O material de preenchimento precisa ser compressível, e o selante, compatível com o movimento calculado.</p>
<h3>Ampliação precisa de junta com o prédio antigo?</h3>
<p>É uma solução frequente, porque a parte nova tende a recalcar e a retrair em ritmo diferente. A alternativa é ligar as estruturas e calcular o conjunto.</p>
</section>
""" + fontes([
            ("https://professor.pucgoias.edu.br/SiteDocente/admin/arquivosUpload/14280/material/02_06%20-%20Lan%C3%A7amento%20Estrutural%20-%20Consolos%20e%20Juntas%20de%20Dilata%C3%A7%C3%A3o.pdf", "PUC Goiás, consolos e juntas de dilatação"),
            ("https://abcp.org.br/wp-content/uploads/2021/11/Alvenaria_Estrutural_Parametros_Projeto_2ed.pdf", "ABCP, parâmetros de projeto de alvenaria estrutural, NBR 16868-1"),
            ("https://buscanormas.com.br/norma/nbr-16055-parede-de-concreto-moldada-no-local-para-a-construcao-de-edificacoes-requisitos-e", "ABNT NBR 16055, paredes de concreto"),
            ("https://buscanormas.com.br/norma/nbr-13755-revestimentos-ceramicos-de-fachadas-e-paredes-externas-com-utilizacao-de-argamas", "ABNT NBR 13755:2017, revestimento cerâmico de fachada"),
        ], "As contas são exemplos demonstrativos. O projeto confere a edição vigente de cada norma."),
        "decision": decisao(
            "Resolva a junta no projeto, antes que a fissura escolha o lugar",
            "Posição e abertura da junta saem do cálculo dos movimentos do prédio, e o detalhe precisa atravessar estrutura, revestimento e instalações. É isso que o projeto da CONFENGE entrega, com ART. Informe as dimensões, o município e envie a arquitetura ou o projeto existente. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            CONCRETO, "Solicitar proposta de projeto estrutural", "junta-de-dilatacao",
            "Olá, CONFENGE. Li o guia de junta de dilatação e quero uma proposta. Comprimento do prédio: ___. Sistema construtivo: ___. Município: ___."),
        "aside": [("/conteudos/trinca-na-parede/", "Trinca na parede: causas"), ("/conteudos/tipos-de-laje/", "Tipos de laje"), ("/inspecao-diagnostico-edificacoes/", "Inspeção e diagnóstico")],
    },
    {
        **OBRA,
        "slug": "projeto-as-built",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "BIM e CAD",
        "stage": "antes",
        "reason": "As built tem 12,1 mil buscas mensais no Ubersuggest Brasil com dificuldade 11 e 'projeto as built', 880 com dificuldade 12. Entrega o que especificar, a conta do erro de medição e a conferência no recebimento, e leva ao levantamento do construído.",
        "title": "As built: o que é e o que deve conter",
        "h1": "Projeto as built: o que é, o que deve conter e como exigir um levantamento confiável",
        "description": "As built é o registro do que foi construído. Veja o que exigir por disciplina, a conta do erro de medição e como conferir antes de receber a obra.",
        "image": "/assets/guias/projeto-as-built.jpg",
        "image_alt": "Planta comparando a parede projetada e a parede executada com desvio de 35 centímetros",
        "search": "as built o que é projeto as built como construído levantamento cadastral planta atualizada nbr 14645 obra reforma laser scanner recebimento definitivo arquivo dwg ifc",
        "toc": [("o-que-e", "O que é as built"), ("exigir", "O que deve conter"), ("erro", "A conta do erro"), ("contratar", "Como especificar"), ("receber", "Conferir antes de receber"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é as built</h2>
<p><strong>As built, ou “como construído”, é o conjunto de desenhos e dados que registra a edificação como ela realmente ficou.</strong> Ele mostra paredes deslocadas, tubos que mudaram de caminho e equipamentos trocados durante a obra. Serve para reformar, manter, ampliar, regularizar ou receber um imóvel sem depender da memória de quem construiu.</p>
<p>O teste de um bom as built é prático: alguém que nunca visitou o prédio consegue furar uma parede, localizar um registro ou projetar uma ampliação a partir dele? Um arquivo com o nome “as built” e o mesmo desenho do projeto executivo não passa nesse teste.</p>
{figura("projeto-as-built", "Planta com a parede projetada em tracejado e a executada em traço cheio, deslocada 0,35 metro", "Exemplo demonstrativo: a parede andou 35 cm e a tubulação mudou de traçado.")}
</section>
<section id="exigir">
<h2>O que o as built deve conter</h2>
{tabela("Informações que mudam decisões depois da obra", ["Disciplina", "O que registrar", "Para que serve"], [
    ("Arquitetura", "Medidas internas, níveis, vãos e pé-direito reais", "Reforma, mobiliário e regularização"),
    ("Estrutura", "Dimensões e posição de pilares, vigas e lajes; furos executados", "Abertura de vãos, ampliação e reforço"),
    ("Hidráulica e esgoto", "Traçado, diâmetro, profundidade, registros e caixas", "Manutenção e perfuração segura"),
    ("Elétrica e dados", "Quadros, circuitos, cargas e eletrodutos", "Novos equipamentos e segurança"),
    ("Incêndio e SPDA", "Equipamentos, descidas, aterramento e pontos de medição", "Vistorias e renovações"),
    ("Climatização e gás", "Equipamentos, linhas, drenos e válvulas", "Troca e manutenção"),
])}
<p>Cada informação deve indicar <strong>como foi obtida</strong>: medida no local, registrada antes de fechar a parede ou transcrita de documento. O que ficou embutido e não foi fotografado precisa de detecção, abertura pontual ou marcação expressa de “não verificado”.</p>
</section>
<section id="erro">
<h2>Por que medir cômodo por cômodo deforma a planta</h2>
<p>Imagine oito cômodos em sequência, cada um medido com trena e erro de até 1 cm.</p>
{tabela("Erro acumulado em oito medidas", ["Método", "Conta", "Erro no comprimento total"], [
    ("Em cadeia, pior caso", "8 × 1 cm", "<strong>8 cm</strong>"),
    ("Em cadeia, erros aleatórios", "raiz quadrada de 8 × 1 cm", "2,8 cm"),
    ("Com medida geral de controle", "Uma medida de ponta a ponta", "Cerca de 1 cm"),
])}
<p>Oito centímetros bastam para um armário não caber ou para uma viga aparecer desalinhada do pilar. Um levantamento confiável fecha as medidas parciais contra uma dimensão geral, mede diagonais para revelar cômodos fora de esquadro e liga os pavimentos por referências comuns. Escâner a laser acelera a captura, mas também precisa de controle e de quem interprete a nuvem de pontos.</p>
{meio("Vai reformar, regularizar ou receber um imóvel sem planta confiável?", INSPECAO, "Peça o levantamento do construído", "projeto-as-built")}
</section>
<section id="contratar">
<h2>Como especificar o as built na contratação</h2>
<ol>
<li><strong>Finalidade:</strong> reforma, regularização, manutenção ou recebimento. Ela define o detalhe necessário.</li>
<li><strong>Disciplinas e áreas:</strong> liste o que entra e quem libera o acesso.</li>
<li><strong>Tolerância:</strong> diga o erro aceito, por exemplo 1 cm em ambientes internos, e como será conferido.</li>
<li><strong>Elementos ocultos:</strong> defina entre detecção, abertura ou registro de “não verificado”.</li>
<li><strong>Arquivos:</strong> peça formato editável, como DWG ou IFC, além do PDF, com camadas organizadas.</li>
<li><strong>Responsabilidade:</strong> identifique o autor do levantamento e a ART.</li>
</ol>
<p>A NBR 14645-1 trata do levantamento planialtimétrico e cadastral para o como construído. Ela não descreve o conteúdo de um as built completo de instalações, então o contrato precisa fazê-lo.</p>
</section>
<section id="receber">
<h2>Como conferir o as built antes de receber a obra</h2>
<p>Sorteie de dez a quinze medidas em ambientes diferentes, repita-as no local e compare. Depois localize dois registros, um quadro e um equipamento usando apenas o desenho. Se a amostra falhar, devolva com a lista de divergências, enquanto a equipe que executou ainda está mobilizada.</p>
<p>Em obra pública, o TCU orienta que o edital e o contrato prevejam o as built como condição para o recebimento definitivo (Acórdão 853/2013-Plenário). Organize a entrega junto com o <a href="/conteudos/termo-recebimento-provisorio-definitivo-obra/">termo de recebimento</a> e confronte também a <a href="/conteudos/divergencia-quantitativo-medicao-as-built/">quantidade medida com a executada</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre as built</h2>
<h3>Quem faz o as built?</h3>
<p>Na obra nova, quem executa registra as mudanças durante a construção, e a contratante confere. Em imóvel existente, um profissional habilitado faz o levantamento e assume a responsabilidade pelo que mediu.</p>
<h3>As built e projeto executivo são a mesma coisa?</h3>
<p>O executivo orienta o que será feito. O as built mostra o que foi feito. Eles só coincidem se a obra não teve nenhuma alteração, e isso precisa ser verificado.</p>
<h3>As built serve para regularizar o imóvel?</h3>
<p>Ele é a base das peças de regularização, que seguem as exigências do município. Veja também <a href="/conteudos/habite-se-como-tirar/">como tirar o habite-se</a>.</p>
<h3>O condomínio precisa atualizar as plantas?</h3>
<p>O manual da edificação deve orientar a atualização após as alterações, com profissional competente. Plantas de instalações desatualizadas aumentam o risco de cada furo e de cada reforma.</p>
</section>
""" + fontes([
            ("https://portal.tcu.gov.br/data/files/1E/26/8A/06/23DEF610F5680BF6F18818A8/Obras_publicas_recomendacoes_basicas_contratacao_fiscalizacao_obras_edificacoes_publicas_4_edicao.PDF", "TCU, Obras Públicas: recomendações básicas, 4ª edição"),
            ("https://www.cge.mt.gov.br/documents/364510/66875345/OT+008+2018+-+Obras-+recebimento+provisorio+e+definitivo+de+obras+e+servicos+de+engenharia.pdf/8a26d090-6205-5a20-bdc4-ca2f8f2f733e?t=1721664492469", "CGE-MT, orientação sobre recebimento de obras, com o Acórdão TCU 853/2013-Plenário"),
            ("https://buscanormas.com.br/norma/nbr-14645-1-elaboracao-do-como-construido-as-built-para-edificacoes-parte-1-levantamento-pla", "ABNT NBR 14645-1, elaboração do como construído"),
            ("https://buscanormas.com.br/norma/nbr-14037-diretrizes-para-elaboracao-de-manuais-de-uso-operacao-e-manutencao-das-edificaco", "ABNT NBR 14037, manuais de uso, operação e manutenção"),
        ]),
        "decision": decisao(
            "Tenha uma planta em que dá para confiar",
            "Informe o município, a área, a finalidade e as plantas que já existem. A CONFENGE compara o construído com os documentos disponíveis, identifica as divergências e indica as lacunas que precisam ser medidas ou desenvolvidas. A proposta define as áreas, as visitas e o que será entregue para orientar o as built.",
            INSPECAO, "Solicitar proposta de as built", "projeto-as-built",
            "Olá, CONFENGE. Li o guia de as built e quero uma proposta de levantamento. Município: ___. Área: ___. Finalidade: ___."),
        "aside": [("/conteudos/divergencia-quantitativo-medicao-as-built/", "Divergência entre medição e as built"), ("/conteudos/termo-recebimento-provisorio-definitivo-obra/", "Termo de recebimento de obra"), ("/compatibilizacao-projetos-engenharia/", "Compatibilização de projetos")],
    },
]
