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
RESIDENCIAL = "/projeto-estrutural-residencial/"
FUNDACOES = "/projeto-de-fundacoes/"
ELETRICO = "/projeto-eletrico/"
REVISAO = "/revisao-tecnica-projetos-engenharia/"
LAUDO_ESTRUTURAL = "/laudo-estrutural/"
HIDRO = "/projeto-hidrossanitario/"

PUBLICADO = "2026-12-07"
PUBLICADO_ROTULO = "7 de dezembro de 2026"
CONSULTA = "Consulta feita em 7 de dezembro de 2026."
ABNT = "https://www.abntcatalogo.com.br/"
IMG_HIDRO = "/assets/og-confenge.jpg"
IMG_HIDRO_ALT = "CONFENGE Engenharia: inteligência técnica"
UNESP_TRACOS = "https://wwwp.feb.unesp.br/pbastos/site_paulo/Artigo%20Tracos%20Concreto-Paulo%20Bastos.pdf"
IFSC_ESGOTO = "https://repositorio.ifsc.edu.br/items/fb4b10c8-675d-4f4b-a0a3-b727aba16f49"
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


def mix_field(name: str, label: str, value: str) -> str:
    return (
        f'<div class="wall-field"><label for="traco-{name}">{label}</label>'
        f'<input id="traco-{name}" name="{name}" inputmode="decimal" autocomplete="off" maxlength="8" value="{value}" aria-describedby="traco-{name}-erro"/>'
        f'<p class="wall-error" id="traco-{name}-erro" role="alert"></p></div>'
    )


def mix_result(key: str, case: str, total: str, parts: str) -> str:
    return (
        f'<li><span class="wall-case">{case}</span>'
        f'<span class="wall-total" data-saida="{key}-total">{total}</span>'
        f'<span class="wall-parts" data-saida="{key}-partes">{parts}</span></li>'
    )


# Os números publicados são os do exemplo (10 m × 1 m × 8 cm, perda de 5%), iguais
# aos de assets/modelos/traco-concreto.mjs. tests/traco-concreto.test.mjs confere.
MIX_CALCULATOR = f"""
<section id="calculadora" class="material-calc wall-calc mix-calc" data-calculadora-traco>
<h2>Calculadora: materiais para calçada e piso sem função estrutural</h2>
<p>Informe as medidas e veja quanto comprar de cimento, areia e brita. Laje, viga, pilar e sapata seguem o fck do projeto e não entram nesta conta.</p>
<form novalidate>
<div class="material-calc-grid">
{mix_field("comprimento", "Comprimento (m)", "10")}
{mix_field("largura", "Largura (m)", "1")}
{mix_field("espessura", "Espessura (cm)", "8")}
{mix_field("perda", "Perda (%)", "5")}
<div class="wall-field"><label for="traco-cimento">Cimento</label><select id="traco-cimento" name="cimento"><option value="f" selected>CP II-F-32</option><option value="e">CP II-E-32</option></select></div>
<div class="wall-field"><label for="traco-media">Resistência média aos 28 dias</label><select id="traco-media" name="media"><option value="20">20 MPa</option><option value="25">25 MPa</option><option value="30" selected>30 MPa</option><option value="35">35 MPa</option></select></div>
</div>
<button class="button button-primary" type="submit" disabled>Calcular os materiais</button>
</form>
<ul class="wall-results" aria-label="Materiais para o volume informado">
{mix_result("cimento", "Cimento", "7 sacos", "303 kg, em sacos de 50 kg")}
{mix_result("areia", "Areia seca", "0,49 m³", "28 latas de 18 L")}
{mix_result("brita", "Brita 1", "0,48 m³", "27 latas de 18 L")}
{mix_result("agua", "Água", "160 L", "no máximo, com areia seca")}
</ul>
<p><strong data-saida="volume">0,84 m³ de concreto, já com a perda.</strong> <span data-saida="receita">Por saco de cimento: 4,5 latas de areia, 4,4 de brita 1, 1,5 de água e 630 ml de aditivo plastificante.</span></p>
<p data-saida="uso">Medido em lata, o fck esperado fica perto de 18 MPa: serve como C15, sem função estrutural.</p>
<p class="wall-status" data-status role="status"></p>
<noscript><p>Os números acima são de uma calçada de 10 m por 1 m com 8 cm de espessura. Ative o JavaScript para calcular com as suas medidas.</p></noscript>
<p>Os traços vêm de um estudo de dosagem da UNESP, com areia grossa seca, brita 1 e aditivo plastificante. Outros materiais pedem ajuste e ensaio. Com areia úmida, use menos água e conte o inchamento da areia.</p>
</section>"""


def septic_field(name: str, label: str, value: str = "", hint: str = "", options: list[tuple[str, str]] | None = None) -> str:
    ids = f"fossa-{name}-dica fossa-{name}-erro" if hint else f"fossa-{name}-erro"
    if options:
        items = "".join(f'<option value="{key}"{" selected" if key == value else ""}>{text}</option>' for key, text in options)
        control = f'<select id="fossa-{name}" name="{name}" aria-describedby="{ids}">{items}</select>'
    else:
        control = f'<input id="fossa-{name}" name="{name}" inputmode="decimal" autocomplete="off" maxlength="8" value="{value}" aria-describedby="{ids}"/>'
    tip = f'<p class="wall-hint" id="fossa-{name}-dica">{hint}</p>' if hint else ""
    return (
        f'<div class="wall-field"><label for="fossa-{name}">{label}</label>{control}{tip}'
        f'<p class="wall-error" id="fossa-{name}-erro" role="alert"></p></div>'
    )


# Os números publicados são os da casa de 5 pessoas do guia, iguais aos de
# assets/modelos/fossa-septica.mjs. tests/fossa-septica.test.mjs confere.
SEPTIC_CALCULATOR = f"""
<section id="calculadora" class="material-calc wall-calc septic-calc" data-calculadora-fossa>
<h2>Calculadora de fossa séptica, filtro e sumidouro</h2>
<p>Informe quantas pessoas moram na casa e veja os volumes pela NBR 17076:2024, com a conta aberta logo abaixo.</p>
<form novalidate>
<div class="material-calc-grid">
{septic_field("pessoas", "Pessoas na casa", "5")}
{septic_field("padrao", "Padrão da casa", "medio", options=[("alto", "Alto (160 L por pessoa)"), ("medio", "Médio (130 L por pessoa)"), ("baixo", "Baixo (100 L por pessoa)"), ("rural", "Área rural (100 L por pessoa)")])}
{septic_field("temperatura", "Temperatura média do mês mais frio", "ate20", options=[("ate10", "Até 10 °C"), ("ate15", "Acima de 10 e abaixo de 15 °C"), ("ate20", "De 15 a 20 °C"), ("ate25", "Acima de 20 e até 25 °C"), ("mais25", "Acima de 25 °C")])}
{septic_field("limpeza", "Limpeza da fossa a cada", "1", options=[("1", "1 ano"), ("2", "2 anos"), ("3", "3 anos"), ("4", "4 anos"), ("5", "5 anos")])}
{septic_field("taxa", "Taxa de infiltração do solo (m³/m²/dia)", "", "Vem do teste de percolação no terreno. Em branco, o sumidouro fica sem área.")}
</div>
<details class="wall-advanced">
<summary>Opções: esgoto medido e diâmetro do sumidouro</summary>
<div class="material-calc-grid">
{septic_field("contribuicao", "Esgoto medido (L por pessoa por dia)", "", "Valor da companhia de saneamento ou 80% do consumo médio de água de pelo menos um ano, por morador. Substitui o padrão da casa.")}
{septic_field("diametro", "Diâmetro interno do sumidouro (m)", "1,20", "Mínimo de 1,00 m.")}
</div>
</details>
<button class="button button-primary" type="submit" disabled>Calcular o sistema</button>
</form>
<ul class="wall-results" aria-label="Tamanho do sistema para a casa informada">
{mix_result("tanque", "Fossa séptica", "1.975 L", "volume útil, com 1,20 a 2,20 m de profundidade útil")}
{mix_result("filtro", "Filtro anaeróbio", "1.040 L", "volume útil pela fórmula, com pelo menos 1,20 m de altura útil")}
{mix_result("sumidouro", "Sumidouro", "Falta o teste", "A área só sai com a taxa do teste de percolação do terreno.")}
</ul>
<h3>Memória da conta</h3>
<ol class="septic-memory">
<li><strong>Esgoto por dia:</strong> <span data-saida="conta-vazao">Q = 5 × 130 = 650 L por dia.</span></li>
<li><strong>Parâmetros da fossa:</strong> <span data-saida="conta-parametros">T = 1,00 dia (tabela A.1), K = 65 dias (tabela A.2) e Lf = 1 L por pessoa por dia (tabela 1).</span></li>
<li><strong>Fossa séptica (Anexo A):</strong> <span data-saida="conta-tanque">V = 1.000 + 5 × (130 × 1,00 + 65 × 1) = 1.975 L. Um tanque cilíndrico de 1,45 m de diâmetro interno com 1,20 m de profundidade útil tem 1,98 m³.</span></li>
<li><strong>Filtro anaeróbio (Anexo D):</strong> <span data-saida="conta-filtro">Vu = 1,6 × 5 × 130 × 1,00 = 1.040 L.</span></li>
<li><strong>Sumidouro (Anexo K):</strong> <span data-saida="conta-sumidouro">A = Q ÷ Tx, com Q = 0,65 m³/dia. Informe a taxa (Tx) do teste de percolação para ver a área.</span></li>
</ol>
<p class="wall-status" data-status role="status"></p>
<noscript><p>Os números acima são de uma casa de padrão médio com 5 pessoas. Ative o JavaScript para calcular com os dados da sua.</p></noscript>
<p>A conta vale para um tanque único em residência, até 12.000 L de esgoto por dia. O limite de 3,80 kg de DBO por dia, os demais requisitos do filtro e as distâncias no lote são conferidos no <a href="{HIDRO}">projeto hidrossanitário</a>, junto com o teste de percolação.</p>
</section>"""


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
        "title": "Traço de concreto: tabela em latas e calculadora",
        "h1": "Traço de concreto: tabela em latas, calculadora de materiais e classe por uso",
        "description": "Tabela de traço de concreto em latas de 18 L para 20, 25, 30 e 35 MPa, calculadora de cimento, areia e brita e a classe certa para laje, viga, pilar, sapata, piso e calçada.",
        "modified": "2026-12-21",
        "modified_label": "21 de dezembro de 2026",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da ferramenta de seção de concreto armado da CONFENGE",
        "search": "tabela de traço de concreto em latas calculadora de concreto traço de concreto para laje viga pilar coluna sapata baldrame piso calçada traço 25 mpa fck 20 25 30 traço 1 2 3 quantos sacos de cimento por m3 meio traço betoneira concreto virado na obra usinado relação água cimento",
        "head": '<link rel="stylesheet" href="/assets/modelos/alvenaria.css"/>\n<link rel="stylesheet" href="/assets/modelos/muro-arrimo.css"/>\n<link rel="stylesheet" href="/assets/modelos/traco-concreto.css"/>\n<script type="module" src="/assets/modelos/traco-concreto.mjs"></script>',
        "opening": MIX_CALCULATOR,
        "toc": [("resposta", "A resposta curta"), ("latas", "Tabela em latas"), ("usos", "Qual usar em cada parte"), ("classe", "Classe por uso"), ("preparo", "Obra ou usina"), ("conta", "Conta de materiais"), ("rendimento", "Rendimento de um saco"), ("fontes", "Fontes")],
        "body": f"""
<section id="resposta">
<h2>A resposta curta</h2>
<p>O traço não começa na proporção de cimento, areia e brita. Começa na <strong>resistência característica (fck)</strong> e na <strong>relação água/cimento</strong> que o projeto estrutural exige para o ambiente da obra. O traço é a receita que atinge essas duas metas com os materiais disponíveis. Por isso a mesma proporção "1:2:3" dá concretos diferentes em obras diferentes: depende do cimento, da umidade da areia, da brita e, principalmente, da água.</p>
<p>Para laje, viga, pilar e sapata de concreto armado em área urbana, a classe usual é C25 ou superior. Nessa faixa, o concreto precisa ser dosado com cimento e agregados medidos em massa, ou comprado de central dosadora. A lata de 18 litros fica para concretos sem função estrutural.</p>
</section>
<section id="latas">
<h2>Tabela de traço de concreto em latas de 18 litros</h2>
<p>As quantidades abaixo são para um saco de cimento de 50 kg, com areia grossa seca, brita 1 e 630 ml de aditivo plastificante. Sem o aditivo, a mesma água deixa o concreto mais seco, e completar com água derruba a resistência.</p>
<div class="table-scroll"><table>
<caption>Traço para um saco de cimento, em latas de 18 L (Barboza e Bastos, UNESP)</caption>
<thead><tr><th scope="col">Resistência média aos 28 dias</th><th scope="col">Cimento</th><th scope="col">Areia (latas)</th><th scope="col">Brita 1 (latas)</th><th scope="col">Água (latas)</th><th scope="col">Cimento por m³</th><th scope="col">fck esperado medindo em lata</th></tr></thead>
<tbody>
<tr><th scope="row">20 MPa</th><td>CP II-E-32</td><td>6,5</td><td>5,8</td><td>2,0</td><td>269 kg</td><td>8 MPa</td></tr>
<tr><th scope="row">20 MPa</th><td>CP II-F-32</td><td>5,5</td><td>5,1</td><td>1,8</td><td>305 kg</td><td>8 MPa</td></tr>
<tr><th scope="row">25 MPa</th><td>CP II-E-32</td><td>5,9</td><td>5,4</td><td>1,8</td><td>292 kg</td><td>13 MPa</td></tr>
<tr><th scope="row">25 MPa</th><td>CP II-F-32</td><td>5,1</td><td>4,8</td><td>1,6</td><td>329 kg</td><td>13 MPa</td></tr>
<tr><th scope="row">30 MPa</th><td>CP II-E-32</td><td>5,5</td><td>5,1</td><td>1,6</td><td>317 kg</td><td>18 MPa</td></tr>
<tr><th scope="row">30 MPa</th><td>CP II-F-32</td><td>4,5</td><td>4,4</td><td>1,5</td><td>361 kg</td><td>18 MPa</td></tr>
<tr><th scope="row">35 MPa</th><td>CP II-E-32</td><td>5,0</td><td>4,7</td><td>1,5</td><td>344 kg</td><td>23 MPa</td></tr>
<tr><th scope="row">35 MPa</th><td>CP II-F-32</td><td>4,2</td><td>4,2</td><td>1,4</td><td>386 kg</td><td>23 MPa</td></tr>
</tbody>
</table></div>
<p><strong>Traço de 25 MPa não é concreto C25.</strong> Os 25 MPa da tabela são a média dos corpos de prova em laboratório. O fck do projeto é o valor que 95% do concreto precisa atingir: fck = média − 1,65 × desvio-padrão. Com os agregados medidos em lata, o desvio adotado é de 7 MPa, e a conta dá 25 − 11,55 = 13,45 MPa. No mesmo estudo, 13 obras de pequeno porte tiveram o concreto ensaiado e nenhuma atingiu fck de 20 MPa.</p>
<p>Por isso, mesmo quando a última coluna passa de 15 MPa, o preparo em lata fica limitado a C10 e C15.</p>
</section>
<section id="usos">
<h2>Qual concreto usar em cada parte da obra</h2>
<div class="table-scroll"><table>
<caption>Ponto de partida por uso, em área urbana (classe II)</caption>
<thead><tr><th scope="col">Uso</th><th scope="col">Referência</th><th scope="col">Como preparar</th></tr></thead>
<tbody>
<tr><th scope="row">Laje, viga, pilar e coluna</th><td>C25 ou o fck maior do projeto</td><td>Concreto usinado ou dosado em massa</td></tr>
<tr><th scope="row">Sapata, baldrame e radier</th><td>C25 ou o fck maior do projeto</td><td>Concreto usinado ou dosado em massa</td></tr>
<tr><th scope="row">Piso de garagem ou com carga</th><td>fck, espessura e juntas do projeto do piso</td><td>Conforme a classe definida</td></tr>
<tr><th scope="row">Calçada de pedestres e piso sem carga</th><td>C15 ou a regra da prefeitura</td><td>Tabela em latas, com controle da água</td></tr>
</tbody>
</table></div>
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
<p><strong>C = (1.000 − ar) ÷ (1/mc + a/ma + p/mp + x)</strong></p>
<p>C é o consumo de cimento em kg/m³; a, p e x são as quantidades de areia, brita e água por quilo de cimento; mc, ma e mp são as massas específicas do cimento, da areia e da brita em kg/dm³; e o ar aprisionado entra em litros por m³.</p>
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
            (UNESP_TRACOS, "Marcos R. Barboza e Paulo Sérgio Bastos, Traços de concreto para obras de pequeno porte, UNESP Bauru, tabelas 3 e 5"),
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
        "description": "Roteiro para ler um projeto estrutural de concreto armado: a ordem das pranchas, o que cada uma mostra, como decodificar uma posição como N1 4 barras de 10 mm e o que conferir nas notas antes de executar.",
        "modified": "2026-12-21",
        "modified_label": "21 de dezembro de 2026",
        "image": "/assets/tool-showcase/secao-de-concreto-armado.jpg",
        "image_alt": "Ilustração da ferramenta de seção de concreto armado da CONFENGE",
        "search": "como ler projeto estrutural como interpretar projeto de fundação planta de forma planta de locação de pilares armação de viga como ler ferragem n1 bitola espaçamento c 15 cobrimento fck notas da prancha detalhamento de armadura tabela de aço",
        "toc": [("ordem", "A ordem das pranchas"), ("locacao", "Locação e fundação"), ("formas", "Formas"), ("siglas", "Siglas e símbolos"), ("armacao", "Armação"), ("notas", "Notas da prancha"), ("conferir", "Antes de executar")],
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
<section id="siglas">
<h2>Siglas e símbolos do projeto estrutural</h2>
<div class="table-scroll"><table>
<caption>O que significam as abreviações mais comuns nas pranchas</caption>
<thead><tr><th scope="col">Na prancha</th><th scope="col">Significado</th></tr></thead>
<tbody>
<tr><th scope="row">P, V e L</th><td>Pilar, viga e laje, seguidos do número da peça</td></tr>
<tr><th scope="row">S, B e E</th><td>Sapata, bloco de coroamento e estaca</td></tr>
<tr><th scope="row">N</th><td>Posição da barra: barras com o mesmo N são iguais</td></tr>
<tr><th scope="row">C</th><td>Comprimento total da barra, dobras incluídas, em geral em centímetros</td></tr>
<tr><th scope="row">c/</th><td>Espaçamento entre barras: c/15 é uma barra a cada 15 cm</td></tr>
<tr><th scope="row">h</th><td>Espessura da laje ou altura da peça</td></tr>
<tr><th scope="row">fck</th><td>Resistência característica do concreto, em MPa</td></tr>
<tr><th scope="row">CA-50 e CA-60</th><td>Aço com escoamento característico de 500 e de 600 MPa</td></tr>
</tbody>
</table></div>
<p>Cada escritório pode usar siglas próprias. Quando houver legenda na prancha, ela prevalece.</p>
</section>
<section id="armacao">
<h2>Como decodificar a armação</h2>
<p>Cada barra tem uma posição numerada (N1, N2…) com quantidade, bitola, espaçamento e comprimento. Na prancha, a bitola vem depois do símbolo de diâmetro, um círculo cortado por um traço; abaixo ele aparece escrito como "diâm.". Alguns exemplos:</p>
<div class="table-scroll"><table>
<caption>Leitura das indicações de armadura</caption>
<thead><tr><th scope="col">Indicação</th><th scope="col">Leitura</th></tr></thead>
<tbody>
<tr><th scope="row">N1 – 4 diâm. 10 – C = 520</th><td>Posição 1: quatro barras de 10 mm com 520 cm de comprimento cada.</td></tr>
<tr><th scope="row">N5 – 26 diâm. 5,0 c/15 – C = 108</th><td>Posição 5: 26 estribos de 5 mm a cada 15 cm, com 108 cm de comprimento desenvolvido.</td></tr>
<tr><th scope="row">N3 – diâm. 8 c/12 (malha)</th><td>Barras de 8 mm a cada 12 cm na direção indicada pela seta.</td></tr>
<tr><th scope="row">2 diâm. 12,5 (porta-estribo)</th><td>Barras de montagem que dão forma à armação; não dispense sem consultar o projetista.</td></tr>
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
            f'Se a sua casa ainda não tem projeto, veja o que vem e quanto custa o <a href="{RESIDENCIAL}">projeto estrutural residencial</a>. Para as demais obras, veja o <a href="{ESTRUTURAL}">projeto estrutural de concreto armado</a>.',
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
            f'Na casa nova, a fundação e a estrutura são calculadas juntas no <a href="{RESIDENCIAL}">projeto estrutural residencial</a>, com preço por m².',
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
    # ------------------------------------------------------------------ fossa séptica
    {
        "slug": "fossa-septica-sumidouro-dimensionamento",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-hidrossanitario",
        "theme": "Instalações hidrossanitárias",
        "stage": "antes",
        "reason": "Grupos fossa séptica e sumidouro da pesquisa Antares de 07/12/2026 (43 sugestões sem página); entrega o cálculo pela NBR 17076:2024, que substituiu a NBR 7229 e a NBR 13969, e leva ao projeto hidrossanitário.",
        "title": "Fossa séptica e sumidouro: cálculo pela NBR 17076:2024",
        "search_title": "Fossa séptica e sumidouro: cálculo pela NBR 17076:2024",
        "h1": "Fossa séptica, filtro e sumidouro: como dimensionar pela NBR 17076:2024",
        "description": "Fórmulas, tabelas e distâncias mínimas da NBR 17076:2024 para dimensionar fossa séptica, filtro e sumidouro, com o exemplo de uma casa de 5 pessoas.",
        "modified": "2026-12-28",
        "modified_label": "28 de dezembro de 2026",
        "head": '<link rel="stylesheet" href="/assets/modelos/alvenaria.css"/>\n<link rel="stylesheet" href="/assets/modelos/muro-arrimo.css"/>\n<link rel="stylesheet" href="/assets/modelos/fossa-septica.css"/>\n<script type="module" src="/assets/modelos/fossa-septica.mjs"></script>',
        "opening": SEPTIC_CALCULATOR,
        "image": IMG_HIDRO,
        "image_alt": IMG_HIDRO_ALT,
        "search": "calculadora de fossa séptica calculadora de sumidouro fossa filtro e sumidouro o que é sumidouro filtro anaeróbio dimensionamento fossa séptica e sumidouro como dimensionar tamanho da fossa séptica para 5 pessoas cálculo do volume do tanque séptico nbr 17076 nbr 7229 substituída nbr 13969 sumidouro distância do poço teste de percolação quanto custa fossa séptica biodigestor",
        "toc": [("norma", "Qual norma vale"), ("conjunto", "O que cada um faz"), ("volume", "Volume da fossa"), ("exemplo", "Exemplo de 5 pessoas"), ("geometria", "Medidas mínimas"), ("filtro", "Volume do filtro"), ("sumidouro", "Sumidouro"), ("distancias", "Distâncias mínimas"), ("fontes", "Fontes")],
        "body": f"""
<section id="norma">
<h2>Qual norma vale</h2>
<p>A <strong>NBR 17076:2024</strong>, Projeto de sistema de tratamento de esgoto de menor porte, substituiu a NBR 7229, de tanques sépticos, e a NBR 13969, de unidades complementares e disposição final. A edição em vigor é a primeira, de 26 de abril de 2024, com versão corrigida de 6 de maio de 2025. Ela vale para sistemas locais com vazão diária de até 12.000 L e carga orgânica de até 3,80 kg de DBO por dia, ou seja, casas, pequenos condomínios e empreendimentos sem rede coletora.</p>
<p>A fórmula do tanque séptico tem a mesma estrutura da NBR 7229 e as tabelas residenciais repetem os mesmos valores. No destino do efluente, a nova norma exige sumidouros em uso alternado, com pelo menos duas unidades.</p>
</section>
<section id="conjunto">
<h2>Fossa, filtro e sumidouro: o que cada um faz</h2>
<ol>
<li><strong>Caixa de gordura:</strong> recebe a pia da cozinha e segura a gordura que entupiria o restante do sistema.</li>
<li><strong>Fossa séptica (tanque séptico):</strong> tanque estanque onde os sólidos decantam e formam o lodo, retirado nas limpezas.</li>
<li><strong>Filtro anaeróbio:</strong> tanque com brita ou outro meio suporte. O líquido que sai da fossa entra por baixo, sobe pelo material e perde parte da matéria orgânica dissolvida.</li>
<li><strong>Sumidouro:</strong> poço sem fundo impermeável que infiltra no solo o líquido já tratado. Ele não trata o esgoto: é o destino final.</li>
</ol>
<p>O filtro não substitui o sumidouro, nem o contrário. Um melhora o líquido; o outro dá destino a ele. A necessidade do filtro sai do destino escolhido, do solo, da altura do lençol e da exigência da prefeitura ou do órgão ambiental. Consulte essa regra antes de comprar as peças.</p>
</section>
<section id="volume">
<h2>Volume do tanque séptico</h2>
<p>O Anexo A da norma calcula o volume útil por:</p>
<p><strong>V = 1.000 + N × (q × T + K × Lf)</strong></p>
<p>V é o volume útil em litros; N, o número de pessoas ou unidades; q, a contribuição de esgoto por pessoa e por dia; T, o período de detenção em dias; K, a taxa de acumulação de lodo em dias; Lf, a contribuição de lodo fresco. Os 1.000 L se repetem para cada tanque, quando há tanques em paralelo.</p>
<div class="table-scroll"><table>
<caption>Contribuição de esgoto (q) e de lodo fresco (Lf) em residências (NBR 17076, tabela 1)</caption>
<thead><tr><th scope="col">Ocupação</th><th scope="col">q (L/pessoa/dia)</th><th scope="col">Lf (L/pessoa/dia)</th></tr></thead>
<tbody>
<tr><th scope="row">Residência padrão alto</th><td>160</td><td>1</td></tr>
<tr><th scope="row">Residência padrão médio</th><td>130</td><td>1</td></tr>
<tr><th scope="row">Residência padrão baixo</th><td>100</td><td>1</td></tr>
<tr><th scope="row">Área rural</th><td>100</td><td>1</td></tr>
</tbody>
</table></div>
<p>A tabela é o recurso quando não há dado melhor. A norma manda preferir a contribuição informada pela prestadora de saneamento ou 80% do consumo médio de água medido em pelo menos um ano (5.11.3).</p>
<div class="table-scroll"><table>
<caption>Período de detenção (T) por contribuição diária (NBR 17076, tabela A.1)</caption>
<thead><tr><th scope="col">Contribuição diária (L)</th><th scope="col">T (dia)</th></tr></thead>
<tbody>
<tr><th scope="row">Até 1.500</th><td>1,00</td></tr>
<tr><th scope="row">1.501 a 3.000</th><td>0,92</td></tr>
<tr><th scope="row">3.001 a 4.500</th><td>0,83</td></tr>
<tr><th scope="row">4.501 a 6.000</th><td>0,75</td></tr>
<tr><th scope="row">6.001 a 7.500</th><td>0,67</td></tr>
<tr><th scope="row">7.501 a 9.000</th><td>0,58</td></tr>
<tr><th scope="row">9.001 a 12.000</th><td>0,50</td></tr>
</tbody>
</table></div>
<div class="table-scroll"><table>
<caption>Taxa de acumulação de lodo (K), em dias, pelo intervalo entre limpezas e pela temperatura média do mês mais frio (NBR 17076, tabela A.2)</caption>
<thead><tr><th scope="col">Limpeza a cada</th><th scope="col">até 10 °C</th><th scope="col">10 a 20 °C</th><th scope="col">acima de 20 °C</th></tr></thead>
<tbody>
<tr><th scope="row">1 ano</th><td>94</td><td>65</td><td>57</td></tr>
<tr><th scope="row">2 anos</th><td>134</td><td>105</td><td>97</td></tr>
<tr><th scope="row">3 anos</th><td>174</td><td>145</td><td>137</td></tr>
<tr><th scope="row">4 anos</th><td>214</td><td>185</td><td>177</td></tr>
<tr><th scope="row">5 anos</th><td>254</td><td>225</td><td>217</td></tr>
</tbody>
</table></div>
</section>
<section id="exemplo">
<h2>Exemplo: casa de padrão médio com 5 pessoas</h2>
<ol>
<li><strong>Contribuição diária:</strong> 5 × 130 = 650 L/dia. Até 1.500 L, então T = 1,00 dia.</li>
<li><strong>Temperatura:</strong> mês mais frio entre 10 e 20 °C, comum no Sul e no Sudeste. Com limpeza anual, K = 65.</li>
<li><strong>Volume útil:</strong> 1.000 + 5 × (130 × 1,00 + 65 × 1) = 1.975 L, cerca de 2,0 m³.</li>
<li><strong>Com limpeza a cada 2 anos:</strong> K = 105 e V = 1.000 + 5 × (130 + 105) = 2.175 L. Espaçar a limpeza custa volume.</li>
<li><strong>Forma:</strong> um tanque cilíndrico de 1,40 m de diâmetro interno com 1,30 m de profundidade útil tem 2,0 m³ e respeita os mínimos da norma.</li>
</ol>
<p>O intervalo de limpeza adotado no cálculo precisa constar no projeto (A.6). É ele que diz ao morador quando chamar o caminhão.</p>
</section>
<section id="geometria">
<h2>Medidas mínimas do tanque</h2>
<ul>
<li><strong>Profundidade útil:</strong> de 1,20 a 2,20 m para volume até 6 m³; de 1,50 a 2,50 m entre 6 e 10 m³; de 1,80 a 2,80 m acima de 10 m³ (tabela A.3).</li>
<li><strong>Diâmetro interno mínimo</strong> de 1,10 m; <strong>largura interna mínima</strong> de 0,80 m; tanque retangular com comprimento entre 2 e 4 vezes a largura.</li>
<li><strong>Entrada e saída</strong> com tês ou septos, tubos desnivelados em 0,10 m e pelo menos 0,30 m entre o nível da água e a laje de cobertura.</li>
<li><strong>Acesso:</strong> tampa de inspeção de pelo menos 0,60 m sobre a entrada e tubo-guia de 0,15 m para retirar o lodo.</li>
</ul>
<p>Água de chuva, de piscina e de lavagem de caixa d'água não podem ir para o sistema (4.7.2).</p>
</section>
<section id="filtro">
<h2>Volume do filtro anaeróbio</h2>
<p>O Anexo D da NBR 17076 calcula o volume útil do filtro por:</p>
<p><strong>Vu = Iv × N × q × T</strong></p>
<p>N e q são os mesmos da fossa. Iv compensa o volume ocupado pelo meio suporte: vale 1,6 quando o material ainda não está definido. T é o tempo de detenção do filtro, que depende da vazão e da temperatura. Até 1.500 L por dia, T é de 1,17 dia com o mês mais frio abaixo de 15 °C, 1,00 dia entre 15 e 25 °C e 0,92 dia acima de 25 °C.</p>
<p><strong>Na mesma casa de 5 pessoas</strong>, com o mês mais frio entre 15 e 25 °C: Vu = 1,6 × 5 × 130 × 1,00 = 1.040 L, cerca de 1,0 m³. A altura útil mínima é de 1,20 m. Um filtro cilíndrico de 1,10 m de diâmetro interno com 1,20 m de altura útil tem 1,14 m³ e atende.</p>
</section>
<section id="sumidouro">
<h2>Sumidouro</h2>
<p>O Anexo K dimensiona o sumidouro pela área de infiltração:</p>
<p><strong>A = Q ÷ Tx</strong></p>
<p>A é a área de absorção em m²; Q, a vazão diária em m³; e Tx, a taxa de infiltração em m³/m²/dia, obtida no <strong>teste de percolação</strong> feito no terreno (Anexo N). Sem o teste, não há sumidouro dimensionado. Conta a parede lateral abaixo da entrada do efluente mais o fundo.</p>
<p>Exemplo com taxa hipotética de 0,05 m³/m²/dia, só para mostrar a conta: A = 0,65 ÷ 0,05 = 13 m². Com 1,20 m de diâmetro, o fundo dá 1,13 m² e a parede precisa de 11,87 m², o que pede 3,15 m de altura útil.</p>
<p>A norma também fixa:</p>
<ul>
<li><strong>Uso alternado:</strong> no mínimo dois sumidouros, cada um com 100% da capacidade, ou três com 50%. A troca é recomendada a cada seis meses, no máximo, para o solo recuperar a infiltração.</li>
<li><strong>Profundidade máxima</strong> de 3,5 m e <strong>diâmetro interno mínimo</strong> de 1,00 m.</li>
<li><strong>Distância ao lençol:</strong> pelo menos 1,50 m entre o fundo e o nível máximo do aquífero. Abaixo disso, só com avaliação técnica do risco de contaminação.</li>
<li><strong>Solo arenoso:</strong> camada filtrante de solo menos permeável com pelo menos 0,50 m em volta do sumidouro.</li>
<li><strong>Afastamentos:</strong> 3 m entre sumidouros, 3 m da fundação das edificações e 5 m de taludes com mais de 20°.</li>
</ul>
</section>
<section id="distancias">
<h2>Distâncias mínimas do sistema</h2>
<div class="table-scroll"><table>
<caption>Distâncias horizontais mínimas do sistema de tratamento (NBR 17076, 5.1.2)</caption>
<thead><tr><th scope="col">Elemento</th><th scope="col">Distância mínima</th></tr></thead>
<tbody>
<tr><th scope="row">Limites do terreno, construções e ramal predial de água</th><td>1,5 m</td></tr>
<tr><th scope="row">Rede pública de abastecimento de água</th><td>3,0 m</td></tr>
<tr><th scope="row">Poços freáticos e corpos d'água</th><td>15,0 m</td></tr>
<tr><th scope="row">Árvores e plantas com raízes que interfiram</th><td>3,0 m</td></tr>
<tr><th scope="row">Sumidouros e valas de infiltração</th><td>3,0 m</td></tr>
</tbody>
</table></div>
<p>As distâncias contam da face externa dos elementos. Em lote pequeno, onde não cabem, o projeto precisa indicar outra solução técnica (5.1.2.2). O sistema também deve ficar em local de fácil ligação à futura rede coletora da rua.</p>
</section>
"""
        + fontes([
            (ABNT, "ABNT NBR 17076:2024, Projeto de sistema de tratamento de esgoto de menor porte: requisitos, versão corrigida de 06/05/2025, itens 4.7.2, 5.1.2, 5.11, Anexo A, Anexo D e Anexo K (catálogo ABNT)"),
            (IFSC_ESGOTO, "Vitor Quintino Ocker, Aplicação da ABNT NBR 17076:2024 em projetos de tratamento local de esgoto, IFSC, 2025: dimensionamento do filtro anaeróbio pelo Anexo D"),
        ], "A taxa de infiltração do exemplo de sumidouro é hipotética; a do seu terreno vem do teste de percolação."),
        "tools": tools_box(
            "Estime a vazão de esgoto da edificação na",
            [("/ferramentas/planilhas/esgoto-vazao-contribuicao/", "planilha de vazão de contribuição de esgoto"), ("/ferramentas/planilhas/reservatorio-consumo/", "confira o consumo de água na planilha de reservatório")],
        ),
        "decision": decision(
            "Dimensione o sistema com o teste do seu terreno",
            "Envie a planta do lote, o número de moradores e, se houver, o teste de percolação. O projeto hidrossanitário dimensiona o tanque, o destino do efluente e as distâncias, com memória de cálculo e detalhes para a obra.",
            HIDRO, "Ver o projeto hidrossanitário", "guia-fossa-projeto-hidrossanitario",
            'Sem teste de percolação, a proposta indica o ensaio necessário para dimensionar o sumidouro.',
            "o esgoto do seu imóvel",
        ),
        "aside": [("/conteudos/dimensionamento-caixa-dagua/", "Dimensionamento da caixa d'água"), ("/conteudos/vazao-tubulacao-calculo/", "Vazão em tubulação: como calcular")],
        "tool_backlinks": [],
    },
]
