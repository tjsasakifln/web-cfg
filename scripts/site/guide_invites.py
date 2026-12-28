"""Convite curto no começo de cada guia, logo depois do sumário.

O bloco de contato fica no fim do texto e parte dos leitores sai antes dele.
O convite nomeia o serviço que resolve o problema do guia (o mesmo `bridge` do
bloco final) e oferece o WhatsApp, cuja mensagem leva o assunto do guia.
"""
from __future__ import annotations

# serviço: (situação do leitor, âncora do link)
INVITES: dict[str, tuple[str, str]] = {
    "inspecao-diagnostico-edificacoes": ("Precisa descobrir a causa e saber o que fazer no seu imóvel?", "inspeção e laudo técnico"),
    "projeto-estrutural-concreto-armado": ("Vai construir, ampliar ou conferir uma estrutura?", "projeto estrutural de concreto armado"),
    "quantitativos-orcamento-obras": ("Quer as quantidades e o orçamento da sua obra prontos?", "quantitativos e orçamento de obras"),
    "projetos-infraestrutura": ("Precisa desse cálculo no projeto do seu terreno ou da sua obra?", "projetos de infraestrutura"),
    "projeto-eletrico": ("Precisa disso resolvido na sua instalação?", "projeto elétrico"),
    "engenharia-condominios": ("O problema é no seu prédio ou condomínio?", "engenharia para condomínios"),
    "pgr-documentacao-sst-obras": ("Precisa da documentação de segurança da sua obra?", "PGR e documentação de segurança para obras"),
    "projeto-hidrossanitario": ("Precisa desse dimensionamento para a sua obra?", "projeto hidrossanitário"),
    "elaboracao-pgr": ("Precisa do PGR da sua empresa?", "elaboração do PGR"),
    "projetos-complementares-engenharia": ("Precisa dos projetos de engenharia do seu imóvel?", "projetos complementares"),
    "avaliacao-imoveis-urbanos": ("Precisa do valor do seu imóvel em laudo?", "avaliação de imóveis urbanos"),
    "assistencia-tecnica-pericia-trabalhista": ("Tem uma perícia trabalhista em andamento?", "assistência técnica em perícia trabalhista"),
    "projeto-de-fundacoes": ("Precisa definir a fundação da sua obra?", "projeto de fundações"),
    "projetos": ("Precisa de projeto com responsável técnico?", "projetos de engenharia"),
    "projeto-prevencao-incendio": ("Precisa regularizar a prevenção de incêndio da sua edificação?", "projeto de prevenção de incêndio"),
    "acompanhamento-contratos-obras": ("Sua empresa tem um contrato de obra em andamento?", "acompanhamento de contratos de obras"),
    "projeto-estrutura-metalica": ("Vai construir galpão, mezanino ou cobertura em aço?", "projeto de estrutura metálica"),
    "assistencia-tecnica-pericial-engenharia": ("Tem uma perícia de engenharia em andamento?", "assistência técnica em perícia de engenharia"),
    "reequilibrio-obras-publicas": ("Precisa demonstrar o impacto no seu contrato?", "reequilíbrio de obras públicas"),
    "diagnostico-pre-licitacao": ("Vai disputar uma licitação de obra?", "diagnóstico antes da licitação"),
    "aditivos-obras-publicas": ("Precisa instruir um aditivo do seu contrato?", "aditivos de obras públicas"),
    "seguranca-trabalho-apoio-tecnico": ("Precisa de apoio com os documentos de segurança do trabalho?", "apoio técnico em segurança do trabalho"),
    "projeto-spda": ("Seu prédio precisa de para-raios ou de um projeto atualizado?", "projeto de SPDA"),
    "revisao-tecnica-projetos-engenharia": ("Quer conferir o projeto antes de aprovar ou construir?", "revisão técnica de projetos"),
}

# Guias em que a pergunta do serviço não descreve a situação de quem lê.
QUESTIONS: dict[str, str] = {
    "projeto-as-built": "Precisa documentar uma edificação que já existe?",
    "preco-laudo-tecnico": "Quer uma proposta para o laudo do seu imóvel?",
    "laudo-tecnico-engenharia": "Precisa de um laudo para o seu imóvel?",
    "laudo-de-vistoria-imovel": "Precisa de um laudo de vistoria do seu imóvel?",
    "plano-manutencao-predial-nbr-5674": "Quer saber o estado do prédio antes de programar a manutenção?",
    "inspecao-predial-e-obrigatoria": "Seu prédio precisa passar por inspeção?",
    "inspecao-predial-nbr-16747": "Seu condomínio precisa de inspeção predial?",
    "vistoria-entrega-chaves-checklist": "Quer um engenheiro na vistoria antes de receber o imóvel?",
    "vicio-construtivo-prazos": "Precisa registrar o defeito e a causa em laudo?",
    "reforma-em-condominio-sindico": "É síndico e precisa de apoio técnico nas reformas do prédio?",
    "pericia-engenharia-condominio": "Seu condomínio precisa de apoio técnico em uma disputa?",
    "georreferenciamento-de-imovel": "Vai projetar loteamento, drenagem ou acesso nesse terreno?",
    "boletim-medicao-obra-privada": "Quer medir a obra sobre quantidades e preços conferidos?",
    "volume-de-concreto-calculo": "Precisa do projeto que define as dimensões e as armaduras?",
    "traco-de-concreto": "Precisa do projeto que define a resistência do concreto?",
    "momento-de-inercia-figura-composta": "Precisa do cálculo da estrutura inteira?",
}

# O `bridge` é um rótulo; quando a página tem outra rota, ela é dita aqui.
ROUTES = {"projetos-infraestrutura": "projetos/infraestrutura"}

# Guias de formato de arquivo, coordenadas ou leitura de gráfico: quem lê quer
# usar um arquivo ou entender um conceito, não contratar.
WITHOUT_INVITE = frozenset({
    "arquivo-step-como-abrir", "arquivo-dxf-o-que-e", "ifc-para-dwg", "shapefile-como-abrir",
    "geojson-o-que-e", "coordenadas-utm-o-que-sao", "carta-psicrometrica-como-ler",
    "termo-de-referencia-projeto-basico-obra",
})


def route(service: str) -> str:
    return ROUTES.get(service, service)


def invite(slug: str, service: str, whatsapp: str) -> str:
    if slug in WITHOUT_INVITE:
        return ""
    question, anchor = INVITES[service]
    question = QUESTIONS.get(slug, question)
    return (
        f'<p data-guide-invite="{service}"><strong>{question}</strong> Conheça o serviço de '
        f'<a href="/{route(service)}/" data-event-name="cta_click" data-cta-id="convite-{slug}" '
        f'data-cta-position="article_body">{anchor}</a> ou '
        f'<a href="{whatsapp}" data-cta-id="convite-{slug}-whatsapp" data-cta-position="article_body">'
        "peça uma proposta pelo WhatsApp</a>.</p>\n"
    )
