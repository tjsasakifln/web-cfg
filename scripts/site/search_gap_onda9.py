"""Guias de avaliação imobiliária, com intenções distintas da contratação."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from build_sample_valuation_report import CHECKOUT, PAGES, brl, compute, report_html
from search_gap_common import cta, valuation_purchase_link

SERVICE = "/avaliacao-imoveis-urbanos/"
MODEL = "/conteudos/modelo-laudo-avaliacao-imovel/"
SALE = "/conteudos/como-avaliar-imovel-para-venda/"
SPU = "https://www.gov.br/gestao/pt-br/assuntos/patrimonio-da-uniao/avaliacao-de-imoveis-da-uniao"
ART = "https://www.confea.org.br/servicos-prestados/anotacao-de-responsabilidade-tecnica-art"
SAMPLE_PDF = "/assets/avaliacao-imobiliaria/laudo-de-avaliacao-exemplo-ficticio.pdf"
SAMPLE = compute()
SITE = Path(__file__).resolve().parents[2]


def versioned(markup: str) -> str:
    """The CDN keeps a file for hours, a missing one included. The address of the
    example PDF and photos changes with their bytes, so a new one shows at once."""
    return re.sub(
        r'"(/assets/avaliacao-imobiliaria/laudo-(?:de-avaliacao-exemplo-ficticio\.pdf|exemplo-foto-[a-z]+\.jpg))"',
        lambda m: f'"{m[1]}?v={hashlib.sha256((SITE / m[1][1:]).read_bytes()).hexdigest()[:8]}"',
        markup,
    )


STANDARD = json.loads(CHECKOUT.read_text(encoding="utf-8"))["options"][0]


def sample_purchase(place: str, lead: str = "") -> str:
    """Price and deadline come from the offer the server charges."""
    price = brl(STANDARD["amountCents"] / 100)
    return (f'<p>{lead}{cta(SERVICE + "#comprar", f"Comprar o laudo do seu imóvel por {price}", f"guia-modelo-laudo-exemplo-{place}")}, '
            f'com ART, em {STANDARD["label"]}.</p>')


def sample_with_links() -> str:
    """The purchase stays within reach after the summary and after the conclusion."""
    parts = report_html(SAMPLE)
    for heading, place in (("<h3>2. ", "resumo-compra"), ("<h3>14. ", "conclusao-compra")):
        assert parts.count(heading) == 1, heading
        parts = parts.replace(heading, sample_purchase(place) + heading)
    return parts
DATE = {"published": "2026-12-10", "published_label": "10 de dezembro de 2026"}


def decision(slug: str, source: str) -> str:
    return f"""
<h2>Quando você precisa de um valor fundamentado</h2>
<p>Se a sua decisão depende de um valor de mercado documentado, consulte as condições da avaliação de imóveis urbanos com laudo e ART.</p>
<p>{cta(SERVICE, 'Conhecer a avaliação de imóveis com laudo e ART', f'guia-{slug}-servico', primary=True)}</p>
<p>O laudo sai em 10 dias úteis ou em 24 horas, contadas dos documentos completos e da vistoria, quando ela for necessária. {valuation_purchase_link(f'guia-{slug}-agenda')}.</p>
"""


GUIDES = [
    {
        **DATE,
        "modified": "2026-12-31",
        "modified_label": "31 de dezembro de 2026",
        "slug": "modelo-laudo-avaliacao-imovel",
        "bridge": "avaliacao-imoveis-urbanos",
        "theme": "Avaliação imobiliária",
        "stage": "antes",
        "reason": "Ubersuggest Brasil: modelo de laudo de avaliação de imóvel (390 buscas mensais), modelo em Word (320) e laudo simples em PDF (210). A página explica e fornece um roteiro, sem competir com a contratação.",
        "title": "Modelo de laudo de avaliação de imóvel completo",
        "h1": "Modelo de laudo de avaliação de imóvel, com exemplo completo",
        "description": "Laudo de avaliação fictício completo: vistoria, fotos, planta, 24 dados de mercado, gráficos, cálculo, valor e anexos. Baixe em PDF, com roteiro em Word.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE, guia do laudo de avaliação de imóveis urbanos",
        "search": "modelo laudo avaliação imóvel urbano word pdf exemplo documentos vistoria método art laudo técnico inventário financiamento",
        "toc": [("laudo-completo", "Laudo completo"), ("modelo", "Roteiro para o seu caso"), ("conclusao", "Como ler a conclusão"), ("documentos", "Documentos"), ("art", "Como conferir a ART"), ("finalidade", "Inventário e financiamento")],
        "body": versioned(f"""
<section id="laudo-completo">
<h2>Laudo de avaliação completo, com dados fictícios</h2>
<p><strong>{SAMPLE["data"]["notice"]}.</strong> {SAMPLE["data"]["about"]} Sem assinatura, registro ou ART. Não use como laudo.</p>
<p>O exemplo avalia um apartamento de 82 m² para venda e segue as partes 1 e 2 da NBR 14653. Ele mostra a vistoria, os 24 dados de mercado, os testes do modelo e cada conta até o valor. O item 14 indica onde cada exigência da norma é atendida.</p>
<p>O PDF tem {PAGES} páginas. Além do que está aqui, traz as fichas dos 24 dados, a planilha do modelo, as matrizes e o glossário.</p>
<p><a href="{SAMPLE_PDF}" download>Baixar o laudo de exemplo em PDF</a>.</p>
{sample_purchase("compra")}
<p>Quem assina o seu laudo é o engenheiro civil <a href="/especialista/tiago-jun-sasaki/">Tiago Jun Sasaki</a>, CREA-SC 166954-1. Todo laudo identifica o imóvel, os documentos, o método, o cálculo, o valor e o responsável. O método, a quantidade de dados e os graus variam com o imóvel e o mercado.</p>
{sample_with_links()}
<p><a href="{SAMPLE_PDF}" download>Baixar as {PAGES} páginas em PDF</a>.</p>
{sample_purchase("fim-compra")}
</section>
<section id="modelo">
<h2>Modelo de laudo em Word e PDF para organizar o pedido</h2>
<p>Um laudo de avaliação de imóvel identifica o bem, explica como os dados foram analisados e apresenta um valor fundamentado para uma finalidade e uma data. A tabela abaixo é um roteiro para organizar o pedido ou conferir um laudo recebido. Preencher o roteiro não determina o valor do imóvel nem substitui o laudo assinado por profissional habilitado.</p>
<p><a href="/assets/avaliacao-imobiliaria/roteiro-para-laudo-avaliacao-imovel.docx" download>Baixar roteiro editável em Word (.docx)</a> ou <a href="/assets/avaliacao-imobiliaria/roteiro-para-laudo-avaliacao-imovel.pdf" download>baixar roteiro para impressão (.pdf)</a>. Se você recebeu um laudo assinado digitalmente, preserve o PDF original para conferir a assinatura.</p>
<p>Este roteiro é separado do laudo do apartamento. Ele parte de uma loja fictícia de 68 m² e deixa o valor em branco, para você preencher com os dados do seu imóvel.</p>
<div class="table-scroll"><table>
<caption>Campos que você pode conferir no laudo de avaliação</caption>
<thead><tr><th scope="col">Campo</th><th scope="col">O que observar</th></tr></thead>
<tbody>
<tr><th scope="row">Solicitante e destinatário</th><td>Quem encomendou o laudo e quem vai usá-lo. No exemplo, a pessoa proprietária precisa decidir o preço pedido na venda.</td></tr>
<tr><th scope="row">Finalidade e data de referência</th><td>Qual decisão o laudo vai apoiar e a que data o valor se refere. A data de referência pode ser diferente da data da vistoria e da assinatura.</td></tr>
<tr><th scope="row">Identificação e caracterização</th><td>Tipo de imóvel, endereço, município/UF, matrícula e áreas. Na loja fictícia, a área privativa foi informada e ainda precisa ser conferida.</td></tr>
<tr><th scope="row">Documentos e vistoria</th><td>Documentos efetivamente conferidos, data da vistoria e ocorrências. Se o acesso tiver sido impedido e for tecnicamente possível prosseguir, verifique o registro dessa condição e seu efeito na avaliação.</td></tr>
<tr><th scope="row">Dados de mercado</th><td>Fontes, datas e características das referências. Confira se o preço é de anúncio ou de negócio concluído e quais critérios guiaram a seleção.</td></tr>
<tr><th scope="row">Método e fundamentação</th><td>Justificativa da escolha, memória de cálculo e graus alcançados, quando aplicáveis. Esse campo depende do trabalho feito para o imóvel avaliado.</td></tr>
<tr><th scope="row">Valor e condições de uso</th><td>Valor concluído para aquele imóvel, naquela data e para aquela finalidade, com as limitações relevantes. Neste roteiro, o valor permanece em branco.</td></tr>
<tr><th scope="row">Responsabilidade e anexos</th><td>Nome, registro e assinatura do avaliador, ART quando se trata de serviço de engenharia e anexos citados, como fotos e memória de cálculo.</td></tr>
</tbody></table></div>
</section>
<section id="conclusao">
<h2>Como conferir se a conclusão responde à sua pergunta</h2>
<p>Leia o valor junto com o imóvel, a data e a finalidade. Na loja fictícia, a conclusão seria sobre o imóvel para venda. Não incluiria o estoque ou os equipamentos do ocupante. Se a pesquisa inclui lojas em ruas com condições comerciais diferentes, procure a explicação de como localização, acesso e características foram considerados. Se a pergunta for sobre aluguel, a finalidade é outra.</p>
<p>O valor de mercado não é garantia do preço final de venda e não vale automaticamente para outra data. Se o imóvel, os anexos ou o responsável não puderem ser identificados, peça o documento completo antes de usar o resultado.</p>
</section>
<section id="documentos">
<h2>Documentos que ajudam a preparar a avaliação</h2>
<ul>
<li><strong>Matrícula ou identificação registral.</strong> Ajuda a identificar o imóvel e, quando houver vaga, se ela tem matrícula própria.</li>
<li><strong>IPTU ou cadastro municipal, planta e habite-se, se disponíveis.</strong> Ajudam a conferir endereço, áreas e uso. Informe as divergências em vez de escolher uma área por conta própria.</li>
<li><strong>Acesso e reformas.</strong> Informe alterações que não constem nos documentos e como o avaliador poderá acessar o imóvel.</li>
<li><strong>Destinatário, finalidade e data de referência.</strong> Informe exigências específicas do cartório, do banco ou do juízo antes de fechar o trabalho. Documentos pessoais não são necessários para organizar o primeiro contato.</li>
</ul>
</section>
<section id="art">
<h2>Como conferir o laudo e a ART</h2>
<p>A ART identifica quem assumiu a responsabilidade pelo serviço de engenharia. Compare o profissional, a atividade e a identificação do serviço na ART com o que consta no laudo. Consulte o registro no Crea da jurisdição do serviço. A ART não substitui vistoria, método ou memória de cálculo e não certifica o valor encontrado. <a href="{ART}">Entenda a ART no Confea</a>.</p>
<p>Confira se os anexos mencionados acompanham o arquivo e se o documento distingue os dados verificados dos dados recebidos. Este guia ajuda na leitura e não reproduz todos os requisitos da ABNT NBR 14653. <a href="{SPU}">Referências da Secretaria do Patrimônio da União sobre avaliação de imóveis</a>.</p>
</section>
<section id="finalidade">
<h2>Inventário e financiamento pedem o mesmo laudo?</h2>
<p><strong>Inventário e partilha.</strong> Confirme com o advogado, o cartório ou o juízo qual documento é necessário, a data de referência e o destinatário. <a href="https://atos.cnj.jus.br/atos/detalhar/179">Regras de inventário extrajudicial do CNJ</a>.</p>
<p><strong>Financiamento e garantia.</strong> Pergunte ao banco se ele recebe laudo particular ou faz a própria avaliação. Na CAIXA, por exemplo, a avaliação do imóvel integra o processo de financiamento habitacional. <a href="https://www.caixa.gov.br/Downloads/habitacao-documentos-gerais/passos_indexadores_amortizacao.pdf">Etapas do financiamento da CAIXA</a>.</p>
<p>Se a dúvida é qual documento pedir, veja a diferença entre <a href="/conteudos/ptam-ou-laudo-de-avaliacao/">PTAM e laudo de avaliação</a>.</p>
</section>
"""),
        "tools": "",
        "decision": decision("modelo-laudo", MODEL),
        "aside": [(SALE, "Como avaliar um imóvel para venda"), (SERVICE, "Avaliação de imóveis urbanos com laudo e ART")],
        "tool_backlinks": [],
    },
    {
        **DATE,
        "slug": "como-avaliar-imovel-para-venda",
        "bridge": "avaliacao-imoveis-urbanos",
        "theme": "Avaliação imobiliária",
        "stage": "antes",
        "reason": "Ubersuggest Brasil: avaliação de imóveis para venda (480 buscas mensais), como fazer avaliação de imóveis (260) e métodos de avaliação de imóveis (110). Ajuda o leitor a decidir o preço pedido e quando encomendar um laudo.",
        "title": "Como avaliar um imóvel para venda",
        "h1": "Como avaliar um imóvel para venda",
        "description": "Saiba como comparar imóveis para estimar o preço de venda, o que muda entre casa, apartamento e terreno e quando contratar um laudo de avaliação.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE, guia para comparar imóveis e fundamentar um valor",
        "search": "avaliação de imóveis para venda como fazer calcular valor imóvel metro quadrado método comparativo dados mercado online casa apartamento terreno",
        "toc": [("comparaveis", "Selecione imóveis comparáveis"), ("exemplo", "Exemplo de preço por m²"), ("tipo", "O que muda por tipo"), ("metodos", "Métodos de avaliação"), ("decisao", "Estimativa ou laudo?")],
        "body": f"""
<section id="comparaveis">
<h2>Compare imóveis que disputam os mesmos compradores</h2>
<p>Para avaliar um imóvel para venda, reúna referências que um comprador realmente consideraria no lugar dele. Comece pelo mesmo bairro ou por ruas de mercado semelhante, dentro de um período próximo à data de referência. Defina se você está comparando preço pedido ou valor de negócio fechado antes de combinar as fontes.</p>
<ol>
<li>Identifique tipo, uso, área, estado de conservação, vagas e características que mudam a comparação.</li>
<li>Registre de cada referência a fonte, a data, a área usada e o preço. Separe anúncios de transações conhecidas e retire anúncios duplicados.</li>
<li>Use a mesma definição de área em todas as contas. A área total de um apartamento não é diretamente comparável à área privativa de outro.</li>
<li>Justifique o que você deixou de fora. Um imóvel muito mais antigo ou em rua de demanda diferente pode distorcer a leitura.</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo simples de preço por metro quadrado</h2>
<p>Dois anúncios fictícios de apartamentos indicam 576 mil reais para 80 m² privativos e 656 mil reais para 82 m² privativos. Dividir o preço pela área dá 7.200 e 8.000 reais por m². O número mais alto pode refletir a vaga, o estado do imóvel, o andar ou apenas a ambição do vendedor. Por isso, a média dessas duas ofertas não é o valor de mercado de um terceiro apartamento.</p>
<p>Use o cálculo para conferir a ordem de grandeza e enxergar diferenças, não para emitir uma conclusão técnica. Um simulador de avaliação online ou uma tabela de metro quadrado ajuda na pesquisa inicial, mas pode não conhecer as condições do imóvel, as áreas corretas ou a diferença entre anúncio e venda.</p>
</section>
<section id="tipo">
<h2>O que observar em apartamento, casa, terreno e imóvel comercial</h2>
<ul>
<li><strong>Apartamento.</strong> Compare área privativa, vagas, andar, conservação e características do condomínio. Uma vaga separada pode ter matrícula própria.</li>
<li><strong>Casa.</strong> Identifique separadamente área do terreno e área construída, estado de conservação e reformas que ainda não aparecem na documentação.</li>
<li><strong>Terreno urbano.</strong> Compare localização, dimensões, topografia, infraestrutura e possibilidades de uso. Consulte as regras urbanísticas do município antes de pressupor o que se pode construir.</li>
<li><strong>Loja, sala ou galpão.</strong> Observe acesso, visibilidade, instalações e uso do espaço. Valor do imóvel, estoque, equipamentos e receita do ocupante são coisas diferentes.</li>
</ul>
</section>
<section id="metodos">
<h2>Quais são os métodos de avaliação de imóveis?</h2>
<p>No método comparativo direto de dados de mercado, o avaliador usa referências comparáveis e trata as diferenças que afetam o valor. Quando o objeto e as informações pedem outra abordagem, por exemplo, o método evolutivo considera componentes como terreno e benfeitorias. Dependendo da finalidade, também podem ser adequados o método da renda ou o involutivo. A escolha exige justificativa e segue a parte aplicável da ABNT NBR 14653. <a href="{SPU}">Manual e referências da Secretaria do Patrimônio da União</a>.</p>
<p>Na engenharia de avaliações, inferência estatística é uma forma de analisar os dados, não um atalho para dispensar amostras adequadas. Quem já trabalha com amostras pode conhecer o <a href="/avaliacao-imoveis-urbanos/inferencia/">Modela Pro</a>.</p>
</section>
<section id="decisao">
<h2>Quando a estimativa basta e quando pedir um laudo?</h2>
<p>Para fazer uma primeira triagem de anúncios ou preparar uma negociação, a comparação acima ajuda a formular perguntas e testar um preço pedido. Se a decisão precisa de uma conclusão independente, verificável e com responsabilidade técnica, peça um laudo. Isso é especialmente útil quando as partes discordam, os comparáveis são escassos ou o número vai embasar uma partilha.</p>
<p>O laudo de avaliação não define sozinho o preço final de venda. Ele explica a referência de mercado para aquela finalidade e naquela data. Para conhecer o conteúdo do documento, veja o <a href="{MODEL}">modelo de laudo e checklist de documentos</a>. Se alguém pediu um parecer em vez de um laudo, compare <a href="/conteudos/ptam-ou-laudo-de-avaliacao/">PTAM e laudo de avaliação</a> e confirme qual documento o destinatário aceita.</p>
</section>
""",
        "tools": "",
        "decision": decision("avaliacao-venda", SALE),
        "aside": [(MODEL, "Modelo de laudo e checklist de documentos"), (SERVICE, "Avaliação de imóveis urbanos com laudo e ART")],
        "tool_backlinks": [],
    },
]
