"""Guia de 28/12/2026: steel frame (preço por m², comparação com alvenaria e projeto)."""

from __future__ import annotations

from guide_technical_figures import BLUE, CONC, DARK, INK, LIME, RED, SOIL, c, l, p, r, t
from search_gap_ubersuggest_pecas import COMUM, decisao, figura, fontes, meio, tabela, tools_box

DESTINO = "/projeto-estrutural-residencial/#contato-projetos"
SLUG = "steel-frame"

GUIDE = {
    **COMUM,
    "slug": SLUG,
    "bridge": "projeto-estrutural-residencial",
    "journey": "obra",
    "theme": "Estruturas",
    "stage": "antes",
    "reason": "Steel frame tem 40,5 mil buscas mensais no Ubersuggest Brasil e casa steel frame, 9,9 mil. Abre a conta do m² com o CUB de novembro de 2026, mostra por que os estudos divergem e leva ao projeto estrutural residencial.",
    "title": "Steel frame: preço por m² e alvenaria comparados",
    "h1": "Steel frame: o que é, quanto custa por m² e quando sai mais barato que a alvenaria",
    "description": "Casa em steel frame: conta do m² com CUB de novembro de 2026, comparação com alvenaria em custo, peso e prazo, e o que o projeto traz antes do contrato.",
    "image": "/assets/guias/steel-frame.jpg",
    "image_alt": "Parede de steel frame aberta em camadas, com montantes de aço, placas e ancoragem na fundação",
    "search": "steel frame o que é casa steel frame preço m2 valor m2 projeto steel frame é mais barato que alvenaria light steel frame vantagens desvantagens nbr 16970 fundação radier peso prazo quantos andares durabilidade",
    "toc": [("o-que-e", "O que é steel frame"), ("preco", "Preço por m²"), ("alvenaria", "Steel frame ou alvenaria"), ("peso", "Peso e fundação"), ("projeto", "O que o projeto traz"), ("contrato", "Antes de assinar"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
    "tools": tools_box("Para montar o custo por serviço e comparar propostas com o mesmo escopo, use o", [("/ferramentas/orcamento-de-obras/", "orçamento de obras")]),
    "body": f"""
<section id="o-que-e">
<h2>O que é steel frame</h2>
<p><strong>Steel frame, ou light steel frame (LSF), é o sistema em que perfis leves de aço galvanizado formam as paredes, os pisos e o telhado, e placas fecham os dois lados.</strong> A parede sustenta a casa: não há pilar de concreto escondido nela. Para uma casa de padrão normal no Paraná, a conta aberta abaixo estima o custo da obra entre R$ 3.230 e R$ 4.480 por m² em novembro de 2026, sem fundação, projetos nem a remuneração do construtor. A proposta de uma construtora soma a remuneração dela e, conforme o escopo, fundação e projetos: confira o que entra antes de comparar. O custo pode ser menor ou maior que o da alvenaria.</p>
{figura(SLUG, "Parede de steel frame em camadas: montantes de aço, placa OSB e placa cimentícia, com ancoragem na fundação", "Parede externa típica. Os montantes levam a carga; a placa OSB ajuda a resistir ao vento; a ancoragem prende tudo à fundação.")}
<p>A referência técnica é a <strong>ABNT NBR 16970</strong>, de maio de 2022, em três partes: desempenho, projeto estrutural e interfaces entre sistemas. Ela cobre edificações residenciais e não residenciais de <strong>até dois pavimentos</strong>. Acima disso, o responsável técnico precisa justificar a solução com outro procedimento aceito e com estudos próprios.</p>
<p>Uma ficha técnica avaliada pelo IPT em 2024 mostra as peças de uma parede real: montantes de 90 mm com aço de 0,8 mm, no máximo a cada 60 cm; placas de madeira OSB nas duas faces; placa cimentícia por fora; gesso por dentro; manta e isolante no miolo. Já o galpão de perfis pesados é outro sistema, com pórticos e vãos grandes.</p>
<p>A montagem segue uma ordem: fundação nivelada, painéis, cobertura, manta e placas externas, instalações, isolante e, por último, o gesso. Quem inverte essa ordem fecha a parede antes de testar o cano.</p>
</section>
<section id="preco">
<h2>Casa em steel frame: preço por m² com a conta aberta</h2>
<p>Não existe CUB próprio de steel frame. Dá para partir do CUB de casa convencional e aplicar a diferença medida em orçamentos completos das duas soluções. Este exemplo usa uma casa térrea de 100 m² no Paraná, com o CUB R-1 de padrão normal de <strong>novembro de 2026: R$ 3.380,49 por m²</strong>, sem desoneração.</p>
{tabela("Exemplo: casa de 100 m², CUB-PR de novembro de 2026", ["Cenário", "Ajuste", "Por m²", "100 m²"], [
    ("Convencional", "Base do CUB", "R$ 3.380", "R$ 338 mil"),
    ("Steel frame, diferença do estudo de 2017", "−4,5%", "R$ 3.230", "R$ 323 mil"),
    ("Steel frame, diferença do estudo de 2021", "+32,5%", "<strong>R$ 4.480</strong>", "<strong>R$ 448 mil</strong>"),
])}
<p>Os ajustes vêm de dois trabalhos de graduação que orçaram a mesma casa nos dois sistemas: um da Unesp, de 2017, com casa popular de cerca de 41 m², e outro da Unipar, de 2021, com 136 m². Use a faixa como ordem de grandeza, e não para fechar contrato: outros estudos reunidos pela própria Unesp vão de 14,7% mais barato a 40,4% mais caro. O orçamento do seu projeto substitui essa estimativa.</p>
<p>O CUB <strong>não inclui</strong> fundação, projetos, taxas, muros, ar-condicionado nem a remuneração do construtor. Some esses itens antes de comparar com uma proposta. Troque o valor pelo do seu estado: o guia do <a href="/conteudos/cub-custo-unitario-basico/">CUB</a> mostra como consultar. Como segunda referência, o Monitor do Mercado publicou em julho de 2026 faixas comerciais de R$ 2.300 a R$ 4.500 por m² para casa pronta em steel frame.</p>
<h3>Por que um anúncio custa a metade do outro</h3>
<p>Muitos valores baixos são do <strong>kit</strong>: perfis cortados e, às vezes, placas externas. Ficam de fora a fundação, o telhado, as janelas, as instalações, o gesso e a pintura. Antes de comparar o preço por m², escreva ao lado dele em que etapa a entrega termina.</p>
</section>
<section id="alvenaria">
<h2>Steel frame é mais barato que alvenaria?</h2>
<p><strong>Às vezes, e o motivo costuma estar em um item que o preço por m² esconde.</strong> Uma dissertação da Universidade Federal de Uberlândia, publicada em 2026, orçou uma casa popular em Araxá (MG), com 42 m² de laje, em cinco sistemas. A conta cobre fundação, estrutura, vedação e revestimento básico; telhado, instalações, esquadrias e pintura não entram.</p>
{tabela("A mesma casa, com e sem o custo da laje (UFU, 2026)", ["Sistema", "Total orçado", "Laje", "Sem a laje"], [
    ("Convencional em concreto", "R$ 81.566", "R$ 28.605", "R$ 52.961"),
    ("Steel frame", "R$ 76.805", "R$ 6.051", "R$ 70.754"),
    ("Alvenaria estrutural", "<strong>R$ 58.376</strong>", "R$ 28.572", "R$ 29.804"),
])}
<p>No total, o steel frame saiu <strong>5,8% mais barato</strong> que o convencional. Retire a laje das duas contas e ele fica <strong>33,6% mais caro</strong>. A subtração é nossa, feita com os dados do estudo, e muda a decisão: quem compara com uma casa de telhado e forro, sem laje de concreto, tende a ver o aço perder no custo direto. Quem faria laje tem uma disputa equilibrada.</p>
<p>O tipo de laje também pesa. No estudo, a laje maciça convencional, com fôrma de madeira usada uma só vez, sai por R$ 678 por m²; a laje mista do steel frame, por R$ 143. Orce a laje que você realmente faria, porque uma solução com menos fôrma pode inverter o resultado.</p>
<p>A alvenaria estrutural venceu as duas opções em preço. Ela cobra em troca paredes que não mudam de lugar, como explica o guia de <a href="/conteudos/alvenaria-estrutural/">alvenaria estrutural</a>.</p>
<h3>Vantagens e desvantagens do steel frame</h3>
{tabela("O que pesa na escolha", ["Ponto", "Steel frame", "Alvenaria convencional"], [
    ("Prazo", "50 dias no estudo da UFU", "90 dias na mesma casa"),
    ("Peso da parede externa", "Cerca de 41 kg/m²", "Cerca de 180 kg/m²"),
    ("Mudança durante a obra", "Volta ao projeto e à fábrica", "Mais simples na vedação, com limites"),
    ("Mão de obra", "Montador treinado, oferta desigual", "Disponível em quase toda cidade"),
    ("Desembolso", "Concentrado no começo, na compra dos painéis", "Espalhado pelas etapas"),
    ("Água", "Depende de manta, juntas e base bem feitas", "Tolera mais falhas, mas também infiltra"),
    ("Armário e TV pesada", "Pede reforço previsto na parede", "Bucha adequada ao bloco"),
])}
<p>O prazo menor vale dinheiro quando você paga aluguel ou juros durante a obra. Trinta dias a menos, com aluguel de R$ 3.000, são R$ 3.000 a favor do aço. Some essa linha à comparação.</p>
{meio("Já tem a planta e quer saber se ela funciona em steel frame?", DESTINO, "Peça uma proposta de projeto estrutural", SLUG)}
</section>
<section id="peso">
<h2>A casa mais leve economiza na fundação?</h2>
<p>Economiza se alguém recalcular a fundação. Pelas espessuras e densidades da ficha do IPT, com gesso de 9 kg/m² adotado por nós, a parede externa pesa perto de <strong>41 kg/m²</strong>. Uma parede de bloco cerâmico de 14 cm, com 2 cm de revestimento por face, pesa cerca de 1,8 kN/m², ou 184 kg/m².</p>
<p>Em um exemplo com 160 m² de paredes, são <strong>6,6 toneladas contra 29,4</strong>. Quase 23 toneladas deixam de descer para o solo.</p>
<p>O estudo da UFU repetiu a mesma fundação, de R$ 10.901, nos cinco sistemas, e a leveza não rendeu nada. O da Unesp redimensionou as vigas de baldrame, e a etapa caiu 41%. O solo também manda: aterro mal compactado recalca com casa leve ou pesada. Veja <a href="/conteudos/fundacao-de-casa-qual-escolher/">como a fundação é escolhida</a> antes de aceitar um radier padrão.</p>
<p>Casa leve traz outra exigência. O vento tenta arrastar e levantar a estrutura, e há pouco peso para segurá-la. Por isso a ancoragem tem cálculo, posição e quantidade.</p>
</section>
<section id="projeto">
<h2>O que o projeto de steel frame precisa trazer</h2>
<p>O projeto estrutural sai da arquitetura definida e termina em informação que a fábrica corta e o montador confere. Ele precisa responder a estas perguntas:</p>
<ul>
<li><strong>Cargas:</strong> qual vento, qual telhado, onde ficam a caixa-d’água e as placas solares.</li>
<li><strong>Painéis:</strong> perfil, espessura do aço, revestimento de zinco e distância entre montantes, parede por parede.</li>
<li><strong>Aberturas:</strong> verga e montantes de reforço em cada porta e janela.</li>
<li><strong>Vento:</strong> quais paredes travam a casa, com fita de aço ou placa estrutural, e a fixação de cada uma.</li>
<li><strong>Ancoragens:</strong> tipo, posição e carga de cada ponto preso à fundação.</li>
<li><strong>Fundação:</strong> dimensões e nível, a partir da sondagem e das cargas desta casa.</li>
<li><strong>Interfaces:</strong> furos para tubos e fios, reforço para armários, encontro da base com a calçada.</li>
</ul>
<p>Uma janela 60 cm mais larga pode cortar um montante que estava levando o telhado. Decida isso no papel, antes de o painel entrar na linha de corte.</p>
</section>
<section id="contrato">
<h2>O que conferir antes de assinar com a montadora</h2>
<ol>
<li><strong>Etapa final da entrega.</strong> Peça a lista do que está e do que não está no preço, do terreno à pintura.</li>
<li><strong>Projeto com nome e ART.</strong> Saiba quem responde pelo cálculo da estrutura, da fundação e pela montagem.</li>
<li><strong>Pranchas e memorial na sua mão.</strong> O arquivo só da fábrica impede uma segunda conferência e complica a reforma futura.</li>
<li><strong>Especificação do aço e das placas.</strong> A ficha do IPT usa zinco Z275 em área urbana ou rural e Z350 em ambiente marinho. Casa na praia com a especificação do interior é um erro caro.</li>
<li><strong>Pagamento ligado a entregas.</strong> Parcela de fabricação só depois do projeto aprovado; parcela de montagem, depois da conferência no local.</li>
<li><strong>Fotos antes de fechar as paredes.</strong> Registre ancoragens, fitas, reforços e tubos com a parede ainda aberta.</li>
</ol>
<p>Com dois orçamentos nesse formato, a diferença de preço ganha explicação. O guia de <a href="/conteudos/quanto-custa-construir-casa/">quanto custa construir uma casa</a> ajuda a somar o que ficou fora dos dois.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre steel frame</h2>
<h3>Quanto tempo dura uma casa em steel frame?</h3>
<p>A avaliação do IPT indica potencial para atender à vida útil de projeto de <strong>50 anos</strong> da NBR 15575, com materiais, execução e manutenção corretos. O ponto fraco é a água parada na base da parede e nas janelas.</p>
<h3>A casa fica quente ou barulhenta?</h3>
<p>Depende do isolante, da vedação das juntas e do telhado. Parede oca, sem lã no miolo, decepciona nos dois quesitos. Peça que a espessura e a densidade do isolante constem do projeto, porque é um item fácil de cortar no orçamento.</p>
<h3>Quantos andares pode ter?</h3>
<p>A NBR 16970 cobre até dois pavimentos. Sobrado, portanto, está dentro do alcance da norma.</p>
<h3>Dá para tirar uma parede depois?</h3>
<p>Só com verificação de um projetista. As paredes estruturais não podem ser alteradas ou demolidas, nem em parte, sem essa análise.</p>
<h3>Banco financia casa em steel frame?</h3>
<p>A aprovação depende da análise de cada banco. Antes de comprar o kit, pergunte por escrito quais documentos do sistema ele aceita e leve o projeto com ART, a referência à NBR 16970 e o orçamento por etapa.</p>
</section>
""" + fontes([
        ("https://www.normas.com.br/visualizar/artigo-tecnico/4349/os-sistemas-construtivos-estruturados-em-perfis-leves-de-aco-formados-a-frio", "Target Normas, alcance da ABNT NBR 16970-1:2022"),
        ("https://www.normas.com.br/visualizar/artigo-tecnico/4359/os-projetos-estruturais-dos-sistemas-construtivos-em-perfis-leves-de-aco", "Target Normas, projeto estrutural na ABNT NBR 16970-2:2022"),
        ("https://pbqp-h.mdr.gov.br/wp-content/uploads/2024/08/FAD_070_SteelFrame-final_rev2-limpa.pdf", "IPT e PBQP-H, Ficha de Avaliação de Desempenho nº 070, agosto de 2024"),
        ("https://sindusconpr.com.br/wp-content/uploads/2026/12/2026-11-Tabela-CUB-m2.pdf", "Sinduscon-PR, CUB/m² de novembro de 2026"),
        ("https://repositorio.ufu.br/bitstream/123456789/50428/3/Avalia%c3%a7%c3%a3oComparativaSistemas.pdf", "UFU, Silva Júnior, comparação de cinco sistemas em habitação social, 2026"),
        ("https://www.unipar.br/documentos/259/ANALISE_COMPARATIVA_ORCAMENTARIA_DOS_SISTEMAS_CONSTRUTIVOS_CONVENCIONAL.pdf", "Unipar, comparação orçamentária em casa de 136,35 m², 2021"),
        ("https://repositorio.unesp.br/server/api/core/bitstreams/b7296c51-a91b-4bee-a620-df814b2827ea/content", "Unesp, Mossinato, comparativo orçamentário e ambiental, 2017"),
        ("https://monitordomercado.com.br/noticias/408405-quanto-custa-construir-uma-casa-de-60-m2-com-steel-frame-em-vez-de-tijolos-e-concreto/", "Monitor do Mercado, faixas comerciais de julho de 2026"),
        ("https://professor.pucgoias.edu.br/SiteDocente/admin/arquivosUpload/14280/material/NBR%206120%5B2017%5D%20-%20REVIS%C3%83O.pdf", "Projeto de revisão da ABNT NBR 6120, peso de paredes (texto de 2017)"),
    ], nota="As contas são exemplos demonstrativos. Os percentuais dos estudos valem para as casas, as datas e as cidades orçadas por eles."),
    "decision": decisao(
        "Defina a estrutura antes de comprar os painéis",
        "Envie a planta, a cidade, a área e a proposta da montadora, se já tiver. A CONFENGE desenvolve o projeto estrutural da casa em steel frame, com perfis, travamento contra o vento, ancoragens e fundação, ou faz uma segunda leitura das pranchas que você recebeu. O preço e o prazo saem na proposta, conforme a arquitetura e o fornecedor do sistema.",
        DESTINO, "Solicitar proposta de projeto em steel frame", SLUG,
        "Olá, CONFENGE. Li o guia de steel frame e quero uma proposta de projeto estrutural. Cidade: ___. Área: ___. Pavimentos: ___. Já tenho arquitetura ou proposta de montadora: ___."),
    "aside": [("/conteudos/quanto-custa-construir-casa/", "Quanto custa construir uma casa"), ("/conteudos/cub-custo-unitario-basico/", "CUB: o que inclui e como usar"), ("/conteudos/fundacao-de-casa-qual-escolher/", "Fundação de casa: qual escolher")],
}


def desenho() -> str:
    b = r(0, 540, 1200, 90, SOIL, "none", 0) + r(40, 490, 1120, 50, CONC, sw=5)
    b += r(60, 110, 860, 22, DARK, sw=4) + r(60, 468, 860, 22, DARK, sw=4)
    for i in range(8):
        b += r(70 + i * 118, 132, 24, 336, "#dfe5ea", sw=4)
    b += r(420, 132, 260, 336, "#e8c98f", sw=5) + "".join(l(440 + k * 60, 170 + (k % 2) * 90, 480 + k * 60, 185 + (k % 2) * 90, "#b98d45", 5) for k in range(4))
    b += r(680, 132, 240, 336, "#fff", sw=5) + l(800, 132, 800, 468, DARK, 3)
    for x in (82, 318):
        b += p(f"M{x-20} 400V484H{x+62}", stroke=RED, w=10) + c(x + 34, 484, 9, RED) + l(x + 34, 484, x + 34, 530, RED, 8)
    b += t(230, 80, "Montantes de aço", 44) + t(550, 80, "Placa OSB", 44) + t(820, 80, "Cimentícia", 44)
    b += t(945, 270, "Parede", 48, anchor="start") + t(945, 325, "que", 48, anchor="start") + t(945, 380, "sustenta", 48, anchor="start")
    b += r(945, 400, 200, 12, LIME, "none", 0)
    b += t(60, 602, "Ancoragem", 46, RED, "start") + t(1140, 602, "Fundação calculada", 46, BLUE, "end")
    return b
