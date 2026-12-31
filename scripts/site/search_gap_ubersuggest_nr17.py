"""Guia de 28/12/2026: NR-17, AEP e AET."""

from __future__ import annotations

from guide_technical_figures import CONC, DARK, INK, LIME, RED, c, cota, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela

SLUG = "nr-17-ergonomia"
SST = "/seguranca-trabalho-apoio-tecnico/#contato-sst"
MTE = ("https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
       "comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/")

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "seguranca-trabalho-apoio-tecnico",
    "journey": "sst",
    "theme": "Segurança do trabalho",
    "stage": "antes",
    "reason": "NR-17 tem 40,5 mil buscas mensais e 'análise ergonômica do trabalho', 880, no Ubersuggest Brasil. Entrega os quatro gatilhos da AET com exemplo, a regra por porte e um posto resolvido até a linha do inventário, e leva ao PGR com fatores ergonômicos.",
    "title": "NR-17: AEP ou AET? Quando cada uma é exigida",
    "h1": "NR-17: quando basta a AEP e quando a norma exige a análise ergonômica (AET)",
    "description": "A NR-17 pede avaliação ergonômica preliminar e, em quatro situações, a AET. Veja a regra para ME e EPP, um posto resolvido e o registro no PGR.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Posto de separação de caixas antes e depois: alcance de 65 cm com carga no piso e de 35 cm com mesa elevatória",
    "search": "nr 17 o que é ergonomia avaliação ergonômica preliminar aep análise ergonômica do trabalho aet diferença quando fazer me epp grau de risco inventário pgr posto de trabalho levantamento de carga 60 cm",
    "toc": [("o-que-e", "O que a NR-17 exige"), ("aep-ou-aet", "AEP ou AET"), ("me-epp", "Regra para MEI, ME e EPP"), ("exemplo", "Um posto resolvido"), ("inventario", "Registro no PGR"), ("medidas", "Medidas por tipo de posto"), ("psicossociais", "Riscos psicossociais"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="o-que-e">
<h2>NR-17: o que é e o que ela exige da empresa</h2>
<p><strong>A NR-17 é a norma de ergonomia: ela obriga a empresa a adaptar o trabalho às pessoas, começando por uma avaliação ergonômica preliminar (AEP) registrada.</strong> A análise ergonômica do trabalho (AET), mais profunda, é exigida em quatro situações. Os resultados entram no inventário de riscos, e as medidas, no plano de ação do PGR. A norma alcança toda organização com empregados pela CLT, do escritório ao canteiro.</p>
<p>Ergonomia, aqui, vai além da cadeira. O item 17.1.1.1 inclui levantamento e transporte de materiais, mobiliário, máquinas e ferramentas, conforto do ambiente e a própria organização do trabalho: ritmo, metas, pausas e exigência de tempo.</p>
</section>
<section id="aep-ou-aet">
<h2>AEP e AET: qual é a diferença e quando fazer cada uma</h2>
<p>A AEP percorre as situações de trabalho, identifica os perigos e indica o que corrigir. Pode ser qualitativa, semiquantitativa, quantitativa ou combinar abordagens. Quando ela encontra a causa e a medida é conhecida, a empresa corrige e acompanha. <strong>Basta um dos quatro gatilhos do item 17.3.2 para a AET ser devida</strong>, e só para a situação de trabalho afetada, sem precisar cobrir a empresa inteira.</p>
{tabela("Os quatro gatilhos da AET", ["Gatilho", "Como aparece na prática (exemplos)"], [
    ("a) É preciso aprofundar", "A AEP aponta esforço no ombro, mas não explica se vem da altura da bancada, do ritmo ou da ferramenta"),
    ("b) A medida foi inadequada ou insuficiente", "A bancada foi trocada há seis meses, e as queixas continuam"),
    ("c) O acompanhamento de saúde sugere", "O PCMSO associa casos de dor lombar ao mesmo setor"),
    ("d) A análise de acidente ou doença indica", "A investigação de um afastamento aponta causa ligada às condições de trabalho"),
])}
<p>A AET segue etapas fixadas no item 17.3.3: análise da demanda, estudo da organização e da atividade real, justificativa do método, diagnóstico, recomendações e devolução dos resultados com participação dos trabalhadores. Preencher um questionário postural, sozinho, não cumpre esse percurso. O relatório fica disponível na empresa por <strong>20 anos</strong>.</p>
<p>Nas duas avaliações, os empregados precisam ser ouvidos. Registre data, participantes e o que relataram.</p>
</section>
<section id="me-epp">
<h2>Microempresa e empresa de pequeno porte precisam de AET?</h2>
<p>Depende do porte e do grau de risco do CNAE no quadro da NR-4. Comércio atacadista de alimentos tem grau 2; construção de edifícios, grau 3.</p>
{tabela("O que cada empresa precisa fazer", ["Empresa", "AEP", "AET"], [
    ("MEI", "Atende a NR-17 no que for aplicável", "Não é obrigado"),
    ("ME ou EPP, graus de risco 1 e 2", "Sim, registrada", "Só pelos gatilhos <strong>c</strong> e <strong>d</strong>: saúde, acidente ou doença"),
    ("ME ou EPP, graus de risco 3 e 4", "Sim, registrada", "Pelos quatro gatilhos"),
    ("Demais empresas", "Sim, registrada", "Pelos quatro gatilhos"),
])}
<p>Uma confusão comum: a pequena empresa dispensada de elaborar o PGR continua com a AEP. Segundo o Ministério do Trabalho, nesse caso a AEP passa a ser o documento que comprova a gestão dos riscos ergonômicos. Confira se a sua empresa <a href="/conteudos/pgr-obrigatorio/">precisa ter o PGR</a>.</p>
</section>
<section id="exemplo">
<h2>Exemplo de avaliação ergonômica preliminar em um posto</h2>
<p>Exemplo demonstrativo: uma distribuidora de grau de risco 2 tem um posto de separação. Uma pessoa retira 240 caixas de 18 kg de um palete no piso, em 4 horas seguidas. São 60 caixas por hora, uma por minuto, e <strong>4.320 kg levantados no período</strong>. Nas caixas do fundo, a pega fica a 65 cm do corpo.</p>
{figura(SLUG, "À esquerda, trabalhador inclinado alcança caixa no piso a 65 cm do corpo; à direita, a caixa está em mesa elevatória a 35 cm", "A mesma caixa em duas condições. A medida é horizontal, do corpo até a pega. Desenho sem escala.")}
<p>A avaliação encontra três problemas verificáveis:</p>
<ul>
<li><strong>Alcance:</strong> 65 cm passa dos 60 cm do item 17.5.2.1, que veda o levantamento não eventual nessa condição quando ele pode comprometer a saúde.</li>
<li><strong>Altura da pega:</strong> a carga no piso obriga a flexão do tronco, contra o item 17.5.2.</li>
<li><strong>Duração:</strong> são 4 horas sem alternância. O item 17.5.4 oferece a alternância ou a pausa entre períodos de no máximo 2 horas como uma das medidas.</li>
</ul>
<p>A causa está clara, e a solução é conhecida: mesa elevatória giratória, que traz a pega para 35 cm; metade das caixas segue em palete fechado, movida por paleteira; troca de tarefa a cada 2 horas. O levantamento manual cai para 120 caixas, ou <strong>2.160 kg</strong>. Aqui a AEP basta, com plano de ação e nova verificação depois da mudança.</p>
<p>Mude um dado e a resposta muda. Se o médico do trabalho relatar casos de lombalgia ligados a esse posto, o gatilho “c” se cumpre e a AET passa a ser obrigatória, mesmo sendo uma EPP de grau 2.</p>
</section>
<section id="inventario">
<h2>Como a ergonomia entra no inventário do PGR</h2>
<p>O item 17.3.5 manda integrar ao inventário os resultados da AEP e a revisão indicada pela AET. Veja o posto anterior, com a escala 5 × 5 explicada no guia do <a href="/conteudos/nr-1-inventario-de-riscos/">inventário de riscos da NR-1</a>:</p>
{tabela("Linha do inventário para o posto do exemplo", ["Campo", "Registro"], [
    ("Atividade", "Separação manual, 240 caixas de 18 kg em 4 horas"),
    ("Perigo e circunstância", "Levantamento repetitivo, pega no piso e a 65 cm do corpo"),
    ("Possível agravo", "Lombalgia, hérnia de disco e lesão de ombro, com possibilidade de dano permanente"),
    ("Grupo exposto", "Separadores do turno da manhã"),
    ("Medida existente", "Orientação sobre levantamento de carga"),
    ("Avaliação", "Severidade 4 × probabilidade 4 = 16, crítico"),
    ("Plano de ação", "Suspender já a pega acima de 60 cm; instalar mesa, paleteira e rodízio, cada um com responsável e data"),
    ("Depois das medidas", "Severidade 4 × probabilidade 3 = 12, alto, porque ainda depende do rodízio; a confirmar no posto"),
])}
<p>A severidade não caiu: a mesa reduz a chance da lesão, e a pior consequência possível continua a mesma. O risco que sobrou mostra o próximo passo, que é reduzir o peso da caixa ou mecanizar o restante.</p>
<p>“Postura inadequada, risco médio, orientar o funcionário” não permite conferir nada. Atividade, medida em centímetros, peso, frequência e prazo permitem.</p>
{meio("Sua AEP está pronta, mas o inventário do PGR ainda não mostra os riscos ergonômicos?", SST, "Peça a revisão do inventário", SLUG)}
</section>
<section id="medidas">
<h2>Medidas da NR-17 por tipo de posto</h2>
{tabela("O que conferir e corrigir", ["Posto", "O que a norma pede", "Item"], [
    ("Computador", "Tela ajustável e sem reflexo; assento com altura ajustável, borda arredondada e apoio lombar", "17.6.6 e 17.7.3"),
    ("Notebook de uso não eventual", "Meio de adaptar teclado, mouse ou tela, como suporte com teclado externo", "17.7.3.2"),
    ("Bancada sentada", "Espaço para pernas e pés; apoio quando a planta do pé não alcança o piso", "17.6.3 e 17.6.4"),
    ("Trabalho em pé", "Alternância com a posição sentada, quando possível, e assento com encosto para as pausas", "17.6.2 e 17.6.7"),
    ("Tarefa repetitiva", "Duas ou mais medidas entre pausa, alternância, mudança da tarefa e solução técnica", "17.4.3.1"),
    ("Sala climatizada com atenção constante", "Ar entre 18 e 25 °C e ruído de fundo conforme norma técnica; nos demais casos, até 65 dB(A)", "17.8.4"),
])}
<p>As pausas do item 17.4.3 contam como tempo de trabalho e são usufruídas fora do posto. Também não podem ser compensadas com aumento de ritmo.</p>
<p>Quanto ao peso, a NR-17 não fixa um número único. A CLT limita a 60 kg a remoção individual e, para mulheres e menores, a 20 kg no trabalho contínuo e 25 kg no ocasional. São tetos legais: 18 kg já foram um problema no exemplo, pelo alcance e pela repetição.</p>
</section>
<section id="psicossociais">
<h2>Onde entram os riscos psicossociais da NR-1</h2>
<p>Na mesma AEP. <strong>Desde 26 de maio de 2026</strong>, a NR-1 diz expressamente que os riscos ergonômicos incluem os fatores psicossociais relacionados ao trabalho e manda considerar as condições de trabalho nos termos da NR-17. No posto do exemplo, isso significa perguntar também quem define a meta de uma caixa por minuto e o que ocorre quando ela atrasa.</p>
<p>O Supremo suspendeu, em cautelar na ADPF 1.316, multas e outras sanções baseadas em cinco itens da NR-1 sobre esses fatores. A última prorrogação vale por 90 dias contados de <strong>23 de dezembro de 2026</strong>, até março de 2027. A obrigação de avaliar continua em vigor. O modelo de registro está no guia sobre <a href="/conteudos/riscos-psicossociais-pgr-nr-1/">riscos psicossociais no PGR</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-17</h2>
<h3>Quem pode fazer a AEP?</h3>
<p>As normas não reservam a avaliação a uma profissão. A empresa designa responsável ou equipe com conhecimento compatível com os riscos, segundo as perguntas e respostas do Ministério.</p>
<h3>A AEP tem validade?</h3>
<p>A NR-17 não fixa prazo próprio. Integrada ao PGR, ela acompanha a revisão da avaliação de riscos: em regra a cada dois anos, ou antes, se o processo mudar, a medida falhar ou houver acidente ou doença.</p>
<h3>O que acontece se a empresa não fizer?</h3>
<p>Ela pode ser autuada. Na NR-28, tanto a falta da AEP quanto a falta da AET devida são infrações de grau 4, o mais alto da escala.</p>
<h3>A NR-17 mudou em 2026?</h3>
<p>Mudou no Anexo II, de teleatendimento. Pela Portaria MTE 2.141, de 3 de dezembro de 2026, quem adotar por negociação coletiva a jornada de transição precisa revisar a AEP e, quando cabível, a AET. As regras de AEP e AET tratadas acima não foram alteradas.</p>
</section>
""" + fontes([
        (MTE + "nr-17-atualizada-2023.pdf", "Ministério do Trabalho e Emprego, NR-17 vigente, com a alteração de dezembro de 2026"),
        (MTE + "nr-01-atualizada-2025-i-3.pdf", "NR-1 vigente, capítulo 1.5 e item 1.8"),
        ("https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/perguntas-e-respostas-gro-pgr-maio-2026", "MTE, perguntas e respostas sobre GRO e PGR"),
        (MTE + "nr-04-atualizada-2023.pdf", "NR-4, graus de risco por CNAE"),
        (MTE + "nr-28-atualizada-2026.pdf", "NR-28, graus de infração"),
        ("https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm", "CLT, arts. 198, 390 e 405"),
        ("https://www.in.gov.br/web/dou/-/portaria-/mte-n-2.141-de-3-de-dezembro-de-2026-748186259", "Portaria MTE nº 2.141/2026"),
        ("https://portal.trt3.jus.br/internet/jurisprudencia/repercussao-geral-e-controle-concentrado-adi-adc-e-adpf-stf/downloads/adpf-1316-acordao-referendo-medida-cautelar-nr-1.pdf", "STF, ADPF 1.316, acórdão do referendo da cautelar"),
        ("https://www.migalhas.com.br/quentes/470945/andre-mendonca-prorroga-ate-marco-suspensao-de-sancoes-da-nr-1", "Migalhas, prorrogação da cautelar da ADPF 1.316 até março de 2027"),
    ]),
    "decision": decisao(
        "Leve a ergonomia para um PGR que mostre causa, medida e prazo",
        "Informe a atividade, os setores e funções, o porte da empresa e o que já existe: AEP, AET, PGR ou registros de queixas. A CONFENGE elabora ou revisa o inventário de riscos com os fatores ergonômicos e psicossociais, transforma as recomendações em plano de ação e entrega os arquivos digitais, com responsável identificado e ART quando aplicável.",
        SST, "Solicitar proposta de PGR", SLUG,
        "Olá, CONFENGE. Li o guia da NR-17 e quero incluir a ergonomia no PGR. Atividade: ___. Setores e funções: ___. Documentos que já temos: ___."),
    "aside": [("/conteudos/nr-1-inventario-de-riscos/", "NR-1: inventário de riscos"), ("/conteudos/pgr-obrigatorio/", "PGR: quem precisa"), ("/conteudos/riscos-psicossociais-pgr-nr-1/", "Riscos psicossociais no PGR")],
}


def _caixa(x, y):
    return r(x, y, 96, 72, LIME) + l(x + 48, y, x + 48, y + 72, INK, 3)


def desenho() -> str:
    b = r(0, 500, 1200, 130, CONC, "none", 0) + l(600, 40, 600, 610, DARK, 4, 'stroke-dasharray="14 14"')
    b += t(300, 72, "Antes", 54) + t(900, 72, "Depois", 54)
    # antes: tronco flexionado, caixa no piso
    b += c(330, 232, 34) + p("M190 498L205 400L190 315", w=24) + p("M190 315L305 258", w=30) + p("M292 268L350 350L415 440", w=16)
    b += r(370, 484, 190, 16, DARK) + _caixa(395, 412)
    b += cota(190, 415, 556, "65 cm", RED, 56)
    # depois: tronco ereto, caixa na mesa
    b += c(790, 160, 34) + p("M790 498V340", w=24) + p("M790 340V212", w=30) + p("M790 228L815 300L900 306", w=16)
    b += r(870, 340, 200, 18, DARK) + p("M890 482L1050 360M1050 482L890 360", stroke=DARK, w=10) + r(870, 482, 200, 18, DARK)
    b += _caixa(900, 268)
    b += cota(790, 900, 556, "35 cm", "#166534", 56)
    return b
