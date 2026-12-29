"""Guia de 28/12/2026: NR-10 em vigor, nova redação de 2027 e prontuário das instalações elétricas."""

from __future__ import annotations

from guide_technical_figures import CONC, INK, LIME, RED, l, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

SLUG = "nr-10-instalacoes-eletricas"
PROJETO = "/projeto-eletrico/#contato-projetos"
MTE = "https://www.gov.br/trabalho-e-emprego/pt-br/"
CTPP = (MTE + "acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
        "comissao-tripartite-partitaria-permanente/")
VIGENTES = CTPP + "normas-regulamentadora/normas-regulamentadoras-vigentes/"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "projeto-eletrico",
    "journey": "obra",
    "theme": "Instalações elétricas",
    "stage": "antes",
    "reason": "NR 10 tem 40,5 mil buscas mensais no Ubersuggest Brasil. Os líderes tratam de curso ou resumem a norma; este guia separa o texto vigente até 31/05/2027 do que entra em 01/06/2027, resolve a conta dos 75 kW e mostra como montar o prontuário a partir do que a empresa já tem.",
    "title": "NR-10 atualizada: regra atual, 2027 e prontuário",
    "h1": "NR-10: o que vale hoje, o que muda em 2027 e quem precisa do prontuário",
    "description": "NR-10 atual vale até 31/05/2027. Veja quem precisa do prontuário das instalações elétricas, a conta dos 75 kW, o que ele contém e o que muda depois.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Carga instalada de um mercado passando de 67,66 para 79,66 kW e cruzando o limite de 75 kW",
    "search": "nr 10 o que é nr 10 atualizada 2027 portaria mte 737 prontuário das instalações elétricas PIE 75 kW carga instalada diagrama unifilar laudo spda aterramento treinamento nr 10 40 horas reciclagem SEP nova nr 10",
    "toc": [("vigencia", "O que vale hoje"), ("limite", "A conta dos 75 kW"), ("muda", "O que muda em 2027"), ("prontuario", "O que o prontuário contém"),
            ("unifilar", "Diagrama unifilar"), ("montar", "Como montar"), ("treinamento", "Quem precisa do treinamento"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "tools": tools_box("Para rascunhar a sequência de entrada, quadros e circuitos antes do levantamento, use o", [("/ferramentas/diagrama-unifilar/", "editor de diagrama unifilar")]),
    "body": f"""
<section id="vigencia">
<h2>NR-10: o que é e qual texto vale hoje</h2>
<p><strong>A NR-10 é a norma de segurança em instalações elétricas e serviços em eletricidade, e a redação de 2004, com alterações até 2019, continua valendo até 31 de maio de 2027.</strong> A nova redação já foi publicada, pela Portaria MTE nº 737/2026, e entra em vigor em <strong>1º de junho de 2027</strong>. Até lá, prontuário, treinamentos e procedimentos seguem o texto atual.</p>
<p>A norma alcança projeto, construção, montagem, operação e manutenção, da geração ao consumo, além do trabalho feito nas proximidades. Toda empresa com instalação elétrica tem ao menos uma tarefa documental: manter o esquema unifilar atualizado, com o aterramento e os dispositivos de proteção (item 10.2.3). O prontuário completo depende da carga instalada ou do trabalho no sistema elétrico de potência.</p>
</section>
<section id="limite">
<h2>Quem precisa do prontuário: a conta dos 75 kW</h2>
<p>Hoje, precisa do Prontuário das Instalações Elétricas, o PIE, o estabelecimento com carga instalada <strong>superior a 75 kW</strong>. Carga instalada é a soma das potências nominais dos equipamentos instalados e em condições de funcionar, na definição da Aneel. Ela não é a demanda da conta de luz.</p>
<p>Exemplo demonstrativo de um mercado de bairro com padaria. Os compressores têm 7,5 cv, e cada cv equivale a 0,736 kW.</p>
{tabela("Carga instalada do mercado do exemplo", ["Equipamentos", "Conta", "Potência"], [
    ("Fornos elétricos", "2 × 12 kW", "24,00 kW"),
    ("Compressores das câmaras frias", "3 × 7,5 cv × 0,736", "16,56 kW"),
    ("Ar-condicionado", "4 × 3,5 kW", "14,00 kW"),
    ("Expositores refrigerados", "8 × 1,2 kW", "9,60 kW"),
    ("Máquinas da padaria e do açougue", "soma das placas", "6,00 kW"),
    ("Iluminação", "soma das luminárias", "5,00 kW"),
    ("Caixas, informática e outros", "soma das placas", "4,50 kW"),
    ("<strong>Total</strong>", "", "<strong>79,66 kW</strong>"),
])}
{figura(SLUG, "Duas barras de carga instalada: 67,66 kW com um forno e 79,66 kW com dois, em relação ao limite de 75 kW", "O segundo forno levou o estabelecimento a cruzar o limite. A exigência acompanha a carga instalada.")}
<p>Com um forno, a soma era 67,66 kW, abaixo do limite. O segundo forno trouxe a obrigação do prontuário, mesmo que os dois nunca funcionem juntos. Se o medidor registra demanda máxima de 46 kW, a conclusão não muda.</p>
<p>E em prédio comercial? O manual do Ministério orienta considerar <strong>cada consumidor individualmente</strong>. As áreas comuns, com elevadores, bombas e garagem, contam como outro consumidor, a administração. Não se somam as salas de todos.</p>
<p>Também precisam de prontuário, qualquer que seja a carga, as empresas que operam no sistema elétrico de potência. Quem trabalha na proximidade dele, como prestadoras de telefonia em postes, segue uma lista própria de documentos (10.2.5.1).</p>
</section>
<section id="muda">
<h2>NR-10 atualizada: o que muda em 1º de junho de 2027</h2>
<p>O limite de 75 kW sai do texto. O prontuário passa a ser exigido de quem integra o sistema elétrico de potência ou realiza atividades em instalações de <strong>média ou alta tensão</strong> (10.15.6). Ao mesmo tempo, <strong>toda organização</strong> deverá ter projeto elétrico correspondente ao que foi executado e a documentação das inspeções e medições do aterramento (10.15.3 e 10.4.13). Também terá de inspecionar as instalações e manter relatório com medidas, plano de ação e cronograma (10.7.11).</p>
{tabela("A mesma empresa nas duas redações", ["Situação", "Até 31/05/2027", "A partir de 01/06/2027"], [
    ("Loja de 30 kW em baixa tensão", "Unifilar atualizado; sem prontuário", "Projeto elétrico, documentos do aterramento e relatório de inspeção; sem prontuário"),
    ("Mercado de 79,66 kW atendido em baixa tensão", "<strong>Prontuário</strong>", "Projeto, documentos do aterramento e relatório de inspeção; a forma de prontuário deixa de ser exigida"),
    ("Empresa de 60 kW que trabalha em cabine própria de média tensão", "Unifilar; o critério de 75 kW não a alcança", "<strong>Prontuário</strong>"),
    ("Indústria de 200 kW que trabalha em cabine própria", "<strong>Prontuário</strong>", "<strong>Prontuário</strong>, com resposta a emergências"),
])}
<p>Se houver trabalhador autorizado a intervir na parte elétrica, os procedimentos, permissões, comprovantes e testes de isolação continuam exigidos em todos os casos (10.15.4). Quem terceiriza a cabine deve definir quem opera e quem mantém, porque o novo critério fala em atividade realizada.</p>
<p>O valor de 75 kW não era arbitrário: corresponde, em regra, ao limite da ligação em baixa tensão pela rede aérea. Acima dele, o fornecimento costuma ser em média tensão. Por isso muitas empresas que têm prontuário hoje continuarão obrigadas.</p>
<p>Outras mudanças pedem planejamento:</p>
<ul>
<li><strong>Faixas de tensão:</strong> surge a média tensão, acima de 1.000 V até 36.200 V em corrente alternada.</li>
<li><strong>Arco elétrico:</strong> o projeto deve considerar o estudo de energia incidente, quando aplicável.</li>
<li><strong>Dispositivo DR:</strong> passa a constar da NR-10. Para tomadas de cozinhas, áreas de serviço e outras áreas molhadas não residenciais em instalações já existentes, a exigência começa em <strong>1º de junho de 2028</strong>.</li>
</ul>
</section>
<section id="prontuario">
<h2>O que o prontuário das instalações elétricas contém</h2>
<p>A lista abaixo é a do item 10.2.4 em vigor. A última coluna mostra onde a empresa costuma encontrar cada peça.</p>
{tabela("Conteúdo do prontuário, item a item", ["Peça", "O que precisa mostrar", "Onde procurar primeiro"], [
    ("Unifilar (10.2.3)", "Quadros, circuitos, proteções e aterramento atuais", "Projeto da obra, as built, porta dos quadros"),
    ("a) Procedimentos", "Passo a passo dos serviços e medidas de controle", "Manutenção, SST e contratadas"),
    ("b) SPDA e aterramento", "Inspeções e medições, com data e responsável", "Pasta do condomínio ou do AVCB"),
    ("c) EPC, EPI e ferramentas", "Especificação adequada à tensão e à tarefa", "Compras e fichas de entrega"),
    ("d) Trabalhadores", "Qualificação, habilitação, capacitação, treinamento e autorização", "RH e contratos de manutenção"),
    ("e) Testes de isolação", "Resultado dos ensaios em proteções isolantes", "Laboratório ou fornecedor"),
    ("f) Áreas classificadas", "Certificação dos materiais elétricos, se houver atmosfera explosiva", "Fabricante e projeto"),
    ("g) Relatório técnico", "Situação de a) até f), recomendações e cronograma", "Costuma ser a peça que falta"),
])}
<p>A alínea b) é atendida com registro de inspeção, e uma folha só com a medição em ohms deixa lacunas. Veja <a href="/conteudos/laudo-spda/">o que o laudo de SPDA precisa conter</a>. Se faltar a referência de projeto, a edificação pode precisar primeiro de um <a href="/projeto-spda/">projeto de SPDA</a>, com análise de risco, captação, descidas e aterramento.</p>
</section>
<section id="unifilar">
<h2>O diagrama unifilar é a peça que sustenta as outras</h2>
<p>O unifilar representa em um traço o caminho da energia, da entrada aos circuitos. Quem vai desligar um setor lê nele de onde vem a alimentação e qual disjuntor abrir. Confira se o seu informa:</p>
<ul>
<li>tensão, entrada, medição e proteção geral;</li>
<li>quadros e alimentadores, com seção dos condutores;</li>
<li>corrente nominal e capacidade de interrupção dos dispositivos;</li>
<li>carga de cada circuito e circuitos de reserva;</li>
<li>esquema de aterramento, condutor de proteção, DR e proteção contra surtos;</li>
<li>gerador, nobreak e geração solar, quando existirem.</li>
</ul>
<p>Faça um teste rápido: escolha três disjuntores e compare corrente e identificação com o desenho. Uma diferença já mostra que o arquivo não serve para liberar um serviço. Para entender o que está anotado, consulte <a href="/conteudos/aterramento-eletrico-tn-tt/">os esquemas de aterramento</a> e <a href="/conteudos/como-dimensionar-disjuntor/">a escolha do disjuntor</a>.</p>
{meio("O desenho não corresponde aos quadros, ou não existe projeto?", PROJETO, "Peça o unifilar e o projeto elétrico", SLUG)}
</section>
<section id="montar">
<h2>Como montar o prontuário a partir do que a empresa já tem</h2>
<ol>
<li><strong>Some a carga instalada.</strong> Percorra o local com uma lista de placas. A <a href="/conteudos/planilha-demanda-eletrica-residencial/">planilha de cargas</a> serve de modelo para organizar quantidades e potências, mesmo tendo sido feita para residências.</li>
<li><strong>Designe um responsável.</strong> O empregador, ou alguém formalmente designado, organiza e atualiza o conjunto (10.2.6).</li>
<li><strong>Crie nove pastas:</strong> unifilar, alíneas a) até g) e controle de revisões.</li>
<li><strong>Marque cada peça</strong> como atual, desatualizada, ausente ou não aplicável. Sem área classificada, registre isso na alínea f).</li>
<li><strong>Resolva primeiro o unifilar.</strong> Procedimento, bloqueio e relatório dependem dele.</li>
<li><strong>Feche com o relatório técnico</strong>, com prioridade, prazo e responsável por recomendação.</li>
</ol>
<p>Os documentos técnicos precisam ser elaborados por profissional legalmente habilitado (10.2.7). Se a empresa vai reformar, comece agora pelo projeto: ele atende à regra atual e à de 2027.</p>
</section>
<section id="treinamento">
<h2>Quem precisa do treinamento de NR-10 e qual a carga horária</h2>
<p>Precisa quem é autorizado a intervir em instalações elétricas: o eletricista, o técnico e também o engenheiro que entra na zona controlada. Ligar e desligar circuitos em baixa tensão, com equipamento em bom estado, não exige o curso.</p>
{tabela("Cargas horárias mínimas", ["Treinamento", "Hoje", "A partir de 01/06/2027"], [
    ("Básico", "40 h", "40 h"),
    ("Complementar do sistema elétrico de potência", "40 h, além do básico", "40 h"),
    ("Média e alta tensão no consumidor", "Sem módulo próprio", "16 h"),
    ("Área classificada", "Específico, sem carga fixada", "16 h"),
    ("Postes e estruturas compartilhadas com a rede elétrica", "Sem módulo próprio", "40 h, no lugar do básico e do complementar"),
    ("Reciclagem a cada dois anos", "Sem carga mínima fixada", "Mínimo de 16 h"),
])}
<p>Pela regra atual, há reciclagem antes dos dois anos se a pessoa mudar de função ou empresa, ficar afastada por mais de três meses ou se a instalação mudar de modo significativo. O certificado, sozinho, não autoriza: a empresa precisa conceder a autorização formal.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-10</h2>
<h3>O prontuário tem validade?</h3>
<p>A NR-10 não fixa um prazo em anos. Ele precisa permanecer atualizado, então a revisão acompanha mudança de carga, quadro, proteção, procedimento ou equipe. Inspeções, ensaios e treinamentos têm prazos próprios.</p>
<h3>A partir de qual tensão a NR-10 se aplica?</h3>
<p>O texto atual exclui a extrabaixa tensão: até 50 V em corrente alternada ou 120 V em corrente contínua. Tomadas de 127 V e 220 V estão dentro da norma.</p>
<h3>O treinamento pode ser feito a distância?</h3>
<p>A NR-1 admite ensino a distância ou semipresencial, cumpridos os requisitos do seu Anexo II. A parte prática só pode ser remota quando a norma específica prevê. A nova NR-10 diz expressamente que a prática será presencial.</p>
<h3>O que acontece com quem não tem o prontuário?</h3>
<p>A ausência pode gerar auto de infração, com multa graduada pelo número de empregados e pela gravidade. Situação de grave e iminente risco pode levar à interdição. A nova redação lista casos próprios, como intervir sem seguir a sequência de desenergização.</p>
</section>
""" + fontes([
        (CTPP + "arquivos/normas-regulamentadoras/nr-10-atualizada-2019-1.pdf", "Ministério do Trabalho e Emprego, NR-10 vigente até 31/05/2027"),
        (MTE + "assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2026-1/portaria-mte-no-737-nova-nr-10.pdf", "Portaria MTE nº 737/2026, publicada no DOU de 01/06/2026 e retificada em 24/06/2026"),
        (VIGENTES + "nr-10-atualizada-2026-1.pdf", "Nova redação da NR-10, com vigência a partir de 01/06/2027"),
        (CTPP + "arquivos/normas-regulamentadoras/nr-10_manual_de_auxilio_na_interpretacao_e_aplicacao_da_nr_10.pdf", "Ministério do Trabalho, manual de interpretação da NR-10, comentários ao item 10.2.4"),
        ("https://www.in.gov.br/en/web/dou/-/resolucao-normativa-aneel-n-1.000-de-7-de-dezembro-de-2021-368359651", "Aneel, Resolução Normativa nº 1.000/2021, arts. 2º e 23"),
        (VIGENTES + "nr-01-atualizada-2025-i-3.pdf", "NR-1, item 1.7.9, treinamento a distância e semipresencial"),
        (VIGENTES + "nr-28-atualizada-2026.pdf", "NR-28, fiscalização e penalidades"),
    ], nota="O mercado e suas cargas são um exemplo demonstrativo."),
    "decision": decisao(
        "Tenha o unifilar e o projeto que correspondem à sua instalação",
        "Informe o uso, a área, o município, a relação de cargas e a tensão de fornecimento, e envie os desenhos que existirem. A CONFENGE elabora o projeto elétrico com diagramas unifilares, quadros de cargas, proteções, aterramento e memorial, ou revisa o projeto recebido. A proposta identifica as entregas, o profissional responsável e a ART. Média tensão e subestação são conduzidas por equipe coordenada pela CONFENGE, com engenheiro eletricista.",
        PROJETO, "Solicitar proposta de projeto elétrico", SLUG,
        "Olá, CONFENGE. Li o guia da NR-10 e quero uma proposta de projeto elétrico com diagrama unifilar. Uso e área: ___. Município/UF: ___. Carga instalada e tensão, se souber: ___. Desenhos que já existem: ___."),
    "aside": [("/conteudos/aterramento-eletrico-tn-tt/", "Aterramento: TN, TT e IT"), ("/conteudos/como-dimensionar-disjuntor/", "Como dimensionar disjuntor"), ("/conteudos/laudo-spda/", "Laudo de SPDA")],
}


def desenho() -> str:
    x0, k = 60, 10.6  # px por kW
    lim = x0 + 75 * k
    b = t(x0, 78, "Carga instalada de um mercado", 50, anchor="start")
    for y, s, com, total, cor in ((210, "Com um forno", 12, "67,66 kW", INK), (430, "Com dois fornos", 24, "79,66 kW", RED)):
        base = 55.66 * k
        b += t(x0, y - 22, s, 46, anchor="start") + r(x0, y, base, 100, CONC, INK, 5)
        b += t(x0 + base / 2, y + 65, "outras cargas", 44)
        b += r(x0 + base, y, com * k, 100, LIME, INK, 5)
        b += t(x0 + base + 6 * k, y + 65, "forno", 42)
        b += t(x0 + (55.66 + com) * k + 22 if com == 24 else lim + 26, y + 67, total, 50, cor, "start")
    b += l(x0 + 67.66 * k, 430, x0 + 67.66 * k, 530, INK, 5)
    b += l(lim, 130, lim, 560, RED, 8, 'stroke-dasharray="22 16"')
    return b + t(lim, 612, "limite: 75 kW", 48, RED)
