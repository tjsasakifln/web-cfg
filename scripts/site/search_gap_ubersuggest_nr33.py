"""Guia de 28/12/2026: NR-33, espaço confinado."""

from __future__ import annotations

from guide_technical_figures import BLUE, CONC, INK, LIME, RED, SOIL, c, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela

SLUG = "nr-33-espaco-confinado"
OBRA = "/pgr-documentacao-sst-obras/#contato-obra"
CTPP = ("https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
        "comissao-tripartite-partitaria-permanente/")

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "pgr-documentacao-sst-obras",
    "journey": "sst",
    "theme": "Segurança do trabalho",
    "stage": "antes",
    "reason": "NR-33 tem 22,2 mil buscas mensais e 'espaço confinado', 5,4 mil, no Ubersuggest Brasil. Entrega o critério aplicado a nove locais de obra e condomínio, a leitura de gases resolvida e a divisão entre contratante e contratada, e leva à documentação de SST da obra.",
    "title": "NR-33: o que é espaço confinado e como liberar",
    "h1": "NR-33: como saber se o local é espaço confinado e o que fazer antes da entrada",
    "description": "Caixa d'água, cisterna, poço de elevador ou vala: veja quando a NR-33 se aplica, o que a PET deve conter, os limites de gases e quem faz o quê.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Cisterna em corte, com medição de gases no topo, no meio e no fundo, feita pelo supervisor de entrada do lado de fora",
    "search": "nr 33 espaço confinado o que é permissão de entrada e trabalho pet vigia supervisor de entrada caixa d'água cisterna poço de elevador silo galeria vala limite de oxigênio 19,5 23 lie h2s resgate condomínio obra",
    "toc": [("o-que-e", "O que é espaço confinado"), ("quadro", "Nove locais, um a um"), ("antes", "Antes da entrada"), ("pet", "O que a PET contém"), ("gases", "Leitura dos gases"), ("papeis", "Quem faz o quê"), ("contratar", "Obra e condomínio que contratam"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="o-que-e">
<h2>O que é espaço confinado pela NR-33</h2>
<p><strong>Espaço confinado é o local que reúne três condições ao mesmo tempo: não foi projetado para a permanência contínua de pessoas, tem meios limitados de entrada e saída, e nele existe ou pode existir atmosfera perigosa.</strong> Há uma regra direta para reservatórios: se o espaço não é destinado à permanência de pessoas, tem acesso limitado e armazena material capaz de engolfar ou afogar alguém, já é espaço confinado. Confirmado o caso, ninguém entra sem permissão de entrada e trabalho (PET), medição do ar e vigia.</p>
<p>Atmosfera perigosa é a que tem falta ou excesso de oxigênio, contaminante capaz de causar dano ou mistura explosiva. Repare no “possa existir”: o ar pode estar bom na abertura da tampa e piorar com a solda, a pintura ou o lodo revolvido. Tamanho não é critério. Um tanque enorme pode ser espaço confinado, e um cômodo apertado, não.</p>
</section>
<section id="quadro">
<h2>Caixa d'água, cisterna e poço de elevador são espaços confinados?</h2>
<p>O quadro aplica o critério da norma a situações comuns. Onde a resposta é “depende”, o que decide é a terceira condição ou a forma de acesso, e a conclusão deve ficar escrita. Enquanto houver dúvida, trate o local como espaço confinado.</p>
{tabela("O critério aplicado a nove locais", ["Local", "Resposta", "O que decide"], [
    ("Caixa d'água com acesso por alçapão", "<strong>Sim</strong>", "Reservatório com acesso limitado e risco de afogamento; produtos de limpeza e impermeabilização agravam o ar"),
    ("Cisterna", "<strong>Sim</strong>", "Mesma regra, com menor renovação de ar por ficar enterrada"),
    ("Silo de grãos ou cimento", "<strong>Sim</strong>", "Material que engolfa; poeira e gases podem somar risco"),
    ("Galeria, poço de visita e fossa", "<strong>Sim</strong>, no caso típico", "Esgoto e matéria orgânica podem gerar gás sulfídrico e metano"),
    ("Tubulão escavado à mão", "<strong>Trate como sim</strong>", "A NR-18 exige capacitação em NR-33 e plano de resgate"),
    ("Poço de elevador", "Depende", "Acesso por escada e uso não contínuo já existem; infiltração de esgoto, solvente, solda ou ar parado no fundo levam ao sim"),
    ("Vala aberta", "Depende", "Rasa, larga e com saída fácil: em geral, não. Funda, estreita, perto de esgoto ou gás, ou com motor ao lado: trate como sim"),
    ("Casa de bombas enterrada", "Depende", "Alçapão, água acumulada e ar parado apontam para sim"),
    ("Casa de máquinas com porta e ventilação", "Em geral, não", "Acesso normal e ar renovado; outros riscos continuam no PGR"),
])}
<p>“Não é espaço confinado” também não significa “sem risco”. A vala com mais de 1,25 m exige, pela NR-18, projeto de talude ou escoramento e saída rápida. No poço de elevador há queda e energia: veja a <a href="/conteudos/nr-35-zona-livre-de-queda/">zona livre de queda da NR-35</a> e a <a href="/conteudos/nr-18-guarda-corpo/">proteção de vãos com guarda-corpo</a>.</p>
</section>
<section id="antes">
<h2>O que precisa estar pronto antes da entrada</h2>
<p>A primeira pergunta é se a entrada pode ser evitada: inspeção por câmera, limpeza por fora, equipamento içado para manutenção no piso. Quando não pode, confira esta sequência.</p>
<ol>
<li><strong>Cadastro do espaço:</strong> identificação, volume, aberturas e dimensões, acessos, croqui com bloqueios e perigos.</li>
<li><strong>Responsável técnico</strong> indicado formalmente. Ele adapta a PET, elabora os procedimentos e o plano de resgate.</li>
<li><strong>Equipe capacitada</strong> e com aptidão registrada no ASO.</li>
<li><strong>Sinalização e bloqueio</strong> do acesso contra entrada não autorizada.</li>
<li><strong>Energias controladas:</strong> bomba desligada, registro fechado, bloqueio e etiqueta individuais.</li>
<li><strong>Ventilação, purga ou lavagem.</strong> Oxigênio puro é proibido.</li>
<li><strong>Medição do ar</strong> feita com o supervisor de entrada do lado de fora.</li>
<li><strong>Resgate disponível</strong>, com meio de acionamento testado.</li>
</ol>
<p>Se um item falhar, a entrada espera. As medidas também precisam constar no plano de ação do <a href="/conteudos/pgr-obrigatorio/">PGR</a>.</p>
</section>
<section id="pet">
<h2>Permissão de entrada e trabalho: o que a PET deve conter</h2>
<p>A PET é emitida pelo supervisor antes de toda entrada, inclusive a de cinco minutos. Use esta lista para conferir o seu modelo com o item 33.5.6:</p>
<ul>
<li>qual espaço será acessado e com que objetivo;</li>
<li>perigos e controles previstos no PGR, com o bloqueio de energias;</li>
<li>perigos e medidas verificados na hora;</li>
<li>resultado numérico da avaliação do ar, feita imediatamente antes;</li>
<li>nome completo e função de supervisores, vigias e autorizados;</li>
<li>data e hora de emissão e de encerramento;</li>
<li>assinatura de supervisores e vigias.</li>
</ul>
<p><strong>A validade é de até uma jornada.</strong> Com prorrogação, que tem requisitos próprios, o total não passa de 24 horas. A PET se encerra quando o serviço termina, surge condição não prevista, todos saem ou entra um vigia que não estava relacionado. Em papel, são duas vias: uma com o supervisor, outra com o vigia. O arquivo é de 5 anos.</p>
{meio("Vai entrar em cisterna, poço ou galeria e a documentação ainda não está pronta?", OBRA, "Peça os documentos da entrada", SLUG)}
</section>
<section id="gases">
<h2>Limites de gases no espaço confinado, com uma leitura resolvida</h2>
<p>O oxigênio indicado é 20,9%. A NR-33 aceita de 19,5% a 23% <strong>desde que a causa da variação seja conhecida e controlada</strong>. O modelo de PET pede inflamáveis abaixo de 10% do limite inferior de explosividade (LIE). Para os gases tóxicos, os limites de tolerância da NR-15, fixados para jornadas de até 48 horas semanais, são 8 ppm no gás sulfídrico (H<sub>2</sub>S) e 39 ppm no monóxido de carbono (CO).</p>
{figura(SLUG, "Corte de uma cisterna com sonda de medição em três alturas e supervisor de entrada ao lado da tampa aberta", "Gases têm densidades diferentes. O guia técnico do Ministério orienta medir no topo, no meio e no fundo.")}
{tabela("Exemplo demonstrativo: limpeza de uma cisterna", ["Medição", "O<sub>2</sub>", "Inflamáveis", "H<sub>2</sub>S", "Decisão"], [
    ("Topo, antes de ventilar", "20,6%", "0% LIE", "2 ppm", "Sozinha, parece boa"),
    ("Fundo, antes de ventilar", "<strong>18,9%</strong>", "4% LIE", "<strong>11 ppm</strong>", "Entrada proibida"),
    ("Topo, meio e fundo, depois de ventilar", "20,9% nos três", "0% LIE", "0 ppm", "Atmosfera aceita; conferir os demais itens da PET"),
])}
<p>Quem mede só na tampa libera uma cisterna que tem dois parâmetros fora no fundo.</p>
<p>Há um segundo erro, menos visível: confiar apenas no oxigênio. Para o ar cair de 20,9% para 19,5%, outro gás precisa ocupar cerca de <strong>6,7% do volume, ou 67.000 ppm</strong> (1 − 19,5 ÷ 20,9). Já 100 ppm de H<sub>2</sub>S, mais de 12 vezes o limite de tolerância, reduzem o oxigênio em apenas 0,002 ponto. O visor continua mostrando 20,9%. Por isso o detector precisa de sensor específico para cada gás previsto.</p>
<p>O monitoramento segue contínuo enquanto houver alguém dentro. Se o alarme tocar, a saída é imediata. A calibração do aparelho é feita por laboratório acreditado pelo Inmetro.</p>
</section>
<section id="papeis">
<h2>Vigia, supervisor de entrada e equipe de resgate</h2>
{tabela("Papel e capacitação de cada um", ["Quem", "O que faz", "Inicial", "Periódica"], [
    ("Supervisor de entrada", "Emite, cancela e encerra a PET; testa o ar e os equipamentos", "40 h", "8 h por ano"),
    ("Vigia", "Fica fora, controla quem entra e sai, mantém contato e ordena o abandono", "16 h", "8 h por ano"),
    ("Trabalhador autorizado", "Executa o serviço conforme a PET e comunica riscos", "16 h", "8 h por ano"),
    ("Equipe de emergência", "Executa o salvamento e participa do simulado anual", "24 h ou 32 h, conforme o nível", "24 h ou 32 h, a cada 2 anos"),
])}
<p>Pelo menos metade da carga é prática. O vigia não passa ferramenta, não busca material e não entra para socorrer: ele aciona a equipe e opera o sistema de retirada de pessoas.</p>
<p>O plano de resgate traz os perigos da operação, a equipe, o tempo de resposta, as técnicas e os equipamentos, além dos simulados. A equipe pode ser interna ou externa, mas precisa cumprir o tempo previsto. Escrever apenas o telefone dos bombeiros deixa esse tempo sem resposta.</p>
</section>
<section id="contratar">
<h2>Obra ou condomínio que contrata o serviço: quem responde pelo quê</h2>
<p>Contratar a limpeza da cisterna ou a impermeabilização da caixa d'água não transfere tudo. Quem possui o espaço e quem executa têm deveres distintos.</p>
{tabela("Divisão entre contratante e contratada", ["Quem possui o espaço", "Quem executa"], [
    ("Entrega o cadastro do espaço", "Entrega o inventário de riscos daquele trabalho"),
    ("Informa os riscos sob sua gestão", "Apresenta procedimentos, modelo de PET e plano de resgate"),
    ("Sinaliza e bloqueia o acesso", "Comprova capacitação e aptidão da equipe"),
    ("Supervisiona a atividade contratada", "Emite a PET, mantém vigia e monitora o ar"),
    ("Mantém cadastro, PETs emitidas e inventário recebido", "Articula o resgate com o plano de emergência do local"),
])}
<p>Peça os documentos junto com a proposta comercial, e não no dia. Se o prestador disser que “é rápido e não precisa de PET”, a resposta está no item 33.5.5: toda e qualquer entrada precisa. E mesmo que o contratante não esteja obrigado a cumprir a NR-33, a contratada continua obrigada.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre espaço confinado</h2>
<h3>O supervisor de entrada pode ser também o vigia?</h3>
<p>Pode, quando a PET prevê. Nesse período, ele cumpre as regras do vigia: permanece do lado de fora e não acumula outra tarefa.</p>
<h3>Qual é a diferença entre NR-33, NR-35 e área classificada?</h3>
<p>A NR-33 trata do espaço confinado, e a NR-35, do trabalho com risco de queda acima de 2 m. Área classificada é a que pode ter mistura explosiva. Descer por uma escada em um tanque de combustível pode envolver as três.</p>
<h3>Um vigia pode cuidar de duas entradas?</h3>
<p>Pode, em condições restritas: espaços no seu campo visual, mesma atividade, até dois trabalhadores em cada um e visão deles pelo acesso. As duas últimas podem ser dispensadas com vigilância eletrônica prevista na análise de riscos e no procedimento.</p>
<h3>Qual versão da NR-33 está valendo?</h3>
<p>A redação da Portaria MTP 1.690, de 15 de junho de 2022. Definições que falam em “ventilação insuficiente para remover contaminantes” vêm do texto anterior.</p>
</section>
""" + fontes([
        (CTPP + "arquivos/normas-regulamentadoras/nr-33-atualizada-2022-_retificada.pdf", "Ministério do Trabalho e Emprego, NR-33 vigente"),
        (CTPP + "arquivos/normas-regulamentadoras/nr-33_guia_tecnico_da_nr_33.pdf", "MTE, guia técnico da NR-33 (redação anterior), para a medição em três alturas"),
        (CTPP + "arquivos/normas-regulamentadoras/nr-15-anexo-11.pdf", "NR-15, Anexo 11, limites de tolerância"),
        (CTPP + "normas-regulamentadora/normas-regulamentadoras-vigentes/nr-18-atualizada-2020.pdf", "NR-18, item 18.7.2, escavação e tubulão"),
        (CTPP + "normas-regulamentadora/normas-regulamentadoras-vigentes/nr-01-atualizada-2025-i-3.pdf", "NR-1, item 1.5.8, serviços de terceiros"),
    ]),
    "decision": decisao(
        "Libere a frente com PGR, APR e permissão coerentes entre si",
        "Informe o tipo de obra ou serviço, o local de entrada, o método previsto e os documentos que já existem. A CONFENGE elabora ou revisa o PGR da obra, a APR, os procedimentos e a documentação da permissão de trabalho a partir dessas informações, em formato digital. Sua equipe recebe o conjunto organizado para conferir as condições no local e liberar cada entrada.",
        OBRA, "Solicitar documentação da obra", SLUG,
        "Olá, CONFENGE. Li o guia da NR-33 e preciso da documentação para uma entrada. Local: ___. Serviço previsto: ___. Documentos que já temos: ___."),
    "aside": [("/conteudos/nr-35-zona-livre-de-queda/", "NR-35: zona livre de queda"), ("/conteudos/nr-18-guarda-corpo/", "NR-18: guarda-corpo"), ("/conteudos/pgr-obrigatorio/", "PGR: quem precisa")],
}


def desenho() -> str:
    b = r(0, 190, 1200, 440, SOIL, "none", 0) + l(0, 190, 1200, 190, INK, 6)
    b += r(330, 190, 560, 390, CONC, INK, 6) + r(366, 226, 488, 318, "#fff", INK, 5)
    b += r(540, 184, 130, 48, "#fff", "none", 0) + l(540, 184, 540, 226, INK, 6) + l(670, 184, 670, 226, INK, 6)
    b += r(366, 490, 488, 54, "#cfe3f4", "none", 0) + l(366, 490, 854, 490, BLUE, 5)
    # tampa aberta
    b += p("M670 184L740 110", w=14)
    # sonda e pontos
    b += p("M470 120Q600 60 605 190V470", stroke=RED, w=7)
    for y, s in ((270, "topo"), (365, "meio"), (460, "fundo")):
        b += c(605, y, 17, RED) + t(645, y + 16, s, 50, anchor="start")
    # supervisor de entrada
    b += c(400, 62, 28) + p("M400 92V150M400 148L382 188M400 148L418 188M400 108L448 122", w=13) + p("M371 56a29 29 0 0 1 58 0z", LIME, INK, 4)
    b += r(444, 100, 34, 46, LIME, INK, 4)
    b += t(345, 120, "supervisor", 50, anchor="end") + t(770, 100, "tampa aberta", 46, anchor="start")
    b += t(165, 370, "medir em", 46) + t(165, 424, "3 alturas", 46, RED)
    return b + t(1045, 380, "cisterna", 48)
