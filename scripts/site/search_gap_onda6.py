"""Onda 6: guias da onda 1 da estratégia de conteúdo por serviço.

Onze guias que ligam uma dúvida de busca ao serviço dono do tema: PGR e
riscos psicossociais, recarga de veículo elétrico, manutenção e inspeção
predial, reforma em condomínio, avaliação de imóveis, perícias, reforma
tributária em contratos de obra e acervo técnico.

Cada fato técnico ou legal foi conferido na fonte primária citada na seção
"Fontes consultadas" do próprio guia.
Ver docs/campaigns/2026-12-06-guias-onda1-servicos.md.
"""

from __future__ import annotations

from search_gap_common import cta, valuation_agenda_link, whatsapp_line

IMG = "/assets/og-confenge.jpg"
IMG_ALT = "CONFENGE Engenharia: inteligência técnica"

PGR = "/elaboracao-pgr/"
PGR_REV = "/revisao-atualizacao-pgr/"
ELETRICO = "/projeto-eletrico/"
CONDOMINIOS = "/engenharia-condominios/"
INSPECAO = "/inspecao-diagnostico-edificacoes/"
AVALIACAO = "/avaliacao-imoveis-urbanos/"
PERICIA_TRAB = "/assistencia-tecnica-pericia-trabalhista/"
PERICIA_ENG = "/assistencia-tecnica-pericial-engenharia/"
REEQ = "/reequilibrio-obras-publicas/"
PRE_LIC = "/diagnostico-pre-licitacao/"

CONSULTA = "Consulta feita em 5 de dezembro de 2026."

PLANALTO_CPC = "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13105.htm"
PLANALTO_CLT = "https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm"
PLANALTO_CC = "https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm"
PLANALTO_14133 = "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm"
PLANALTO_LC214 = "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm"
MTE_NRS = (
    "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/"
    "conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/"
    "normas-regulamentadoras-vigentes"
)
MTE_NR1 = MTE_NRS + "/norma-regulamentadora-no-1-nr-1"
MTE_QA = (
    "https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/"
    "2026/perguntas-e-respostas-gro-pgr-maio-2026"
)
MTE_DIR = "https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/pgr/tutorial-de-acesso-e-utilizacao-dir.pdf"
CONFEA_1137 = "https://normativos.confea.org.br/Ementas/Visualizar?id=76099"
CONFEA_1160 = "https://normativos.confea.org.br/Ementas/Visualizar?id=83001"
CONFEA_345 = "https://normativos.confea.org.br/Ementas/Visualizar?id=393"
ABNT = "https://www.abntcatalogo.com.br/"


def fontes(items: list[tuple[str, str]], nota: str = "") -> str:
    lis = "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in items)
    extra = f" {nota}" if nota else ""
    return (
        '<section id="fontes">\n<h2>Fontes consultadas</h2>\n'
        f"<ul>{lis}</ul>\n<p>{CONSULTA}{extra}</p>\n</section>\n"
    )


def decision(heading: str, text: str, href: str, label: str, cta_id: str, service_html: str, subject: str, *, contact: str | None = None) -> str:
    return f"""
<h2>{heading}</h2>
<p>{text}</p>
<p>{cta(href, label, cta_id, primary=True)}</p>
<p>{service_html} {contact or whatsapp_line(subject)}</p>
"""


GUIDES = [
    # ------------------------------------------------------------------ S1
    {
        "slug": "riscos-psicossociais-pgr-nr-1",
        "modified": "2026-12-28",
        "bridge": "elaboracao-pgr",
        "theme": "Segurança do trabalho",
        "stage": "durante",
        "reason": "Dúvida recorrente após a entrada em vigor da NR-1 com fatores psicossociais; entrega o registro mínimo do inventário e leva à elaboração e à revisão do PGR.",
        "title": "Riscos psicossociais no PGR: o que a NR-1 exige",
        "h1": "Riscos psicossociais no PGR: o que a NR-1 exige e como registrar no inventário",
        "description": "A NR-1 inclui os fatores de risco psicossociais no PGR desde 26 de maio de 2026. Veja os itens da norma, os campos do inventário e um modelo de registro.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "riscos psicossociais pgr nr-1 nr 1 2026 fatores de risco psicossociais inventário de riscos avaliação ergonômica preliminar aep nr-17 questionário obrigatório plano de ação portaria 1419 fiscalização",
        "toc": [("mudou", "O que mudou"), ("documentos", "Documentos"), ("modelo", "Modelo de registro"), ("nao-exige", "O que não é exigido"), ("revisao", "Quando rever"), ("fontes", "Fontes")],
        "body": f"""
<section id="mudou">
<h2>O que mudou na NR-1</h2>
<p>A Portaria MTE 1.419, de 27 de agosto de 2024, deu nova redação ao capítulo de gerenciamento de riscos ocupacionais da NR-1. O item 1.5.3.1.4 passou a dizer que o gerenciamento abrange os riscos de agentes físicos, químicos e biológicos, de acidentes e de fatores ergonômicos, <strong>incluindo os fatores de risco psicossociais relacionados ao trabalho</strong>. O item 1.5.3.2.1 manda considerar as condições de trabalho nos termos da NR-17.</p>
<p>A vigência foi prorrogada pela Portaria MTE 765, de 15 de maio de 2025, e a nova redação vale desde 26 de maio de 2026. Segundo o documento de perguntas e respostas do Ministério do Trabalho e Emprego, os 90 dias seguintes tiveram atuação prioritariamente orientativa da Inspeção do Trabalho. Esse período já terminou.</p>
<p>O fim desse período não se confunde com a decisão judicial. A cautelar na ADPF 1.316 suspende sanções relativas aos dispositivos impugnados no que diz respeito a esses fatores e foi <a href="https://www.migalhas.com.br/quentes/470945/andre-mendonca-prorroga-ate-marco-suspensao-de-sancoes-da-nr-1">prorrogada por 90 dias, até março de 2027</a>. Ela não suspendeu a NR-1. Veja as fontes da decisão e a regra geral no guia sobre <a href="/conteudos/pgr-obrigatorio/">quando o PGR é obrigatório</a>.</p>
<p>A norma não criou um programa separado. O fator psicossocial entra no mesmo inventário e no mesmo plano de ação dos demais riscos do PGR.</p>
</section>
<section id="documentos">
<h2>Os documentos que precisam mostrar o tema</h2>
<div class="table-scroll"><table>
<caption>Onde os fatores psicossociais aparecem na documentação do PGR</caption>
<thead><tr><th scope="col">Documento</th><th scope="col">Item da NR-1</th><th scope="col">O que conferir</th></tr></thead>
<tbody>
<tr><th scope="row">Inventário de riscos</th><td>1.5.7.1 e 1.5.7.3.2</td><td>Os perigos ligados à organização do trabalho estão identificados, com fontes, grupos expostos, medidas existentes e classificação do risco.</td></tr>
<tr><th scope="row">Plano de ação</th><td>1.5.5.2.2 e 1.5.7.1</td><td>Cada medida tem cronograma, responsável e forma de acompanhamento.</td></tr>
<tr><th scope="row">Critérios de avaliação</th><td>1.5.4.4.2.1 e 1.5.4.4.2.2</td><td>A organização escolhe as ferramentas e técnicas e registra em documento os critérios de severidade, probabilidade e classificação que adotou.</td></tr>
<tr><th scope="row">Avaliação ergonômica preliminar</th><td>1.5.3.2.1 e NR-17</td><td>A avaliação das condições de trabalho inclui os fatores psicossociais, e os resultados aparecem no inventário (1.5.7.3.2, alínea h).</td></tr>
</tbody>
</table></div>
<p>Para a probabilidade, o item 1.5.4.4.5.3 manda considerar as exigências da atividade de trabalho e a eficácia das medidas de prevenção implementadas. O PGR deve ficar disponível aos trabalhadores, aos sindicatos e à Inspeção do Trabalho (1.5.7.2.1), e o histórico das atualizações do inventário é guardado por 20 anos (1.5.7.3.3.1).</p>
</section>
<section id="modelo">
<h2>Modelo de registro no inventário</h2>
<p>O item 1.5.7.3.2 lista os dados mínimos do inventário. A tabela abaixo mostra como uma linha pode ficar para um perigo ligado à organização do trabalho. O conteúdo é um exemplo ilustrativo: o seu inventário descreve a situação real de cada setor.</p>
<div class="table-scroll"><table>
<caption>Exemplo ilustrativo de linha do inventário para um fator psicossocial</caption>
<thead><tr><th scope="col">Campo (1.5.7.3.2)</th><th scope="col">Exemplo de preenchimento</th></tr></thead>
<tbody>
<tr><th scope="row">a) Processo e ambiente</th><td>Setor de planejamento e medições de obras, escritório central.</td></tr>
<tr><th scope="row">b) Atividades</th><td>Fechamento mensal de medições de vários contratos na mesma semana.</td></tr>
<tr><th scope="row">c) Perigo, fontes e circunstâncias</th><td>Exigência de tempo concentrada no fechamento, com prazos simultâneos e retrabalho por informação que chega incompleta do canteiro.</td></tr>
<tr><th scope="row">d) Possíveis lesões ou agravos</th><td>Agravos à saúde relacionados à sobrecarga de trabalho, descritos pelo responsável pela avaliação.</td></tr>
<tr><th scope="row">e) Grupos expostos</th><td>Equipe de medição, com o número de trabalhadores do setor.</td></tr>
<tr><th scope="row">f) Medidas implementadas</th><td>Calendário de fechamento divulgado no início do mês; conferência prévia dos boletins.</td></tr>
<tr><th scope="row">g) Caracterização da exposição</th><td>Recorrente, na última semana de cada mês.</td></tr>
<tr><th scope="row">h) Dados da avaliação</th><td>Resultado da avaliação ergonômica preliminar do setor, com data e método.</td></tr>
<tr><th scope="row">i) Avaliação e classificação</th><td>Severidade, probabilidade e nível de risco pelos critérios do documento da organização.</td></tr>
</tbody>
</table></div>
<p>No plano de ação, a mesma situação vira medidas com data e dono: escalonar os fechamentos, definir o prazo de entrega dos dados de campo, redistribuir contratos. A medida precisa atacar a causa na organização do trabalho.</p>
</section>
<section id="nao-exige">
<h2>O que o Ministério do Trabalho diz que não é exigido</h2>
<p>O documento de perguntas e respostas sobre o GRO e o PGR, publicado pelo Ministério em 30 de abril de 2026, tem caráter orientativo e esclarece alguns pontos:</p>
<ul>
<li><strong>Questionário não é obrigatório.</strong> Quando usado, o resultado isolado não basta como evidência: ele precisa ser analisado e incorporado à avaliação ergonômica preliminar ou ao inventário.</li>
<li><strong>Não há profissional exclusivo definido.</strong> Quem elabora precisa ter conhecimento técnico compatível com a complexidade dos riscos.</li>
<li><strong>Não há periodicidade própria.</strong> Vale a regra geral de revisão da avaliação de riscos.</li>
<li><strong>Empresa dispensada de PGR também avalia.</strong> Para microempresas e empresas de pequeno porte de graus de risco 1 e 2 dispensadas do programa, a avaliação ergonômica preliminar passa a ser o documento que evidencia o processo. Veja <a href="/conteudos/mei-pequena-empresa-precisa-de-pgr/">quando o MEI e a pequena empresa precisam de PGR</a>.</li>
</ul>
</section>
<section id="revisao">
<h2>Quando rever o PGR</h2>
<p>O item 1.5.4.4.6 manda rever a avaliação de riscos a cada dois anos ou quando ocorrer uma destas situações: implementação das medidas de prevenção, para avaliar o risco residual; mudanças em tecnologias, ambientes, processos ou organização do trabalho; medidas inadequadas, insuficientes ou ineficazes; acidentes ou doenças relacionadas ao trabalho; mudança nos requisitos legais; e solicitação justificada dos trabalhadores ou da CIPA. Organizações com certificação em sistema de gestão de segurança e saúde no trabalho podem adotar até três anos (1.5.4.4.6.1).</p>
<p>A nova redação da NR-1 é uma mudança nos requisitos legais. Um PGR anterior a 26 de maio de 2026 que não trate das condições de trabalho nos termos da NR-17 precisa de revisão. Em obras, o programa também segue a NR-18: veja o guia sobre <a href="/conteudos/pgr-construcao-civil-nr-18/">PGR na construção civil</a>.</p>
</section>
"""
        + fontes([
            (MTE_NR1, "NR-1, Disposições Gerais e Gerenciamento de Riscos Ocupacionais, texto vigente (Ministério do Trabalho e Emprego)"),
            (MTE_QA, "Perguntas e respostas sobre o GRO e o PGR, primeira rodada, 30 de abril de 2026 (Ministério do Trabalho e Emprego)"),
            (MTE_NRS, "Normas Regulamentadoras vigentes, incluindo a NR-17 (Ministério do Trabalho e Emprego)"),
        ]),
        "tools": "",
        "decision": decision(
            "Coloque os fatores psicossociais no seu PGR",
            "Envie o PGR atual, a lista de setores e funções e a data da última revisão. A resposta indica o que falta no inventário, no plano de ação e nos critérios.",
            PGR_REV, "Solicitar revisão do PGR", "guia-psicossociais-revisao-pgr",
            f'Se a empresa ainda não tem o programa, veja a <a href="{PGR}">elaboração do PGR</a>. Se já tem, a <a href="{PGR_REV}">revisão e atualização do PGR</a> confere o inventário e o plano de ação com a redação vigente da NR-1.',
            "o PGR da sua empresa",
        ),
        "aside": [("/conteudos/mei-pequena-empresa-precisa-de-pgr/", "MEI e pequena empresa precisam de PGR?"), ("/conteudos/pgr-construcao-civil-nr-18/", "PGR na construção civil")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ S2
    {
        "slug": "mei-pequena-empresa-precisa-de-pgr",
        "bridge": "elaboracao-pgr",
        "theme": "Segurança do trabalho",
        "stage": "antes",
        "reason": "Pergunta direta de quem abre empresa ou recebe exigência de contratante; entrega o roteiro de decisão pela NR-1 e leva à elaboração do PGR.",
        "title": "MEI e pequena empresa precisam de PGR?",
        "h1": "MEI e pequena empresa precisam de PGR? O que a NR-1 dispensa e o que continua valendo",
        "description": "O MEI está dispensado de elaborar o PGR. Microempresas e empresas de pequeno porte, só em condições específicas da NR-1. Veja o roteiro de decisão.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "mei precisa de pgr microempresa epp pequena empresa precisa de pgr dispensa nr-1 grau de risco 1 e 2 declaração de inexistência de risco dir pcmso aso contratante exige pgr do mei",
        "toc": [("resposta", "Resposta curta"), ("roteiro", "Roteiro de decisão"), ("continua", "O que continua valendo"), ("contratante", "Quando o contratante pede"), ("fontes", "Fontes")],
        "body": f"""
<section id="resposta">
<h2>Resposta curta</h2>
<p><strong>MEI:</strong> está dispensado de elaborar o PGR (NR-1, item 1.8.1). A dispensa não alcança quem o contrata: a organização contratante deve incluí-lo nas suas ações de prevenção e no seu PGR quando ele atua nas dependências dela ou em local previamente convencionado em contrato (item 1.8.1.1).</p>
<p><strong>Microempresa e empresa de pequeno porte:</strong> ficam dispensadas apenas quando três condições ocorrem juntas (item 1.8.4): graus de risco 1 ou 2; nenhuma exposição ocupacional a agentes físicos, químicos e biológicos identificada no levantamento preliminar de perigos, em conformidade com a NR-9; e declaração das informações digitais de segurança e saúde no trabalho, na forma do item 1.6.1.</p>
<p>Fora dessas hipóteses, a empresa elabora o PGR. Construtoras, por exemplo, costumam estar em graus de risco mais altos: confira o grau da atividade pelo CNAE no quadro da NR-4.</p>
</section>
<section id="roteiro">
<h2>Roteiro de decisão</h2>
<div class="table-scroll"><table>
<caption>Roteiro para saber se a empresa elabora o PGR</caption>
<thead><tr><th scope="col">Pergunta</th><th scope="col">Se a resposta for sim</th><th scope="col">Se for não</th></tr></thead>
<tbody>
<tr><th scope="row">1. É MEI?</th><td>Dispensado de elaborar o PGR. Siga para o que continua valendo.</td><td>Vá para a pergunta 2.</td></tr>
<tr><th scope="row">2. É microempresa ou empresa de pequeno porte?</th><td>Vá para a pergunta 3.</td><td>Elabora o PGR.</td></tr>
<tr><th scope="row">3. O grau de risco da atividade é 1 ou 2?</th><td>Vá para a pergunta 4.</td><td>Elabora o PGR.</td></tr>
<tr><th scope="row">4. O levantamento preliminar encontrou exposição a agente físico, químico ou biológico?</th><td>Elabora o PGR.</td><td>Vá para a pergunta 5.</td></tr>
<tr><th scope="row">5. A empresa declarou as informações digitais (item 1.6.1)?</th><td>Dispensada de elaborar o PGR.</td><td>A dispensa depende da declaração. Sem ela, elabora o PGR.</td></tr>
</tbody>
</table></div>
<p>A declaração é feita na ferramenta de avaliação de risco do PGR mantida pelo governo federal, que emite a Declaração de Inexistência de Risco, uma por estabelecimento, segundo o tutorial do Ministério do Trabalho e Emprego. As informações declaradas devem ser divulgadas aos trabalhadores (item 1.8.4.1).</p>
</section>
<section id="continua">
<h2>O que continua valendo para quem está dispensado</h2>
<ul>
<li><strong>As demais normas.</strong> A dispensa é só da elaboração do PGR e não afasta o cumprimento das outras disposições das normas regulamentadoras (item 1.8.5).</li>
<li><strong>Exames e ASO.</strong> A dispensa do PCMSO, prevista no item 1.8.6 para quem também não identifica riscos relacionados a fatores ergonômicos, não desobriga dos exames médicos nem da emissão do Atestado de Saúde Ocupacional.</li>
<li><strong>Condições de trabalho.</strong> Segundo as perguntas e respostas do Ministério, de caráter orientativo, todas as empresas fazem a avaliação ergonômica preliminar da NR-17, que inclui os fatores psicossociais. Para a empresa dispensada do PGR, essa avaliação é o documento que evidencia o processo. Veja <a href="/conteudos/riscos-psicossociais-pgr-nr-1/">o que a NR-1 exige sobre riscos psicossociais</a>.</li>
<li><strong>Mudança de situação.</strong> Novo processo, novo produto ou nova atividade que traga exposição a agente físico, químico ou biológico encerra a condição da dispensa.</li>
</ul>
</section>
<section id="contratante">
<h2>Quando o contratante pede o PGR</h2>
<p>É comum a tomadora de serviço exigir documentos de segurança de quem entra na sua obra ou planta. A NR-1 atribui à contratante do MEI a inclusão dele no programa dela. Para prestadores que não são MEI, o contrato e as normas do setor definem o que precisa ser apresentado. Em canteiros de obras, o PGR segue também a NR-18: veja o guia sobre <a href="/conteudos/pgr-construcao-civil-nr-18/">PGR na construção civil</a>.</p>
<p>Antes de responder ao contratante, confira três coisas: o porte da empresa, o grau de risco da atividade que será executada e se a atividade expõe a agentes físicos, químicos ou biológicos.</p>
</section>
"""
        + fontes([
            (MTE_NR1, "NR-1, itens 1.8.1 a 1.8.7, tratamento diferenciado ao MEI, à ME e à EPP (Ministério do Trabalho e Emprego)"),
            (MTE_DIR, "Tutorial de acesso e utilização da Declaração de Inexistência de Risco (Ministério do Trabalho e Emprego)"),
            (MTE_QA, "Perguntas e respostas sobre o GRO e o PGR, 30 de abril de 2026 (Ministério do Trabalho e Emprego)"),
            (MTE_NRS, "Normas Regulamentadoras vigentes, incluindo NR-4, NR-9 e NR-17 (Ministério do Trabalho e Emprego)"),
        ]),
        "tools": "",
        "decision": decision(
            "Confirme se a sua empresa elabora o PGR",
            "Envie o CNAE, o porte, o número de trabalhadores e a descrição das atividades. A resposta indica se o programa é devido e qual é o escopo.",
            PGR, "Solicitar o PGR", "guia-mei-pgr-elaboracao",
            f'A <a href="{PGR}">elaboração do PGR</a> da CONFENGE entrega o inventário de riscos e o plano de ação da empresa ou da obra.',
            "o PGR da sua empresa",
        ),
        "aside": [("/conteudos/pgr-obrigatorio/", "Regra geral do PGR na NR-1"), ("/conteudos/riscos-psicossociais-pgr-nr-1/", "Riscos psicossociais no PGR"), ("/conteudos/pgr-construcao-civil-nr-18/", "PGR na construção civil")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ I2
    {
        "slug": "recarga-veiculo-eletrico-condominio",
        "bridge": "projeto-eletrico",
        "theme": "Instalações prediais",
        "stage": "antes",
        "reason": "Demanda crescente de síndicos e condôminos sobre carregador de veículo elétrico; entrega a conta de carga e a lista de verificação do projeto e leva ao projeto elétrico.",
        "title": "Recarga de carro elétrico em condomínio: projeto",
        "h1": "Recarga de veículo elétrico em condomínio: o que o projeto elétrico precisa resolver",
        "description": "Carregador de carro elétrico na garagem do condomínio: conta de carga, o que o projeto define, regras do Corpo de Bombeiros de Santa Catarina e a lei paulista.",
        "image": "/assets/tool-showcase/diagrama-unifilar.jpg",
        "image_alt": "Ilustração da ferramenta de diagrama unifilar da CONFENGE",
        "search": "recarga veículo elétrico condomínio carregador carro elétrico garagem prédio nbr 17019 nbr 5410 wallbox projeto elétrico síndico assembleia corpo de bombeiros in 23 cbmsc lei 18403 são paulo vaga",
        "toc": [("carga", "A conta de carga"), ("projeto", "O que o projeto define"), ("checklist", "Lista de verificação"), ("regras", "Regras estaduais"), ("fontes", "Fontes")],
        "body": f"""
<section id="carga">
<h2>A conta que vem antes de tudo: a carga</h2>
<p>Uma estação de recarga em corrente alternada é uma carga alta e de longa duração. Um exemplo, com valores ilustrativos: um ponto monofásico de 7,4 kW em 220 V puxa cerca de 34 A (7.400 W divididos por 220 V dão 33,6 A) durante horas seguidas. Dez pontos iguais ligados ao mesmo tempo, sem nenhum controle, somam 74 kW.</p>
<p>A entrada de energia, o transformador e os alimentadores do prédio foram dimensionados para a demanda prevista no projeto original. Por isso a primeira pergunta é quanto de folga existe na instalação, e a segunda é como distribuir essa folga entre os interessados. A resposta sai da medição ou do cálculo de demanda do edifício, e não da potência do carregador escolhido pelo primeiro morador.</p>
</section>
<section id="projeto">
<h2>O que o projeto elétrico define</h2>
<ul>
<li><strong>De onde vem a energia.</strong> Do medidor da unidade, de um quadro coletivo com medição individualizada ou de uma infraestrutura comum preparada para expansão.</li>
<li><strong>Demanda e folga.</strong> Quanto a entrada, o transformador e os barramentos suportam, e se é preciso pedir aumento de carga à distribuidora.</li>
<li><strong>Circuito e proteção de cada ponto.</strong> Circuito exclusivo, condutores, queda de tensão no percurso até a vaga, disjuntor, dispositivo diferencial e proteção contra surtos, conforme a ABNT NBR 5410 e a ABNT NBR 17019, que trata da alimentação de veículos elétricos.</li>
<li><strong>Gerenciamento de carga.</strong> Limitar ou alternar a potência entre os pontos permite atender mais vagas com a mesma entrada.</li>
<li><strong>Caminho dos cabos.</strong> Eletrocalhas, prumadas e travessias de lajes e paredes, com a recomposição das vedações corta-fogo quando existirem.</li>
<li><strong>Desligamento e sinalização.</strong> Onde fica o seccionamento e como ele é identificado.</li>
</ul>
<p>O projeto também deixa escrito o critério de expansão: quantos pontos a infraestrutura comporta e o que precisa ser feito para passar disso. Sem esse critério, as primeiras instalações consomem a folga e as seguintes ficam sem resposta.</p>
</section>
<section id="checklist">
<h2>Lista de verificação para o síndico</h2>
<div class="table-scroll"><table>
<caption>O que pedir antes de autorizar pontos de recarga</caption>
<thead><tr><th scope="col">Item</th><th scope="col">O que conferir</th></tr></thead>
<tbody>
<tr><th scope="row">Levantamento da instalação existente</th><td>Diagrama unifilar atualizado, capacidade da entrada e demanda medida ou calculada.</td></tr>
<tr><th scope="row">Projeto elétrico</th><td>Circuitos, proteções, percurso dos cabos, critério de gerenciamento de carga e limite de pontos.</td></tr>
<tr><th scope="row">Responsabilidade técnica</th><td>ART ou RRT de projeto e de execução, em nome de profissional habilitado.</td></tr>
<tr><th scope="row">Distribuidora</th><td>Consulta sobre aumento de carga ou alteração do padrão de entrada, quando o cálculo indicar.</td></tr>
<tr><th scope="row">Corpo de Bombeiros</th><td>Exigências do estado para locais com recarga e a regularização depois da execução.</td></tr>
<tr><th scope="row">Regra interna</th><td>Como o condomínio autoriza, quem paga a infraestrutura comum e como a energia é medida e cobrada.</td></tr>
<tr><th scope="row">Entrega</th><td>Documentação conforme construído, ensaios da instalação e orientação de uso e manutenção.</td></tr>
</tbody>
</table></div>
<p>A obra de cada ponto dentro da garagem segue o rito de reformas do prédio. Veja <a href="/conteudos/reforma-em-condominio-sindico/">o que o síndico deve exigir em uma reforma</a>.</p>
</section>
<section id="regras">
<h2>Regras estaduais confirmadas em fonte oficial</h2>
<h3>Santa Catarina: Instrução Normativa 23 do Corpo de Bombeiros Militar</h3>
<p>A IN 23 do CBMSC trata dos locais com sistema de alimentação para veículos elétricos e vale a partir de 25 de junho de 2026. Entre as exigências do texto:</p>
<ul>
<li>as instalações atendem a NBR 5410 e a NBR 17019 (art. 7º);</li>
<li>o modo 1 de recarga não é admitido, o modo 2 fica restrito a áreas externas, a critério do responsável técnico e com proteção, e os modos 3 e 4 não têm restrição (art. 8º);</li>
<li>há ponto de desligamento manual por pavimento, a até 5 m da escada ou do acesso, instalado entre 0,90 m e 1,35 m de altura (art. 9º), e seccionamento junto ao quadro geral (art. 12);</li>
<li>locais cobertos recebem detecção automática de incêndio, observadas as dispensas da própria instrução (art. 17);</li>
<li>depois da execução, o sistema é regularizado no sistema eletrônico do CBMSC com relatório e documento de responsabilidade técnica (art. 38), e cada novo ponto pede nova regularização (art. 39);</li>
<li>edificações que já tinham recarga instalada têm dois anos para se adequar (art. 40).</li>
</ul>
<h3>São Paulo: Lei estadual 18.403, de 18 de fevereiro de 2026</h3>
<p>A lei paulista assegura ao condômino o direito de instalar, às suas expensas, estação de recarga individual na vaga privativa. Os requisitos do art. 1º são a compatibilidade com a carga elétrica da unidade, o atendimento às normas da distribuidora e da ABNT, a execução por profissional habilitado com ART ou RRT e a comunicação formal prévia ao condomínio. A convenção pode disciplinar a instalação, mas não pode proibi-la sem justificativa técnica ou de segurança fundamentada e documentada. Para novos empreendimentos, a lei prevê capacidade mínima a ser regulamentada pelo Executivo.</p>
<h3>Outros estados</h3>
<p>Outros Corpos de Bombeiros têm regras próprias ou em elaboração. Consulte a norma vigente no seu estado antes de fechar o projeto, porque as exigências de desligamento, detecção e regularização mudam de um para outro.</p>
</section>
"""
        + fontes([
            ("https://documentoscbmsc.cbm.sc.gov.br/uploads/0912df71b35fd3950a4a14dc84adb44a.pdf", "Instrução Normativa 23, locais com sistema de alimentação para veículos elétricos (Corpo de Bombeiros Militar de Santa Catarina)"),
            ("https://www.al.sp.gov.br/repositorio/legislacao/lei/2026/compilacao-lei-18403-18.02.2026.html", "Lei 18.403, de 18 de fevereiro de 2026 (Assembleia Legislativa do Estado de São Paulo)"),
            (ABNT, "ABNT NBR 5410 e ABNT NBR 17019, edições vigentes no catálogo da ABNT"),
        ], "As normas da ABNT são citadas pelo tema que tratam; confira a edição vigente no catálogo."),
        "tools": "",
        "decision": decision(
            "Comece pelo diagrama da instalação existente",
            "Desenhe o diagrama unifilar da entrada e dos quadros do prédio. Ele é a base da conta de folga e do projeto dos pontos de recarga.",
            "/ferramentas/diagrama-unifilar/", "Montar o diagrama unifilar", "guia-recarga-ve-diagrama",
            f'O <a href="{ELETRICO}">projeto elétrico</a> da CONFENGE define a infraestrutura de recarga, as proteções e o critério de expansão. Para o condomínio que precisa organizar o pedido de vários moradores, veja a <a href="{CONDOMINIOS}">engenharia para condomínios</a>.',
            "a recarga no seu prédio",
        ),
        "aside": [("/conteudos/queda-de-tensao-calculo/", "Como calcular a queda de tensão"), ("/conteudos/reforma-em-condominio-sindico/", "Reforma em condomínio: o que exigir")],
        "tool_backlinks": [("ferramentas/diagrama-unifilar/index.html", "Vai instalar carregador de carro elétrico no prédio? Veja <a href=\"/conteudos/recarga-veiculo-eletrico-condominio/\">o que o projeto de recarga em condomínio precisa resolver</a>.")],
    },
    # ------------------------------------------------------------------ N3
    {
        "slug": "plano-manutencao-predial-nbr-5674",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Condomínios",
        "stage": "durante",
        "reason": "Busca de síndicos e administradoras por modelo de plano de manutenção; entrega a tabela-modelo e leva à inspeção predial que alimenta o plano.",
        "title": "Plano de manutenção predial pela NBR 5674: modelo",
        "h1": "Plano de manutenção predial pela NBR 5674: como montar, com modelo de tabela",
        "description": "Como montar o plano de manutenção do prédio pela ABNT NBR 5674: o que entra, quem executa, como registrar e um modelo de tabela para adaptar ao seu condomínio.",
        "image": "/assets/tool-showcase/relatorio-fotografico-vistoria.jpg",
        "image_alt": "Ilustração da ferramenta de relatório fotográfico de vistoria da CONFENGE",
        "search": "plano de manutenção predial nbr 5674 modelo tabela programa de manutenção preventiva condomínio síndico periodicidade manual de uso operação e manutenção registro manutenção prédio planilha",
        "toc": [("para-que", "Para que serve"), ("partes", "O que entra"), ("modelo", "Modelo de tabela"), ("registro", "Registros"), ("inspecao", "Plano e inspeção"), ("fontes", "Fontes")],
        "body": f"""
<section id="para-que">
<h2>Para que serve o plano</h2>
<p>A ABNT NBR 5674 trata da gestão da manutenção de edificações. A ideia central é simples: o prédio tem um programa escrito que diz o que é feito, com que frequência, por quem e como fica registrado. Sem o programa, a manutenção vira resposta a defeito, o custo aparece de surpresa e ninguém consegue demonstrar depois o que foi feito.</p>
<p>No condomínio, o Código Civil atribui ao síndico diligenciar a conservação e a guarda das partes comuns (art. 1.348, inciso V). O plano é o instrumento que mostra essa diligência.</p>
</section>
<section id="partes">
<h2>O que entra no plano</h2>
<ul>
<li><strong>Inventário dos sistemas.</strong> Estrutura, fachada, cobertura, impermeabilização, instalações hidráulicas e sanitárias, elétrica, proteção contra descargas atmosféricas, combate a incêndio, elevadores, gás, portões, bombas, reservatórios e áreas de lazer.</li>
<li><strong>Atividades por sistema.</strong> A manutenção rotineira, de serviços constantes e simples; a preventiva, programada com antecedência; e a corretiva, que responde a uma falha.</li>
<li><strong>Periodicidade.</strong> Vem do manual de uso, operação e manutenção entregue pela construtora, das instruções dos fabricantes, dos contratos de manutenção e das regras locais, como as do Corpo de Bombeiros e da vigilância sanitária.</li>
<li><strong>Quem executa.</strong> A equipe do próprio prédio para as tarefas simples, uma empresa capacitada para serviços que pedem treinamento e uma empresa especializada, com responsável técnico, para sistemas como elevadores, proteção contra incêndio, elétrica e estrutura.</li>
<li><strong>Como registrar.</strong> O documento que comprova cada atividade e onde ele fica guardado.</li>
<li><strong>Previsão de recursos.</strong> O orçamento anual que acompanha o programa.</li>
</ul>
</section>
<section id="modelo">
<h2>Modelo de tabela</h2>
<p>A tabela abaixo é um ponto de partida. <strong>As periodicidades são exemplos ilustrativos</strong> e não substituem o manual do prédio, as instruções dos fabricantes e as exigências locais. Troque cada linha pelo que vale para a sua edificação.</p>
<div class="table-scroll"><table>
<caption>Modelo ilustrativo de programa de manutenção predial</caption>
<thead><tr><th scope="col">Sistema</th><th scope="col">Atividade</th><th scope="col">Periodicidade de exemplo</th><th scope="col">Quem executa</th><th scope="col">Registro</th></tr></thead>
<tbody>
<tr><th scope="row">Cobertura e calhas</th><td>Limpeza de calhas, ralos e condutores; verificação de telhas e rufos</td><td>Antes e depois do período de chuvas</td><td>Equipe local</td><td>Lista de verificação com fotos</td></tr>
<tr><th scope="row">Fachada</th><td>Verificação de fissuras, peças soltas, juntas e selantes</td><td>Anual</td><td>Empresa especializada</td><td>Relatório com fotos e localização</td></tr>
<tr><th scope="row">Impermeabilização</th><td>Verificação de lajes expostas, jardineiras e reservatórios</td><td>Anual</td><td>Empresa capacitada</td><td>Relatório de vistoria</td></tr>
<tr><th scope="row">Reservatórios de água</th><td>Limpeza e desinfecção; conferência de boias e tampas</td><td>Semestral</td><td>Empresa capacitada</td><td>Certificado do serviço</td></tr>
<tr><th scope="row">Bombas e pressurização</th><td>Teste de funcionamento, alternância e verificação de vazamentos</td><td>Mensal</td><td>Equipe local ou empresa capacitada</td><td>Ficha de inspeção</td></tr>
<tr><th scope="row">Instalação elétrica</th><td>Inspeção dos quadros, reaperto de conexões e teste dos dispositivos diferenciais</td><td>Anual</td><td>Empresa especializada</td><td>Relatório com responsável técnico</td></tr>
<tr><th scope="row">Proteção contra descargas atmosféricas</th><td>Inspeção do sistema e medições previstas em norma</td><td>Conforme a norma do sistema e o laudo anterior</td><td>Empresa especializada</td><td>Laudo com ART</td></tr>
<tr><th scope="row">Combate a incêndio</th><td>Inspeção de extintores, hidrantes, iluminação de emergência, alarme e portas corta-fogo</td><td>Mensal para a verificação visual; demais prazos pela norma de cada sistema</td><td>Equipe local e empresa especializada</td><td>Fichas e relatórios</td></tr>
<tr><th scope="row">Elevadores</th><td>Manutenção preventiva contratada</td><td>Mensal</td><td>Empresa especializada</td><td>Ordem de serviço da conservadora</td></tr>
<tr><th scope="row">Estrutura e garagens</th><td>Verificação de fissuras, armadura exposta, infiltrações e juntas</td><td>Anual</td><td>Empresa especializada</td><td>Relatório com fotos</td></tr>
</tbody>
</table></div>
<p>Acrescente duas colunas para o controle do dia a dia: a data da última execução e a data da próxima. Elas mostram o que está vencido.</p>
</section>
<section id="registro">
<h2>Registros: o que guardar</h2>
<p>Cada atividade gera um documento: lista de verificação assinada, ordem de serviço, nota fiscal, relatório, certificado ou laudo com ART. Guarde por sistema e por data, junto com os contratos de manutenção e os manuais. Esses registros são pedidos em três situações: na troca de síndico ou de administradora, na discussão de garantia com a construtora e quando há um sinistro.</p>
<p>Fotos datadas ajudam a comparar a evolução de uma fissura ou de uma infiltração de um ano para o outro.</p>
</section>
<section id="inspecao">
<h2>Plano de manutenção e inspeção predial</h2>
<p>As duas coisas se completam. A inspeção predial avalia o estado de conservação e de funcionamento do prédio, classifica as irregularidades por prioridade e aponta o que precisa mudar no programa de manutenção. Veja como ela funciona no guia da <a href="/conteudos/inspecao-predial-nbr-16747/">inspeção predial pela NBR 16747</a> e confira <a href="/conteudos/inspecao-predial-e-obrigatoria/">quando a inspeção é obrigatória por lei</a>.</p>
<p>Um plano montado sem nunca ter havido inspeção repete o manual. O plano revisado depois da inspeção trata do prédio como ele está hoje.</p>
</section>
"""
        + fontes([
            (ABNT, "ABNT NBR 5674, Manutenção de edificações, edição vigente no catálogo da ABNT"),
            (PLANALTO_CC, "Código Civil, art. 1.348, competências do síndico (Planalto)"),
        ], "A norma é citada pela estrutura geral do programa de manutenção; confira no catálogo a edição vigente antes de usar o número de um item."),
        "tools": "",
        "decision": decision(
            "Parta do estado real do prédio",
            "Envie o manual do proprietário, os contratos de manutenção vigentes e a idade da edificação. A resposta indica o que a inspeção precisa cobrir e como o plano fica organizado.",
            INSPECAO, "Solicitar inspeção predial", "guia-plano-manutencao-inspecao",
            f'A <a href="{INSPECAO}">inspeção e diagnóstico de edificações</a> da CONFENGE entrega as irregularidades por prioridade, base do programa de manutenção. Para a rotina do síndico, veja a <a href="{CONDOMINIOS}">engenharia para condomínios</a>.',
            "a manutenção do seu prédio",
        ),
        "aside": [("/conteudos/inspecao-predial-e-obrigatoria/", "Inspeção predial é obrigatória?"), ("/conteudos/inspecao-predial-nbr-16747/", "Inspeção predial pela NBR 16747")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ N4
    {
        "slug": "inspecao-predial-e-obrigatoria",
        "bridge": "inspecao-diagnostico-edificacoes",
        "theme": "Patologias e inspeção",
        "stage": "antes",
        "reason": "Pergunta direta de síndicos e proprietários; entrega o estado da lei federal e exemplos municipais conferidos em fonte oficial e leva à inspeção predial.",
        "title": "Inspeção predial é obrigatória? O que diz a lei",
        "h1": "Inspeção predial é obrigatória? Leis municipais e o projeto federal em tramitação",
        "description": "Não há lei federal em vigor que obrigue a inspeção predial periódica. Veja o projeto que tramita no Senado e as regras do Rio de Janeiro e de Fortaleza.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "inspeção predial é obrigatória lei inspeção predial periodicidade autovistoria rio de janeiro lei fortaleza certificado de inspeção predial projeto de lei senado laudo de inspeção técnica lite prazo síndico",
        "toc": [("resposta", "Resposta curta"), ("federal", "Projeto federal"), ("municipios", "Rio e Fortaleza"), ("conferir", "Como conferir"), ("sem-lei", "Sem lei local"), ("fontes", "Fontes")],
        "body": f"""
<section id="resposta">
<h2>Resposta curta</h2>
<p>Depende da cidade. Em 5 de dezembro de 2026, <strong>não há lei federal em vigor</strong> que obrigue a inspeção predial periódica em todo o país. A obrigação, onde existe, vem de lei municipal ou estadual, e cada uma define quais edificações entram, de quanto em quanto tempo e o que é entregue ao poder público.</p>
<p>A ABNT NBR 16747 diz como a inspeção é feita, mas não fixa periodicidade. Veja o método no guia da <a href="/conteudos/inspecao-predial-nbr-16747/">inspeção predial pela NBR 16747</a>.</p>
</section>
<section id="federal">
<h2>O projeto federal em tramitação</h2>
<p>O Projeto de Lei 159/2026 é o substitutivo da Câmara dos Deputados ao Projeto de Lei do Senado 491/2011. A Comissão de Desenvolvimento Regional do Senado aprovou o texto em 7 de abril de 2026. Na consulta de 5 de dezembro de 2026, a matéria constava como pronta para deliberação do Plenário. Ainda não é lei.</p>
<p>Segundo o texto aprovado na comissão e a notícia oficial do Senado, o projeto:</p>
<ul>
<li>cria o Laudo de Inspeção Técnica de Edificação (Lite);</li>
<li>prevê a primeira inspeção dez anos depois do habite-se e as seguintes a cada dez anos, com possibilidade de o órgão fiscalizador fixar intervalos menores;</li>
<li>exclui barragens, estádios de futebol e residências unifamiliares;</li>
<li>prevê penalidades, com multa definida em lei municipal.</li>
</ul>
<p>O texto pode mudar até a votação final e depende de sanção. Não programe a inspeção do seu prédio por esses prazos enquanto o projeto não virar lei.</p>
</section>
<section id="municipios">
<h2>Dois exemplos confirmados em fonte oficial</h2>
<h3>Rio de Janeiro</h3>
<p>A página de serviços da Prefeitura do Rio informa que a autovistoria é feita com intervalo máximo de cinco anos, com base na Lei Complementar 126/2013, alterada pela Lei Complementar 227/2021, na Lei estadual 6.400/2013 e no Decreto 37.426/2013. O responsável pelo imóvel comunica à prefeitura a realização da vistoria, feita por profissional habilitado com ART ou RRT. Para edificações esportivas com capacidade acima de 500 pessoas, a página indica dois anos.</p>
<h3>Fortaleza</h3>
<p>A Lei 9.913/2012, regulamentada pelo Decreto 13.616/2015, exige a inspeção e o Certificado de Inspeção Predial, emitido pela secretaria municipal de urbanismo e meio ambiente. O decreto alcança, entre outras, edificações multirresidenciais com três ou mais pavimentos, edificações de uso comercial, industrial e institucional e as de uso coletivo. A periodicidade segue a idade da edificação:</p>
<div class="table-scroll"><table>
<caption>Periodicidade da inspeção predial em Fortaleza (Decreto 13.616/2015, art. 4º)</caption>
<thead><tr><th scope="col">Edificação</th><th scope="col">Intervalo</th></tr></thead>
<tbody>
<tr><th scope="row">Com mais de 50 anos</th><td>Anual</td></tr>
<tr><th scope="row">Entre 31 e 50 anos</th><td>A cada 2 anos</td></tr>
<tr><th scope="row">Entre 21 e 30 anos e, em qualquer idade, edificações comerciais, industriais, privadas não residenciais, clubes de entretenimento e edificações públicas</th><td>A cada 3 anos</td></tr>
<tr><th scope="row">Com até 20 anos</th><td>A cada 5 anos</td></tr>
</tbody>
</table></div>
<p>Outras cidades e estados têm leis próprias. Este guia cita apenas as regras conferidas no texto oficial.</p>
</section>
<section id="conferir">
<h2>Como conferir a regra da sua cidade</h2>
<ol>
<li>Procure no portal de legislação da Câmara Municipal e da prefeitura por inspeção predial, autovistoria, vistoria técnica e laudo de estabilidade.</li>
<li>Verifique se há lei estadual sobre o tema e o que o Corpo de Bombeiros exige para o auto de vistoria.</li>
<li>Leia o artigo que define quais edificações entram: uso, número de pavimentos, área e idade.</li>
<li>Anote a periodicidade, a contagem do prazo, o documento a entregar, o canal de entrega e a penalidade.</li>
<li>Confira se existe decreto regulamentador. Sem ele, algumas leis não têm procedimento definido.</li>
</ol>
</section>
<section id="sem-lei">
<h2>E quando a cidade não tem lei?</h2>
<p>A falta de lei local não elimina o dever de conservar. O Código Civil atribui ao síndico diligenciar a conservação e a guarda das partes comuns (art. 1.348, inciso V), e o proprietário responde pelo estado do imóvel. A inspeção periódica é a forma de saber o que precisa ser feito antes que um defeito vire acidente ou obra de emergência, e é ela que alimenta o <a href="/conteudos/plano-manutencao-predial-nbr-5674/">plano de manutenção predial</a>.</p>
</section>
"""
        + fontes([
            ("https://www25.senado.leg.br/web/atividade/materias/-/materia/172470", "Projeto de Lei 159/2026, tramitação (Senado Federal)"),
            ("https://www12.senado.leg.br/noticias/materias/2026/04/07/comissao-aprova-projeto-que-cria-laudo-de-inspecao-periodica-de-edificios", "Comissão aprova projeto que cria laudo de inspeção periódica de edifícios, 7 de abril de 2026 (Agência Senado)"),
            ("https://carioca.rio/servicos/comunicacao-de-autovistoria/", "Comunicação de autovistoria (Prefeitura do Rio de Janeiro)"),
            ("https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/catalogodeservico/legislacao_especifica_-_inspecao_predial_0.pdf", "Legislação específica de inspeção predial, Lei 9.913/2012 e Decreto 13.616/2015 (Prefeitura de Fortaleza)"),
            (PLANALTO_CC, "Código Civil, art. 1.348 (Planalto)"),
        ]),
        "tools": "",
        "decision": decision(
            "Saiba o que a inspeção do seu prédio precisa cobrir",
            "Envie a cidade, a idade da edificação, o número de pavimentos e os problemas já percebidos. A resposta indica o escopo da inspeção.",
            INSPECAO, "Solicitar inspeção predial", "guia-inspecao-obrigatoria-inspecao",
            f'A <a href="{INSPECAO}">inspeção e diagnóstico de edificações</a> da CONFENGE entrega o laudo com as irregularidades classificadas por prioridade. A vistoria presencial é feita no litoral catarinense; em outras regiões, depende de proposta.',
            "a inspeção do seu prédio",
        ),
        "aside": [("/conteudos/plano-manutencao-predial-nbr-5674/", "Plano de manutenção predial: modelo"), ("/conteudos/inspecao-predial-nbr-16747/", "Inspeção predial pela NBR 16747")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ C1
    {
        "slug": "reforma-em-condominio-sindico",
        "bridge": "engenharia-condominios",
        "theme": "Condomínios",
        "stage": "durante",
        "reason": "Dúvida do síndico diante de pedido de obra em unidade; entrega a lista de conferência do lado do condomínio e leva à engenharia para condomínios.",
        "title": "Reforma em condomínio: o que o síndico exige",
        "h1": "Reforma em condomínio: o que o síndico deve exigir antes, durante e depois da obra",
        "description": "Morador avisou que vai reformar? Veja o que o síndico pede antes de autorizar, o que acompanha durante a obra, quando suspender e o que arquivar no fim.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "reforma em condomínio síndico o que exigir obra em apartamento autorização síndico nbr 16280 plano de reforma art rrt quebrar parede morador reforma sem autorização suspender obra documentos",
        "toc": [("papel", "O papel do síndico"), ("lista", "Lista de conferência"), ("durante", "Durante a obra"), ("suspender", "Quando suspender"), ("arquivo", "O que arquivar"), ("fontes", "Fontes")],
        "body": f"""
<section id="papel">
<h2>O papel do síndico</h2>
<p>O Código Civil proíbe o condômino de realizar obras que comprometam a segurança da edificação e de alterar a forma e a cor da fachada (art. 1.336, incisos II e III). Ao síndico cabe cumprir e fazer cumprir a convenção e o regimento e diligenciar a conservação das partes comuns (art. 1.348, incisos IV e V).</p>
<p>A ABNT NBR 16280 organiza esse dever em um rito. Quem reforma entrega, antes de começar, um plano de reforma elaborado por profissional habilitado. O responsável legal pelo prédio recebe, confere se a documentação está completa, pode buscar apoio técnico para a conferência e só então autoriza a entrada de material e de pessoal.</p>
<p>O síndico não aprova o projeto no lugar do profissional que o assina. Ele verifica se existe um responsável técnico, se o que foi declarado é compatível com o prédio e se a obra executada é a que foi comunicada. O conteúdo que o morador precisa preparar está no guia do <a href="/conteudos/laudo-de-reforma/">laudo e plano de reforma</a>.</p>
</section>
<section id="lista">
<h2>Lista de conferência antes de autorizar</h2>
<div class="table-scroll"><table>
<caption>O que o síndico pede e o que confere em cada documento</caption>
<thead><tr><th scope="col">Documento</th><th scope="col">O que conferir</th></tr></thead>
<tbody>
<tr><th scope="row">Plano de reforma</th><td>Descreve o que será feito, onde, com que materiais e em que prazo. Diz de forma expressa se há ou não intervenção em estrutura, vedações, impermeabilização, instalações e fachada.</td></tr>
<tr><th scope="row">ART ou RRT</th><td>Está registrada, em nome do profissional que assina o plano, com o endereço da unidade e a atividade compatível com a obra.</td></tr>
<tr><th scope="row">Desenhos</th><td>Mostram a situação atual e a proposta. Paredes a demolir, furos em lajes e vigas, pontos de água, esgoto, gás e elétrica estão identificados.</td></tr>
<tr><th scope="row">Carga e instalações</th><td>Acréscimos de carga na laje, como banheira, cofre, piso espesso ou aquário, e de carga elétrica, como ar-condicionado, forno ou carregador de veículo, têm verificação declarada.</td></tr>
<tr><th scope="row">Empresa e pessoal</th><td>Identificação de quem executa, lista de trabalhadores e horário, conforme o regimento.</td></tr>
<tr><th scope="row">Logística</th><td>Uso do elevador, proteção das áreas comuns, entrada de material e retirada de entulho.</td></tr>
<tr><th scope="row">Cronograma</th><td>Datas de início e fim e as etapas com ruído ou interrupção de água, gás ou energia.</td></tr>
</tbody>
</table></div>
<p>Se o plano declara que não há intervenção em nenhum sistema do prédio, como em uma pintura interna, a conferência é rápida. Se há demolição de parede, abertura em laje, mudança de ponto hidráulico ou aumento de carga, peça que o plano mostre como o responsável técnico chegou à conclusão de que a intervenção é segura. Nessa hora o apoio de um engenheiro do condomínio evita autorizar no escuro.</p>
</section>
<section id="durante">
<h2>Durante a obra</h2>
<ul>
<li>Mantenha na portaria a autorização, o cronograma e a lista de quem pode entrar.</li>
<li>Confira se o que entra de material combina com o plano. Sacos de argamassa para uma obra declarada como pintura são um sinal de mudança de escopo.</li>
<li>Registre reclamações de vizinhos sobre vibração, infiltração e fissuras, com data e foto.</li>
<li>Combine com o responsável técnico os avisos de etapas críticas, como demolição e teste de impermeabilização.</li>
</ul>
</section>
<section id="suspender">
<h2>Quando suspender</h2>
<p>A NBR 16280 prevê que, se o escopo mudar em relação ao plano entregue, a obra para até nova análise. Na prática, o síndico suspende a entrada de material e de pessoal e notifica o morador por escrito quando:</p>
<ul>
<li>a obra começou sem plano e sem responsável técnico;</li>
<li>o serviço em execução é diferente do que foi comunicado;</li>
<li>aparece dano em área comum ou em unidade vizinha;</li>
<li>há intervenção em elemento estrutural, fachada ou prumada sem previsão no plano.</li>
</ul>
<p>A notificação descreve o fato, anexa as fotos e pede o plano atualizado. Se houver risco aparente, peça uma vistoria técnica antes de liberar a retomada. Quando o conflito chega à discussão de causa e responsabilidade por um dano, veja o guia de <a href="/conteudos/pericia-engenharia-condominio/">perícia de engenharia em condomínio</a>.</p>
</section>
<section id="arquivo">
<h2>O que arquivar no fim</h2>
<p>A norma trata da guarda dos documentos da reforma pelo condomínio. Ao final, peça o termo de encerramento assinado pelo responsável técnico e os desenhos atualizados quando houve mudança de paredes ou de instalações. Arquive por unidade: plano, ART ou RRT, autorização, notificações e termo de encerramento. Atualize o <a href="/conteudos/plano-manutencao-predial-nbr-5674/">plano de manutenção do prédio</a> se a reforma alterou algum sistema comum.</p>
<p>Obras nas áreas comuns seguem outra regra: o Código Civil exige votação conforme o tipo de obra, com dois terços dos condôminos para as voluptuárias e maioria para as úteis, enquanto as necessárias podem ser feitas pelo síndico (art. 1.341).</p>
</section>
"""
        + fontes([
            (PLANALTO_CC, "Código Civil, arts. 1.336, 1.341 e 1.348 (Planalto)"),
            (ABNT, "ABNT NBR 16280, Reforma em edificações, sistema de gestão de reformas, edição vigente no catálogo da ABNT"),
        ]),
        "tools": "",
        "decision": decision(
            "Tenha apoio técnico na conferência dos planos",
            "Envie o plano de reforma recebido, a ART ou RRT e a convenção. A resposta indica o que falta e quais pontos pedem verificação antes da autorização.",
            CONDOMINIOS, "Solicitar apoio de engenharia", "guia-reforma-sindico-condominios",
            f'A <a href="{CONDOMINIOS}">engenharia para condomínios</a> da CONFENGE apoia o síndico na conferência de planos de reforma, em vistorias e na manutenção do prédio. A vistoria presencial é feita no litoral catarinense; em outras regiões, depende de proposta.',
            "as reformas do seu condomínio",
        ),
        "aside": [("/conteudos/laudo-de-reforma/", "Laudo e plano de reforma"), ("/conteudos/plano-manutencao-predial-nbr-5674/", "Plano de manutenção predial: modelo")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ A2
    {
        "slug": "ptam-ou-laudo-de-avaliacao",
        "modified": "2026-12-10",
        "bridge": "avaliacao-imoveis-urbanos",
        "theme": "Avaliação de imóveis",
        "stage": "antes",
        "reason": "Comparação buscada por quem precisa do valor de um imóvel; descreve o que cada norma diz, sem tomar partido, e leva à avaliação de imóveis urbanos.",
        "title": "PTAM ou laudo de avaliação: qual é a diferença",
        "h1": "PTAM ou laudo de avaliação de imóvel: o que cada norma diz e como escolher",
        "description": "PTAM e laudo de avaliação pela NBR 14653 têm origem, autor e conteúdo diferentes. Veja o que diz cada norma, uma comparação lado a lado e o que perguntar antes.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "ptam ou laudo de avaliação diferença parecer técnico de avaliação mercadológica corretor de imóveis laudo de avaliação engenheiro nbr 14653 quem pode avaliar imóvel resolução cofeci 1066 confea 345 avaliação judicial",
        "toc": [("documentos", "Os dois documentos"), ("normas", "O que cada norma diz"), ("comparacao", "Comparação"), ("juizo", "Na avaliação judicial"), ("escolher", "Como escolher"), ("fontes", "Fontes")],
        "body": f"""
<section id="documentos">
<h2>Dois documentos com origens diferentes</h2>
<p>Quem precisa do valor de um imóvel encontra duas ofertas: o Parecer Técnico de Avaliação Mercadológica (PTAM), elaborado por corretor de imóveis, e o laudo de avaliação, elaborado por engenheiro ou arquiteto segundo a ABNT NBR 14653. Os dois chegam a um valor, mas nascem de normas profissionais distintas, com requisitos e fiscalização próprios.</p>
<p>Existe uma discussão antiga entre os conselhos sobre o alcance de cada atribuição. Este guia descreve o que cada norma diz, com a fonte, e não toma partido nessa discussão.</p>
</section>
<section id="normas">
<h2>O que cada norma diz</h2>
<h3>Corretores de imóveis</h3>
<p>A Lei 6.530/1978 atribui ao corretor a intermediação na compra, venda, permuta e locação de imóveis e diz que ele pode, ainda, opinar quanto à comercialização imobiliária (art. 3º). A Resolução Cofeci 1.066/2007 define o PTAM como o documento elaborado por corretor de imóveis no qual é apresentada, com base em critérios técnicos, análise de mercado com vistas à determinação do valor de comercialização de um imóvel, judicial ou extrajudicialmente (art. 4º). O art. 5º lista os requisitos mínimos: identificação do solicitante; objetivo; identificação e caracterização do imóvel; indicação da metodologia; valor resultante e data de referência; e identificação, breve currículo e assinatura do corretor. A resolução permite a elaboração a todo corretor pessoa física inscrito no conselho regional (art. 6º), torna opcional a inscrição no Cadastro Nacional de Avaliadores Imobiliários e prevê selo certificador e arquivo por cinco anos.</p>
<h3>Engenheiros e arquitetos</h3>
<p>A Lei 5.194/1966 inclui entre as atividades do engenheiro e do arquiteto estudos, projetos, análises, avaliações, vistorias, perícias e pareceres (art. 7º, alínea c). A Resolução Confea 345/1990 define avaliação como a determinação técnica do valor de um bem, de um direito ou de um empreendimento (art. 1º), declara atribuição privativa dos profissionais do sistema as vistorias, perícias, avaliações e arbitramentos relativos a bens móveis e imóveis (art. 2º), considera nulas as feitas por não registrados nos Creas (art. 3º) e exige a Anotação de Responsabilidade Técnica (art. 4º). O método do laudo vem da ABNT NBR 14653, em suas partes para procedimentos gerais e para imóveis urbanos.</p>
</section>
<section id="comparacao">
<h2>Comparação lado a lado</h2>
<div class="table-scroll"><table>
<caption>PTAM e laudo de avaliação: o que as normas preveem</caption>
<thead><tr><th scope="col">Aspecto</th><th scope="col">PTAM</th><th scope="col">Laudo de avaliação</th></tr></thead>
<tbody>
<tr><th scope="row">Quem elabora</th><td>Corretor de imóveis inscrito no Creci</td><td>Engenheiro ou arquiteto registrado no conselho profissional</td></tr>
<tr><th scope="row">Norma profissional</th><td>Lei 6.530/1978 e Resolução Cofeci 1.066/2007</td><td>Lei 5.194/1966 e Resolução Confea 345/1990</td></tr>
<tr><th scope="row">Objeto declarado na norma</th><td>Valor de comercialização, por análise de mercado</td><td>Determinação técnica do valor de um bem, de um direito ou de um empreendimento</td></tr>
<tr><th scope="row">Método</th><td>Metodologia indicada pelo autor no parecer</td><td>Métodos da ABNT NBR 14653, com tratamento dos dados de mercado e classificação do trabalho por graus de fundamentação e precisão</td></tr>
<tr><th scope="row">Registro de responsabilidade</th><td>Assinatura do corretor e selo certificador previsto na resolução</td><td>ART ou RRT</td></tr>
<tr><th scope="row">Conteúdo técnico do imóvel</th><td>Identificação e caracterização</td><td>Vistoria, caracterização do imóvel e da região, pesquisa de mercado documentada, memória de cálculo e resultado com intervalo</td></tr>
</tbody>
</table></div>
</section>
<section id="juizo">
<h2>Na avaliação judicial</h2>
<p>Na execução, o Código de Processo Civil atribui a avaliação ao oficial de justiça. Se forem necessários conhecimentos especializados e o valor da execução comportar, o juiz nomeia avaliador e fixa prazo de até dez dias para a entrega do laudo (art. 870). O art. 872 descreve o que a avaliação deve conter, e o art. 873 admite nova avaliação em hipóteses como erro ou dúvida fundada sobre o valor.</p>
<p>O código não diz que profissão o avaliador deve ter. Essa escolha é do juízo, caso a caso. Quando a avaliação entra como prova pericial em um processo de engenharia, a parte pode indicar assistente técnico para acompanhar e apresentar parecer: veja o guia sobre <a href="/conteudos/impugnacao-laudo-pericial-engenharia/">manifestação sobre o laudo pericial e parecer divergente</a>.</p>
</section>
<section id="escolher">
<h2>Como escolher: pergunte a quem vai receber</h2>
<p>A pergunta que resolve é para quem o documento se destina e o que essa pessoa ou instituição aceita. Antes de contratar, pergunte ao destinatário:</p>
<ol>
<li>Há exigência de norma técnica específica, como a ABNT NBR 14653, e de grau mínimo de fundamentação?</li>
<li>Há exigência de profissão ou de registro de responsabilidade técnica, como ART ou RRT?</li>
<li>O valor será usado para negociar, para garantia, para partilha, para desapropriação ou em processo?</li>
<li>O documento precisa mostrar a pesquisa de mercado e a memória de cálculo, ou basta a conclusão?</li>
</ol>
<p>Bancos, órgãos públicos, seguradoras e juízos costumam ter regra própria. Para definir preço de anúncio, o parecer mercadológico é o caminho usual. Quando o destinatário pede laudo pela ABNT NBR 14653 com responsabilidade técnica, o documento é o laudo de avaliação.</p>
</section>
"""
        + fontes([
            ("https://www.planalto.gov.br/ccivil_03/leis/l6530.htm", "Lei 6.530/1978, profissão de corretor de imóveis (Planalto)"),
            ("https://intranet.cofeci.gov.br/arquivos/legislacao/docs/Resolucao/2007/Resolucao_COFECI_1066_2007.pdf", "Resolução Cofeci 1.066/2007, Cadastro Nacional de Avaliadores Imobiliários e PTAM (Cofeci)"),
            ("https://www.planalto.gov.br/ccivil_03/leis/l5194.htm", "Lei 5.194/1966, profissões de engenheiro, arquiteto e engenheiro-agrônomo (Planalto)"),
            (CONFEA_345, "Resolução Confea 345/1990, engenharia de avaliações e perícias de engenharia (Confea)"),
            (PLANALTO_CPC, "Código de Processo Civil, arts. 870 a 873 (Planalto)"),
            (ABNT, "ABNT NBR 14653, Avaliação de bens, partes vigentes no catálogo da ABNT"),
        ]),
        "tools": "",
        "decision": decision(
            "Peça a avaliação com a finalidade definida",
            "Informe o tipo de imóvel, o município e a finalidade. Se alguém exigiu o documento, confirme o que precisa constar antes de contratar.",
            AVALIACAO, "Conhecer a avaliação de imóveis com laudo e ART", "guia-ptam-laudo-avaliacao",
            'A CONFENGE avalia imóveis urbanos em todo o Brasil, com laudo e ART. Confirme a disponibilidade da agenda pelo WhatsApp. Na conversa, indicamos os documentos necessários e combinamos as condições de vistoria. Veja também o <a href="/conteudos/modelo-laudo-avaliacao-imovel/">modelo de laudo e checklist de documentos</a>.',
            "a avaliação do seu imóvel",
            contact=f'Para contratar, {valuation_agenda_link("/conteudos/ptam-ou-laudo-de-avaliacao/", "guia-ptam-agenda")}.',
        ),
        "aside": [("/conteudos/impugnacao-laudo-pericial-engenharia/", "Manifestação sobre o laudo pericial"), ("/conteudos/modelo-laudo-avaliacao-imovel/", "Modelo de laudo de avaliação de imóvel"), ("/conteudos/laudo-tecnico-engenharia/", "Laudo técnico de engenharia")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ P1
    {
        "slug": "quesitos-pericia-insalubridade-periculosidade",
        "bridge": "assistencia-tecnica-pericia-trabalhista",
        "theme": "Perícias de engenharia",
        "stage": "conflito",
        "reason": "Busca de advogados e empresas por modelo de quesitos em perícia trabalhista; entrega lista-modelo ligada aos itens das NR-15 e NR-16 e leva à assistência técnica.",
        "title": "Quesitos de insalubridade e periculosidade: modelo",
        "h1": "Quesitos para perícia de insalubridade e de periculosidade: como formular, com lista-modelo",
        "description": "Lista-modelo de quesitos para perícia de insalubridade e de periculosidade, ligada aos itens da NR-15, da NR-16 e da CLT, com prazos do processo.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "quesitos perícia insalubridade modelo quesitos periculosidade perícia trabalhista assistente técnico nr-15 nr-16 clt 195 quesitos suplementares laudo pericial ruído calor agentes químicos epi neutralização",
        "toc": [("regras", "Regras do jogo"), ("como", "Como formular"), ("insalubridade", "Insalubridade"), ("periculosidade", "Periculosidade"), ("depois", "Depois do laudo"), ("fontes", "Fontes")],
        "body": f"""
<section id="regras">
<h2>As regras que definem a perícia</h2>
<p>A CLT determina que a caracterização e a classificação da insalubridade e da periculosidade sejam feitas por perícia a cargo de médico do trabalho ou de engenheiro do trabalho. Quando o pedido é feito em juízo, o juiz designa perito habilitado (art. 195, caput e § 2º).</p>
<p>O que a perícia verifica está nas normas regulamentadoras. A NR-15 trata das atividades insalubres: acima dos limites de tolerância dos anexos 1, 2, 3, 5, 11 e 12 (item 15.1.1), nas atividades dos anexos 6, 13 e 14 (15.1.3) e nas comprovadas por laudo de inspeção do local de trabalho, dos anexos 7, 8, 9 e 10 (15.1.4). A NR-16 trata das atividades e operações perigosas descritas em seus anexos, e a CLT fixa o adicional de 30% sobre o salário (art. 193). O adicional de insalubridade é de 40%, 20% ou 10%, conforme o grau (art. 192).</p>
<p>Sobre os prazos: pelo Código de Processo Civil, as partes têm 15 dias, contados da intimação da nomeação do perito, para indicar assistente técnico e apresentar quesitos (art. 465, § 1º), e podem apresentar quesitos suplementares durante a diligência (art. 469). A CLT manda aplicar o processo comum de forma subsidiária (art. 769), e a Lei 5.584/1970 prevê que o assistente entregue o laudo dele no mesmo prazo do perito (art. 3º, parágrafo único). Confira no despacho do juízo o prazo fixado no seu processo.</p>
</section>
<section id="como">
<h2>Como formular um bom quesito</h2>
<ul>
<li><strong>Um fato por quesito.</strong> Pergunta composta recebe resposta parcial.</li>
<li><strong>Pergunte o que pode ser verificado.</strong> Local, tempo, medição, documento, equipamento. Evite pedir ao perito conclusão jurídica.</li>
<li><strong>Cite o item da norma.</strong> Peça que o perito mostre de que forma a atividade atende, ou não, ao critério do anexo.</li>
<li><strong>Peça o método.</strong> A NR-15 determina que o perito descreva no laudo a técnica e a aparelhagem utilizadas (item 15.6).</li>
<li><strong>Cubra o período discutido.</strong> Função, setor e condições mudam ao longo do contrato, e a diligência mostra só o dia da visita.</li>
</ul>
<p>O assistente técnico é profissional de confiança da parte. Ele acompanha a diligência, que deve ser comunicada com antecedência mínima de cinco dias (CPC, art. 466, § 2º), e redige o parecer.</p>
</section>
<section id="insalubridade">
<h2>Lista-modelo: insalubridade</h2>
<p>Adapte ao agente discutido no processo e retire o que não se aplica.</p>
<ol>
<li>Quais funções o trabalhador exerceu, em quais setores e em quais períodos, segundo os documentos dos autos e o apurado na diligência?</li>
<li>Quais atividades eram executadas em cada função, com que frequência e duração na jornada?</li>
<li>A quais agentes o trabalhador esteve exposto? Indicar o anexo da NR-15 correspondente a cada um.</li>
<li>Para os agentes com limite de tolerância (anexos 1, 2, 3, 5, 11 e 12), qual foi o valor medido, com que equipamento, com qual certificado de calibração, em que pontos e por quanto tempo?</li>
<li>A medição representa a jornada e as condições do período discutido? O local, o processo ou os equipamentos mudaram desde então?</li>
<li>Para o calor (anexo 3), qual foi a taxa metabólica considerada para a atividade e como foi determinada?</li>
<li>Para os agentes de avaliação qualitativa (anexos 13 e 14), qual atividade da relação do anexo corresponde ao trabalho executado e com que habitualidade ela ocorria?</li>
<li>Havia medidas de ordem geral que mantinham o ambiente dentro dos limites de tolerância (item 15.4.1, alínea a)? Quais?</li>
<li>Quais equipamentos de proteção individual foram fornecidos, com quais certificados de aprovação, em que datas e com que periodicidade de troca, segundo as fichas de entrega?</li>
<li>Os equipamentos fornecidos eram adequados ao agente e ao nível de exposição apurado? Houve treinamento e fiscalização do uso?</li>
<li>Considerados os equipamentos e as medidas, a exposição ficou neutralizada (item 15.4.1, alínea b)? Em quais períodos?</li>
<li>O PGR, os programas anteriores e os laudos da empresa registram o agente e os níveis para a função e o período? Há divergência entre esses documentos e o apurado?</li>
<li>Havendo mais de um agente, qual é o de grau mais elevado, considerando que a NR-15 veda a percepção cumulativa (item 15.3)?</li>
<li>Qual é o grau de insalubridade apurado, por período, e qual é o fundamento no anexo aplicável?</li>
</ol>
</section>
<section id="periculosidade">
<h2>Lista-modelo: periculosidade</h2>
<ol>
<li>Qual atividade ou operação descrita em anexo da NR-16 corresponde ao trabalho executado? Indicar o anexo e o item.</li>
<li>Quais eram os locais de trabalho do período discutido e onde ficam em relação às áreas de risco definidas no anexo aplicável?</li>
<li>As áreas de risco estavam delimitadas pelo empregador, como prevê o item 16.8?</li>
<li>Para inflamáveis: quais eram os produtos, os volumes armazenados, o tipo de recipiente e a distância entre o posto de trabalho e o armazenamento ou o ponto de abastecimento?</li>
<li>Para energia elétrica: em quais instalações ou equipamentos o trabalhador atuava, em que tensão, e eles estavam energizados ou desenergizados conforme procedimento?</li>
<li>O ingresso ou a permanência na área de risco era habitual, intermitente ou eventual? Com que frequência e duração, segundo ordens de serviço, registros e depoimentos colhidos na diligência?</li>
<li>O trabalhador tinha autorização, treinamento e ordem de serviço para a atividade?</li>
<li>A empresa possui o laudo técnico de caracterização ou descaracterização da periculosidade previsto no item 16.3? O que ele registra para a função?</li>
<li>Houve mudança de função, de local ou de processo no período? Indicar as datas.</li>
<li>Em quais períodos, se houver, a atividade cumpre os critérios do anexo indicado? Qual evidência sustenta a resposta?</li>
</ol>
<p>Quando o processo discute os dois adicionais, lembre que a CLT permite ao empregado optar pelo adicional de insalubridade que porventura lhe seja devido (art. 193, § 2º).</p>
</section>
<section id="depois">
<h2>Depois do laudo</h2>
<p>Entregue o laudo, as partes se manifestam e o assistente apresenta o parecer no prazo fixado. O trabalho consiste em comparar cada resposta com a evidência: a medição cobre a jornada, o equipamento estava calibrado, o enquadramento cita o anexo certo, o período está completo. A lógica é a mesma descrita no guia sobre <a href="/conteudos/impugnacao-laudo-pericial-engenharia/">manifestação sobre o laudo pericial e parecer divergente</a>.</p>
</section>
"""
        + fontes([
            (PLANALTO_CLT, "Consolidação das Leis do Trabalho, arts. 192 a 195 e 769 (Planalto)"),
            (MTE_NRS, "NR-15, Atividades e operações insalubres, e NR-16, Atividades e operações perigosas, textos vigentes (Ministério do Trabalho e Emprego)"),
            (PLANALTO_CPC, "Código de Processo Civil, arts. 465, 466, 469 e 473 (Planalto)"),
            ("https://www.planalto.gov.br/ccivil_03/leis/l5584.htm", "Lei 5.584/1970, art. 3º (Planalto)"),
        ]),
        "tools": "",
        "decision": decision(
            "Tenha um assistente técnico na perícia",
            "Envie a inicial, a contestação, o despacho que nomeou o perito e os documentos de segurança da empresa. A resposta indica os quesitos e o plano de acompanhamento da diligência.",
            PERICIA_TRAB, "Solicitar assistência técnica", "guia-quesitos-pericia-trabalhista",
            f'A <a href="{PERICIA_TRAB}">assistência técnica em perícia trabalhista</a> da CONFENGE formula quesitos, acompanha a diligência e redige o parecer. A atuação é como assistente técnico da parte; o acompanhamento presencial é feito no litoral catarinense e, em outras regiões, depende de proposta.',
            "a perícia do seu processo",
        ),
        "aside": [("/conteudos/impugnacao-laudo-pericial-engenharia/", "Manifestação sobre o laudo pericial"), ("/conteudos/riscos-psicossociais-pgr-nr-1/", "Riscos psicossociais no PGR")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ P2
    {
        "slug": "impugnacao-laudo-pericial-engenharia",
        "bridge": "assistencia-tecnica-pericial-engenharia",
        "theme": "Perícias de engenharia",
        "stage": "conflito",
        "reason": "Busca de advogados e partes após a entrega de laudo desfavorável; entrega o prazo do CPC e a matriz de divergências e leva à assistência técnica pericial.",
        "title": "Impugnação ao laudo pericial de engenharia: prazo",
        "h1": "Impugnação ao laudo pericial de engenharia: prazo no CPC e parecer divergente",
        "description": "Saiu o laudo pericial de engenharia? Veja o prazo de 15 dias do art. 477 do CPC, o que o laudo deve conter e um modelo de matriz para o parecer divergente.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "impugnação ao laudo pericial prazo cpc art 477 parecer técnico divergente assistente técnico manifestação sobre o laudo esclarecimentos do perito segunda perícia art 480 laudo pericial engenharia contestar",
        "toc": [("prazo", "O prazo"), ("requisitos", "O que o laudo deve conter"), ("matriz", "Matriz de divergências"), ("pedidos", "O que pedir"), ("erros", "Erros comuns"), ("fontes", "Fontes")],
        "body": f"""
<section id="prazo">
<h2>O prazo: 15 dias para as partes e para o assistente</h2>
<p>O Código de Processo Civil manda o perito protocolar o laudo pelo menos 20 dias antes da audiência de instrução e julgamento (art. 477, caput). Depois disso, as partes são intimadas para se manifestar no prazo comum de 15 dias, e o assistente técnico de cada parte pode, no mesmo prazo, apresentar o seu parecer (§ 1º). Na contagem de prazos processuais em dias entram apenas os dias úteis (art. 219).</p>
<p>O perito tem então 15 dias para esclarecer os pontos sobre os quais houve divergência ou dúvida das partes, do juiz ou do Ministério Público, e os pontos divergentes apontados no parecer do assistente (§ 2º). Se ainda restar dúvida, a parte pode pedir que o perito ou o assistente compareça à audiência, formulando desde logo as perguntas em forma de quesitos (§ 3º). A intimação para a audiência é feita com pelo menos dez dias de antecedência (§ 4º).</p>
<p>A palavra impugnação é de uso corrente. O que o código prevê é a manifestação da parte e o parecer do assistente. Confira sempre o prazo que consta da intimação do seu processo.</p>
</section>
<section id="requisitos">
<h2>O que o laudo deve conter</h2>
<p>O art. 473 lista o conteúdo obrigatório do laudo pericial. Ele é a régua da análise:</p>
<div class="table-scroll"><table>
<caption>Requisitos do laudo pericial no art. 473 do CPC e o que verificar em engenharia</caption>
<thead><tr><th scope="col">Requisito</th><th scope="col">O que verificar</th></tr></thead>
<tbody>
<tr><th scope="row">Exposição do objeto da perícia (inciso I)</th><td>O laudo examinou o que o juízo determinou, no local e nos elementos corretos?</td></tr>
<tr><th scope="row">Análise técnica ou científica (inciso II)</th><td>Há vistoria descrita, medições, ensaios, cálculos e documentos analisados, ou só afirmações?</td></tr>
<tr><th scope="row">Indicação do método, com demonstração de aceitação pelos especialistas da área (inciso III)</th><td>A norma técnica e o procedimento estão identificados e foram aplicados como descritos?</td></tr>
<tr><th scope="row">Resposta conclusiva a todos os quesitos (inciso IV)</th><td>Algum quesito ficou sem resposta, com resposta evasiva ou remetendo a outro?</td></tr>
<tr><th scope="row">Linguagem simples e raciocínio coerente (§ 1º)</th><td>A conclusão decorre dos dados apresentados? É possível refazer a conta?</td></tr>
<tr><th scope="row">Limites da designação (§ 2º)</th><td>O perito emitiu opinião que excede o exame técnico ou tratou de matéria fora do objeto?</td></tr>
</tbody>
</table></div>
</section>
<section id="matriz">
<h2>Modelo de matriz de divergências</h2>
<p>O parecer divergente ganha força quando cada crítica aponta o trecho do laudo, a evidência contrária e o pedido. Organize o trabalho nesta matriz, uma linha por ponto. O preenchimento abaixo é um exemplo ilustrativo.</p>
<div class="table-scroll"><table>
<caption>Matriz de divergências para o parecer do assistente técnico (exemplo ilustrativo)</caption>
<thead><tr><th scope="col">Ponto do laudo</th><th scope="col">O que o laudo afirma</th><th scope="col">Evidência dos autos ou da vistoria</th><th scope="col">Requisito afetado</th><th scope="col">Pedido</th></tr></thead>
<tbody>
<tr><th scope="row">Quesito 4, causa da infiltração</th><td>Atribui a causa à falta de manutenção, sem ensaio</td><td>Fotos da vistoria mostram a manta interrompida no ralo; não houve teste de estanqueidade</td><td>Análise técnica e método (incisos II e III)</td><td>Esclarecer o fundamento e realizar o teste</td></tr>
<tr><th scope="row">Quesito 7, custo do reparo</th><td>Apresenta valor global, sem composição</td><td>Não há quantitativos nem fonte de preços</td><td>Raciocínio coerente (§ 1º)</td><td>Apresentar a memória de cálculo com quantidades e referências</td></tr>
<tr><th scope="row">Quesito 9 da parte</th><td>Responde "prejudicado"</td><td>O quesito trata de fato verificável na vistoria</td><td>Resposta conclusiva (inciso IV)</td><td>Responder ao quesito</td></tr>
</tbody>
</table></div>
<p>Classifique cada linha: erro de fato, erro de método, omissão ou conclusão sem suporte. A classificação ajuda o advogado a decidir o que vai para o pedido de esclarecimentos e o que sustenta um pedido de nova perícia.</p>
</section>
<section id="pedidos">
<h2>O que a parte pode pedir</h2>
<ul>
<li><strong>Esclarecimentos por escrito</strong>, sobre os pontos divergentes (art. 477, § 2º).</li>
<li><strong>Esclarecimentos em audiência</strong>, com as perguntas já formuladas como quesitos (art. 477, § 3º).</li>
<li><strong>Nova perícia</strong>, quando a matéria não estiver suficientemente esclarecida. Ela tem por objeto os mesmos fatos, destina-se a corrigir omissão ou inexatidão e não substitui a primeira: o juiz aprecia o valor das duas (art. 480).</li>
</ul>
<p>O juiz aprecia a prova pericial indicando na sentença os motivos que o levaram a considerar ou a deixar de considerar as conclusões do laudo, levando em conta o método utilizado (art. 479). Por isso a crítica ao método pesa mais do que a discordância com o resultado.</p>
<p>A estratégia processual e a redação da petição são do advogado. A parte técnica, que é o parecer com a matriz, as medições e os cálculos, é do assistente técnico, profissional de confiança da parte (art. 466, § 1º).</p>
</section>
<section id="erros">
<h2>Erros comuns que enfraquecem a manifestação</h2>
<ul>
<li>Discordar da conclusão sem apontar o dado ou o método que a sustenta.</li>
<li>Trazer documento novo sem explicar por que ele altera uma resposta específica.</li>
<li>Deixar para o parecer perguntas que deveriam ter sido quesitos. Veja como formular no guia de <a href="/conteudos/quesitos-pericia-insalubridade-periculosidade/">quesitos para perícia</a>, cuja lógica vale também fora da área trabalhista.</li>
<li>Não ter acompanhado a vistoria. O assistente que esteve presente registra o que foi e o que não foi examinado.</li>
<li>Contratar o assistente depois da intimação do laudo, com o prazo de 15 dias já correndo.</li>
</ul>
</section>
"""
        + fontes([
            (PLANALTO_CPC, "Código de Processo Civil, arts. 219, 466, 473, 477, 479 e 480 (Planalto)"),
        ]),
        "tools": "",
        "decision": decision(
            "Envie o laudo para análise técnica",
            "Envie o laudo, os quesitos, a data da intimação e os documentos técnicos do caso. A resposta indica os pontos que sustentam um parecer divergente e o que cabe no prazo.",
            PERICIA_ENG, "Solicitar assistência técnica", "guia-impugnacao-laudo-pericia-engenharia",
            f'A <a href="{PERICIA_ENG}">assistência técnica pericial de engenharia</a> da CONFENGE analisa o laudo, monta a matriz de divergências e redige o parecer. A atuação é como assistente técnico da parte.',
            "o laudo do seu processo",
        ),
        "aside": [("/conteudos/quesitos-pericia-insalubridade-periculosidade/", "Quesitos para perícia: lista-modelo"), ("/conteudos/ptam-ou-laudo-de-avaliacao/", "PTAM ou laudo de avaliação")],
        "tool_backlinks": [],
    },
    # ------------------------------------------------------------------ B1
    {
        "slug": "reforma-tributaria-reequilibrio-contrato-obra",
        "bridge": "reequilibrio-obras-publicas",
        "theme": "Reequilíbrio econômico-financeiro de contratos de obras",
        "stage": "durante",
        "reason": "Dúvida de construtoras com contrato público vigente na transição para IBS e CBS; entrega o roteiro da memória de cálculo da LC 214/2025 e leva ao reequilíbrio de obras públicas.",
        "title": "Reforma tributária e reequilíbrio de obra pública",
        "h1": "Reforma tributária (IBS e CBS) em contratos de obra: a memória de cálculo do reequilíbrio",
        "description": "A LC 214/2025 prevê o reequilíbrio de contratos públicos afetados pelo IBS e pela CBS. Veja a quem se aplica, o roteiro do cálculo e um exemplo ilustrativo.",
        "image": "/assets/tool-showcase/reequilibrio.jpg",
        "image_alt": "Ilustração do checklist de reequilíbrio econômico-financeiro da CONFENGE",
        "search": "reforma tributária contratos de obra pública reequilíbrio ibs cbs lei complementar 214 art 374 art 376 carga tributária efetiva memória de cálculo construção civil contrato administrativo transição 2026 2027 bdi",
        "toc": [("lei", "O que a lei prevê"), ("alcance", "A quem se aplica"), ("roteiro", "Roteiro do cálculo"), ("exemplo", "Exemplo ilustrativo"), ("pedido", "Como pedir"), ("fontes", "Fontes")],
        "body": f"""
<section id="lei">
<h2>O que a Lei Complementar 214/2025 prevê</h2>
<p>A lei que instituiu o IBS e a CBS tem um capítulo sobre o reequilíbrio dos contratos administrativos. O art. 374 determina que os contratos vigentes celebrados pela administração pública, inclusive concessões, sejam ajustados para restabelecer o equilíbrio econômico-financeiro em razão da <strong>alteração da carga tributária efetiva suportada pela contratada</strong>, nos casos em que o desequilíbrio for comprovado.</p>
<p>O caminho vale nos dois sentidos. Se a carga efetiva subir, a contratada pode pleitear (art. 376). Se cair, a administração procede à revisão de ofício (art. 375).</p>
<p>Um ponto relevante para obras: a regra se aplica inclusive aos contratos cuja matriz de risco atribui à contratada os impactos tributários supervenientes (art. 374, § 2º).</p>
</section>
<section id="alcance">
<h2>A quem se aplica</h2>
<ul>
<li><strong>Contratos administrativos firmados antes da entrada em vigor da lei complementar</strong> (art. 373, caput), e os firmados depois cuja proposta foi apresentada antes (§ 1º).</li>
<li><strong>Contratos privados ficam fora</strong> desse capítulo e seguem a legislação específica e o que as partes pactuaram (§ 2º).</li>
<li>Para os demais contratos públicos, continua valendo a regra geral da Lei 14.133/2021: os preços são alterados, para mais ou para menos, quando tributos ou encargos legais são criados, alterados ou extintos depois da apresentação da proposta, com repercussão comprovada (art. 134).</li>
</ul>
<p>Sobre o calendário: o Ato das Disposições Constitucionais Transitórias fixa para 2026 a cobrança do IBS à alíquota de 0,1% e da CBS a 0,9% (art. 125), e a lei complementar trata da compensação desses valores com as contribuições atuais e da dispensa de recolhimento para quem cumpre as obrigações acessórias (art. 348). A partir de 2027 a CBS é cobrada e as contribuições que ela substitui são extintas (ADCT, art. 126), e de 2029 a 2032 as alíquotas do ICMS e do ISS são reduzidas ano a ano (art. 128). A carga efetiva de um contrato de obra muda em momentos diferentes ao longo desse período.</p>
</section>
<section id="roteiro">
<h2>Roteiro da memória de cálculo</h2>
<p>O art. 374, § 1º, diz o que a determinação da carga tributária efetiva deve considerar. A memória de cálculo responde a cada item:</p>
<div class="table-scroll"><table>
<caption>Itens do art. 374, § 1º, da LC 214/2025 e como demonstrar cada um</caption>
<thead><tr><th scope="col">O que a lei manda considerar</th><th scope="col">Como demonstrar</th></tr></thead>
<tbody>
<tr><th scope="row">a) Não cumulatividade, créditos e base de cálculo</th><td>Tributos sobre a receita previstos na proposta, comparados com os devidos no novo regime, e os créditos apropriáveis sobre os insumos da parcela a executar, com as notas e os fornecedores.</td></tr>
<tr><th scope="row">b) Possibilidade de repasse a terceiros</th><td>Indicação de que o preço é fixo no contrato e de que o encargo não é repassado a outro elo.</td></tr>
<tr><th scope="row">c) Impactos no período de transição</th><td>Cálculo separado por ano, conforme o calendário dos arts. 125 a 133 do ADCT, aplicado ao cronograma físico-financeiro remanescente.</td></tr>
<tr><th scope="row">d) Benefícios ou incentivos fiscais</th><td>Benefícios ligados aos tributos extintos que a empresa usava e deixará de usar, com o efeito na parcela.</td></tr>
</tbody>
</table></div>
<p>Antes da conta, quatro definições de engenharia e de contabilidade precisam estar escritas:</p>
<ol>
<li><strong>A linha de base.</strong> Os tributos considerados no BDI e na planilha da proposta, com o regime tributário da empresa na data-base.</li>
<li><strong>A parcela afetada.</strong> O saldo a executar em cada período, pelo cronograma físico-financeiro vigente, e não o valor total do contrato.</li>
<li><strong>A estrutura de custos da parcela.</strong> Quanto é material, serviço de terceiros, equipamento e mão de obra própria, porque o crédito depende do que é adquirido e de quem.</li>
<li><strong>O regime da construção civil no novo sistema.</strong> A lei tem regras específicas para operações com bens imóveis, entre elas os serviços de construção civil (art. 252), a redução de alíquotas prevista no art. 261 e a apuração por empreendimento, com cada obra tratada como centro de custo distinto (art. 270).</li>
</ol>
</section>
<section id="exemplo">
<h2>Exemplo ilustrativo</h2>
<p><strong>Os números abaixo são hipotéticos e servem só para mostrar a estrutura da conta.</strong> Eles não representam alíquotas reais nem o resultado de um contrato. Cada percentual do seu caso vem do regime da empresa, da legislação vigente no período e dos documentos fiscais.</p>
<div class="table-scroll"><table>
<caption>Estrutura da memória de cálculo para uma parcela remanescente (valores hipotéticos)</caption>
<thead><tr><th scope="col">Linha</th><th scope="col">Descrição</th><th scope="col">Valor</th></tr></thead>
<tbody>
<tr><th scope="row">A</th><td>Parcela a executar no período, pelo valor contratual</td><td>R$ 1.000.000,00</td></tr>
<tr><th scope="row">B</th><td>Tributos sobre a receita previstos na proposta (hipótese de 8,65% de A)</td><td>R$ 86.500,00</td></tr>
<tr><th scope="row">C</th><td>Tributos devidos no novo regime sobre a mesma parcela (hipótese)</td><td>R$ 132.000,00</td></tr>
<tr><th scope="row">D</th><td>Créditos apropriáveis sobre os insumos da parcela (hipótese)</td><td>R$ 38.000,00</td></tr>
<tr><th scope="row">E</th><td>Carga efetiva no novo regime (C menos D)</td><td>R$ 94.000,00</td></tr>
<tr><th scope="row">F</th><td>Variação da carga efetiva (E menos B)</td><td>R$ 7.500,00</td></tr>
<tr><th scope="row">G</th><td>Variação em relação à parcela (F dividido por A)</td><td>0,75%</td></tr>
</tbody>
</table></div>
<p>Com outros créditos na linha D, o sinal se inverte: se os créditos fossem de R$ 50.000,00, a carga efetiva seria de R$ 82.000,00 e a variação seria de R$ 4.500,00 a favor da administração. É por isso que a lei exige comprovação e não admite percentual genérico. A conta é refeita para cada período do calendário de transição.</p>
</section>
<section id="pedido">
<h2>Como e quando pedir</h2>
<p>O art. 376 cria um procedimento administrativo específico:</p>
<ul>
<li>o pedido pode ser feito a cada alteração tributária que cause desequilíbrio comprovado ou de forma a abranger todas as alterações previstas para a transição (inciso I);</li>
<li>deve ser formulado <strong>durante a vigência do contrato e antes de eventual prorrogação</strong> (inciso II);</li>
<li>tramita de forma prioritária (inciso III) e deve ser instruído com cálculo e demais elementos que comprovem o desequilíbrio (inciso IV);</li>
<li>o reequilíbrio pode ocorrer por revisão dos valores, compensações financeiras, renegociação de prazos e condições, entre outras formas (inciso V);</li>
<li>a decisão deve sair em 90 dias, prorrogáveis uma vez por igual período (§ 1º).</li>
</ul>
<p>Os órgãos contratantes podem regulamentar a forma de apresentação do pedido e as metodologias de cálculo recomendadas, e a falta de regulamento não impede o pedido (§ 3º). Verifique se o ente contratante já editou o seu e siga o formato exigido. O enquadramento tributário e a apuração dos créditos são trabalho do contador e do advogado tributarista da empresa. A parte de engenharia é a ligação entre o tributo e a obra: linha de base da proposta, saldo por período, estrutura de custos e planilha demonstrativa.</p>
<p>Para a base do cálculo de reequilíbrio em geral, veja o guia de <a href="/conteudos/calculo-reequilibrio-economico-financeiro/">cálculo do reequilíbrio econômico-financeiro</a>. Para os tributos dentro do BDI, veja <a href="/conteudos/tributos-bdi-obra-publica/">tributos no BDI de obra pública</a>.</p>
</section>
"""
        + fontes([
            (PLANALTO_LC214, "Lei Complementar 214/2025, arts. 252, 261, 270, 348 e 373 a 377 (Planalto)"),
            ("https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm", "Constituição Federal, Ato das Disposições Constitucionais Transitórias, arts. 125 a 133 (Planalto)"),
            (PLANALTO_14133, "Lei 14.133/2021, art. 134 (Planalto)"),
        ]),
        "tools": "",
        "decision": decision(
            "Organize os documentos do pedido",
            "Use o checklist para conferir contrato, proposta, cronograma, medições e documentos fiscais antes de montar a memória de cálculo.",
            "/ferramentas/checklist-reequilibrio/", "Abrir o checklist de reequilíbrio", "guia-reforma-tributaria-checklist",
            f'O serviço de <a href="{REEQ}">reequilíbrio de obras públicas</a> da CONFENGE monta a linha de base da proposta, o saldo por período e a planilha demonstrativa, em conjunto com a contabilidade e o jurídico da empresa.',
            "o seu contrato",
        ),
        "aside": [("/conteudos/calculo-reequilibrio-economico-financeiro/", "Cálculo do reequilíbrio"), ("/conteudos/cat-acervo-tecnico-empresa-ou-profissional/", "CAT e acervo técnico: de quem é?")],
        "tool_backlinks": [("ferramentas/checklist-reequilibrio/index.html", "O contrato foi afetado pelo IBS e pela CBS? Veja <a href=\"/conteudos/reforma-tributaria-reequilibrio-contrato-obra/\">como montar a memória de cálculo do reequilíbrio pela reforma tributária</a>.")],
    },
    # ------------------------------------------------------------------ B2
    {
        "slug": "cat-acervo-tecnico-empresa-ou-profissional",
        "bridge": "diagnostico-pre-licitacao",
        "theme": "Diagnóstico pré-licitação para obras públicas",
        "stage": "antes",
        "reason": "Pergunta frequente de empresas que perdem o responsável técnico ou disputam a primeira licitação; entrega a comparação entre CAT e CAO e leva ao diagnóstico pré-licitação.",
        "title": "CAT e acervo técnico: empresa ou profissional?",
        "h1": "CAT e acervo técnico: é da empresa ou do profissional?",
        "description": "A CAT é emitida em nome do profissional. A empresa tem a CAO, do acervo operacional. Veja o que diz a Resolução Confea 1.137/2023 e a Lei 14.133.",
        "image": IMG,
        "image_alt": IMG_ALT,
        "search": "cat acervo técnico da empresa ou do profissional certidão de acervo técnico cao certidão de acervo operacional resolução confea 1137 atestado de capacidade técnica licitação engenheiro saiu da empresa leva o acervo lei 14133 art 67",
        "toc": [("resposta", "Resposta curta"), ("comparacao", "CAT e CAO"), ("atestado", "O atestado"), ("licitacao", "Na licitação"), ("saida", "Se o profissional sai"), ("conferir", "Lista de conferência"), ("fontes", "Fontes")],
        "body": f"""
<section id="resposta">
<h2>Resposta curta</h2>
<p>O acervo técnico é do profissional. A Resolução Confea 1.137/2023 define o acervo técnico-profissional como o conjunto das atividades desenvolvidas ao longo da vida do profissional, compatíveis com suas atribuições e registradas no Crea por meio de ARTs (art. 45). A Certidão de Acervo Técnico (CAT) é requerida pelo profissional (art. 48) e emitida em nome dele (art. 50).</p>
<p>Já a empresa tem o acervo operacional. Ele reúne as atividades desenvolvidas pela pessoa jurídica a partir do seu registro no Crea, comprovadas pelas ARTs de profissionais do seu quadro técnico ou por ela contratados (art. 46). A certidão correspondente é a Certidão de Acervo Operacional (CAO), requerida pela empresa e emitida em nome dela (arts. 53 a 56).</p>
<p>A resolução está em vigor e foi alterada pela Resolução 1.160, de 11 de dezembro de 2025, em artigos que não mudam essa distinção.</p>
</section>
<section id="comparacao">
<h2>CAT e CAO lado a lado</h2>
<div class="table-scroll"><table>
<caption>CAT e CAO na Resolução Confea 1.137/2023</caption>
<thead><tr><th scope="col">Aspecto</th><th scope="col">CAT</th><th scope="col">CAO</th></tr></thead>
<tbody>
<tr><th scope="row">O que certifica</th><td>Acervo técnico-profissional: atividades registradas em ART pelo profissional</td><td>Acervo operacional: atividades desenvolvidas pela pessoa jurídica desde o registro no Crea</td></tr>
<tr><th scope="row">Quem requer</th><td>O profissional</td><td>A pessoa jurídica</td></tr>
<tr><th scope="row">Em nome de quem</th><td>Do profissional</td><td>Da empresa</td></tr>
<tr><th scope="row">Base documental</th><td>ARTs baixadas, ou em andamento com atestado parcial</td><td>ARTs dos profissionais do quadro técnico ou contratados pela empresa</td></tr>
<tr><th scope="row">Uso na licitação</th><td>Qualificação técnico-profissional</td><td>Qualificação técnico-operacional, conforme o edital</td></tr>
<tr><th scope="row">Com a saída do profissional</th><td>Acompanha o profissional</td><td>Permanece com a empresa</td></tr>
</tbody>
</table></div>
<p>A CAT vale em todo o território nacional e perde a validade se a ART for substituída ou anulada. A validade é conferida no site do Crea ou do Confea (art. 51).</p>
</section>
<section id="atestado">
<h2>Onde entra o atestado</h2>
<p>O atestado é a declaração do contratante de que a obra ou o serviço foi executado, com os dados técnicos, as quantidades e o período. A resolução faculta ao profissional registrá-lo no Crea (art. 58), e o registro é feito pela vinculação do atestado à CAT (art. 65). Os dados técnicos do atestado são declarados por profissional habilitado (art. 59), e há regra para atestado parcial de obra em andamento (art. 61) e para a parcela subcontratada (art. 62).</p>
<p>Na prática, a prova de experiência se monta em três camadas: a ART, que registra a responsabilidade no início; o atestado, que descreve o que foi feito; e a certidão do conselho, que vincula uma coisa à outra.</p>
</section>
<section id="licitacao">
<h2>O que a Lei 14.133/2021 aceita na habilitação</h2>
<p>O art. 67 separa as duas provas. A qualificação técnico-profissional é a apresentação de profissional registrado no conselho, detentor de atestado de responsabilidade técnica por obra ou serviço de características semelhantes (inciso I). A qualificação técnico-operacional são certidões ou atestados, regularmente emitidos pelo conselho profissional competente quando for o caso, que demonstrem capacidade operacional na execução de serviços similares (inciso II).</p>
<p>A exigência de atestados fica restrita às parcelas de maior relevância ou valor significativo do objeto, assim consideradas as de valor individual igual ou superior a 4% do total estimado da contratação (§ 1º). As quantidades mínimas exigidas podem chegar a até 50% dessas parcelas, vedadas limitações de tempo e de locais específicos (§ 2º). Os profissionais indicados devem participar da obra, admitida a substituição por outro de experiência equivalente ou superior, com aprovação da administração (§ 6º). O edital pode prever que a experiência do subcontratado conte para aspectos técnicos específicos, limitada a 25% do objeto (§ 9º), e a lei tem regras para atestados obtidos em consórcio (§§ 10 e 11).</p>
<p>O que cada edital pede varia. A diferença entre as duas qualificações, com exemplos de cláusulas, está no guia de <a href="/conteudos/capacidade-tecnica-operacional-profissional-licitacao/">capacidade técnica operacional e profissional na licitação</a>.</p>
</section>
<section id="saida">
<h2>O que acontece quando o profissional sai da empresa</h2>
<ul>
<li>O profissional leva o acervo técnico-profissional. As CATs seguem em nome dele e podem compor a qualificação técnico-profissional de outra licitante.</li>
<li>A empresa mantém o acervo operacional das obras que executou desde o registro no Crea e pode requerer a CAO.</li>
<li>Os atestados emitidos pelos contratantes em nome da empresa continuam sendo documentos dela.</li>
<li>Para a próxima licitação, a empresa precisa indicar outro profissional com acervo compatível com as parcelas de maior relevância do edital.</li>
</ul>
<p>Por isso convém requerer a CAO e organizar os atestados enquanto as obras e as ARTs estão recentes, sem esperar o edital. O conceito de ART e o momento do registro estão no guia <a href="/conteudos/art-crea-o-que-e/">ART do Crea: o que é</a>.</p>
</section>
<section id="conferir">
<h2>Lista de conferência antes do edital</h2>
<ol>
<li>Liste as obras concluídas e em andamento, com contratante, objeto, período e valor.</li>
<li>Para cada obra, confira se há ART registrada, se foi baixada e quem é o profissional.</li>
<li>Confira se o contratante emitiu atestado com quantidades e se ele foi registrado no Crea.</li>
<li>Separe o que está em nome de profissionais que continuam na empresa e o que está em nome de quem saiu.</li>
<li>Requeira a CAO das obras executadas pela empresa.</li>
<li>Compare as quantidades dos atestados com as parcelas de maior relevância dos editais que a empresa pretende disputar.</li>
<li>Verifique a validade de cada certidão no site do Crea ou do Confea antes de anexar.</li>
</ol>
</section>
"""
        + fontes([
            (CONFEA_1137, "Resolução Confea 1.137/2023, ART, acervo técnico-profissional e acervo operacional (Confea)"),
            (CONFEA_1160, "Resolução Confea 1.160/2025, que altera a Resolução 1.137/2023 (Confea)"),
            (PLANALTO_14133, "Lei 14.133/2021, art. 67 (Planalto)"),
        ]),
        "tools": "",
        "decision": decision(
            "Confira o acervo técnico e operacional antes de disputar",
            "Envie o edital ou o tipo de obra que a empresa pretende disputar e a lista de atestados e certidões. A resposta indica o que atende, o que falta e o que precisa ser regularizado.",
            PRE_LIC, "Solicitar diagnóstico pré-licitação", "guia-cat-acervo-pre-licitacao",
            f'O <a href="{PRE_LIC}">diagnóstico pré-licitação</a> da CONFENGE confronta as exigências de qualificação técnica do edital com os atestados e as certidões da empresa.',
            "a habilitação técnica da sua empresa",
        ),
        "aside": [("/conteudos/capacidade-tecnica-operacional-profissional-licitacao/", "Capacidade técnica operacional e profissional"), ("/conteudos/reforma-tributaria-reequilibrio-contrato-obra/", "Reforma tributária e reequilíbrio")],
        "tool_backlinks": [],
    },
]
