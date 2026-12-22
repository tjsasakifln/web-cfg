"""Guias de 22/12/2026: LTCAT e periculosidade (NR-16).

Ver docs/seo/2026-12-22-temas-vidiq-ubersuggest.md.
"""

from __future__ import annotations

from search_gap_demanda_pecas import COMUM, decisao, figura, fontes, meio, tabela

SST = "/seguranca-trabalho-apoio-tecnico/#contato-sst"
PERICIA = "/assistencia-tecnica-pericia-trabalhista/#contato-assistencia-tecnica-pericia-trabalhista"
LEI_8213 = "https://www.planalto.gov.br/ccivil_03/leis/l8213cons.htm"
DEC_3048 = "https://www.planalto.gov.br/ccivil_03/decreto/d3048.htm"
IN_128 = "https://portalin.inss.gov.br/in"
CLT = "https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm"
PORTARIA_13 = "https://www.gov.br/previdencia/pt-br/assuntos/rpps/documentos/PortariaInterministerialMPSMF13de9dejaneirode2026.pdf"
FUNDACENTRO = ("https://www.gov.br/fundacentro/pt-br/acesso-a-informacao/acoes-e-programas/pareceres-e-notas/"
               "avaliacao-de-Ruido-para-fins-de-Aposentadoria-Especial/3-parecer-tecnico-fundacentro.pdf")
NR16 = ("https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
        "comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-16-atualizada-2025-ii.pdf")
TST_LIVRO = "https://www.tst.jus.br/documents/d/guest/livrointernet-12-pdf"
TST_TABELA = "https://www.tst.jus.br/en/nugep-sp/recursos-repetitivos/tabela-completa"

GUIDES = [
    {
        **COMUM,
        "slug": "ltcat-o-que-e",
        "bridge": "seguranca-trabalho-apoio-tecnico",
        "journey": "sst",
        "theme": "Segurança do trabalho",
        "stage": "antes",
        "reason": "LTCAT tem 18,1 mil buscas mensais no Ubersuggest Brasil e 'o que é o LTCAT', 8,1 mil com dificuldade 16. Entrega a lista de conferência do art. 276 da IN 128, a regra de atualização e a conta do NEN em jornada longa, e leva à elaboração ou revisão do laudo.",
        "title": "LTCAT: o que é, validade e quem assina",
        "h1": "LTCAT: o que é, quem pode assinar e quando o laudo precisa ser refeito",
        "description": "LTCAT é o laudo que sustenta o PPP e a aposentadoria especial. Veja os 12 itens obrigatórios, a validade, a multa e a conta do ruído em turno longo.",
        "image": "/assets/guias/ltcat-o-que-e.jpg",
        "image_alt": "Sequência do registro previdenciário: exposição no posto de trabalho, LTCAT e PPP",
        "search": "ltcat o que é laudo técnico das condições ambientais do trabalho validade quem assina ppp aposentadoria especial ruído nen nho 01 s-2240 esocial pgr substitui multa",
        "toc": [("o-que-e", "O que é e para que serve"), ("itens", "Os 12 itens do laudo"), ("validade", "Validade e atualização"), ("ruido", "A conta do turno longo"), ("documentos", "LTCAT, PGR e PPP"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="o-que-e">
<h2>O que é o LTCAT</h2>
<p><strong>O LTCAT, Laudo Técnico das Condições Ambientais do Trabalho, é o documento que comprova para a Previdência se o trabalhador esteve exposto a agentes nocivos.</strong> Ele é expedido por médico do trabalho ou engenheiro de segurança do trabalho e sustenta o que a empresa declara no PPP e no eSocial. Dessa declaração dependem a aposentadoria especial do empregado e a contribuição adicional que a empresa pode ter de pagar.</p>
<p>O problema costuma aparecer tarde: o PPP foi enviado, o laudo que deveria sustentá-lo é antigo, e a máquina medida já saiu da fábrica. A Lei 8.213/1991 prevê penalidade tanto para quem não mantém o laudo atualizado quanto para quem emite documento em desacordo com ele. Em 2026, a multa dessa infração parte de <strong>R$ 34.997,79</strong>.</p>
{figura("ltcat-o-que-e", "Três blocos em sequência: exposição no posto de trabalho, LTCAT e PPP", "O PPP repete o que o laudo sustenta. Se o laudo não descreve o posto atual, o erro segue adiante.")}
</section>
<section id="itens">
<h2>Os 12 itens que o LTCAT precisa ter</h2>
<p>A lista vem do art. 276 da Instrução Normativa PRES/INSS 128/2022. Use a segunda coluna para conferir o laudo que você tem hoje.</p>
{tabela("Conferência do LTCAT pelo art. 276 da IN 128/2022", ["Item", "O que verificar no seu laudo"], [
    ("1. Individual ou coletivo", "Se coletivo, o grupo realmente faz a mesma tarefa no mesmo ambiente"),
    ("2. Identificação da empresa", "CNPJ e estabelecimento onde o trabalho acontece"),
    ("3. Setor e função", "Nomes iguais aos do cadastro e do eSocial"),
    ("4. Descrição da atividade", "Rotina real, com tempos, e não o texto do cargo"),
    ("5. Agente nocivo", "Agente previsto na legislação previdenciária"),
    ("6. Fontes geradoras", "Máquina ou processo localizado no ambiente"),
    ("7. Via e periodicidade", "Como e com que frequência a exposição ocorre"),
    ("8. Metodologia", "Norma de medição, aparelho, calibração e duração"),
    ("9. Medidas de controle", "Proteção coletiva e individual, com a eficácia avaliada"),
    ("10. Conclusão", "Responde se há exposição acima do critério aplicável"),
    ("11. Assinatura", "Médico do trabalho ou engenheiro de segurança identificado"),
    ("12. Data da avaliação", "Dia da avaliação ambiental, e não só o da emissão"),
])}
<p>Os itens 4, 8 e 9 merecem a leitura mais atenta. Uma atividade descrita de forma genérica não permite saber se a medição representa a jornada, e sem isso a conclusão perde apoio.</p>
</section>
<section id="validade">
<h2>LTCAT tem validade?</h2>
<p><strong>A IN 128 não fixa prazo de validade em anos.</strong> O laudo vale enquanto descreve o ambiente real e precisa ser atualizado quando o ambiente ou a organização do trabalho mudam. O art. 279 dá exemplos do que conta como alteração:</p>
<ul>
<li>mudança de leiaute;</li>
<li>substituição de máquinas ou equipamentos;</li>
<li>adoção ou alteração de proteção coletiva;</li>
<li>alcance dos níveis de ação estabelecidos na legislação.</li>
</ul>
<p>Um laudo de 2019 pode continuar servindo a um setor que não mudou. Outro, de seis meses atrás, perde a base no dia em que a prensa nova entra em operação. Por isso a pergunta útil é <strong>o que mudou desde a data da avaliação</strong>, e a resposta precisa estar registrada.</p>
<p>O laudo feito depois do período trabalhado também pode ser aceito. Nesse caso, a empresa declara expressamente que não houve alteração no ambiente ou na organização.</p>
{meio("Trocou máquina, processo ou leiaute depois do último laudo?", SST, "Peça a revisão do seu LTCAT", "ltcat-o-que-e")}
</section>
<section id="ruido">
<h2>Ruído de 84,5 dB(A) pode passar do limite de 85?</h2>
<p>Pode, quando o turno é longo. Desde 2004, o critério previdenciário é o <strong>NEN, Nível de Exposição Normalizado</strong>, acima de 85 dB(A). Ele converte a exposição medida para uma jornada padrão de 8 horas:</p>
<p><strong>NEN = NE + 10 × log<sub>10</sub>(jornada em minutos ÷ 480)</strong></p>
<p>Neste exemplo, o nível médio medido (NE) é sempre 84,5 dB(A). Só a duração da jornada muda. A conta exige medição pela NHO-01, da Fundacentro; a média de um aparelho ajustado para a NR-15 não serve.</p>
{tabela("O mesmo ruído em quatro jornadas", ["Jornada", "Correção", "NEN", "Resultado"], [
    ("6 horas", "−1,25 dB", "83,3 dB(A)", "Abaixo de 85"),
    ("8 horas", "0", "84,5 dB(A)", "Abaixo de 85"),
    ("10 horas", "+0,97 dB", "<strong>85,5 dB(A)</strong>", "Acima de 85"),
    ("12 horas", "+1,76 dB", "<strong>86,3 dB(A)</strong>", "Acima de 85"),
])}
<p>Quem trabalha em escala 12 × 36 e lê apenas “84,5” no relatório conclui o contrário do que o critério indica. Confira se o seu laudo informa o NEN e a jornada usada na conta. Para o adicional de insalubridade, o cálculo é outro: veja a <a href="/conteudos/nr-15-insalubridade/">dose de ruído pela NR-15</a>.</p>
</section>
<section id="documentos">
<h2>Diferença entre LTCAT, PGR, PPP e laudo de insalubridade</h2>
{tabela("Cada documento responde a uma pergunta", ["Documento", "Pergunta que responde", "Base"], [
    ("LTCAT", "Houve exposição que dá direito a tempo especial?", "Lei 8.213, art. 58"),
    ("PPP", "Qual é o histórico de trabalho e exposição desta pessoa?", "IN 128, arts. 281 a 284"),
    ("PGR", "Quais são os riscos e o que será feito para controlá-los?", "NR-1"),
    ("Laudo de insalubridade", "Há direito ao adicional, e em que grau?", "CLT, art. 195, e NR-15"),
])}
<p>O INSS admite que o PGR complemente ou substitua o LTCAT, <strong>desde que ele contenha os elementos do art. 276</strong>. Um PGR que lista perigos e ações, sem metodologia de medição nem conclusão previdenciária, não cumpre esse papel. Vale planejar os dois juntos, porque a visita e boa parte do levantamento são comuns. Comece por saber <a href="/conteudos/pgr-obrigatorio/">quem precisa ter o PGR</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre o LTCAT</h2>
<h3>Técnico de segurança pode assinar o LTCAT?</h3>
<p>Não. A Lei 8.213 atribui o laudo ao médico do trabalho ou ao engenheiro de segurança do trabalho. O técnico pode participar do levantamento.</p>
<h3>Empresa sem agente nocivo precisa de PPP?</h3>
<p>Sim. Com o PPP em meio digital, obrigatório para os períodos a partir de 1º de janeiro de 2023, o preenchimento alcança todos os empregados. No evento S-2240 do eSocial há um código próprio para a ausência de exposição.</p>
<h3>EPI eficaz afasta a aposentadoria especial?</h3>
<p>Em regra, sim, quando neutraliza de fato a nocividade. O ruído é a exceção: acima do limite, o STF decidiu no Tema 555 que a declaração de EPI eficaz no PPP não descaracteriza o tempo especial.</p>
<h3>Qual é o prazo do S-2240?</h3>
<p>Até o dia 15 do mês seguinte ao da admissão ou da alteração das condições de trabalho.</p>
</section>
""" + fontes([
            (LEI_8213, "Lei nº 8.213/1991, art. 58"),
            (DEC_3048, "Decreto nº 3.048/1999, arts. 68 e 283"),
            (IN_128, "INSS, Instrução Normativa nº 128/2022 consolidada, arts. 276 a 292"),
            (PORTARIA_13, "Portaria Interministerial MPS/MF nº 13/2026, valores das multas"),
            (FUNDACENTRO, "Fundacentro, parecer técnico sobre NR-15 e NHO-01"),
            ("https://portal.stf.jus.br/jurisprudenciaRepercussao/verAndamentoProcesso.asp?incidente=4170732&amp;numeroProcesso=664335&amp;classeProcesso=ARE&amp;numeroTema=555", "STF, Tema 555 da repercussão geral"),
            ("https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/mos-s-1-3-consolidada-ate-a-no-s-1-3-07-2026.pdf", "Manual de Orientação do eSocial, evento S-2240"),
        ]),
        "decision": decisao(
            "Tenha um LTCAT que sustente o PPP que você envia",
            "Informe a atividade, o número de setores e funções, a data do último laudo e o que mudou desde então. A CONFENGE examina o laudo e as medições existentes, aponta o que falta e elabora ou revisa o LTCAT quando os dados sustentam a conclusão, coerente com o PGR e com o eSocial.",
            SST, "Solicitar proposta de LTCAT", "ltcat-o-que-e",
            "Olá, CONFENGE. Li o guia do LTCAT e quero uma proposta. Atividade da empresa: ___. Setores e funções: ___. Data do último laudo: ___."),
        "aside": [("/conteudos/nr-15-insalubridade/", "NR-15: dose de ruído e laudo"), ("/conteudos/pgr-obrigatorio/", "PGR: quem precisa"), ("/terceirizacao-documentacao-sst/", "Terceirização da documentação de SST")],
    },
    {
        **COMUM,
        "slug": "nr-16-periculosidade",
        "bridge": "assistencia-tecnica-pericia-trabalhista",
        "journey": "sst",
        "theme": "Segurança do trabalho",
        "stage": "conflito",
        "reason": "Periculosidade tem 27,1 mil buscas mensais no Ubersuggest Brasil com dificuldade 19, e páginas de autoridade modesta aparecem na primeira página. Entrega o quadro de quem tem direito, as distâncias da NR-16 e a conta do adicional, e leva à assistência técnica na perícia.",
        "title": "Periculosidade: quem tem direito e a conta",
        "h1": "Periculosidade na NR-16: quem tem direito, como calcular os 30% e o que o laudo precisa provar",
        "description": "Periculosidade paga 30% do salário-base a quem se expõe a inflamáveis, eletricidade, moto e outros riscos. Veja distâncias da NR-16, cálculo e laudo.",
        "image": "/assets/guias/nr-16-periculosidade.jpg",
        "image_alt": "Área de risco de 7,5 metros ao redor de uma bomba de abastecimento de inflamável",
        "search": "periculosidade nr 16 adicional de periculosidade quem tem direito como calcular 30 por cento laudo de periculosidade inflamáveis eletricidade motocicleta área de risco 7,5 m insalubridade juntas súmula 364",
        "toc": [("direito", "Quem tem direito"), ("calculo", "Como calcular"), ("distancias", "Área de risco"), ("exposicao", "Tempo de exposição"), ("laudo", "O laudo"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="direito">
<h2>Quem tem direito ao adicional de periculosidade</h2>
<p><strong>Tem direito ao adicional de 30% quem trabalha exposto a inflamáveis, explosivos, energia elétrica, radiação ionizante, violência na segurança pessoal ou patrimonial, riscos do trânsito em motocicleta ou na função de agente de trânsito, nas condições da CLT e da NR-16.</strong> Dois metros ou alguns minutos podem decidir o caso: a norma trabalha com atividades, distâncias e quantidades definidas.</p>
{tabela("Atividades perigosas e o ponto que costuma decidir", ["Risco", "Onde está na NR-16", "O que verificar"], [
    ("Explosivos", "Anexo 1", "Quantidade armazenada e distância"),
    ("Inflamáveis", "Anexo 2", "Área de risco, volume e tipo de embalagem"),
    ("Segurança pessoal ou patrimonial", "Anexo 3", "Atividade e vínculo previstos no anexo"),
    ("Energia elétrica", "Anexo 4", "Tensão, proximidade e medidas de proteção coletiva"),
    ("Motocicleta", "Anexo 5", "Uso no trabalho em via aberta ao público"),
    ("Radiação ionizante ou substância radioativa", "Anexo próprio", "Atividade e área de risco listadas; Tema 248 do TST"),
    ("Agente de trânsito", "Anexo 6", "Função prevista na Lei 14.684/2023"),
])}
<p>O anexo das motocicletas é novo. A versão de 2014 foi anulada pela Justiça, e a atual vale <strong>desde 3 de abril de 2026</strong>. Ela exclui, entre outros casos, quem usa a moto só para ir e voltar do trabalho e quem a utiliza de forma eventual. Isso não apaga o período anterior: no Tema 101, o TST decidiu que o direito vem diretamente da CLT e que as exceções dependem de laudo, sem efeito retroativo.</p>
</section>
<section id="calculo">
<h2>Como calcular a periculosidade</h2>
<p>O adicional é de 30% sobre o <strong>salário-base</strong>, sem gratificações, prêmios ou participação nos lucros. Considere um frentista com salário-base de R$ 3.000,00 e gratificação de R$ 600,00.</p>
{tabela("Cálculo mensal do adicional", ["Conta", "Valor", "Situação"], [
    ("3.000,00 × 30%", "<strong>R$ 900,00</strong>", "Correta: usa o salário-base"),
    ("3.600,00 × 30%", "R$ 1.080,00", "Incorreta: inclui a gratificação"),
])}
<p>Eletricitários contratados sob a antiga Lei 7.369/1985 seguem outra base, a totalidade das parcelas salariais (Súmula 191). No exemplo, em 12 meses são R$ 10.800,00, antes dos reflexos em outras verbas e da correção. Pagar menos que 30%, ou proporcional às horas de exposição, não resolve: a Súmula 364 do TST considera inválida a norma coletiva que faça isso. E o pagamento espontâneo, mesmo parcial, torna o trabalho perigoso incontroverso, segundo a Súmula 453.</p>
</section>
<section id="distancias">
<h2>Área de risco: as distâncias da NR-16 para inflamáveis</h2>
{figura("nr-16-periculosidade", "Bomba de abastecimento com área de risco tracejada de 7,5 metros de raio, trabalhador e veículo dentro dela", "No abastecimento, a medida parte da bomba e também do ponto de abastecimento. Desenho sem escala.")}
{tabela("Áreas de risco do Anexo 2 mais discutidas", ["Situação", "Área de risco"], [
    ("Abastecimento de inflamáveis", "Toda a área de operação, no mínimo raio de 7,5 m do ponto de abastecimento e da bomba"),
    ("Tanques de inflamáveis líquidos", "Toda a bacia de segurança"),
    ("Vasilhames em local aberto", "Faixa de 3 m em torno dos pontos externos"),
    ("Vasilhames em recinto fechado", "Toda a área interna do recinto"),
    ("Enchimento de vasilhames com gás liquefeito", "Raio de 15 m dos bicos de enchimento"),
])}
<p>Repare na diferença entre a terceira e a quarta linha: o mesmo tambor que gera 3 metros de faixa no pátio torna perigoso <strong>todo o interior</strong> de um depósito fechado. Mudar o local de armazenagem pode mudar o enquadramento de um setor inteiro.</p>
<p>Há exclusões. Recipientes de até 5 litros lacrados na fabricação e embalagens certificadas dentro dos limites do Quadro I não caracterizam periculosidade, cumpridas as demais regras. Na conferência, volume, embalagem e distância devem ser registrados com foto, planta e data.</p>
{meio("A discussão no seu caso é sobre distância, volume ou tempo de exposição?", PERICIA, "Peça análise técnica da periculosidade", "nr-16-periculosidade")}
</section>
<section id="exposicao">
<h2>Exposição por poucos minutos dá direito?</h2>
<p>Depende da rotina. A Súmula 364 do TST reconhece o adicional na exposição permanente ou intermitente e o afasta no contato eventual, ou habitual por tempo extremamente reduzido. Os casos julgados mostram que contar minutos não basta:</p>
<ul>
<li><strong>Troca de cilindro de gás de empilhadeira:</strong> devido, mesmo por tempo extremamente reduzido (Tema 87 do TST).</li>
<li><strong>Motorista que só acompanha o abastecimento feito por outra pessoa:</strong> indevido (Tema 82).</li>
<li><strong>Baixa tensão em instalação de consumo:</strong> o Anexo 4 prevê o adicional quando faltam as medidas de proteção coletiva exigidas pela NR-10.</li>
</ul>
<p>Por isso a prova da rotina pesa tanto: ordem de serviço, escala, registro de abastecimento e entrevista no posto valem mais do que o nome do cargo.</p>
</section>
<section id="laudo">
<h2>O que conferir em um laudo de periculosidade</h2>
<ol>
<li><strong>Autor:</strong> engenheiro de segurança do trabalho ou médico do trabalho (CLT, art. 195).</li>
<li><strong>Enquadramento:</strong> cita anexo, item e alínea, e não apenas “NR-16”.</li>
<li><strong>Medidas:</strong> informa distância, volume e tensão, com origem do dado.</li>
<li><strong>Rotina:</strong> descreve tarefa, frequência e tempo de permanência.</li>
<li><strong>Exclusões:</strong> examina embalagem certificada, extrabaixa tensão e uso eventual.</li>
<li><strong>Período:</strong> avalia o posto como ele era na época discutida.</li>
</ol>
<p>Desde 3 de abril de 2026, o laudo caracterizador deve ficar disponível aos trabalhadores, aos sindicatos e à inspeção do trabalho (item 16.3.1). Em processo judicial, essas falhas viram perguntas no <a href="/conteudos/quesitos-pericia-insalubridade-periculosidade/">modelo de quesitos</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre periculosidade</h2>
<h3>Dá para receber periculosidade e insalubridade juntas?</h3>
<p>Não. O TST fixou, no Tema 17, que os adicionais não se acumulam, mesmo quando os fatos geradores são distintos. O empregado opta por um deles. Compare com os <a href="/conteudos/nr-15-insalubridade/">graus de insalubridade da NR-15</a>.</p>
<h3>Tanque de combustível do próprio caminhão gera adicional?</h3>
<p>A Lei 14.766/2023 exclui os tanques originais de fábrica e os suplementares certificados, destinados ao consumo próprio do veículo.</p>
<h3>A empresa pode deixar de pagar?</h3>
<p>O direito cessa com a eliminação do risco (CLT, art. 194). A mudança precisa ser real, verificável e demonstrada em laudo.</p>
<h3>Quem trabalha com computador ou tomada comum tem direito?</h3>
<p>Ligar e desligar equipamentos em baixa tensão, com materiais conforme as normas técnicas, não gera o adicional (Anexo 4, item 2).</p>
</section>
""" + fontes([
            (NR16, "Ministério do Trabalho e Emprego, NR-16 vigente"),
            (CLT, "CLT, arts. 193 a 197"),
            (TST_LIVRO, "TST, Súmulas 191, 364 e 453"),
            (TST_TABELA, "TST, recursos repetitivos, Temas 17, 82, 87, 101 e 248"),
            ("https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2025/portaria-mte-no-2-021-aprova-o-anexo-v-atividades-com-motocicletas-da-nr-16.pdf", "Portaria MTE nº 2.021/2025, motocicletas"),
        ]),
        "decision": decisao(
            "Chegue à perícia de periculosidade com a prova técnica pronta",
            "Quesito genérico recebe resposta genérica. A CONFENGE formula perguntas sobre distância, volume e rotina, analisa o laudo e fundamenta o parecer, para a empresa ou para o trabalhador; o acompanhamento da diligência entra quando previsto na proposta. Diga a etapa do processo, o prazo e o risco discutido. O retorno sai em até 2 dias úteis, com a leitura do caso, o que será entregue e o que falta para a proposta.",
            PERICIA, "Solicitar proposta de assistência técnica", "nr-16-periculosidade",
            "Olá, CONFENGE. Li o guia de periculosidade e preciso de assistência técnica. Etapa do caso: ___. Risco discutido: ___. Prazo: ___."),
        "aside": [("/conteudos/quesitos-pericia-insalubridade-periculosidade/", "Modelo de quesitos"), ("/conteudos/nr-15-insalubridade/", "NR-15: graus e dose de ruído"), ("/conteudos/impugnacao-laudo-pericial-engenharia/", "Impugnação ao laudo pericial")],
    },
]
