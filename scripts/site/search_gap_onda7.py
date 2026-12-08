"""Onda 7: demanda de busca levantada pela pesquisa Antares de 07/12/2026.

Autocomplete do YouTube (pt-BR, Brasil) para 99 sementes de engenharia e
construção, cruzado com o inventário indexável do site. Os grupos técnicos
com mais sugestões sem página própria e com serviço dono no site viraram os
cinco guias abaixo: traço de concreto (E13 da matriz de 06/12), como ler o
projeto estrutural (E6), sondagem SPT (E4), fundação de casa e
dimensionamento de disjuntor.

Os valores da NBR 5410 vêm da tabela 36, da tabela 42 e da tabela 47
reproduzidas no guia de dimensionamento de um fabricante de cabos. Os valores
da NBR 6118 (tabela 7.1) e da NBR 12655 (condições de preparo) são citados
pelo tema e pela edição vigente; as contas dos exemplos foram refeitas em
script. Ver docs/campaigns/2026-12-07-antares-demanda-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

ESTRUTURAL = "/projeto-estrutural-concreto-armado/"
FUNDACOES = "/projeto-de-fundacoes/"
ELETRICO = "/projeto-eletrico/"
REVISAO = "/revisao-tecnica-projetos-engenharia/"
LAUDO_ESTRUTURAL = "/laudo-estrutural/"

PUBLICADO = "2026-12-07"
PUBLICADO_ROTULO = "7 de dezembro de 2026"
CONSULTA = "Consulta feita em 7 de dezembro de 2026."
ABNT = "https://www.abntcatalogo.com.br/"
PRYSMIAN = "https://br.prysmian.com/sites/default/files/atoms/files/Guia_de_Dimensionamento-Baixa_Tensao_Rev9.pdf"


def fontes(items: list[tuple[str, str]], nota: str = "") -> str:
    lis = "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in items)
    extra = f" {nota}" if nota else ""
    return (
        '<section id="fontes">\n<h2>Fontes consultadas</h2>\n'
        f"<ul>{lis}</ul>\n<p>{CONSULTA}{extra}</p>\n</section>\n"
    )


def decision(heading: str, text: str, href: str, label: str, cta_id: str, service_html: str, subject: str) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(href, label, cta_id, primary=True)}</p>
<p>{service_html} {whatsapp_line(subject)}</p>
"""


GUIDES = [
    # ------------------------------------------------------------------ E13
    {
        "slug": "traco-de-concreto",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas",
        "stage": "durante",
        "reason": "Grupo com mais sugestões sem página na pesquisa Antares de 07/12/2026 (traço para laje, viga, pilar, sapata, piso e 25 MPa); entrega a classe por uso e a conta de materiais por m³ e leva ao projeto estrutural.",
        "title": "Traço de concreto: classe por uso e conta de materiais",
        "h1": "Traço de concreto: qual classe usar em laje, viga, pilar e sapata e como calcular os materiais",
        "description": "Traço de concreto para laje, viga, pilar, sapata e piso: a classe mínima por ambiente, quando o concreto pode ser medido em volume e a conta de cimento, areia, brita e água por m³.",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da ferramenta de seção de concreto armado da CONFENGE",
        "search": "traço de concreto para laje viga pilar coluna sapata baldrame piso calçada traço 25 mpa fck 20 25 30 traço 1 2 3 quantos sacos de cimento por m3 meio traço betoneira concreto virado na obra usinado relação água cimento",
        "toc": [("resposta", "A resposta curta"), ("classe", "Classe por uso"), ("preparo", "Obra ou usina"), ("conta", "Conta de materiais"), ("rendimento", "Rendimento de um saco"), ("fontes", "Fontes")],
        "body": f"""
<section id="resposta">
<h2>A resposta curta</h2>
<p>O traço não começa na proporção de cimento, areia e brita. Começa na <strong>resistência característica (fck)</strong> e na <strong>relação água/cimento</strong> que o projeto estrutural exige para o ambiente da obra. O traço é a receita que atinge essas duas metas com os materiais disponíveis. Por isso a mesma proporção "1:2:3" dá concretos diferentes em obras diferentes: depende do cimento, da umidade da areia, da brita e, principalmente, da água.</p>
<p>Para laje, viga, pilar e sapata de concreto armado em área urbana, a classe usual é C25 ou superior. Nessa faixa, o concreto precisa ser dosado com cimento e agregados medidos em massa, ou comprado de central dosadora. A lata de 18 litros fica para concretos sem função estrutural.</p>
</section>
<section id="classe">
<h2>Classe mínima por ambiente</h2>
<p>A NBR 6118 define a classe de agressividade ambiental pelo local da obra e, a partir dela, a classe mínima de concreto e a relação água/cimento máxima do concreto armado. O projeto estrutural informa a classe adotada nas notas da prancha.</p>
<div class="table-scroll"><table>
<caption>Concreto armado: classe mínima e relação água/cimento máxima por classe de agressividade (NBR 6118, tabela 7.1)</caption>
<thead><tr><th scope="col">Classe de agressividade</th><th scope="col">Ambiente típico</th><th scope="col">Classe mínima</th><th scope="col">Água/cimento máxima</th></tr></thead>
<tbody>
<tr><th scope="row">I (fraca)</th><td>Rural ou submerso</td><td>C20</td><td>0,65</td></tr>
<tr><th scope="row">II (moderada)</th><td>Urbano</td><td>C25</td><td>0,60</td></tr>
<tr><th scope="row">III (forte)</th><td>Marinho ou industrial</td><td>C30</td><td>0,55</td></tr>
<tr><th scope="row">IV (muito forte)</th><td>Industrial agressivo ou respingo de maré</td><td>C40</td><td>0,45</td></tr>
</tbody>
</table></div>
<p>Uma casa na cidade cai, em geral, na classe II: laje, viga, pilar, sapata e viga baldrame com C25 e relação água/cimento de no máximo 0,60. Perto do mar, a classe sobe. Calçada, contrapiso e piso sem armadura estrutural não seguem essa tabela, mas o piso que recebe carro, carga ou máquina tem projeto próprio.</p>
</section>
<section id="preparo">
<h2>Concreto virado na obra ou usinado</h2>
<p>A NBR 12655 separa três condições de preparo, conforme a forma de medir os materiais e de controlar a água:</p>
<ul>
<li><strong>Condição A:</strong> cimento e agregados medidos em massa, com correção da água pela umidade da areia. Vale para todas as classes. É a condição das centrais dosadoras.</li>
<li><strong>Condição B:</strong> cimento medido em massa e agregados em volume, com a umidade da areia medida e compensada. Limitada às classes baixas, até C20.</li>
<li><strong>Condição C:</strong> agregados em volume e umidade apenas estimada, o caso típico da lata e da padiola. Limitada a C10 e C15.</li>
</ul>
<p>Na prática: laje, viga e pilar em C25 não podem ser feitos com a areia medida na lata. A escolha é entre o concreto usinado, com nota fiscal informando classe e abatimento, e a dosagem em massa com balança e controle de umidade. Em qualquer caso, os corpos de prova moldados na concretagem são a prova de que o fck foi atingido.</p>
</section>
<section id="conta">
<h2>Conta de materiais por m³</h2>
<p>Com o traço em massa definido pela dosagem (cimento : areia : brita, mais a relação água/cimento), o consumo de cimento por metro cúbico sai da soma dos volumes absolutos de cada material:</p>
<p><strong>C = (1.000 − ar) ÷ (1/γc + a/γa + p/γp + x)</strong></p>
<p>C é o consumo de cimento em kg/m³; a, p e x são as quantidades de areia, brita e água por quilo de cimento; γc, γa e γp são as massas específicas do cimento, da areia e da brita em kg/dm³; e o ar aprisionado entra em litros por m³.</p>
<div class="table-scroll"><table>
<caption>Exemplo de cálculo para o traço em massa 1 : 2,0 : 3,0 e água/cimento 0,55</caption>
<thead><tr><th scope="col">Dado ou resultado</th><th scope="col">Valor</th></tr></thead>
<tbody>
<tr><th scope="row">Massas específicas adotadas</th><td>cimento 3,10; areia 2,65; brita 2,70 kg/dm³</td></tr>
<tr><th scope="row">Ar aprisionado adotado</th><td>20 L/m³ (2%)</td></tr>
<tr><th scope="row">Soma dos volumes por kg de cimento</th><td>0,3226 + 0,7547 + 1,1111 + 0,55 = 2,7384 L</td></tr>
<tr><th scope="row">Cimento</th><td>980 ÷ 2,7384 = 357,9 kg/m³, cerca de 7,2 sacos de 50 kg</td></tr>
<tr><th scope="row">Areia seca</th><td>716 kg/m³</td></tr>
<tr><th scope="row">Brita</th><td>1.074 kg/m³</td></tr>
<tr><th scope="row">Água</th><td>197 L/m³, descontada a água que já vem na areia úmida</td></tr>
</tbody>
</table></div>
<p>O exemplo mostra o método. A proporção que atinge o fck do seu projeto vem da dosagem com os materiais da obra; com ela em mãos, a mesma conta dá a lista de compra.</p>
</section>
<section id="rendimento">
<h2>Quanto rende um saco de cimento</h2>
<p>No mesmo exemplo, um saco de 50 kg produz 50 ÷ 357,9 = 0,14 m³ de concreto. Isso enche cerca de 1,4 m² de laje maciça de 10 cm ou 1,75 m² de calçada de 8 cm. "Meio traço" é a mesma proporção com meio saco: o rendimento cai pela metade, e a água também. Para saber quantos metros cúbicos a peça pede, meça o volume antes de comprar: veja <a href="/conteudos/volume-de-concreto-calculo/">como calcular o volume de concreto</a> de sapatas, vigas, pilares e lajes.</p>
</section>
"""
        + fontes([
            (ABNT, "ABNT NBR 6118, Projeto de estruturas de concreto, edição vigente, tabela 7.1 (catálogo ABNT)"),
            (ABNT, "ABNT NBR 12655, Concreto de cimento Portland: preparo, controle, recebimento e aceitação, edição vigente (catálogo ABNT)"),
        ], "As massas específicas e o teor de ar do exemplo são valores adotados para ilustrar a conta."),
        "tools": tools_box(
            "Calcule o volume das peças na",
            [("/ferramentas/planilhas/concreto-volume/", "planilha de volume de concreto"), ("/ferramentas/secao-de-concreto-armado/", "confira a seção armada na ferramenta de concreto armado")],
        ),
        "decision": decision(
            "Defina a classe e o traço pelo projeto",
            "Envie a arquitetura e o endereço da obra. O projeto estrutural fixa a classe de agressividade, o fck, o cobrimento e as peças, e a concretagem passa a ter critério de compra e de aceitação.",
            ESTRUTURAL, "Ver o projeto estrutural de concreto armado", "guia-traco-projeto-estrutural",
            f'Se a obra já tem projeto e a dúvida é se ele está completo, a <a href="{REVISAO}">revisão técnica de projetos</a> confere notas, classes e detalhes antes da concretagem.',
            "a estrutura da sua obra",
        ),
        "aside": [("/conteudos/volume-de-concreto-calculo/", "Volume de concreto: como calcular"), ("/conteudos/taxa-de-aco-concreto-armado/", "Taxa de aço no concreto armado")],
        "tool_backlinks": [("ferramentas/secao-de-concreto-armado/index.html", "Vai concretar a peça? Veja <a href=\"/conteudos/traco-de-concreto/\">qual classe de concreto usar e quantos sacos de cimento pedir</a>.")],
    },
    # ------------------------------------------------------------------ E6
    {
        "slug": "como-ler-projeto-estrutural",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas",
        "stage": "durante",
        "reason": "Sugestões recorrentes na pesquisa Antares de 07/12/2026 (como ler projeto estrutural, como interpretar projeto de fundação); entrega o roteiro de leitura das pranchas e a decodificação da armadura e leva ao projeto e à revisão técnica.",
        "title": "Como ler um projeto estrutural: pranchas e armaduras",
        "h1": "Como ler um projeto estrutural: locação, formas, armaduras e notas da prancha",
        "description": "Roteiro para ler um projeto estrutural de concreto armado: a ordem das pranchas, o que cada uma mostra, como decodificar 4 ø 10 c/15 e o que conferir nas notas antes de executar.",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da ferramenta de seção de concreto armado da CONFENGE",
        "search": "como ler projeto estrutural como interpretar projeto de fundação planta de forma planta de locação de pilares armação de viga como ler ferragem n1 4 ø 10 c 15 cobrimento fck notas da prancha detalhamento de armadura tabela de aço",
        "toc": [("ordem", "A ordem das pranchas"), ("locacao", "Locação e fundação"), ("formas", "Formas"), ("armacao", "Armação"), ("notas", "Notas da prancha"), ("conferir", "Antes de executar")],
        "body": """
<section id="ordem">
<h2>A ordem das pranchas</h2>
<p>Um projeto estrutural de concreto armado é lido de baixo para cima, na ordem em que a obra acontece. A numeração muda de escritório para escritório, mas o conjunto costuma ter:</p>
<ol>
<li><strong>Locação de pilares e cargas na fundação:</strong> onde cada pilar nasce e quanto ele leva para o solo.</li>
<li><strong>Fundação:</strong> sapatas, blocos e estacas, com dimensões, cotas e armaduras.</li>
<li><strong>Formas de cada pavimento:</strong> o desenho das peças de concreto vistas de cima, com dimensões e níveis.</li>
<li><strong>Armação de vigas, pilares e lajes:</strong> o aço de cada peça, posição por posição.</li>
<li><strong>Escadas, reservatórios e detalhes:</strong> peças especiais desenhadas à parte.</li>
</ol>
<p>Cada prancha tem um carimbo com revisão e data. Antes de qualquer leitura, confira se todas as pranchas na obra estão na mesma revisão.</p>
</section>
<section id="locacao">
<h2>Locação e fundação</h2>
<p>A planta de locação amarra os pilares a dois eixos de referência, quase sempre com cotas acumuladas a partir de um ponto do terreno. Os pilares aparecem com nome (P1, P2…), seção e, em geral, a carga transmitida à fundação. A prancha de fundação mostra cada elemento com a mesma numeração do pilar que ele recebe: uma sapata S5 está sob o P5. Para sapatas, leia as dimensões em planta, a altura, a cota de assentamento e a armadura da malha; para estacas, o diâmetro, o comprimento previsto e o bloco de coroamento.</p>
<p>A cota de assentamento depende da sondagem. Se a obra encontra um solo diferente do previsto, quem decide é o projetista, não a equipe de campo. Veja <a href="/conteudos/sondagem-spt-como-ler/">como ler o boletim de sondagem SPT</a>.</p>
</section>
<section id="formas">
<h2>Planta de formas</h2>
<p>A planta de formas mostra as vigas (V1, V2…) com a seção escrita como largura × altura, por exemplo <strong>V4 14×40</strong>: 14 cm de largura e 40 cm de altura total, contando a laje. As lajes (L1, L2…) trazem a espessura (h = 10 cm) e o tipo: maciça, treliçada ou nervurada. Linhas tracejadas indicam peças abaixo do plano do desenho; os níveis aparecem em relação a uma referência fixada na prancha. Furos e rebaixos previstos para tubulação estão nessa planta: furo que não está desenhado não foi verificado no cálculo.</p>
</section>
<section id="armacao">
<h2>Como decodificar a armação</h2>
<p>Cada barra tem uma posição numerada (N1, N2…) com quantidade, bitola, espaçamento e comprimento. Alguns exemplos:</p>
<div class="table-scroll"><table>
<caption>Leitura das indicações de armadura</caption>
<thead><tr><th scope="col">Indicação</th><th scope="col">Leitura</th></tr></thead>
<tbody>
<tr><th scope="row">N1 – 4 ø 10 – C = 520</th><td>Posição 1: quatro barras de 10 mm com 520 cm de comprimento cada.</td></tr>
<tr><th scope="row">N5 – 26 ø 5,0 c/15 – C = 108</th><td>Posição 5: 26 estribos de 5 mm a cada 15 cm, com 108 cm de comprimento desenvolvido.</td></tr>
<tr><th scope="row">N3 – ø 8 c/12 (malha)</th><td>Barras de 8 mm a cada 12 cm na direção indicada pela seta.</td></tr>
<tr><th scope="row">2 ø 12,5 (porta-estribo)</th><td>Barras de montagem que dão forma à armação; não dispense sem consultar o projetista.</td></tr>
</tbody>
</table></div>
<p>O corte da viga mostra onde cada posição fica: barras inferiores para os momentos positivos, superiores sobre os apoios e estribos para o cisalhamento. Ao final da prancha, a tabela de aço soma o peso por bitola. Ela serve para comprar e para conferir a entrega da armação cortada e dobrada.</p>
</section>
<section id="notas">
<h2>Notas da prancha</h2>
<p>As notas gerais são parte do projeto e decidem a compra. Procure:</p>
<ul>
<li><strong>fck do concreto</strong> por elemento e a classe de agressividade adotada;</li>
<li><strong>cobrimento nominal</strong> de lajes, vigas, pilares e peças em contato com o solo;</li>
<li><strong>tipo de aço</strong> (CA-50 e CA-60) e as emendas permitidas;</li>
<li><strong>sequência de escoramento e retirada</strong>, quando indicada;</li>
<li><strong>sobrecargas consideradas</strong>: o uso previsto de cada ambiente.</li>
</ul>
<p>Se o uso mudar (uma área técnica vira terraço com jardim, por exemplo), a sobrecarga também muda e o projeto precisa ser revisto. Para o traço que atende ao fck das notas, veja <a href="/conteudos/traco-de-concreto/">traço de concreto: classe por uso</a>.</p>
</section>
<section id="conferir">
<h2>Antes de executar, confira</h2>
<ul>
<li>Todas as pranchas na mesma revisão e com o responsável técnico identificado.</li>
<li>Locação dos pilares batendo com a arquitetura em pelo menos dois eixos.</li>
<li>Furos de instalações desenhados na forma; os não previstos voltam ao projetista.</li>
<li>Cotas de fundação compatíveis com o terreno encontrado na escavação.</li>
<li>Peso da tabela de aço coerente com a armação recebida da fornecedora.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Para conferir uma seção ou um vão, use a",
            [("/ferramentas/secao-de-concreto-armado/", "ferramenta de seção de concreto armado"), ("/ferramentas/analise-de-viga-continua/", "análise de viga contínua")],
        ),
        "decision": decision(
            "Tire as dúvidas do projeto antes da concretagem",
            "Envie as pranchas e a revisão em uso. A revisão técnica aponta o que falta, o que diverge da arquitetura e o que precisa voltar ao projetista antes da obra.",
            REVISAO, "Solicitar revisão técnica do projeto", "guia-ler-estrutural-revisao",
            f'Se a obra ainda não tem projeto, o <a href="{ESTRUTURAL}">projeto estrutural de concreto armado</a> entrega locação, formas, armações e memória.',
            "o projeto da sua obra",
        ),
        "aside": [("/conteudos/taxa-de-aco-concreto-armado/", "Taxa de aço no concreto armado"), ("/conteudos/traco-de-concreto/", "Traço de concreto: classe por uso")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ E4
    {
        "slug": "sondagem-spt-como-ler",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-de-fundacoes",
        "theme": "Fundações",
        "stage": "antes",
        "reason": "Sugestões da pesquisa Antares de 07/12/2026 (como ler sondagem SPT, projeto de fundação) e lacuna E4 da matriz de 06/12; entrega a leitura do boletim e leva ao projeto de fundações.",
        "title": "Sondagem SPT: como ler o boletim antes da fundação",
        "h1": "Sondagem SPT: como ler o boletim antes de escolher a fundação",
        "description": "Como ler um boletim de sondagem SPT: o que é o N-SPT, como interpretar camadas, nível d'água e impenetrável, as faixas de compacidade e consistência e o que o boletim não responde.",
        "image": "/assets/tool-showcase/geotecnia-cpt-estacas.jpg",
        "image_alt": "Ilustração da ferramenta de geotecnia, CPT e estacas da CONFENGE",
        "search": "sondagem spt como ler boletim de sondagem n spt número de golpes nbr 6484 sondagem a percussão nível d'água impenetrável compacidade consistência argila mole areia fofa quantos furos de sondagem preço sondagem de solo casa",
        "toc": [("ensaio", "O ensaio"), ("boletim", "O boletim"), ("faixas", "Compacidade e consistência"), ("limites", "O que não responde"), ("fontes", "Fontes")],
        "body": f"""
<section id="ensaio">
<h2>O que é o ensaio SPT</h2>
<p>A sondagem a percussão com SPT (Standard Penetration Test), regida pela NBR 6484, abre um furo no terreno e, a cada metro, crava um amostrador padronizado com um martelo de 65 kg caindo de 75 cm. Conta-se o número de golpes para cravar o amostrador em três trechos de 15 cm. O <strong>N-SPT</strong> é a soma dos golpes dos dois últimos trechos, ou seja, dos 30 cm finais. O amostrador também traz uma amostra do solo, que é classificada pela textura e pela cor.</p>
<p>Quanto maior o N-SPT, mais resistente é o solo naquele metro. É o dado de entrada mais comum para escolher o tipo de fundação e estimar a profundidade de apoio.</p>
</section>
<section id="boletim">
<h2>Como ler o boletim</h2>
<p>Cada furo tem um boletim (perfil individual). Leia nesta ordem:</p>
<ol>
<li><strong>Identificação:</strong> número do furo, cota da boca do furo e posição na planta de locação dos furos.</li>
<li><strong>Coluna de golpes:</strong> os três números por metro e o N-SPT. Um gráfico ao lado mostra o N-SPT ao longo da profundidade.</li>
<li><strong>Descrição das camadas:</strong> tipo de solo (argila, silte, areia, com mistura), cor e a compacidade ou consistência.</li>
<li><strong>Nível d'água:</strong> a profundidade em que a água apareceu e a leitura depois da estabilização. Ele muda a escavação, a escolha da estaca e a impermeabilização.</li>
<li><strong>Critério de paralisação:</strong> o motivo de o furo terminar, como impenetrável ao amostrador ou profundidade especificada. Impenetrável à percussão não significa rocha: pode ser um matacão ou uma camada muito compacta.</li>
</ol>
<p>Compare os furos entre si. Camadas que mudam muito de um furo para outro indicam terreno heterogêneo, e o projeto precisa tratar cada região.</p>
</section>
<section id="faixas">
<h2>Compacidade e consistência pelo N-SPT</h2>
<p>O boletim classifica o solo pelas faixas de N-SPT da NBR 6484. A edição de 2001 da norma adota estes estados:</p>
<div class="table-scroll"><table>
<caption>Estados do solo pelo N-SPT (NBR 6484:2001)</caption>
<thead><tr><th scope="col">Areias e siltes arenosos</th><th scope="col">N-SPT</th><th scope="col">Argilas e siltes argilosos</th><th scope="col">N-SPT</th></tr></thead>
<tbody>
<tr><td>Fofa</td><td>até 4</td><td>Muito mole</td><td>até 2</td></tr>
<tr><td>Pouco compacta</td><td>5 a 8</td><td>Mole</td><td>3 a 5</td></tr>
<tr><td>Medianamente compacta</td><td>9 a 18</td><td>Média</td><td>6 a 10</td></tr>
<tr><td>Compacta</td><td>19 a 40</td><td>Rija</td><td>11 a 19</td></tr>
<tr><td>Muito compacta</td><td>acima de 40</td><td>Dura</td><td>acima de 19</td></tr>
</tbody>
</table></div>
<p>Uma camada de argila mole ou muito mole logo abaixo da superfície, mesmo fina, é o sinal mais importante do boletim para uma casa: ela recalca com o tempo e costuma afastar a sapata rasa daquele ponto.</p>
</section>
<section id="limites">
<h2>O que o boletim não responde</h2>
<p>O boletim descreve o solo nos pontos sondados. Ele não escolhe a fundação, não dá a tensão admissível pronta e não informa o solo entre os furos. A escolha sai do cruzamento com as cargas da estrutura, feito pelo projetista de fundações. O número e a posição dos furos seguem a norma de programação de sondagens e a área construída. Uma sondagem com poucos furos para a área deixa o projeto sem base para uma parte da obra.</p>
<p>Para ver como o tipo de fundação muda com o terreno, leia <a href="/conteudos/fundacao-de-casa-qual-escolher/">fundação de casa: sapata, radier ou estaca</a>.</p>
</section>
"""
        + fontes([
            (ABNT, "ABNT NBR 6484, Solo: sondagem de simples reconhecimento com SPT, método de ensaio (catálogo ABNT)"),
            (ABNT, "ABNT NBR 8036, Programação de sondagens de simples reconhecimento dos solos para fundações de edifícios (catálogo ABNT)"),
        ], "A tabela de estados reproduz a classificação da edição de 2001 da NBR 6484; confira a edição citada no seu boletim."),
        "tools": tools_box(
            "Com o perfil do terreno, estime a capacidade de estacas na",
            [("/ferramentas/geotecnia-cpt-estacas/", "ferramenta de geotecnia, CPT e estacas"), ("/ferramentas/planilhas/sapata-pressao/", "confira a pressão de uma sapata na planilha")],
        ),
        "decision": decision(
            "Transforme a sondagem em fundação",
            "Envie os boletins, a planta de locação dos furos e as cargas ou a arquitetura. O projeto de fundações escolhe o tipo, a cota e as dimensões a partir desses dados.",
            FUNDACOES, "Ver o projeto de fundações", "guia-sondagem-fundacoes",
            'Ainda sem sondagem? A proposta do <a href="/projeto-de-fundacoes/">projeto de fundações</a> indica a investigação necessária para a área da obra.',
            "a fundação da sua obra",
        ),
        "aside": [("/conteudos/capacidade-carga-estaca/", "Capacidade de carga de estaca"), ("/conteudos/fundacao-de-casa-qual-escolher/", "Fundação de casa: qual escolher")],
        "tool_backlinks": [("ferramentas/geotecnia-cpt-estacas/index.html", "Tem um boletim SPT em vez de CPT? Veja <a href=\"/conteudos/sondagem-spt-como-ler/\">como ler a sondagem SPT antes da fundação</a>.")],
    },
    # ------------------------------------------------------------------ fundação de casa
    {
        "slug": "fundacao-de-casa-qual-escolher",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-de-fundacoes",
        "theme": "Fundações",
        "stage": "antes",
        "reason": "Sugestões da pesquisa Antares de 07/12/2026 (fundação de casa simples, em terreno em declive ou úmido, viga baldrame, sapata, radier); entrega o quadro de escolha e leva ao projeto de fundações.",
        "title": "Fundação de casa: sapata, radier, estaca ou baldrame",
        "h1": "Fundação de casa: como escolher entre sapata, radier e estaca, e onde entra a viga baldrame",
        "description": "Fundação de casa térrea ou sobrado: quando cabe sapata, radier ou estaca, o papel da viga baldrame, o que muda em terreno em declive ou úmido e o que o projeto precisa receber.",
        "image": "/assets/tool-showcase/radier-solo-elastico.jpg",
        "image_alt": "Ilustração da ferramenta de radier sobre solo elástico da CONFENGE",
        "search": "fundação de casa qual a melhor fundação para casa térrea sobrado sapata isolada sapata corrida radier estaca broca estaca escavada viga baldrame o que é viga baldrame fundação em terreno em declive terreno úmido fundação simples passo a passo",
        "toc": [("tipos", "Os tipos"), ("quadro", "Quadro de escolha"), ("baldrame", "Viga baldrame"), ("terreno", "Declive e umidade"), ("projeto", "O que o projeto precisa")],
        "body": """
<section id="tipos">
<h2>Os tipos de fundação de uma casa</h2>
<p>A fundação leva o peso da casa para uma camada de solo capaz de suportá-lo sem recalques que trinquem paredes. Há duas famílias:</p>
<ul>
<li><strong>Rasas (diretas):</strong> apoiam-se perto da superfície e espalham a carga numa área maior. São a sapata isolada (sob cada pilar), a sapata corrida (sob paredes) e o radier (uma laje sob toda a casa).</li>
<li><strong>Profundas:</strong> levam a carga a camadas mais resistentes, pela ponta e pelo atrito lateral. Em casas, as mais comuns são a estaca escavada (incluindo a broca manual), a hélice contínua e a estaca pré-moldada, sempre com um bloco de coroamento no topo.</li>
</ul>
</section>
<section id="quadro">
<h2>Quadro de escolha</h2>
<div class="table-scroll"><table>
<caption>Quando cada fundação costuma caber numa casa</caption>
<thead><tr><th scope="col">Tipo</th><th scope="col">Situação favorável</th><th scope="col">Sinal contrário</th></tr></thead>
<tbody>
<tr><th scope="row">Sapata isolada</th><td>Solo resistente perto da superfície e estrutura de pilares e vigas.</td><td>Argila mole nas primeiras camadas ou nível d'água alto na cota de apoio.</td></tr>
<tr><th scope="row">Sapata corrida</th><td>Paredes portantes (alvenaria estrutural) sobre solo resistente raso.</td><td>Cargas concentradas em poucos pilares.</td></tr>
<tr><th scope="row">Radier</th><td>Solo de resistência média e homogêneo, cargas distribuídas, casa térrea.</td><td>Terreno heterogêneo, aterro não compactado ou declive acentuado.</td></tr>
<tr><th scope="row">Estaca com bloco</th><td>Solo fraco na superfície e camada resistente mais funda; vizinhos sensíveis a recalque.</td><td>Matacões ou rocha rasa, que impedem a escavação prevista.</td></tr>
</tbody>
</table></div>
<p>O quadro ajuda a entender a conversa com o projetista, mas a escolha sai da sondagem cruzada com as cargas. Duas casas iguais em terrenos vizinhos podem ter fundações diferentes. Veja <a href="/conteudos/sondagem-spt-como-ler/">como ler o boletim de sondagem SPT</a> e <a href="/conteudos/radier-o-que-e/">o que é radier e quando usar</a>.</p>
</section>
<section id="baldrame">
<h2>Onde entra a viga baldrame</h2>
<p>A viga baldrame é a viga de concreto armado que corre no nível do terreno, ligando sapatas ou blocos e recebendo as paredes do térreo. Ela não substitui a fundação: distribui as cargas das paredes até os pilares e amarra os elementos entre si. Por ficar em contato com o solo, pede impermeabilização no topo e nas laterais, para a umidade não subir pela alvenaria, e o cobrimento de armadura previsto no projeto para peças enterradas.</p>
<p>"Baldrame direto no chão", sem sapata nem estaca, funciona como uma sapata corrida estreita. Só é adequado quando o projeto verificou o solo para isso.</p>
</section>
<section id="terreno">
<h2>Terreno em declive ou úmido</h2>
<ul>
<li><strong>Declive:</strong> a fundação acompanha o terreno em degraus, com as cotas de apoio sempre em solo natural, nunca em aterro lançado. Cortes e aterros pedem contenção quando a altura cresce: veja <a href="/conteudos/muro-de-arrimo-calculo/">muro de arrimo: como calcular</a> e <a href="/conteudos/corte-e-aterro-calculo/">corte e aterro</a>.</li>
<li><strong>Nível d'água raso:</strong> dificulta a escavação de sapatas e brocas e favorece estacas executadas sem escavação a céu aberto. A drenagem e a impermeabilização entram no mesmo projeto.</li>
<li><strong>Aterro recente:</strong> não serve de apoio sem compactação controlada; em geral a fundação atravessa o aterro.</li>
</ul>
</section>
<section id="projeto">
<h2>O que o projeto de fundações precisa receber</h2>
<ul>
<li>Sondagem com boletins e planta de locação dos furos.</li>
<li>Planta de cargas dos pilares, ou a arquitetura para o projeto estrutural calculá-las.</li>
<li>Levantamento planialtimétrico, quando há desnível.</li>
<li>Situação dos vizinhos: construções encostadas, muros e subsolos.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Para simular uma solução, use a",
            [("/ferramentas/radier-solo-elastico/", "ferramenta de radier sobre solo elástico"), ("/ferramentas/geotecnia-cpt-estacas/", "estimativa de estacas pelo CPT"), ("/ferramentas/planilhas/sapata-pressao/", "planilha de pressão na sapata")],
        ),
        "decision": decision(
            "Escolha a fundação com projeto",
            "Envie a sondagem, a arquitetura e o endereço. O projeto de fundações define o tipo, a cota, as dimensões e as armaduras, com locação e memória para a obra.",
            FUNDACOES, "Ver o projeto de fundações", "guia-fundacao-casa-projeto",
            f'A fundação e a estrutura são calculadas em conjunto quando o <a href="{ESTRUTURAL}">projeto estrutural de concreto armado</a> também faz parte do escopo.',
            "a fundação da sua casa",
        ),
        "aside": [("/conteudos/radier-o-que-e/", "Radier: o que é e quando usar"), ("/conteudos/sondagem-spt-como-ler/", "Sondagem SPT: como ler")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ disjuntor
    {
        "slug": "como-dimensionar-disjuntor",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-eletrico",
        "theme": "Instalações elétricas",
        "stage": "antes",
        "reason": "Grupo com muitas sugestões sem página na pesquisa Antares de 07/12/2026 (como dimensionar disjuntor, disjuntor do chuveiro, disjuntor desarmando, quadro de distribuição); entrega a conta com a NBR 5410 e leva ao projeto elétrico.",
        "title": "Como dimensionar disjuntor: corrente, cabo e exemplo",
        "h1": "Como dimensionar o disjuntor: corrente do circuito, capacidade do cabo e exemplo do chuveiro",
        "description": "Como dimensionar o disjuntor pela NBR 5410: corrente de projeto, capacidade do cabo no eletroduto, fator de agrupamento, seção mínima, quando usar DR e o exemplo do chuveiro de 7.500 W.",
        "image": "/assets/tool-showcase/diagrama-unifilar.jpg",
        "image_alt": "Ilustração da ferramenta de diagrama unifilar da CONFENGE",
        "search": "como dimensionar disjuntor qual disjuntor para chuveiro 7500w 220v disjuntor para tomada iluminação bitola do fio disjuntor desarmando sozinho disjuntor dr idr obrigatório quadro de distribuição nbr 5410 capacidade de corrente cabo 2,5 4 6 10 mm",
        "toc": [("regra", "A regra"), ("cabo", "Capacidade do cabo"), ("exemplo", "Exemplo do chuveiro"), ("minimos", "Mínimos e DR"), ("desarmando", "Disjuntor desarmando"), ("fontes", "Fontes")],
        "body": f"""
<section id="regra">
<h2>A regra de dimensionamento</h2>
<p>O disjuntor protege o <strong>cabo</strong>, não o aparelho. A NBR 5410 pede que a corrente nominal do disjuntor (In) fique entre a corrente de projeto do circuito (Ib) e a capacidade de condução de corrente do cabo nas condições de instalação (Iz):</p>
<p><strong>Ib ≤ In ≤ Iz</strong></p>
<p>Ib é a potência dividida pela tensão (I = P ÷ V, em circuitos monofásicos de cargas resistivas). Iz vem da tabela de capacidade da norma, corrigida pelos fatores de temperatura e de agrupamento. Se o disjuntor for maior que o cabo suporta, o cabo aquece antes de o disjuntor desarmar.</p>
</section>
<section id="cabo">
<h2>Capacidade do cabo em eletroduto embutido</h2>
<div class="table-scroll"><table>
<caption>Cobre com isolação de PVC, 70 °C, ambiente a 30 °C, método B1 (eletroduto embutido em alvenaria), dois condutores carregados (NBR 5410, tabela 36)</caption>
<thead><tr><th scope="col">Seção (mm²)</th><th scope="col">Iz (A)</th></tr></thead>
<tbody>
<tr><th scope="row">1,5</th><td>17,5</td></tr>
<tr><th scope="row">2,5</th><td>24</td></tr>
<tr><th scope="row">4</th><td>32</td></tr>
<tr><th scope="row">6</th><td>41</td></tr>
<tr><th scope="row">10</th><td>57</td></tr>
<tr><th scope="row">16</th><td>76</td></tr>
</tbody>
</table></div>
<p>Quando vários circuitos dividem o mesmo eletroduto, a capacidade cai. Pela tabela 42 da norma, para condutores em feixe ou em conduto fechado, o fator é 0,80 com dois circuitos, 0,70 com três e 0,65 com quatro.</p>
</section>
<section id="exemplo">
<h2>Exemplo: chuveiro de 7.500 W em 220 V</h2>
<ol>
<li><strong>Corrente de projeto:</strong> 7.500 ÷ 220 = 34,1 A.</li>
<li><strong>Disjuntor:</strong> o valor comercial logo acima é 40 A.</li>
<li><strong>Cabo, circuito sozinho no eletroduto:</strong> 6 mm² suporta 41 A. Vale 34,1 ≤ 40 ≤ 41: atende.</li>
<li><strong>Cabo, dividindo o eletroduto com outro circuito:</strong> 41 × 0,80 = 32,8 A, menor que 40 A. O 6 mm² deixa de atender. Com 10 mm², 57 × 0,80 = 45,6 A: atende.</li>
</ol>
<p>O exemplo mostra por que trocar só o disjuntor que "desarma muito" por um maior é perigoso: o cabo continua o mesmo. Em circuitos longos, confira também a queda de tensão: veja <a href="/conteudos/queda-de-tensao-calculo/">como calcular a queda de tensão</a>.</p>
</section>
<section id="minimos">
<h2>Seções mínimas e proteção DR</h2>
<ul>
<li><strong>Seção mínima de cobre (tabela 47):</strong> 1,5 mm² em circuitos de iluminação e 2,5 mm² em circuitos de força, como as tomadas.</li>
<li><strong>Disjuntor das tomadas de uso geral em 2,5 mm²:</strong> com Iz de 24 A, o disjuntor de 20 A atende enquanto o circuito estiver sozinho no eletroduto. Agrupado com outro circuito, 24 × 0,80 = 19,2 A, e o disjuntor precisa baixar para 16 A ou o cabo subir para 4 mm².</li>
<li><strong>Dispositivo DR de alta sensibilidade (30 mA):</strong> a NBR 5410 exige proteção diferencial-residual nos circuitos de banheiros, cozinhas, copas, lavanderias e áreas de serviço, áreas externas, garagens e tomadas internas que possam alimentar equipamentos na área externa. O DR protege as pessoas contra choque; o disjuntor protege o cabo.</li>
</ul>
</section>
<section id="desarmando">
<h2>Disjuntor desarmando sozinho</h2>
<ul>
<li><strong>Desarma depois de alguns minutos de uso:</strong> sobrecarga. O circuito tem mais carga do que foi previsto; divida a carga em outro circuito.</li>
<li><strong>Desarma na hora, com estalo:</strong> curto-circuito. Desligue e chame um eletricista antes de religar.</li>
<li><strong>O DR desarma, e não o disjuntor:</strong> fuga de corrente para a terra, comum em chuveiro com resistência danificada ou umidade em caixas.</li>
<li><strong>Disjuntor quente ou com cheiro de queimado:</strong> conexão frouxa ou disjuntor maior que o cabo. Pare de usar o circuito.</li>
</ul>
<p>Para somar as cargas da casa e conferir o padrão de entrada, veja a <a href="/conteudos/planilha-demanda-eletrica-residencial/">planilha de demanda elétrica residencial</a>.</p>
</section>
"""
        + fontes([
            (PRYSMIAN, "Guia de dimensionamento de cabos para baixa tensão, Prysmian, com as tabelas 36, 42 e 47 da NBR 5410:2004"),
            (ABNT, "ABNT NBR 5410, Instalações elétricas de baixa tensão, edição vigente (catálogo ABNT)"),
        ]),
        "tools": tools_box(
            "Desenhe o quadro e confira os circuitos no",
            [("/ferramentas/diagrama-unifilar/", "editor de diagrama unifilar"), ("/ferramentas/planilhas/eletrica-queda-tensao-monofasica/", "calcule a queda de tensão na planilha monofásica")],
        ),
        "decision": decision(
            "Dimensione o quadro inteiro de uma vez",
            "Envie a planta com os pontos e a lista de aparelhos. O projeto elétrico define circuitos, cabos, disjuntores, DR e o quadro, com diagrama unifilar e memória de cálculo.",
            ELETRICO, "Ver o projeto elétrico", "guia-disjuntor-projeto-eletrico",
            'Para reforma com aumento de carga, o projeto confere também a entrada de energia e o pedido à concessionária.',
            "a instalação elétrica do seu imóvel",
        ),
        "aside": [("/conteudos/queda-de-tensao-calculo/", "Queda de tensão: como calcular"), ("/conteudos/planilha-demanda-eletrica-residencial/", "Planilha de demanda elétrica residencial")],
        "tool_backlinks": [("ferramentas/diagrama-unifilar/index.html", "Na dúvida sobre o disjuntor de cada circuito? Veja <a href=\"/conteudos/como-dimensionar-disjuntor/\">como dimensionar o disjuntor pelo cabo</a>.")],
    },
]
