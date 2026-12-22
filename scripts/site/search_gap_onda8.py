"""Onda 8: grupos adiados da pesquisa Antares de 07/12/2026.

Habite-se (18 sugestões sem página), alvará de construção (7) e aterramento
TN/TT (24) ficaram fora da onda 7 porque os dois primeiros dependem de regra
municipal e o terceiro pedia seção própria ligada ao projeto elétrico. Os
guias de habite-se e alvará explicam o caminho geral com fontes federais
(Constituição, Estatuto da Cidade, Lei 6.015, Lei 6.496, Lei 5.194 e Receita
Federal) e dizem onde a regra é do município, sem prazos nem taxas locais. O
guia de aterramento cita a NBR 5410 nas seções aplicáveis; a tabela do
condutor de proteção foi conferida na reprodução do guia de dimensionamento
de um fabricante de cabos. Ver docs/campaigns/2026-12-07-antares-demanda-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

ELETRICO = "/projeto-eletrico/"
SPDA = "/projeto-spda/"
COMPLEMENTARES = "/projetos-complementares-engenharia/"
PROJETOS = "/projetos/"
INCENDIO = "/projeto-prevencao-incendio/"
REVISAO = "/revisao-tecnica-projetos-engenharia/"

PUBLICADO = "2026-12-08"
PUBLICADO_ROTULO = "8 de dezembro de 2026"
CONSULTA = "Consulta feita em 8 de dezembro de 2026."
ABNT = "https://www.abntcatalogo.com.br/"
PRYSMIAN = "https://br.prysmian.com/sites/default/files/atoms/files/Guia_de_Dimensionamento-Baixa_Tensao_Rev9.pdf"
CF88 = "https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm"
ESTATUTO = "https://www.planalto.gov.br/ccivil_03/leis/leis_2001/l10257.htm"
LRP = "https://www.planalto.gov.br/ccivil_03/leis/l6015compilada.htm"
LEI_ART = "https://www.planalto.gov.br/ccivil_03/leis/l6496.htm"
LEI_5194 = "https://www.planalto.gov.br/ccivil_03/leis/l5194.htm"
LEI_CAU = "https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2010/lei/l12378.htm"
RFB_CNO = "https://www.gov.br/receitafederal/pt-br/assuntos/construcao-civil/cno"
RFB_CND = "https://www.gov.br/receitafederal/pt-br/assuntos/construcao-civil/cnd"
RFB_NOVA = "https://www.gov.br/receitafederal/pt-br/assuntos/construcao-civil/nova"
CBMSC = "https://www.cbm.sc.gov.br/index.php/sci/sci-cidadao"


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
    # ------------------------------------------------------------------ habite-se
    {
        "slug": "habite-se-como-tirar",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projetos-complementares-engenharia",
        "theme": "Aprovação e regularização",
        "stage": "durante",
        "reason": "Grupo habite-se da pesquisa Antares de 07/12/2026 (18 sugestões sem página: como tirar, documentos, quanto custa, casa sem habite-se); entrega o caminho da vistoria à averbação na matrícula e leva aos projetos e documentos técnicos da obra.",
        "title": "Habite-se: o que é, documentos e passo a passo",
        "h1": "Habite-se: o que é, quais documentos a obra precisa e o caminho até a averbação na matrícula",
        "description": "Como tirar o habite-se: o que a prefeitura confere na vistoria, os documentos técnicos que a obra precisa ter, o papel do Corpo de Bombeiros e da Receita Federal e a averbação da construção na matrícula.",
        "image": "/assets/tool-showcase/prontidao.jpg",
        "image_alt": "Ilustração da ferramenta de prontidão técnica de obra privada da CONFENGE",
        "search": "habite-se o que é como tirar habite-se documentos necessários quanto custa habite-se casa sem habite-se pode vender financiar certificado de conclusão de obra auto de conclusão vistoria da prefeitura cnd de obra sero cno averbação da construção na matrícula bombeiros",
        "toc": [("o-que-e", "O que é"), ("vistoria", "O que a prefeitura confere"), ("documentos", "Documentos técnicos"), ("depois", "Depois do habite-se"), ("divergencia", "Obra diferente do projeto"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é o habite-se</h2>
<p>O habite-se é o documento da prefeitura que atesta que a obra foi concluída de acordo com o projeto aprovado e o alvará, e que a edificação pode ser ocupada. O nome muda de cidade para cidade: habite-se, certificado de conclusão, auto de conclusão de obra ou carta de habitação. A função é a mesma.</p>
<p>Quem define o procedimento, os documentos, as taxas e os prazos é o município, porque a Constituição dá a ele o controle do uso e da ocupação do solo urbano (art. 30, VIII). Por isso a lista exata está no código de obras e no portal da sua prefeitura. O que vale em todo o país é a sequência: alvará e projeto aprovado antes de construir, vistoria ao final, habite-se, regularização da obra na Receita Federal e averbação da construção no Registro de Imóveis.</p>
</section>
<section id="vistoria">
<h2>O que a prefeitura confere na vistoria</h2>
<p>O fiscal compara a obra pronta com o projeto aprovado. Os pontos mais conferidos são:</p>
<ul>
<li><strong>Implantação e área:</strong> recuos, área construída, número de pavimentos e altura iguais aos do projeto aprovado.</li>
<li><strong>Uso:</strong> a edificação é usada para o que foi aprovado, residencial, comercial ou misto.</li>
<li><strong>Itens urbanísticos:</strong> calçada, área permeável, vagas e acessibilidade, quando o código do município exige.</li>
<li><strong>Ligações:</strong> esgoto ligado à rede ou sistema individual executado conforme o projeto. Alguns municípios pedem vistoria sanitária própria.</li>
</ul>
<p>Obra pronta é obra terminada: em geral a prefeitura não emite o habite-se com fachada, calçada ou instalações por fazer. Alguns municípios admitem habite-se parcial para unidades prontas de um conjunto; confira se a sua prefeitura prevê essa modalidade.</p>
</section>
<section id="documentos">
<h2>Documentos técnicos que a obra precisa ter</h2>
<p>A parte técnica do pedido é a que mais atrasa, porque depende de quem projetou e de quem executou. Reúna antes de protocolar:</p>
<ul>
<li><strong>Alvará e projeto aprovado:</strong> a cópia carimbada pela prefeitura é a referência da vistoria.</li>
<li><strong>ART ou RRT de execução:</strong> a Lei 6.496/1977 sujeita todo contrato de execução de obra à Anotação de Responsabilidade Técnica no CREA; arquitetos emitem o RRT no CAU. A responsabilidade pela execução fica com quem conduziu a obra, e a ART precisa estar ativa ou baixada na conclusão, conforme a regra do conselho.</li>
<li><strong>Corpo de Bombeiros:</strong> edificações sujeitas às normas estaduais de segurança contra incêndio precisam do projeto preventivo aprovado e da vistoria do Corpo de Bombeiros antes do habite-se municipal. Em Santa Catarina, por exemplo, o pedido de habite-se do Corpo de Bombeiros é feito pelo sistema e-SCI. Quais edificações estão dispensadas é regra de cada estado.</li>
<li><strong>Laudos e declarações das instalações:</strong> conforme o município e o tipo de edificação, a prefeitura ou o Corpo de Bombeiros pedem laudo de estanqueidade da rede de gás, laudo do SPDA, declaração de execução das instalações ou relatório fotográfico.</li>
<li><strong>Documentos do imóvel e do proprietário:</strong> matrícula atualizada e comprovante de quitação dos tributos municipais do lote, quando exigidos.</li>
</ul>
</section>
<section id="depois">
<h2>Depois do habite-se: Receita Federal e cartório</h2>
<p>O habite-se não coloca a casa na matrícula sozinho. Há mais duas etapas, ambas federais:</p>
<ol>
<li><strong>Cadastro da obra no CNO:</strong> a obra deve ser inscrita no Cadastro Nacional de Obras da Receita Federal em até 30 dias do início, pela IN RFB 2.061/2021, art. 18. Se a obra não foi cadastrada no começo, a inscrição é feita agora.</li>
<li><strong>Aferição no SERO:</strong> com o habite-se, o responsável informa a obra no Serviço Eletrônico para Aferição de Obras. O sistema calcula a contribuição previdenciária da obra, abate o que foi recolhido e gera o saldo, se houver.</li>
<li><strong>Certidão da obra:</strong> com o saldo pago, a Receita emite a certidão negativa de débitos da obra (CND). A certidão positiva com efeitos de negativa pode ser emitida logo após a aferição, nos casos previstos.</li>
<li><strong>Averbação na matrícula:</strong> com habite-se e certidão, o Registro de Imóveis averba a edificação (Lei 6.015/1973, art. 167, II, item 4). A lei trata as averbações como obrigatórias (art. 169). Sem averbação, a matrícula continua mostrando só o terreno, e a venda com financiamento bancário costuma travar nesse ponto.</li>
</ol>
</section>
<section id="divergencia">
<h2>Quando a obra ficou diferente do projeto</h2>
<p>Ampliação, mudança de layout, um pavimento a mais ou recuo diferente fazem a vistoria reprovar. O caminho é aprovar um projeto de modificação ou de regularização antes de pedir o habite-se: levantamento do que foi construído, novo projeto conforme a legislação do município e, se a mudança atingiu estrutura ou instalações, os projetos e a ART correspondentes. Se a área construída passou do limite do lote, a regularização depende das regras de compensação ou de anistia que o município tiver em vigor.</p>
<p>Comprando um imóvel? Peça a matrícula atualizada e confira se a área averbada bate com a área construída. Diferença grande é sinal de obra sem habite-se ou sem averbação, e o custo da regularização entra na negociação.</p>
</section>
"""
        + fontes([
            (CF88, "Constituição Federal, art. 30, VIII: competência municipal sobre uso e ocupação do solo urbano"),
            (LEI_ART, "Lei 6.496/1977, art. 1º: Anotação de Responsabilidade Técnica"),
            (LEI_CAU, "Lei 12.378/2010: Registro de Responsabilidade Técnica no CAU"),
            (RFB_CNO, "Receita Federal: Cadastro Nacional de Obras (CNO)"),
            (RFB_NOVA, "Receita Federal: obra de construção civil, do cadastro à averbação"),
            (RFB_CND, "Receita Federal: certidão negativa de débitos de obra"),
            (LRP, "Lei 6.015/1973, arts. 167, II, item 4, e 169: averbação da edificação"),
            (CBMSC, "Corpo de Bombeiros Militar de Santa Catarina: habite-se e vistorias pelo e-SCI"),
        ], "Documentos, taxas e prazos do habite-se municipal estão no código de obras e no portal de cada prefeitura."),
        "tools": tools_box(
            "Confira o que falta na obra com a",
            [("/ferramentas/prontidao-tecnica-obra-privada/", "ferramenta de prontidão técnica de obra privada"), ("/ferramentas/relatorio-fotografico-vistoria/", "monte o registro da obra no relatório fotográfico de vistoria")],
        ),
        "decision": decision(
            "Feche a parte técnica do habite-se",
            "Envie o projeto aprovado, o alvará e fotos da obra. A CONFENGE confere o que foi construído contra o aprovado, elabora os projetos e documentos técnicos que faltam e organiza a entrega para a vistoria.",
            COMPLEMENTARES, "Conhecer os projetos complementares", "guia-habite-se-projetos-complementares",
            f'Quando a vistoria depende do Corpo de Bombeiros, o <a href="{INCENDIO}">projeto de prevenção e combate a incêndio</a> entra no mesmo pacote.',
            "o habite-se da sua obra",
        ),
        "aside": [("/conteudos/art-crea-o-que-e/", "ART do CREA: o que é e quando emitir"), ("/conteudos/alvara-de-construcao-como-tirar/", "Alvará de construção: como tirar")],
        "tool_backlinks": [("ferramentas/prontidao-tecnica-obra-privada/index.html", "Obra chegando ao fim? Veja <a href=\"/conteudos/habite-se-como-tirar/\">o que a obra precisa ter para tirar o habite-se e averbar a construção</a>.")],
    },
    # ------------------------------------------------------------------ alvará
    {
        "slug": "alvara-de-construcao-como-tirar",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projetos",
        "theme": "Aprovação e regularização",
        "stage": "antes",
        "reason": "Grupo alvará da pesquisa Antares de 07/12/2026 (alvará de construção, como tirar, reforma precisa de alvará); entrega a sequência da consulta de viabilidade ao alvará emitido e leva aos projetos para aprovação.",
        "title": "Alvará de construção: como tirar e o que o projeto precisa",
        "search_title": "Alvará de construção: como tirar e o que o projeto precisa",
        "h1": "Alvará de construção: como tirar, o que a prefeitura analisa e o que o projeto precisa trazer",
        "description": "Como tirar o alvará de construção: a consulta de viabilidade, os parâmetros que a prefeitura confere no projeto, a ART ou o RRT, quando a reforma também precisa de alvará e o que fazer depois da aprovação.",
        "image": "/assets/tool-showcase/organizar-pranchas-pdf.jpg",
        "image_alt": "Ilustração da ferramenta de organizar pranchas em PDF da CONFENGE",
        "search": "alvará de construção como tirar alvará de obra documentos necessários quanto custa alvará reforma precisa de alvará licença para construir aprovação de projeto na prefeitura consulta de viabilidade taxa de ocupação coeficiente de aproveitamento recuo plano diretor código de obras",
        "toc": [("o-que-e", "O que é"), ("viabilidade", "Consulta de viabilidade"), ("parametros", "O que a prefeitura analisa"), ("pedido", "O pedido"), ("reforma", "Reforma precisa?"), ("depois", "Depois do alvará"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é o alvará de construção</h2>
<p>O alvará de construção é a licença da prefeitura para começar a obra. Ele confirma que o projeto respeita a lei de uso e ocupação do solo e o código de obras do município. O nome varia: alvará de construção, licença para construir, alvará de aprovação e de execução. Em algumas cidades a aprovação do projeto e a licença de execução são dois atos separados.</p>
<p>A regra é municipal. A Constituição dá ao município o controle do uso e da ocupação do solo urbano (art. 30, VIII), e o Estatuto da Cidade torna o plano diretor obrigatório nas cidades com mais de 20 mil habitantes (Lei 10.257/2001, art. 41, I). Documentos, taxas e prazos de análise, portanto, são os da sua prefeitura. A sequência abaixo é a que se repete em quase todas.</p>
</section>
<section id="viabilidade">
<h2>Comece pela consulta de viabilidade</h2>
<p>Antes de desenhar, peça à prefeitura a consulta de viabilidade, também chamada de consulta prévia ou certidão de uso do solo, conforme a cidade. Com o endereço ou a inscrição imobiliária, ela informa o zoneamento do lote e os números que o projeto precisa respeitar. Projeto feito sem essa consulta corre o risco de voltar inteiro na análise.</p>
</section>
<section id="parametros">
<h2>O que a prefeitura analisa no projeto</h2>
<div class="table-scroll"><table>
<caption>Parâmetros urbanísticos conferidos na aprovação; os valores de cada zona estão na lei de uso e ocupação do solo do município</caption>
<thead><tr><th scope="col">Parâmetro</th><th scope="col">O que limita</th></tr></thead>
<tbody>
<tr><th scope="row">Taxa de ocupação</th><td>A área da projeção da edificação sobre o lote, em percentual da área do terreno</td></tr>
<tr><th scope="row">Coeficiente de aproveitamento</th><td>A área construída total, como múltiplo da área do terreno</td></tr>
<tr><th scope="row">Recuos e afastamentos</th><td>A distância da edificação até a frente, as laterais e o fundo do lote</td></tr>
<tr><th scope="row">Gabarito ou altura máxima</th><td>O número de pavimentos ou a altura da edificação</td></tr>
<tr><th scope="row">Taxa de permeabilidade</th><td>A parte do lote que precisa ficar sem pavimentação, para infiltração da chuva</td></tr>
<tr><th scope="row">Uso permitido</th><td>Se a zona admite residência, comércio, serviço ou indústria</td></tr>
</tbody>
</table></div>
<p>O código de obras acrescenta as exigências da edificação: dimensões mínimas de cômodos, ventilação e iluminação, escadas, acessibilidade, vagas e calçada. Em geral, a análise da prefeitura se concentra no projeto arquitetônico e nesses parâmetros. Os projetos estrutural, elétrico e hidrossanitário entram pela responsabilidade técnica e são exigidos para construir, mesmo quando a prefeitura não os analisa.</p>
</section>
<section id="pedido">
<h2>O pedido de alvará</h2>
<ol>
<li><strong>Projeto arquitetônico legal:</strong> plantas, cortes, fachada, implantação e quadro de áreas, no formato e na escala que a prefeitura pede. Muitas cidades recebem só pelo portal, com pranchas em PDF assinadas digitalmente.</li>
<li><strong>Responsabilidade técnica:</strong> ART no CREA para engenheiros (Lei 6.496/1977) ou RRT no CAU para arquitetos (Lei 12.378/2010), de projeto e de execução.</li>
<li><strong>Documentos do terreno:</strong> matrícula atualizada e, se o requerente não for o proprietário, a autorização ou o contrato que dá o direito de construir.</li>
<li><strong>Aprovações de outros órgãos, quando aplicáveis:</strong> Corpo de Bombeiros, meio ambiente, patrimônio histórico ou concessionárias, conforme o porte, o uso e a localização.</li>
<li><strong>Análise e exigências:</strong> a prefeitura devolve as correções em comunicados. Responder todas de uma vez, com as pranchas revisadas, encurta o processo.</li>
</ol>
</section>
<section id="reforma">
<h2>Reforma precisa de alvará?</h2>
<p>Depende do que muda. Reforma que aumenta a área, altera a estrutura, a fachada ou o uso, ou mexe em recuos, costuma exigir alvará ou licença de reforma. Pintura, troca de piso e revestimento e reparos sem mudança de área em geral são dispensados ou dependem só de comunicação. A linha entre um caso e outro está no código de obras do município. Em apartamento, a reforma também segue as regras do condomínio e a NBR 16280, que pede plano de reforma com responsável técnico.</p>
</section>
<section id="depois">
<h2>Depois do alvará</h2>
<ul>
<li><strong>Placa da obra:</strong> a Lei 5.194/1966, art. 16, exige placa visível com o nome dos autores do projeto e dos responsáveis pela execução.</li>
<li><strong>Cadastro na Receita Federal:</strong> a obra deve ser inscrita no Cadastro Nacional de Obras em até 30 dias do início.</li>
<li><strong>Validade:</strong> o alvará tem prazo para a obra começar e para terminar, fixado pelo município. Obra parada pode exigir renovação.</li>
<li><strong>Mudanças durante a obra:</strong> alteração relevante pede projeto de modificação aprovado antes de executar; caso contrário, a vistoria do habite-se reprova.</li>
</ul>
<p>O fim do caminho é o <a href="/conteudos/habite-se-como-tirar/">habite-se e a averbação da construção na matrícula</a>.</p>
</section>
"""
        + fontes([
            (CF88, "Constituição Federal, art. 30, VIII: competência municipal sobre uso e ocupação do solo urbano"),
            (ESTATUTO, "Lei 10.257/2001, Estatuto da Cidade, art. 41: obrigatoriedade do plano diretor"),
            (LEI_ART, "Lei 6.496/1977, art. 1º: Anotação de Responsabilidade Técnica"),
            (LEI_CAU, "Lei 12.378/2010: Registro de Responsabilidade Técnica no CAU"),
            (LEI_5194, "Lei 5.194/1966, art. 16: placa da obra"),
            (RFB_CNO, "Receita Federal: Cadastro Nacional de Obras (CNO)"),
            (ABNT, "ABNT NBR 16280, Reforma em edificações: sistema de gestão de reformas, edição vigente (catálogo ABNT)"),
        ], "Documentos, taxas, prazos de análise e validade do alvará estão no código de obras e no portal de cada prefeitura."),
        "tools": tools_box(
            "Monte o jogo de pranchas para o protocolo no",
            [("/ferramentas/organizar-pranchas-pdf/", "organizador de pranchas em PDF"), ("/ferramentas/medir-planta-pdf/", "confira áreas e recuos no medidor de planta em PDF")],
        ),
        "decision": decision(
            "Saia da prefeitura com o projeto aprovado",
            "Envie a consulta de viabilidade, a matrícula e o programa da obra. A CONFENGE elabora o projeto para aprovação dentro dos parâmetros do lote, coordena as disciplinas e responde às exigências da análise até a emissão do alvará.",
            PROJETOS, "Conhecer os projetos de engenharia", "guia-alvara-projetos",
            f'Se o projeto já foi protocolado e voltou com exigências, a <a href="{REVISAO}">revisão técnica de projetos</a> organiza as correções.',
            "o alvará da sua obra",
        ),
        "aside": [("/conteudos/habite-se-como-tirar/", "Habite-se: o que é e como tirar"), ("/conteudos/como-contratar-projetos-complementares/", "Como contratar projetos complementares")],
        "tool_backlinks": [("ferramentas/organizar-pranchas-pdf/index.html", "Vai protocolar o projeto na prefeitura? Veja <a href=\"/conteudos/alvara-de-construcao-como-tirar/\">como tirar o alvará de construção e o que o projeto precisa trazer</a>.")],
    },
    # ------------------------------------------------------------------ aterramento
    {
        "slug": "aterramento-eletrico-tn-tt",
        "published": PUBLICADO,
        "published_label": PUBLICADO_ROTULO,
        "bridge": "projeto-eletrico",
        "theme": "Instalações elétricas",
        "stage": "antes",
        "reason": "Grupo aterramento da pesquisa Antares de 07/12/2026 (24 sugestões sem página: TN-S, TN-C-S, TT, haste, fio terra, neutro e terra); entrega os esquemas e o dimensionamento do condutor de proteção pela NBR 5410 e leva ao projeto elétrico.",
        "title": "Esquema de aterramento TN-S, TN-C-S e TT: diferenças",
        "h1": "Esquema de aterramento: diferenças entre TN-S, TN-C-S e TT, fio terra e haste",
        "description": "Compare os esquemas de aterramento TN-S, TN-C-S e TT da NBR 5410, veja qual a casa costuma usar, a bitola do fio terra e por que o DR é indispensável no TT.",
        "modified": "2026-12-21",
        "modified_label": "21 de dezembro de 2026",
        "image": "/assets/tool-showcase/diagrama-unifilar.jpg",
        "image_alt": "Ilustração da ferramenta de diagrama unifilar da CONFENGE",
        "search": "aterramento elétrico residencial esquema tn-s tn-c tn-c-s tt it nbr 5410 como fazer aterramento haste de aterramento quantas hastes fio terra bitola neutro e terra juntos pode ligar terra no neutro resistência de aterramento dr não funciona sem terra tomada três pinos",
        "toc": [("diferenca", "A diferença"), ("letras", "O que as letras dizem"), ("esquemas", "Os esquemas"), ("casa", "Qual a casa usa"), ("condutor", "Seção do fio terra"), ("eletrodo", "Eletrodo e equipotencialização"), ("tt", "TT e o DR"), ("erros", "Erros comuns"), ("fontes", "Fontes")],
        "body": f"""
<section id="diferenca">
<h2>A diferença em três linhas</h2>
<ul>
<li><strong>TN-S:</strong> neutro e terra saem do mesmo ponto aterrado e seguem em fios separados por toda a instalação.</li>
<li><strong>TN-C-S:</strong> neutro e terra chegam juntos em um condutor só, o PEN, e se separam na entrada. Dali em diante, funciona como TN-S.</li>
<li><strong>TT:</strong> o terra da casa tem eletrodo próprio, sem ligação com o neutro da concessionária. O DR faz o desligamento.</li>
</ul>
</section>
<section id="letras">
<h2>O que as letras dizem</h2>
<p>A NBR 5410 classifica a instalação pelo esquema de aterramento, escrito com duas ou três letras:</p>
<ul>
<li><strong>Primeira letra, a alimentação:</strong> T quando um ponto da fonte, normalmente o neutro do transformador, é ligado diretamente à terra; I quando a fonte é isolada da terra ou aterrada por uma impedância.</li>
<li><strong>Segunda letra, as massas:</strong> T quando as partes metálicas dos equipamentos vão a um eletrodo de terra próprio, independente do aterramento da fonte; N quando vão ao ponto aterrado da fonte por um condutor.</li>
<li><strong>Letras seguintes, no esquema TN:</strong> S quando neutro e proteção seguem em condutores separados; C quando as duas funções estão combinadas em um só condutor, o PEN.</li>
</ul>
</section>
<section id="esquemas">
<h2>Os cinco esquemas</h2>
<div class="table-scroll"><table>
<caption>Esquemas de aterramento da NBR 5410 e como a falta para a massa é desligada</caption>
<thead><tr><th scope="col">Esquema</th><th scope="col">Como é ligado</th><th scope="col">Quem desliga a falta</th></tr></thead>
<tbody>
<tr><th scope="row">TN-S</th><td>Neutro e condutor de proteção (PE) separados em toda a instalação</td><td>Disjuntor ou fusível, com DR nos circuitos exigidos</td></tr>
<tr><th scope="row">TN-C</th><td>Neutro e proteção no mesmo condutor PEN</td><td>Disjuntor ou fusível; o DR não funciona com o PEN passando por ele</td></tr>
<tr><th scope="row">TN-C-S</th><td>PEN até um ponto, normalmente a entrada; dali em diante, N e PE separados</td><td>Disjuntor ou fusível, com DR nos trechos TN-S</td></tr>
<tr><th scope="row">TT</th><td>Neutro aterrado na fonte; massas em eletrodo próprio do consumidor</td><td>DR, porque a corrente de falta passa pela terra e é pequena</td></tr>
<tr><th scope="row">IT</th><td>Fonte isolada ou aterrada por impedância; massas aterradas</td><td>A primeira falta é sinalizada; a segunda é desligada. Usado em hospitais e processos que não podem parar</td></tr>
</tbody>
</table></div>
<p>A NBR 5410 só admite o PEN em seção de pelo menos 10 mm² de cobre. Por isso o TN-C não serve para os circuitos terminais de uma casa, feitos em 1,5 a 6 mm².</p>
</section>
<section id="casa">
<h2>Qual esquema a casa usa</h2>
<p>A concessionária entrega a energia com o neutro aterrado na rede. A partir do padrão de entrada, a instalação costuma seguir um de dois caminhos, conforme a norma de fornecimento da concessionária e o projeto:</p>
<ul>
<li><strong>TN-C-S:</strong> o neutro é aterrado no padrão de entrada e, dali para dentro, neutro e terra seguem separados até cada tomada. É o arranjo mais comum em residências.</li>
<li><strong>TT:</strong> o neutro da concessionária não é ligado às massas da casa; o fio terra vai a um eletrodo próprio. Nesse caso o DR é obrigatório para a proteção contra choque funcionar.</li>
</ul>
<p>A regra que vale nos dois: depois que neutro e terra se separam, eles não se juntam de novo em nenhum ponto da instalação, nem no quadro, nem na tomada.</p>
</section>
<section id="condutor">
<h2>Seção do fio terra</h2>
<div class="table-scroll"><table>
<caption>Seção mínima do condutor de proteção (PE) do mesmo metal dos condutores de fase (NBR 5410, tabela 58)</caption>
<thead><tr><th scope="col">Seção da fase, S (mm²)</th><th scope="col">Seção mínima do PE (mm²)</th></tr></thead>
<tbody>
<tr><th scope="row">S ≤ 16</th><td>S</td></tr>
<tr><th scope="row">16 &lt; S ≤ 35</th><td>16</td></tr>
<tr><th scope="row">S &gt; 35</th><td>S/2</td></tr>
</tbody>
</table></div>
<p>Na casa, isso quer dizer fio terra da mesma bitola da fase: 2,5 mm² nas tomadas, 6 mm² no circuito do chuveiro de 6 mm². Quando o condutor de proteção não segue no mesmo cabo ou eletroduto das fases, a norma pede no mínimo 2,5 mm² de cobre com proteção mecânica e 4 mm² sem ela. A tabela é o mínimo; em circuitos longos ou de corrente de curto alta, o projeto confere o PE também pela corrente de falta.</p>
</section>
<section id="eletrodo">
<h2>Eletrodo de aterramento e equipotencialização</h2>
<p>A NBR 5410 pede que toda edificação tenha um eletrodo de aterramento e indica, como solução preferencial, as armaduras de aço embutidas no concreto das fundações. Na obra nova, isso custa pouco: basta garantir a continuidade elétrica das armaduras e deixar a ligação até o quadro. Onde não há fundação utilizável, entram hastes, cabos ou fitas enterrados, conforme o projeto.</p>
<p>O eletrodo se liga ao barramento de equipotencialização principal, junto da entrada de energia. Nele se reúnem o condutor de proteção da instalação, as tubulações metálicas que entram na edificação, a armadura da estrutura e o aterramento do SPDA, quando houver. Isso coloca no mesmo potencial tudo o que uma pessoa pode tocar ao mesmo tempo.</p>
</section>
<section id="tt">
<h2>No TT, a resistência de aterramento se combina com o DR</h2>
<p>No esquema TT, para a proteção por desligamento automático, RA × Idn não deve ultrapassar a tensão de contato limite. Nos exemplos abaixo, essa tensão é de 50 V. RA é a soma das resistências do eletrodo de aterramento e dos condutores de proteção. Idn é a corrente diferencial-residual nominal do dispositivo DR, indicada no equipamento.</p>
<ul>
<li>Com DR de 30 mA: 50 ÷ 0,030. Em ohms inteiros, RA ≤ 1.666.</li>
<li>Com DR geral de 300 mA: 50 ÷ 0,300. Em ohms inteiros, RA ≤ 166.</li>
</ul>
<p>Esses limites foram arredondados para baixo e não são valores-alvo de projeto. No TT, o aterramento dá caminho à corrente de falta e o DR detecta o desequilíbrio de corrente e desliga o circuito. Um não substitui o outro. A NBR 5410 não fixa um limite geral de 10 ohms para esse desligamento. O projeto deve buscar resistência de aterramento baixa e estável, inclusive quando o solo seca.</p>
</section>
<section id="erros">
<h2>Erros comuns</h2>
<ul>
<li><strong>Ligar o terra no neutro dentro da tomada:</strong> coloca a carcaça do aparelho em tensão se o neutro se romper, e faz o DR desarmar.</li>
<li><strong>Tomada de três pinos sem fio terra:</strong> o terceiro pino não protege nada se não estiver ligado ao condutor de proteção.</li>
<li><strong>Haste isolada no quintal sem ligação ao quadro:</strong> eletrodo que não chega ao barramento de equipotencialização não aterra a instalação.</li>
<li><strong>Trocar o DR que desarma por um disjuntor comum:</strong> o desarme indica fuga de corrente; o defeito continua, agora sem proteção. Veja <a href="/conteudos/como-dimensionar-disjuntor/">como dimensionar disjuntor e quando o DR é obrigatório</a>.</li>
</ul>
</section>
"""
        + fontes([
            (PRYSMIAN, "Guia de dimensionamento de cabos para baixa tensão, Prysmian, com a seção mínima do condutor de proteção da NBR 5410:2004"),
            (ABNT, "ABNT NBR 5410, Instalações elétricas de baixa tensão, edição vigente: esquemas de aterramento, proteção contra choques (5.1.2.2.4), aterramento e equipotencialização (6.4) e tabela 58 (catálogo ABNT)"),
        ]),
        "tools": tools_box(
            "Desenhe o quadro com o barramento de terra no",
            [("/ferramentas/diagrama-unifilar/", "editor de diagrama unifilar"), ("/ferramentas/planilhas/eletrica-queda-tensao-monofasica/", "confira os circuitos longos na planilha de queda de tensão")],
        ),
        "decision": decision(
            "Defina o aterramento no projeto elétrico",
            "Envie a planta e a norma de fornecimento da concessionária, se tiver. O projeto elétrico define o esquema de aterramento, o eletrodo, a equipotencialização, os condutores de proteção e os DR, com diagrama unifilar e memória de cálculo.",
            ELETRICO, "Ver o projeto elétrico", "guia-aterramento-projeto-eletrico",
            f'Quando a edificação precisa de proteção contra descargas atmosféricas, o <a href="{SPDA}">projeto de SPDA</a> usa o mesmo eletrodo e o mesmo barramento.',
            "o aterramento do seu imóvel",
        ),
        "aside": [("/conteudos/como-dimensionar-disjuntor/", "Como dimensionar disjuntor"), ("/conteudos/planilha-demanda-eletrica-residencial/", "Planilha de demanda elétrica residencial")],
        "tool_backlinks": [("ferramentas/energia-solar-fotovoltaica/index.html", "Vai ligar o sistema solar ao quadro? Veja <a href=\"/conteudos/aterramento-eletrico-tn-tt/\">como funciona o aterramento TN e TT pela NBR 5410</a>.")],
    },
]
