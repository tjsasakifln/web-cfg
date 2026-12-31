"""Guia de 28/12/2026: retrofit de edifícios."""

from __future__ import annotations

from guide_technical_figures import INK, LIME, RED, SOIL, l, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela

SLUG = "retrofit-predial"
CONTATO = "/inspecao-diagnostico-edificacoes/#contato-inspecao"
ANTAC = "https://eventos.antac.org.br/index.php/entac/article/download/1994/1798/6364"
NBR_6120 = "https://www.normas.com.br/visualizar/abnt-nbr-nm/5215/abnt-nbr6120-acoes-para-o-calculo-de-estruturas-de-edificacoes"
TABELA_6120 = "https://calculistadeaco.com.br/tabela-de-cargas-variaveis-nbr6120-19/"
LBI = "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13146.htm"
CODIGO_CIVIL = "https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm"
SP_INCENDIO = "https://www.al.sp.gov.br/repositorio/legislacao/decreto/2024/decreto-69118-09.12.2024.html"
DL_25 = "https://www.planalto.gov.br/ccivil_03/decreto-lei/del0025.htm"
LC_214 = "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm"
SP_REQUALIFICA = "https://legislacao.prefeitura.sp.gov.br/leis/lei-17577-de-20-de-julho-de-2021"
SP_DECRETO = "https://legislacao.prefeitura.sp.gov.br/leis/decreto-65233-de-5-de-junho-de-2026"
MCMV = "https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14620.htm"
FORBES = "https://forbes.com.br/forbes-money/forbes-real-estate/2026/08/retrofit-imobiliario-valorizacao-sao-paulo/"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "inspecao-diagnostico-edificacoes",
    "journey": "obra",
    "theme": "Inspeção e diagnóstico",
    "stage": "antes",
    "reason": "Retrofit tem 18,1 mil buscas mensais no Ubersuggest Brasil. Responde o que é e a diferença para reforma, mostra a conta de carga na mudança de escritório para apartamento e a lista do que investigar antes de comprar, e leva ao diagnóstico do edifício.",
    "title": "Retrofit predial: o que é e o que checar antes",
    "h1": "Retrofit predial: o que é, a diferença para reforma e o que investigar antes de comprar ou projetar",
    "description": "Retrofit atualiza um edifício existente para um uso atual. Veja a diferença para reforma, a conta de carga na troca de uso, etapas, custo e incentivos.",
    "image": f"/assets/guias/{SLUG}.jpg",
    "image_alt": "Carga de uso por atividade: apartamento 1,5, escritório 2,5, academia 5 e estantes de livros 6 quilonewtons por metro quadrado",
    "search": "retrofit o que é retrofit predial retrofit de edifícios retrofit de fachada diferença entre retrofit e reforma restauro requalificação etapas custo por m² incentivos IPTU São Paulo escritório em apartamento carga NBR 6120",
    "toc": [("o-que-e", "O que é retrofit"), ("diferenca", "Retrofit, reforma e restauro"), ("carga", "A conta da troca de uso"), ("investigar", "O que investigar antes"), ("regras", "Regras que o novo uso aciona"), ("etapas", "Etapas"), ("custo", "Custo e viabilidade"), ("incentivos", "Incentivos em 2026"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "body": f"""
<section id="o-que-e">
<h2>O que é retrofit em um edifício</h2>
<p><strong>Retrofit predial é a atualização de um edifício existente, ou de um de seus sistemas, para que ele volte a atender a um uso atual sem ser demolido.</strong> A intervenção pode trocar instalações, fachada, elevadores e proteção contra incêndio, reorganizar os andares e mudar o uso, como no escritório antigo que vira apartamento. A estrutura costuma ficar. Por isso, a primeira pergunta é se ela suporta o que vem depois.</p>
<p>A definição atribuída à ABNT NBR 15575-1 fala em remodelar ou atualizar o edifício com novas tecnologias e conceitos, em geral para valorizar o imóvel, mudar o uso, estender a vida útil e gastar menos energia.</p>
</section>
<section id="diferenca">
<h2>Qual é a diferença entre retrofit, reforma e restauro</h2>
<p>O tamanho da obra não separa um do outro. O que separa é o objetivo.</p>
{tabela("Qual intervenção descreve o seu caso", ["Intervenção", "Objetivo", "Exemplo", "O que decide o projeto"], [
    ("Manutenção", "Conservar o desempenho que já existia", "Refazer o rejunte da fachada", "Plano de manutenção e estado atual"),
    ("Reforma", "Alterar ou renovar uma parte", "Mudar o layout de um andar", "O que a mudança afeta ao redor"),
    ("Retrofit", "Atualizar o edifício para exigências atuais", "Trocar elétrica, climatização e fachada e mudar o uso", "Capacidade do prédio existente diante do novo uso"),
    ("Restauro", "Preservar o valor histórico ou artístico", "Recuperar ornamentos com técnica compatível", "Valor do bem e órgão de patrimônio"),
])}
<p>Os quatro podem conviver. Um prédio tombado pode ter a fachada restaurada e as instalações internas atualizadas. Em bem tombado pela União, o art. 17 do Decreto-Lei 25/1937 exige autorização prévia do órgão de patrimônio até para reparar ou pintar. Requalificação e reabilitação são termos mais amplos, usados por leis urbanas; antes de contar com um benefício, leia como a lei local define o dela.</p>
</section>
<section id="carga">
<h2>A estrutura antiga aguenta o novo uso? Faça esta conta</h2>
<p>A ABNT NBR 6120:2019 atribui a cada uso uma carga mínima de cálculo, o peso previsto de pessoas, móveis e objetos. Cada 1 kN/m² equivale a cerca de 100 kg por metro quadrado.</p>
{figura(SLUG, "Barras comparando a carga de uso: apartamento 1,5, escritório 2,5, academia 5 e estantes de livros 6 kN por metro quadrado", "Carga variável por uso, em kN/m². Trocar o uso pode aliviar a laje ou dobrar a exigência.")}
{tabela("De escritório (2,5 kN/m²) para outro uso", ["Novo uso", "Carga variável", "Variação", "Leitura inicial"], [
    ("Quarto, sala e cozinha residenciais", "1,5 kN/m²", "Menos 40%", "Há folga de uso, que o acabamento pode consumir"),
    ("Área de serviço residencial", "2,0 kN/m²", "Menos 20%", "Conferir também água, esgoto e impermeabilização"),
    ("Escritório", "2,5 kN/m²", "Igual", "Conferir arquivos, equipamentos e danos"),
    ("Academia", "5,0 kN/m²", "O dobro", "Verificação estrutural e de vibração"),
    ("Sala com estantes de livros de até 2,2 m", "6,0 kN/m²", "2,4 vezes", "Verificação antes de fechar o negócio"),
])}
<h3>Exemplo: escritório que vira apartamento de 40 m²</h3>
<p>À primeira vista sobra 1,0 kN/m². Agora some o que a obra acrescenta. Neste exemplo, o apartamento tem 12 m de paredes internas com 2,70 m de altura. A parede de bloco cerâmico de 9 cm, com 1 cm de revestimento por face, pesa 1,1 kN/m²; a de drywall, 0,5 kN/m².</p>
{tabela("A mesma planta com duas soluções", ["Parcela", "Solução pesada", "Solução leve"], [
    ("Uso residencial", "1,50", "1,50"),
    ("Contrapiso novo", "5 cm: 0,05 x 21 = 1,05", "Piso colado sobre a base existente: 0"),
    ("Paredes internas", "Bloco cerâmico: 1,1 x 2,70 x 12 / 40 = 0,89", "Drywall: 0,5 x 2,70 x 12 / 40 = 0,41"),
    ("Total em kN/m²", "3,44", "1,91"),
    ("Diante dos 2,5 do escritório", "0,94 acima", "0,59 abaixo"),
])}
<p>O uso ficou mais leve, mas a obra com contrapiso e alvenaria pesa <strong>38% mais</strong> que a carga de uso anterior. Com paredes secas e sem contrapiso novo, a soma fica 24% abaixo dela. É por isso que a escolha do acabamento entra no começo do estudo, junto com a estrutura.</p>
<p><strong>A conta serve de triagem e não aprova nem reprova a laje.</strong> Passar dos 2,5 pede verificação; ficar abaixo não a dispensa. Ela não desconta o piso e as divisórias que serão retirados, nem trata de parede concentrada sobre a laje, dano, vento ou reservatório novo. O prédio também pode ter sido calculado com outra edição da norma, então o valor de partida deve sair do projeto original. A decisão vem com levantamento e cálculo, no <a href="/laudo-estrutural/">laudo estrutural</a>. Se faltar capacidade, o <a href="/reforco-estrutural/">projeto de reforço estrutural</a> define onde e como intervir.</p>
{meio("Está avaliando um prédio para mudar de uso? Envie o endereço, o uso atual, o uso pretendido e as plantas que existirem. A CONFENGE define o que verificar primeiro.", CONTATO, "Pedir diagnóstico do edifício", SLUG)}
</section>
<section id="investigar">
<h2>O que investigar antes de comprar o prédio</h2>
<p>Comece pelo que pode inviabilizar o uso, e não pelo que aparece na fachada. Esta lista cabe na fase de proposta, antes de assumir o preço.</p>
{tabela("Conferência técnica antes da compra", ["Sistema", "O que verificar", "O que pode mudar no negócio"], [
    ("Documentos", "Matrícula, projeto aprovado, habite-se, tombamento e zoneamento do novo uso", "O uso pode não ser permitido, ou a área real pode ser menor"),
    ("Estrutura", "Projeto original, armaduras, resistência do concreto, corrosão, fissuras e furos já feitos", "Reforço, limite de carga por andar e escolha de paredes leves"),
    ("Altura livre", "Distância entre lajes e vigas onde passarão dutos e tubos", "Forro baixo demais ou menos unidades por andar"),
    ("Luz e ventilação", "Profundidade do andar e posição das janelas", "Quartos sem janela no miolo da planta"),
    ("Hidráulica", "Prumadas, reservatórios e caminho para novos banheiros", "Mais furos em laje e mais peso de água"),
    ("Elétrica", "Entrada, demanda e espaço para medidores", "Nova entrada de energia e obra na calçada"),
    ("Incêndio", "Escadas, saídas, reserva de água e compartimentação", "Perda de área para escada ou reservatório"),
    ("Acessibilidade", "Entrada, elevador, circulação e sanitários", "Elevador maior ou rampa que ocupa o térreo"),
    ("Fachada", "Revestimento solto ou oco, caixilhos e infiltração", "Recuperação antes de qualquer revestimento novo"),
])}
<p>A <a href="/conteudos/inspecao-predial-nbr-16747/">inspeção predial</a> organiza o estado geral e as prioridades. Quando as plantas não batem com o que está construído, o levantamento para <a href="/conteudos/projeto-as-built/">projeto as built</a> vem antes do novo projeto. Ensaios entram onde a dúvida altera a decisão: extrair amostras do prédio inteiro sem uma pergunta definida gasta dinheiro e pode não responder nada.</p>
</section>
<section id="regras">
<h2>Quais regras atuais o edifício passa a atender</h2>
<p>Manter a casca antiga não mantém todas as exigências antigas.</p>
<ul>
<li><strong>Acessibilidade.</strong> O art. 56 da Lei 13.146/2015 alcança construção, reforma, ampliação e mudança de uso de edificações abertas ao público, de uso público ou privadas de uso coletivo. Veja as medidas da <a href="/conteudos/nbr-9050-acessibilidade/">NBR 9050</a>.</li>
<li><strong>Incêndio.</strong> A regra é estadual. Em São Paulo, o Decreto 69.118/2024 aciona as medidas de segurança quando há mudança de ocupação ou uso, ampliação, aumento de altura ou reforma que altere o leiaute. O <a href="/conteudos/avcb-clcb-o-que-e/">AVCB ou CLCB</a> do uso anterior não resolve o novo.</li>
<li><strong>Licença municipal.</strong> O uso precisa ser permitido na zona. Área, vagas e altura existentes podem ter tratamento próprio quando a construção é regular.</li>
<li><strong>Desempenho.</strong> A NBR 15575 define retrofit, mas não fixa um conjunto de requisitos para ele. Combine por escrito quais metas de ruído, calor e durabilidade o projeto vai perseguir.</li>
</ul>
</section>
<section id="etapas">
<h2>Como funciona um retrofit, etapa por etapa</h2>
<ol>
<li><strong>Estudo de uso.</strong> Zoneamento, programa e número de unidades que a planta comporta.</li>
<li><strong>Diagnóstico.</strong> Documentos, vistoria, medição e ensaios escolhidos pela dúvida.</li>
<li><strong>Decisão.</strong> Comparar três cenários: atualizar sistemas, mudar o uso ou demolir e construir.</li>
<li><strong>Projeto.</strong> Arquitetura, estrutura e instalações compatibilizadas sobre o prédio medido, e não sobre a planta antiga.</li>
<li><strong>Aprovação.</strong> Prefeitura, bombeiros e patrimônio, quando houver.</li>
<li><strong>Orçamento e sequência.</strong> Demolição controlada, escoramento, acesso de material e, em prédio ocupado, fases por prumada ou andar.</li>
<li><strong>Obra e registro final.</strong> Achado atrás do forro volta ao projeto; o as built fecha o que ficou.</li>
</ol>
</section>
<section id="custo">
<h2>Quanto custa um retrofit por metro quadrado</h2>
<p>Não há índice público de custo por metro quadrado específico para retrofit entre as fontes consultadas. Uma referência nomeada: em agosto de 2026, a Forbes Brasil publicou custo médio na casa de <strong>R$ 6,5 mil por m², apenas na construção</strong>, informado pela incorporadora Somauma, de São Paulo. É o número de uma empresa e de seus prédios. Compra do imóvel, projetos, taxas e financiamento ficam de fora.</p>
<p>O valor do seu caso depende de quanto da estrutura, da fachada e das prumadas pode ficar. Monte o orçamento com quantitativos do prédio medido e separe uma reserva para o que só aparece depois da demolição.</p>
<h3>Quando o retrofit vale a pena</h3>
<p>Os sinais favoráveis são estrutura em bom estado, boa localização, área existente maior do que a lei permitiria construir hoje e janelas bem distribuídas. Pesam contra: pé-direito baixo, andar muito profundo, corrosão espalhada, falta de lugar para escada de emergência e uso vedado na zona. Dois ou três desses juntos pedem comparação séria com a demolição.</p>
</section>
<section id="incentivos">
<h2>Que incentivos existem em 2026</h2>
<p>Dependem do endereço, do uso e do pedido no prazo. Trate cada um como hipótese até confirmar.</p>
<ul>
<li><strong>São Paulo, área central.</strong> A Lei 17.577/2021, do Requalifica Centro, prevê isenção de IPTU nos três primeiros anos após o certificado de conclusão, com volta gradual do imposto, ISS de 2% nos serviços ligados à obra e isenção de ITBI, conforme as condições da lei e, em regra, para fatos geradores até 31/12/2030. O benefício é revogado se a requalificação não for concluída. O art. 16-B, incluído em 2025, prevê ainda redução de 60% do IPTU por 48 meses para imóvel reformado ou requalificado no perímetro da lei, mediante requerimento. Para quem está no programa, ela começa depois das isenções; não acumula com outros benefícios. O Decreto 65.233/2026 atualizou a regulamentação. Confira perímetro e data do prédio.</li>
<li><strong>Reforma tributária.</strong> Os arts. 158 a 163 da Lei Complementar 214/2025 preveem redução de 60% nas alíquotas de IBS e CBS em operações de projetos de reabilitação urbana de zonas históricas e áreas críticas. O projeto precisa ser apresentado pelo município e aprovado por comissão, e parte das definições depende de lei ordinária federal. A redução não é automática.</li>
<li><strong>Minha Casa, Minha Vida.</strong> A Lei 14.620/2023 inclui unidades vindas do retrofit de prédios degradados, não utilizados ou subutilizados, com prioridade para áreas centrais e históricas. Reforma de unidade isolada não conta.</li>
</ul>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes</h2>
<h3>O que é retrofit de fachada?</h3>
<p>É a atualização do fechamento externo: caixilhos, revestimento, vedação e proteção solar. Uma fachada nova sobreposta acrescenta peso e recebe vento, portanto a fixação e a base precisam de verificação. Revestimento solto deve ser tratado antes.</p>
<h3>Dá para fazer retrofit com o prédio ocupado?</h3>
<p>Dá em muitos casos, por prumada, andar ou sistema. O projeto precisa manter saída de emergência, energia, água e proteção contra incêndio em cada fase. Mudança de uso completa costuma pedir o prédio vazio.</p>
<h3>Quem assina o projeto de retrofit?</h3>
<p>Cada disciplina tem responsável habilitado, com ART no CREA ou RRT no CAU. Uma coordenação técnica reúne arquitetura, estrutura, instalações e incêndio, porque a mudança de um altera os outros.</p>
<h3>Retrofit em condomínio precisa de assembleia?</h3>
<p>Em geral, sim, e o quórum do Código Civil depende do que muda:</p>
<ul>
<li><strong>Obra útil:</strong> maioria dos condôminos. <strong>Voluptuária:</strong> dois terços (art. 1.341).</li>
<li><strong>Acréscimo em área comum para facilitar ou aumentar o uso:</strong> dois terços dos votos (art. 1.342).</li>
<li><strong>Mudança da destinação do edifício ou da unidade,</strong> como de escritório para moradia: dois terços dos votos, desde a Lei 14.405/2022 (art. 1.351).</li>
<li><strong>Novo pavimento com unidades:</strong> unanimidade (art. 1.343).</li>
</ul>
<p>O reparo necessário pode ser feito pelo síndico sem autorização prévia. Se a despesa for excessiva e não houver urgência, a assembleia precisa autorizar antes. Confira também a convenção. O guia de <a href="/conteudos/reforma-em-condominio-sindico/">reforma em condomínio</a> trata do papel do síndico.</p>
</section>
""" + fontes([
        (ANTAC, "ENTAC/ANTAC: artigo sobre retrofit e a definição da NBR 15575-1"),
        (NBR_6120, "ABNT NBR 6120:2019: ficha da norma e situação"),
        (TABELA_6120, "Transcrição da tabela de cargas variáveis da NBR 6120:2019"),
        (LBI, "Lei 13.146/2015, arts. 56 e 57: acessibilidade"),
        (CODIGO_CIVIL, "Código Civil, arts. 1.341 a 1.343 e 1.351: obras e mudança de destinação em condomínio"),
        (SP_INCENDIO, "São Paulo, Decreto estadual 69.118/2024, art. 4º: segurança contra incêndio"),
        (DL_25, "Decreto-Lei 25/1937, art. 17: bens tombados"),
        (SP_REQUALIFICA, "São Paulo, Lei municipal 17.577/2021 consolidada: Requalifica Centro"),
        (SP_DECRETO, "São Paulo, Decreto municipal 65.233/2026"),
        (LC_214, "Lei Complementar 214/2025, arts. 158 a 163: reabilitação urbana"),
        (MCMV, "Lei 14.620/2023: Minha Casa, Minha Vida"),
        (FORBES, "Forbes Brasil, agosto de 2026: custo informado por incorporadora"),
    ], nota="Os pesos de contrapiso e paredes são dados do exemplo demonstrativo; no projeto, use a norma e o material especificado."),
    "decision": decisao(
        "Saiba o que o prédio permite antes de comprar ou projetar",
        "Informe o município, a área, o número de andares, o uso atual e o pretendido. A CONFENGE organiza inspeção, levantamento, verificação estrutural e projetos em uma proposta ligada à sua decisão.",
        CONTATO,
        "Solicitar diagnóstico para retrofit",
        SLUG,
        "Olá. Quero avaliar um prédio para retrofit. Posso enviar município, área, número de andares, uso atual e uso pretendido.",
    ),
    "aside": [
        ("/conteudos/inspecao-predial-nbr-16747/", "Inspeção predial e NBR 16747"),
        ("/conteudos/projeto-as-built/", "Projeto as built: o que é e quando fazer"),
        ("/laudo-estrutural/", "Laudo estrutural"),
    ],
}


def desenho() -> str:
    b = r(0, 570, 1200, 60, SOIL, "none", 0) + t(600, 72, "Carga de uso sobre a laje, em kN/m²", 50)
    usos = (("Apartamento", 1.5, "1,5", "#d8ebfa"), ("Escritório", 2.5, "2,5", LIME), ("Academia", 5.0, "5,0", "#f3c9b3"), ("Estantes de livros", 6.0, "6,0", RED))
    for i, (nome, v, rotulo, cor) in enumerate(usos):
        y = 118 + i * 112
        b += t(400, y + 60, nome, 44, INK, "end") + r(430, y + 8, v * 100, 76, cor, INK, 5)
        b += t(430 + v * 100 + 22, y + 63, rotulo, 52, INK, "start")
    b += l(680, 232, 680, 552, INK, 5, 'stroke-dasharray="16 12"')
    return b + l(430, 108, 430, 570, INK, 8)
