"""Guia de 28/12/2026: planta de casa por terreno e número de quartos."""

from __future__ import annotations

from guide_technical_figures import INK, LIME, RED, cota, l, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

SLUG = "planta-de-casa"
CONTATO = "/projetos-prontos/#contato-projetos"
MODELOS = "/projetos-prontos/#modelos-por-terreno"
SIMULADOR = "/projetos-prontos/#monte-seu-projeto"
CODIGO_CIVIL = "https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm"
LEI_6766 = "https://www.planalto.gov.br/ccivil_03/leis/l6766.htm"
LEI_6496 = "https://www.planalto.gov.br/ccivil_03/leis/l6496.htm"
LEI_12378 = "https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2010/lei/l12378.htm"
SP_ZONEAMENTO = "https://legislacao.prefeitura.sp.gov.br/leis/lei-16402-de-22-de-marco-de-2016"
SP_AMBIENTES = "https://gestaourbana.prefeitura.sp.gov.br/wp-content/uploads/2017/07/Anexo-1-final.pdf"


def planta(modelo: str, altura: int, alt: str, legenda: str) -> str:
    base = f"/assets/projetos-prontos/plantas/{modelo}"
    return (f'<figure><img src="{base}.webp" srcset="{base}.webp 720w, {base}-ampliada.webp 1400w" '
            f'sizes="(min-width: 800px) 380px, 92vw" alt="{alt}" width="720" height="{altura}" '
            f'loading="lazy" decoding="async"/><figcaption>{legenda}</figcaption></figure>')


GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "projetos-prontos",
    "journey": "obra",
    "theme": "Projetos de casas",
    "stage": "antes",
    "reason": "Planta de casa e planta de casas somam de 50 a 60 mil buscas mensais no Ubersuggest Brasil; planta baixa tem 27,1 mil e planta de casa com 3 quartos, 14,8 mil. Mostra plantas do próprio site com áreas por cômodo, resolve a conta do lote e leva ao projeto a partir de um modelo.",
    "title": "Planta de casa: modelos de 2 e 3 quartos por lote",
    "h1": "Planta de casa: modelos por terreno, com 2 ou 3 quartos, e o teste para saber se cabe no seu lote",
    "description": "Veja plantas de casas térreas e sobrados com 2 e 3 quartos para lotes de 10x20 a 15x30, com as áreas, e faça a conta para saber qual cabe no terreno.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Lote de 10 por 20 metros visto de cima, com 5 metros de recuo na frente e faixa construível de 7 por 15 metros",
    "search": "planta de casa plantas de casas planta baixa planta de casa com 3 quartos 2 quartos pequena simples térrea sobrado terreno 10x20 10x25 12x25 12x30 15x30 recuo taxa de ocupação como ler planta baixa humanizada projeto arquitetônico",
    "toc": [("plantas", "Plantas para ver agora"), ("terrenos", "Opções por terreno"), ("cabe", "A planta cabe no lote?"), ("ler", "Como ler a planta baixa"), ("tipos", "Tipos de planta"), ("projeto", "Da planta ao projeto aprovado"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "tools": tools_box("Para experimentar tamanhos e conferir medidas antes de contratar, use a ferramenta de", [("/ferramentas/medir-planta-pdf/", "medir planta em PDF")], ". Ela trabalha com a escala do desenho que você já tem."),
    "body": f"""
<section id="plantas">
<h2>Plantas de casas com 2 e 3 quartos para terreno 10 x 20</h2>
<p><strong>Em um terreno de 10 x 20 m cabe uma casa térrea de 50 m² com 2 quartos, de 72 m² com 3 quartos ou de 102 m² com suíte, garagem coberta e varanda.</strong> As três deixam 5 m livres na frente. A escolha depende de quantas pessoas vão morar, de quanto quintal você quer manter e do que a prefeitura permite no lote.</p>
<div class="fig-pair">
{planta("10x20-popular-terrea-50", 1178, "Planta de casa térrea de 50 m² com 2 quartos, sala, cozinha e banheiro em terreno de 10 por 20 metros", "<strong>50 m², 2 quartos.</strong> Sala de 12,24 m², cozinha de 9,36 m², quartos de 10,20 e 8,84 m². Sobra quintal para ampliar.")}
{planta("10x20-popular-terrea-72", 1319, "Planta de casa térrea de 72 m² com 3 quartos, sala, cozinha, banheiro e área de serviço em terreno de 10 por 20 metros", "<strong>72 m², 3 quartos.</strong> Sala de 12,24 m², cozinha de 10,20 m², dois quartos de 8,06 m² e um de 8,84 m².")}
{planta("10x20-medio-terrea-102", 1364, "Planta de casa térrea de 102 m² com 3 quartos, sendo uma suíte, garagem e varanda em terreno de 10 por 20 metros", "<strong>102 m², 3 quartos, sendo 1 suíte.</strong> Estar de 11,16 m², suíte de 9,72 m², garagem de 15,50 m² e varanda gourmet de 7,44 m².")}
{planta("12x25-medio-terrea-128", 1365, "Planta de casa térrea de 128 m² com 3 quartos, sendo uma suíte, garagem e varanda em terreno de 12 por 25 metros", "<strong>128 m², 3 quartos, sendo 1 suíte, em lote 12 x 25.</strong> Dois metros a mais de frente levam o estar a 15,96 m² e a suíte a 11,52 m².")}
</div>
<p>Compare a segunda e a terceira. As duas têm 3 quartos no mesmo terreno, mas a diferença de 30 m² quase não aparece nos dormitórios: ela vai para a garagem coberta, a varanda e o segundo banheiro. Se o orçamento está curto, essa é a parte que pode ficar para uma segunda etapa, desde que já esteja prevista no projeto.</p>
</section>
<section id="terrenos">
<h2>Qual planta escolher para cada tamanho de terreno</h2>
<p>As áreas abaixo são de plantas ilustrativas desenhadas pela CONFENGE, com recuo frontal de 5 m e ocupação de até 70% do lote. Na <a href="{MODELOS}">galeria com os 45 modelos</a> cada planta abre ampliada.</p>
{tabela("Área aproximada da casa, por terreno e programa", ["Terreno", "Térrea, 2 quartos", "Térrea, 3 quartos", "Térrea, 3 quartos com suíte e garagem", "Sobrado, 3 quartos com suíte"], [
    ("10 x 20 m (200 m²)", "50 m²", "72 m²", "102 m²", "165 m²"),
    ("10 x 25 m (250 m²)", "63 m²", "76 m²", "110 m²", "176 m²"),
    ("12 x 25 m (300 m²)", "68 m²", "83 m²", "128 m²", "206 m²"),
    ("12 x 30 m (360 m²)", "73 m²", "88 m²", "134 m²", "215 m²"),
    ("15 x 30 m (450 m²)", "77 m²", "93 m²", "170 m²", "264 m²"),
])}
<h3>Casa pequena, térrea ou sobrado?</h3>
<p>A térrea dispensa escada, facilita a vida de quem tem mobilidade reduzida e costuma simplificar a estrutura. O preço é o quintal: tudo ocupa chão. O sobrado divide a área em dois pavimentos e libera terreno, mas parte dela vira escada e circulação. Uma casa de 80 m² em dois andares ocupa perto de 40 m² do lote; a mesma área térrea ocupa os 80 m².</p>
<p>Para uma casa pequena e barata, prefira a forma compacta. O modelo de 50 m² agrupa quartos e banheiro de um lado e sala com cozinha do outro, com circulação mínima.</p>
</section>
<section id="cabe">
<h2>Como saber se a planta cabe no seu terreno</h2>
<p>A medida do lote é só o começo. Duas regras do município definem o espaço da casa: os <strong>recuos</strong>, distâncias livres até a rua e os vizinhos, e a <strong>taxa de ocupação</strong>, parte do lote que a construção pode cobrir. Vale a que restringir mais.</p>
{figura(SLUG, "Lote de 10 por 20 metros com recuo de 5 metros na frente, 1,5 metro em cada lateral e faixa construível de 7 por 15 metros", "No exemplo, a taxa de ocupação liberaria 140 m², mas os recuos deixam 105 m².")}
<h3>A conta em um lote de 10 x 20 m</h3>
<ol>
<li><strong>Pela taxa de ocupação de 70%:</strong> 200 m² x 0,70 = 140 m².</li>
<li><strong>Pelos recuos:</strong> tirando 5 m da frente, sobram 15 m de fundo. Tirando 1,5 m de cada lado, sobram 7 m de largura. São 7 x 15 = 105 m².</li>
<li><strong>Limite real:</strong> 105 m², o menor dos dois. Se também houver 1,5 m livre nos fundos, cai para 7 x 13,5 = 94,5 m².</li>
</ol>
<p>Nesse último caso, a casa térrea de 102 m² precisa ser ajustada, e a de 72 m² continua cabendo em área. Depois da conta, confira o contorno: uma casa de 7,5 m de largura não entra em uma faixa de 7 m, mesmo com poucos metros quadrados.</p>
<h3>De onde vem o 1,5 m da lateral</h3>
<p>O art. 1.301 do Código Civil proíbe abrir janela, terraço ou varanda a menos de 1,5 m do terreno vizinho. Se a janela não tem visão direta para o vizinho, ou fica perpendicular à divisa, a distância mínima é de 0,75 m. Uma parede sem abertura pode encostar na divisa quando a lei municipal permite, e isso devolve 1,5 m de largura à casa, em troca de um lado sem janela.</p>
<p>A regra alcança a planta de 102 m² mostrada acima: no desenho, a varanda fica a cerca de 1 m do limite dos fundos. Com vizinho atrás, o projeto precisa recuá-la até 1,5 m.</p>
<h3>A mesma planta pode passar em um bairro e não passar em outro</h3>
<p>São Paulo mostra bem o efeito. Em lotes de até 500 m², a lei de zoneamento da capital admite ocupar 85% do terreno na zona mista (ZM) e 50% na zona exclusivamente residencial (ZER-1), com recuo de frente de 5 m como regra nas duas. No lote de 200 m², isso dá 170 m² em uma e 100 m² na outra. A casa de 102 m², contada inteira como projeção, já passa 2 m² do limite na ZER-1.</p>
<p>Peça à prefeitura a consulta de viabilidade com o endereço ou a inscrição do imóvel. Em loteamento ou condomínio, peça também o regulamento, que pode exigir mais. Confira ainda a permeabilidade, a vaga e a altura; o guia do <a href="/conteudos/alvara-de-construcao-como-tirar/">alvará de construção</a> explica esses índices.</p>
{meio("Já tem as medidas do terreno e gostou de um modelo? Envie os dois com o município: a CONFENGE confere os índices do lote e propõe o projeto adaptado.", CONTATO, "Enviar terreno e planta escolhida", SLUG)}
</section>
<section id="ler">
<h2>Como ler uma planta baixa</h2>
<p>A planta baixa é a casa vista de cima depois de um corte horizontal imaginário, feito por volta de 1,50 m do piso. Por isso aparecem paredes, portas e janelas, e não o telhado.</p>
<ul>
<li><strong>Linhas grossas e cheias</strong> são paredes. O arco ao lado da abertura mostra para onde a porta gira.</li>
<li><strong>Linhas finas dentro da parede</strong> são janelas. Todo quarto precisa ter a sua.</li>
<li><strong>Linhas tracejadas</strong> indicam o que está acima do corte, como beiral e cobertura de varanda. Nas plantas acima, também marcam o limite do lote.</li>
<li><strong>Escala 1:50</strong> quer dizer que 1 cm no papel vale 50 cm na obra. Uma parede de 7 m mede 14 cm; em 1:100, mede 7 cm.</li>
<li><strong>Área do cômodo</strong> é a medida interna. A soma dos cômodos fica abaixo da área construída, que inclui as paredes e a circulação.</li>
</ul>
<h3>O quarto de 8 m² comporta uma cama de casal?</h3>
<p>Um quarto de 2,60 x 3,10 m tem 8,06 m². Com uma cama de 1,38 x 1,88 m encostada pela cabeceira na parede maior, restam 72 cm nos pés e 1,72 m para dividir entre os lados. Um armário de 60 cm em uma das laterais deixa 1,12 m, ou 56 cm de cada lado da cama. Serve, porém apertado. Repita o teste com os móveis que você já tem.</p>
<p>Há também um mínimo legal, que muda por cidade. Em São Paulo, o regulamento do Código de Obras pede para quarto e sala pelo menos 5 m², espaço para um círculo de 2 m de diâmetro e pé-direito de 2,50 m.</p>
</section>
<section id="tipos">
<h2>Planta baixa, planta humanizada e projeto: qual é a diferença</h2>
{tabela("O que cada desenho resolve", ["Desenho", "O que mostra", "Para que serve"], [
    ("Planta humanizada", "Cômodos com móveis, cores e piso", "Escolher e imaginar o uso. É o tipo que aparece no início desta página"),
    ("Planta baixa técnica", "Paredes, vãos, níveis e cotas", "Construir as paredes no lugar certo"),
    ("Planta de situação e implantação", "O lote na quadra e a casa no lote, com os recuos", "Provar à prefeitura que a casa cabe"),
    ("Planta de cobertura", "Águas do telhado, calhas e beirais", "Executar o telhado e levar a chuva para o lugar certo"),
    ("Cortes e fachadas", "Alturas, escada, telhado e aparência externa", "Conferir pé-direito, níveis e altura total"),
    ("Projetos complementares", "Fundação, estrutura, elétrica, água e esgoto", "Dimensionar o que sustenta e faz a casa funcionar"),
])}
<p>O projeto arquitetônico reúne os cinco primeiros grupos, coordenados entre si. A planta sozinha é uma folha dele.</p>
</section>
<section id="projeto">
<h2>O que falta entre a planta escolhida e a obra liberada</h2>
<p>Uma planta pronta resolve a distribuição dos cômodos. Ela ainda não conhece o seu terreno. Antes da obra, alguém habilitado precisa fechar estes pontos:</p>
<ol>
<li><strong>Medidas reais do lote.</strong> Frente, fundos, laterais e desnível, comparados com a matrícula.</li>
<li><strong>Posição do sol e da rua.</strong> Espelhar a planta pode tirar o sol da tarde dos quartos sem mudar um metro quadrado.</li>
<li><strong>Solo.</strong> A mesma casa pode pedir fundações diferentes em terrenos vizinhos. Veja como a <a href="/conteudos/fundacao-de-casa-qual-escolher/">fundação de casa</a> é escolhida.</li>
<li><strong>Estrutura e instalações.</strong> O <a href="/projeto-estrutural-residencial/">projeto estrutural residencial</a> define pilares, vigas e laje. Pilar que nasce no meio da garagem é sinal de que ele foi feito depois da planta.</li>
<li><strong>Responsabilidade técnica.</strong> O registro é a ART, no CREA, ou o RRT, no CAU. A prefeitura pede o documento para analisar o projeto.</li>
<li><strong>Aprovação e fim da obra.</strong> O alvará libera o início; o <a href="/conteudos/habite-se-como-tirar/">habite-se</a> confirma que a casa foi feita como aprovada.</li>
</ol>
<p>Na página de <a href="{SIMULADOR}">projetos a partir de modelos</a>, você informa a área, escolhe as disciplinas e vê o valor. No prazo de 90 dias, o arquitetônico sai por R$ 14,90/m², com mínimo de R$ 1.490,00, e a entrega inclui PDF, DWG e ART ou RRT de elaboração. Para o custo da construção, use a conta de <a href="/conteudos/quanto-custa-construir-casa/">quanto custa construir uma casa</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes</h2>
<h3>Posso construir com uma planta baixada da internet?</h3>
<p>Ela serve como referência do que você quer. Para aprovar e construir, a casa precisa de projeto adaptado ao lote e assinado por profissional habilitado. Copiar o projeto de outro autor também exige autorização dele.</p>
<h3>Qual é o menor terreno para construir uma casa?</h3>
<p>Em loteamentos novos, a Lei 6.766/1979 fixa lote mínimo de 125 m², com 5 m de frente, e admite exceção para urbanização específica e habitação de interesse social. O município pode exigir mais. Lote antigo e menor depende da situação do registro e da regra local.</p>
<h3>Dá para começar com 2 quartos e fazer o terceiro depois?</h3>
<p>Dá, e fica mais simples quando a ampliação nasce no projeto. Deixe definidos a posição do quarto futuro, a janela que não será bloqueada, a fundação e o lado do telhado que vai crescer. A segunda etapa também precisa caber na taxa de ocupação e passar pela prefeitura.</p>
<h3>Onde fica o carro em um terreno de 10 m de frente?</h3>
<p>Nas plantas de 50 e 72 m², a vaga descoberta usa o recuo de 5 m. Na de 102 m², a garagem coberta entra no corpo da casa e consome 15,50 m². Cobrir a vaga sobre o recuo depende da lei municipal.</p>
</section>
""" + fontes([
        (CODIGO_CIVIL, "Código Civil, arts. 1.301 e 1.302: distância de janelas e varandas até o vizinho"),
        (LEI_6766, "Lei 6.766/1979, art. 4º: lote mínimo em loteamentos"),
        (SP_ZONEAMENTO, "São Paulo, Lei 16.402/2016 consolidada, arts. 65 a 69 e Quadro 3: ocupação e recuos por zona"),
        (SP_AMBIENTES, "São Paulo, Anexo I do Decreto 57.776/2017: dimensões mínimas dos ambientes"),
        (LEI_6496, "Lei 6.496/1977: Anotação de Responsabilidade Técnica"),
        (LEI_12378, "Lei 12.378/2010: Registro de Responsabilidade Técnica"),
    ], nota="As plantas são ilustrativas, com áreas aproximadas. As contas de recuo e de móveis são exemplos demonstrativos; use os índices do seu município."),
    "decision": decisao(
        "Transforme a planta escolhida no projeto da sua casa",
        "Envie o município, as medidas do terreno, o número de quartos e o modelo ou desenho de que você gostou. A CONFENGE adapta a planta ao lote e pode reunir arquitetura, estrutura e instalações na mesma proposta.",
        CONTATO,
        "Pedir proposta para a minha casa",
        SLUG,
        "Olá. Escolhi uma planta de casa e quero o projeto para o meu terreno. Posso enviar município, medidas do lote e número de quartos.",
    ),
    "aside": [
        ("/conteudos/alvara-de-construcao-como-tirar/", "Alvará de construção: como tirar"),
        ("/conteudos/quanto-custa-construir-casa/", "Quanto custa construir uma casa"),
        ("/projeto-estrutural-residencial/", "Projeto estrutural residencial"),
    ],
}


def desenho() -> str:
    # lote deitado: 20 m = 720 px (36 px/m); rua à esquerda
    x, y, e = 150, 150, 36
    b = r(0, 60, 96, 540, "#c9ced4", "none", 0) + l(48, 90, 48, 570, "#fff", 6, 'stroke-dasharray="34 26"')
    b += f'<g transform="rotate(-90 126 330)">{t(126, 345, "rua", 44)}</g>'
    b += r(x, y, 20 * e, 10 * e, "#eaf1df", INK, 6, 'stroke-dasharray="20 12"')
    b += r(x + 5 * e, y + 1.5 * e, 15 * e, 7 * e, LIME, INK, 7)
    b += t(x + 12.5 * e, y + 5 * e - 14, "7 x 15 m", 64) + t(x + 12.5 * e, y + 5 * e + 48, "105 m² para a casa", 46)
    b += cota(x, x + 5 * e, y + 5 * e + 14, "5 m", RED, -24)
    b += cota(x, x + 20 * e, 118, "lote de 20 m", INK, -26)
    b += l(x + 20 * e + 34, y, x + 20 * e + 34, y + 10 * e, INK, 4) + l(x + 20 * e + 18, y, x + 20 * e + 50, y, INK, 4)
    b += l(x + 20 * e + 18, y + 10 * e, x + 20 * e + 50, y + 10 * e, INK, 4) + t(x + 20 * e + 62, y + 5 * e + 16, "10 m", 48, INK, "start")
    b += l(x + 12.5 * e, y + 4, x + 12.5 * e, y + 1.5 * e - 6, RED, 5) + t(x + 12.5 * e + 16, y + 42, "1,5 m", 42, RED, "start")
    b += l(x + 12.5 * e, y + 8.5 * e + 6, x + 12.5 * e, y + 10 * e - 4, RED, 5) + t(x + 12.5 * e + 16, y + 10 * e - 13, "1,5 m", 42, RED, "start")
    return b + t(600, 590, "Os recuos limitam antes da taxa de 70%", 46)
