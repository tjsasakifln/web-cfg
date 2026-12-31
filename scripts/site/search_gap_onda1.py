"""Onda 1: patologias, vistorias, inspeção predial e laudos.

Demanda: autocomplete Google pt-BR (trinca, umidade, infiltração, vício
construtivo, piso soltando, vistoria de entrega, laudo de vistoria, NBR 16747,
laudo técnico). Ver docs/campaigns/2026-12-05-paginas-lacunas-busca.md.
"""

from __future__ import annotations

from search_gap_common import cta, tools_box, whatsapp_line

IMG_VISTORIA = "/assets/tool-showcase/relatorio-fotografico-vistoria.jpg"
ALT_VISTORIA = "Ilustração do relatório fotográfico de vistoria da CONFENGE"
INSPECAO = "/inspecao-diagnostico-edificacoes/"
CONDOMINIOS = "/engenharia-condominios/"
PERICIA = "/assistencia-tecnica-pericial-engenharia/"

FOTO_TOOL = tools_box(
    "Registre cada ponto com foto, local e data no",
    [("/ferramentas/relatorio-fotografico-vistoria/", "relatório fotográfico de vistoria")],
    ", que gera o PDF para anexar à comunicação",
)


def decision_inspecao(heading: str, text: str, cta_id: str, subject: str, extra: str = "") -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(INSPECAO, 'Solicitar inspeção e diagnóstico', cta_id, primary=True)}</p>
<p>A <a href="{INSPECAO}">inspeção e diagnóstico de edificações</a> da CONFENGE vai da vistoria ao laudo, com a causa provável, o reparo indicado e a ordem de prioridade. {extra}{whatsapp_line(subject)}</p>
"""


GUIDES = [
    {
        "slug": "trinca-na-parede",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "durante",
        "title": "Trinca na parede: tipos, causas e quando se preocupar",
        "h1": "Trinca na parede: como ler o desenho e saber quando se preocupar",
        "description": "Trinca a 45° no canto da janela, horizontal no topo ou junto ao pilar? Veja o que cada desenho indica, como monitorar e quando chamar um engenheiro.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "trinca na parede rachadura fissura causas tipos 45 graus janela horizontal recalque fundação é perigoso como resolver monitorar selo de gesso fissurômetro",
        "toc": [("tamanho", "Fissura, trinca ou rachadura"), ("desenho", "O que o desenho indica"), ("alerta", "Sinais de alerta"), ("monitorar", "Como monitorar"), ("reparo", "Antes de reparar")],
        "body": """
<section id="tamanho">
<h2>Fissura, trinca ou rachadura: a abertura dá a primeira pista</h2>
<p>Na prática de inspeção, as aberturas costumam ser separadas assim: <strong>fissura</strong> até cerca de 0,5 mm, fina como um fio de cabelo; <strong>trinca</strong> de 0,5 a 1,5 mm; <strong>rachadura</strong> acima disso, quando já passa luz ou vento. A classificação é usual, não normativa, mas ajuda a comunicar o problema. Mais importante que o nome é saber se a abertura está parada ou crescendo e em que elemento ela aparece: no reboco, na alvenaria ou na estrutura.</p>
<p>Um fissurômetro, régua transparente com traços de espessura conhecida, mede a abertura em segundos. Encoste a régua na fissura e anote o traço que coincide com ela.</p>
</section>
<section id="desenho">
<h2>O desenho da trinca indica a causa provável</h2>
<div class="table-scroll"><table>
<caption>Padrões frequentes de trincas em paredes de alvenaria</caption>
<thead><tr><th scope="col">Desenho</th><th scope="col">Onde aparece</th><th scope="col">Causa provável</th></tr></thead>
<tbody>
<tr><th scope="row">Inclinada a 45°</th><td>Cantos de janelas e portas</td><td>Concentração de tensões por falta ou insuficiência de verga e contraverga</td></tr>
<tr><th scope="row">Horizontal</th><td>Topo da parede, junto à laje</td><td>Dilatação térmica da laje de cobertura, que empurra a alvenaria</td></tr>
<tr><th scope="row">De cima a baixo</th><td>Encontro de parede com pilar</td><td>Falta de amarração ou de tela entre alvenaria e estrutura</td></tr>
<tr><th scope="row">Inclinada, em escada</th><td>Paredes térreas, rumo a um canto</td><td>Recalque diferencial da fundação: o lado mais baixo é o que afundou</td></tr>
<tr><th scope="row">Mapeada, em rede</th><td>Só no reboco</td><td>Retração da argamassa, em geral sem efeito estrutural</td></tr>
<tr><th scope="row">Horizontal na base</th><td>Junto ao piso, com umidade</td><td>Expansão por umidade ou movimentação do contrapiso</td></tr>
</tbody></table></div>
<p>O desenho é uma hipótese. A confirmação vem da combinação com outros sinais: se a trinca atravessa a parede, se aparece nos dois lados, se coincide com a posição de uma viga ou de um pilar e se piora em determinadas estações.</p>
</section>
<section id="alerta">
<h2>Sinais de que a trinca precisa de engenheiro agora</h2>
<ul>
<li>A abertura aumenta de uma semana para outra.</li>
<li>Portas e janelas começaram a emperrar ou a raspar no batente.</li>
<li>A trinca aparece em viga, pilar ou laje, ou acompanha a armadura com manchas de ferrugem.</li>
<li>O piso ficou desnivelado ou a parede saiu do prumo.</li>
<li>Há estalos, queda de reboco ou trincas em várias paredes ao mesmo tempo, especialmente depois de uma obra vizinha, de escavação ou de vazamento prolongado.</li>
</ul>
<p>Nesses casos, a causa pode estar na fundação ou na estrutura, e o reparo superficial esconde o problema enquanto ele evolui.</p>
</section>
<section id="monitorar">
<h2>Como monitorar uma trinca em casa</h2>
<p>Marque as extremidades da trinca a lápis com a data. Meça a abertura no ponto mais largo e fotografe com uma régua ao lado, sempre do mesmo ângulo. Repita a cada quinze dias por dois ou três meses. Um selo de gesso, uma faixa fina aplicada sobre a trinca, também funciona: se ele trincar, houve movimento.</p>
<p>Se a trinca não muda depois de algumas medições, a causa provável já se estabilizou, como na retração de uma obra nova. Se ela cresce, o registro datado vira a base do laudo e da conversa com construtora, condomínio ou vizinho.</p>
</section>
<section id="reparo">
<h2>Antes de reparar, trate a causa</h2>
<p>Fechar a trinca com massa sem tratar a causa faz ela voltar no mesmo lugar. Trincas de retração e de amarração costumam ser tratadas com abertura em V, tela de poliéster ou metálica e argamassa flexível. Trincas de recalque exigem investigar a fundação primeiro. Trincas térmicas no topo pedem junta ou desvinculação entre laje e parede. A escolha do reparo depende do diagnóstico, por isso ele vem antes do orçamento da obra.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Descubra a causa da trinca antes do reparo",
            "Envie fotos da trinca com uma régua ao lado, a localização na planta e há quanto tempo ela apareceu. Com isso a vistoria já começa pelas hipóteses certas.",
            "guia-trinca-inspecao",
            "a trinca do seu imóvel",
            f'Se a trinca apareceu depois de uma obra vizinha ou virou disputa, a <a href="{PERICIA}">assistência técnica pericial</a> organiza a prova. ',
        ),
        "aside": [("/conteudos/umidade-na-parede/", "Umidade na parede: como achar a causa"), ("/conteudos/patologias-construcao-civil/", "Patologias mais comuns na construção")],
        "tool_backlinks": [],
    },
    {
        "slug": "umidade-na-parede",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "durante",
        "title": "Umidade na parede: como achar a causa antes de pintar",
        "h1": "Umidade na parede: como descobrir a causa antes de pintar de novo",
        "description": "Mancha no rodapé, mofo no canto ou parede molhada depois da chuva? Veja os quatro tipos de umidade, os testes simples para separar cada um e o reparo certo.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "umidade na parede mofo bolor mancha rodapé salitre eflorescência infiltração condensação vazamento umidade ascendente como resolver tinta descascando",
        "toc": [("tipos", "Os quatro tipos"), ("testes", "Testes para separar"), ("reparo", "O reparo de cada um"), ("erros", "Erros comuns")],
        "body": """
<section id="tipos">
<h2>Quatro origens diferentes para a mesma mancha</h2>
<div class="table-scroll"><table>
<caption>Como cada tipo de umidade costuma aparecer</caption>
<thead><tr><th scope="col">Tipo</th><th scope="col">Onde e quando aparece</th><th scope="col">Sinais típicos</th></tr></thead>
<tbody>
<tr><th scope="row">Ascensional</th><td>Do piso para cima, até cerca de 1 m, o ano todo</td><td>Faixa horizontal no rodapé, salitre branco, reboco esfarelando</td></tr>
<tr><th scope="row">Infiltração de chuva</th><td>Fachadas, platibandas, encontro com janelas, depois de chuva com vento</td><td>Mancha que cresce e seca conforme o tempo</td></tr>
<tr><th scope="row">Vazamento</th><td>Perto de banheiros, cozinhas e prumadas, com ou sem chuva</td><td>Mancha que não seca, conta de água mais alta</td></tr>
<tr><th scope="row">Condensação</th><td>Cantos frios, atrás de móveis, banheiros sem ventilação, no inverno</td><td>Mofo preto pontilhado, vidros embaçados pela manhã</td></tr>
</tbody></table></div>
</section>
<section id="testes">
<h2>Testes simples para separar as causas</h2>
<ol>
<li><strong>Hidrômetro parado</strong>: feche todas as torneiras e observe o relógio do hidrômetro por 30 minutos. Se ele girar, há vazamento na rede depois do medidor.</li>
<li><strong>Relação com a chuva</strong>: fotografe a mancha antes e depois de uma chuva forte. Se ela cresce, a origem é externa: fachada, rufo, calha ou caixilho.</li>
<li><strong>Altura da mancha</strong>: faixa uniforme junto ao piso, nas paredes térreas, aponta para umidade que sobe do solo pela falta de impermeabilização da viga baldrame.</li>
<li><strong>Papel-alumínio</strong>: cole um quadrado de 30 cm de alumínio vedado com fita na parede por 48 horas. Água na face de fora do alumínio indica condensação do ar do ambiente. Água na face voltada para a parede indica umidade vinda de dentro da alvenaria.</li>
</ol>
<p>Para confirmar a condensação, compare a temperatura da superfície da parede com o ponto de orvalho do ar do ambiente. Se a parede está mais fria que o ponto de orvalho, o vapor condensa nela.</p>
</section>
<section id="reparo">
<h2>Cada origem pede um reparo diferente</h2>
<ul>
<li><strong>Ascensional</strong>: corte da umidade na base, por injeção de produto hidrofugante ou por barreira física, seguido de reboco novo com argamassa adequada. Tinta impermeável sozinha empurra a umidade para mais alto.</li>
<li><strong>Infiltração de chuva</strong>: revisão de rufos, calhas, juntas de esquadrias e fissuras da fachada, e depois a pintura ou o revestimento com proteção hidrofugante.</li>
<li><strong>Vazamento</strong>: localizar o trecho com teste de pressão ou geofone, trocar a peça e só então refazer o acabamento.</li>
<li><strong>Condensação</strong>: ventilação, exaustão no banheiro, afastar móveis da parede fria e, quando a parede é muito fria, melhorar o isolamento térmico.</li>
</ul>
</section>
<section id="erros">
<h2>Erros que fazem a mancha voltar</h2>
<p>Pintar com tinta antimofo sem eliminar a origem, raspar só o reboco solto, aplicar impermeabilizante pelo lado de dentro sem tratar a entrada da água e fechar a parede ainda úmida. A alvenaria precisa secar antes do acabamento, o que pode levar semanas. Registre fotos datadas da mancha: se a origem estiver no vizinho ou em área comum do condomínio, o registro sustenta o pedido de reparo.</p>
</section>
""",
        "tools": tools_box(
            "Confira o ponto de orvalho do ambiente na",
            [("/ferramentas/calculadora-psicrometrica/", "calculadora psicrométrica e de condensação"), ("/ferramentas/relatorio-fotografico-vistoria/", "registre a evolução da mancha no relatório fotográfico")],
        ),
        "decision": decision_inspecao(
            "Encontre a origem da umidade antes da obra",
            "Uma vistoria com medidor de umidade, termografia ou teste de estanqueidade separa as origens e evita gastar duas vezes no reparo.",
            "guia-umidade-inspecao",
            "a umidade do seu imóvel",
            f'Em prédios, a <a href="{CONDOMINIOS}">engenharia para condomínios</a> investiga fachadas, coberturas e prumadas. ',
        ),
        "aside": [("/conteudos/infiltracao-apartamento-vizinho/", "Infiltração vinda do vizinho de cima"), ("/conteudos/trinca-na-parede/", "Trinca na parede: o que o desenho indica")],
        "tool_backlinks": [("ferramentas/calculadora-psicrometrica/index.html", "Mofo na parede fria? Veja <a href=\"/conteudos/umidade-na-parede/\">como separar condensação, infiltração e vazamento</a>.")],
    },
    {
        "slug": "infiltracao-apartamento-vizinho",
        "bridge": "engenharia-condominios",
        "theme": "Patologias e inspeção",
        "stage": "durante",
        "title": "Infiltração do apartamento de cima: quem paga e como provar",
        "search_title": "Infiltração do apartamento de cima: quem paga e como provar",
        "h1": "Infiltração vinda do apartamento de cima: quem paga e como provar",
        "description": "Mancha no teto do banheiro vinda do vizinho? Veja como localizar a origem, quando o condomínio responde, como registrar a prova e o que pedir no laudo.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "infiltração apartamento de cima vizinho quem paga condomínio teto banheiro mancha responsabilidade laudo de infiltração vazamento prumada como provar",
        "toc": [("origem", "A origem define quem paga"), ("passos", "Passo a passo"), ("prova", "Como registrar a prova"), ("laudo", "O que o laudo responde")],
        "body": """
<section id="origem">
<h2>A origem da água define quem paga</h2>
<p>A regra prática é simples: responde pelo reparo quem tem a guarda da instalação que vazou. Se a água sai do ralo, do box, do rejunte ou do ramal de água da unidade de cima, o proprietário daquela unidade responde pelo conserto e pelos danos na sua. Se a origem está em área comum, como a prumada de esgoto, a coluna de água, a cobertura ou a fachada, quem responde é o condomínio.</p>
<p>O Código Civil dá a base: o art. 1.277 protege o vizinho contra interferências prejudiciais à segurança e ao sossego vindas da propriedade ao lado, e o art. 927 obriga quem causa dano a repará-lo. A convenção do condomínio costuma detalhar o que é área comum e o que é privativo.</p>
</section>
<section id="passos">
<h2>Passo a passo para resolver</h2>
<ol>
<li>Fotografe a mancha com data e meça o tamanho. Repita depois de banhos no andar de cima e depois de chuvas.</li>
<li>Comunique o vizinho e o síndico por escrito, com as fotos. O registro escrito marca a data em que o problema foi informado.</li>
<li>Peça acesso à unidade de cima para um teste. O teste de estanqueidade enche o box ou o ralo com lâmina d'água por algumas horas e observa o teto de baixo. O teste de pressão na tubulação localiza vazamentos na rede.</li>
<li>Com a origem localizada, combine o reparo na fonte primeiro e o acabamento depois que o teto secar.</li>
</ol>
</section>
<section id="prova">
<h2>Como registrar a prova</h2>
<p>Guarde fotos datadas, as mensagens enviadas, o resultado dos testes e os orçamentos do reparo. Se o vizinho não permite o acesso ou nega a origem, a prova técnica passa a ser um laudo de engenheiro, que pode ser produzido antes de qualquer processo. O Código de Processo Civil admite a produção antecipada de prova quando ela pode facilitar um acordo.</p>
</section>
<section id="laudo">
<h2>O que o laudo de infiltração responde</h2>
<ul>
<li>Onde a água entra e por qual caminho chega ao seu teto.</li>
<li>Se a origem é privativa ou de área comum.</li>
<li>Quais danos foram causados: forro, pintura, gesso, elétrica, móveis.</li>
<li>Qual reparo resolve a origem e qual reparo recupera os danos, com a sequência.</li>
</ul>
<p>Com isso, o síndico e os vizinhos discutem um fato documentado, não uma suspeita, e o acordo costuma sair sem processo.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": f"""
<h2>Localize a origem com um laudo</h2>
<p>A vistoria visita as duas unidades, faz os testes de estanqueidade e entrega o laudo com a origem, a responsabilidade técnica e o reparo indicado.</p>
<p>{cta(CONDOMINIOS, 'Solicitar vistoria de infiltração', 'guia-infiltracao-condominio', primary=True)}</p>
<p>A <a href="{CONDOMINIOS}">engenharia para condomínios</a> atende síndicos e administradoras quando a origem está na área comum. Se a disputa já está em processo, a <a href="{PERICIA}">assistência técnica pericial</a> acompanha a perícia. {whatsapp_line('a infiltração do seu apartamento')}</p>
""",
        "aside": [("/conteudos/umidade-na-parede/", "Como separar os tipos de umidade"), ("/conteudos/pericia-engenharia-condominio/", "Perícia de engenharia em condomínio")],
        "tool_backlinks": [],
    },
    {
        "slug": "vicio-construtivo-prazos",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "conflito",
        "title": "Vício construtivo: o que é e prazos para reclamar",
        "search_title": "Vício construtivo: o que é e prazos para reclamar",
        "h1": "Vício construtivo: o que é, prazos de garantia e como reclamar",
        "description": "90 dias, 5 anos ou 10 anos? Compare os prazos legais, entenda a diferença entre vício aparente e oculto e saiba como documentar o defeito.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "vício construtivo vicio oculto aparente prazo garantia construtora 5 anos 90 dias cdc art 618 código civil nbr 15575 imóvel novo defeito construção como reclamar",
        "toc": [("conceito", "Vício aparente e oculto"), ("prazos", "Os prazos"), ("documentar", "Como documentar"), ("reclamar", "Como reclamar")],
        "body": """
<section id="conceito">
<h2>Vício aparente, vício oculto e defeito que compromete a segurança</h2>
<p>Vício construtivo é a falha de projeto, de material ou de execução que torna o imóvel impróprio ao uso ou diminui o seu valor. O <strong>vício aparente</strong> pode ser percebido numa vistoria comum: azulejo trincado, porta desalinhada, tomada sem energia. O <strong>vício oculto</strong> só se manifesta com o uso: infiltração que aparece no primeiro inverno, piso que estufa meses depois, trinca de recalque.</p>
<p>Quando o problema afeta a solidez e a segurança da obra, como fissuras estruturais, recalques e desplacamentos de fachada, entra também a responsabilidade do construtor prevista no art. 618 do Código Civil.</p>
</section>
<section id="prazos">
<h2>Os prazos que costumam ser discutidos</h2>
<div class="table-scroll"><table>
<caption>Prazos citados em reclamações de vícios construtivos</caption>
<thead><tr><th scope="col">Prazo</th><th scope="col">Base</th><th scope="col">Para quê</th></tr></thead>
<tbody>
<tr><th scope="row">90 dias</th><td>CDC, art. 26, II</td><td>Reclamar de vício em produto durável. No vício oculto, conta a partir de quando o defeito fica evidente (art. 26, § 3º)</td></tr>
<tr><th scope="row">5 anos</th><td>Código Civil, art. 618</td><td>Garantia do construtor pela solidez e segurança da obra</td></tr>
<tr><th scope="row">180 dias</th><td>Código Civil, art. 618, parágrafo único</td><td>Prazo para o dono da obra agir depois de aparecer o vício dentro dos 5 anos</td></tr>
<tr><th scope="row">10 anos</th><td>Código Civil, art. 205</td><td>Prazo geral aplicado pela jurisprudência do STJ à indenização por vícios construtivos</td></tr>
</tbody></table></div>
<p>A aplicação de cada prazo depende do pedido e do caso, e os tribunais ainda divergem em pontos importantes. Por isso, o conselho prático é não esperar: comunique o defeito por escrito assim que ele aparecer. Para o enquadramento jurídico do seu caso, consulte um advogado.</p>
<p>Além da lei, a NBR 15575, norma de desempenho de edificações habitacionais, traz prazos de garantia recomendados por sistema, e o manual de uso, operação e manutenção entregue pela construtora, elaborado conforme a NBR 14037, informa os prazos daquele empreendimento e as manutenções que o proprietário precisa fazer para mantê-los.</p>
</section>
<section id="documentar">
<h2>Como documentar o vício</h2>
<ol>
<li>Fotografe com data, localização e uma régua quando houver fissura ou desnível.</li>
<li>Guarde o manual do proprietário, o termo de vistoria de entrega e as comunicações com a construtora.</li>
<li>Registre se as manutenções do manual foram feitas. A falta de manutenção é o primeiro argumento usado para negar o reparo.</li>
<li>Para defeitos técnicos ou recorrentes, um laudo de engenheiro identifica a causa, separa falha construtiva de falha de uso e indica o reparo.</li>
</ol>
</section>
<section id="reclamar">
<h2>Como reclamar com a construtora</h2>
<p>Abra o chamado de assistência técnica pelo canal indicado no manual e guarde o protocolo. Descreva o defeito, a localização e a data em que apareceu, e anexe as fotos. Se o reparo não vier ou não resolver, envie notificação formal com o laudo. Em condomínio, vícios em áreas comuns são reclamados pelo síndico, com aprovação da assembleia quando a convenção exigir.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Prove a origem construtiva do defeito",
            "O laudo separa vício construtivo de desgaste e de falta de manutenção, que é exatamente o ponto que a construtora vai discutir.",
            "guia-vicio-construtivo-inspecao",
            "os defeitos do seu imóvel",
            f'Em ação judicial, a <a href="{PERICIA}">assistência técnica pericial</a> acompanha a perícia e formula os quesitos. ',
        ),
        "aside": [("/conteudos/vistoria-entrega-chaves-checklist/", "Checklist da vistoria de entrega de chaves"), ("/conteudos/pericia-engenharia-condominio/", "Perícia de engenharia em condomínio")],
        "tool_backlinks": [],
    },
    {
        "slug": "piso-ceramico-soltando",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "durante",
        "title": "Piso estufado: é perigoso? Causas e o que fazer",
        "h1": "Piso estufado ou soltando: se é perigoso, por que acontece e o que fazer",
        "description": "Piso cerâmico ou porcelanato estufou? Veja o risco imediato, o que fazer no mesmo dia, as causas mais comuns, o teste do som oco e como reparar sem o problema voltar.",
        "modified": "2026-12-21",
        "modified_label": "21 de dezembro de 2026",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "piso estufado é perigoso o que fazer como consertar piso levantou estourou piso cerâmico soltando estufando porcelanato estufou som oco desplacamento cerâmico causas junta de movimentação argamassa colante dupla colagem como consertar",
        "toc": [("perigo", "É perigoso?"), ("agora", "O que fazer agora"), ("causas", "Por que o piso solta"), ("teste", "O teste de percussão"), ("reparo", "Como reparar"), ("juntas", "Juntas de movimentação"), ("responsabilidade", "Execução ou uso")],
        "body": """
<section id="perigo">
<h2>Piso estufado é perigoso?</h2>
<p>O risco imediato é de <strong>corte e queda</strong>: a placa levantada pode quebrar de repente, com estalo, e deixar bordas afiadas. O estufamento, sozinho, costuma ser falha do revestimento e não indica que a laje vai cair.</p>
<p>A avaliação da estrutura passa a ser urgente quando o piso estufado aparece junto com outro sinal: trinca nova na laje, na viga ou na parede, porta que passou a emperrar, piso que afundou ou teto abaulado no andar de baixo. Nesse caso, afaste as pessoas do local e chame um engenheiro.</p>
</section>
<section id="agora">
<h2>O que fazer no mesmo dia</h2>
<ol>
<li>Isole a área e tire móveis pesados de cima das placas levantadas.</li>
<li>Não pise nem tente baixar a placa com peso ou martelo: ela está comprimida e pode estilhaçar.</li>
<li>Fotografe o conjunto e os detalhes, com data, antes de retirar qualquer peça.</li>
<li>Procure água: vazamento, umidade na parede próxima ou infiltração vinda do solo.</li>
<li>Marque as placas de som oco ao redor. A área solta costuma ser maior que a área levantada.</li>
<li>Em imóvel com garantia, avise a construtora por escrito antes de reparar e guarde algumas placas soltas, com a argamassa no verso.</li>
</ol>
</section>
<section id="causas">
<h2>Por que o piso estufa ou solta</h2>
<p>O desplacamento acontece quando as tensões entre a placa, a argamassa e a base superam a resistência da colagem. As causas mais comuns são:</p>
<ul>
<li><strong>Falta de juntas de movimentação</strong>: grandes áreas assentadas sem juntas, especialmente expostas ao sol, dilatam e empurram as placas para cima. É o caso típico do piso que estufa de uma vez numa tarde quente.</li>
<li><strong>Argamassa aplicada fora do tempo</strong>: a argamassa colante tem tempo em aberto. Espalhada em área grande demais, ela forma película antes da placa ser assentada, e a colagem fica falha.</li>
<li><strong>Preenchimento incompleto</strong>: placas grandes assentadas sem dupla colagem, com argamassa só na base ou só na placa, ficam com vazios no verso.</li>
<li><strong>Base inadequada</strong>: contrapiso fraco, empoeirado, úmido ou ainda em retração.</li>
<li><strong>Junta de assentamento estreita ou rejunte rígido</strong>, que não absorve a movimentação.</li>
<li><strong>Umidade constante</strong> vinda do solo ou de vazamento.</li>
</ul>
</section>
<section id="teste">
<h2>O teste de percussão mostra a área afetada</h2>
<p>Bata levemente em cada placa com um martelo de borracha ou com o cabo de uma chave de fenda. Som maciço indica placa aderida. Som oco ou cavo indica placa descolada, mesmo que ela ainda pareça firme. Marque com fita crepe as placas ocas e fotografe o mapa: ele mostra se o problema está concentrado numa faixa, junto às paredes ou espalhado pela área toda.</p>
<p>Vale olhar também o verso de uma placa solta. Se a argamassa ficou presa no contrapiso e a placa saiu lisa, a falha é de colagem na placa. Se a argamassa saiu junto com a placa, a falha está na base.</p>
</section>
<section id="reparo">
<h2>Como reparar sem repetir o problema</h2>
<p>Retire as placas ocas e uma faixa ao redor, limpe a base, corrija o contrapiso quando necessário e reassente com argamassa adequada ao tipo e ao tamanho da placa, com dupla colagem nas peças grandes. Abra ou refaça as juntas de movimentação no perímetro e nos encontros com pilares, soleiras e mudanças de piso, e preencha com selante flexível. Em área externa, siga a paginação de juntas indicada no projeto ou definida pelo engenheiro.</p>
</section>
<section id="juntas">
<h2>Quando o piso precisa de junta de movimentação</h2>
<p>A referência da NBR 13753 de 1996 é ter juntas em piso interno com mais de 32 m² ou com um lado acima de 8 m. Em piso externo, o limite cai para 20 m² ou 4 m, porque sol e chuva movimentam mais o revestimento. Uma sala de 5 × 9 m passa nos dois critérios: tem 45 m² e um lado de 9 m. Sem junta, a dilatação se acumula até soltar as placas do meio.</p>
<p>Os limites estão citados em <a href="https://app.periodikos.com.br/article/587657077f8c9d6e028b4626/pdf/ci-5-4-587657077f8c9d6e028b4626.pdf">artigo técnico da revista Cerâmica Industrial</a>. Confira a edição vigente da norma e o manual do fabricante antes de definir as juntas do reparo.</p>
</section>
<section id="responsabilidade">
<h2>Falha de execução ou de uso?</h2>
<p>Desplacamento em imóvel novo, sem impacto ou umidade externa, costuma indicar falha de execução ou de especificação e é tratado como vício construtivo. O laudo verifica as juntas, a espessura e o preenchimento da argamassa e a condição da base, e separa essas causas de dano por uso.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Saiba por que o piso soltou antes de trocar",
            "O mapa de percussão e a inspeção do verso das placas mostram a causa e a área que precisa ser refeita.",
            "guia-piso-soltando-inspecao",
            "o piso do seu imóvel",
        ),
        "aside": [("/conteudos/vicio-construtivo-prazos/", "Vício construtivo: prazos e como reclamar"), ("/conteudos/patologias-construcao-civil/", "Patologias mais comuns na construção")],
        "tool_backlinks": [],
    },
    {
        "slug": "patologias-construcao-civil",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "durante",
        "title": "Patologias na construção civil e como investigar",
        "h1": "Patologias na construção civil: as mais comuns e como investigar",
        "description": "Fissuras, umidade, corrosão de armaduras, eflorescência e desplacamentos: veja como cada patologia aparece, que ensaio confirma a causa e em que ordem tratar.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "patologias na construção civil patologia das construções mais comuns fissuras umidade corrosão de armadura carbonatação eflorescência desplacamento recalque diagnóstico ensaios",
        "toc": [("principais", "As patologias mais comuns"), ("metodo", "Como investigar"), ("ensaios", "Ensaios que confirmam"), ("ordem", "Em que ordem tratar")],
        "body": """
<section id="principais">
<h2>As patologias mais comuns e como reconhecê-las</h2>
<div class="table-scroll"><table>
<caption>Manifestações frequentes em edificações</caption>
<thead><tr><th scope="col">Patologia</th><th scope="col">Como aparece</th><th scope="col">Causas frequentes</th></tr></thead>
<tbody>
<tr><th scope="row">Fissuras e trincas</th><td>Aberturas em alvenaria, reboco ou concreto</td><td>Retração, variação térmica, falta de verga, recalque, sobrecarga</td></tr>
<tr><th scope="row">Umidade</th><td>Manchas, mofo, pintura descascando</td><td>Ascensão do solo, chuva, vazamento, condensação</td></tr>
<tr><th scope="row">Corrosão de armaduras</th><td>Manchas de ferrugem, concreto estufado ou desplacado</td><td>Cobrimento pequeno, carbonatação, cloretos em ambiente marinho</td></tr>
<tr><th scope="row">Eflorescência</th><td>Depósito branco na superfície</td><td>Água que dissolve sais da alvenaria ou do concreto e evapora na face</td></tr>
<tr><th scope="row">Desplacamento</th><td>Cerâmica ou reboco soltando, som oco</td><td>Falta de juntas, colagem falha, base inadequada</td></tr>
<tr><th scope="row">Recalque</th><td>Trincas inclinadas, portas emperradas, piso desnivelado</td><td>Solo compressível, fundação subdimensionada, vazamento sob a fundação</td></tr>
</tbody></table></div>
<p>Em cidades litorâneas como Florianópolis, a corrosão por cloretos merece atenção especial em fachadas, sacadas e estruturas expostas à névoa salina.</p>
</section>
<section id="metodo">
<h2>Como investigar: do sintoma à causa</h2>
<ol>
<li><strong>Anamnese</strong>: idade da edificação, histórico de reformas, quando o problema apareceu e se piora em alguma época.</li>
<li><strong>Vistoria</strong>: mapeamento das manifestações em planta, com fotos e medidas.</li>
<li><strong>Hipóteses</strong>: o padrão e a localização apontam as causas possíveis.</li>
<li><strong>Ensaios</strong>: confirmam ou descartam cada hipótese.</li>
<li><strong>Diagnóstico e prognóstico</strong>: a causa provável e o que acontece se nada for feito.</li>
<li><strong>Terapia</strong>: o reparo indicado, a sequência e a manutenção depois.</li>
</ol>
</section>
<section id="ensaios">
<h2>Ensaios que confirmam a causa</h2>
<ul>
<li><strong>Fenolftaleína</strong>: aplicada no concreto recém-fraturado, mostra a profundidade de carbonatação. Se a frente carbonatada já alcançou a armadura, ela perdeu a proteção contra corrosão.</li>
<li><strong>Pacometria</strong>: localiza as barras e mede o cobrimento sem quebrar o concreto.</li>
<li><strong>Esclerometria</strong>: estima a dureza superficial e ajuda a comparar a uniformidade do concreto.</li>
<li><strong>Percussão</strong>: identifica revestimentos ocos.</li>
<li><strong>Medição de umidade e termografia</strong>: mostram onde a parede está molhada ou fria.</li>
<li><strong>Monitoramento de fissuras</strong>: diz se o movimento parou.</li>
</ul>
</section>
<section id="ordem">
<h2>Em que ordem tratar</h2>
<p>Primeiro o que afeta a segurança: estrutura, fachadas com risco de queda e instalações elétricas molhadas. Depois o que alimenta outros problemas, em geral a água: impermeabilização, rufos, vazamentos. Por último o acabamento. Tratar a pintura antes da origem da umidade, ou o reboco antes da corrosão, faz o reparo voltar.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Diagnostique as patologias da sua edificação",
            "Com o mapa das manifestações e os ensaios certos, o reparo é orçado pela causa e não pelo sintoma.",
            "guia-patologias-inspecao",
            "as patologias da sua edificação",
            f'Para prédios, a <a href="/conteudos/inspecao-predial-nbr-16747/">inspeção predial pela NBR 16747</a> organiza todas as manifestações por prioridade. ',
        ),
        "aside": [("/conteudos/trinca-na-parede/", "Trinca na parede: tipos e causas"), ("/conteudos/umidade-na-parede/", "Umidade na parede: como achar a causa")],
        "tool_backlinks": [],
    },
    {
        "slug": "vistoria-entrega-chaves-checklist",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "title": "Vistoria de entrega de chaves: checklist do imóvel novo",
        "search_title": "Vistoria de entrega de chaves: checklist do imóvel novo",
        "h1": "Vistoria de entrega de chaves: checklist para receber o imóvel novo",
        "description": "Vai receber o apartamento? Leve este checklist por sistema, veja os testes simples que você mesmo faz, o que anotar no termo de vistoria e o que pedir à construtora.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "vistoria de entrega de chaves checklist apartamento novo imóvel na planta vistoria de recebimento o que verificar termo de vistoria construtora engenheiro para vistoria",
        "toc": [("antes", "Antes da vistoria"), ("checklist", "Checklist por sistema"), ("termo", "O termo de vistoria"), ("depois", "Depois de receber")],
        "body": """
<section id="antes">
<h2>Antes da vistoria</h2>
<p>Separe o memorial descritivo, a planta da unidade e o contrato. Eles dizem o que deveria ter sido entregue: acabamentos, marcas, pontos elétricos e hidráulicos. Leve trena, nível de bolha, um carregador de celular ou testador de tomada, um balde, fita crepe e uma bolinha de gude para testar caimentos. Vá de dia, com tempo, e peça que a água e a energia estejam ligadas.</p>
</section>
<section id="checklist">
<h2>Checklist por sistema</h2>
<div class="table-scroll"><table>
<caption>O que conferir em cada parte do imóvel</caption>
<thead><tr><th scope="col">Sistema</th><th scope="col">O que verificar</th></tr></thead>
<tbody>
<tr><th scope="row">Pisos e revestimentos</th><td>Placas trincadas, lascadas ou ocas no teste de percussão, rejunte falho, desnível entre peças, caimento para os ralos</td></tr>
<tr><th scope="row">Paredes e tetos</th><td>Fissuras, manchas de umidade, prumo e esquadro dos cantos, pintura uniforme</td></tr>
<tr><th scope="row">Esquadrias</th><td>Portas e janelas abrindo e fechando sem raspar, vedação, fechaduras, vidros sem riscos, borrachas inteiras</td></tr>
<tr><th scope="row">Elétrica</th><td>Todas as tomadas com energia, interruptores, disjuntores identificados no quadro, DR funcionando no botão de teste</td></tr>
<tr><th scope="row">Hidráulica</th><td>Pressão e água quente nos pontos, registros, descargas, ralos escoando, ausência de vazamentos sob pias</td></tr>
<tr><th scope="row">Impermeabilização</th><td>Box, sacadas e áreas de serviço sem manchas embaixo, caimento correto, rodapés vedados</td></tr>
<tr><th scope="row">Medidas</th><td>Dimensões principais conforme a planta, pé-direito, vagas e depósito</td></tr>
</tbody></table></div>
<p>Abra todas as torneiras ao mesmo tempo por alguns minutos e depois verifique os tetos e as paredes vizinhas. Jogue água no piso do box e da sacada e veja se ela corre para o ralo sem empoçar.</p>
</section>
<section id="termo">
<h2>O que anotar no termo de vistoria</h2>
<p>Liste cada item pendente com o local exato e, se possível, foto numerada. Não assine o termo dizendo que o imóvel foi recebido sem ressalvas se há pendências. Assine com as ressalvas escritas e peça prazo para correção e nova vistoria. Peça também o manual de uso, operação e manutenção, os projetos as built das instalações e as notas das garantias de equipamentos.</p>
</section>
<section id="depois">
<h2>Depois de receber</h2>
<p>Vícios ocultos podem aparecer meses depois, especialmente infiltrações e pisos. Faça as manutenções do manual e guarde os comprovantes: elas mantêm as garantias. Se surgir um defeito, abra o chamado da assistência técnica e guarde o protocolo. O guia sobre <a href="/conteudos/vicio-construtivo-prazos/">vício construtivo e prazos</a> explica os passos seguintes.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Receba o imóvel com um engenheiro",
            "Na vistoria acompanhada, o engenheiro confere o imóvel contra o memorial, faz os testes de instalações e impermeabilização e entrega o relatório de pendências para anexar ao termo.",
            "guia-vistoria-entrega-inspecao",
            "a vistoria do seu imóvel",
        ),
        "aside": [("/conteudos/vicio-construtivo-prazos/", "Vício construtivo: prazos e como reclamar"), ("/conteudos/laudo-de-vistoria-imovel/", "Laudo de vistoria de imóvel")],
        "tool_backlinks": [("ferramentas/relatorio-fotografico-vistoria/index.html", "Vai receber um imóvel novo? Use o <a href=\"/conteudos/vistoria-entrega-chaves-checklist/\">checklist da vistoria de entrega de chaves</a>.")],
    },
    {
        "slug": "laudo-de-vistoria-imovel",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "title": "Laudo de vistoria de imóvel: o que deve conter",
        "h1": "Laudo de vistoria de imóvel: locação, compra e vizinhança de obra",
        "description": "Para que serve o laudo de vistoria na entrada e saída da locação, na compra e antes de uma obra vizinha, o que ele precisa registrar e como contestar um laudo.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "laudo de vistoria de imóvel locação entrada saída como contestar vistoria cautelar de vizinhança obra vizinha compra de imóvel modelo o que deve conter fotos",
        "toc": [("usos", "Os três usos"), ("o-que-contem", "O que precisa conter"), ("contestar", "Como contestar"), ("cautelar", "Vistoria cautelar")],
        "body": """
<section id="usos">
<h2>Os três usos mais comuns do laudo de vistoria</h2>
<ul>
<li><strong>Locação</strong>: na entrada, registra o estado do imóvel; na saída, compara. A Lei do Inquilinato obriga o locador, se o locatário pedir, a fornecer descrição minuciosa do estado do imóvel com referência aos defeitos existentes (Lei 8.245/1991, art. 22, V), e o locatário deve devolvê-lo no estado em que recebeu, salvo o desgaste do uso normal (art. 23, III).</li>
<li><strong>Compra</strong>: antes de assinar, identifica problemas que mudam o preço ou exigem obra: umidade, trincas, instalações antigas, telhado.</li>
<li><strong>Vizinhança de obra</strong>: antes de uma escavação ou demolição, a vistoria cautelar registra o estado dos imóveis vizinhos.</li>
</ul>
</section>
<section id="o-que-contem">
<h2>O que um bom laudo de vistoria precisa conter</h2>
<ol>
<li>Identificação do imóvel, das partes, da data e de quem vistoriou.</li>
<li>Roteiro por ambiente, sempre na mesma ordem.</li>
<li>Para cada ambiente: piso, paredes, teto, esquadrias, instalações e itens fixos, com o estado de cada um.</li>
<li>Fotos numeradas e datadas, ligadas ao texto, com régua nas fissuras.</li>
<li>Testes feitos: tomadas, torneiras, descargas, portas.</li>
<li>Assinatura das partes ou ciência por escrito.</li>
</ol>
<p>Termos vagos como "bom estado" sem foto não resolvem disputa. Uma frase como "parede da sala com fissura horizontal de 40 cm sobre a porta, foto 12" resolve.</p>
</section>
<section id="contestar">
<h2>Como contestar um laudo de vistoria</h2>
<p>Na locação, contestações costumam ter prazo curto previsto no contrato. Leia o laudo assim que receber, compare com o imóvel e responda por escrito com fotos dos pontos divergentes. Na saída, peça que a comparação seja feita item a item com o laudo de entrada: o que já constava não pode ser cobrado, e o desgaste natural não é dano.</p>
</section>
<section id="cautelar">
<h2>Vistoria cautelar antes de obra vizinha</h2>
<p>Quem vai construir registra o estado das casas e prédios vizinhos antes de começar: fissuras existentes, prumo, pisos. Se depois aparecer uma trinca nova, o registro mostra o que já existia e o que surgiu. Para o vizinho, a vistoria cautelar é a prova de como o imóvel estava antes. Para a construtora, protege contra reclamações de danos preexistentes.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Encomende a vistoria com engenheiro",
            "Na compra, na locação de alto valor ou antes de uma obra vizinha, o laudo assinado por engenheiro e acompanhado de ART tem força técnica para resolver a disputa sem processo.",
            "guia-laudo-vistoria-inspecao",
            "a vistoria do seu imóvel",
        ),
        "aside": [("/conteudos/vistoria-entrega-chaves-checklist/", "Checklist da vistoria de entrega"), ("/conteudos/laudo-tecnico-engenharia/", "Laudo técnico de engenharia")],
        "tool_backlinks": [],
    },
    {
        "slug": "inspecao-predial-nbr-16747",
        "bridge": "engenharia-condominios",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "title": "Inspeção predial (NBR 16747): etapas, prioridades e laudo",
        "search_title": "Inspeção predial (NBR 16747): etapas, prioridades e laudo",
        "h1": "Inspeção predial pela NBR 16747: etapas, prioridades e laudo",
        "description": "O que o laudo de inspeção predial entrega: anomalias e falhas com foto, causa provável e prioridade, e as etapas da inspeção pela NBR 16747.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "inspeção predial nbr 16747 laudo de inspeção predial condomínio o que é obrigatória periodicidade anomalias falhas prioridades síndico manutenção nbr 5674",
        "toc": [("norma", "O que a norma define"), ("etapas", "As etapas"), ("classificacao", "Anomalias, falhas e prioridades"), ("sindico", "O que o síndico recebe")],
        "body": """
<section id="norma">
<h2>O que a NBR 16747 define</h2>
<p>A ABNT NBR 16747:2020 estabelece diretrizes, conceitos, terminologia, requisitos e procedimentos para a inspeção predial. Inspeção predial é a avaliação do estado de conservação e de funcionamento da edificação, dos seus sistemas e subsistemas, feita de forma predominantemente sensorial por profissional habilitado. O resultado é o laudo de inspeção predial, que orienta o plano de manutenção previsto na NBR 5674.</p>
<p>A norma não fixa a periodicidade. A frequência e a obrigatoriedade vêm de leis municipais, quando existem, e do plano de manutenção do prédio. Muitos condomínios adotam a inspeção periódica como prática de gestão, para planejar obras e prestar contas aos condôminos.</p>
</section>
<section id="etapas">
<h2>As etapas da inspeção</h2>
<ol>
<li><strong>Levantamento de dados e documentos</strong>: projetos, manual do proprietário, registros de manutenção, laudos anteriores e alvarás.</li>
<li><strong>Anamnese</strong>: entrevista com síndico, zelador e moradores sobre o histórico de problemas e reformas.</li>
<li><strong>Vistoria</strong>: percurso por todos os sistemas acessíveis, como estrutura, fachadas, coberturas, impermeabilização, instalações, esquadrias e equipamentos.</li>
<li><strong>Classificação</strong> das irregularidades encontradas.</li>
<li><strong>Recomendações</strong> organizadas por prioridade.</li>
<li><strong>Avaliação da manutenção e do uso</strong> do edifício.</li>
</ol>
</section>
<section id="classificacao">
<h2>Anomalias, falhas e prioridades</h2>
<p>A norma separa <strong>anomalias</strong>, irregularidades originadas na construção, no envelhecimento natural ou em ações externas, de <strong>falhas</strong>, irregularidades de uso, operação ou manutenção. A distinção importa: anomalia endógena num prédio novo pode ser vício construtivo, enquanto falha de manutenção é responsabilidade da gestão do condomínio.</p>
<p>As ações recomendadas são organizadas em patamares de urgência, do que exige intervenção imediata por risco à segurança ou à saúde até o que pode ser programado no plano de manutenção. É essa ordem que permite ao síndico montar o orçamento de obras e defender as prioridades em assembleia.</p>
</section>
<section id="sindico">
<h2>O que o síndico recebe no laudo</h2>
<ul>
<li>Lista das irregularidades por sistema, com fotos e localização.</li>
<li>Classificação de cada uma e a causa provável.</li>
<li>Recomendação técnica e prioridade.</li>
<li>Avaliação do plano de manutenção existente.</li>
<li>ART do profissional responsável.</li>
</ul>
<p>Com o laudo, o condomínio sabe o que fazer primeiro, o que cobrar da construtora e o que entra no plano de manutenção dos próximos anos.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": f"""
<h2>Faça a inspeção predial do condomínio</h2>
<p>A inspeção percorre todos os sistemas do prédio, classifica cada irregularidade pela NBR 16747 e entrega o laudo com prioridades para a assembleia.</p>
<p>{cta(CONDOMINIOS, 'Solicitar inspeção predial', 'guia-inspecao-predial-condominio', primary=True)}</p>
<p>A <a href="{CONDOMINIOS}">engenharia para condomínios</a> continua depois do laudo, com os projetos de reparo e o orçamento das obras. Para outras edificações, veja a <a href="{INSPECAO}">inspeção e diagnóstico de edificações</a>. {whatsapp_line('a inspeção do seu prédio')}</p>
""",
        "aside": [("/conteudos/patologias-construcao-civil/", "Patologias mais comuns na construção"), ("/conteudos/pericia-engenharia-condominio/", "Perícia de engenharia em condomínio")],
        "tool_backlinks": [],
    },
    {
        "slug": "laudo-tecnico-engenharia",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "title": "Laudo técnico de engenharia: tipos, conteúdo e ART",
        "h1": "Laudo técnico de engenharia: quando pedir, o que contém e a ART",
        "description": "Laudo, parecer ou relatório? Veja os tipos de laudo técnico de engenharia, a estrutura que ele deve seguir, a ART obrigatória e como pedir um laudo que responda à sua pergunta.",
        "image": IMG_VISTORIA,
        "image_alt": ALT_VISTORIA,
        "search": "laudo técnico de engenharia o que é modelo estrutura parecer técnico relatório diferença art engenheiro laudo estrutural laudo de estabilidade quanto tempo",
        "toc": [("diferenca", "Laudo, parecer e relatório"), ("tipos", "Tipos mais pedidos"), ("estrutura", "O que o laudo contém"), ("pedir", "Como pedir")],
        "body": """
<section id="diferenca">
<h2>Laudo, parecer e relatório</h2>
<p>O <strong>laudo</strong> é o documento em que o engenheiro relata o que observou, analisa e conclui sobre uma questão técnica, com base em vistoria, ensaios ou documentos. O <strong>parecer técnico</strong> é a opinião fundamentada sobre um assunto ou sobre o trabalho de outro profissional, muitas vezes sem vistoria própria. O <strong>relatório</strong> descreve atividades ou constatações sem necessariamente concluir. Em todos os casos, o trabalho de engenharia exige Anotação de Responsabilidade Técnica, conforme a Lei 6.496/1977.</p>
</section>
<section id="tipos">
<h2>Os tipos de laudo mais pedidos</h2>
<ul>
<li><strong>Laudo de inspeção predial</strong>, pela NBR 16747, para condomínios e edifícios.</li>
<li><strong>Laudo estrutural ou de estabilidade</strong>, quando há trincas, recalques, mudança de uso ou acréscimo de carga.</li>
<li><strong>Laudo de patologia</strong>, para umidade, infiltração, desplacamento e corrosão.</li>
<li><strong>Laudo de reforma</strong>, exigido por condomínios para obras em unidades, conforme a NBR 16280.</li>
<li><strong>Laudo de vistoria</strong>, cautelar de vizinhança, de entrega ou de locação.</li>
<li><strong>Laudo de avaliação</strong>, para valor de imóvel, pela NBR 14653.</li>
<li><strong>Laudo pericial</strong>, produzido em processo judicial ou como assistência técnica.</li>
</ul>
</section>
<section id="estrutura">
<h2>O que o laudo deve conter</h2>
<ol>
<li>Identificação do solicitante, do imóvel e do responsável técnico.</li>
<li>Objetivo: a pergunta que o laudo responde.</li>
<li>Documentos consultados e normas aplicadas.</li>
<li>Metodologia: vistoria, ensaios, medições e cálculos.</li>
<li>Constatações, com fotos referenciadas e croquis.</li>
<li>Análise e diagnóstico: a causa provável e a fundamentação.</li>
<li>Conclusão e recomendações, com prioridade.</li>
<li>Data, assinatura e número da ART.</li>
</ol>
</section>
<section id="pedir">
<h2>Como pedir um laudo que resolva</h2>
<p>Comece pela pergunta. "Esta trinca é estrutural?", "posso abrir esta parede?" e "quem responde pela infiltração?" levam a laudos diferentes. Envie fotos, plantas, o histórico e, se houver, o motivo da exigência: condomínio, banco, prefeitura, seguradora ou processo. Com a pergunta clara, o engenheiro define a vistoria e os ensaios necessários e o laudo sai com uma conclusão útil para a decisão.</p>
<p>Para reformas em apartamento, veja o guia de <a href="/conteudos/laudo-de-reforma/">laudo de reforma e plano NBR 16280</a>.</p>
</section>
""",
        "tools": FOTO_TOOL,
        "decision": decision_inspecao(
            "Peça o laudo para a sua pergunta",
            "Conte o que precisa ser decidido e envie fotos e documentos. A proposta define a vistoria, os ensaios e o prazo do laudo com ART.",
            "guia-laudo-tecnico-inspecao",
            "o laudo que você precisa",
            f'Para valor de imóvel, veja o <a href="/avaliacao-imoveis-urbanos/">laudo de avaliação pela NBR 14653</a>. ',
        ),
        "aside": [("/conteudos/preco-laudo-tecnico/", "Como comparar preços de laudo técnico"), ("/conteudos/laudo-de-reforma/", "Laudo de reforma e plano NBR 16280"), ("/conteudos/inspecao-predial-nbr-16747/", "Inspeção predial pela NBR 16747")],
        "tool_backlinks": [],
    },
]
