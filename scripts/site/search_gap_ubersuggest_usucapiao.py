"""Guia de 28/12/2026: planta e memorial descritivo para usucapião."""

from __future__ import annotations

from guide_technical_figures import BLUE, CONC, INK, LIME, RED, SOFT, c, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

SLUG = "usucapiao-planta-e-memorial-descritivo"
AVALIACAO = "/avaliacao-imoveis-urbanos/#comprar"
PLANALTO = "https://www.planalto.gov.br/ccivil_03/"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "avaliacao-imoveis-urbanos",
    "journey": "obra",
    "theme": "Avaliação de imóveis",
    "stage": "antes",
    "reason": "Usucapião tem 90,5 mil buscas mensais no Ubersuggest Brasil, e a consulta técnica 'planta e memorial descritivo para usucapião' é atendida por páginas sem exemplo numérico. Entrega memorial com vértices, azimutes e área que fecham, os casos de dispensa com artigo e a regra rural vigente, e leva à avaliação quando falta o valor do imóvel.",
    "title": "Planta e memorial descritivo para usucapião",
    "h1": "Planta e memorial descritivo para usucapião: o que devem conter, exemplo calculado e casos de dispensa",
    "description": "Veja o que a planta e o memorial para usucapião precisam trazer, quem assina, um exemplo com azimutes e área que fecham e quando a lei dispensa os dois.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Planta de um lote de quatro vértices, com medidas de 10,09 m, 24,39 m, 10,23 m e 25,11 m e área de 251,11 m²",
    "search": "planta e memorial descritivo para usucapião usucapião extrajudicial documentos memorial descritivo de imóvel modelo memorial descritivo usucapião planta usucapião art rrt confrontantes assinatura vizinho não assina dispensa planta apartamento loteamento georreferenciamento rural incra valor venal ata notarial",
    "toc": [("resposta", "O que a lei exige"), ("dispensa", "Quando a planta é dispensada"), ("itens", "O que a planta e o memorial trazem"), ("exemplo", "Exemplo de memorial"), ("assinaturas", "Quem assina e vizinho que recusa"), ("rural", "Imóvel urbano e rural"), ("documentos", "Outros documentos e valor"), ("devolucao", "Erros que geram devolução"), ("modalidades", "Modalidades e prazos"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="resposta">
<h2>Usucapião precisa de planta e memorial descritivo?</h2>
<p><strong>Sim. Na usucapião em cartório, o pedido leva planta e memorial descritivo assinados por profissional habilitado, com ART ou RRT, pelos titulares de direitos na matrícula do imóvel e pelos confrontantes.</strong> A exigência está no art. 216-A da Lei 6.015/1973 e no art. 401 do Código Nacional de Normas do CNJ (Provimento 149/2023). Os dois documentos são dispensados quando o imóvel é apartamento, outra unidade de condomínio edilício ou lote de loteamento regular, já descrito em matrícula própria.</p>
<p>A planta mostra o contorno do que é ocupado. O memorial narra o mesmo contorno, vértice por vértice, e servirá de base para a descrição na matrícula. É diferente do <a href="/conteudos/modelo-memorial-descritivo-obra/">memorial descritivo de obra</a>, que trata de materiais e acabamentos.</p>
</section>
<section id="dispensa">
<h2>Em que casos a planta é dispensada na usucapião</h2>
{tabela("Dispensa de planta e memorial", ["Imóvel ou caminho", "Situação", "Base e condição"], [
    ("Apartamento, sala ou casa em condomínio edilício regular", "<strong>Dispensados</strong> no cartório", "Art. 401, § 5º: basta mencionar a descrição da matrícula"),
    ("Lote inteiro de loteamento regularmente instituído", "<strong>Dispensados</strong> no cartório", "Mesmo parágrafo, com a descrição do lote na matrícula"),
    ("Parte de um lote, ou área que avança sobre o vizinho", "Prepare os dois", "A descrição da matrícula não retrata o que é ocupado"),
    ("Terreno sem matrícula ou dentro de gleba maior", "Exigidos", "Art. 401, II: não há descrição individual para aproveitar"),
    ("Ação judicial", "Depende do juiz", "O imóvel precisa estar individualizado; se a matrícula já o descreve por completo, o advogado pode pedir a dispensa"),
])}
<p>Antes de encomendar o levantamento, peça a certidão atualizada da matrícula. Se ela descreve exatamente o que é ocupado e o imóvel está nas duas primeiras linhas, leve o § 5º ao advogado e ao cartório.</p>
</section>
<section id="itens">
<h2>O que a planta e o memorial descritivo precisam conter</h2>
<p>Não há formulário nacional. A lista abaixo reúne o que a Lei de Registros Públicos pede para identificar um terreno e o que permite conferir a figura:</p>
<ul>
<li><strong>Localização:</strong> município, logradouro, número, bairro, quadra e lado par ou ímpar da rua.</li>
<li><strong>Amarração:</strong> distância até a esquina ou a edificação mais próxima. É o que prende o lote ao lugar.</li>
<li><strong>Vértices</strong> com nome e coordenadas, sistema de referência e fuso, como SIRGAS 2000, UTM 22S.</li>
<li><strong>Lados</strong> com azimute, distância e confrontante de cada trecho, com a matrícula vizinha quando existir.</li>
<li><strong>Área e perímetro</strong>, iguais nos dois documentos.</li>
<li><strong>Edificações</strong> e benfeitorias, que o pedido também descreve com as datas.</li>
<li><strong>Matrícula atingida</strong>, ou a informação de que não foi localizada, com a diferença entre área registrada e área ocupada.</li>
<li><strong>Escala, norte, data, responsável técnico, número da ART ou do RRT</strong> e campos de assinatura identificados.</li>
</ul>
<p>O desenho registra a posse como ela é no terreno. Copiar a medida do carnê de IPTU ou da escritura antiga leva para o processo uma área que ninguém mediu.</p>
</section>
<section id="exemplo">
<h2>Exemplo de memorial descritivo para usucapião, com a conta</h2>
<p>O lote abaixo é demonstrativo, com endereço, vizinhos e coordenadas fictícios. No IPTU constam 250 m². O levantamento encontrou quatro vértices:</p>
{tabela("Lote demonstrativo, SIRGAS 2000, UTM fuso 22S", ["Trecho", "E do 1º ponto (m)", "N do 1º ponto (m)", "Azimute", "Distância", "Confrontante"], [
    ("P1 a P2", "742.139,86", "6.945.212,12", "257°51'56\"", "10,09 m", "Rua A"),
    ("P2 a P3", "742.130,00", "6.945.210,00", "346°34'45\"", "24,39 m", "Lote 12"),
    ("P3 a P4", "742.124,34", "6.945.233,72", "73°48'58\"", "10,23 m", "Lote 5"),
    ("P4 a P1", "742.134,16", "6.945.236,57", "166°52'38\"", "25,11 m", "Lote 14"),
])}
{figura(SLUG, "Lote com vértices P1 a P4, frente para a Rua A e área de 251,11 m²", "Lote demonstrativo. O contorno é percorrido em um só sentido, de P1 até voltar a P1.")}
<p><em>“Inicia-se no vértice P1, de coordenadas E 742.139,86 m e N 6.945.212,12 m, no alinhamento da Rua A, lado par, quadra 7, a 18,40 m da esquina com a Rua B. Segue pelo alinhamento da Rua A com azimute de 257°51'56" e distância de 10,09 m até P2. Deste, confrontando com o lote 12, segue com azimute de 346°34'45" e distância de 24,39 m até P3. Deste, confrontando com o lote 5, segue com azimute de 73°48'58" e distância de 10,23 m até P4. Deste, confrontando com o lote 14, segue com azimute de 166°52'38" e distância de 25,11 m até P1, onde teve início a descrição, com perímetro de 69,82 m e área de 251,11 m². Azimutes, distâncias e área calculados no plano de projeção UTM.”</em></p>
<h3>Como conferir se o polígono fecha</h3>
<p>Multiplique cada distância pelo seno e pelo cosseno do azimute. As somas representam o deslocamento leste e norte, e devem voltar a zero. Aqui, com os valores já arredondados, a diferença é menor que 1 mm. A área sai das coordenadas, pela fórmula de Gauss: a soma dos produtos cruzados dá 502,22, e a metade é 251,11 m².</p>
<p>Agora troque dois algarismos e escreva 24,93 m no lugar de 24,39 m. <strong>O polígono passa a abrir 54 cm</strong>, e a planta já não corresponde ao texto.</p>
<p>Repare também na área. O IPTU dizia 250 m²; a medição achou 251,11 m². A usucapião especial urbana vale para área de até 250 m², então essa diferença precisa chegar ao advogado antes da escolha da modalidade.</p>
{tools_box("Para levar os vértices ao mapa ou conferir coordenadas, use o", [("/ferramentas/conversor-utm-sirgas-2000/", "conversor UTM e SIRGAS 2000")], "")}
</section>
<section id="assinaturas">
<h2>Quem assina a planta e o que fazer se o vizinho não assinar</h2>
<p>Assinam o responsável técnico, os titulares de direitos registrados na matrícula do imóvel e nas vizinhas, e os ocupantes a qualquer título. As firmas são reconhecidas, tanto na planta quanto no memorial. Engenheiros recolhem ART e arquitetos, RRT, e a atribuição profissional deve incluir esse tipo de levantamento. Veja <a href="/conteudos/art-crea-o-que-e/">como conferir uma ART</a>.</p>
<p><strong>A falta da assinatura do vizinho não encerra o pedido.</strong> O registrador o notifica para se manifestar em 15 dias, e o silêncio vale como concordância. Se ele não for encontrado, a notificação sai por edital. Quando a matrícula já traz descrição precisa e idêntica à área pedida, a intimação dos vizinhos é dispensada. Se morreu, os herdeiros podem assinar, com escritura que os declare únicos herdeiros. E quem tem compromisso de compra e venda quitado com o dono registrado pode usá-lo como consentimento dele, junto da certidão do distribuidor.</p>
<p>Recusa fundamentada é outra situação. O cartório tenta a conciliação e, sem acordo, o caso segue para o juiz. Se a divergência é de divisa, a prova passa a ser técnica, e uma <a href="/assistencia-tecnica-pericial-engenharia/">assistência técnica em perícia de engenharia</a> formula quesitos, acompanha a diligência e analisa o laudo do perito.</p>
{meio("Falta o valor do imóvel, porque não há IPTU lançado ou ele está em discussão?", AVALIACAO, "Comprar a avaliação do imóvel urbano", SLUG)}
</section>
<section id="rural">
<h2>Usucapião de imóvel urbano e rural: o que muda na planta</h2>
<p>No lote urbano, a lei federal não pede certificação do Incra. As coordenadas são recomendáveis: ao abrir matrícula, o registro de imóveis verifica no mapa eletrônico, o SIG-RI, se o polígono fecha e se há sobreposição com outro imóvel.</p>
<p>No rural, o caminho escolhido altera a exigência:</p>
{tabela("Georreferenciamento na usucapião rural", ["Caminho", "Regra vigente"], [
    ("Cartório, área menor que 100 hectares", "A identificação georreferenciada e certificada pelo Incra passa a ser exigida a partir de <strong>21 de outubro de 2029</strong> (Decreto 12.689/2025)"),
    ("Cartório, área de 100 hectares ou mais", "O decreto também adiou a exigência, mas uma liminar da Justiça Federal, de 7 de maio de 2026, <strong>suspendeu o adiamento</strong> onde o prazo antigo já tinha vencido. A decisão preserva o prazo de 2029 para áreas abaixo de 101 hectares; entre 100 e 101, consulte o cartório"),
    ("Cartório, qualquer área", "CAR e CCIR quitado são pedidos desde já"),
    ("Ação judicial", "Memorial georreferenciado <strong>exigido desde já</strong>, em qualquer dimensão, nas ações ajuizadas a partir de novembro de 2005 (Decreto 5.570/2005, art. 2º). O STJ aplicou a regra à usucapião em 2013"),
])}
<p>A liminar é provisória: confirme a situação dela antes do protocolo. Mesmo com o prazo maior, pergunte ao registrador que nível de precisão ele aceita. O guia de <a href="/conteudos/georreferenciamento-de-imovel/">georreferenciamento de imóvel</a> explica vértices, precisão e certificação.</p>
</section>
<section id="documentos">
<h2>Usucapião extrajudicial: documentos além da planta</h2>
<ul>
<li>requerimento assinado por advogado ou defensor público;</li>
<li>ata notarial, feita por tabelião do município do imóvel, sobre o tempo e as características da posse;</li>
<li>justo título, contas, carnês, contratos e outras provas de origem e continuidade;</li>
<li>certidões da Justiça Estadual e da Federal, emitidas nos últimos 30 dias;</li>
<li>certidão que comprove se o imóvel é urbano ou rural, com até 30 dias;</li>
<li>valor do imóvel.</li>
</ul>
<p>Sobre o valor, a regra é objetiva: usa-se o <strong>valor venal do último IPTU ou ITR</strong>. Se não houver lançamento, informa-se o valor de mercado aproximado. O laudo não integra a lista obrigatória. Ele ajuda quando falta base para esse número e, depois do registro, em venda, partilha ou disputa sobre o preço.</p>
</section>
<section id="devolucao">
<h2>Erros que fazem o cartório devolver planta e memorial</h2>
{tabela("Conferência antes do protocolo", ["Verifique", "O que costuma dar errado"], [
    ("Planta × memorial", "Distância, azimute ou área diferentes entre os dois"),
    ("Fechamento", "Lado omitido, sentido invertido ou número trocado"),
    ("Matrículas vizinhas", "Confrontante citado pelo apelido ou dono anterior"),
    ("Área registrada × ocupada", "Diferença existente, mas não explicada"),
    ("Amarração", "Lote desenhado sem distância até a esquina"),
    ("Imóvel público no entorno", "Rua, praça ou faixa de domínio dentro do polígono"),
    ("ART ou RRT", "Atividade ou endereço que não correspondem ao serviço"),
    ("Assinaturas", "Sem reconhecimento de firma ou só em um dos documentos"),
])}
<p>Imóvel público não se adquire por usucapião. União, Estado e Município são cientificados e têm 15 dias para se manifestar, o que torna o limite com a rua um ponto a medir com cuidado.</p>
</section>
<section id="modalidades">
<h2>Modalidades de usucapião e prazos de posse</h2>
{tabela("Prazos no Código Civil", ["Modalidade", "Posse", "Limite de área"], [
    ("Extraordinária (art. 1.238)", "15 anos; 10 com moradia habitual ou obras produtivas", "Não há"),
    ("Ordinária (art. 1.242)", "10 anos, com justo título e boa-fé; 5 se a compra teve registro depois cancelado, com moradia ou investimento", "Não há"),
    ("Especial urbana (art. 1.240)", "5 anos, com moradia e sem outro imóvel", "250 m²"),
    ("Especial rural (art. 1.239)", "5 anos, com moradia, produção e sem outro imóvel", "50 hectares"),
    ("Familiar (art. 1.240-A)", "2 anos, com moradia em imóvel dividido com ex-cônjuge ou ex-companheiro que abandonou o lar, sem outro imóvel", "250 m², urbano"),
])}
<p>A posse precisa ser contínua e sem oposição, e cada modalidade tem outros requisitos. A escolha cabe ao advogado da causa. A planta informa a ele dois dados decisivos: a área e o que existe construído.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes</h2>
<h3>A planta e o memorial têm prazo de validade?</h3>
<p>O Provimento 149 não fixa prazo para eles, só para certidões. Ainda assim, um muro deslocado, uma ampliação ou a venda do lote vizinho pede atualização antes do protocolo.</p>
<h3>Posso usar a mesma planta na Justiça e no cartório?</h3>
<p>Em geral, sim, se ela retrata a mesma área e está completa. A exceção é o rural, porque a ação judicial pede georreferenciamento desde já.</p>
<h3>A construção irregular impede a usucapião?</h3>
<p>A falta de habite-se não impede o registro da propriedade pela via do cartório. A construção continua pendente de regularização na prefeitura: veja <a href="/conteudos/habite-se-como-tirar/">como tirar o habite-se</a>.</p>
<h3>Quanto custa a planta para usucapião?</h3>
<p>Não há tabela única. Pesam a extensão, o número de vértices, o acesso, a pesquisa das matrículas vizinhas e, no rural, a precisão e a certificação. Compare propostas que incluam campo, planta, memorial, ART ou RRT e correção de exigências do cartório.</p>
</section>
""" + fontes([
        (PLANALTO + "leis/l6015compilada.htm", "Lei 6.015/1973, arts. 216-A e 225"),
        ("https://atos.cnj.jus.br/atos/detalhar/5243", "CNJ, Provimento 149/2023, texto compilado (arts. 343-F e 398 a 423)"),
        (PLANALTO + "leis/2002/l10406compilada.htm", "Código Civil, arts. 1.238 a 1.244"),
        (PLANALTO + "decreto/2002/d4449.htm", "Decreto 4.449/2002, art. 10, com a redação do Decreto 12.689/2025"),
        (PLANALTO + "_ato2004-2006/2005/decreto/d5570.htm", "Decreto 5.570/2005, art. 2º, ações judiciais sobre imóvel rural"),
        ("https://www.irib.org.br/stj-georreferenciamento-eacute-obrigat-oacute-rio-para-usucapi-atilde-o-de-im-oacute-vel-rural/", "IRIB, decisão do STJ sobre georreferenciamento na usucapião rural"),
        ("https://www.irib.org.br/justica-federal-reestabelece-obrigatoriedade-de-certificacao-georreferenciada-pelo-incra/", "IRIB, liminar que suspendeu em parte o Decreto 12.689/2025"),
    ]),
    "decision": decisao(
        "Tenha um valor de mercado sustentado para o imóvel urbano",
        "Quando não há valor venal lançado, ou quando o imóvel já registrado vai para venda, partilha ou processo, a CONFENGE elabora o laudo de avaliação com ART, por R$ 899 por imóvel. O prazo é de 10 dias úteis a partir do início combinado, com a documentação completa. Por R$ 1.798, sai em 24 horas após documentos completos e vistoria, se necessária. Informe cidade, tipo de imóvel e finalidade, e envie a matrícula, a planta ou o memorial que já tiver.",
        AVALIACAO, "Comprar a avaliação do imóvel", SLUG,
        "Olá, CONFENGE. Li o guia de usucapião e preciso do valor de um imóvel urbano. Cidade: ___. Tipo de imóvel: ___. Finalidade: ___. Já tenho matrícula ou planta: ___."),
    "aside": [("/conteudos/georreferenciamento-de-imovel/", "Georreferenciamento de imóvel"), ("/conteudos/modelo-laudo-avaliacao-imovel/", "Modelo de laudo de avaliação"), ("/conteudos/habite-se-como-tirar/", "Habite-se: como tirar")],
}


def desenho() -> str:
    # Lote do exemplo em planta, norte para cima, com a inclinação exagerada para leitura.
    b = r(0, 0, 1200, 630, SOFT, "none", 0)
    b += p("M0 560L1200 500V630H0z", CONC, "none", 0) + l(0, 560, 1200, 500, INK, 5)
    pts = {"P1": (760, 522), "P2": (420, 539), "P3": (372, 130), "P4": (716, 88)}
    b += p("M" + "L".join(f"{x} {y}" for x, y in pts.values()) + "z", "#fff", INK, 9)
    for (x, y), s, dx, dy, anchor in ((pts["P1"], "P1", 34, -14, "start"), (pts["P2"], "P2", -32, -20, "end"), (pts["P3"], "P3", -30, -8, "end"), (pts["P4"], "P4", 30, -6, "start")):
        b += c(x, y, 16, RED, INK, 4) + t(x + dx, y + dy, s, 50, RED, anchor)
    b += t(566, 300, "251,11 m²", 56) + t(570, 358, "de área", 46)
    b += t(590, 490, "10,09 m", 46, BLUE) + t(552, 178, "10,23 m", 46, BLUE)
    b += t(368, 350, "24,39 m", 46, BLUE, "end") + t(770, 330, "25,11 m", 46, BLUE, "start")
    b += t(600, 604, "Rua A", 48)
    b += t(110, 440, "Lote 12", 46) + t(1040, 440, "Lote 14", 46) + t(545, 66, "Lote 5", 46)
    # norte
    return b + p("M1080 210V80M1080 60L1056 116H1104z", LIME, INK, 6) + t(1080, 262, "N", 50)
