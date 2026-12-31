"""Publica os guias das consultas que o Search Console já mostrava sem página própria.

Origem: docs/campaigns/2026-12-05-trafego-organico-ctr.md (mapa consulta → página,
GSC 05/09–03/12/2026). Cada guia reaproveita cabeçalho, navegação e rodapé do
guia publicado `caminho-critico-cronograma-exemplo` e muda só head, hero e corpo.

Uso: python3 scripts/site/publish_search_gap_guides.py [--check]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "conteudos" / "caminho-critico-cronograma-exemplo" / "index.html"
SITE = "https://confenge.com.br"
PUBLISHED = "2026-12-05"
PUBLISHED_LABEL = "5 de dezembro de 2026"


def published(g: dict) -> tuple[str, str]:
    """Data de publicação do guia: a da onda, quando declarada, ou a original de 05/12."""
    return g.get("published", PUBLISHED), g.get("published_label", PUBLISHED_LABEL)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from related_guide_links import merge as related_links  # noqa: E402
from search_gap_common import WHATSAPP, cta  # noqa: E402
from guide_invites import apply as guide_invites  # noqa: E402
from service_links import apply as service_links  # noqa: E402


GUIDES = [
    {
        "slug": "ifc-para-dwg",
        "bridge": "compatibilizacao-projetos-engenharia",
        "theme": "BIM e CAD",
        "stage": "durante",
        "title": "IFC para DWG: planta e corte a partir do modelo",
        "h1": "Como passar um modelo IFC para DWG",
        "description": "Só recebeu o IFC e precisa de uma planta em DWG? Gere a planta ou o corte em escala no navegador, converta para DXF e salve em DWG.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de IFC para DWG",
        "search": "ifc para dwg ifc to dwg converter ifc em dwg planta corte modelo revit bim cad dxf svg",
        "toc": [("caminhos", "Escolher o caminho"), ("navegador", "Gerar a planta"), ("dwg", "Salvar em DWG"), ("conferir", "Conferir a escala")],
        "body": f"""
<section id="caminhos">
<h2>Quem tem o arquivo nativo exporta o DWG direto</h2>
<p>O IFC é o modelo de troca entre programas BIM. O DWG é o desenho de linhas que a obra, o fornecedor ou a prefeitura costumam pedir. Quando o autor do projeto ainda tem o arquivo nativo do Revit, do ArchiCAD ou de outro programa BIM, a forma mais fiel é pedir a exportação das vistas para DWG. No Revit, isso fica em <strong>Arquivo &gt; Exportar &gt; Formatos CAD &gt; DWG</strong>. Cada vista sai com as convenções de representação, as cotas e os textos definidos no projeto.</p>
<p>Este guia é para o caso mais comum na obra: você recebeu só o IFC e precisa de uma planta ou de um corte em DWG para conferir medidas, posicionar uma instalação ou montar um croqui.</p>
</section>
<section id="navegador">
<h2>Gere a planta ou o corte do IFC no navegador</h2>
<p>Abra a ferramenta {cta('/ferramentas/plantas-cortes-ifc/', 'Plantas e cortes de modelos IFC', 'guia-ifc-dwg-plantas-cortes-contexto')} e escolha o seu IFC, de até 25 MiB. O modelo é processado no seu aparelho. Escolha o plano:</p>
<ul>
<li><strong>Planta horizontal</strong>: informe a cota Z do corte. Em uma edificação com pé-direito de 2,80 m, Z = 1,50 m corta paredes, pilares e esquadrias do pavimento.</li>
<li><strong>Corte vertical</strong>: escolha X ou Y constante e informe a coordenada do plano.</li>
</ul>
<p>Informe a escala de exportação, por exemplo 1:50, e clique em <strong>Gerar planta ou corte</strong>. A ferramenta calcula a interseção dos sólidos com o plano e mostra o desenho com as cotas gerais. O SVG exportado declara as dimensões físicas em milímetros. Cada conta com e-mail confirmado tem 2 exportações de cortesia por mês, compartilhadas entre as ferramentas.</p>
<p>Se não sabe as coordenadas do modelo, abra antes o IFC no <a href="/bim/">visualizador de modelos IFC</a> e selecione um elemento do pavimento para conferir as cotas.</p>
</section>
<section id="dwg">
<h2>Converta o SVG para DXF e salve em DWG</h2>
<p>Abra o SVG em um editor vetorial que grave DXF. No Inkscape, que é gratuito, use <strong>Arquivo &gt; Salvar como</strong> e escolha o formato AutoCAD DXF R14, com unidade em milímetros. Depois, abra o DXF no {cta('/cad/', 'editor de DWG online', 'guia-ifc-dwg-editor-contexto')}, confira o desenho e use <strong>Salvar como</strong> para gravar em DWG, na versão de R14 a 2018 que o destinatário usa.</p>
<p>O resultado é a seção geométrica dos elementos cortados pelo plano. Projeções além do plano, hachuras, simbologia de portas e janelas, textos e cotas entre pontos escolhidos são acrescentados no editor CAD, com o desenho já em escala.</p>
</section>
<section id="conferir">
<h2>Confira uma medida conhecida antes de enviar</h2>
<p>Antes de distribuir o DWG, meça no editor um elemento cuja dimensão você conhece pelo projeto, como o vão de uma porta ou a espessura de uma parede. Se a parede de 15 cm aparecer com 150 unidades, o desenho está em milímetros. Se aparecer com 0,15, está em metros. O guia <a href="/cad/guias/escala-e-unidade-do-dwg/">como conferir a unidade e a escala do DWG</a> mostra a conferência passo a passo.</p>
<p>Quando a planta vai servir de base para compatibilizar disciplinas, compare também a posição de um eixo ou de um pilar com o IFC original. Uma diferença de origem entre o modelo e o desenho desloca todos os elementos juntos e passa despercebida se você conferir só as dimensões.</p>
</section>
""",
        "tools": '<section class="article-tools" id="ferramentas-do-caso" data-article-tools="1"><h2>Ferramentas para este caso</h2><p>Gere a seção do modelo em <a href="/ferramentas/plantas-cortes-ifc/" data-cta-position="article_tools" data-tool-link="plantas-cortes-ifc">plantas e cortes de IFC</a> e grave o desenho no <a href="/cad/" data-cta-position="article_tools" data-tool-link="cad">editor de DWG online</a>.</p></section>',
        "decision": f"""
<h2>Gere a planta do seu modelo</h2>
<p>Comece pelo pavimento que a obra precisa agora. Uma planta por pavimento e um corte em cada direção bastam para a maioria das conferências de campo.</p>
<p>{cta('/ferramentas/plantas-cortes-ifc/', 'Gerar planta ou corte do IFC', 'guia-ifc-dwg-ferramenta', primary=True)}</p>
<p>Se o IFC e os DWGs das disciplinas não conversam entre si, a <a href="/compatibilizacao-projetos-engenharia/">compatibilização de projetos</a> confere as interfaces e organiza as correções. Para conversar sobre o seu modelo, <a href="{WHATSAPP}">fale com a CONFENGE pelo WhatsApp</a>.</p>
""",
        "aside": [("/cad/guias/escala-e-unidade-do-dwg/", "Conferir a unidade e a escala do DWG"), ("/bim/guias/dwg-para-ifc-paredes/", "O caminho inverso: DWG para paredes IFC")],
        "tool_backlinks": [("ferramentas/plantas-cortes-ifc/index.html", "Precisa do desenho em DWG? Veja <a href=\"/conteudos/ifc-para-dwg/\">como passar a planta do IFC para DWG</a> e abra o resultado no <a href=\"/cad/\" data-event-name=\"cta_click\" data-cta-id=\"ifc-plantas-para-editor-dwg\" data-cta-position=\"related_resources\">editor de DWG online</a> para conferir camadas e cotas.")],
    },
    {
        "slug": "cronograma-fisico-financeiro-obra-privada",
        "modified": "2026-12-14",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Planejamento de obras",
        "stage": "antes",
        "title": "Cronograma físico-financeiro de obra privada: exemplo",
        "h1": "Cronograma físico-financeiro de obra privada com exemplo",
        "description": "Monte o cronograma físico-financeiro de uma casa de R$ 300 mil em 6 meses: valor por etapa, desembolso de cada mês, curva acumulada e comparação com a medição.",
        "image": "/assets/tool-showcase/caminho-critico-obra.jpg",
        "image_alt": "Ilustração da calculadora de caminho crítico da CONFENGE",
        "search": "cronograma físico-financeiro de obra privada exemplo casa reforma desembolso mensal curva s planilha medição etapas",
        "toc": [("estrutura", "O que o cronograma mostra"), ("exemplo", "Exemplo de 6 meses"), ("acompanhar", "Acompanhar a obra")],
        "body": """
<section id="estrutura">
<h2>O cronograma liga o orçamento ao calendário</h2>
<p>O cronograma físico-financeiro responde duas perguntas de quem paga a obra: quanto sai do caixa em cada mês e quanto da obra deve estar pronto em cada data. Ele cruza as etapas do orçamento com os meses de execução. Em cada célula fica o valor que a etapa consome naquele mês. A soma das colunas é o desembolso mensal, e a soma acumulada mostra a curva de avanço da obra.</p>
<p>Na obra privada, o cronograma serve ao proprietário que planeja o próprio caixa, ao banco que libera o financiamento por etapa e à construtora que precisa provar o avanço para receber. As etapas e os valores vêm do <a href="/ferramentas/orcamento-de-obras/">orçamento da obra</a>. A duração e a ordem das etapas vêm do planejamento, de preferência com as dependências conferidas no <a href="/ferramentas/caminho-critico-obra/">cálculo do caminho crítico</a>.</p>
</section>
<section id="exemplo">
<h2>Exemplo: casa de R$ 300 mil em 6 meses</h2>
<p>Os valores abaixo são ilustrativos, para mostrar a montagem. Seis etapas do orçamento foram distribuídas pelos meses em que cada uma é executada.</p>
<div class="table-scroll"><table>
<caption>Valores em R$ mil por etapa e por mês</caption>
<thead><tr><th scope="col">Etapa</th><th scope="col">Valor</th><th scope="col">M1</th><th scope="col">M2</th><th scope="col">M3</th><th scope="col">M4</th><th scope="col">M5</th><th scope="col">M6</th></tr></thead>
<tbody>
<tr><th scope="row">Preliminares e fundação</th><td>45</td><td>30</td><td>15</td><td></td><td></td><td></td><td></td></tr>
<tr><th scope="row">Estrutura</th><td>75</td><td></td><td>30</td><td>45</td><td></td><td></td><td></td></tr>
<tr><th scope="row">Alvenaria e cobertura</th><td>60</td><td></td><td></td><td>15</td><td>45</td><td></td><td></td></tr>
<tr><th scope="row">Instalações</th><td>45</td><td></td><td></td><td>9</td><td>18</td><td>18</td><td></td></tr>
<tr><th scope="row">Revestimentos e esquadrias</th><td>54</td><td></td><td></td><td></td><td></td><td>36</td><td>18</td></tr>
<tr><th scope="row">Pintura e limpeza</th><td>21</td><td></td><td></td><td></td><td></td><td></td><td>21</td></tr>
<tr><th scope="row">Desembolso do mês</th><td>300</td><td>30</td><td>45</td><td>69</td><td>63</td><td>54</td><td>39</td></tr>
<tr><th scope="row">Acumulado</th><td></td><td>30</td><td>75</td><td>144</td><td>207</td><td>261</td><td>300</td></tr>
<tr><th scope="row">Avanço previsto</th><td></td><td>10%</td><td>25%</td><td>48%</td><td>69%</td><td>87%</td><td>100%</td></tr>
</tbody></table></div>
<p>O mês 3 concentra o maior desembolso, R$ 69 mil, porque estrutura, alvenaria e instalações correm juntas. É nesse mês que o caixa ou a parcela do financiamento precisa estar disponível. A linha de avanço previsto, quando posta em gráfico, forma a curva em S: começo lento, meio acelerado e acabamento mais lento.</p>
<p><a class="button button-secondary" href="/assets/modelos/cronograma-fisico-financeiro-confenge.xlsx" download data-event-name="cta_click" data-cta-id="cronograma-fisico-financeiro-baixar-modelo" data-cta-position="article_body">Baixar cronograma físico-financeiro em Excel (.xlsx)</a></p>
<p>O modelo traz este exemplo pronto, com espaço para 20 etapas e 12 meses. Ele confere se cada etapa foi distribuída por inteiro, calcula o desembolso, o acumulado e o avanço de cada mês, aponta o mês de maior desembolso e desenha a curva S prevista e a medida.</p>
</section>
<section id="acompanhar">
<h2>Compare o previsto com o medido a cada mês</h2>
<p>O cronograma só vale se for comparado com o que foi executado. No fim do mês 3, o previsto acumulado é R$ 144 mil, ou 48%. Se a medição acumulada chegou a R$ 136,5 mil, a obra está com 45,5%, e a diferença de R$ 7,5 mil mostra qual etapa atrasou. O guia de <a href="/conteudos/boletim-medicao-obra-privada/">boletim de medição de obra privada</a> usa este mesmo exemplo para calcular o valor do mês.</p>
<p>Quando a diferença se repete, reprograme as etapas seguintes em vez de empurrar o atraso para o final. Guarde a versão original e registre o motivo de cada mudança. O <a href="/ferramentas/comparador-cronogramas/">comparador de cronogramas</a> mostra o que mudou entre duas versões, e a planilha de <a href="/ferramentas/planilhas/obra-valor-agregado/">valor agregado</a> calcula os índices de prazo e de custo a partir do previsto, do medido e do gasto.</p>
</section>
""",
        "tools": '<section class="article-tools" id="ferramentas-do-caso" data-article-tools="1"><h2>Ferramentas para este caso</h2><p>Monte os valores por etapa no <a href="/ferramentas/orcamento-de-obras/" data-cta-position="article_tools" data-tool-link="orcamento-de-obras">orçamento de obras</a>, confira a sequência no <a href="/ferramentas/caminho-critico-obra/" data-cta-position="article_tools" data-tool-link="caminho-critico-obra">caminho crítico</a> e compare versões no <a href="/ferramentas/comparador-cronogramas/" data-cta-position="article_tools" data-tool-link="comparador-cronogramas">comparador de cronogramas</a>.</p></section>',
        "decision": f"""
<h2>Monte o cronograma da sua obra</h2>
<p>Comece pelo orçamento fechado por etapa e distribua cada etapa pelos meses em que ela acontece. Confira se o maior desembolso cabe no caixa ou no financiamento antes de assinar o contrato.</p>
<p>{cta('/ferramentas/orcamento-de-obras/', 'Montar o orçamento por etapa', 'guia-cronograma-privado-orcamento', primary=True)}</p>
<p>Se o orçamento ou o cronograma vieram da construtora e você quer conferir antes de assinar, a <a href="/quantitativos-orcamento-obras/">revisão de quantitativos e orçamento</a> confere quantidades, preços e distribuição. Para conversar sobre a sua obra, <a href="{WHATSAPP}">fale com a CONFENGE pelo WhatsApp</a>. Em contrato público, veja o <a href="/conteudos/cronograma-fisico-financeiro-obra-publica/">cronograma físico-financeiro de obra pública</a>.</p>
""",
        "aside": [("/conteudos/caminho-critico-cronograma-exemplo/", "Caminho crítico com um exemplo"), ("/conteudos/boletim-medicao-obra-privada/", "Boletim de medição de obra privada")],
        "tool_backlinks": [("ferramentas/comparador-cronogramas/index.html", "Ainda vai montar o cronograma? Veja o <a href=\"/conteudos/cronograma-fisico-financeiro-obra-privada/\">exemplo de cronograma físico-financeiro de obra privada</a>.")],
    },
    {
        "slug": "boletim-medicao-obra-privada",
        "bridge": "quantitativos-orcamento-obras",
        "theme": "Medição de obras",
        "stage": "durante",
        "title": "Boletim de medição de obra privada: modelo e conta",
        "h1": "Boletim de medição de obra privada: como montar e conferir",
        "description": "Veja um boletim de medição com acumulado anterior, período e retenção, a conta de R$ 61.500 do mês e os 30 dias do Código Civil para apontar vícios.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: boletim de medição de obra privada",
        "search": "boletim de medição de obra privada modelo planilha medição de obras empreitada construtora proprietário retenção código civil art 614",
        "toc": [("funcao", "Para que serve"), ("modelo", "Modelo com a conta"), ("conferir", "Conferir antes de pagar"), ("prazo", "Prazo para apontar vícios")],
        "body": """
<section id="funcao">
<h2>A medição transforma avanço físico em valor a pagar</h2>
<p>Na obra por empreitada com pagamento por etapa ou por medida, o boletim de medição registra o que foi executado no período e calcula quanto a construtora tem a receber. O Código Civil garante ao empreiteiro, quando a obra se divide em partes ou se determina por medida, o direito de que ela seja verificada assim e de receber na proporção do executado (art. 614).</p>
<p>O boletim protege os dois lados. O proprietário paga só o que foi conferido. A construtora tem um documento assinado que mostra o avanço e sustenta a cobrança. Os itens e os valores contratados vêm da planilha do orçamento, e o avanço previsto vem do <a href="/conteudos/cronograma-fisico-financeiro-obra-privada/">cronograma físico-financeiro</a>.</p>
</section>
<section id="modelo">
<h2>Modelo de boletim com a conta do mês</h2>
<p>Exemplo ilustrativo: medição nº 3 de uma casa de R$ 300 mil. Cada linha traz o valor contratado do item, o percentual já medido nos boletins anteriores, o percentual executado no período e o valor a pagar.</p>
<div class="table-scroll"><table>
<caption>Boletim de medição nº 3, valores em R$</caption>
<thead><tr><th scope="col">Item</th><th scope="col">Contratado</th><th scope="col">Acumulado anterior</th><th scope="col">Período</th><th scope="col">Acumulado atual</th><th scope="col">Valor do período</th></tr></thead>
<tbody>
<tr><th scope="row">Estrutura</th><td>75.000</td><td>40%</td><td>50%</td><td>90%</td><td>37.500</td></tr>
<tr><th scope="row">Alvenaria e cobertura</th><td>60.000</td><td>0%</td><td>25%</td><td>25%</td><td>15.000</td></tr>
<tr><th scope="row">Instalações</th><td>45.000</td><td>0%</td><td>20%</td><td>20%</td><td>9.000</td></tr>
<tr><th scope="row">Total do período</th><td></td><td></td><td></td><td></td><td>61.500</td></tr>
<tr><th scope="row">Retenção de 5%, se prevista no contrato</th><td></td><td></td><td></td><td></td><td>−3.075</td></tr>
<tr><th scope="row">Valor líquido a pagar</th><td></td><td></td><td></td><td></td><td>58.425</td></tr>
</tbody></table></div>
<p>O valor do período é o contratado vezes o percentual executado no período. Na estrutura, 75.000 × 50% = 37.500. O cronograma previa R$ 69 mil no mês 3, e a medição chegou a R$ 61,5 mil. A diferença de R$ 7,5 mil aponta as etapas que atrasaram e entra na conversa sobre a reprogramação.</p>
<p>Ao lado da tabela, o boletim leva o período, o número da medição, a memória de cálculo das quantidades, as fotos datadas e o campo de assinatura do fiscal ou do proprietário. O <a href="/ferramentas/relatorio-fotografico-vistoria/">relatório fotográfico de vistoria</a> organiza as fotos por item.</p>
</section>
<section id="conferir">
<h2>Confira o boletim antes de pagar</h2>
<ul>
<li><strong>Acumulado anterior</strong>: deve ser igual ao acumulado atual do boletim passado. Uma diferença aqui paga o mesmo serviço duas vezes.</li>
<li><strong>Critério de medição</strong>: confira se o item é medido por etapa concluída, por percentual ou por quantidade, como diz o contrato. Alvenaria por metro quadrado executado não é o mesmo que alvenaria por pavimento concluído.</li>
<li><strong>Memória de cálculo</strong>: para itens por quantidade, peça a conta de onde saiu cada número. O guia sobre <a href="/conteudos/prova-de-medicao-diario-de-obra-fotos/">fotos, memória de cálculo e diário de obra</a> mostra como provar o executado.</li>
<li><strong>Acumulado até 100%</strong>: nenhum item pode passar do valor contratado sem aditivo assinado.</li>
</ul>
</section>
<section id="prazo">
<h2>O que se mede presume-se verificado em 30 dias</h2>
<p>O Código Civil presume verificado o que foi medido se o dono da obra ou quem a fiscaliza não denunciar vícios ou defeitos em trinta dias contados da medição (art. 614, § 2º). E o que foi pago presume-se verificado (art. 614, § 1º). Na prática, aponte por escrito, dentro desse prazo, o serviço que não aceita e o motivo, e guarde as fotos da data. Esse registro serve de base para a correção antes da próxima medição.</p>
</section>
""",
        "tools": '<section class="article-tools" id="ferramentas-do-caso" data-article-tools="1"><h2>Ferramentas para este caso</h2><p>Organize as fotos do executado no <a href="/ferramentas/relatorio-fotografico-vistoria/" data-cta-position="article_tools" data-tool-link="relatorio-fotografico-vistoria">relatório fotográfico de vistoria</a> e acompanhe prazo e custo na planilha de <a href="/ferramentas/planilhas/obra-valor-agregado/" data-cta-position="article_tools" data-tool-link="obra-valor-agregado">valor agregado</a>.</p></section>',
        "decision": f"""
<h2>Monte o boletim da próxima medição</h2>
<p>Use as linhas da planilha contratada, copie o acumulado do boletim anterior e preencha só o percentual executado no período. Confira a soma e a retenção antes de enviar para assinatura.</p>
<p>{cta('/conteudos/cronograma-fisico-financeiro-obra-privada/', 'Ver o cronograma do mesmo exemplo', 'guia-boletim-privado-cronograma', primary=True)}</p>
<p>Se a medição está em disputa ou você precisa conferir quantidades com a planilha do orçamento, a <a href="/quantitativos-orcamento-obras/">revisão de quantitativos e orçamento</a> faz a conferência item a item. Para conversar sobre a sua obra, <a href="{WHATSAPP}">fale com a CONFENGE pelo WhatsApp</a>. Em contrato público, veja <a href="/medicoes-glosas-obras-publicas/">medições e glosas em obras públicas</a>.</p>
""",
        "aside": [("/conteudos/cronograma-fisico-financeiro-obra-privada/", "Cronograma físico-financeiro de obra privada"), ("/conteudos/prova-de-medicao-diario-de-obra-fotos/", "Provar o executado com fotos e diário")],
        "tool_backlinks": [],
    },
    {
        "slug": "pericia-engenharia-condominio",
        "bridge": "engenharia-condominios",
        "theme": "Condomínios",
        "stage": "conflito",
        "title": "Perícia de engenharia em condomínio: como funciona",
        "h1": "Perícia de engenharia em condomínio: papéis, prazos e documentos",
        "description": "Vício construtivo, infiltração entre unidades ou dano por obra vizinha: veja quem faz cada perícia, os prazos do Código Civil e os documentos que o síndico reúne.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: perícia de engenharia em condomínio",
        "search": "perícia de engenharia em condomínio vício construtivo infiltração entre unidades construtora síndico assistente técnico perito laudo nbr 13752 código civil 618",
        "toc": [("situacoes", "Quando há perícia"), ("papeis", "Quem faz o quê"), ("prazos", "Prazos"), ("documentos", "Documentos do síndico")],
        "body": """
<section id="situacoes">
<h2>As situações que levam o condomínio a uma perícia</h2>
<ul>
<li><strong>Vício construtivo contra a construtora</strong>: fissuras, infiltrações na fachada, desplacamento de revestimento ou falhas de impermeabilização nas áreas comuns.</li>
<li><strong>Infiltração entre unidades</strong>: a água aparece no teto de um apartamento e a origem pode estar na unidade de cima, numa prumada comum ou na cobertura.</li>
<li><strong>Reforma de unidade</strong>: a intervenção de um condômino afeta a estrutura, as instalações ou o vizinho.</li>
<li><strong>Dano por obra vizinha</strong>: escavação, rebaixamento de lençol ou vibração de uma obra ao lado gera fissuras no prédio.</li>
</ul>
<p>Em todas, a pergunta técnica é a mesma: o que aconteceu, qual a causa provável e o que precisa ser feito para corrigir. A perícia de engenharia na construção civil segue a NBR 13752, e a inspeção predial, a NBR 16747.</p>
</section>
<section id="papeis">
<h2>Perito do juízo, assistente técnico e laudo antes do processo</h2>
<p><strong>Laudo ou parecer antes do processo.</strong> O condomínio contrata um engenheiro para inspecionar, registrar a condição e indicar a causa provável. Esse documento sustenta a notificação à construtora, a negociação ou a decisão de entrar na Justiça. Também pode instruir um pedido de produção antecipada de prova (CPC, art. 381).</p>
<p><strong>Perito do juízo.</strong> Quando há processo, o juiz nomeia um perito de sua confiança. Ele responde aos quesitos das partes e entrega o laudo ao juízo.</p>
<p><strong>Assistente técnico.</strong> Cada parte pode indicar o seu, nos 15 dias contados da intimação da nomeação do perito, junto com os quesitos (CPC, art. 465, § 1º). O assistente formula as perguntas técnicas, acompanha a vistoria e analisa o laudo para o condomínio. O advogado conduz a estratégia jurídica.</p>
</section>
<section id="prazos">
<h2>Os prazos que o síndico precisa acompanhar</h2>
<p>Nos contratos de empreitada de edifícios, o empreiteiro responde por cinco anos pela solidez e segurança da obra (Código Civil, art. 618). E o dono da obra perde esse direito se não propuser a ação nos 180 dias seguintes ao aparecimento do vício ou defeito (art. 618, parágrafo único). Registre a data em que o problema apareceu, com fotos e ata, e leve a questão ao advogado do condomínio cedo. Outros prazos, como os do Código de Defesa do Consumidor, dependem do caso e são definidos pelo advogado.</p>
</section>
<section id="documentos">
<h2>Documentos que o síndico reúne antes da vistoria</h2>
<ul>
<li>Fotos datadas da manifestação e da evolução, com a localização no prédio.</li>
<li>Atas de assembleia e comunicados que registram quando o problema apareceu.</li>
<li>Manual de uso, operação e manutenção entregue pela construtora e registros das manutenções feitas.</li>
<li>Projetos, memoriais e, se houver, o as built recebidos na entrega.</li>
<li>Notificações trocadas com a construtora, o condômino ou o vizinho, e laudos anteriores.</li>
</ul>
<p>Com esse conjunto, a inspeção vai direto ao ponto e o laudo liga cada conclusão a uma evidência. A <a href="/inspecao-diagnostico-edificacoes/">inspeção e diagnóstico de edificações</a> registra a condição e investiga a causa. A <a href="/assistencia-tecnica-pericial-engenharia/">assistência técnica em perícias</a> prepara quesitos, acompanha a diligência e analisa o laudo do perito.</p>
</section>
""",
        "tools": "",
        "decision": f"""
<h2>Leve o caso do condomínio para uma proposta</h2>
<p>Informe a manifestação, há quanto tempo ela apareceu, se já existe processo ou notificação e o município. A proposta define se o caso começa pela inspeção, pelo parecer técnico ou pela assistência na perícia, com as entregas, a visita, o prazo e os honorários.</p>
<p>{cta('/engenharia-condominios/#contato-condominios', 'Solicitar proposta para o condomínio', 'guia-pericia-condominio-proposta', primary=True)}</p>
<p>Se a perícia já foi marcada, veja como funciona a <a href="/assistencia-tecnica-pericial-engenharia/">assistência técnica em perícias de engenharia</a>. Para falar direto com a CONFENGE, <a href="{WHATSAPP}">use o WhatsApp</a>.</p>
""",
        "aside": [("/engenharia-condominios/", "Engenharia para condomínios"), ("/conteudos/laudo-de-reforma/", "Laudo de reforma em apartamento")],
        "tool_backlinks": [],
    },
]


from search_gap_ondas import ONDAS  # noqa: E402

GUIDES += ONDAS


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def focus_scroll_tables(body: str) -> str:
    """Name each keyboard-scrollable group from its own visible table caption."""
    pattern = r'<div class="table-scroll">(<table(?: class="table-short")?>\s*)<caption>'
    number = 0

    def focusable(match: re.Match[str]) -> str:
        nonlocal number
        number += 1
        caption_id = f"tabela-guia-{number}"
        if re.search(rf'\bid=[\"\']{caption_id}[\"\']', body):
            raise ValueError(f"duplicate guide table caption id: {caption_id}")
        return (
            f'<div class="table-scroll" role="group" tabindex="0" aria-labelledby="{caption_id}">'
            f'{match[1]}<caption id="{caption_id}">'
        )

    rendered = re.sub(pattern, focusable, body)
    if '<div class="table-scroll">' in rendered:
        raise ValueError("each scrollable guide table must start with a caption")
    return rendered


def build(template: str, g: dict) -> str:
    pub, pub_label = published(g)
    modified = g.get("modified", pub)
    slug = g["slug"]
    url = f"{SITE}/conteudos/{slug}/"
    title = g.get("search_title") or f'{g["title"]} | CONFENGE'
    desc = g["description"]
    image = SITE + g["image"]
    out = template

    def sub(pattern: str, repl: str, count: int = 0) -> None:
        nonlocal out
        new, n = re.subn(pattern, lambda _m: repl, out, count=count, flags=re.S)
        if n == 0:
            raise SystemExit(f"{slug}: padrão não encontrado: {pattern[:60]}")
        out = new

    sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>")
    sub(r'<meta name="description" content="[^"]*"/>', f'<meta name="description" content="{esc(desc)}"/>')
    sub(r'<link rel="canonical" href="[^"]*"/>', f'<link rel="canonical" href="{url}"/>')
    sub(r'<meta property="og:title" content="[^"]*"/>', f'<meta property="og:title" content="{esc(title)}"/>')
    sub(r'<meta property="og:description" content="[^"]*"/>', f'<meta property="og:description" content="{esc(desc)}"/>')
    sub(r'<meta property="og:url" content="[^"]*"/>', f'<meta property="og:url" content="{url}"/>')
    sub(r'<meta property="og:image" content="[^"]*"/>', f'<meta property="og:image" content="{image}"/>')
    sub(r'<meta property="og:image:alt" content="[^"]*"/>', f'<meta property="og:image:alt" content="{esc(g["image_alt"])}"/>')
    sub(r'<meta property="article:section" content="[^"]*"/>', f'<meta property="article:section" content="{esc(g["theme"])}"/>')
    sub(r'<meta property="article:published_time" content="[^"]*"/>', f'<meta property="article:published_time" content="{pub}"/>')
    sub(r'<meta property="article:modified_time" content="[^"]*"/>', f'<meta property="article:modified_time" content="{modified}"/>')
    sub(r'<meta name="twitter:title" content="[^"]*"/>', f'<meta name="twitter:title" content="{esc(title)}"/>')
    sub(r'<meta name="twitter:description" content="[^"]*"/>', f'<meta name="twitter:description" content="{esc(desc)}"/>')
    sub(r'<meta name="twitter:image" content="[^"]*"/>', f'<meta name="twitter:image" content="{image}"/>')
    sub(r'<meta name="twitter:image:alt" content="[^"]*"/>', f'<meta name="twitter:image:alt" content="{esc(g["image_alt"])}"/>')

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{url}#article",
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "url": url,
                "headline": g["h1"],
                "description": desc,
                "image": {"@type": "ImageObject", "url": image, "width": 1200, "height": 630},
                "articleSection": g["theme"],
                "datePublished": pub,
                "dateModified": modified,
                "inLanguage": "pt-BR",
                "author": {"@type": "Organization", "name": "Biblioteca técnica da CONFENGE", "url": f"{SITE}/conteudos/"},
                "publisher": {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "CONFENGE", "url": f"{SITE}/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Biblioteca", "item": f"{SITE}/conteudos/"},
                    {"@type": "ListItem", "position": 3, "name": g["h1"], "item": url},
                ],
            },
        ],
    }
    if g.get("citations"):
        graph["@graph"][0]["citation"] = g["citations"]
    sub(r'<script type="application/ld\+json">.*?</script>',
        '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False, separators=(",", ":")) + "</script>")
    if not g["tools"]:
        out = out.replace('<link href="/assets/article-tools.css" rel="stylesheet"/>\n', "")
    if g.get("head"):
        sub(r"</head>", g["head"] + "\n</head>", count=1)
    sub(r'data-analytics-surface="[^"]*"', f'data-analytics-surface="content-{slug}"')
    sub(r'<li aria-current="page">.*?</li>', f'<li aria-current="page">{esc(g["h1"])}</li>')
    sub(r'<p class="eyebrow">[^<]*</p>\n<h1>.*?</h1>\n<p class="content-lead">.*?</p>',
        f'<p class="eyebrow">{esc(g["theme"])}</p>\n<h1>{esc(g["h1"])}</h1>\n<p class="content-lead">{esc(desc)}</p>', count=1)
    publication = f'<span>Publicado em <time datetime="{pub}">{pub_label}</time></span>'
    if modified != pub and g.get("modified_label"):
        publication += f'<span>Revisado em <time datetime="{modified}">{esc(g["modified_label"])}</time></span>'
    sub(r'<span>Publicado em <time datetime="[^"]*">[^<]*</time></span>', publication)

    toc = "".join(f'<li><a href="#{i}">{esc(label)}</a></li>' for i, label in g["toc"])
    journey_attr = f' data-journey="{esc(g["journey"])}"' if g.get("journey") else ""
    share_text = f'{g["h1"]}\n{url}'
    share = (f'<p><a href="https://wa.me/?text={quote(share_text, safe="")}" data-event-name="cta_click" '
             f'data-cta-id="guia-{slug}-compartilhar" data-cta-position="article_body">Compartilhar este guia no WhatsApp</a></p>')
    article = (
        '<article class="article-main">\n'
        + (g["opening"].strip() + "\n" if g.get("opening") else "")
        + f'<nav class="article-toc" aria-label="Nesta página"><strong>Neste guia</strong><ul>{toc}</ul></nav>\n'
        + f'{focus_scroll_tables(g["body"].strip())}\n'
        + (g["tools"] + "\n" if g["tools"] else "")
        + f'<section class="article-decision" id="aplicar" data-commercial-bridge="{g["bridge"]}"{journey_attr}>{g["decision"].rstrip()}\n</section>\n{share}\n</article>'
    )
    article = whatsapp_with_subject(article, g["h1"])
    sub(r'<article class="article-main">.*?</article>', article, count=1)
    # O cartão de guias relacionados do artigo-modelo pertence só a ele.
    out = re.sub(r'<div class="aside-card aside-compact" data-related-guides="1">.*?</div>', "", out, flags=re.S)
    aside_links = "".join(f'<a href="{href}">{esc(label)}</a>' for href, label in related_links(slug, g["aside"]))
    sub(r'<div class="aside-card aside-compact">.*?</div>',
        f'<div class="aside-card aside-compact"><h2>Veja também</h2>{aside_links}</div>', count=1)
    return guide_invites(service_links(out, f"/conteudos/{slug}/"), slug)


def whatsapp_with_subject(html: str, h1: str) -> str:
    """Leva o assunto do guia na mensagem de todo link de contato que ainda não tem texto próprio."""
    message = f'Olá, CONFENGE. Li o guia "{h1}" e quero uma proposta para o meu caso. Município: ___. O que preciso: ___.'
    return html.replace(f'href="{WHATSAPP}"', f'href="{WHATSAPP}?text={quote(message, safe="")}"')


def directory_card(g: dict) -> str:
    search = f'{g["h1"]} {g["theme"]} {g["description"]} {g["search"]}'.lower()
    return (
        f'<article class="content-directory-item" data-content-item data-stage="{g["stage"]}" data-search="{esc(search)}">'
        f'<div class="dir-body"><p class="dir-theme">{esc(g["theme"])}</p>'
        f'<h3><a href="/conteudos/{g["slug"]}/">{esc(g["h1"])}</a></h3>'
        f'<p class="dir-desc">{esc(g["description"])}</p></div></article>'
    )


def _find_item_list(node):
    if isinstance(node, dict):
        if node.get("@type") == "ItemList" and "itemListElement" in node:
            return node
        for value in node.values():
            found = _find_item_list(value)
            if found is not None:
                return found
    elif isinstance(node, list):
        for value in node:
            found = _find_item_list(value)
            if found is not None:
                return found
    return None


def sync_item_list(text: str) -> str:
    """Inclui cada guia no ItemList do hub e mantém numberOfItems igual ao total.

    `scripts/editorial/truth.py` compara numberOfItems com as rotas indexáveis
    de /conteudos/."""
    pattern = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
    for m in pattern.finditer(text):
        if '"ItemList"' not in m.group(1):
            continue
        data = json.loads(m.group(1))
        item_list = _find_item_list(data)
        if item_list is None:
            continue
        card_paths = re.findall(
            r'<article\b[^>]*data-content-item\b[^>]*>(?:(?!</article>)[\s\S])*?'
            r'<h3><a href="(/conteudos/[^"/]+/)"',
            text,
        )
        if not card_paths or len(card_paths) != len(set(card_paths)):
            raise SystemExit("conteudos/index.html: cards ausentes ou duplicados")
        item_list["itemListElement"] = [
            {"@type": "ListItem", "position": position, "url": f"{SITE}{path}"}
            for position, path in enumerate(card_paths, 1)
        ]
        item_list["numberOfItems"] = len(card_paths)
        rendered = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        return text[: m.start(1)] + rendered + text[m.end(1):]
    raise SystemExit("conteudos/index.html: ItemList não encontrado")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="falha se algum guia publicado divergir do gerador")
    args = parser.parse_args()
    template = TEMPLATE.read_text(encoding="utf-8")
    drift = []
    for g in GUIDES:
        target = ROOT / "conteudos" / g["slug"] / "index.html"
        rendered = build(template, g)
        if args.check:
            if not target.exists() or target.read_text(encoding="utf-8") != rendered:
                drift.append(str(target.relative_to(ROOT)))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")

    if args.check:
        if drift:
            print(json.dumps({"ok": False, "drift": drift}, ensure_ascii=False))
            return 1
        print(json.dumps({"ok": True, "guides": len(GUIDES)}))
        return 0

    index = ROOT / "conteudos" / "index.html"
    text = index.read_text(encoding="utf-8")
    added = 0
    for g in GUIDES:
        if f'href="/conteudos/{g["slug"]}/"' in text:
            card = re.compile(r'<article class="content-directory-item"[^\n]*?href="/conteudos/' + re.escape(g["slug"]) + r'/"[^\n]*?</article>')
            text = card.sub(lambda _m: directory_card(g), text, count=1)
            continue
        text = text.replace('<div class="content-directory" id="diretorio" data-content-directory>\n',
                            '<div class="content-directory" id="diretorio" data-content-directory>\n' + directory_card(g) + "\n", 1)
        added += 1
    text = sync_item_list(text)
    count = text.count("data-content-item ")
    text = re.sub(r"\d+ análises encontradas", f"{count} análises encontradas", text, count=1)
    index.write_text(text, encoding="utf-8")

    for rel, sentence in (b for g in GUIDES for b in g["tool_backlinks"]):
        page = ROOT / rel
        body = page.read_text(encoding="utf-8")
        if sentence in body:
            continue
        # Fora do bloco que render_tool_showcase.py reescreve: antes do marcador
        # do painel de compartilhamento, ou antes do próprio painel.
        marker = "<!-- tool-showcase:share -->"
        if body.count(marker) != 1:
            marker = '<section class="tool-share container"'
        if body.count(marker) != 1:
            raise SystemExit(f"{rel}: esperado um bloco tool-share para inserir o guia relacionado")
        block = f'<section class="container tool-related-guide" aria-label="Guia relacionado"><p>{sentence}</p></section>\n'
        body = body.replace(marker, block + marker, 1)
        page.write_text(body, encoding="utf-8")
    print(json.dumps({"ok": True, "written": [g["slug"] for g in GUIDES], "directory_cards_added": added, "directory_count": count}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
