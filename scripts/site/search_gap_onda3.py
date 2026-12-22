"""Onda 3: estruturas e fundações.

Demanda: autocomplete Google pt-BR (muro de arrimo, capacidade de carga de
estaca, treliça, momento de inércia, taxa de aço, radier, volume de concreto).
Ver docs/campaigns/2026-12-05-paginas-lacunas-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

ESTR = "/projeto-estrutural-concreto-armado/"
FUND = "/projetos/estruturas/"


def decision_estr(heading: str, text: str, tool_href: str, tool_label: str, cta_id: str, subject: str) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(tool_href, tool_label, cta_id, primary=True)}</p>
<p>Quando a conta vira obra, o <a href="{ESTR}">projeto estrutural de concreto armado</a> da CONFENGE dimensiona e detalha os elementos, com memorial e ART, e o <a href="{FUND}">projeto de estruturas e fundações</a> trata contenções e estacas. {whatsapp_line(subject)}</p>
"""


def wall_field(name: str, label: str, value: str, hint: str = "") -> str:
    described = (f"muro-{name}-dica " if hint else "") + f"muro-{name}-erro"
    hint_html = f'<p class="wall-hint" id="muro-{name}-dica">{hint}</p>' if hint else ""
    return (
        f'<div class="wall-field"><label for="muro-{name}">{label}</label>'
        f'<input id="muro-{name}" name="{name}" inputmode="decimal" autocomplete="off" maxlength="8" value="{value}" aria-describedby="{described}"/>'
        f'{hint_html}<p class="wall-error" id="muro-{name}-erro" role="alert"></p></div>'
    )


def wall_result(key: str, case: str, total: str, per_metre: str, parts: str) -> str:
    return (
        f'<li><span class="wall-case">{case}</span>'
        f'<span class="wall-total" data-saida="{key}-total">{total}</span>'
        f'<span data-saida="{key}-metro">{per_metre} kN por metro</span>'
        f'<span class="wall-parts" data-saida="{key}-partes">{parts}</span></li>'
    )


# Os valores publicados no HTML são os do exemplo (3 m × 10 m), iguais aos que
# assets/modelos/muro-arrimo.mjs calcula. tests/muro-arrimo.test.mjs confere.
WALL_CALCULATOR = f"""
<section id="calculadora" class="material-calc wall-calc" data-calculadora-muro>
<h2>Calculadora: quanto o terreno empurra o seu muro</h2>
<p>Informe a altura e o comprimento. Os três resultados mudam enquanto você digita: com o terreno seco, com um carro parado em cima e com água acumulada atrás do muro.</p>
<form novalidate>
<div class="material-calc-grid">
{wall_field("altura", "Altura do muro (m)", "3", "Do pé do muro até o nível do terreno de cima.")}
{wall_field("comprimento", "Comprimento do muro (m)", "10")}
</div>
<details class="wall-advanced">
<summary>Opções avançadas: solo, carga e nível da água</summary>
<div class="material-calc-grid">
{wall_field("gama", "Peso do solo (kN/m³)", "18")}
{wall_field("gamaSaturado", "Solo encharcado (kN/m³)", "20")}
{wall_field("atrito", "Ângulo de atrito (graus)", "30")}
{wall_field("sobrecarga", "Carga em cima (kPa)", "10", "10 kPa equivalem a cerca de 1 tonelada por m², valor comum para carro.")}
{wall_field("agua", "Altura da água (m)", "", "Atrás do muro, a partir do pé. Em branco, a água vai até o topo.")}
</div>
</details>
<button class="button button-primary" type="submit" disabled>Calcular o empurrão</button>
</form>
<ul class="wall-results" aria-label="Empurrão do terreno sobre o muro inteiro">
{wall_result("seco", "Seco", "27 toneladas", "27", "Só o solo.")}
{wall_result("carro", "Com carro", "37 toneladas", "37", "Solo: 27 t. Carga em cima: 10 t.")}
{wall_result("agua", "Com água", "60 toneladas", "60", "Água: 45 t. Solo: 15 t.")}
</ul>
<p class="wall-status" data-status role="status"></p>
<noscript><p>Os números acima são de um muro de 3 m de altura e 10 m de comprimento. Ative o JavaScript para calcular com as medidas do seu.</p></noscript>
<p>O resultado é a força horizontal sobre o muro inteiro, com 1 tonelada valendo cerca de 10 kN. A conta usa o método de Rankine para terreno plano em cima, parede vertical e solo sem coesão, como areia. O caso com água não soma o carro. Para construir ou reforçar o muro, um engenheiro usa esse empurrão com a sondagem do terreno e responde pelo projeto, com ART.</p>
</section>"""


GUIDES = [
    {
        "slug": "muro-de-arrimo-calculo",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Muro de arrimo: calculadora de empuxo, tipos e drenagem",
        "search_title": "Muro de arrimo: calculadora de empuxo, tipos e drenagem",
        "h1": "Muro de arrimo: calculadora do empuxo, tipos e verificações",
        "description": "Informe a altura do muro de arrimo e veja quanto o terreno empurra: seco, com carro em cima e com água atrás. Depois confira a conta passo a passo.",
        "modified": "2026-12-20",
        "modified_label": "20 de dezembro de 2026",
        "head": '<link rel="stylesheet" href="/assets/modelos/alvenaria.css"/>\n<link rel="stylesheet" href="/assets/modelos/muro-arrimo.css"/>\n<script type="module" src="/assets/modelos/muro-arrimo.mjs"></script>',
        "image": "/assets/tool-showcase/analise-de-viga-continua.jpg",
        "image_alt": "Ilustração de análise estrutural da CONFENGE",
        "search": "muro de arrimo calculadora de muro de arrimo como calcular cálculo empuxo rankine tipos de muro de arrimo gravidade concreto armado bloco drenagem barbacã muro de arrimo trinca caindo o que fazer verificação tombamento deslizamento",
        "toc": [("tipos", "Tipos de muro"), ("empuxo", "A conta passo a passo"), ("verificacoes", "As verificações"), ("drenagem", "Drenagem"), ("alerta", "Sinais de problema")],
        "opening": WALL_CALCULATOR,
        "body": """
<section id="tipos">
<h2>Tipos de muro de arrimo</h2>
<ul>
<li><strong>Gravidade</strong>: resiste pelo próprio peso. Pedra, concreto ciclópico, gabião ou solo-cimento. Usado em alturas pequenas e médias, com base larga.</li>
<li><strong>Flexão em concreto armado</strong>: perfil em L ou T invertido; o solo sobre a base ajuda a estabilizar. Mais esbelto, comum em lotes urbanos.</li>
<li><strong>Com contrafortes</strong>: muro de flexão com nervuras para alturas maiores.</li>
<li><strong>Bloco de concreto armado</strong>: blocos estruturais grauteados com armadura vertical e horizontal, sobre sapata corrida.</li>
<li><strong>Atirantado ou cortina</strong>: tirantes ancorados no solo; usado em cortes altos e escavações junto a vizinhos.</li>
</ul>
</section>
<section id="empuxo">
<h2>Cálculo do empuxo pelo método de Rankine</h2>
<p>Para solo arenoso sem coesão, com terrapleno horizontal e paramento vertical liso, o coeficiente de empuxo ativo é Ka = tan²(45° − fi/2), em que fi é o ângulo de atrito do solo. O empuxo por metro de muro é Ea = ½ × Ka × gama × H², em que gama é o peso específico do solo.</p>
<p><strong>Exemplo</strong>: muro de 3 m, solo com fi = 30° e peso específico gama = 18 kN/m³.</p>
<ul>
<li>Ka = tan²(30°) = 0,333</li>
<li>Ea = 0,5 × 0,333 × 18 × 3² = 27,0 kN por metro de muro, aplicado a H/3 = 1,0 m da base.</li>
<li>Com uma sobrecarga de 10 kPa no terreno, como um carro estacionado: Ka × q × H = 0,333 × 10 × 3 = 10,0 kN/m, aplicado a 1,5 m. Empuxo total de 37,0 kN/m.</li>
</ul>
<p>Se o dreno falhar e o solo ficar saturado até o topo, a água acrescenta ½ × 10 × 3² = 45 kN/m de pressão hidrostática, mais que o empuxo do solo. O solo encharcado, com 20 kN/m³, fica aliviado pela água e passa a empurrar 0,5 × 0,333 × (20 − 10) × 3² = 15 kN/m. A soma chega a 60 kN/m, contra 27 no terreno seco. É por isso que a drenagem não é detalhe.</p>
</section>
<section id="verificacoes">
<h2>As quatro verificações de estabilidade</h2>
<ol>
<li><strong>Tombamento</strong>: o momento estabilizante do peso do muro e do solo sobre a base precisa superar com folga o momento do empuxo em torno da ponta.</li>
<li><strong>Deslizamento</strong>: o atrito na base, somado ao empuxo passivo quando confiável, precisa superar o empuxo horizontal.</li>
<li><strong>Capacidade de carga</strong>: a tensão máxima sob a base não pode superar a que o solo suporta, e a resultante deve cair no terço central da base.</li>
<li><strong>Estabilidade global</strong>: o conjunto muro e terreno não pode escorregar por uma superfície de ruptura mais profunda.</li>
</ol>
<p>A NBR 11682, de estabilidade de encostas, fixa os fatores de segurança mínimos dessas verificações. Depois delas vem o dimensionamento estrutural das paredes e da base, pelas normas de concreto ou de alvenaria.</p>
</section>
<section id="drenagem">
<h2>Drenagem: o que decide a vida do muro</h2>
<p>Atrás do muro vai um material drenante, brita ou geocomposto, com manta geotêxtil para não colmatar, e um tubo dreno na base. Os barbacãs, furos no paramento, dão saída à água. Sem drenagem, a pressão da água se soma ao empuxo e a umidade atravessa o muro, causando manchas, eflorescência e corrosão da armadura.</p>
</section>
<section id="alerta">
<h2>Sinais de que o muro precisa de avaliação</h2>
<ul>
<li>Inclinação para fora ou barriga no paramento.</li>
<li>Trincas horizontais ou em escada, especialmente se estão abrindo.</li>
<li>Barbacãs secos depois de chuva forte, indicando dreno entupido.</li>
<li>Trincas no terreno ou no piso atrás do muro.</li>
</ul>
<p>Muro inclinando é situação de risco: isole a área abaixo e chame um engenheiro antes de qualquer reparo.</p>
</section>
""",
        "tools": tools_box(
            "Registre a conta em Excel na",
            [("/ferramentas/planilhas/muro-empuxo-ativo/", "planilha de empuxo ativo pelo modelo de Rankine"), ("/ferramentas/memorial-de-calculo/", "registre a conta no memorial de cálculo")],
        ),
        "decision": decision_estr(
            "Leve a conta do seu muro para uma planilha",
            "A planilha de empuxo ativo mostra também a altura em que a força age, usada na verificação de tombamento, para o terreno sem água.",
            "/ferramentas/planilhas/muro-empuxo-ativo/", "Abrir a planilha de empuxo", "guia-muro-arrimo-planilha",
            "o seu muro de arrimo",
        ),
        "aside": [("/conteudos/capacidade-carga-estaca/", "Capacidade de carga de estacas"), ("/conteudos/radier-o-que-e/", "Radier: o que é e quando usar")],
        "tool_backlinks": [],
    },
    {
        "slug": "capacidade-carga-estaca",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Capacidade de carga de estaca: métodos e exemplo",
        "h1": "Capacidade de carga de estaca: ponta, atrito lateral e fator de segurança",
        "description": "Como se calcula a capacidade de carga de uma estaca: resistência de ponta e lateral, métodos Aoki-Velloso e Décourt-Quaresma, o fator de segurança da NBR 6122 e um exemplo.",
        "image": "/assets/tool-showcase/geotecnia-cpt-estacas.jpg",
        "image_alt": "Ilustração da ferramenta de CPT e estacas da CONFENGE",
        "search": "capacidade de carga estaca como calcular aoki velloso décourt quaresma spt cpt hélice contínua escavada pré-moldada raiz strauss carga admissível nbr 6122 fator de segurança",
        "toc": [("parcelas", "Ponta e atrito"), ("metodos", "Métodos semiempíricos"), ("exemplo", "Exemplo"), ("seguranca", "Carga admissível")],
        "body": """
<section id="parcelas">
<h2>A estaca resiste pela ponta e pelo atrito lateral</h2>
<p>A capacidade de carga geotécnica de uma estaca é a soma de duas parcelas: a <strong>resistência de ponta</strong>, área da ponta vezes a resistência do solo na cota de apoio, e a <strong>resistência lateral</strong>, perímetro da estaca vezes a soma do atrito em cada camada atravessada. Em estacas longas em solo argiloso, o atrito costuma dominar; em estacas curtas apoiadas em areia compacta, a ponta pesa mais.</p>
<p>Além da capacidade geotécnica, a estaca precisa resistir como peça estrutural. A carga de projeto é a menor das duas.</p>
</section>
<section id="metodos">
<h2>Métodos semiempíricos</h2>
<p>No Brasil, os mais usados correlacionam a resistência com ensaios de campo:</p>
<ul>
<li><strong>Aoki-Velloso</strong>: parte da resistência de ponta do cone, medida no CPT ou estimada pelo N do SPT, com coeficientes por tipo de solo e fatores F1 e F2 por tipo de estaca.</li>
<li><strong>Décourt-Quaresma</strong>: usa diretamente o N do SPT, com coeficientes por tipo de solo e por tipo de estaca.</li>
</ul>
<p>Cada tipo de estaca, como pré-moldada cravada, escavada, hélice contínua, raiz ou Strauss, tem coeficientes próprios, porque o processo executivo muda o contato com o solo. Por isso, a mesma sondagem dá capacidades diferentes para estacas diferentes de mesmo diâmetro.</p>
</section>
<section id="exemplo">
<h2>Exemplo de montagem do cálculo</h2>
<p>Estaca de 30 cm de diâmetro e 10 m de comprimento. Área da ponta = 3,1416 × 0,30² ÷ 4 = 0,0707 m². Perímetro = 3,1416 × 0,30 = 0,942 m.</p>
<ul>
<li>Se o método indicar resistência de ponta de 3.000 kPa na cota de apoio: Rp = 0,0707 × 3.000 = 212 kN.</li>
<li>Se a soma do atrito ao longo do fuste for 40 kPa médios em 10 m: Rl = 0,942 × 10 × 40 = 377 kN.</li>
<li>Capacidade de carga geotécnica: R = 212 + 377 = 589 kN.</li>
</ul>
<p>Os valores de 3.000 e 40 kPa são ilustrativos: no projeto real, eles saem da sondagem, camada por camada, pelo método escolhido.</p>
</section>
<section id="seguranca">
<h2>Da capacidade à carga admissível</h2>
<p>A NBR 6122 adota fator de segurança global igual a 2 para capacidades obtidas por métodos semiempíricos, que pode ser reduzido quando há provas de carga, nas condições previstas na norma. No exemplo, a carga admissível geotécnica seria 589 ÷ 2 = 294,5 kN, arredondados para 295 kN, cerca de 29 toneladas-força. É comum comparar dois métodos e adotar o resultado mais conservador quando eles divergem muito.</p>
</section>
""",
        "tools": tools_box(
            "Calcule a resistência axial a partir de um ensaio de cone no",
            [("/ferramentas/geotecnia-cpt-estacas/", "CPT e resistência axial de estacas"), ("/ferramentas/radier-solo-elastico/", "compare com fundação rasa no cálculo de radier")],
        ),
        "decision": decision_estr(
            "Calcule a estaca com o seu ensaio",
            "Carregue o perfil do CPT e veja a resistência de ponta e lateral ao longo da profundidade para o tipo de estaca escolhido.",
            "/ferramentas/geotecnia-cpt-estacas/", "Calcular a estaca pelo CPT", "guia-estaca-cpt",
            "a fundação da sua obra",
        ),
        "aside": [("/conteudos/radier-o-que-e/", "Radier: o que é e quando usar"), ("/conteudos/muro-de-arrimo-calculo/", "Muro de arrimo: cálculo do empuxo")],
        "tool_backlinks": [("ferramentas/geotecnia-cpt-estacas/index.html", "Quer entender os métodos de cálculo? Veja <a href=\"/conteudos/capacidade-carga-estaca/\">capacidade de carga de estaca: ponta, atrito e fator de segurança</a>.")],
    },
    {
        "slug": "trelica-metodo-dos-nos",
        "bridge": "projeto-estrutura-metalica",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Treliça pelo método dos nós: exemplo resolvido",
        "h1": "Como calcular uma treliça pelo método dos nós, com exemplo resolvido",
        "description": "Resolva uma treliça passo a passo: reações de apoio, equilíbrio em cada nó, tração e compressão nas barras. Exemplo com números e como conferir o resultado.",
        "image": "/assets/tool-showcase/trelicas-e-porticos.jpg",
        "image_alt": "Ilustração da ferramenta de treliças e pórticos da CONFENGE",
        "search": "treliça método dos nós exemplo resolvido como calcular treliça esforços nas barras tração compressão método das seções treliça isostática calcular treliça online o que é treliça",
        "toc": [("conceito", "O que é uma treliça"), ("metodo", "O método dos nós"), ("exemplo", "Exemplo resolvido"), ("secoes", "Método das seções")],
        "body": """
<section id="conceito">
<h2>O que é uma treliça</h2>
<p>Treliça é uma estrutura formada por barras retas ligadas nas extremidades por nós, com as cargas aplicadas nos nós. Nessas condições, cada barra trabalha só com esforço axial: tração ou compressão. É o princípio das tesouras de telhado, das coberturas metálicas de galpões e das pontes treliçadas.</p>
<p>Uma treliça plana é isostática quando o número de barras mais o número de reações de apoio é igual a duas vezes o número de nós. Nesse caso, as equações de equilíbrio bastam para resolvê-la.</p>
</section>
<section id="metodo">
<h2>O método dos nós em quatro passos</h2>
<ol>
<li>Calcule as reações de apoio com o equilíbrio da treliça inteira.</li>
<li>Comece por um nó com no máximo duas barras de esforço desconhecido.</li>
<li>Aplique soma das forças em x = 0 e soma das forças em y = 0 no nó, admitindo todas as barras tracionadas. Resultado negativo indica compressão.</li>
<li>Siga de nó em nó, sempre por um que tenha no máximo duas incógnitas.</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo resolvido</h2>
<p>Treliça triangular com apoio fixo em A (0; 0), apoio móvel em B (4 m; 0) e nó superior C (2 m; 1,5 m). Carga de 10 kN para baixo em C. As barras AC e BC medem 2,5 m.</p>
<ul>
<li><strong>Reações</strong>: por simetria, Ay = By = 5 kN. Não há carga horizontal, então Ax = 0.</li>
<li><strong>Nó A, equilíbrio em y</strong>: 5 + F<sub>AC</sub> × (1,5 ÷ 2,5) = 0, então F<sub>AC</sub> = −8,33 kN, <strong>compressão</strong>.</li>
<li><strong>Nó A, equilíbrio em x</strong>: F<sub>AB</sub> + F<sub>AC</sub> × (2 ÷ 2,5) = 0, então F<sub>AB</sub> = +6,67 kN, <strong>tração</strong>.</li>
<li><strong>Por simetria</strong>, F<sub>BC</sub> = −8,33 kN.</li>
<li><strong>Conferência no nó C</strong>: 2 × 8,33 × 0,6 = 10 kN, igual à carga aplicada.</li>
</ul>
<p>A barra inferior tracionada funciona como o tirante da tesoura; as barras inclinadas comprimidas, como as pernas. Barras comprimidas precisam ser verificadas também à flambagem, o que limita o comprimento delas.</p>
</section>
<section id="secoes">
<h2>Quando usar o método das seções</h2>
<p>Se você precisa do esforço de uma barra no meio de uma treliça grande, o método das seções é mais rápido: corte a treliça passando por no máximo três barras desconhecidas e aplique o equilíbrio a uma das partes, usando um somatório de momentos em torno do ponto onde duas das barras se encontram. Para treliças com muitas barras, hiperestáticas ou com cargas fora dos nós, use um programa de análise matricial.</p>
</section>
""",
        "tools": tools_box(
            "Resolva treliças maiores na",
            [("/ferramentas/trelicas-e-porticos/", "análise estrutural 2D de pórticos, treliças e grelhas")],
        ),
        "decision": f"""
<h2>Resolva a sua treliça no navegador</h2>
<p>Desenhe os nós e as barras, aplique as cargas e veja os esforços axiais e as reações, com o diagrama de cada barra.</p>
<p>{cta('/ferramentas/trelicas-e-porticos/', 'Calcular a treliça', 'guia-trelica-ferramenta', primary=True)}</p>
<p>Para coberturas, galpões e mezaninos, o <a href="/projeto-estrutura-metalica/">projeto de estrutura metálica</a> da CONFENGE dimensiona as barras, as ligações e as bases, com ART. {whatsapp_line('a sua estrutura')}</p>
""",
        "aside": [("/conteudos/momento-de-inercia-figura-composta/", "Momento de inércia de figura composta"), ("/conteudos/taxa-de-aco-concreto-armado/", "Taxa de aço e peso das barras")],
        "tool_backlinks": [("ferramentas/trelicas-e-porticos/index.html", "Quer conferir à mão? Veja <a href=\"/conteudos/trelica-metodo-dos-nos/\">o método dos nós com exemplo resolvido</a>.")],
    },
    {
        "slug": "momento-de-inercia-figura-composta",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Momento de inércia de figura composta: exemplo da seção T",
        "search_title": "Momento de inércia de figura composta: exemplo da seção T",
        "h1": "Momento de inércia de figura composta: centroide, Steiner e exemplo da seção T",
        "description": "Calcule o momento de inércia de uma seção composta passo a passo: centroide, teorema dos eixos paralelos e módulo resistente. Exemplo de seção T com todos os números.",
        "image": "/assets/tool-showcase/propriedades-de-secoes.jpg",
        "image_alt": "Ilustração da ferramenta de propriedades de seções da CONFENGE",
        "search": "momento de inércia figura composta como calcular teorema dos eixos paralelos steiner seção t centroide retângulo bh³/12 módulo resistente exercício resolvido",
        "toc": [("formulas", "Fórmulas básicas"), ("passos", "Passo a passo"), ("exemplo", "Exemplo da seção T"), ("uso", "Para que serve")],
        "body": """
<section id="formulas">
<h2>Fórmulas básicas</h2>
<ul>
<li>Retângulo de base b e altura h, em relação ao eixo que passa pelo seu centroide: I = b × h³ ÷ 12.</li>
<li>Círculo de diâmetro d: I = 3,1416 × d<sup>4</sup> ÷ 64.</li>
<li>Teorema dos eixos paralelos, ou de Steiner: I = I<sub>próprio</sub> + A × d², em que d é a distância entre o centroide da parte e o eixo de referência.</li>
</ul>
</section>
<section id="passos">
<h2>Passo a passo para uma figura composta</h2>
<ol>
<li>Divida a figura em retângulos ou outras formas simples.</li>
<li>Calcule a área e a posição do centroide de cada parte em relação a uma base comum.</li>
<li>Encontre o centroide da figura: yc = soma(A × y) ÷ soma(A).</li>
<li>Para cada parte, some o momento de inércia próprio e A × d², com d medido até yc.</li>
<li>Some todas as parcelas. Furos entram com área e inércia negativas.</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo: seção T</h2>
<p>Mesa de 40 × 10 cm sobre alma de 10 × 30 cm. Altura total de 40 cm, medidas a partir da base da alma.</p>
<div class="table-scroll"><table>
<caption>Cálculo do momento de inércia da seção T</caption>
<thead><tr><th scope="col">Parte</th><th scope="col">Área (cm²)</th><th scope="col">y (cm)</th><th scope="col">I próprio (cm<sup>4</sup>)</th><th scope="col">d (cm)</th><th scope="col">A × d² (cm<sup>4</sup>)</th></tr></thead>
<tbody>
<tr><th scope="row">Mesa 40 × 10</th><td>400</td><td>35</td><td>3.333</td><td>8,57</td><td>29.388</td></tr>
<tr><th scope="row">Alma 10 × 30</th><td>300</td><td>15</td><td>22.500</td><td>11,43</td><td>39.184</td></tr>
<tr><th scope="row">Total</th><td>700</td><td>yc = 26,43</td><td>25.833</td><td></td><td>68.572</td></tr>
</tbody></table></div>
<p>Centroide: yc = (400 × 35 + 300 × 15) ÷ 700 = 26,43 cm a partir da base. Momento de inércia: I = 25.833 + 68.572 = <strong>94.405 cm<sup>4</sup></strong>.</p>
<p>Módulos resistentes: para a fibra superior, W = 94.405 ÷ (40 − 26,43) = 6.956 cm³; para a fibra inferior, W = 94.405 ÷ 26,43 = 3.572 cm³. A fibra mais distante do centroide, a inferior, é a que tem a maior tensão para o mesmo momento fletor.</p>
</section>
<section id="uso">
<h2>Para que serve</h2>
<p>O momento de inércia mede a rigidez da seção à flexão: entra no cálculo das flechas e, pelo módulo resistente, no das tensões, tensão = M ÷ W. Ele explica por que uma viga de pé é muito mais rígida que deitada: a altura entra ao cubo. Nas vigas de concreto armado, a seção T aparece quando a laje colabora com a viga como mesa.</p>
</section>
""",
        "tools": tools_box(
            "Confira o resultado e calcule as tensões nas",
            [("/ferramentas/propriedades-de-secoes/", "propriedades de seções e tensões elásticas"), ("/ferramentas/planilhas/secao-t/", "use a planilha de centroide e inércia de seção T")],
        ),
        "decision": decision_estr(
            "Calcule a sua seção",
            "Desenhe a seção, inclusive com furos e partes compostas, e veja centroide, inércias, módulos resistentes e tensões.",
            "/ferramentas/propriedades-de-secoes/", "Calcular propriedades da seção", "guia-inercia-secoes",
            "o seu cálculo estrutural",
        ),
        "aside": [("/conteudos/trelica-metodo-dos-nos/", "Treliça pelo método dos nós"), ("/conteudos/taxa-de-aco-concreto-armado/", "Taxa de aço e peso das barras")],
        "tool_backlinks": [("ferramentas/propriedades-de-secoes/index.html", "Quer conferir à mão? Veja <a href=\"/conteudos/momento-de-inercia-figura-composta/\">o momento de inércia da seção T passo a passo</a>.")],
    },
    {
        "slug": "taxa-de-aco-concreto-armado",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Taxa de aço no concreto armado: kg/m³ e peso por bitola",
        "search_title": "Taxa de aço no concreto armado: kg/m³ e peso por bitola",
        "h1": "Taxa de aço no concreto armado e tabela de peso do aço por metro",
        "description": "Tabela de peso do aço por metro e por barra de 12 m, de 4,2 a 32 mm, e a conta da taxa de aço em kg por m³ de concreto para estimar lajes, vigas, pilares e sapatas.",
        "modified": "2026-12-21",
        "modified_label": "21 de dezembro de 2026",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da análise de seção de concreto armado da CONFENGE",
        "search": "taxa de aço por m3 de concreto como calcular taxa de armadura kg/m3 viga pilar laje sapata radier peso do aço por metro bitola tabela ca-50 ca-60 quantos kg de ferro por m3",
        "toc": [("conceito", "O que é a taxa de aço"), ("peso", "Peso por bitola"), ("calcular", "Como calcular"), ("estimativa", "Ordens de grandeza")],
        "body": """
<section id="conceito">
<h2>O que é a taxa de aço</h2>
<p>Em orçamento, taxa de aço é a massa de armadura por volume de concreto, em kg/m³. Ela serve para estimar o aço quando o projeto ainda não tem o detalhamento, e para conferir o quantitativo de um projeto pronto. No dimensionamento, a NBR 6118 usa outra medida, a taxa geométrica de armadura, que é a área de aço dividida pela área da seção, com valores mínimos e máximos por tipo de elemento.</p>
</section>
<section id="peso">
<h2>Peso das barras por bitola</h2>
<p>A massa por metro de uma barra é a área da seção vezes a massa específica do aço, 7.850 kg/m³. Na prática: kg/m = 0,00617 × d², aproximadamente, com d em milímetros.</p>
<div class="table-scroll"><table>
<caption>Massa nominal por metro das bitolas usuais</caption>
<thead><tr><th scope="col">Bitola (mm)</th><th scope="col">kg/m</th><th scope="col">Barra de 12 m (kg)</th><th scope="col">Barras inteiras por tonelada</th></tr></thead>
<tbody>
<tr><th scope="row">4,2</th><td>0,109</td><td>1,31</td><td>764</td></tr>
<tr><th scope="row">5,0</th><td>0,154</td><td>1,85</td><td>541</td></tr>
<tr><th scope="row">6,3</th><td>0,245</td><td>2,94</td><td>340</td></tr>
<tr><th scope="row">8,0</th><td>0,395</td><td>4,74</td><td>210</td></tr>
<tr><th scope="row">10,0</th><td>0,617</td><td>7,40</td><td>135</td></tr>
<tr><th scope="row">12,5</th><td>0,963</td><td>11,56</td><td>86</td></tr>
<tr><th scope="row">16,0</th><td>1,578</td><td>18,94</td><td>52</td></tr>
<tr><th scope="row">20,0</th><td>2,466</td><td>29,59</td><td>33</td></tr>
<tr><th scope="row">25,0</th><td>3,853</td><td>46,24</td><td>21</td></tr>
<tr><th scope="row">32,0</th><td>6,313</td><td>75,76</td><td>13</td></tr>
</tbody></table></div>
<p><strong>Exemplo de compra:</strong> 30 barras de 10 mm com 12 m pesam 30 × 12 × 0,617 = 222 kg. A conta inversa confere a entrega: 222 kg de 10 mm são 222 ÷ 0,617 = 360 m. A massa real pode variar dentro da tolerância da norma do aço, a NBR 7480.</p>
</section>
<section id="calcular">
<h2>Como calcular a taxa de um elemento</h2>
<p>Viga de 15 × 40 cm com 5 m de comprimento: volume de concreto = 0,15 × 0,40 × 5 = 0,30 m³. Armadura: 4 barras de 10 mm de 5,4 m e 26 estribos de 5 mm com 1,0 m cada.</p>
<ul>
<li>Barras longitudinais: 4 × 5,4 × 0,617 = 13,3 kg</li>
<li>Estribos: 26 × 1,0 × 0,154 = 4,0 kg</li>
<li>Total: 17,3 kg ÷ 0,30 m³ = <strong>58 kg/m³</strong></li>
</ul>
<p>A tabela de armação do projeto estrutural traz esse resumo por bitola, com comprimentos e massas. Some 5% a 10% de perdas de corte e dobra para comprar.</p>
</section>
<section id="estimativa">
<h2>Ordens de grandeza para estimativa</h2>
<p>Em edifícios residenciais de concreto armado, estimativas preliminares costumam usar faixas da ordem de 60 a 100 kg/m³ em lajes, 90 a 130 kg/m³ em vigas, 100 a 180 kg/m³ em pilares e 50 a 90 kg/m³ em sapatas e blocos. As faixas variam muito com vãos, cargas, número de pavimentos e concepção estrutural. Servem para orçar um estudo de viabilidade ou para sinalizar um quantitativo fora do usual, não para comprar aço: a quantidade real sai da tabela de armação do projeto.</p>
</section>
""",
        "tools": tools_box(
            "Calcule o peso da armadura na",
            [("/ferramentas/planilhas/aco-armaduras/", "planilha de quantitativo de barras de armadura"), ("/ferramentas/planilhas/concreto-volume/", "calcule o volume de concreto na planilha")],
        ),
        "decision": decision_estr(
            "Faça o quantitativo da armadura",
            "Informe bitolas, quantidades e comprimentos e veja a massa por bitola e o total, com perdas.",
            "/ferramentas/planilhas/aco-armaduras/", "Calcular o peso da armadura", "guia-taxa-aco-planilha",
            "a estrutura da sua obra",
        ),
        "aside": [("/conteudos/volume-de-concreto-calculo/", "Como calcular o volume de concreto"), ("/conteudos/momento-de-inercia-figura-composta/", "Momento de inércia de figura composta")],
        "tool_backlinks": [],
    },
    {
        "slug": "radier-o-que-e",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "antes",
        "title": "Radier: o que é, quando usar e radier ou baldrame",
        "h1": "Radier: o que é, quando usar e quando escolher sapata ou baldrame",
        "description": "O radier é uma laje de concreto apoiada no solo que recebe todas as cargas da casa. Veja quando ele é a melhor fundação, a comparação com sapata e baldrame e os cuidados de execução.",
        "image": "/assets/tool-showcase/radier-solo-elastico.jpg",
        "image_alt": "Ilustração do cálculo de radier sobre solo elástico da CONFENGE",
        "search": "radier o que é fundação radier quando usar radier ou baldrame radier ou sapata espessura do radier casa térrea vantagens desvantagens execução radier armado protendido",
        "toc": [("conceito", "O que é o radier"), ("quando", "Quando usar"), ("comparar", "Radier, sapata ou baldrame"), ("execucao", "Cuidados de execução")],
        "body": """
<section id="conceito">
<h2>O que é o radier</h2>
<p>Radier é uma fundação rasa em forma de laje de concreto armado ou protendido que ocupa toda a área da construção e distribui as cargas de paredes e pilares diretamente no solo. Como a área de contato é grande, a pressão no solo é pequena. Em casas térreas, o radier é comum com espessuras da ordem de 10 a 15 cm, com bordas e regiões sob paredes mais espessas quando o projeto pede; a espessura e a armadura são definidas pelo cálculo estrutural.</p>
<p>O radier já serve como contrapiso, o que acelera a obra e reduz etapas.</p>
</section>
<section id="quando">
<h2>Quando o radier é uma boa escolha</h2>
<ul>
<li>Cargas leves e bem distribuídas, como casas térreas e sobrados em alvenaria estrutural ou paredes de concreto.</li>
<li>Solo superficial com capacidade razoável e uniforme, sem camadas muito moles logo abaixo.</li>
<li>Terreno plano ou nivelado, sem grandes cortes e aterros.</li>
<li>Obras em que o prazo pesa, porque a fundação e o piso saem juntos.</li>
</ul>
<p>Ele não é indicado quando há solo mole profundo, aterro não compactado, cargas concentradas muito altas ou terreno com desnível grande. Nesses casos, sapatas, estacas ou radier estaqueado podem ser necessários, e a sondagem decide.</p>
</section>
<section id="comparar">
<h2>Radier, sapata ou baldrame</h2>
<div class="table-scroll"><table>
<caption>Comparação resumida das fundações rasas mais comuns em casas</caption>
<thead><tr><th scope="col">Fundação</th><th scope="col">Como funciona</th><th scope="col">Quando é mais usada</th></tr></thead>
<tbody>
<tr><th scope="row">Radier</th><td>Laje contínua sob toda a obra</td><td>Cargas leves e distribuídas, solo uniforme, terreno plano</td></tr>
<tr><th scope="row">Sapata isolada</th><td>Base sob cada pilar</td><td>Estrutura de pilares e vigas, solo firme na profundidade de apoio</td></tr>
<tr><th scope="row">Sapata corrida e baldrame</th><td>Faixa contínua sob as paredes, com a viga baldrame</td><td>Alvenaria com cargas lineares, terrenos com pequenos desníveis</td></tr>
</tbody></table></div>
<p>A escolha depende da sondagem, das cargas e do terreno. O custo também: o radier economiza forma e escavação, mas consome mais concreto e aço por área do que um baldrame simples.</p>
</section>
<section id="execucao">
<h2>Cuidados de execução</h2>
<ol>
<li>Compacte o terreno em camadas e confira o nível.</li>
<li>Posicione as tubulações de esgoto e água antes da concretagem: depois, mudar exige quebrar o radier.</li>
<li>Coloque lona plástica para não perder água do concreto para o solo e para reduzir a umidade que sobe.</li>
<li>Use espaçadores para garantir o cobrimento da armadura.</li>
<li>Faça a cura do concreto por pelo menos 7 dias, mantendo a superfície úmida.</li>
</ol>
</section>
""",
        "tools": tools_box(
            "Veja as tensões no solo e os esforços no",
            [("/ferramentas/radier-solo-elastico/", "cálculo de radier sobre solo elástico"), ("/ferramentas/planilhas/concreto-volume/", "calcule o volume de concreto na planilha")],
        ),
        "decision": decision_estr(
            "Simule o radier da sua casa",
            "Informe a geometria, as cargas e o módulo de reação do solo e veja deslocamentos, pressões e momentos na placa.",
            "/ferramentas/radier-solo-elastico/", "Calcular o radier", "guia-radier-ferramenta",
            "a fundação da sua casa",
        ),
        "aside": [("/conteudos/capacidade-carga-estaca/", "Capacidade de carga de estacas"), ("/conteudos/volume-de-concreto-calculo/", "Como calcular o volume de concreto")],
        "tool_backlinks": [("ferramentas/radier-solo-elastico/index.html", "Ainda decidindo a fundação? Veja <a href=\"/conteudos/radier-o-que-e/\">quando usar radier, sapata ou baldrame</a>.")],
    },
    {
        "slug": "volume-de-concreto-calculo",
        "bridge": "projeto-estrutural-concreto-armado",
        "theme": "Estruturas e fundações",
        "stage": "durante",
        "title": "Volume de concreto: como calcular laje, viga, pilar e sapata",
        "search_title": "Volume de concreto: como calcular laje, viga, pilar e sapata",
        "h1": "Como calcular o volume de concreto de laje, viga, pilar e sapata",
        "description": "Calcule os m³ de concreto de cada peça com exemplos: laje, viga, pilar, sapata e estaca. Some as perdas, veja quantos caminhões pedir e quanto cimento entra em cada m³.",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da análise de seção de concreto armado da CONFENGE",
        "search": "como calcular volume de concreto m3 laje viga pilar sapata estaca radier quantos m3 de concreto preciso caminhão betoneira perdas concreto usinado cálculo de concreto",
        "toc": [("pecas", "Volume de cada peça"), ("exemplo", "Exemplo de pavimento"), ("pedido", "Perdas e pedido"), ("conferir", "Conferências")],
        "body": """
<section id="pecas">
<h2>Volume de cada peça</h2>
<ul>
<li><strong>Laje maciça</strong>: área × espessura. Laje de 4 × 5 m com 10 cm: 4 × 5 × 0,10 = 2,0 m³.</li>
<li><strong>Viga</strong>: largura × altura × comprimento. Desconte a espessura da laje quando a viga e a laje são concretadas juntas, para não contar o mesmo concreto duas vezes.</li>
<li><strong>Pilar</strong>: seção × altura. Pilar de 20 × 30 cm com 2,8 m: 0,2 × 0,3 × 2,8 = 0,168 m³.</li>
<li><strong>Sapata</strong>: base retangular mais o tronco de pirâmide, quando houver. Sapata de 1,0 × 1,0 × 0,4 m: 0,40 m³.</li>
<li><strong>Estaca</strong>: 3,1416 × d² ÷ 4 × comprimento. Estaca de 30 cm com 8 m: 0,0707 × 8 = 0,57 m³.</li>
</ul>
</section>
<section id="exemplo">
<h2>Exemplo: pavimento de uma casa</h2>
<div class="table-scroll"><table>
<caption>Volume de concreto de um pavimento ilustrativo</caption>
<thead><tr><th scope="col">Peça</th><th scope="col">Conta</th><th scope="col">m³</th></tr></thead>
<tbody>
<tr><th scope="row">Laje de 80 m² com 10 cm</th><td>80 × 0,10</td><td>8,00</td></tr>
<tr><th scope="row">Vigas: 60 m de 15 × 40 cm, descontada a laje</th><td>60 × 0,15 × 0,30</td><td>2,70</td></tr>
<tr><th scope="row">12 pilares de 15 × 30 cm com 2,8 m</th><td>12 × 0,15 × 0,30 × 2,8</td><td>1,51</td></tr>
<tr><th scope="row">Total</th><td></td><td>12,21</td></tr>
</tbody></table></div>
</section>
<section id="pedido">
<h2>Perdas e pedido de concreto usinado</h2>
<p>Some de 3% a 5% para concreto usinado lançado por bomba, e mais quando a forma é irregular ou há muitas aberturas. No exemplo, 12,21 × 1,05 = 12,8 m³. Laje, vigas e pilares costumam ser concretados em etapas diferentes, então faça o pedido por concretagem. Caminhões-betoneira levam em geral até 8 m³; uma concretagem de 10,7 m³ de laje e vigas pede dois caminhões, com o segundo programado para chegar antes do concreto do primeiro começar a pegar.</p>
<p>Em concreto feito na obra, o consumo de cimento por m³ depende do traço e da resistência especificada; peça o traço ao tecnologista ou siga o especificado no projeto.</p>
</section>
<section id="conferir">
<h2>Conferências antes de pedir</h2>
<ul>
<li>Use as medidas do projeto de formas, não da arquitetura.</li>
<li>Confira se rebaixos, furos e vigas invertidas foram considerados.</li>
<li>Combine com a concreteira o fck, o abatimento e o volume da última carga, que costuma ser ajustado no dia.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Faça a conta por peça na",
            [("/ferramentas/planilhas/concreto-volume/", "planilha de volume e consumo de concreto"), ("/ferramentas/quantitativos-dxf/", "tire áreas e comprimentos do DXF")],
        ),
        "decision": decision_estr(
            "Calcule o concreto da sua obra",
            "Lance as peças com as medidas do projeto de formas e veja o volume por concretagem, com perdas.",
            "/ferramentas/planilhas/concreto-volume/", "Calcular o volume de concreto", "guia-volume-concreto-planilha",
            "a estrutura da sua obra",
        ),
        "aside": [("/conteudos/taxa-de-aco-concreto-armado/", "Taxa de aço e peso das barras"), ("/conteudos/radier-o-que-e/", "Radier: o que é e quando usar")],
        "tool_backlinks": [],
    },
]
