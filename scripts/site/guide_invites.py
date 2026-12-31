"""Passagem ao serviço nos guias que não têm frase própria em `service_links.py`.

Segue o AIDA-STANDARD: a resposta vem primeiro, a passagem parte do caso tratado no
texto e há um só ponto de contato no meio da leitura. Cada frase é escrita para o guia
e entra no fim da primeira seção. Nos demais guias, o mesmo contato acompanha a primeira
frase de serviço, em `service_links.py`.
"""
from __future__ import annotations

import re
from urllib.parse import quote

from search_gap_common import WHATSAPP

# guia: (rota do serviço, frase com a âncora entre colchetes)
INVITES: dict[str, tuple[str, str]] = {
    "cronograma-fisico-financeiro-obra-privada": ("quantitativos-orcamento-obras", "Se a obra ainda não tem um orçamento por etapas, o cronograma começa pelo [levantamento de quantidades e orçamento]."),
    "boletim-medicao-obra-privada": ("quantitativos-orcamento-obras", "Quando faltam quantidades para medir, a CONFENGE faz o [levantamento e a planilha de preços da obra]."),
    "pericia-engenharia-condominio": ("assistencia-tecnica-pericial-engenharia", "Se o condomínio é parte no processo, a CONFENGE atua como [assistente técnico na perícia de engenharia]."),
    "infiltracao-apartamento-vizinho": ("inspecao-diagnostico-edificacoes", "Quando os dois lados discordam da origem da água, uma [vistoria com laudo técnico] registra a causa provável e o que consertar."),
    "vistoria-entrega-chaves-checklist": ("inspecao-diagnostico-edificacoes", "Se preferir ir acompanhado, a CONFENGE faz a [vistoria do imóvel com engenheiro e relatório] antes da entrega das chaves."),
    "composicao-custo-unitario": ("quantitativos-orcamento-obras", "Para a obra inteira, a CONFENGE monta o [orçamento analítico com as composições de cada serviço]."),
    "tabela-sinapi-como-consultar": ("quantitativos-orcamento-obras", "A tabela dá o preço de cada serviço; as quantidades saem do projeto, em um [orçamento de obra com base no SINAPI]."),
    "planilha-orcamentaria-obra": ("quantitativos-orcamento-obras", "Se você tem os projetos e falta tempo para levantar cada item, contrate o [orçamento da obra pronto]."),
    "bdi-obra-privada": ("quantitativos-orcamento-obras", "O BDI só faz sentido sobre um custo direto bem levantado, que é o trabalho de [quantitativos e orçamento de obras]."),
    "apr-analise-preliminar-de-risco": ("pgr-documentacao-sst-obras", "Para uma obra com várias frentes, a CONFENGE prepara a [documentação de segurança do canteiro], com o PGR e as análises de cada fase."),
    "termo-recebimento-provisorio-definitivo-obra": ("acompanhamento-contratos-obras", "Se o recebimento travou em pendências ou documentos, veja o [apoio técnico ao contrato de obra]."),
    "trelica-metodo-dos-nos": ("projeto-estrutura-metalica", "Para construir a cobertura, o cálculo dos nós é só o começo: o [projeto de estrutura metálica] define perfis, ligações e apoios."),
    "vazao-tubulacao-calculo": ("projeto-hidrossanitario", "Em um prédio ou uma casa inteira, o diâmetro de cada trecho sai do [projeto hidráulico e sanitário]."),
    "formula-de-manning-exemplo": ("projetos/infraestrutura", "Para dimensionar a rede de um loteamento ou de uma via, veja o [projeto de drenagem e infraestrutura]."),
    "calculo-luminotecnico": ("projeto-eletrico", "Com as luminárias definidas, os circuitos e o quadro entram no [projeto elétrico do ambiente]."),
    "queda-de-tensao-calculo": ("projeto-eletrico", "Se a queda passa do limite em mais de um circuito, vale rever cabos e quadros em um [projeto elétrico completo]."),
    "georreferenciamento-de-imovel": ("projetos/infraestrutura", "Já tem o levantamento e vai abrir loteamento, via ou drenagem? A CONFENGE desenvolve os [projetos de infraestrutura do terreno]."),
    "recarga-veiculo-eletrico-condominio": ("projeto-eletrico", "Antes da assembleia, o [projeto elétrico das vagas de recarga] mostra se a entrada do prédio suporta a carga."),
    "ptam-ou-laudo-de-avaliacao": ("avaliacao-imoveis-urbanos", "Se a finalidade pede laudo de engenharia, a CONFENGE faz a [avaliação do imóvel com laudo e ART]."),
    "quesitos-pericia-insalubridade-periculosidade": ("assistencia-tecnica-pericia-trabalhista", "Com a perícia marcada, um [assistente técnico de segurança do trabalho] ajuda a formular os quesitos e acompanha a vistoria."),
    "reforma-tributaria-reequilibrio-contrato-obra": ("reequilibrio-obras-publicas", "Para medir o efeito no seu contrato, a CONFENGE prepara a [memória de cálculo do reequilíbrio]."),
    "cat-acervo-tecnico-empresa-ou-profissional": ("diagnostico-pre-licitacao", "Tem um edital em vista? A [análise do edital antes da proposta] confere se o seu acervo atende à exigência."),
    "sondagem-spt-como-ler": ("projeto-de-fundacoes", "Com o relatório em mãos, o próximo passo é o [projeto de fundação a partir da sondagem]."),
    "fundacao-de-casa-qual-escolher": ("projeto-de-fundacoes", "Para sair da dúvida entre os tipos, a sondagem e as cargas da casa entram no [projeto da fundação]."),
    "fossa-septica-sumidouro-dimensionamento": ("projeto-hidrossanitario", "Se a prefeitura pede projeto assinado, a CONFENGE desenvolve o [projeto do sistema de esgoto do imóvel]."),
    "modelo-laudo-avaliacao-imovel": ("avaliacao-imoveis-urbanos", "O modelo organiza o pedido; para o valor assinado por engenheiro, contrate a [avaliação do imóvel com laudo]."),
    "como-avaliar-imovel-para-venda": ("avaliacao-imoveis-urbanos", "Quando os anúncios variam demais, a [avaliação feita por engenheiro] trata os dados do mercado e fundamenta o valor."),
    "preco-laudo-tecnico": ("inspecao-diagnostico-edificacoes", "Para ter o valor do seu caso, descreva o problema e veja como funciona a [vistoria com laudo da CONFENGE]."),
    "lei-14133-prazos-limites-obras": ("servicos-obras-publicas", "Se um desses prazos ou limites já afeta o seu contrato, veja o [apoio técnico em licitações e contratos de obras]."),
    "nr-35-zona-livre-de-queda": ("pgr-documentacao-sst-obras", "Na obra, o cálculo da queda precisa conversar com o plano de proteção: veja a [documentação de segurança para trabalho em altura e canteiro]."),
    "nr-18-guarda-corpo": ("pgr-documentacao-sst-obras", "O guarda-corpo é uma das proteções previstas no [PGR do canteiro de obras], que a CONFENGE elabora por fase."),
    "nr-15-insalubridade": ("assistencia-tecnica-pericia-trabalhista", "Se o grau está em discussão na Justiça, a empresa ou o trabalhador pode ter um [assistente técnico na perícia de insalubridade]."),
    "nr-16-periculosidade": ("assistencia-tecnica-pericia-trabalhista", "Se o direito ao adicional virou processo, conheça a [assistência técnica na perícia de periculosidade]."),
    "avcb-clcb-o-que-e": ("projeto-prevencao-incendio", "Quando o processo exige projeto aprovado, a CONFENGE elabora o [projeto de prevenção de incêndio da edificação]."),
    "laudo-spda": ("projeto-spda", "Se a inspeção apontou falta de projeto ou mudança no prédio, o passo seguinte é o [projeto de SPDA]."),
    "sapata-de-fundacao": ("projeto-de-fundacoes", "As medidas da sapata da sua obra dependem do solo e das cargas, reunidos no [projeto de fundação com sapatas]."),
    "alvenaria-estrutural": ("projeto-estrutural-residencial", "Antes de abrir um vão ou erguer a casa, a CONFENGE verifica a parede ou desenvolve o [projeto estrutural residencial]."),
    "cno-cadastro-nacional-de-obras": ("projetos-prontos", "A área e a categoria do cadastro saem do desenho; se ele ainda não existe, veja os [projetos de casa com ART]."),
    "nr-10-instalacoes-eletricas": ("projeto-eletrico", "Se o unifilar não existe ou não bate com o quadro, a CONFENGE elabora ou revisa o [projeto elétrico da instalação]."),
    "nr-12-maquinas-e-equipamentos": ("seguranca-trabalho-apoio-tecnico", "Para registrar os riscos das máquinas e o prazo de cada correção, veja a [elaboração ou revisão do PGR da empresa]."),
    "nr-17-ergonomia": ("seguranca-trabalho-apoio-tecnico", "Para levar os fatores ergonômicos ao inventário e ao plano de ação, veja a [assessoria em documentos de segurança do trabalho]."),
    "nr-33-espaco-confinado": ("pgr-documentacao-sst-obras", "Na obra, a entrada depende de documentos que concordem entre si: a CONFENGE prepara o [PGR, a APR e os procedimentos do canteiro]."),
    "planta-de-casa": ("projetos-prontos", "Escolheu uma planta? A CONFENGE faz a [adaptação do modelo ao seu terreno], com projeto e ART."),
    "pncp-lei-14133": ("diagnostico-pre-licitacao", "Achou um edital que interessa? A [análise do edital antes da proposta] mostra se vale a pena disputar."),
    "retrofit-predial": ("inspecao-diagnostico-edificacoes", "Antes de comprar ou projetar, a [inspeção e o diagnóstico do prédio] mostram o que a estrutura permite."),
    "steel-frame": ("projeto-estrutural-residencial", "Antes de comprar os painéis, tenha o [projeto estrutural da casa], com perfis, ancoragens e fundação."),
    "usucapiao-planta-e-memorial-descritivo": ("avaliacao-imoveis-urbanos", "Se o imóvel urbano não tem valor venal lançado, a CONFENGE prepara o [laudo de avaliação do imóvel]."),
}

# Quem lê quer usar um arquivo ou entender um conceito, não contratar.
WITHOUT_INVITE = frozenset({
    "arquivo-step-como-abrir", "arquivo-dxf-o-que-e", "ifc-para-dwg", "shapefile-como-abrir",
    "geojson-o-que-e", "coordenadas-utm-o-que-sao", "carta-psicrometrica-como-ler",
})

WHATSAPP_RE = re.compile(r'href="(https://wa\.me/55\d+\?text=[^"]+)"')


# Guias que terminam na compra online: o bloco final não tem link de WhatsApp de
# onde tirar a mensagem, então ela vem daqui.
PURCHASE_GUIDES = frozenset({
    "ptam-ou-laudo-de-avaliacao", "modelo-laudo-avaliacao-imovel", "como-avaliar-imovel-para-venda",
})
PURCHASE_MESSAGE = (
    "Olá, CONFENGE. Quero tirar uma dúvida sobre o laudo de avaliação de um imóvel urbano. Tipo de imóvel: ___. "
    "Município/UF: ___. Finalidade: ___. Li https://confenge.com.br/conteudos/{slug}/"
)


def contact(html: str, slug: str) -> str:
    """Frase de contato, com a mensagem que o bloco final do guia já usa."""
    found = WHATSAPP_RE.search(html)
    if found:
        url = found[1]
    elif slug in PURCHASE_GUIDES:
        url = f"{WHATSAPP}?text={quote(PURCHASE_MESSAGE.format(slug=slug), safe='')}"
    else:
        return ""
    lead = "Se tiver dúvida antes de comprar" if slug in PURCHASE_GUIDES else "Para receber uma proposta"
    return (
        f' {lead}, <a href="{url}" data-cta-id="convite-{slug}-whatsapp" '
        'data-cta-position="article_body">conte o que precisa e o município pelo WhatsApp</a>.'
    )


def apply(html: str, slug: str) -> str:
    if slug not in INVITES:
        return html
    service, text = INVITES[slug]
    head, anchor, tail = re.fullmatch(r"(.*)\[(.+)\](.*)", text).groups()
    paragraph = (
        f'<p data-guide-invite="{slug}">{head}<a href="/{service}/" data-event-name="cta_click" '
        f'data-cta-id="convite-{slug}" data-cta-position="article_body">{anchor}</a>{tail}{contact(html, slug)}</p>\n'
    )
    at = html.index("</section>", html.index('<article class="article-main">'))
    return html[:at] + paragraph + html[at:]
