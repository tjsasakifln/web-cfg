"""Guias de 10/12/2026 para os temas de maior volume no Ubersuggest Brasil.

Lei 14.133, NR-35, NR-18, NR-1 e NR-15. Quem
ranqueia hoje publica o texto da norma e definições; cada guia entrega a conta
resolvida. Ver docs/seo/2026-12-10-top5-demanda.md.
"""

from __future__ import annotations

from urllib.parse import quote

from search_gap_common import WHATSAPP, cta

MTE = "https://www.gov.br/trabalho-e-emprego/pt-br"
NRS = (
    f"{MTE}/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/"
    "comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes"
)
SST_OBRA = "/pgr-documentacao-sst-obras/#contato-obra"
PGR = "/elaboracao-pgr/#contato-pgr"
REVISAO_PGR = "/revisao-atualizacao-pgr/"
ADITIVOS = "/aditivos-obras-publicas/#captura-pilar"
PERICIA = "/assistencia-tecnica-pericia-trabalhista/#contato-assistencia-tecnica-pericia-trabalhista"
COMUM = {"published": "2026-12-10", "published_label": "10 de dezembro de 2026", "journey": "sst",
         "theme": "Segurança do trabalho", "tools": "", "tool_backlinks": []}


def figura(nome: str, alt: str, legenda: str) -> str:
    return (
        f'<figure><img src="/assets/guias/{nome}.jpg" alt="{alt}" width="1200" height="630" loading="lazy" decoding="async"/>'
        f"<figcaption>{legenda}</figcaption></figure>"
    )


def zap(texto: str, rotulo: str, cta_id: str) -> str:
    link = cta(f"{WHATSAPP}?text={quote(texto, safe='')}", rotulo, cta_id)
    return link.replace("<a ", '<a class="button button-secondary" ', 1)


def fontes(itens: list[tuple[str, str]]) -> str:
    lis = "".join(f'<li><a href="{href}">{rotulo}</a></li>' for href, rotulo in itens)
    return (f'<section id="fontes">\n<h2>Fontes consultadas</h2>\n<ul>{lis}</ul>\n'
            "<p>Consulta em 10 de dezembro de 2026. As contas são exemplos demonstrativos.</p>\n</section>\n")


def decisao(titulo: str, texto: str, href: str, rotulo: str, slug: str, mensagem: str) -> str:
    return f"""
<h2>{titulo}</h2>
<p>{texto}</p>
<p>{cta(href, rotulo, f"guia-{slug}-proposta", primary=True)}</p>
<p>{zap(mensagem, "Enviar o caso pelo WhatsApp", f"guia-{slug}-whatsapp")}</p>
"""


GUIDES = [
    {
        **COMUM,
        "slug": "lei-14133-prazos-limites-obras",
        "bridge": "aditivos-obras-publicas",
        "journey": "contrato",
        "theme": "Aditivos e alterações",
        "stage": "durante",
        "reason": "Lei 14.133 tem 135 mil buscas mensais no Ubersuggest Brasil, e os primeiros resultados trazem o texto integral ou resumos gerais. Entrega os prazos e percentuais que afetam a construtora e a conta do desconto no aditivo e leva ao serviço de aditivos.",
        "title": "Lei 14.133 em obras: prazos e limites",
        "h1": "Lei 14.133 para construtoras: prazos, limites e a conta do desconto no aditivo",
        "description": "Lei 14.133 em obras: tabela de prazos e limites para a construtora, com aditivo de 25%, atraso de pagamento, reajuste e a conta do desconto.",
        "image": "/assets/guias/lei-14133-prazos-limites-obras.jpg",
        "image_alt": "Torres de blocos comparando o orçamento de referência e o contrato antes e depois do aditivo",
        "search": "lei 14133 lei 14.133 nova lei de licitações obras prazos limites aditivo 25 por cento 50 reforma desconto art 128 art 125 atraso de pagamento suspensão reajuste reequilíbrio construtora",
        "toc": [("prazos", "Prazos e limites"), ("desconto", "A conta do desconto"), ("ordem", "Antes de executar"), ("protecoes", "Pagamento e preço"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="prazos">
<h2>Lei 14.133: os prazos e limites que pesam na obra</h2>
<p><strong>A Lei 14.133/2021 limita os acréscimos e as supressões unilaterais a 25% do valor inicial atualizado do contrato, e os acréscimos em reforma a 50%.</strong> Mas o percentual não é o único limite: o desconto que a construtora ofereceu na licitação também precisa ser mantido. Um aditivo de 11,76%, longe dos 25%, pode ser reduzido em meio milhão de reais por essa segunda regra.</p>
<div class="table-scroll"><table>
<caption>O que a construtora precisa ter à mão</caption>
<thead><tr><th scope="col">Situação</th><th scope="col">O que a lei prevê</th><th scope="col">Artigo</th></tr></thead>
<tbody>
<tr><th scope="row">Acréscimo ou supressão</th><td>Até 25%; em reforma de edifício ou equipamento, até 50% para acréscimos</td><td>125</td></tr>
<tr><th scope="row">Item novo no aditivo</th><td>Relação entre proposta e orçamento-base aplicada aos preços de referência ou de mercado na data do aditamento</td><td>127</td></tr>
<tr><th scope="row">Desconto da licitação</th><td>A diferença percentual para a referência não pode diminuir a favor da contratada por aditivo que modifique a planilha</td><td>128</td></tr>
<tr><th scope="row">Supressão com material já comprado</th><td>Pagamento dos custos de aquisição comprovados e reajustados</td><td>129</td></tr>
<tr><th scope="row">Pedido de reequilíbrio</th><td>Durante a vigência e antes de eventual prorrogação do art. 107</td><td>131</td></tr>
<tr><th scope="row">Início do serviço aditado</th><td>Depois do termo; em antecipação justificada, formalização em até 1 mês</td><td>132</td></tr>
<tr><th scope="row">Atraso de pagamento</th><td>Superior a 2 meses da nota fiscal: direito de suspender ou pedir a extinção</td><td>137</td></tr>
<tr><th scope="row">Suspensão pela Administração</th><td>Por mais de 3 meses: direito à extinção ou à suspensão das obrigações</td><td>137</td></tr>
<tr><th scope="row">Medição contestada</th><td>A parcela incontroversa deve ser paga no prazo</td><td>143</td></tr>
<tr><th scope="row">Proposta abaixo de 75%</th><td>Inexequível em obras e serviços de engenharia; abaixo de 85%, garantia adicional</td><td>59</td></tr>
</tbody></table></div>
{figura("lei-14133-prazos-limites-obras", "Torres de blocos comparando o orçamento de referência e o contrato, antes e depois do aditivo, com o excedente em laranja", "O trecho em laranja é o valor que ultrapassa o desconto oferecido na licitação.")}
</section>
<section id="desconto">
<h2>Como calcular o desconto da Lei 14.133 no aditivo</h2>
<p>Neste exemplo, o orçamento da obra é de R$ 12.500.000 e a proposta, de R$ 10.000.000, com 20% de desconto. O aditivo acrescenta serviços com desconto de 2% e retira serviços com desconto de 40%.</p>
<div class="table-scroll"><table>
<caption>Conta do desconto antes e depois do aditivo, em reais</caption>
<thead><tr><th scope="col">Etapa</th><th scope="col">Contrato</th><th scope="col">Referência</th><th scope="col">Desconto</th></tr></thead>
<tbody>
<tr><th scope="row">Situação inicial</th><td>10.000.000</td><td>12.500.000</td><td>20,00%</td></tr>
<tr><th scope="row">Acréscimo</th><td>+ 1.176.000</td><td>+ 1.200.000</td><td>2,00%</td></tr>
<tr><th scope="row">Supressão</th><td>− 900.000</td><td>− 1.500.000</td><td>40,00%</td></tr>
<tr><th scope="row">Resultado</th><td>10.276.000</td><td>12.200.000</td><td>15,77%</td></tr>
</tbody></table></div>
<p>Para manter 20%, o contrato ajustado pode valer no máximo 12.200.000 × 0,80 = <strong>R$ 9.760.000</strong>. O excedente é de <strong>R$ 516.000</strong>. O acréscimo é de 11,76% e a supressão de 9,00%: os dois cabem nos 25%, e o aditivo ainda assim precisa ser corrigido.</p>
<p>Faça essa conta com a sua planilha antes de assinar. A <a href="/ferramentas/limite-acrescimos-supressoes/">calculadora de acréscimos e supressões</a> confere os percentuais; o <a href="/conteudos/limite-aditivo-25-50-obra-publica/">guia dos limites de 25% e 50%</a> explica a base de cálculo.</p>
</section>
<section id="ordem">
<h2>Cinco passos antes de executar o serviço novo</h2>
<ol>
<li><strong>Registre a ordem por escrito,</strong> com data, autor, motivo e projeto afetado.</li>
<li><strong>Separe o fato gerador:</strong> quantidade maior, mudança de projeto ou falha do projeto original.</li>
<li><strong>Calcule as duas travas:</strong> percentual do art. 125 e desconto do art. 128.</li>
<li><strong>Forme o preço do item novo</strong> com o art. 127 e guarde a data da referência.</li>
<li><strong>Protocole antes de mobilizar.</strong> Se a ordem foi verbal, veja o que fazer quando o <a href="/conteudos/fiscal-mandou-executar-sem-aditivo/">fiscal mandou executar sem aditivo</a>.</li>
</ol>
<p>Há um serviço nessa situação agora?</p>
<p>{cta(ADITIVOS, "Descreva o aditivo para a CONFENGE", "guia-lei-14133-prazos-limites-obras-meio", primary=True)}</p>
</section>
<section id="protecoes">
<h2>Pagamento, reajuste e reequilíbrio na Lei 14.133</h2>
<ul>
<li><strong>Reajuste:</strong> o contrato deve ter índice, com data-base vinculada à do orçamento estimado (art. 92, § 3º). Veja a <a href="/conteudos/data-base-orcamento-reajuste-obra-publica/">data-base no reajuste de obra pública</a>.</li>
<li><strong>Reequilíbrio:</strong> depende de fato imprevisível ou previsível de consequências incalculáveis, respeitada a matriz de riscos (art. 124, II, d).</li>
<li><strong>Atraso:</strong> o prazo de 2 meses conta da emissão da nota fiscal. A suspensão exige notificação e prova. Leia <a href="/conteudos/atraso-pagamento-contrato-publico-suspender/">quando é possível suspender a obra</a>.</li>
</ul>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a Lei 14.133</h2>
<h3>Aditivo por acordo pode passar de 25%?</h3>
<p>Em regra, não. Em consulta respondida em 2026, no Acórdão 1.753/2026-Plenário, o TCU afirmou que alterações consensuais também seguem os limites do art. 125, com exceção justificada quando o excedente for indispensável para concluir o objeto original.</p>
<h3>Acréscimo e supressão se compensam?</h3>
<p>Calcule cada conjunto separadamente sobre o valor inicial atualizado. É a leitura consolidada na AGU e a que evita surpresa na análise do órgão.</p>
<h3>A lei vale para municípios?</h3>
<p>Sim. As normas gerais alcançam União, estados, Distrito Federal e municípios (art. 1º).</p>
</section>
""" + fontes([
            ("https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm", "Lei nº 14.133/2021, arts. 1º, 59, 92, 124 a 137 e 143"),
            ("https://portal.tcu.gov.br/imprensa/noticias/secao-das-sessoes-2026-07-15", "TCU, Seção das Sessões, Acórdão 1.753/2026-Plenário"),
        ]),
        "decision": decisao(
            "Leve o aditivo ao órgão com a conta pronta",
            "Informe o valor do contrato, o desconto da licitação, a mudança pedida e a fase da obra. A CONFENGE reúne o fato gerador, os quantitativos, a formação de preço e a memória do desconto em um dossiê técnico para instruir o pedido.",
            ADITIVOS, "Solicitar análise do aditivo", "lei-14133-prazos-limites-obras",
            "Olá, CONFENGE. Li o guia da Lei 14.133 e quero analisar um aditivo da minha obra."),
        "aside": [("/conteudos/limite-aditivo-25-50-obra-publica/", "Limite de aditivo de 25% e 50%"), ("/lei-14133-obras/", "Lei 14.133 aplicada a obras")],
        "tool_backlinks": [("ferramentas/limite-acrescimos-supressoes/index.html", "Passou no percentual? Confira também <a href=\"/conteudos/lei-14133-prazos-limites-obras/\">o desconto que a Lei 14.133 manda manter</a>.")],
    },
    {
        **COMUM,
        "slug": "nr-35-zona-livre-de-queda",
        "bridge": "pgr-documentacao-sst-obras",
        "stage": "antes",
        "reason": "NR-35 tem 74 mil buscas mensais no Ubersuggest Brasil; os primeiros resultados explicam a norma sem resolver a zona livre de queda. Entrega a conta da ZLQ e a lista da análise de risco e leva à documentação de SST da obra.",
        "title": "NR-35: trabalho em altura e cálculo da ZLQ",
        "h1": "NR-35: o que exige no trabalho em altura e como calcular a zona livre de queda",
        "description": "NR-35 na prática: quando se aplica acima de 2 m, cálculo da zona livre de queda (ZLQ), força de 6 kN, treinamento, análise de risco e resgate.",
        "image": "/assets/guias/nr-35-zona-livre-de-queda.jpg",
        "image_alt": "Trabalhador suspenso pelo cinturão após a retenção da queda, com a cota da zona livre de queda",
        "search": "nr 35 nr-35 trabalho em altura nr 35 atualizada zona livre de queda zlq cálculo talabarte absorvedor de energia fator de queda treinamento nr 35 análise de risco permissão de trabalho portaria 1680 ancoragem",
        "toc": [("quando", "Quando a NR-35 se aplica"), ("zlq", "Cálculo da ZLQ"), ("forca", "O limite de 6 kN"), ("documentos", "Documentos e treinamento"), ("erros", "Conferência em campo"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="quando">
<h2>Quando a NR-35 se aplica</h2>
<p><strong>A NR-35 vale para toda atividade com diferença de nível acima de 2,0 m em que haja risco de queda.</strong> O trabalho precisa de análise de risco, supervisão e trabalhador autorizado. A ordem das medidas também é da norma: primeiro evitar o trabalho em altura, depois eliminar o risco de queda e, só então, reduzir a consequência (item 35.5.2).</p>
<p>O cinturão entra na última etapa. E ele só protege se houver espaço livre para parar o corpo. Com talabarte e absorvedor, a conta deste guia pede <strong>5,75 m abaixo da ancoragem</strong>. Em um pavimento comum, esse espaço não existe.</p>
{figura("nr-35-zona-livre-de-queda", "Trabalhador suspenso pelo cinturão após a retenção da queda, com a cota da zona livre de queda ao lado", "A zona livre de queda é medida da ancoragem para baixo quando o sistema usa talabarte.")}
</section>
<section id="zlq">
<h2>Como calcular a zona livre de queda (ZLQ)</h2>
<p>A Portaria MTE nº 1.680/2025 reescreveu a definição: com talabarte, a ZLQ é o espaço mínimo <strong>abaixo do ponto de ancoragem</strong>; com trava-queda, <strong>abaixo dos pés do usuário</strong>. Medir do lugar errado muda o resultado em vários metros. Para talabarte, some quatro parcelas:</p>
<div class="table-scroll"><table>
<caption>Exemplo de ZLQ com talabarte integrado com absorvedor</caption>
<thead><tr><th scope="col">Parcela</th><th scope="col">De onde vem</th><th scope="col">Exemplo</th></tr></thead>
<tbody>
<tr><th scope="row">Comprimento do talabarte</th><td>Etiqueta do equipamento</td><td>1,50 m</td></tr>
<tr><th scope="row">Abertura do absorvedor</th><td>Manual do fabricante, para a massa total</td><td>1,75 m</td></tr>
<tr><th scope="row">Do engate do cinturão aos pés</th><td>Altura do trabalhador</td><td>1,50 m</td></tr>
<tr><th scope="row">Folga até o obstáculo</th><td>Margem de segurança adotada no projeto</td><td>1,00 m</td></tr>
<tr><th scope="row">ZLQ necessária</th><td>Soma</td><td>5,75 m</td></tr>
</tbody></table></div>
<p>Agora compare com o espaço real. Com a ancoragem 2,00 m acima do piso de trabalho e o pavimento inferior 2,80 m abaixo, há 4,80 m. <strong>Faltam 0,95 m: o trabalhador bate na laje antes de parar</strong>, mesmo com todo o equipamento certificado. A solução pode ser restringir a movimentação para que a queda não aconteça, instalar proteção coletiva, elevar a ancoragem ou trocar o elemento de ligação, com nova conta para cada alternativa.</p>
<p>Use sempre os valores do seu equipamento. Linha de vida horizontal acrescenta a flecha do cabo à soma, o que pode superar um metro.</p>
</section>
<section id="forca">
<h2>Por que a NR-35 limita a força a 6 kN</h2>
<p>O item 35.6.7 limita a 6 kN a força transmitida ao trabalhador. Uma pessoa com ferramentas somando 100 kg, em queda livre de 3 m, acumula 2,94 kJ. A força média depende da distância em que essa energia é dissipada:</p>
<ul>
<li><strong>Parada em 0,20 m</strong>, com um talabarte que quase não cede: 15,7 kN, mais de duas vezes e meia o limite.</li>
<li><strong>Parada em 0,59 m</strong>, com absorvedor: 6 kN.</li>
</ul>
<p>Por isso o talabarte de retenção de queda deve ter <strong>absorvedor de energia integrado</strong>, que não pode ser retirado sem danificar o conjunto (item 35.6.9.1.1). E por isso a abertura do absorvedor consome espaço na ZLQ: as duas contas são a mesma decisão.</p>
</section>
<section id="documentos">
<h2>Documentos e treinamento que a NR-35 exige</h2>
<div class="table-scroll"><table>
<caption>O que manter pronto antes do início do serviço</caption>
<thead><tr><th scope="col">Exigência</th><th scope="col">O que precisa mostrar</th><th scope="col">Item</th></tr></thead>
<tbody>
<tr><th scope="row">Análise de risco</th><td>Local e entorno, ancoragens, clima, queda de materiais, resgate, distância de queda livre, fator de queda e ZLQ</td><td>35.5.5 e 35.6.11</td></tr>
<tr><th scope="row">Permissão de trabalho</th><td>Autorização das atividades não rotineiras, limitada à duração da atividade e ao turno ou jornada</td><td>35.5.7 e 35.5.8</td></tr>
<tr><th scope="row">Treinamento inicial</th><td>Mínimo de 8 horas, presencial, antes de iniciar a atividade</td><td>35.4.2.1 e 35.4.5</td></tr>
<tr><th scope="row">Treinamento periódico</th><td>A cada dois anos</td><td>35.4.2.2</td></tr>
<tr><th scope="row">Aptidão</th><td>Registrada no atestado de saúde ocupacional</td><td>35.4.4.1</td></tr>
<tr><th scope="row">Inspeção do sistema</th><td>Inicial, antes de cada uso e periódica, no mínimo a cada 12 meses</td><td>35.6.6</td></tr>
<tr><th scope="row">Proteção coletiva</th><td>Projeto de profissional legalmente habilitado</td><td>35.6.3.1</td></tr>
<tr><th scope="row">Emergência</th><td>Procedimento, equipe, tempo estimado e recursos de resgate</td><td>35.7</td></tr>
</tbody></table></div>
<p>Na construção, some a NR-18: os projetos do sistema individual contra quedas, quando aplicáveis, fazem parte do <a href="/conteudos/pgr-construcao-civil-nr-18/">PGR da obra</a>. Falta documento para liberar a frente?</p>
<p>{cta(SST_OBRA, "Peça a documentação de trabalho em altura", "guia-nr-35-zona-livre-de-queda-meio", primary=True)}</p>
</section>
<section id="erros">
<h2>Cinco conferências antes de liberar a frente</h2>
<ol>
<li><strong>Meça da ancoragem ao obstáculo mais próximo</strong>, e não ao chão. Laje, andaime e vergalhão contam.</li>
<li><strong>Some a massa das ferramentas</strong> e compare com o limite do fabricante.</li>
<li><strong>Verifique a queda em pêndulo.</strong> Trabalhar ao lado da ancoragem, e não abaixo dela, cria impacto lateral.</li>
<li><strong>Não prolongue o talabarte</strong> com outro talabarte, nó ou laço: o item 35.6.11.1.1 proíbe, salvo especificação do fabricante.</li>
<li><strong>Cronometre o resgate.</strong> A norma pede tempo estimado e recursos para reduzir a suspensão inerte. Plano que só diz “acionar os bombeiros” não responde a isso.</li>
</ol>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-35</h2>
<h3>Trabalho a menos de 2 metros exige NR-35?</h3>
<p>A NR-35 começa acima de 2,0 m. Abaixo disso, o risco de queda continua no inventário da NR-1 e a <a href="/conteudos/nr-18-guarda-corpo/">proteção de periferia da NR-18</a> segue valendo na obra.</p>
<h3>Qual é a validade do treinamento?</h3>
<p>O treinamento periódico é feito a cada dois anos. Desde que a norma passou a exigir a modalidade presencial, curso inteiramente online não atende.</p>
<h3>Quem pode selecionar o sistema de proteção?</h3>
<p>Profissional qualificado ou legalmente habilitado em segurança do trabalho (item 35.6.2).</p>
</section>
""" + fontes([
            (f"{NRS}/norma-regulamentadora-no-35-nr-35", "Ministério do Trabalho e Emprego, NR-35 vigente"),
            ("https://www.normaslegais.com.br/legislacao/portaria-mte-1680-2025.htm", "Portaria MTE nº 1.680/2025, talabarte e zona livre de queda"),
        ]),
        "decision": decisao(
            "Libere a frente com a conta feita",
            "Informe a atividade, a altura, onde fica a ancoragem, o equipamento disponível e a data de início. A CONFENGE prepara análise de risco, procedimento, permissão de trabalho e a integração com o PGR, com um engenheiro civil e de segurança do trabalho conduzindo a entrega.",
            SST_OBRA, "Solicitar documentação de trabalho em altura", "nr-35-zona-livre-de-queda",
            "Olá, CONFENGE. Li o guia da NR-35 e preciso da documentação de trabalho em altura."),
        "aside": [("/conteudos/nr-18-guarda-corpo/", "NR-18: cálculo do guarda-corpo"), ("/conteudos/apr-analise-preliminar-de-risco/", "Análise preliminar de risco")],
    },
    {
        **COMUM,
        "slug": "nr-18-guarda-corpo",
        "bridge": "pgr-documentacao-sst-obras",
        "stage": "antes",
        "reason": "NR-18 tem 60,5 mil buscas mensais no Ubersuggest Brasil; os primeiros resultados resumem a norma. Entrega a verificação numérica do guarda-corpo e os projetos exigidos no PGR e leva à documentação de SST da obra.",
        "title": "NR-18 atualizada: PGR e guarda-corpo",
        "h1": "NR-18 atualizada em 2026: o que a obra precisa ter e como verificar o guarda-corpo",
        "description": "NR-18 em 2026: projetos que o PGR da obra deve conter, proteção de periferia da Portaria 836 e cálculo do guarda-corpo para 90 kgf/m.",
        "image": "/assets/guias/nr-18-guarda-corpo.jpg",
        "image_alt": "Edifício em construção com guarda-corpo em todo o perímetro e um trecho sem proteção",
        "search": "nr 18 nr-18 atualizada 2026 segurança na construção civil guarda-corpo altura 1,20 carga 90 kgf/m rodapé projeto proteção coletiva pgr obra portaria 836 proteção periferia queda de materiais",
        "toc": [("exige", "O que a NR-18 exige"), ("mudou", "O que mudou em 2026"), ("guarda-corpo", "Requisitos do guarda-corpo"), ("calculo", "Cálculo resolvido"), ("vistoria", "Conferência do canteiro"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="exige">
<h2>O que a NR-18 exige da obra</h2>
<p><strong>A NR-18 exige PGR em todo canteiro, atualizado conforme a etapa, e projetos de proteção feitos por profissional legalmente habilitado.</strong> Além do inventário de riscos e do plano de ação da NR-1, o item 18.4.3 pede:</p>
<ul>
<li>projeto da área de vivência e das frentes de trabalho;</li>
<li>projeto elétrico das instalações temporárias;</li>
<li><strong>projetos dos sistemas de proteção coletiva</strong>;</li>
<li>projetos dos sistemas individuais contra quedas, quando aplicável;</li>
<li>relação dos EPI com especificação técnica.</li>
</ul>
<p>A terceira linha é a que mais falta. Muita obra tem guarda-corpo instalado e não tem o projeto que demonstra que ele resiste. A conta abaixo mostra por que isso importa: <strong>um guarda-corpo de tubo com montantes a cada 1,5 m pode ser reprovado por resistência</strong>, mesmo parecendo firme na mão.</p>
{figura("nr-18-guarda-corpo", "Edifício em construção com guarda-corpo em todo o perímetro e um trecho sem proteção destacado em laranja", "Um trecho aberto em um único pavimento já descumpre a proteção de periferia.")}
</section>
<section id="mudou">
<h2>O que mudou na NR-18 em 2026</h2>
<p>A Portaria MTE nº 836/2026 incluiu o item 18.9.1.1, em vigor desde <strong>29 de junho de 2026</strong>: todo o perímetro da construção de edifícios precisa de sistema contra queda de materiais, compatível com a carga, projetado por profissional habilitado e retirado só quando o serviço acima terminar ou o risco deixar de existir.</p>
<p>PGR de obra anterior a essa data merece conferência. Mudança de requisito legal é um dos gatilhos de <a href="{REVISAO_PGR}">revisão do PGR</a> previstos na NR-1.</p>
</section>
<section id="guarda-corpo">
<h2>Altura e resistência do guarda-corpo pela NR-18</h2>
<div class="table-scroll"><table>
<caption>Requisitos do item 18.9.4.2 para guarda-corpo e rodapé</caption>
<thead><tr><th scope="col">Peça</th><th scope="col">Altura</th><th scope="col">Carga horizontal</th></tr></thead>
<tbody>
<tr><th scope="row">Travessão superior</th><td>1,20 m</td><td>90 kgf/m, com deflexão máxima de 76 mm</td></tr>
<tr><th scope="row">Travessão intermediário</th><td>0,70 m</td><td>66 kgf/m</td></tr>
<tr><th scope="row">Rodapé</th><td>Mínimo de 0,15 m, rente à superfície</td><td>22 kgf/m</td></tr>
<tr><th scope="row">Vãos entre travessas</th><td>Toda a abertura</td><td>Fechados com tela ou dispositivo seguro</td></tr>
</tbody></table></div>
<p>A proteção de periferia é obrigatória desde o início dos serviços para concretar a primeira laje (item 18.9.4).</p>
</section>
<section id="calculo">
<h2>Cálculo do guarda-corpo: exemplo com tubo de andaime</h2>
<p>Montante de tubo de aço de 48,3 mm de diâmetro e 3,2 mm de parede, engastado na laje. Módulo resistente de 4,80 cm³ e tensão de escoamento de 250 MPa. A carga de 90 kgf/m equivale a 0,883 kN/m a 1,20 m de altura, e cada montante recebe a carga do seu espaçamento.</p>
<div class="table-scroll"><table>
<caption>Tensão na base do montante conforme o espaçamento</caption>
<thead><tr><th scope="col">Espaçamento</th><th scope="col">Momento na base</th><th scope="col">Tensão</th><th scope="col">Situação</th></tr></thead>
<tbody>
<tr><th scope="row">1,50 m</th><td>1,59 kN·m</td><td>331 MPa</td><td>Ultrapassa o escoamento</td></tr>
<tr><th scope="row">1,20 m</th><td>1,27 kN·m</td><td>265 MPa</td><td>Ultrapassa o escoamento</td></tr>
<tr><th scope="row">1,00 m</th><td>1,06 kN·m</td><td>221 MPa</td><td>Abaixo do escoamento, antes dos coeficientes de segurança</td></tr>
</tbody></table></div>
<p>Dois detalhes passam despercebidos:</p>
<ul>
<li><strong>A flecha engana.</strong> Com montantes a 1,50 m, a deformação elástica no topo seria de cerca de 33 mm, dentro dos 76 mm da norma. Quem confere só a flecha aprova uma peça que já escoou.</li>
<li><strong>A fixação costuma falhar antes.</strong> O momento de 1,59 kN·m, resistido por um binário de 10 cm na base, gera 15,9 kN de arrancamento. É a carga que o chumbador e a borda da laje precisam suportar.</li>
</ul>
<p>O projeto aplica os coeficientes de segurança, verifica cada ligação e define o espaçamento. A correção pode ser aproximar montantes, aumentar o tubo, usar mão-francesa ou mudar a base.</p>
</section>
<section id="vistoria">
<h2>Oito itens para conferir no canteiro hoje</h2>
<ol>
<li>Há projeto de proteção coletiva e ele corresponde ao que está montado?</li>
<li>O espaçamento dos montantes é o do projeto em todos os pavimentos?</li>
<li>A fixação está a distância segura da borda da laje?</li>
<li>O travessão superior está a 1,20 m e os vãos estão fechados?</li>
<li>Aberturas de piso e poço de elevador têm fechamento travado?</li>
<li>O perímetro tem proteção contra queda de materiais?</li>
<li>O PGR descreve a etapa atual da obra?</li>
<li>Os inventários das empresas contratadas foram incorporados?</li>
</ol>
<p>Algum “não” na lista?</p>
<p>{cta(SST_OBRA, "Peça a conferência da documentação da sua obra", "guia-nr-18-guarda-corpo-meio", primary=True)}</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-18</h2>
<h3>Obra pequena precisa cumprir a NR-18?</h3>
<p>Sim. O porte muda quem pode elaborar o PGR: em canteiros com até 7 m de altura e no máximo 10 trabalhadores, pode ser profissional qualificado em segurança do trabalho. Veja o guia do <a href="/conteudos/pgr-construcao-civil-nr-18/">PGR na construção civil</a>.</p>
<h3>Quem assina o projeto do guarda-corpo?</h3>
<p>Profissional legalmente habilitado (item 18.9.1). O projeto integra o PGR.</p>
<h3>O PCMAT ainda vale?</h3>
<p>O PGR substituiu o PCMAT. Obras novas elaboram PGR desde a entrada em vigor do texto atual da NR-18.</p>
</section>
""" + fontes([
            (f"{NRS}/nr-18-atualizada-2026.pdf", "Ministério do Trabalho e Emprego, NR-18 atualizada em 2026"),
            (f"{MTE}/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2026-1/portaria-mte-no-836-altera-nr-18-protecoes-contra-quedas-e-materiais-e-andaime-multidirecional.pdf", "Portaria MTE nº 836/2026"),
        ]),
        "decision": decisao(
            "Deixe a obra pronta para a fiscalização",
            "Informe o tipo de obra, a etapa, o número de pavimentos e os documentos existentes. A CONFENGE elabora ou atualiza o PGR da obra, organiza os projetos e registros que ele deve reunir e entrega o conjunto digital, conduzido por engenheiro civil e de segurança do trabalho.",
            SST_OBRA, "Solicitar proposta para a obra", "nr-18-guarda-corpo",
            "Olá, CONFENGE. Li o guia da NR-18 e quero organizar a documentação da minha obra."),
        "aside": [("/conteudos/nr-35-zona-livre-de-queda/", "NR-35: zona livre de queda"), ("/conteudos/pgr-construcao-civil-nr-18/", "PGR na construção civil")],
    },
    {
        **COMUM,
        "slug": "nr-1-inventario-de-riscos",
        "bridge": "elaboracao-pgr",
        "stage": "antes",
        "reason": "NR-1 tem 49,5 mil buscas mensais no Ubersuggest Brasil, com pico de 110 mil em maio; os guias existentes do site tratam da obrigação e dos riscos psicossociais. Entrega o inventário preenchido e a matriz de risco e leva à elaboração do PGR.",
        "title": "NR-1 atualizada: inventário e matriz de risco",
        "h1": "NR-1 atualizada: inventário de riscos e matriz com exemplo preenchido",
        "description": "NR-1 na prática: os nove campos do inventário de riscos, matriz de severidade e probabilidade, exemplo preenchido e quando revisar o PGR.",
        "image": "/assets/guias/nr-1-inventario-de-riscos.jpg",
        "image_alt": "Matriz de risco em três dimensões, com um perigo saindo da faixa baixa para a faixa alta",
        "search": "nr 1 nr-1 atualizada inventário de riscos nr 1 modelo matriz de risco severidade probabilidade gro pgr plano de ação exemplo preenchido revisão dois anos 1.5.4.4",
        "toc": [("exige", "O que a NR-1 exige"), ("severidade", "A regra da severidade"), ("matriz", "Matriz de risco"), ("campos", "Os nove campos"), ("revisar", "Quando revisar"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="exige">
<h2>O que a NR-1 exige no inventário de riscos</h2>
<p><strong>A NR-1 exige que cada risco tenha um nível, obtido da combinação entre severidade e probabilidade, e que a empresa documente os critérios usados.</strong> O resultado vai para o inventário de riscos e define o plano de ação. Os dois formam o PGR.</p>
<p>A norma não impõe modelo, escala nem matriz. O que ela cobra é coerência: quem lê o documento precisa entender por que um risco é alto e outro é baixo. É nesse ponto que muito PGR falha, porque uma única regra da severidade muda a classificação inteira.</p>
{figura("nr-1-inventario-de-riscos", "Matriz de risco em três dimensões com um perigo saindo da faixa baixa para a faixa alta", "O mesmo perigo muda de faixa quando a severidade passa a considerar a pior consequência possível.")}
</section>
<section id="severidade">
<h2>A regra que reclassifica o seu inventário</h2>
<p>O item 1.5.4.4.4.1 é direto: quando um perigo tem mais de uma consequência possível, <strong>vale a de maior magnitude</strong>. Não a mais comum, nem a que aconteceu no último acidente.</p>
<p>Veja um serviço na periferia de uma laje a 6 m de altura. O histórico da empresa registra só torções, e o inventário marcou severidade 2. A queda pode matar: a severidade é 5. A probabilidade também muda. Pelo item 1.5.4.4.5.1, ela precisa considerar o cumprimento das normas, e a periferia tem um trecho sem guarda-corpo.</p>
<div class="table-scroll"><table>
<caption>O mesmo perigo, antes e depois de aplicar a NR-1</caption>
<thead><tr><th scope="col">Avaliação</th><th scope="col">Severidade</th><th scope="col">Probabilidade</th><th scope="col">Nível</th><th scope="col">Consequência no plano</th></tr></thead>
<tbody>
<tr><th scope="row">Pelo histórico</th><td>2</td><td>2</td><td>4, baixo</td><td>Nenhuma ação</td></tr>
<tr><th scope="row">Pela NR-1</th><td>5</td><td>4</td><td>20, crítico</td><td>Interromper e proteger a periferia</td></tr>
<tr><th scope="row">Depois da proteção</th><td>5</td><td>1</td><td>5, moderado</td><td>Manter e inspecionar</td></tr>
</tbody></table></div>
<p>Repare na última linha: a proteção reduz a probabilidade, e a severidade da queda continua a mesma.</p>
</section>
<section id="matriz">
<h2>Matriz de risco 5 × 5: um critério pronto para adaptar</h2>
<p>O nível é o produto entre severidade e probabilidade. As faixas são uma escolha da empresa e precisam estar escritas (item 1.5.4.4.2.2).</p>
<div class="table-scroll"><table>
<caption>Exemplo de gradação e de decisão</caption>
<thead><tr><th scope="col">Nota</th><th scope="col">Severidade</th><th scope="col">Probabilidade</th></tr></thead>
<tbody>
<tr><th scope="row">1</th><td>Lesão leve, sem afastamento</td><td>Controles coletivos eficazes e normas atendidas</td></tr>
<tr><th scope="row">2</th><td>Afastamento de até 15 dias</td><td>Controles eficazes, com exposição eventual</td></tr>
<tr><th scope="row">3</th><td>Afastamento acima de 15 dias, reversível</td><td>Controle dependente de procedimento ou EPI</td></tr>
<tr><th scope="row">4</th><td>Lesão ou doença permanente</td><td>Controle falho ou requisito de NR descumprido</td></tr>
<tr><th scope="row">5</th><td>Morte</td><td>Sem controle, com exposição frequente</td></tr>
</tbody></table></div>
<ul>
<li><strong>1 a 4, baixo:</strong> manter as medidas.</li>
<li><strong>5 a 9, moderado:</strong> melhorar com prazo definido.</li>
<li><strong>10 a 15, alto:</strong> ação prioritária com responsável.</li>
<li><strong>16 a 25, crítico:</strong> interromper até controlar.</li>
</ul>
<p>O número de trabalhadores atingidos aumenta a prioridade da ação (item 1.5.5.2.1.1). Para agentes físicos, químicos e biológicos, a probabilidade se apoia na comparação com valores de referência. Para ergonomia e <a href="/conteudos/riscos-psicossociais-pgr-nr-1/">riscos psicossociais</a>, nas exigências da atividade.</p>
</section>
<section id="campos">
<h2>Os nove campos do inventário, preenchidos</h2>
<div class="table-scroll"><table>
<caption>Inventário de riscos conforme o item 1.5.7.3.2</caption>
<thead><tr><th scope="col">Campo obrigatório</th><th scope="col">Exemplo</th></tr></thead>
<tbody>
<tr><th scope="row">Processos e ambientes</th><td>Estrutura de concreto, 3º pavimento, periferia aberta</td></tr>
<tr><th scope="row">Atividades</th><td>Montagem de fôrma de viga de borda, 6 horas por dia</td></tr>
<tr><th scope="row">Perigos e fontes</th><td>Diferença de nível de 6 m, trecho de 4 m sem guarda-corpo</td></tr>
<tr><th scope="row">Lesões ou agravos possíveis</th><td>Politraumatismo e morte</td></tr>
<tr><th scope="row">Grupos expostos</th><td>Quatro carpinteiros e dois ajudantes</td></tr>
<tr><th scope="row">Medidas implementadas</th><td>Cinturão disponível, sem ancoragem projetada</td></tr>
<tr><th scope="row">Caracterização da exposição</th><td>Diária, a menos de 1 m da borda</td></tr>
<tr><th scope="row">Dados de monitoramento e ergonomia</th><td>Ruído da serra e avaliação ergonômica preliminar do posto</td></tr>
<tr><th scope="row">Avaliação e classificação</th><td>Severidade 5 × probabilidade 4 = 20, crítico</td></tr>
</tbody></table></div>
<p>Frases como “queda, risco médio, usar EPI” deixam seis desses campos vazios. O histórico das atualizações deve ser guardado por <strong>20 anos</strong> (item 1.5.7.3.3.1). Quer o documento pronto, sem montar isso internamente?</p>
<p>{cta(PGR, "Peça uma proposta de PGR", "guia-nr-1-inventario-de-riscos-meio", primary=True)}</p>
</section>
<section id="revisar">
<h2>Quando a NR-1 manda revisar a avaliação</h2>
<p>A cada dois anos, ou até três com sistema de gestão certificado. Antes disso, quando ocorrer um destes fatos (item 1.5.4.4.6):</p>
<ol>
<li>medida de prevenção implantada, para avaliar o risco residual;</li>
<li>mudança de tecnologia, ambiente, processo ou organização do trabalho;</li>
<li>medida inadequada, insuficiente ou ineficaz;</li>
<li>acidente ou doença relacionada ao trabalho;</li>
<li>mudança nos requisitos legais;</li>
<li>pedido justificado dos trabalhadores ou da CIPA.</li>
</ol>
<p>Se um desses fatos ocorreu depois da data do seu documento, a <a href="{REVISAO_PGR}">revisão do PGR</a> já é devida.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-1</h2>
<h3>A matriz de risco é obrigatória?</h3>
<p>Não. Obrigatório é documentar as gradações, os níveis e os critérios de decisão. A matriz é a forma mais usada de fazer isso.</p>
<h3>Qual é a diferença entre GRO e PGR?</h3>
<p>O GRO é o processo de gerenciar riscos. O PGR é o programa documentado, com inventário e plano de ação. Veja <a href="/conteudos/pgr-obrigatorio/">quem é obrigado a ter PGR</a>.</p>
<h3>EPI pode ser a primeira medida?</h3>
<p>A hierarquia do item 1.5.5.1.2 coloca a proteção coletiva na frente, depois as medidas administrativas e, por fim, o EPI.</p>
</section>
""" + fontes([
            (f"{NRS}/nr-1", "Ministério do Trabalho e Emprego, NR-1 vigente, capítulo 1.5"),
            (f"{MTE}/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/manual_gro_pgr_da_nr_1.pdf", "MTE, manual do GRO e PGR da NR-1"),
            (f"{MTE}/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/perguntas-e-respostas-gro-pgr-maio-2026", "MTE, perguntas e respostas sobre GRO e PGR"),
        ]),
        "decision": decisao(
            "Tenha um inventário que explica cada nível de risco",
            "Informe o município, a atividade, o número de trabalhadores e se já existe PGR. A CONFENGE levanta as informações com a sua equipe, define os critérios, elabora o inventário e o plano de ação e entrega o PGR em formato digital, em todo o Brasil.",
            PGR, "Solicitar proposta de PGR", "nr-1-inventario-de-riscos",
            "Olá, CONFENGE. Li o guia da NR-1 e quero uma proposta de PGR com inventário de riscos."),
        "aside": [("/conteudos/pgr-obrigatorio/", "Quem precisa de PGR"), ("/conteudos/riscos-psicossociais-pgr-nr-1/", "Riscos psicossociais no PGR")],
    },
    {
        **COMUM,
        "slug": "nr-15-insalubridade",
        "bridge": "assistencia-tecnica-pericia-trabalhista",
        "theme": "Perícias de engenharia",
        "stage": "conflito",
        "reason": "NR-15 e insalubridade têm 40,5 mil buscas mensais cada no Ubersuggest Brasil; o site só tinha o modelo de quesitos. Entrega graus por anexo, a dose de ruído resolvida por dois métodos e leva à assistência em perícia trabalhista.",
        "title": "NR-15: insalubridade, graus e ruído",
        "h1": "NR-15: graus de insalubridade, limites de ruído e o que decide a perícia",
        "description": "NR-15 explicada: insalubridade de 10%, 20% e 40% por anexo, tabela de ruído, cálculo da dose, efeito do EPI e o que conferir no laudo pericial.",
        "image": "/assets/guias/nr-15-insalubridade.jpg",
        "image_alt": "Protetor auditivo sobre um campo de barras que representa as ondas de ruído",
        "search": "nr 15 nr-15 insalubridade grau 10 20 40 por cento adicional de insalubridade tabela de ruído limite de tolerância 85 db dose de ruído nho-01 laudo de insalubridade perícia trabalhista epi neutraliza",
        "toc": [("graus", "Graus por anexo"), ("ruido", "Limites de ruído"), ("dose", "Cálculo da dose"), ("epi", "Efeito do EPI"), ("laudo", "Conferência do laudo"), ("duvidas", "Dúvidas frequentes"), ("fontes", "Fontes")],
        "body": f"""
<section id="graus">
<h2>Quais são os graus de insalubridade da NR-15</h2>
<p><strong>A NR-15 prevê adicional de 10% no grau mínimo, 20% no médio e 40% no máximo.</strong> O item 15.2 indica o salário mínimo como referência, e norma coletiva pode prever base melhor. Havendo mais de um agente, vale o de grau mais elevado, sem soma (item 15.3).</p>
<div class="table-scroll"><table>
<caption>Agentes da NR-15 e grau de insalubridade</caption>
<thead><tr><th scope="col">Agente</th><th scope="col">Anexo</th><th scope="col">Grau</th><th scope="col">Como se avalia</th></tr></thead>
<tbody>
<tr><th scope="row">Ruído contínuo ou intermitente</th><td>1</td><td>20%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Ruído de impacto</th><td>2</td><td>20%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Calor</th><td>3</td><td>20%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Radiações ionizantes</th><td>5</td><td>40%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Condições hiperbáricas</th><td>6</td><td>40%</td><td>Atividade</td></tr>
<tr><th scope="row">Radiações não ionizantes</th><td>7</td><td>20%</td><td>Inspeção no local</td></tr>
<tr><th scope="row">Vibração</th><td>8</td><td>20%</td><td>Medição e critério do anexo</td></tr>
<tr><th scope="row">Frio e umidade</th><td>9 e 10</td><td>20%</td><td>Inspeção no local</td></tr>
<tr><th scope="row">Agentes químicos com limite</th><td>11</td><td>10%, 20% ou 40%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Poeiras minerais</th><td>12</td><td>40%</td><td>Medição e limite</td></tr>
<tr><th scope="row">Agentes químicos por atividade</th><td>13</td><td>10%, 20% ou 40%</td><td>Atividade</td></tr>
<tr><th scope="row">Agentes biológicos</th><td>14</td><td>20% ou 40%</td><td>Atividade</td></tr>
</tbody></table></div>
<p>A última coluna orienta a estratégia. Onde há limite, discute-se a medição. Onde vale a atividade, discute-se a rotina. E no ruído, o agente mais medido, <strong>a mesma jornada pode dar resultados opostos conforme o método</strong>.</p>
{figura("nr-15-insalubridade", "Protetor auditivo sobre um campo de barras que representa as ondas de ruído", "O resultado depende do nível, do tempo e do critério usado para combiná-los.")}
</section>
<section id="ruido">
<h2>Tabela de ruído da NR-15</h2>
<div class="table-scroll"><table>
<caption>Máxima exposição diária permitida, Anexo 1 da NR-15</caption>
<thead><tr><th scope="col">Nível em dB(A)</th><th scope="col">Tempo máximo</th><th scope="col">Nível em dB(A)</th><th scope="col">Tempo máximo</th></tr></thead>
<tbody>
<tr><th scope="row">85</th><td>8 h</td><td>95</td><td>2 h</td></tr>
<tr><th scope="row">86</th><td>7 h</td><td>96</td><td>1 h 45 min</td></tr>
<tr><th scope="row">87</th><td>6 h</td><td>98</td><td>1 h 15 min</td></tr>
<tr><th scope="row">88</th><td>5 h</td><td>100</td><td>1 h</td></tr>
<tr><th scope="row">89</th><td>4 h 30 min</td><td>102</td><td>45 min</td></tr>
<tr><th scope="row">90</th><td>4 h</td><td>105</td><td>30 min</td></tr>
<tr><th scope="row">91</th><td>3 h 30 min</td><td>110</td><td>15 min</td></tr>
<tr><th scope="row">92</th><td>3 h</td><td>115</td><td>7 min</td></tr>
</tbody></table></div>
<p>Nível intermediário usa o tempo do valor imediatamente superior. Acima de 115 dB(A) sem proteção, há risco grave e iminente.</p>
</section>
<section id="dose">
<h2>Cálculo da dose de ruído: um caso, dois resultados</h2>
<p>Um operador fica 2 horas a 90 dB(A), 3 horas a 85 dB(A) e 3 horas abaixo de 80 dB(A).</p>
<p><strong>Pela NR-15,</strong> divide-se cada tempo pelo tempo permitido: 2/4 + 3/8 = <strong>0,875</strong>. Abaixo de 1, sem insalubridade por ruído.</p>
<p><strong>Pela NHO-01 da Fundacentro,</strong> o tempo permitido cai pela metade a cada 3 dB, e não a cada 5. A 90 dB(A) são 2,52 horas: 2/2,52 + 3/8 = <strong>1,17</strong>. O nível de exposição normalizado chega a 85,7 dB(A), acima de 85.</p>
<div class="table-scroll"><table>
<caption>Mesma jornada, critérios diferentes</caption>
<thead><tr><th scope="col">Critério</th><th scope="col">Dose</th><th scope="col">Resultado</th><th scope="col">Uso habitual</th></tr></thead>
<tbody>
<tr><th scope="row">NR-15, Anexo 1</th><td>0,875</td><td>Abaixo do limite</td><td>Adicional de insalubridade</td></tr>
<tr><th scope="row">NHO-01</th><td>1,17</td><td>Acima do limite</td><td>Aposentadoria especial</td></tr>
</tbody></table></div>
<p>Um laudo que mistura os dois, ou que usa o resultado previdenciário para justificar o adicional, tem um ponto técnico concreto a discutir. O inverso também vale: dose de 0,875 não descarta o tempo especial.</p>
</section>
<section id="epi">
<h2>O EPI elimina a insalubridade?</h2>
<p>Pode neutralizar, quando reduz a exposição a níveis dentro do limite (item 15.4.1). Entregar o protetor não basta: é preciso demonstrar atenuação adequada, troca, treinamento e uso ao longo do período. É por isso que a ficha de EPI costuma decidir o processo, para qualquer dos lados. Uma lacuna de meses na ficha abre discussão sobre aqueles meses.</p>
</section>
<section id="laudo">
<h2>Sete pontos para conferir no laudo de insalubridade</h2>
<ol>
<li><strong>Norma:</strong> o anexo citado corresponde ao agente e à atividade?</li>
<li><strong>Aparelho:</strong> há marca, modelo, certificado de calibração e verificação antes e depois?</li>
<li><strong>Ajuste:</strong> circuito A e resposta lenta, com o incremento de 5 dB da NR-15?</li>
<li><strong>Representatividade:</strong> a medição cobre a jornada ou apenas minutos do pior momento?</li>
<li><strong>Período:</strong> a máquina e o posto avaliados são os da época discutida?</li>
<li><strong>EPI:</strong> a conclusão confronta certificado, atenuação e fichas mês a mês?</li>
<li><strong>Método:</strong> o perito descreve a técnica e a aparelhagem (item 15.6)?</li>
</ol>
<p>Achou divergência ou a vistoria já tem data?</p>
<p>{cta(PERICIA, "Peça um assistente técnico para a perícia", "guia-nr-15-insalubridade-meio", primary=True)}</p>
<p>Os pontos viram perguntas no <a href="/conteudos/quesitos-pericia-insalubridade-periculosidade/">modelo de quesitos</a>.</p>
</section>
<section id="duvidas">
<h2>Dúvidas frequentes sobre a NR-15</h2>
<h3>Quem pode fazer o laudo de insalubridade?</h3>
<p>Engenheiro de segurança do trabalho ou médico do trabalho, conforme o art. 195 da CLT.</p>
<h3>O trabalhador pode ver o laudo?</h3>
<p>Sim. Desde 3 de abril de 2026, o laudo caracterizador deve ficar disponível aos trabalhadores, aos sindicatos e à inspeção do trabalho (item 15.4.1.3, incluído pela Portaria MTE nº 2.021/2025).</p>
<h3>Dá para receber insalubridade e periculosidade juntas?</h3>
<p>A CLT prevê que o empregado opte por um dos adicionais (art. 193, § 2º).</p>
</section>
""" + fontes([
            (f"{NRS}/norma-regulamentadora-no-15-nr-15", "Ministério do Trabalho e Emprego, NR-15 vigente"),
            (f"{MTE}/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-15-anexo-01.pdf", "NR-15, Anexo 1, limites de ruído"),
            ("https://www.gov.br/fundacentro/pt-br/acesso-a-informacao/acoes-e-programas/pareceres-e-notas/avaliacao-de-Ruido-para-fins-de-Aposentadoria-Especial/3-parecer-tecnico-fundacentro.pdf", "Fundacentro, parecer técnico sobre NR-15 e NHO-01"),
            ("https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm", "CLT, arts. 189 a 195"),
        ]),
        "decision": decisao(
            "Leve um engenheiro de segurança para a sua perícia",
            "Informe a etapa do processo, o prazo, o agente discutido e o município. A CONFENGE formula os quesitos, acompanha a diligência e analisa o laudo em parecer fundamentado, para a empresa ou para o trabalhador.",
            PERICIA, "Solicitar proposta de assistência técnica", "nr-15-insalubridade",
            "Olá, CONFENGE. Li o guia da NR-15 e preciso de assistência em perícia de insalubridade."),
        "aside": [("/conteudos/quesitos-pericia-insalubridade-periculosidade/", "Modelo de quesitos"), ("/conteudos/impugnacao-laudo-pericial-engenharia/", "Impugnação ao laudo pericial")],
    },
]
