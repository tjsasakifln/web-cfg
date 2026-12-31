"""Onda 5: geoprocessamento, arquivos CAD e terreno.

Demanda: autocomplete Google pt-BR (coordenadas UTM, georreferenciamento,
shapefile, GeoJSON, arquivo STEP, arquivo DXF, corte e aterro, declividade).
Ver docs/campaigns/2026-12-05-paginas-lacunas-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

INFRA = "/projetos/infraestrutura/"
TERC = "/terceirizacao-projetos-engenharia/"


def decision(heading: str, text: str, tool_href: str, tool_label: str, cta_id: str, service_html: str, subject: str) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(tool_href, tool_label, cta_id, primary=True)}</p>
<p>{service_html} {whatsapp_line(subject)}</p>
"""


GUIDES = [
    {
        "slug": "coordenadas-utm-o-que-sao",
        "bridge": "projetos-infraestrutura",
        "theme": "Geoprocessamento",
        "stage": "antes",
        "title": "Coordenadas UTM: o que são, fusos e como converter",
        "h1": "Coordenadas UTM: o que são, como ler e como converter para latitude e longitude",
        "description": "Entenda as coordenadas UTM: fusos, falso norte e falso leste, SIRGAS 2000, o fuso de cada região do Brasil e como converter para latitude e longitude sem erro de zona.",
        "image": "/assets/tool-showcase/conversor-utm-sirgas-2000.jpg",
        "image_alt": "Ilustração do conversor UTM e SIRGAS 2000 da CONFENGE",
        "search": "coordenadas utm o que são como ler fuso utm brasil 22s 23s sirgas 2000 converter utm para latitude longitude graus decimais google earth falso norte zona",
        "toc": [("conceito", "O que é UTM"), ("ler", "Como ler"), ("brasil", "Fusos no Brasil"), ("converter", "Como converter")],
        "body": """
<section id="conceito">
<h2>O que são as coordenadas UTM</h2>
<p>O sistema Universal Transverso de Mercator divide a Terra em 60 fusos de 6° de longitude e projeta cada um num plano. As coordenadas são dadas em metros: <strong>E</strong>, a distância na direção leste, e <strong>N</strong>, na direção norte. Por serem métricas, elas permitem medir distâncias e áreas diretamente, o que explica o uso em levantamentos topográficos, projetos e plantas de loteamento.</p>
<p>Para evitar números negativos, cada fuso tem um falso leste de 500.000 m no meridiano central. No hemisfério sul, o falso norte é de 10.000.000 m no equador.</p>
</section>
<section id="ler">
<h2>Como ler uma coordenada UTM</h2>
<p>Uma coordenada como <strong>22J 742.500 E 6.945.000 N</strong> indica o fuso 22, a faixa de latitude J, 242,5 km a leste do meridiano central do fuso e cerca de 3.055 km ao sul do equador. Sem o fuso, a coordenada é ambígua: o mesmo par E e N existe em todos os 60 fusos.</p>
<p>O datum também precisa ser informado. O referencial geodésico oficial do Brasil é o SIRGAS 2000. Coordenadas em SAD 69 ou Córrego Alegre diferem dezenas de metros das em SIRGAS 2000 e precisam de transformação.</p>
</section>
<section id="brasil">
<h2>Fusos UTM no Brasil</h2>
<p>O território brasileiro ocupa os fusos 18 a 25. Alguns exemplos: Florianópolis, Porto Alegre e Curitiba estão no fuso 22; São Paulo, Rio de Janeiro e Belo Horizonte, no 23; Salvador, no 24; Recife, no 25; Brasília, no 23; Manaus, no 20. O meridiano central do fuso 22 é 51° W e o do fuso 23 é 45° W. Cidades perto do limite de dois fusos às vezes têm projetos em fusos diferentes, e misturar as duas bases desloca tudo em centenas de quilômetros.</p>
</section>
<section id="converter">
<h2>Como converter</h2>
<p>Informe o fuso, o hemisfério e o datum, e a conversão para latitude e longitude em graus decimais é direta. Confira o resultado colando as coordenadas num mapa: o ponto precisa cair no lugar esperado. Se cair no oceano ou em outro estado, o fuso ou o hemisfério estão errados.</p>
</section>
""",
        "tools": tools_box(
            "Converta as suas coordenadas no",
            [("/ferramentas/conversor-utm-sirgas-2000/", "conversor UTM e latitude/longitude SIRGAS 2000"), ("/ferramentas/geoportal/", "veja o ponto no geoportal")],
        ),
        "decision": decision(
            "Converta as suas coordenadas",
            "Cole uma ou várias coordenadas, informe o fuso e veja o resultado em graus decimais e no mapa.",
            "/ferramentas/conversor-utm-sirgas-2000/", "Converter coordenadas UTM", "guia-utm-conversor",
            f'Para levantamentos e projetos de loteamento, drenagem e vias, veja os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE.',
            "o seu levantamento",
        ),
        "aside": [("/conteudos/georreferenciamento-de-imovel/", "Georreferenciamento de imóvel"), ("/conteudos/shapefile-como-abrir/", "Shapefile: como abrir")],
        "tool_backlinks": [("ferramentas/conversor-utm-sirgas-2000/index.html", "Dúvida sobre fusos e datum? Veja <a href=\"/conteudos/coordenadas-utm-o-que-sao/\">o que são as coordenadas UTM e como ler</a>.")],
    },
    {
        "slug": "georreferenciamento-de-imovel",
        "modified": "2026-12-28",
        "bridge": "projetos-infraestrutura",
        "theme": "Geoprocessamento",
        "stage": "antes",
        "title": "Georreferenciamento de imóvel: o que é e quando é exigido",
        "search_title": "Georreferenciamento de imóvel: o que é e quando é exigido",
        "h1": "Georreferenciamento de imóvel: o que é, quando é exigido e como é feito",
        "description": "O que é o georreferenciamento de imóvel rural exigido pela Lei 10.267/2001, a certificação no SIGEF do INCRA, quem pode fazer e como fica o imóvel urbano.",
        "image": "/assets/tool-showcase/georreferenciador-ifc.jpg",
        "image_alt": "Ilustração do georreferenciador da CONFENGE",
        "search": "georreferenciamento de imóvel rural o que é lei 10267 sigef incra certificação memorial descritivo quem pode fazer quanto tempo urbano obrigatório registro de imóveis",
        "toc": [("conceito", "O que é"), ("rural", "Imóvel rural"), ("processo", "Como é feito"), ("urbano", "Imóvel urbano")],
        "body": """
<section id="conceito">
<h2>O que é georreferenciamento</h2>
<p>Georreferenciar um imóvel é medir os vértices do seu perímetro e descrevê-los com coordenadas num referencial geodésico oficial, hoje o SIRGAS 2000. O resultado é um memorial descritivo em que cada limite tem posição conhecida no mapa, e não apenas rumos e distâncias a partir de um marco que pode ter desaparecido.</p>
</section>
<section id="rural">
<h2>Imóvel rural: exigência da Lei 10.267/2001</h2>
<p>A Lei 10.267/2001 alterou a Lei de Registros Públicos para exigir, nos casos de desmembramento, parcelamento, remembramento e transferência de imóveis rurais, a identificação do imóvel por memorial descritivo georreferenciado, com a precisão posicional fixada pelo INCRA. A exigência foi implantada de forma escalonada pela área do imóvel, em prazos definidos por decreto. O <a href="https://www.planalto.gov.br/ccivil_03/decreto/2002/d4449.htm">Decreto 4.449/2002</a>, na redação de 2025, adiou a exigência no cartório para 21 de outubro de 2029, mas uma <a href="https://www.irib.org.br/justica-federal-reestabelece-obrigatoriedade-de-certificacao-georreferenciada-pelo-incra/">liminar de maio de 2026</a> suspendeu o adiamento para as áreas maiores cujo prazo antigo já tinha vencido. Em ação judicial, a regra é outra: veja o quadro no guia de <a href="/conteudos/usucapiao-planta-e-memorial-descritivo/">planta e memorial para usucapião</a>. O memorial precisa ser certificado pelo INCRA, pelo SIGEF, antes do registro em cartório.</p>
</section>
<section id="processo">
<h2>Como é feito</h2>
<ol>
<li>Levantamento dos documentos: matrícula, CCIR, CAR e confrontantes.</li>
<li>Levantamento de campo com receptores GNSS e, quando necessário, estação total, seguindo a norma técnica do INCRA.</li>
<li>Processamento, cálculo das coordenadas e da área, e elaboração das peças técnicas.</li>
<li>Submissão ao SIGEF, que verifica sobreposições com imóveis já certificados.</li>
<li>Registro no cartório de imóveis, com a anuência dos confrontantes quando exigida.</li>
</ol>
<p>O trabalho é feito por profissional credenciado no INCRA e com atribuição para georreferenciamento, com ART.</p>
</section>
<section id="urbano">
<h2>E o imóvel urbano?</h2>
<p>Para imóveis urbanos não há exigência federal equivalente, mas o georreferenciamento é cada vez mais usado em retificação de área, regularização fundiária, usucapião, loteamentos e cadastros municipais. Um levantamento planialtimétrico georreferenciado também é a base de projetos de arquitetura, terraplenagem e drenagem, porque permite sobrepor o lote às bases públicas da prefeitura e do IBGE.</p>
</section>
""",
        "tools": tools_box(
            "Trabalhe com as coordenadas no",
            [("/ferramentas/conversor-utm-sirgas-2000/", "conversor UTM e SIRGAS 2000"), ("/ferramentas/geoportal/", "sobreponha o lote às bases do IBGE no geoportal"), ("/ferramentas/georreferenciador-ifc/", "posicione o modelo BIM com o georreferenciador IFC")],
        ),
        "decision": decision(
            "Veja o seu lote sobre as bases públicas",
            "Abra o geoportal, localize o lote e confira limites, quadras e setores censitários antes do levantamento.",
            "/ferramentas/geoportal/", "Abrir o geoportal", "guia-georreferenciamento-geoportal",
            f'Para projetos de loteamento, terraplenagem, drenagem e vias a partir do levantamento, veja os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE.',
            "o seu terreno",
        ),
        "aside": [("/conteudos/coordenadas-utm-o-que-sao/", "Coordenadas UTM: o que são"), ("/conteudos/declividade-terreno-calculo/", "Como calcular a declividade do terreno")],
        "tool_backlinks": [],
    },
    {
        "slug": "shapefile-como-abrir",
        "bridge": "projetos-infraestrutura",
        "theme": "Geoprocessamento",
        "stage": "durante",
        "title": "Shapefile: o que é, arquivos .shp .dbf .prj e como abrir",
        "search_title": "Shapefile: o que é, arquivos .shp .dbf .prj e como abrir",
        "h1": "Shapefile: o que é, os arquivos que o compõem e como abrir",
        "description": "Recebeu um .shp e ele não abre? Veja os arquivos que compõem o shapefile, por que o .prj e o .dbf importam, como abrir no QGIS ou no navegador e como converter para GeoJSON ou KML.",
        "image": "/assets/tool-showcase/converter-shp-geojson.jpg",
        "image_alt": "Ilustração do conversor de SHP para GeoJSON da CONFENGE",
        "search": "shapefile o que é como abrir arquivo shp dbf shx prj cpg qgis abrir shapefile online converter shp para kml geojson google earth não abre projeção",
        "toc": [("arquivos", "Os arquivos"), ("abrir", "Como abrir"), ("problemas", "Problemas comuns"), ("converter", "Converter")],
        "body": """
<section id="arquivos">
<h2>Um shapefile são vários arquivos</h2>
<div class="table-scroll"><table>
<caption>Arquivos de um shapefile</caption>
<thead><tr><th scope="col">Extensão</th><th scope="col">Conteúdo</th><th scope="col">Obrigatório</th></tr></thead>
<tbody>
<tr><th scope="row">.shp</th><td>A geometria: pontos, linhas ou polígonos</td><td>Sim</td></tr>
<tr><th scope="row">.shx</th><td>O índice que liga as geometrias</td><td>Sim</td></tr>
<tr><th scope="row">.dbf</th><td>A tabela de atributos de cada feição</td><td>Sim</td></tr>
<tr><th scope="row">.prj</th><td>O sistema de coordenadas</td><td>Na prática, sim</td></tr>
<tr><th scope="row">.cpg</th><td>A codificação dos textos da tabela</td><td>Recomendado</td></tr>
</tbody></table></div>
<p>Os arquivos precisam ter o mesmo nome e ficar na mesma pasta. Para enviar, compacte todos num ZIP.</p>
</section>
<section id="abrir">
<h2>Como abrir</h2>
<ul>
<li><strong>QGIS</strong>, gratuito: arraste o .shp para a janela ou use Camada &gt; Adicionar camada vetorial. A tabela de atributos abre com o botão direito na camada.</li>
<li><strong>No navegador</strong>: carregue o ZIP no conversor da CONFENGE para ver a geometria e converter para GeoJSON sem instalar nada.</li>
<li><strong>Google Earth</strong>: aceita o shapefile em algumas versões, mas costuma ser mais simples converter para KML antes.</li>
</ul>
</section>
<section id="problemas">
<h2>Problemas comuns</h2>
<ul>
<li><strong>Não abre</strong>: faltou o .shx ou o .dbf, ou os nomes não batem.</li>
<li><strong>Abre no lugar errado do mapa</strong>: faltou o .prj, ou ele informa um sistema diferente do real. Descubra o sistema certo, em geral SIRGAS 2000 em UTM ou em graus, e defina na camada.</li>
<li><strong>Acentos trocados na tabela</strong>: a codificação do .dbf não é a esperada; o .cpg resolve.</li>
<li><strong>Nomes de campos cortados</strong>: o formato limita nomes de campo a 10 caracteres.</li>
</ul>
</section>
<section id="converter">
<h2>Converter para outros formatos</h2>
<p>O GeoJSON é um arquivo único, em texto, aceito por mapas web e bibliotecas JavaScript. O KML é o formato do Google Earth. O GeoPackage substitui o shapefile com vantagens: um arquivo só, sem limite de nome de campo. Ao converter, confira se a projeção foi transformada corretamente: o GeoJSON padrão usa latitude e longitude em WGS 84.</p>
</section>
""",
        "tools": tools_box(
            "Abra e converta o arquivo no",
            [("/ferramentas/converter-shp-geojson/", "conversor de SHP para GeoJSON"), ("/ferramentas/conversor-utm-sirgas-2000/", "confira coordenadas no conversor UTM")],
        ),
        "decision": decision(
            "Converta o seu shapefile",
            "Carregue o ZIP com .shp, .shx, .dbf e .prj e baixe o GeoJSON pronto para usar em mapas web.",
            "/ferramentas/converter-shp-geojson/", "Converter SHP para GeoJSON", "guia-shapefile-conversor",
            f'Para projetos que partem de bases geográficas, como loteamentos e redes, veja os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE.',
            "os seus dados geográficos",
        ),
        "aside": [("/conteudos/geojson-o-que-e/", "GeoJSON: o que é"), ("/conteudos/coordenadas-utm-o-que-sao/", "Coordenadas UTM")],
        "tool_backlinks": [("ferramentas/converter-shp-geojson/index.html", "Shapefile sem .prj ou com acentos trocados? Veja <a href=\"/conteudos/shapefile-como-abrir/\">os arquivos do shapefile e como abrir</a>.")],
    },
    {
        "slug": "geojson-o-que-e",
        "bridge": "projetos-infraestrutura",
        "theme": "Geoprocessamento",
        "stage": "durante",
        "title": "GeoJSON: o que é, estrutura e diferença do shapefile",
        "h1": "GeoJSON: o que é, como é a estrutura e quando usar no lugar do shapefile",
        "description": "Entenda o GeoJSON: Feature, FeatureCollection, tipos de geometria, ordem longitude e latitude e WGS 84. Veja um exemplo comentado e quando preferir shapefile ou GeoPackage.",
        "image": "/assets/tool-showcase/converter-shp-geojson.jpg",
        "image_alt": "Ilustração do conversor de SHP para GeoJSON da CONFENGE",
        "search": "geojson o que é formato estrutura feature featurecollection exemplo point polygon longitude latitude ordem wgs84 rfc 7946 diferença shapefile kml abrir geojson",
        "toc": [("conceito", "O que é"), ("estrutura", "A estrutura"), ("cuidados", "Cuidados"), ("comparar", "GeoJSON ou shapefile")],
        "body": """
<section id="conceito">
<h2>O que é o GeoJSON</h2>
<p>GeoJSON é um formato aberto, em texto JSON, para representar feições geográficas com seus atributos. Ele é especificado pela RFC 7946 e é o formato nativo da maioria dos mapas web. Como é texto, pode ser aberto num editor, versionado no Git e lido por qualquer linguagem de programação.</p>
</section>
<section id="estrutura">
<h2>A estrutura</h2>
<p>Um arquivo típico é uma <strong>FeatureCollection</strong>, com uma lista de <strong>Features</strong>. Cada Feature tem uma <strong>geometry</strong> e um objeto <strong>properties</strong> com os atributos.</p>
<pre><code>{
  "type": "FeatureCollection",
  "features": [{
    "type": "Feature",
    "geometry": {
      "type": "Point",
      "coordinates": [-48.5480, -27.5949]
    },
    "properties": {"nome": "Ponto de exemplo"}
  }]
}</code></pre>
<p>Os tipos de geometria são Point, LineString, Polygon e as versões Multi de cada um, além de GeometryCollection. Num Polygon, o primeiro anel é o contorno externo e os demais são furos; cada anel termina no mesmo ponto em que começa.</p>
</section>
<section id="cuidados">
<h2>Cuidados que evitam erro</h2>
<ul>
<li><strong>Ordem das coordenadas</strong>: longitude primeiro, latitude depois. Inverter coloca o ponto em outro continente.</li>
<li><strong>Sistema de coordenadas</strong>: a RFC 7946 usa WGS 84 em graus decimais. Coordenadas UTM em metros precisam ser convertidas antes.</li>
<li><strong>Tamanho</strong>: por ser texto, o arquivo fica grande com muitas feições detalhadas. Simplifique a geometria ou use formatos binários quando passar de dezenas de megabytes.</li>
</ul>
</section>
<section id="comparar">
<h2>GeoJSON, shapefile ou GeoPackage</h2>
<p>Use GeoJSON para mapas web, APIs e troca rápida de dados. Use GeoPackage para bases grandes ou com várias camadas no QGIS. O shapefile continua comum na troca com órgãos públicos e programas antigos, mas tem limitações de nomes de campos e de arquivos separados. O guia <a href="/conteudos/shapefile-como-abrir/">shapefile: como abrir</a> explica os arquivos dele.</p>
</section>
""",
        "tools": tools_box(
            "Gere o GeoJSON a partir de um shapefile no",
            [("/ferramentas/converter-shp-geojson/", "conversor de SHP para GeoJSON")],
        ),
        "decision": decision(
            "Converta o seu shapefile para GeoJSON",
            "Carregue o ZIP do shapefile e baixe o GeoJSON em WGS 84, pronto para mapas web.",
            "/ferramentas/converter-shp-geojson/", "Converter para GeoJSON", "guia-geojson-conversor",
            f'Para projetos que usam bases geográficas, veja os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE.',
            "os seus dados geográficos",
        ),
        "aside": [("/conteudos/shapefile-como-abrir/", "Shapefile: como abrir"), ("/conteudos/coordenadas-utm-o-que-sao/", "Coordenadas UTM")],
        "tool_backlinks": [],
    },
    {
        "slug": "arquivo-step-como-abrir",
        "bridge": "terceirizacao-projetos-engenharia",
        "theme": "BIM e CAD",
        "stage": "durante",
        "title": "Arquivo STEP: o que é e como abrir .step e .stp",
        "h1": "Arquivo STEP (.step, .stp): o que é e como abrir sem programa pago",
        "description": "O STEP é o formato neutro de modelos 3D sólidos da ISO 10303. Veja como abrir .step e .stp no navegador ou no FreeCAD, a diferença para IGES e STL e como converter.",
        "image": "/assets/tool-showcase/visualizador-step-iges.jpg",
        "image_alt": "Ilustração do visualizador STEP e IGES da CONFENGE",
        "search": "arquivo step o que é como abrir arquivo stp step online grátis freecad iges diferença stl converter step para stl dwg ap214 ap242 visualizar modelo 3d",
        "toc": [("conceito", "O que é o STEP"), ("abrir", "Como abrir"), ("comparar", "STEP, IGES e STL"), ("converter", "Converter")],
        "body": """
<section id="conceito">
<h2>O que é o arquivo STEP</h2>
<p>STEP é o formato neutro de troca de modelos 3D definido pela norma ISO 10303. As extensões são .step e .stp. Ele guarda sólidos com geometria exata, por superfícies matemáticas, e é aceito por praticamente todos os programas de CAD mecânico. Fabricantes de equipamentos, esquadrias, estruturas metálicas e peças costumam fornecer os modelos em STEP para quem vai integrá-los num projeto.</p>
<p>Existem protocolos de aplicação: o AP203 e o AP214 são os mais antigos e difundidos; o AP242 acrescenta informações de fabricação, como tolerâncias e anotações 3D.</p>
</section>
<section id="abrir">
<h2>Como abrir</h2>
<ul>
<li><strong>No navegador</strong>: o visualizador STEP e IGES da CONFENGE abre o arquivo sem instalar nada, para girar, medir e conferir a peça.</li>
<li><strong>FreeCAD</strong>, gratuito: Arquivo &gt; Abrir, e o modelo vem como sólido editável.</li>
<li><strong>Programas de CAD mecânico</strong>, como SolidWorks, Inventor e Fusion, importam STEP diretamente.</li>
</ul>
</section>
<section id="comparar">
<h2>STEP, IGES e STL</h2>
<div class="table-scroll"><table>
<caption>Comparação entre formatos 3D de troca</caption>
<thead><tr><th scope="col">Formato</th><th scope="col">O que guarda</th><th scope="col">Uso típico</th></tr></thead>
<tbody>
<tr><th scope="row">STEP</th><td>Sólidos exatos, montagens, cores</td><td>Troca entre programas de CAD</td></tr>
<tr><th scope="row">IGES</th><td>Superfícies e curvas, formato mais antigo</td><td>Sistemas legados, superfícies complexas</td></tr>
<tr><th scope="row">STL</th><td>Malha de triângulos, sem geometria exata</td><td>Impressão 3D e visualização</td></tr>
</tbody></table></div>
</section>
<section id="converter">
<h2>Converter</h2>
<p>Para impressão 3D, exporte o STEP para STL no FreeCAD com uma malha suficientemente fina. Para um desenho 2D em DWG, gere as vistas no programa de CAD e exporte como DXF ou DWG. Para levar um equipamento a um modelo BIM, importe o STEP no programa BIM ou converta para IFC, mantendo só a geometria necessária para não pesar o modelo.</p>
</section>
""",
        "tools": tools_box(
            "Abra o arquivo no",
            [("/ferramentas/visualizador-step-iges/", "visualizador STEP, IGES e 3DM"), ("/cad/", "trabalhe as vistas 2D no editor de DWG online")],
        ),
        "decision": decision(
            "Abra o seu arquivo STEP",
            "Carregue o .step ou .stp e confira a peça no navegador, sem instalar programa.",
            "/ferramentas/visualizador-step-iges/", "Abrir arquivo STEP", "guia-step-visualizador",
            f'Para modelar, detalhar ou converter projetos em volume, a <a href="{TERC}">terceirização de projetos de engenharia</a> da CONFENGE entrega os arquivos no formato que você usa.',
            "os seus arquivos de projeto",
        ),
        "aside": [("/conteudos/arquivo-dxf-o-que-e/", "Arquivo DXF: o que é e como abrir"), ("/conteudos/ifc-para-dwg/", "IFC para DWG")],
        "tool_backlinks": [("ferramentas/visualizador-step-iges/index.html", "Dúvida entre STEP, IGES e STL? Veja <a href=\"/conteudos/arquivo-step-como-abrir/\">o que é o arquivo STEP e como abrir</a>.")],
    },
    {
        "slug": "arquivo-dxf-o-que-e",
        "bridge": "terceirizacao-projetos-engenharia",
        "theme": "BIM e CAD",
        "stage": "durante",
        "title": "Arquivo DXF: o que é, como abrir e diferença do DWG",
        "h1": "Arquivo DXF: o que é, como abrir e qual a diferença para o DWG",
        "description": "O DXF é o formato de troca de desenhos CAD. Veja a diferença para o DWG, como abrir no navegador sem AutoCAD, qual versão escolher e como resolver texto e escala errados.",
        "image": "/assets/tool-showcase/dwg.jpg",
        "image_alt": "Ilustração do editor de DWG online da CONFENGE",
        "search": "arquivo dxf o que é como abrir dxf online grátis sem autocad diferença dxf dwg converter dxf para dwg pdf versão r12 2018 corte a laser cnc escala texto",
        "toc": [("conceito", "O que é o DXF"), ("abrir", "Como abrir"), ("versao", "Qual versão"), ("problemas", "Problemas comuns")],
        "body": """
<section id="conceito">
<h2>O que é o DXF</h2>
<p>DXF, Drawing Exchange Format, é o formato criado pela Autodesk para trocar desenhos entre programas de CAD. Ele descreve as mesmas entidades do DWG, como linhas, polilinhas, arcos, textos, cotas, blocos e camadas, mas com especificação pública, o que permite que muitos programas leiam e gravem. Pode ser texto ou binário; o mais comum é texto.</p>
<p>O DWG é o formato nativo do AutoCAD, mais compacto. Na prática, DXF é o formato de troca e DWG o de trabalho. Máquinas de corte a laser, plasma e CNC costumam pedir DXF.</p>
</section>
<section id="abrir">
<h2>Como abrir</h2>
<ul>
<li><strong>No navegador</strong>: o editor de DWG online da CONFENGE abre DXF e DWG, permite editar e salvar em DWG ou DXF.</li>
<li><strong>LibreCAD e QCAD</strong>, gratuitos, abrem e editam DXF 2D.</li>
<li><strong>Inkscape</strong> abre DXF simples para uso gráfico.</li>
<li>Programas de CAD comerciais abrem DXF diretamente.</li>
</ul>
</section>
<section id="versao">
<h2>Qual versão escolher</h2>
<p>O DXF tem versões ligadas às do AutoCAD: R12, 2000, 2004, 2007, 2010, 2013, 2018. Para máquinas de corte e programas antigos, a versão R12 é a mais compatível, embora simplifique polilinhas e outros objetos. Para troca entre escritórios, use a versão que o destinatário informar, em geral 2013 ou 2018.</p>
</section>
<section id="problemas">
<h2>Problemas comuns</h2>
<ul>
<li><strong>Desenho minúsculo ou enorme</strong>: unidade diferente da esperada, milímetros contra metros. O guia <a href="/cad/guias/escala-e-unidade-do-dwg/">escala e unidade do DWG</a> mostra a conferência.</li>
<li><strong>Textos com fonte trocada</strong>: a fonte SHX ou TrueType não existe no computador que abriu.</li>
<li><strong>Tela vazia</strong>: o desenho está longe da origem; use o comando de zoom para mostrar tudo.</li>
<li><strong>Linhas que não fecham no corte a laser</strong>: polilinhas abertas ou duplicadas; feche os contornos e remova sobreposições.</li>
</ul>
</section>
""",
        "tools": tools_box(
            "Abra e edite o desenho no",
            [("/cad/", "editor de DWG e DXF online"), ("/ferramentas/quantitativos-dxf/", "tire áreas e comprimentos com os quantitativos DXF")],
        ),
        "decision": decision(
            "Abra o seu DXF no navegador",
            "Carregue o arquivo, confira camadas e medidas e salve em DWG ou DXF na versão que você precisa.",
            "/cad/", "Abrir o editor de DWG e DXF", "guia-dxf-editor",
            f'Para desenhar, converter ou padronizar pranchas em volume, a <a href="{TERC}">terceirização de projetos de engenharia</a> da CONFENGE trabalha no seu padrão de entrega.',
            "os seus desenhos",
        ),
        "aside": [("/cad/guias/escala-e-unidade-do-dwg/", "Escala e unidade do DWG"), ("/conteudos/arquivo-step-como-abrir/", "Arquivo STEP: como abrir")],
        "tool_backlinks": [("ferramentas/quantitativos-dxf/index.html", "Dúvida sobre versões e unidades? Veja <a href=\"/conteudos/arquivo-dxf-o-que-e/\">o que é o arquivo DXF e como abrir</a>.")],
    },
    {
        "slug": "corte-e-aterro-calculo",
        "bridge": "projetos-infraestrutura",
        "theme": "Terraplenagem",
        "stage": "antes",
        "title": "Corte e aterro: como calcular o volume de terraplenagem",
        "search_title": "Corte e aterro: como calcular o volume de terraplenagem",
        "h1": "Corte e aterro: como calcular o volume de terraplenagem, com exemplo",
        "description": "Calcule volumes de corte e aterro pelo método das seções médias, considere empolamento e compactação, e veja quantos caminhões a obra precisa. Exemplo com seções a cada 20 m.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de cálculo de corte e aterro",
        "search": "corte e aterro como calcular volume terraplenagem método das seções médias área média empolamento fator de contração compactação caminhões m3 terreno nivelamento lote",
        "toc": [("metodo", "Método das seções médias"), ("exemplo", "Exemplo"), ("empolamento", "Empolamento e compactação"), ("lote", "Em um lote")],
        "body": """
<section id="metodo">
<h2>Método das seções médias</h2>
<p>Em obras lineares, como vias e plataformas, o terreno é cortado por seções transversais a intervalos regulares. Em cada seção, mede-se a área de corte e a de aterro entre o terreno natural e o greide de projeto. O volume entre duas seções é a média das áreas vezes a distância: V = (A1 + A2) ÷ 2 × L.</p>
</section>
<section id="exemplo">
<h2>Exemplo</h2>
<div class="table-scroll"><table>
<caption>Volumes de corte entre seções a cada 20 m</caption>
<thead><tr><th scope="col">Estaca</th><th scope="col">Área de corte (m²)</th><th scope="col">Volume até a seção anterior (m³)</th></tr></thead>
<tbody>
<tr><th scope="row">0</th><td>12,0</td><td></td></tr>
<tr><th scope="row">1</th><td>18,0</td><td>(12 + 18) ÷ 2 × 20 = 300</td></tr>
<tr><th scope="row">2</th><td>15,0</td><td>(18 + 15) ÷ 2 × 20 = 330</td></tr>
<tr><th scope="row">3</th><td>6,0</td><td>(15 + 6) ÷ 2 × 20 = 210</td></tr>
<tr><th scope="row">Total</th><td></td><td>840</td></tr>
</tbody></table></div>
<p>O mesmo cálculo é feito para o aterro. A diferença entre os dois, corrigida pelos fatores de solo, diz se sobra material para bota-fora ou se falta e é preciso trazer de jazida.</p>
</section>
<section id="empolamento">
<h2>Empolamento e compactação</h2>
<p>O solo muda de volume conforme o estado. No corte, ele é medido no estado natural. Escavado, ele se solta e ocupa mais volume; é o empolamento, que define quantos caminhões são necessários. Compactado no aterro, ocupa menos do que no estado natural. Os fatores dependem do solo e devem vir de ensaio ou de referências do tipo de material. Com empolamento ilustrativo de 25%, os 840 m³ do exemplo viram 1.050 m³ soltos, ou 88 viagens de caminhão de 12 m³.</p>
</section>
<section id="lote">
<h2>Em um lote</h2>
<p>Em lotes, o cálculo costuma ser feito por malha: divide-se o terreno em quadrados, mede-se o desnível entre o terreno e a cota do platô em cada vértice e soma-se o volume de cada prisma. Escolher a cota do platô que equilibra corte e aterro reduz o transporte de terra, que é a parte mais cara da terraplenagem. Taludes e muros de arrimo entram no cálculo quando o lote tem divisas em desnível.</p>
</section>
""",
        "tools": tools_box(
            "Calcule o volume entre seções na",
            [("/ferramentas/planilhas/corte-aterro-secoes/", "planilha de volume entre duas seções"), ("/ferramentas/planilhas/aterro-compactado/", "calcule o material para aterro compactado")],
        ),
        "decision": decision(
            "Calcule a terraplenagem do seu terreno",
            "Lance as áreas das seções e as distâncias e veja os volumes de corte e aterro, com empolamento.",
            "/ferramentas/planilhas/corte-aterro-secoes/", "Calcular corte e aterro", "guia-corte-aterro-planilha",
            f'Os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE incluem terraplenagem, drenagem e vias, com levantamento de quantidades.',
            "a terraplenagem da sua obra",
        ),
        "aside": [("/conteudos/declividade-terreno-calculo/", "Como calcular a declividade do terreno"), ("/conteudos/muro-de-arrimo-calculo/", "Muro de arrimo: cálculo do empuxo")],
        "tool_backlinks": [],
    },
    {
        "slug": "declividade-terreno-calculo",
        "bridge": "projetos-infraestrutura",
        "theme": "Terraplenagem",
        "stage": "antes",
        "title": "Declividade do terreno: fórmula e cálculo em % e em graus",
        "search_title": "Declividade do terreno: fórmula e cálculo em % e em graus",
        "h1": "Como calcular a declividade do terreno em porcentagem e em graus",
        "description": "A fórmula da declividade do terreno com exemplo resolvido, a tabela de % para graus e os limites para rampa, esgoto e parcelamento do solo.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "CONFENGE: guia de cálculo de declividade",
        "search": "declividade como calcular porcentagem graus terreno inclinação rampa nbr 9050 8,33% esgoto 1% 2% lei 6766 30% declividade de lote converter graus em porcentagem",
        "toc": [("formula", "A fórmula"), ("graus", "Porcentagem e graus"), ("limites", "Limites usuais"), ("campo", "Medir no campo")],
        "body": """
<section id="formula">
<h2>A fórmula</h2>
<p>Declividade = desnível ÷ distância horizontal × 100, em porcentagem. Um terreno que sobe 3 m em 25 m de distância horizontal tem declividade de 3 ÷ 25 × 100 = <strong>12%</strong>. Use a distância horizontal, não a medida ao longo da rampa: em declividades pequenas a diferença é mínima, mas em terrenos íngremes ela pesa.</p>
</section>
<section id="graus">
<h2>Porcentagem e graus</h2>
<p>Para converter, use o arco tangente: ângulo = arctan(declividade ÷ 100). Uma declividade de 100% corresponde a 45°, não a 90°.</p>
<div class="table-scroll"><table>
<caption>Conversão entre porcentagem e graus</caption>
<thead><tr><th scope="col">Porcentagem</th><th scope="col">Graus</th></tr></thead>
<tbody>
<tr><th scope="row">1%</th><td>0,57°</td></tr>
<tr><th scope="row">8,33%</th><td>4,76°</td></tr>
<tr><th scope="row">12%</th><td>6,84°</td></tr>
<tr><th scope="row">30%</th><td>16,70°</td></tr>
<tr><th scope="row">100%</th><td>45,00°</td></tr>
</tbody></table></div>
</section>
<section id="limites">
<h2>Limites usuais</h2>
<ul>
<li><strong>Rampas acessíveis</strong>: a NBR 9050 limita a inclinação a 8,33%, ou 1:12, com valores menores conforme o desnível e o número de segmentos.</li>
<li><strong>Esgoto predial</strong>: a NBR 8160 pede declividade mínima de 2% para tubulações de diâmetro até 75 mm e de 1% para 100 mm ou mais.</li>
<li><strong>Parcelamento do solo</strong>: a Lei 6.766/1979 não permite parcelamento em terrenos com declividade igual ou superior a 30%, salvo se atendidas exigências específicas das autoridades competentes.</li>
<li><strong>Calhas e pisos externos</strong>: precisam de caimento para não empoçar, conforme o material.</li>
</ul>
</section>
<section id="campo">
<h2>Como medir no campo</h2>
<p>Com uma mangueira de nível, uma trena e duas estacas, meça o desnível entre dois pontos e a distância horizontal entre eles. Para o lote inteiro, um levantamento planialtimétrico dá as curvas de nível e a declividade de cada trecho, base para decidir platôs, cortes, aterros e muros.</p>
</section>
""",
        "tools": tools_box(
            "Faça a conta na",
            [("/ferramentas/planilhas/topografia-declividade/", "planilha de declividade e desnível de traçado")],
        ),
        "decision": decision(
            "Calcule a declividade do seu traçado",
            "Informe cotas e distâncias e veja a declividade de cada trecho e o desnível acumulado.",
            "/ferramentas/planilhas/topografia-declividade/", "Calcular a declividade", "guia-declividade-planilha",
            f'Para terrenos em desnível, os <a href="{INFRA}">projetos de infraestrutura</a> da CONFENGE tratam terraplenagem, drenagem e contenções.',
            "o seu terreno",
        ),
        "aside": [("/conteudos/corte-e-aterro-calculo/", "Corte e aterro: volume de terraplenagem"), ("/conteudos/muro-de-arrimo-calculo/", "Muro de arrimo")],
        "tool_backlinks": [],
    },
]
