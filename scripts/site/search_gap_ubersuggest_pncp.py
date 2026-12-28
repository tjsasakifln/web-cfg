"""Guia de 28/12/2026: PNCP e Lei 14.133 numa página só, para quem vende obra e engenharia ao setor público.

O recorte de contratos foi lido na API pública de consulta do PNCP em 28/12/2026.
"""

from __future__ import annotations

from guide_technical_figures import INK, LIME, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

DIAG = "/diagnostico-pre-licitacao/#captura-pilar"
LEI = "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm"
SLUG = "pncp-lei-14133"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "diagnostico-pre-licitacao",
    "journey": "contrato",
    "theme": "Licitações e contratos públicos",
    "stage": "antes",
    "reason": "PNCP tem 165 mil buscas mensais no Ubersuggest Brasil, e quem procura o portal é o mesmo público da Lei 14.133. Reúne consulta, prazos e valores vigentes e acrescenta o que falta nas páginas já posicionadas: a leitura de contratos fechados, com um recorte real e reproduzível, que leva ao diagnóstico pré-licitação e à inteligência de mercado.",
    "title": "PNCP e Lei 14.133: como consultar e ler contratos",
    "h1": "PNCP e Lei 14.133: como consultar licitações e o que os contratos fechados mostram",
    "description": "Como consultar editais e contratos no PNCP, prazos e valores da Lei 14.133 em 2026 e o que 61 registros reais de “Obras” mostram sobre valor e desconto.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Gráfico de 61 contratos da categoria Obras no PNCP: 57 são obra e somam 50% do valor; 4 são serviço técnico e somam os outros 50%",
    "search": "pncp consulta portal nacional de contratações públicas como consultar licitações no pncp lei 14133 nova lei de licitações resumo valores atualizados 2026 2027 dispensa contratos públicos editais prazos quem ganhou licitação obras engenharia",
    "toc": [("o-que-e", "O que é o PNCP"), ("consultar", "Como consultar"), ("prazos", "Quem publica e quando"), ("lei", "Lei 14.133 em resumo"), ("leitura", "61 registros lidos"), ("perguntas", "Quatro perguntas de negócio"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "tools": tools_box(
        "Pesquise contratos por objeto, UF e período e veja quem compra, quem fornece e quais vigências terminam no",
        [("/ferramentas/radar-mercado-publico/", "Radar de Mercado Público")],
        ", com link para a fonte oficial em cada registro",
    ),
    "body": f"""
<section id="o-que-e">
<h2>O que é o PNCP e o que a Lei 14.133 tem a ver com ele</h2>
<p><strong>O PNCP, Portal Nacional de Contratações Públicas, é o site oficial em que órgãos da União, dos estados e dos municípios divulgam editais, contratos, atas e planos de compra.</strong> A Lei 14.133/2021, a nova lei de licitações, rege as compras e contratos desses órgãos e criou o portal no art. 174. A consulta é gratuita, sem cadastro, em pncp.gov.br. A proposta costuma ser enviada em outro sistema, indicado no edital.</p>
<p>A lei diz o que precisa ser publicado; o portal guarda o que foi. O edital aberto é a parte que todos olham. Os contratos já assinados, na aba ao lado, mostram quem compra, por quanto e até quando.</p>
</section>
<section id="consultar">
<h2>Como consultar licitações no PNCP, passo a passo</h2>
<ol>
<li><strong>Abra <a href="https://pncp.gov.br/app/editais">pncp.gov.br/app/editais</a>.</strong> O status já vem em “A Receber/Recebendo Proposta”. Para estudar disputas passadas, mude para “Encerradas”.</li>
<li><strong>Pesquise um termo por vez.</strong> A palavra-chave alcança o objeto, os itens, o órgão e o fornecedor. “Pavimentação”, “recapeamento” e “calçamento” trazem listas diferentes.</li>
<li><strong>Filtre por UF, município, modalidade e critério de julgamento.</strong> Para obra, comece pela concorrência eletrônica.</li>
<li><strong>Abra o registro e baixe tudo da aba Arquivos.</strong> Confira também Itens e Histórico.</li>
<li><strong>Localize onde a proposta é enviada.</strong> O campo Fonte ajuda; quem decide é o edital.</li>
<li><strong>Exporte o resultado</strong> em .csv ou .xlsx.</li>
</ol>
<h3>E para consultar contratos públicos já assinados?</h3>
<p>Mude para a aba <a href="https://pncp.gov.br/app/contratos">Contratos</a> e abra a “Busca avançada”. Ali se filtra por <strong>valor global mínimo e máximo, data final de vigência e data de assinatura</strong>.</p>
<p>Cuidado com o total exibido. Em 28 de dezembro de 2026, sem filtro, a tela mostrava 9.990 contratos vigentes, enquanto a API do PNCP registrava 96.804 publicações só entre 1º e 15 de dezembro. Se a sua busca chegar perto de 9.990, divida por UF, período ou faixa de valor: a lista pode estar cortada.</p>
</section>
<section id="prazos">
<h2>Quem publica o quê, em que prazo, e o que isso muda para você</h2>
<p>Quem publica é o órgão comprador. O fornecedor só consulta.</p>
{tabela("Publicações que afetam quem disputa obra ou serviço de engenharia", ["O que sai", "Prazo na Lei 14.133", "O que fazer com isso"], [
    ("Edital e anexos", "Inteiro teor no PNCP (art. 54)", "A contagem do prazo de proposta parte da divulgação"),
    ("Mudança que afeta a proposta", "Nova divulgação e prazo reaberto (art. 55, § 1º)", "Refaça o preço sobre a versão nova"),
    ("Documentos da fase preparatória", "Após a homologação, se não estavam no edital (art. 54, § 3º)", "Leia estudos e orçamento de quem já comprou"),
    ("Contrato vindo de licitação", "20 dias úteis da assinatura (art. 94, I)", "A ausência de hoje pode ser só o prazo correndo"),
    ("Contrato direto, sem licitação", "10 dias úteis da assinatura (art. 94, II)", "Veja quem compra por dispensa"),
    ("Preços unitários da obra contratada", "25 dias úteis da assinatura, no site oficial (art. 94, § 3º)", "Compare preço por serviço, e não só o total"),
    ("Quantidades e preços ao fim da obra", "45 dias úteis da conclusão (art. 94, § 3º)", "Veja o que mudou entre o contratado e o executado"),
])}
<p>A publicação no PNCP é condição de eficácia do contrato e dos aditivos; o contrato de urgência vale desde a assinatura, mas também precisa ser publicado no prazo. Municípios com até 20 mil habitantes têm até <strong>1º de abril de 2027</strong> para se adequar (art. 176); até lá, se a licitação não aparecer no portal, procure no diário oficial deles.</p>
</section>
<section id="lei">
<h2>Lei 14.133: resumo para quem vende obras e engenharia</h2>
{tabela("O que confere quem vai disputar, com valores de 2026", ["Tema", "Regra", "Base"], [
    ("Modalidade", "Obra e serviço especial de engenharia: em regra, concorrência. Pregão cabe em serviço comum de engenharia", "Arts. 28 e 29"),
    ("Prazo mínimo, obra comum", "<strong>10 dias úteis</strong>, por menor preço ou maior desconto", "Art. 55, II, a"),
    ("Prazo mínimo, obra especial", "<strong>25 dias úteis</strong>, nos mesmos critérios", "Art. 55, II, b"),
    ("Prazo mínimo, outros casos", "Técnica e preço e contratação semi-integrada: 35 dias úteis. Contratação integrada: 60", "Art. 55, II, c e d, e IV"),
    ("Pergunta ou impugnação", "Até 3 dias úteis antes da abertura", "Art. 164"),
    ("Preço baixo demais", "Obra abaixo de 75% do orçado: a lei trata como inexequível, e o TCU admite que a empresa prove o contrário. Abaixo de 85%: garantia adicional do vencedor", "Art. 59, §§ 2º, 4º e 5º"),
    ("Dispensa em engenharia", "Contratação abaixo de <strong>R$ 130.984,20</strong>", "Art. 75, I"),
    ("Dispensa em outros serviços e compras", "Contratação abaixo de <strong>R$ 65.492,11</strong>", "Art. 75, II"),
])}
<p>Faça a conta da obra comum: dos 10 dias úteis, os 3 finais já não aceitam pergunta. Restam cerca de <strong>7 dias úteis</strong> para ler o projeto, conferir os atestados, decidir e questionar.</p>
<p>Os limites de dispensa somam o que a mesma unidade gasta no ano com objetos da mesma natureza (art. 75, § 1º) e dobram para consórcios públicos e agências executivas (§ 2º). Os valores são do Decreto 12.807/2025 e mudam todo 1º de janeiro pelo IPCA-E. Até 28 de dezembro de 2026, não localizamos o ato com os de 2027. O decreto passou essa atualização ao Ministério da Gestão, portanto procure uma portaria, e não só um novo decreto. Para aditivo, pagamento e reequilíbrio, veja os <a href="/conteudos/lei-14133-prazos-limites-obras/">prazos e limites durante a obra</a>.</p>
{meio("Tem um edital na mesa e poucos dias úteis para decidir?", DIAG, "Peça o diagnóstico da licitação", SLUG)}
</section>
<section id="leitura">
<h2>O que 61 registros de “Obras” mostram quando são lidos juntos</h2>
<p>Em 28 de dezembro de 2026, lemos na API pública do PNCP os 39.473 registros de contratos publicados no país de 1º a 4 de dezembro. Separamos a categoria “Obras”, tipo “Contrato (termo inicial)”, de órgãos localizados no Rio Grande do Sul. São <strong>quatro dias de publicação em um só estado: 61 contratos de 38 órgãos</strong>, somando R$ 62.670.153,57.</p>
<p>O primeiro achado veio da leitura dos objetos. <strong>Quatro dos 61 não são obra</strong>: um é supervisão, outro contrata estudos e anteprojetos, e dois são serviços técnicos de arquitetura e engenharia. Sozinhos, somam R$ 31.207.513,52, metade do valor. Neste recorte, somar pelo filtro do portal dobraria o valor das obras.</p>
{figura(SLUG, "Barras com 61 contratos da categoria Obras: 57 são obra e 4 são serviço técnico; no valor, cada grupo fica com 50%", "Categoria “Obras”, órgãos do Rio Grande do Sul, contratos publicados no PNCP de 1º a 4 de dezembro de 2026. Classificação pela leitura do objeto; percentuais arredondados.")}
{tabela("Os 57 contratos de execução de obra, reforma e instalação do recorte", ["Leitura", "Resultado"], [
    ("Valor global somado", "R$ 31.462.640,05"),
    ("Média por contrato", "R$ 551.976,14"),
    ("Mediana (metade fica abaixo)", "<strong>R$ 228.780,00</strong>"),
    ("Contratos de até R$ 500 mil", "43, com 27% do valor"),
    ("Vigência termina em até 90 dias", "22 contratos"),
    ("Termina entre 91 e 180 dias", "14 contratos"),
    ("Publicados mais de 20 dias úteis após a assinatura", "18 contratos"),
])}
<ul>
<li><strong>A média esconde o contrato típico.</strong> Ela é mais que o dobro da mediana. Nesses quatro dias, três em cada quatro obras foram de até R$ 500 mil.</li>
<li><strong>A data de assinatura esconde contratos recentes no portal.</strong> Dezoito apareceram mais de 20 dias úteis depois de assinados. Para acompanhar novidades, olhe a data de publicação.</li>
</ul>
<h3>Quanto de desconto fecha uma concorrência?</h3>
<p>Voltamos à licitação de origem das obras. Em <strong>45 concorrências</strong> havia valor estimado e valor homologado para comparar; ficaram fora as dispensas, um registro de preços e os casos sem um dos valores.</p>
{tabela("Desconto do valor homologado sobre o estimado, 45 concorrências", ["Desconto", "Concorrências"], [
    ("Menos de 1%", "<strong>18</strong>"),
    ("De 1% a menos de 5%", "7"),
    ("De 5% a 15%", "10"),
    ("Acima de 15% até 25%", "3"),
    ("Mais de 25%", "<strong>7</strong>"),
])}
<p>A mediana foi de 3,0%, mas descreve mal o conjunto. Em 18 concorrências o preço quase não se moveu. Em 7, ficou abaixo dos 75% do art. 59 e ainda assim foi homologado, situação em que cabe demonstrar a <a href="/conteudos/comprovacao-exequibilidade-proposta-obra/">exequibilidade da proposta</a>. Um “desconto médio do mercado” erraria nos dois casos. Antes de fechar o preço, veja como o seu comprador costuma contratar.</p>
<h3>Até onde esses números vão</h3>
<p>Quatro dias em um estado são uma fotografia pequena: servem para mostrar o método, sem projeção para o ano, para o Rio Grande do Sul ou para o país. <strong>Valor global é o total contratado, e não o que foi pago</strong>, nem preço unitário ou margem. O fim da vigência também não anuncia nova licitação.</p>
<p>Para repetir a leitura, consulte <code>/v1/contratos</code> na <a href="https://pncp.gov.br/api/consulta/swagger-ui/index.html">documentação da API</a>, de 20261201 a 20261204, e filtre estado e categoria depois de baixar.</p>
</section>
<section id="perguntas">
<h2>Quatro perguntas que valem mais do que a busca de editais</h2>
<p>Quem só busca edital reage ao que já saiu. Quem lê contratos escolhe antes onde competir, a que preço e para quais compradores.</p>
<h3>1. Quem compra o que eu vendo?</h3>
<p>Conte contratos por órgão, além de somar valores. No recorte, um único município tinha 8 contratos de obra. O <a href="/inteligencia/orgaos/">mapeamento de organizações</a> da CONFENGE entrega os compradores dentro do seu produto e território, com o motivo de cada inclusão. Para comparar estados, há o <a href="/inteligencia/mercados/">estudo de mercado</a>.</p>
<h3>2. Com quem eu disputo?</h3>
<p>O contrato identifica o vencedor. Reunidos por CNPJ, os registros mostram em quais órgãos ele se repete. A <a href="/inteligencia/concorrencia/">análise de concorrentes</a> compara presença, continuidade e concentração, com a fonte de cada leitura.</p>
<h3>3. Por quanto fecha?</h3>
<p>Compare o estimado com o homologado em objetos parecidos e desça aos preços unitários do art. 94, § 3º. A <a href="/inteligencia/precos/">pesquisa de preços</a> separa o que é comparável por especificação, unidade, quantidade, local e data-base.</p>
<h3>4. Quais contratos vencem?</h3>
<p>Filtre a data final de vigência e leia o objeto: a necessidade de manutenção costuma continuar, a de uma obra concluída, não. O <a href="/inteligencia/acompanhamento/">acompanhamento de contratações</a> guarda uma linha de base e informa, a cada atualização, o que mudou e o que vale verificar.</p>
{tabela("Do registro à decisão", ["Se os registros mostram", "Decisão que cabe avaliar"], [
    ("Muitos contratos pequenos no mesmo órgão", "Montar rotina de proposta para aquele comprador"),
    ("Mesmo vencedor em contratos seguidos", "Estudar preço e exigências antes de gastar com a proposta"),
    ("Homologado muito perto do estimado", "Conferir número de participantes e exigências de habilitação"),
    ("Vigência no fim em serviço contínuo", "Ler o plano anual e perguntar ao órgão"),
])}
<p>Com o edital na mesa, entram atestados, planilha, prazo e riscos. Comece pela <a href="/conteudos/capacidade-tecnica-operacional-profissional-licitacao/">capacidade técnica exigida</a> e, se o preço estimado não foi divulgado, pelo <a href="/conteudos/orcamento-sigiloso-licitacao-obra/">orçamento sigiloso</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre o PNCP e a Lei 14.133</h2>
<h3>O PNCP substitui o Compras.gov.br?</h3>
<p>Não. O PNCP centraliza a divulgação. A disputa ocorre no Compras.gov.br ou em outra plataforma integrada, e é nela que a empresa se cadastra e envia a proposta.</p>
<h3>Como saber quem ganhou uma licitação?</h3>
<p>Abra a contratação com o status “Encerradas” e veja o valor homologado e o resultado de cada item. Depois confira a aba “Contratos/Empenhos”: resultado homologado ainda não é contrato assinado.</p>
<h3>A Lei 8.666 ainda vale?</h3>
<p>Foi revogada em 30 de dezembro de 2023 (art. 193). Novas licitações seguem a Lei 14.133, mas contratos assinados ou licitados pela regra antiga continuam nela até o fim (arts. 190 e 191). Empresas públicas e sociedades de economia mista têm regime próprio, o da Lei 13.303.</p>
</section>
""" + fontes([
        (LEI, "Lei nº 14.133/2021, arts. 28, 29, 54, 55, 59, 75, 94, 164, 174, 176, 182, 190, 191 e 193"),
        ("https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/decreto/d12807.htm", "Decreto nº 12.807/2025, valores vigentes em 2026"),
        ("https://licitacoesecontratos.tcu.gov.br/5-4-1-aceitabilidade-e-desclassificacao-2/", "TCU, Licitações e Contratos, item 5.4.1: presunção relativa do limite de 75%"),
        ("https://www.gov.br/pncp/pt-br/pncp/perguntas-e-respostas", "PNCP, Perguntas e Respostas"),
        ("https://pncp.gov.br/app/contratos", "PNCP, consulta de contratos"),
        ("https://pncp.gov.br/api/consulta/swagger-ui/index.html", "PNCP, API de consulta, contratos e contratações"),
    ], nota="Os números do recorte vêm dos registros publicados pelos órgãos na data da consulta."),
    "decision": decisao(
        "Decida se vale disputar antes de gastar com a proposta",
        "Envie o edital, o objeto e a data da sessão. A CONFENGE confronta habilitação, atestados, orçamento de referência, prazo e riscos com a capacidade da sua empresa e entrega um documento com o que está em jogo em reais e a recomendação de avançar, esclarecer, impugnar ou recusar. Sem edital ainda? Diga o que você vende e em que região, e a conversa segue pela inteligência de mercado.",
        DIAG, "Solicitar diagnóstico pré-licitação", SLUG,
        "Olá, CONFENGE. Li o guia do PNCP e da Lei 14.133. O que minha empresa vende: ___. Região: ___. Edital ou órgão de interesse: ___. Data da sessão, se houver: ___."),
    "aside": [("/conteudos/analise-edital-obra-publica-construtora/", "Análise de edital, passo a passo"), ("/conteudos/capacidade-tecnica-operacional-profissional-licitacao/", "Atestado e capacidade técnica"), ("/conteudos/orcamento-sigiloso-licitacao-obra/", "Orçamento sigiloso na licitação")],
}


def desenho() -> str:
    # 61 registros: 57 obras e 4 serviços técnicos; valor: 50,2% e 49,8%.
    b = t(600, 72, "61 contratos em “Obras” no PNCP", 56)
    b += t(600, 128, "RS, publicados de 1º a 4/12/2026", 42)
    x0, larg = 60, 1080
    for y, rotulo, fr, textos in ((205, "Quantidade", 57 / 61, ("57", "4")), (395, "Valor", 0.502, ("50%", "50%"))):
        b += t(x0, y - 16, rotulo, 46, anchor="start")
        w = larg * fr
        b += r(x0, y, w, 115, LIME) + r(x0 + w, y, larg - w, 115, INK)
        b += t(x0 + w / 2, y + 76, textos[0], 54) + t(x0 + w + (larg - w) / 2, y + 76, textos[1], 54, "#fff")
    for x, cor, s in ((60, LIME, "obra"), (330, INK, "serviço técnico")):
        b += r(x, 552, 40, 40, cor) + t(x + 54, 588, s, 44, anchor="start")
    return b
