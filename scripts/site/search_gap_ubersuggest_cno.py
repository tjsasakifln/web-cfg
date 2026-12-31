"""Guia de 28/12/2026: CNO, Cadastro Nacional de Obras, e o INSS da obra."""

from __future__ import annotations

from guide_technical_figures import BLUE, CONC, DARK, INK, LIME, RED, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

SLUG = "cno-cadastro-nacional-de-obras"
PROJETO = "/projetos-prontos/#contato-projetos"
RFB = "https://www.gov.br/receitafederal/pt-br/"
NORMA = "https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto="

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "projetos-prontos",
    "journey": "obra",
    "theme": "Aprovação e regularização",
    "stage": "antes",
    "reason": "CNO tem 18,1 mil buscas mensais, 'cno obra', 5,4 mil, e 'cnd obra', 2,9 mil, no Ubersuggest Brasil. Resolve a conta oficial do INSS da obra em cinco cenários, mostra o degrau dos 100 m² e a mudança da certidão no cartório, e leva ao projeto com quadro de áreas e ART.",
    "title": "CNO: como inscrever a obra e calcular o INSS",
    "h1": "CNO: quem precisa inscrever a obra, em que prazo e quanto a área pesa no INSS",
    "description": "Veja quem inscreve a obra no CNO em 30 dias, quem está dispensado, os documentos e a conta do INSS: de 100 para 101 m², o valor dobra para pessoa física.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Duas casas de alvenaria, uma de 100 m² e outra de 101 m², com barras mostrando o INSS da obra dobrar de R$ 3.930 para R$ 7.939",
    "search": "cno cadastro nacional de obras cno obra o que é cno como tirar cno cnd obra cnd inss obra regularizar obra na receita federal inss de obra sero dctfweb aferição vau fator social cei certidão averbação habite-se reforma pessoa física",
    "toc": [("o-que-e", "O que é o CNO"), ("quem", "Quem inscreve e quem está dispensado"), ("documentos", "Como tirar: dados e documentos"), ("sequencia", "Do CNO à certidão"), ("conta", "INSS da obra: a conta"), ("erros", "Erros de área e tipo"), ("cartorio", "Alvará, habite-se e cartório"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="o-que-e">
<h2>O que é o CNO e quem precisa fazer</h2>
<p><strong>O CNO, Cadastro Nacional de Obras, é a inscrição da obra na Receita Federal, e deve ser feito em até 30 dias do início da construção, demolição, reforma ou ampliação.</strong> A inscrição é gratuita, pela internet, e cabe ao dono da obra ou à construtora contratada por empreitada total. O número gerado identifica a obra nas declarações de mão de obra e, no fim, permite calcular o INSS e emitir a certidão. Há poucas dispensas, e a mais conhecida só vale para casa de até 70 m² feita sem mão de obra remunerada.</p>
<p>O cadastro é da obra, e não da pessoa ou da empresa. Ele também não autoriza a construir: isso é papel do <a href="/conteudos/alvara-de-construcao-como-tirar/">alvará de construção</a>, emitido pela prefeitura.</p>
</section>
<section id="quem">
<h2>Quem é responsável pela inscrição e quem está dispensado</h2>
<p>O tipo de contrato define o responsável. Contratar “uma empresa” não transfere a obrigação por si só: isso ocorre na empreitada total com construtora.</p>
{tabela("Quem inscreve a obra", ["Situação", "Responsável"], [
    ("Dono contrata pedreiros ou toca a própria obra", "Dono da obra, com CPF ou CNPJ"),
    ("Construtora assume a obra inteira, por empreitada total", "Construtora"),
    ("Dono divide a obra em contratos parciais", "Dono da obra"),
    ("Empresa executa tudo, mas não é construtora", "Dono da obra, que é o contratante"),
    ("Incorporação", "Incorporador"),
    ("Consórcio em empreitada total", "Consórcio ou empresa líder, conforme quem assina o contrato"),
])}
<p>São três as saídas da regra geral:</p>
<ul>
<li><strong>Casa de até 70 m²:</strong> dono pessoa física, sem outro imóvel, construção residencial unifamiliar, econômica ou popular, para uso próprio e sem mão de obra remunerada. As condições se somam. Pagou um pedreiro, a dispensa acabou.</li>
<li><strong>Reforma de pequeno valor:</strong> obra de empresa com contabilidade regular, sem mudança de área e com custo total de até 20 vezes o teto do salário de contribuição. Para obra iniciada em 2026, com teto de R$ 8.475,55, o limite é de <strong>R$ 169.511,00</strong>. O teto muda em janeiro, e vale o da data de início.</li>
<li><strong>Atividade classificada como serviço:</strong> os itens marcados com “(SERVIÇO)” no Anexo VI da IN RFB 2.110/2022 não recebem inscrição. Confira ali a atividade contratada.</li>
</ul>
<p><strong>Reforma feita por pessoa física não entra na dispensa de pequeno valor</strong>, ainda que barata.</p>
</section>
<section id="documentos">
<h2>Como tirar o CNO: dados e documentos</h2>
<p>O acesso é pelo serviço “Inscrever ou atualizar CNO” do gov.br. O sistema não pede anexo no momento da inscrição, mas a Receita pode intimar o responsável a provar o que declarou. Reúna antes:</p>
<ul>
<li>alvará, projeto aprovado, habite-se ou certidão da prefeitura, com o mesmo endereço e a mesma área;</li>
<li>data real de início, que abre o prazo de 30 dias;</li>
<li>nome e CPF ou CNPJ de todos os responsáveis, inclusive coproprietários;</li>
<li>número da ART ou do RRT, registro do profissional que responde pela obra ou pelo projeto. Veja <a href="/conteudos/art-crea-o-que-e/">o que é a ART e quem emite</a>;</li>
<li>quadro de áreas separado por categoria (obra nova, acréscimo, reforma, demolição), destinação (residencial, comercial, galpão) e tipo (alvenaria, madeira ou mista);</li>
<li>área de piscina, quadra e garagem externa em linhas próprias, com indicação de coberta ou descoberta.</li>
</ul>
<p>A regra é uma inscrição por projeto. Mudou a área, o responsável ou o endereço? A atualização também tem 30 dias. Onde a prefeitura não exige projeto aprovado, como em parte da zona rural, a área pode ser provada por laudo técnico com ART ou RRT.</p>
<p>Perder o prazo sujeita o responsável à multa do art. 92 da Lei 8.212. Em 2026, a faixa geral dessa multa vai de R$ 3.499,80 a R$ 349.978,53, conforme a gravidade.</p>
{meio("O projeto ainda não tem quadro de áreas, ou o desenho não bate com a obra?", PROJETO, "Peça o projeto com as áreas definidas", SLUG)}
</section>
<section id="sequencia">
<h2>CNO, Sero, DCTFWeb e CND: a ordem até a certidão</h2>
<ol>
<li><strong>CNO, no início.</strong> A obra ganha número.</li>
<li><strong>Declarações durante a obra.</strong> Salários e notas de empreiteiras são informados com o vínculo ao CNO. O que foi declarado abate a conta final.</li>
<li><strong>Sero, no fim.</strong> O Serviço Eletrônico para Aferição de Obras compara a mão de obra estimada pela área com a declarada.</li>
<li><strong>DCTFWeb Aferição de Obras.</strong> É a declaração da diferença. Deve ser transmitida até o último dia útil do mês em que os dados entraram no Sero.</li>
<li><strong>Darf.</strong> Vence no dia 20 do mês seguinte, ou no dia útil anterior.</li>
<li><strong>Certidão.</strong> A CND, negativa, sai com a obra quitada. A CPEND, positiva com efeito de negativa, pode sair logo após a aferição, com o débito ainda a vencer. A validade é de 180 dias.</li>
</ol>
<p>Confira tudo antes de emitir a certidão. Até ali a aferição pode ser retificada. Depois, mudar metragem ou destinação exige processo na Receita e anulação da certidão.</p>
</section>
<section id="conta">
<h2>Quanto custa o INSS da obra: a conta resolvida</h2>
<p>A inscrição não custa nada. O que pesa é a contribuição sobre a mão de obra, estimada assim na casa de alvenaria de até 1.000 m²:</p>
<p><strong>INSS = VAU × área equivalente × 20% × fator social × 36,8%</strong></p>
<ul>
<li><strong>VAU</strong> é o valor por metro quadrado da tabela mensal da Receita, por estado e destinação. Vale a do mês da aferição. Consulte no Sero, no menu Aferições, informando ano e estado.</li>
<li><strong>Área equivalente</strong> é 89% da área principal da casa. Piscina, quadra e garagem térrea fora do corpo da casa entram por 50% quando cobertas e por 25% quando descobertas. A garagem externa usa o VAU de galpão.</li>
<li><strong>20%</strong> é a parcela de mão de obra na alvenaria. Em madeira ou tipo misto, 15%. Casa popular de até 70 m², assim classificada pelo município, tem percentuais próprios: 98% de equivalência e 12% de mão de obra na alvenaria.</li>
<li><strong>Fator social</strong> só existe para pessoa física: 20% até 100 m², 40% até 200, 55% até 300, 70% até 400 e 90% acima disso.</li>
<li><strong>36,8%</strong> é a soma das alíquotas aplicadas pelo Sero.</li>
</ul>
<p>Exemplo demonstrativo, com VAU hipotético de R$ 3.000,00/m², dono pessoa física, nenhuma remuneração declarada durante a obra e sem uso de concreto ou argamassa usinados, que geram um abatimento calculado pelo Sero:</p>
{tabela("INSS estimado em cinco cenários (VAU hipotético de R$ 3.000,00)", ["Casa", "Área equivalente", "Fator social", "INSS"], [
    ("100 m², alvenaria", "89,00 m²", "20%", "R$ 3.930,24"),
    ("<strong>101 m², alvenaria</strong>", "89,89 m²", "<strong>40%</strong>", "<strong>R$ 7.939,08</strong>"),
    ("100 m², tipo misto", "89,00 m²", "20%", "R$ 2.947,68"),
    ("150 m² e piscina descoberta de 30 m², separada no projeto", "141,00 m²", "40%", "R$ 12.453,12"),
    ("A mesma obra, com 180 m² sem separar a piscina", "160,20 m²", "40%", "R$ 14.148,86"),
])}
{figura(SLUG, "Comparação entre casa de 100 m² e casa de 101 m², com INSS de R$ 3.930 e R$ 7.939", "O percentual da faixa vale para a obra inteira, e não só para o metro que passou. Exemplo com VAU hipotético de R$ 3.000,00/m².")}
<p>Para usar o seu número, multiplique o resultado pelo VAU do mês e divida por 3.000. A proporção entre as linhas se mantém.</p>
<h3>Declarar a mão de obra pode zerar a diferença</h3>
<p>Na obra predial de pessoa física existe ainda o fator de ajuste. Se as remunerações declaradas, corrigidas, chegam a <strong>50% da mão de obra estimada em obra de até 350 m²</strong>, ou a 70% acima disso, e a DCTFWeb foi entregue em todo o período exigido, não há saldo a recolher na aferição. Na casa de 100 m² do exemplo, a mão de obra estimada é de R$ 10.680,00: a metade são R$ 5.340,00 em remunerações declaradas. Os 50% são o critério de conferência da Receita: tudo o que for pago na obra tem de ser declarado. É dado para levar ao responsável pela folha antes do primeiro pagamento, porque depois não se recompõe com facilidade.</p>
</section>
<section id="erros">
<h2>Erros de área e de tipo de obra que mudam o INSS</h2>
<ul>
<li><strong>Passar da faixa sem perceber.</strong> A piscina e a garagem contam no total que define o fator social. Uma casa de 95 m² com piscina de 20 m² soma 115 m² e sai da faixa de 20%.</li>
<li><strong>Não separar a área complementar no projeto arquitetônico.</strong> Sem a discriminação, a regra manda tratar tudo como área principal. Se o desenho não diz se é coberta, presume-se coberta.</li>
<li><strong>Tratar varanda como complementar.</strong> Varanda, terraço, churrasqueira aberta e garagem dentro do corpo da casa são área principal.</li>
<li><strong>Escolher “mista” por causa da laje.</strong> Laje pré-moldada não muda o tipo. Contam a estrutura e as paredes externas. A conta sairia menor que a devida, e a diferença pode ser cobrada.</li>
<li><strong>Lançar a casa inteira em uma ampliação.</strong> No acréscimo, a mão de obra é calculada sobre a área acrescida; a parte existente precisa estar identificada.</li>
<li><strong>Chamar de reforma o que aumentou área.</strong> Reforma tem 35% da mão de obra da obra nova, mas só quando não há acréscimo.</li>
</ul>
<p>Separar corretamente não é artifício: a área informada tem de ser a construída. Informação inexata também gera multa. O ganho está em o projeto mostrar cada parcela como ela é.</p>
{tools_box("Para conferir as áreas antes de preencher, use o", [("/ferramentas/medir-planta-pdf/", "medidor de planta em PDF")], ", que calcula áreas a partir da escala do desenho")}
</section>
<section id="cartorio">
<h2>Alvará, habite-se e CND da obra: quem pede o quê</h2>
<p>O alvará abre a obra na prefeitura. O CNO a identifica na Receita. O <a href="/conteudos/habite-se-como-tirar/">habite-se</a> confirma a conclusão, e a averbação leva a construção para a matrícula. As áreas precisam coincidir nas quatro etapas, porque uma diferença de poucos metros reaparece como exigência.</p>
<p>A lei federal ainda prevê a certidão da obra para averbar a construção. Só que o Conselho Nacional de Justiça vem decidindo que o cartório não pode condicionar o ato a ela. <strong>Em São Paulo, o Provimento CG 17/2026, de agosto, retirou a certidão da lista:</strong> a averbação passou a depender do habite-se ou documento equivalente. Nos demais estados, confirme com o registro de imóveis antes de juntar os papéis.</p>
<p>A mudança é registral. A contribuição continua devida, e a Receita envia aviso ao responsável pela obra pendente. Quem ignora o prazo pode ser fiscalizado, com multa de 75% a 225% sobre o valor lançado.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes</h2>
<h3>Qual é a diferença entre CNO e CEI?</h3>
<p>O CEI era a matrícula antiga, usada também para obras. O CNO o substituiu nessa função. Obra com CEI ativo é migrada e mantém o número.</p>
<h3>A obra já terminou e nunca teve CNO. Dá para regularizar?</h3>
<p>Sim. A inscrição pode ser feita depois, com a data real de início, e segue para aferição. Quem tem vínculo com o imóvel, como o comprador, também pode inscrever. Obra antiga pode ter o período alcançado pela decadência, em regra de cinco anos contados do primeiro dia do ano seguinte, desde que habite-se, IPTU com a área ou outro documento aceito prove a data.</p>
<h3>Obra parada precisa manter o CNO?</h3>
<p>Precisa. Registre a paralisação e o reinício no cadastro. Se ela não será retomada, a parte executada pode ser regularizada com laudo técnico que informe o que foi construído.</p>
<h3>Por que a inscrição aparece suspensa?</h3>
<p>As causas incluem dado inconsistente, corresponsável que não confirmou a participação e CPF de titular falecido. Desde março de 2026, a obra em procedimento fiscal também pode ser suspensa. O motivo aparece na consulta do cadastro.</p>
</section>
""" + fontes([
        (NORMA + "122299", "Receita Federal, IN RFB 2.061/2021, texto vigente do CNO (arts. 3º a 23)"),
        (NORMA + "116968", "Receita Federal, IN RFB 2.021/2021, texto vigente da aferição (arts. 6º, 7º, 25, 26, 33, 34, 41 a 44)"),
        (RFB + "centrais-de-conteudo/publicacoes/manuais/manual-do-sero/manual-do-sero.pdf", "Receita Federal, Manual do Sero, com a consulta à tabela VAU"),
        ("https://www.gov.br/pt-br/servicos/inscrever-ou-atualizar-cadastro-de-obra-de-construcao-civil", "Gov.br, serviço Inscrever ou atualizar CNO"),
        (RFB + "acesso-a-informacao/perguntas-frequentes/construcao-civil/construcao-civil", "Receita Federal, perguntas frequentes de construção civil"),
        (RFB + "assuntos/construcao-civil/cobranca", "Receita Federal, aviso para regularização de obra"),
        ("https://www.gov.br/previdencia/pt-br/assuntos/rpps/documentos/PortariaInterministerialMPSMF13de9dejaneirode2026.pdf", "Portaria MPS/MF 13/2026, teto e multas de 2026"),
        ("https://www.planalto.gov.br/ccivil_03/leis/l8212cons.htm", "Lei 8.212/1991, arts. 47, 49 e 92"),
        ("https://esaj.tjsp.jus.br/gcn-services/api/publico/parecer/visualizar/pdf/d3oq7Wx0Ep", "TJSP, Parecer 352/2026-E e Provimento CG 17/2026"),
    ]),
    "decision": decisao(
        "Comece a obra com projeto, áreas discriminadas e ART",
        "Informe o terreno, a metragem pretendida e o que já existe, seja alvará, desenho ou só a ideia da casa. A CONFENGE elabora os projetos residenciais por disciplina, com áreas identificadas e ART ou RRT de projeto, para você usar na prefeitura, preencher o cadastro com dados do desenho e contratar a execução com o escopo definido. Há modelos por tamanho de terreno, entre eles uma casa térrea de 99 m².",
        PROJETO, "Solicitar projetos da obra", SLUG,
        "Olá, CONFENGE. Li o guia do CNO e preciso do projeto da obra. Cidade: ___. Área prevista: ___ m². Já tenho alvará ou desenho: ___."),
    "aside": [("/conteudos/alvara-de-construcao-como-tirar/", "Alvará de construção: como tirar"), ("/conteudos/habite-se-como-tirar/", "Habite-se: como tirar"), ("/conteudos/art-crea-o-que-e/", "ART: o que é e quem emite")],
}


def desenho() -> str:
    base = 440
    b = r(0, base, 1200, 190, CONC, "none", 0) + l(0, base, 1200, base, INK, 6)
    for x, area, h, cor, valor, fator in ((60, "100 m²", 119, LIME, "R$ 3.930", "faixa de 20%"), (650, "101 m²", 240, RED, "R$ 7.939", "faixa de 40%")):
        # casa
        b += r(x, 270, 240, 170, "#fff", INK, 6) + p(f"M{x - 24} 270L{x + 120} 170L{x + 264} 270z", DARK, INK, 6)
        b += r(x + 150, 340, 56, 100, BLUE, INK, 5) + r(x + 34, 330, 74, 56, "#cfe3f4", INK, 5)
        b += t(x + 120, 130, area, 64)
        # barra do INSS
        b += r(x + 330, base - h, 110, h, cor, INK, 6)
        b += t(x + 385, base - h - 26, valor, 50)
        b += t(x + 235, 514, fator, 50)
    return b + t(600, 594, "INSS da obra no exemplo: 1 m² a mais dobra a conta", 46)
