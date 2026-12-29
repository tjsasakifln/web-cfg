"""Guia de 28/12/2026: NR-12, lista de conferência de uma máquina e ligação com o PGR."""

from __future__ import annotations

from guide_technical_figures import BLUE, CONC, DARK, INK, LIME, RED, SOFT, c, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela

SLUG = "nr-12-maquinas-e-equipamentos"
SST = "/seguranca-trabalho-apoio-tecnico/#contato-sst"
MTE = "https://www.gov.br/trabalho-e-emprego/pt-br/"
VIGENTES = (MTE + "acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
            "comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/")
PORTARIAS = MTE + "assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "seguranca-trabalho-apoio-tecnico",
    "journey": "sst",
    "theme": "Segurança do trabalho",
    "stage": "antes",
    "reason": "NR 12 tem 49,5 mil buscas mensais no Ubersuggest Brasil e 'nr 12 o que é', 6,6 mil. Os líderes explicam a norma em termos gerais; este guia aplica 12 conferências com item da norma a uma máquina concreta e leva o resultado ao inventário e ao plano de ação do PGR.",
    "title": "NR-12: o que é, o que exige e checklist de máquina",
    "h1": "NR-12: o que a norma exige e como conferir uma máquina item por item",
    "description": "NR-12 define a segurança de máquinas e equipamentos. Veja o que o fiscal pede, um checklist aplicado a uma máquina e como levar o resultado ao PGR.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Amassadeira com grade móvel, dois botões de emergência e placa de identificação",
    "search": "nr 12 o que é nr12 segurança em máquinas e equipamentos laudo nr 12 adequação nr 12 checklist nr 12 apreciação de riscos inventário de máquinas parada de emergência treinamento nr 12 carga horária máquina antiga PGR",
    "toc": [("o-que-e", "O que é a NR-12"), ("aplica", "A quais máquinas se aplica"), ("documentos", "O que o fiscal pede"),
            ("checklist", "Checklist de uma máquina"), ("apreciacao", "Apreciação de riscos"), ("pgr", "Da máquina ao PGR"),
            ("laudo", "Laudo NR-12"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="o-que-e">
<h2>NR-12: o que é e o que ela exige</h2>
<p><strong>A NR-12 é a norma do Ministério do Trabalho e Emprego que fixa os requisitos mínimos de segurança de máquinas e equipamentos, do projeto ao desmonte.</strong> Na prática, a empresa precisa impedir o acesso às zonas de perigo, ter partida e parada seguras, manter a máquina, capacitar quem trabalha nela e guardar a prova de tudo isso.</p>
<p>A ordem das medidas está no item 12.1.8: primeiro a proteção coletiva, depois as medidas administrativas ou de organização do trabalho e, por último, a proteção individual. Entregar luva a quem trabalha perto de uma engrenagem aberta inverte essa ordem.</p>
{figura(SLUG, "Amassadeira com grade móvel sobre a bacia, dois botões de parada de emergência e placa de identificação", "Como a máquina do exemplo deve ficar, já com o segundo botão. A prova do restante está nos registros. Desenho sem escala.")}
</section>
<section id="aplica">
<h2>A quais máquinas a NR-12 se aplica</h2>
<p>A regra vale para máquinas novas e usadas, em todas as atividades econômicas. Padaria, oficina, marcenaria e canteiro de obras entram, assim como a indústria. O item 12.1.4 deixa de fora:</p>
<ul>
<li>máquinas movidas à mão, a pedal ou por tração animal;</li>
<li>eletrodomésticos e equipamentos estáticos;</li>
<li>ferramentas elétricas portáteis e transportáveis que atendam à norma técnica de construção aplicável;</li>
<li>máquinas certificadas pelo Inmetro, desde que cumpridos todos os requisitos técnicos de construção ligados à segurança;</li>
<li>peças de museu, feira ou evento sem uso produtivo, com o público protegido.</li>
</ul>
<p>Antes de conferir a parte geral, procure a máquina nos anexos. Há regras próprias para panificação, açougue, prensas, injetoras, calçados, motosserras, máquinas agrícolas e equipamentos de elevação de pessoas. <strong>Se o anexo e a parte geral divergirem, vale o anexo</strong> (item 12.17.5.1).</p>
</section>
<section id="documentos">
<h2>O que o fiscal ou o cliente pede para ver</h2>
<p>O item 12.18.1 obriga o empregador a manter uma relação atualizada das máquinas à disposição da fiscalização. Ela é o índice: cada linha precisa levar aos demais documentos.</p>
{tabela("Documentos da NR-12 e a falha mais fácil de achar", ["Documento", "Item da NR-12", "Onde costuma falhar"], [
    ("Relação das máquinas", "12.18.1", "Equipamento comprado ou desativado e não atualizado"),
    ("Manual em português", "12.13.1 e 12.13.2", "Guardado no escritório, longe de quem usa"),
    ("Registro de manutenção", "12.11.2", "Lista peças trocadas e não conclui se a máquina está segura"),
    ("Procedimentos de trabalho e segurança", "12.14.1", "Texto genérico, sem partir da apreciação de riscos"),
    ("Material, presença, currículo do instrutor e avaliação", "12.16.5", "Só existe o certificado"),
    ("Projeto ou diagrama do sistema de segurança", "12.5.17", "Proteção alterada sem atualizar o desenho; exigível em função do risco"),
])}
<p>Os documentos podem ficar em meio físico ou digital (12.18.2). Clientes que auditam fornecedores costumam pedir a mesma prova, muitas vezes por máquina.</p>
</section>
<section id="checklist">
<h2>Checklist NR-12 aplicado a uma máquina</h2>
<p>Exemplo demonstrativo: uma amassadeira espiral com bacia de 80 litros, fabricada em 2016 e já instalada em uma padaria. Com 70 litros ou mais, ela é <strong>classe 2</strong> no Anexo VI. Isso muda a quantidade de botões de emergência.</p>
{tabela("Doze conferências e o resultado no exemplo", ["Ponto e item", "O que conferir", "No exemplo"], [
    ("1. Batedor (Anexo VI, 2.2)", "Proteção móvel intertravada, com duplo canal e interface de segurança categoria 3 ou superior", "Atende"),
    ("2. Bacia e roletes (Anexo VI, 2.3)", "Proteção fixa, ou móvel intertravada, na zona de contato", "Atende"),
    ("3. Tempo de parada (Anexo VI, 2.6 e 2.6.1)", "Até 2 s com a bacia vazia; até 2,5 s em máquina existente e já instalada", "2,3 s: <strong>atende</strong>"),
    ("4. Emergência (Anexo VI, 2.7)", "Classe 1: um botão. Classe 2: no mínimo dois", "Um botão: <strong>pendente</strong>"),
    ("5. Religação (12.4.2 e 12.5.7)", "Não parte sozinha quando a energia volta nem quando a grade é fechada", "Atende"),
    ("6. Correias e polias (12.5.9)", "Sem acesso por nenhum lado", "Atende"),
    ("7. Parte elétrica (12.3.2 e 12.3.5)", "Carcaça aterrada; painel fechado, sinalizado e com circuitos identificados", "Atende"),
    ("8. Placa (12.12.7)", "Fabricante, modelo, capacidade, série, ano, registro e peso", "Atende"),
    ("9. Manual (12.13.1 e 12.13.5)", "Disponível em português; se extraviado, reconstituído", "Extraviado: <strong>pendente</strong>"),
    ("10. Manutenção (12.11.2 e 12.11.3)", "Registro com conclusão sobre a segurança; energia bloqueada e etiquetada na intervenção", "Sem conclusão: <strong>pendente</strong>"),
    ("11. Procedimento (12.14.1 e 12.14.2)", "Operação, limpeza e ajuste descritos; inspeção no início do turno", "Atende"),
    ("12. Capacitação (12.16 e Anexo II)", "Teoria e prática antes de assumir a função", "Atende"),
])}
<p>Dois detalhes mudam a conclusão. Os 2,3 segundos passam porque a máquina já estava instalada; o limite de projeto é de 2 segundos. A norma ainda admite outra solução: um bloqueio que mantenha a grade fechada até o perigo cessar.</p>
<p>O segundo detalhe é o manual. Micro e pequenas empresas podem usar uma ficha de informação simplificada, mas só para máquinas <strong>fabricadas antes de 24 de junho de 2012</strong>. A amassadeira é de 2016, então o manual precisa ser reconstituído sob responsabilidade de profissional qualificado ou legalmente habilitado.</p>
{meio("Já conferiu as máquinas e precisa transformar as pendências em documento?", SST, "Organize o PGR e os procedimentos", SLUG)}
</section>
<section id="apreciacao">
<h2>Apreciação de riscos: a decisão que vem antes da grade</h2>
<p>A apreciação de riscos examina a máquina e responde qual proteção ela precisa ter. Dela saem a categoria do sistema de segurança e a necessidade de monitoramento ou de rearme manual. O manual do Ministério adota as etapas da ABNT NBR ISO 12100:</p>
<ol>
<li><strong>Limites:</strong> uso previsto, mau uso previsível, espaço e vida útil.</li>
<li><strong>Perigos:</strong> todas as tarefas, inclusive limpeza, ajuste e manutenção.</li>
<li><strong>Estimativa:</strong> gravidade do dano combinada com a probabilidade.</li>
<li><strong>Avaliação:</strong> decidir se o risco já foi reduzido o bastante.</li>
</ol>
<p>A segunda etapa é a que mais perde informação. Observe a máquina parada para limpeza, no fim do turno: é quando alguém abre a proteção e põe a mão na zona que a operação normal nunca alcança.</p>
<p>Nas máquinas de panificação, o próprio Anexo VI informa que os sistemas descritos já resultam da apreciação de risco. Os procedimentos, a limpeza e as condições do local continuam pedindo análise.</p>
</section>
<section id="pgr">
<h2>Como a NR-12 entra no inventário de riscos do PGR</h2>
<p>A apreciação olha para a máquina. O inventário da NR-1 olha para o trabalho: quem se expõe, em qual atividade e com qual nível de risco. Um documento alimenta o outro, e nenhum substitui o outro.</p>
{tabela("As pendências do exemplo dentro do PGR", ["Campo", "Registro da amassadeira"], [
    ("Atividade", "Preparo da massa e limpeza da bacia"),
    ("Perigo e fonte", "Aprisionamento e esmagamento pelo batedor em rotação"),
    ("Possível lesão", "Fratura ou amputação de dedos e mão"),
    ("Grupo exposto", "Dois padeiros e um auxiliar de limpeza"),
    ("Medidas existentes", "Grade intertravada, um botão de emergência, procedimento e capacitação"),
    ("Plano de ação", "Instalar o segundo botão, reconstituir o manual e corrigir a ficha de manutenção, cada ação com responsável, prazo e forma de verificação"),
])}
<p>Depois da correção, reavalie o risco. A NR-1 manda rever a avaliação após implantar medidas, após mudança que altere riscos e quando houver acidente. Para classificar o nível, use a <a href="/conteudos/nr-1-inventario-de-riscos/">matriz do inventário da NR-1</a>. Se a empresa ainda não tem o programa, veja <a href="/conteudos/pgr-obrigatorio/">quem precisa elaborar o PGR</a>.</p>
</section>
<section id="laudo">
<h2>Laudo NR-12 é obrigatório?</h2>
<p><strong>A NR-12 não exige, para as máquinas em geral, um documento chamado “laudo NR-12”.</strong> No texto vigente, a expressão “laudo técnico” aparece uma única vez, em regra específica do Anexo XII, sobre equipamentos de elevação de pessoas. O nome é usado no mercado para o relatório que compara a máquina com a norma, e um cliente pode pedi-lo em contrato.</p>
<p>O que a norma cobra é mais concreto. Os sistemas de segurança ficam sob responsabilidade técnica de profissional legalmente habilitado (12.5.2), e um projeto ou diagrama deles pode ser exigido conforme o risco (12.5.17). Ao receber um relatório, confira se ele identifica a máquina pela série, cita os itens, mostra fotos e medições e separa o que atende do que está pendente. Uma conclusão única para o galpão inteiro não permite corrigir nada.</p>
<p>Também não há validade anual no texto. O relatório retrata a máquina na data da visita e perde a base quando ela é modificada, muda de lugar ou recebe outra proteção.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-12</h2>
<h3>Máquina antiga precisa de adequação à NR-12?</h3>
<p>Sim, a norma alcança as usadas. O item 12.1.9.2 dispensa exigências de normas técnicas publicadas depois da fabricação, importação ou adequação, desde que a máquina atenda à NR-12 e às normas técnicas da sua época. Enquanto aguarda a correção, ela pode ficar segregada, bloqueada e sinalizada (12.1.6).</p>
<h3>Qual é a carga horária do treinamento de NR-12?</h3>
<p>Não existe um número único. O empregador define uma carga suficiente para o trabalho seguro, com o conteúdo do Anexo II. Há dois mínimos expressos: oito horas para operador de motosserra e oito horas por tipo de máquina para operador de injetora. A reciclagem é exigida quando mudanças significativas criam novos riscos.</p>
<h3>O que acontece se a máquina não atender?</h3>
<p>Cada item descumprido pode gerar auto de infração, com multa graduada pelo número de empregados e pela gravidade. Em grave e iminente risco, a máquina pode ser interditada. A falta de sistema de segurança na zona de perigo (12.5.1) está na faixa mais alta de infração da NR-28, a I4.</p>
<h3>Posso comprar ou vender máquina fora da norma?</h3>
<p>O item 12.15.2 proíbe fabricar, importar, vender, leiloar, alugar ou ceder máquina que não atenda à NR-12. Na compra de usada, peça manual, placa e registro das proteções antes de pagar. Risco de máquina e <a href="/conteudos/nr-16-periculosidade/">adicional de periculosidade</a> são assuntos separados: uma máquina perigosa não gera, por si só, os 30%.</p>
</section>
""" + fontes([
        (VIGENTES + "nr-12-atualizada-2025.pdf", "Ministério do Trabalho e Emprego, NR-12 vigente, com alterações até a Portaria MTE nº 344/2024"),
        (MTE + "assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2022/manual-de-aplicacao-da-nr-12.pdf", "Inspeção do Trabalho, manual de aplicação da NR-12, capítulo sobre apreciação de riscos"),
        (PORTARIAS + "2024/portaria-mte-no-1-419-nr-01-gro-nova-redacao.pdf", "Portaria MTE nº 1.419/2024, capítulo 1.5 da NR-1"),
        (VIGENTES + "nr-28-atualizada-2026.pdf", "NR-28, fiscalização, interdição e classificação das infrações"),
    ], nota="A amassadeira e seus resultados são um exemplo demonstrativo."),
    "decision": decisao(
        "Leve a situação das máquinas para um PGR que orienta a correção",
        "Informe a atividade da empresa, a relação das máquinas, os setores e os documentos que já existem. A CONFENGE elabora ou revisa o PGR, com inventário de riscos e plano de ação, prepara ordens de serviço e procedimentos e organiza os documentos de SST por versão e pendência. Você recebe os arquivos finais com responsável técnico identificado.",
        SST, "Solicitar proposta de documentação de SST", SLUG,
        "Olá, CONFENGE. Li o guia da NR-12 e quero uma proposta de documentação de SST. Atividade da empresa: ___. Quantidade de máquinas e setores: ___. Documentos que já existem: ___."),
    "aside": [("/conteudos/nr-1-inventario-de-riscos/", "NR-1: inventário e matriz de riscos"), ("/conteudos/pgr-obrigatorio/", "PGR: quem precisa"), ("/conteudos/nr-16-periculosidade/", "NR-16: periculosidade")],
}


def desenho() -> str:
    b = r(0, 560, 1200, 70, CONC, "none", 0)
    # corpo e cabeçote
    b += p("M690 560V150q0-40 40-40H770q40 0 40 40V560z", SOFT, INK, 7) + p("M430 110H770v80H470q-40 0-40-40z", CONC, INK, 7)
    # bacia, batedor e grade
    b += p("M400 350H690L650 520H440z", CONC, INK, 7) + r(470, 520, 220, 40, DARK, INK, 5)
    b += p("M545 190v60q-44 24 0 50q44 26 0 52q-40 22 0 48", stroke=DARK, w=15)
    b += p("M400 350Q400 215 500 205H690V350z", "none", BLUE, 8)
    for x in (450, 500, 595, 645):
        b += l(x, 350, x, 232 if x == 450 else 208, BLUE, 5)
    b += l(415, 285, 690, 285, BLUE, 5)
    # botões e placa
    for y in (190, 280):
        b += r(722, y - 32, 64, 64, LIME, INK, 4) + c(754, y, 21, RED, INK, 4)
    b += r(715, 400, 78, 62, "#fff", INK, 5) + "".join(l(727, y, 780, y, DARK, 5) for y in (417, 432, 447))
    # rótulos
    b += t(330, 200, "Grade móvel", anchor="end", c=BLUE) + t(330, 250, "intertravada", anchor="end", c=BLUE) + l(342, 220, 412, 262, BLUE, 4)
    b += t(330, 420, "Zona do", anchor="end") + t(330, 470, "batedor", anchor="end") + l(342, 425, 520, 385, w=4)
    b += t(870, 215, "Dois botões", anchor="start", c=RED) + t(870, 265, "de emergência", anchor="start", c=RED)
    b += l(858, 215, 790, 192, RED, 4) + l(858, 240, 790, 277, RED, 4)
    b += t(870, 425, "Placa de", anchor="start") + t(870, 475, "identificação", anchor="start") + l(858, 430, 800, 430, w=4)
    return b + t(600, 70, "Amassadeira de 80 litros: classe 2", 50)
