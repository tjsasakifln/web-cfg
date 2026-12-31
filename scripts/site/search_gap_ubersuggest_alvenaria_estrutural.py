"""Guia de 28/12/2026: alvenaria estrutural (reconhecer, blocos, cortes e abertura de vão)."""

from __future__ import annotations

from guide_technical_figures import CONC, DARK, INK, RED, SOIL, l, r, seta, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela

DESTINO = "/projeto-estrutural-residencial/#contato-projetos"
SLUG = "alvenaria-estrutural"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "projeto-estrutural-residencial",
    "journey": "obra",
    "theme": "Estruturas",
    "stage": "antes",
    "reason": "Bloco estrutural tem 12,1 mil buscas mensais no Ubersuggest Brasil e alvenaria estrutural, 5,4 mil. Mostra como reconhecer a parede, as classes de bloco e a conta da carga ao abrir um vão, e leva à verificação e ao projeto de reforço.",
    "title": "Alvenaria estrutural: o que não se pode cortar",
    "h1": "Alvenaria estrutural: como reconhecer a parede, escolher o bloco e saber o que não se corta",
    "description": "Veja como reconhecer uma parede de alvenaria estrutural, a diferença entre bloco estrutural e de vedação e o que fazer antes de abrir vão ou rasgo.",
    "image": "/assets/guias/alvenaria-estrutural.jpg",
    "image_alt": "Parede de blocos com vão aberto e a carga da laje concentrada nas duas laterais",
    "search": "alvenaria estrutural bloco estrutural diferença entre bloco estrutural e de vedação pode quebrar parede de alvenaria estrutural como saber se a parede é estrutural bloco estrutural precisa de coluna medidas resistência mpa nbr 16868 nbr 6136 rasgo tubulação abrir vão",
    "toc": [("resposta", "Pode quebrar a parede?"), ("reconhecer", "Como reconhecer"), ("bloco", "Bloco estrutural ou de vedação"), ("cortes", "O que não se corta"), ("vao", "A conta de um vão"), ("projeto", "O que o projeto define"), ("antes", "Antes de abrir"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="resposta">
<h2>Pode quebrar parede de alvenaria estrutural?</h2>
<p><strong>Não sem cálculo e projeto de um profissional habilitado, porque na alvenaria estrutural a própria parede segura a laje e os andares de cima.</strong> Nela, os blocos fazem o trabalho que pilares e vigas fazem no prédio de concreto. Abrir uma porta, alargar uma passagem ou rasgar a parede para um cano retira parte desse apoio. Algumas aberturas são possíveis, com verificação, escoramento e reforço definidos antes da obra.</p>
{figura(SLUG, "Parede de blocos com vão aberto: as setas da laje se concentram nas laterais da abertura", "A carga que descia pelo trecho retirado não some. Ela desvia para as laterais do vão.")}
<p>A referência de projeto é a <strong>ABNT NBR 16868-1:2020</strong>. Ela substituiu as normas separadas para blocos de concreto e cerâmicos, por isso textos antigos ainda citam as NBR 15961 e 15812.</p>
</section>
<section id="reconhecer">
<h2>Como saber se a parede é estrutural</h2>
<p>O projeto estrutural é a melhor prova, conferido com o que foi construído. As outras pistas ajudam a levantar a suspeita, e nenhuma delas, sozinha, libera a marreta.</p>
{tabela("Pistas para reconhecer a parede", ["O que observar", "O que indica", "Força da pista"], [
    ("Projeto estrutural com elevação das paredes e fiadas", "Mostra quais paredes são portantes", "A mais forte"),
    ("Manual do proprietário ou memorial do prédio", "Costuma informar o sistema e as restrições", "Forte"),
    ("Nenhum pilar nem viga dentro do apartamento", "O apoio provavelmente são as paredes", "Forte"),
    ("Paredes na mesma posição em todos os andares", "Caminho contínuo da carga", "Média"),
    ("Bloco com furos na vertical, visível no shaft ou na caixa elétrica", "Compatível com função estrutural", "Média"),
    ("Som oco ou parede fina", "Bloco estrutural também é oco", "Não serve"),
])}
<p>Há dois enganos comuns. O primeiro é medir a espessura: um bloco de 14 cm com 2 cm de revestimento por face dá 18 cm, mas existe bloco com função estrutural de 9 cm. O segundo é achar que só a parede externa sustenta. Em muitos edifícios, as divisórias entre quartos recebem a laje dos dois lados.</p>
<p>Pilares na garagem não descartam a alvenaria estrutural: em muitos prédios, eles sustentam as paredes portantes dos andares de cima. A verificação identifica o sistema antes de tratar qualquer parede como vedação.</p>
</section>
<section id="bloco">
<h2>Diferença entre bloco estrutural e bloco de vedação</h2>
<p><strong>O bloco estrutural tem resistência declarada para receber carga; o de vedação fecha o vão entre pilares e vigas.</strong> O cerâmico estrutural é assentado com os furos na vertical e traz a gravação EST. O número indica a resistência: EST60 corresponde a 60 kgf/cm², perto de 6 MPa. Na compra, bloco cerâmico sem a gravação EST é tratado como de vedação.</p>
<p><strong>Em prédio pronto, a falta dessa marca não libera a parede.</strong> Há edifícios antigos em que blocos comuns, sem gravação, sustentam a laje.</p>
<p>No bloco de concreto, o que conta é a classe:</p>
{tabela("Classes do bloco de concreto na edição de 2016 da NBR 6136", ["Classe", "Resistência (fbk)", "Uso"], [
    ("A", "8,0 MPa ou mais", "Estrutural; obrigatória abaixo do nível do solo"),
    ("B", "De 4,0 a menos de 8,0 MPa", "Estrutural"),
    ("C", "3,0 MPa ou mais", "<strong>Com ou sem função estrutural</strong>, com limite de pavimentos"),
])}
<p>A classe C derruba a regra de que “bloco de 3 MPa é só vedação”. Naquela edição, ela podia ser estrutural em até um pavimento com 9 cm de largura, dois com 11,5 cm e cinco com 14 ou 19 cm. Ver um bloco C na sua parede não prova que ela é divisória.</p>
<p>Essa edição foi <strong>cancelada em 27 de fevereiro de 2026</strong> e substituída pelas NBR 6136-1 e 6136-2. Os valores da tabela servem para entender prédios existentes. Para comprar blocos agora, peça ao projetista a especificação e ao fabricante o ensaio do lote pela edição de 2026.</p>
<h3>Medidas do bloco estrutural</h3>
{tabela("Medidas nominais mais usadas em blocos de concreto", ["Largura", "Altura", "Comprimento do bloco inteiro"], [
    ("14 cm", "19 cm", "29 ou 39 cm"),
    ("19 cm", "19 cm", "39 cm"),
    ("11,5 cm", "19 cm", "24, 36,5 ou 39 cm"),
    ("9 cm", "19 cm", "29 ou 39 cm"),
])}
<p>Somada a junta de 1 cm, o bloco de 29 ocupa 30 cm e o de 39 ocupa 40 cm. Daí nasce a modulação: uma parede de 3,00 m recebe dez blocos de 29 sem corte. Meio bloco, canaleta e peças de amarração completam a família.</p>
</section>
<section id="cortes">
<h2>O que não se corta na parede estrutural, e por quê</h2>
<p>A NBR 16868-1 pede que <strong>qualquer corte seja previsto no projeto</strong> e que o trecho cortado seja descontado da seção que resiste. Corte vertical com mais de 60 cm de comprimento faz a parede ser calculada como dois elementos separados. Tubo com água não pode ficar embutido na parede estrutural, exceto quando a manutenção não exigir corte.</p>
<p>O bloco explica a rigidez da regra. Em um bloco de concreto de 14 cm, a face mede no mínimo 25 mm nas classes A e B e 18 mm na classe C, pela edição de 2016. Um rasgo de 3 cm para embutir um cano <strong>atravessa a face inteira</strong> e abre os furos. Naquele trecho, resta inteira só a outra face, e a carga passa a descer fora do centro da parede.</p>
<ul>
<li><strong>Rasgo horizontal</strong> é o mais nocivo: corta o caminho de toda a carga que desce naquele comprimento.</li>
<li><strong>Ponto com graute e aço</strong>, comum em cantos, encontros e laterais de janelas, não pode ser perfurado sem projeto.</li>
<li><strong>Verga, contraverga e cinta</strong> são vigas dentro da parede. Cortar uma canaleta corta a armadura.</li>
</ul>
<p>Circula o limite de 40 cm para corte horizontal. Ele vem de norma anterior à de 2020, a NBR 15812-1:2010, que proibia cortes maiores. Era um teto para o projeto, e nunca uma licença para rasgar uma parede pronta.</p>
</section>
<section id="vao">
<h2>Quanto a carga aumenta ao abrir um vão</h2>
<p>Este exemplo é demonstrativo. Uma parede de 14 cm, em prédio de quatro pavimentos, recebe 80 kN por metro, cerca de 8 toneladas em cada metro. O morador quer abrir uma passagem de 1,00 m. A conta supõe que uma verga descarregue metade do peso em 40 cm de parede de cada lado.</p>
{tabela("Carga ao lado de um vão de 1,00 m", ["Etapa", "Conta", "Resultado"], [
    ("Carga sobre o trecho retirado", "80 × 1,00", "80 kN"),
    ("Parte que vai para cada lado", "80 ÷ 2", "40 kN"),
    ("Acréscimo em 40 cm de apoio", "40 ÷ 0,40", "100 kN/m"),
    ("Total ao lado do vão", "80 + 100", "<strong>180 kN/m, ou 2,25 vezes</strong>"),
])}
<p>Nesse modelo, o apoio da verga passa a receber mais que o dobro. Com menos parede ao lado do vão, o número sobe; com mais parede, a carga se espalha ao descer. O projeto pode concluir que o bloco aguenta, que falta uma viga de aço ou de concreto, ou que a abertura não cabe ali. Os andares de baixo entram na mesma verificação, porque a carga concentrada continua descendo.</p>
<p>A falta de trinca no dia seguinte não prova que o corte foi seguro. A <a href="/conteudos/trinca-na-parede/">trinca inclinada no canto do vão</a> pode aparecer meses depois, às vezes no vizinho, e uma parede sobrecarregada pode romper de repente, sem esse aviso.</p>
{meio("Quer integrar a sala ou alargar uma porta e não sabe o que a parede segura?", DESTINO, "Peça a verificação da abertura", SLUG)}
</section>
<section id="projeto">
<h2>O que o projeto de alvenaria estrutural define</h2>
<p>Em obra nova, as decisões que evitam quebra são tomadas antes da primeira fiada:</p>
<ul>
<li>planta da primeira e da segunda fiadas e a elevação de cada parede, bloco a bloco;</li>
<li>resistência do bloco, da argamassa, do graute e do prisma, que é o conjunto de blocos ensaiado;</li>
<li>pontos grauteados, armaduras, vergas e contravergas;</li>
<li>amarração entre paredes e <a href="/conteudos/junta-de-dilatacao/">juntas de dilatação e de controle</a>;</li>
<li>caminho das instalações: eletrodutos nos furos verticais, trechos horizontais na laje, água e esgoto em shafts;</li>
<li>paredes que podem ser removidas no futuro, identificadas na planta.</li>
</ul>
<p>O retorno aparece no custo. Uma dissertação da UFU de 2026 orçou a mesma casa popular, com 42 m² de laje, em Araxá (MG): fundação, estrutura, vedação e revestimento somaram R$ 58.376 em alvenaria estrutural de bloco cerâmico e R$ 81.566 no sistema convencional, <strong>28% a menos</strong>. O sistema dispensa boa parte das fôrmas de pilares e vigas. Em troca, limita vãos grandes e reformas futuras, e por isso combina com plantas repetidas e bem definidas.</p>
</section>
<section id="antes">
<h2>O que fazer antes de abrir vão ou passar instalação</h2>
<ol>
<li><strong>Reúna os documentos.</strong> Peça ao síndico ou à construtora o projeto estrutural, o manual e o registro de reformas dos apartamentos acima e abaixo.</li>
<li><strong>Desenhe o que quer mudar.</strong> Largura, altura e posição do vão em relação aos cantos e às outras aberturas.</li>
<li><strong>Tente evitar o corte.</strong> Cano e fio podem correr por forro, sanca, rodapé técnico ou parede dupla de gesso. É a saída mais barata para a maioria das instalações.</li>
<li><strong>Peça a verificação.</strong> O engenheiro identifica o sistema, levanta as cargas e diz se a abertura é possível.</li>
<li><strong>Receba o projeto do reforço com ART.</strong> Ele traz o escoramento, a sequência de corte, a peça de reforço e o momento de retirar as escoras.</li>
<li><strong>Entregue ao condomínio antes de começar.</strong> A NBR 16280 organiza essa análise; veja <a href="/conteudos/reforma-em-condominio-sindico/">o que o síndico confere na reforma</a>.</li>
</ol>
<p><strong>A parede já foi cortada?</strong> Pare a obra, afaste as pessoas da área e chame um engenheiro para avaliar o escoramento. Fechar o rasgo com argamassa esconde o dano e não devolve o apoio. Se a laje cedeu, a trinca está crescendo ou há estalos, saia do local e acione a Defesa Civil pelo 199.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre bloco e parede estrutural</h2>
<h3>Bloco estrutural precisa de coluna?</h3>
<p>Em geral, não. A parede substitui a coluna, e o reforço vem de graute e aço dentro dos furos, onde o cálculo pede. Quando há essa armadura calculada, o sistema se chama alvenaria estrutural armada.</p>
<h3>Quantos andares a alvenaria estrutural aguenta?</h3>
<p>O número sai do cálculo, conforme carga, vento e resistência do bloco. O sistema aparece de casas térreas a prédios altos. Os limites de um, dois e cinco pavimentos citados aqui eram do bloco classe C, e não do sistema.</p>
<h3>Posso furar para pendurar quadro ou televisão?</h3>
<p>Furo de bucha é diferente de rasgo contínuo. Siga o manual do prédio e evite cantos, laterais de janelas e a faixa logo acima das portas. Passagem de ar-condicionado atravessa a parede e precisa de conferência no projeto.</p>
<h3>Posso usar bloco estrutural só para vedar?</h3>
<p>Pode. Ele pesa e custa mais que o de vedação comum, então a viga ou a laje que o recebe precisa ter essa carga prevista.</p>
</section>
""" + fontes([
        ("https://wwwp.feb.unesp.br/pbastos/alv.estrutural/Apost.%20Alvenaria%20Estrutural.pdf", "Unesp, P. S. Bastos, Alvenaria Estrutural (2021), com trechos das NBR 16868-1, 6136 e 15270-1"),
        ("https://www.target.com.br/pesquisa/normas-tecnicas/nbr16868", "Target Normas, situação da ABNT NBR 16868, partes 1 a 3"),
        ("https://cbic.org.br/wp-content/uploads/2026/03/boletim-de-normas-tecnicas-setor-da-construcao-civil-fev-e-mar26.pdf", "CBIC, boletim de normas de fevereiro e março de 2026: NBR 6136-1 e 6136-2"),
        ("https://normas.com.br/visualizar/abnt-nbr-nm/14326/abnt-nbr6136-1-blocos-vazados-de-concreto-para-alvenaria-parte-1-requisitos", "Target Normas, ABNT NBR 6136-1:2026"),
        ("https://prefeitura.pbh.gov.br/sites/default/files/estrutura-de-governo/obras-e-infraestrutura/cap07-24-08-29_0.pdf", "Prefeitura de Belo Horizonte, caderno de alvenarias e divisões, 2024"),
        ("https://repositorio.ufu.br/bitstream/123456789/50428/3/Avalia%c3%a7%c3%a3oComparativaSistemas.pdf", "UFU, Silva Júnior, comparação de cinco sistemas em habitação social, 2026"),
    ], nota="As contas são exemplos demonstrativos. A tabela de classes reproduz os requisitos da edição de 2016 da NBR 6136."),
    "decision": decisao(
        "Saiba o que a parede segura antes de abrir",
        "Envie a planta, fotos da parede dos dois lados, a cidade e o que pretende mudar. A CONFENGE identifica o sistema construtivo, verifica a abertura e define o reforço que ela pede, com documento técnico e ART para apresentar ao condomínio. Em obra nova, desenvolve o projeto estrutural da casa.",
        DESTINO, "Solicitar verificação da parede", SLUG,
        "Olá, CONFENGE. Li o guia de alvenaria estrutural e quero verificar uma parede. Cidade: ___. Casa ou apartamento e andar: ___. O que quero abrir ou passar: ___. Tenho o projeto do prédio: ___."),
    "aside": [("/conteudos/junta-de-dilatacao/", "Junta de dilatação"), ("/conteudos/trinca-na-parede/", "Trinca na parede: o que indica"), ("/conteudos/reforma-em-condominio-sindico/", "Reforma em condomínio: papel do síndico")],
}


def desenho() -> str:
    x0, y0, bw, bh = 60, 170, 90, 46
    b = r(0, 550, 1200, 80, SOIL, "none", 0) + r(40, 124, 800, 46, DARK, sw=5)
    for j in range(8):
        y, off = y0 + j * bh, 0 if j % 2 == 0 else -bw // 2
        for i in range(10):
            a, z = max(x0, x0 + off + i * bw), min(820, x0 + off + (i + 1) * bw)
            if z > a:
                b += r(a, y, z - a, bh, CONC, sw=3)
    b += r(330, 262, 220, 276, "#fff", INK, 6) + r(290, 216, 300, 46, "#e6d9a0", INK, 5)
    for x in (110, 220, 440, 660, 770):
        b += seta(x, 50, x, 116, INK, 8)
    for x in (268, 612):
        b += seta(x, 290, x, 520, RED, 20)
    b += t(440, 420, "vão", 50) + t(440, 602, "As laterais recebem o desvio", 46, RED)
    b += t(870, 100, "Carga da laje", 44, anchor="start") + t(870, 250, "Verga", 46, anchor="start") + l(596, 238, 858, 238, INK, 4)
    b += t(870, 380, "2,25 vezes", 58, RED, "start") + t(870, 440, "a carga aqui,", 44, RED, "start") + t(870, 492, "no exemplo", 44, RED, "start")
    return b
