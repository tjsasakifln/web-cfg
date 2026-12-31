"""Guias de 10/12/2026 a partir das pautas e dos dados do Ubersuggest Brasil."""

from __future__ import annotations

from urllib.parse import quote

from search_gap_common import WHATSAPP, cta

INSPECAO = "/inspecao-diagnostico-edificacoes/"
PGR = "/elaboracao-pgr/"
MTE = "https://www.gov.br/trabalho-e-emprego/pt-br"
NRS = (
    f"{MTE}/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
    "comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes"
)
NR1 = f"{NRS}/nr-1"
NR18 = f"{NRS}/norma-regulamentadora-no-18-nr-18"
MTE_QA = f"{MTE}/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/perguntas-e-respostas-gro-pgr-maio-2026/"
DIR = "https://www.gov.br/pt-br/servicos/elaborar-o-programa-de-gerenciamento-de-riscos-ocupacionais"
STF = "https://portal.stf.jus.br/processos/detalhe.asp?incidente=7550472"
AGU = "https://www.gov.br/agu/pt-br/comunicacao/noticias/stf-suspende-acoes-que-questionam-nr-1-e-inclui-sejan-no-esforco-pelo-consenso"
LEI_ART = "https://www.planalto.gov.br/ccivil_03/leis/l6496.htm"
CONFEA_ART = "https://www.confea.org.br/servicos-prestados/anotacao-de-responsabilidade-tecnica-art"
PUBLISHED = {"published": "2026-12-10", "published_label": "10 de dezembro de 2026"}


def whatsapp_cta(message: str, label: str, cta_id: str) -> str:
    link = cta(f"{WHATSAPP}?text={quote(message, safe='')}", label, cta_id)
    return link.replace("<a ", '<a class="button button-secondary" ', 1)


LAUDO_WHATSAPP = whatsapp_cta(
    "Olá, CONFENGE. Quero um orçamento de laudo técnico. Município: ___. Tipo de imóvel: ___. "
    "O que preciso avaliar: ___. Prazo ou exigência: ___.",
    "Pedir orçamento pelo WhatsApp",
    "guia-preco-laudo-whatsapp",
)
PGR_WHATSAPP = whatsapp_cta(
    "Olá, CONFENGE. Quero uma proposta de PGR. Município: ___. Atividade ou CNAE: ___. "
    "Número de trabalhadores: ___. Já tem PGR: ___.",
    "Pedir proposta pelo WhatsApp",
    "guia-pgr-obrigatorio-whatsapp",
)


GUIDES = [
    {
        **PUBLISHED,
        "slug": "preco-laudo-tecnico",
        "bridge": "inspecao-diagnostico-edificacoes",
        "journey": "obra",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "reason": "Pauta Ubersuggest Brasil com intenção de orçamento e comparação. Explica como área, vistoria, ensaios, ART e prazo mudam o escopo antes da contratação.",
        "title": "Quanto custa um laudo técnico de engenharia?",
        "h1": "De que depende o preço de um laudo técnico?",
        "description": "Entenda o que muda o preço de um laudo técnico, da área do imóvel à vistoria, aos ensaios, à ART e ao prazo. Veja como comparar propostas.",
        "image": "/assets/tool-showcase/relatorio-fotografico-vistoria.jpg",
        "image_alt": "Ilustração de um relatório fotográfico de vistoria da CONFENGE",
        "search": "quanto custa um laudo técnico de engenharia valor de laudo técnico preço laudo de vistoria imóvel engenheiro civil laudo técnico e art orçamento comparativo",
        "toc": [
            ("preco", "Como o preço é definido"), ("fatores", "O que muda o preço"),
            ("exemplos", "Dois exemplos"), ("art", "O papel da ART"),
            ("comparar", "Como comparar propostas"), ("fontes", "Fontes"),
        ],
        "body": f"""
<section id="preco">
<h2>Quanto custa um laudo técnico de engenharia?</h2>
<p>O preço depende da pergunta que o laudo precisa responder, dos locais que o engenheiro precisa vistoriar e do trabalho de análise até a conclusão. Área, acesso, ensaios, deslocamento e prazo entram na conta. <strong>Um imóvel pequeno pode exigir mais trabalho do que um grande</strong> se houver mais hipóteses para investigar ou se o acesso aos pontos críticos for difícil.</p>
<p>Não use um valor por metro quadrado como única referência. Primeiro identifique se você precisa registrar o estado do imóvel, investigar a causa de um dano ou obter uma conclusão para decidir um reparo. Essas perguntas levam a <a href="/conteudos/laudo-tecnico-engenharia/">tipos de laudo de engenharia</a> diferentes, mesmo no mesmo endereço.</p>
</section>
<section id="fatores">
<h2>O que muda o valor de um laudo técnico?</h2>
<div class="table-scroll"><table>
<caption>Seis fatores para conferir na proposta de laudo</caption>
<thead><tr><th scope="col">Fator</th><th scope="col">Por que muda o valor</th><th scope="col">O que perguntar</th></tr></thead>
<tbody>
<tr><th scope="row">Finalidade do laudo</th><td>Registrar o que está visível e investigar por que um dano ocorreu exigem trabalhos diferentes. O destinatário pode ter exigências próprias.</td><td>Qual pergunta o laudo vai responder? Há exigência escrita do condomínio, da seguradora ou de outro destinatário?</td></tr>
<tr><th scope="row">Área e tipo do imóvel</th><td>Número de unidades, pavimentos e sistemas pode aumentar os pontos a vistoriar. Uma fachada e uma parede interna também têm acessos diferentes.</td><td>Quais ambientes, unidades e sistemas entram? Como será feito o acesso?</td></tr>
<tr><th scope="row">Complexidade do dano</th><td>Uma manifestação isolada pode pedir menos investigação do que danos em vários pontos, com causas possíveis diferentes.</td><td>O escopo inclui análise de causa ou se limita ao registro das ocorrências?</td></tr>
<tr><th scope="row">Profundidade da investigação</th><td>Análise de plantas, medições, cálculos, abertura de pontos e ensaios podem exigir horas adicionais, equipamentos ou laboratório.</td><td>Que medições estão incluídas? Se um ensaio adicional for indicado, quem aprova e como será orçado?</td></tr>
<tr><th scope="row">Visitas e deslocamento</th><td>Distância, janelas de acesso e retorno a campo mudam o tempo da equipe. A falta de plantas ou de acesso pode exigir levantamento próprio.</td><td>Quantas visitas estão previstas? O deslocamento e o retorno estão incluídos?</td></tr>
<tr><th scope="row">Prazo e entrega</th><td>Encurtar a agenda pode mudar a mobilização. Ensaios e documentos de terceiros podem condicionar a data de entrega.</td><td>A partir de quando o prazo conta? Quais anexos e esclarecimentos estão na entrega?</td></tr>
</tbody>
</table></div>
</section>
<section id="exemplos">
<h2>Dois laudos no mesmo prédio podem ter preços diferentes</h2>
<p><strong>Exemplo 1. Vistoria de entrega de um apartamento.</strong> O comprador quer registrar o estado dos acabamentos e as inconformidades observáveis na entrega das chaves. O escopo pode prever uma visita, fotos identificadas por ambiente e uma lista das ocorrências. Se o pedido for confirmar a origem de um vazamento, essa pergunta precisa entrar em outro nível de investigação.</p>
<p><strong>Exemplo 2. Infiltração recorrente em dois pavimentos.</strong> O síndico quer definir onde intervir. Nesse caso, pode ser preciso acessar unidades e áreas comuns, confrontar plantas com o que foi executado, medir umidade e prever testes dirigidos conforme o que aparecer em campo. O preço muda pelo trabalho de separar as causas plausíveis e fundamentar a recomendação, e não apenas pela área molhada.</p>
<p>São exemplos de escopo, não cotações. Se o que você precisa é determinar o <a href="/avaliacao-imoveis-urbanos/">valor de mercado do imóvel</a>, o trabalho é uma avaliação imobiliária. Ela tem outra finalidade e não serve de referência para estimar uma investigação de infiltração ou trincas.</p>
</section>
<section id="art">
<h2>O preço do laudo técnico inclui a ART?</h2>
<p>O serviço de engenharia está sujeito à Anotação de Responsabilidade Técnica (ART), conforme os arts. 1º e 2º da Lei nº 6.496/1977. A ART identifica o responsável e o serviço registrado. A taxa de registro não é o preço do laudo. No orçamento, confira se a taxa está incluída no total e se o registro corresponde ao trabalho contratado.</p>
<p>Compare <strong>o que será entregue</strong>, não apenas a expressão “laudo técnico com ART”. O registro não substitui a vistoria, as evidências nem a conclusão. Se o destinatário pedir um formato, ensaio ou norma específica, mande essa exigência antes de fechar o escopo.</p>
</section>
<section id="comparar">
<h2>Como comparar dois orçamentos de laudo técnico</h2>
<ol>
<li>Envie a ambos a mesma pergunta, a mesma lista de locais e os mesmos documentos disponíveis.</li>
<li>Compare o que está incluído no preço total, como visita, taxa da ART, anexos, deslocamento e ensaios previstos.</li>
<li>Separe o que depende de aprovação adicional. Peça que a proposta diga como uma visita extra, um teste ou um ponto sem acesso serão tratados.</li>
<li>Confira o prazo, o que deve estar disponível para o trabalho começar e se haverá devolutiva para esclarecer o resultado.</li>
</ol>
<p>Com isso, uma proposta que apenas registra o estado do imóvel não parece equivalente a outra que investiga causas e indica próximos passos. A comparação passa a ser entre preços para a mesma decisão.</p>
</section>
<section id="fontes">
<h2>Fontes consultadas</h2>
<ul><li><a href="{LEI_ART}">Lei nº 6.496/1977, arts. 1º e 2º</a></li><li><a href="{CONFEA_ART}">Confea, orientação sobre Anotação de Responsabilidade Técnica</a></li></ul>
</section>
""",
        "tools": "",
        "decision": f"""
<h2>Peça um orçamento para o seu caso</h2>
<p>Informe o município, o tipo de imóvel, os pontos afetados, o que precisa ser decidido e se há prazo ou exigência de terceiros. Fotos gerais, planta e histórico de reparos, quando disponíveis, ajudam a delimitar o trabalho. A CONFENGE analisa essas informações para propor o que será vistoriado, os ensaios previstos, a ART e o prazo de entrega.</p>
<p>{cta(INSPECAO + '#contato-inspecao', 'Solicitar orçamento de laudo técnico', 'guia-preco-laudo-orcamento', primary=True)} {LAUDO_WHATSAPP}</p>
""",
        "aside": [
            ("/conteudos/laudo-tecnico-engenharia/", "Quando pedir um laudo técnico de engenharia"),
            ("/conteudos/laudo-de-vistoria-imovel/", "O que um laudo de vistoria registra"),
        ],
        "tool_backlinks": [],
    },
    {
        **PUBLISHED,
        "slug": "pgr-obrigatorio",
        "modified": "2026-12-28",
        "bridge": "elaboracao-pgr",
        "journey": "sst",
        "theme": "Segurança do trabalho",
        "stage": "antes",
        "reason": "Pauta Ubersuggest Brasil sobre quem precisa elaborar o PGR pela NR-1. Reúne a regra geral, o conteúdo mínimo e a revisão, com links para as situações específicas.",
        "title": "PGR obrigatório pela NR-1? Veja quem precisa",
        "h1": "PGR obrigatório? Quem precisa elaborar pela NR-1",
        "description": "Saiba quando o PGR é obrigatório pela NR-1, quem pode ser dispensado, o que entra no inventário e no plano de ação e quando revisar os riscos.",
        "image": "/assets/og-confenge.jpg",
        "image_alt": "Marca da CONFENGE",
        "search": "pgr é obrigatório pgr nr 1 nr-01 pgr segurança do trabalho programa de gerenciamento de riscos quem precisa quem elabora validade revisão inventário plano ação nr 18",
        "toc": [
            ("quem-precisa", "Quem precisa fazer"), ("conteudo-pgr", "O que entra no PGR"),
            ("quem-elabora", "Quem pode elaborar"), ("revisao", "Quando revisar"),
            ("outros", "PGR, PPRA e PCMSO"), ("fontes", "Fontes"),
        ],
        "body": f"""
<section id="quem-precisa">
<h2>Para quem o PGR é obrigatório?</h2>
<p><strong>Em regra, as organizações com empregados regidos pela CLT devem implementar o Programa de Gerenciamento de Riscos (PGR) por estabelecimento.</strong> A NR-1 dispensa o MEI de elaborar PGR próprio e prevê dispensa para microempresas e empresas de pequeno porte que cumpram todas as condições do item 1.8.4. Ter poucos empregados, por si só, não dispensa a empresa.</p>
<div class="table-scroll"><table>
<caption>Como identificar a obrigação de elaborar o PGR</caption>
<thead><tr><th scope="col">Situação</th><th scope="col">O que verificar</th></tr></thead>
<tbody>
<tr><th scope="row">Organização com empregados, sem dispensa aplicável</th><td>Implementa o PGR em cada estabelecimento. Pode organizá-lo por unidade operacional, setor ou atividade dentro desse estabelecimento.</td></tr>
<tr><th scope="row">MEI</th><td>Dispensado de elaborar PGR próprio. Quando atua nas dependências da contratante ou em local combinado em contrato, a contratante deve incluí-lo nas suas ações de prevenção e no seu PGR.</td></tr>
<tr><th scope="row">Microempresa (ME) ou empresa de pequeno porte (EPP)</th><td>Só pode dispensar a elaboração se for de grau de risco 1 ou 2 pela NR-4, o levantamento preliminar não identificar exposição ocupacional a agentes físicos, químicos ou biológicos conforme a NR-9 e a empresa declarar as informações digitalmente. O que foi declarado deve ser divulgado aos trabalhadores.</td></tr>
<tr><th scope="row">Canteiro de obras</th><td>A NR-18 exige elaboração e implementação do PGR no canteiro. O porte do canteiro, por si só, não é critério de dispensa.</td></tr>
</tbody>
</table></div>
<p>A dispensa é de elaboração, não de prevenção. Continuam valendo as demais obrigações aplicáveis, como a avaliação ergonômica preliminar da NR-17. Veja como conferir <a href="/conteudos/mei-pequena-empresa-precisa-de-pgr/">a dispensa para MEI, ME e EPP</a> antes de responder a um contratante ou prestar a declaração.</p>
</section>
<section id="conteudo-pgr">
<h2>O que o PGR de segurança do trabalho precisa conter?</h2>
<p>O Gerenciamento de Riscos Ocupacionais (GRO) é o processo contínuo de identificar perigos, avaliar riscos e acompanhar a prevenção. O PGR organiza esse trabalho. A NR-1 exige, no mínimo, dois documentos, datados e assinados sob responsabilidade da organização.</p>
<ul>
<li><strong>Inventário de riscos ocupacionais.</strong> Identifica as atividades, os perigos, quem está exposto, as possíveis consequências, as medidas já adotadas e a classificação dos riscos.</li>
<li><strong>Plano de ação.</strong> Define as medidas a introduzir, aprimorar ou manter, com cronograma, responsáveis e forma de acompanhar e verificar os resultados.</li>
</ul>
<p>Por exemplo, em um depósito onde pedestres cruzam a rota de empilhadeiras, o inventário identifica as zonas de circulação, os grupos expostos e as medidas existentes. O plano de ação registra as medidas escolhidas, quem vai executá-las, o prazo e como a empresa verificará se reduziram o risco.</p>
<p>Desde 26 de maio de 2026, a redação do capítulo 1.5 da NR-1 inclui expressamente os <a href="/conteudos/riscos-psicossociais-pgr-nr-1/">fatores de risco psicossociais relacionados ao trabalho</a>. Avaliam-se as condições e a organização do trabalho, como a exposição a demandas incompatíveis com o tempo disponível. O PGR não faz diagnóstico clínico de trabalhadores.</p>
<p>A cautelar na <a href="{STF}">ADPF 1.316</a> suspende sanções baseadas nos dispositivos impugnados no que se refere a esses fatores e foi <a href="https://www.migalhas.com.br/quentes/470945/andre-mendonca-prorroga-ate-marco-suspensao-de-sancoes-da-nr-1">prorrogada por 90 dias, até março de 2027</a>. A medida não suspendeu a NR-1 nem a obrigação geral de implementar o PGR. Consulte o andamento do processo para decisões posteriores.</p>
</section>
<section id="quem-elabora">
<h2>Quem pode elaborar o PGR pela NR-1?</h2>
<p>A organização responde pela elaboração e pela implementação. A NR-1 não fixa uma única categoria profissional para toda empresa. A organização pode recorrer a equipe interna ou externa com conhecimento adequado aos riscos da atividade, observando as exigências de habilitação das normas específicas.</p>
<p>Na construção, a NR-18 pede profissional legalmente habilitado em segurança do trabalho. Em canteiro com até 7 metros de altura <strong>e</strong> no máximo 10 trabalhadores, pode elaborar um profissional qualificado em segurança do trabalho. Isso muda quem pode elaborar, não dispensa o programa. A organização continua responsável pela implementação e integra os inventários das contratadas. Veja o que mais entra no <a href="/conteudos/pgr-construcao-civil-nr-18/">PGR da obra pela NR-18</a>.</p>
</section>
<section id="revisao">
<h2>O PGR tem validade? Quando revisar?</h2>
<p>O PGR não tem uma validade fixa de dois anos. O que a NR-1 manda rever periodicamente é a avaliação dos riscos. A revisão deve acontecer a cada dois anos, podendo chegar a três anos para organizações com certificação em sistema de gestão de segurança e saúde no trabalho.</p>
<p>Não espere o prazo se um fato exigir revisão antes. É o caso de mudança no processo que altere riscos, acidente ou doença relacionada ao trabalho, medida de prevenção ineficaz, alteração legal ou pedido justificado dos trabalhadores ou da CIPA, quando houver. A avaliação também deve ser revista após a implantação de medidas, para verificar o risco que permaneceu.</p>
<p>Comece a conferência pelo trabalho que mudou desde a última avaliação. Uma máquina nova ou um turno diferente já podem tornar incompleto o inventário, mesmo que o arquivo ainda tenha a data do último ano.</p>
</section>
<section id="outros">
<h2>PGR, PPRA, PCMSO e LTCAT são a mesma coisa?</h2>
<p>Não. O antigo PPRA não substitui o PGR. O PCMSO trata do acompanhamento médico ocupacional e usa informações sobre os riscos do trabalho. LTCAT e PPP têm finalidade previdenciária e não são substituídos automaticamente pelo PGR. Uma <a href="/conteudos/apr-analise-preliminar-de-risco/">análise preliminar de risco (APR)</a> pode detalhar uma tarefa e alimentar a prevenção, mas não é o programa de todo o estabelecimento.</p>
</section>
<section id="fontes">
<h2>Fontes oficiais consultadas</h2>
<ul>
<li><a href="{NR1}">Ministério do Trabalho e Emprego, NR-1 vigente, itens 1.2, 1.5 e 1.8</a></li>
<li><a href="{NR18}">Ministério do Trabalho e Emprego, NR-18 vigente, item 18.4</a></li>
<li><a href="{MTE_QA}">Perguntas e respostas do MTE sobre o GRO e o PGR</a></li>
<li><a href="{DIR}">Serviço federal para PGR e Declaração de Inexistência de Risco</a></li>
<li><a href="{AGU}">AGU, andamento das ações sobre dispositivos da NR-1</a></li>
</ul>
<p>Consulta em 10 de dezembro de 2026.</p>
</section>
""",
        "tools": "",
        "decision": f"""
<h2>Confira o que sua empresa precisa preparar</h2>
<p>Informe o município, o CNAE, o porte, o número de trabalhadores, as atividades de cada local e se já existe PGR. Para canteiros, acrescente a fase da obra e as frentes em andamento. A CONFENGE verifica o que já pode ser aproveitado e se é preciso elaborar um programa ou atualizar o existente. A proposta delimita o que falta levantar para montar ou atualizar o inventário e o plano de ação.</p>
<p>{cta(PGR + '#contato-pgr', 'Solicitar proposta de PGR', 'guia-pgr-obrigatorio-proposta', primary=True)} {PGR_WHATSAPP}</p>
""",
        "aside": [
            ("/conteudos/mei-pequena-empresa-precisa-de-pgr/", "Dispensa de PGR para MEI, ME e EPP"),
            ("/conteudos/pgr-construcao-civil-nr-18/", "PGR na construção civil pela NR-18"),
            ("/revisao-atualizacao-pgr/", "Revisão e atualização de PGR"),
        ],
        "tool_backlinks": [],
    },
]
