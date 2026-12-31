"""Links relacionados entre guias, a partir de um mapa destino → origens.

O Search Console de 21/12/2026 mostrou 42 URLs do sitemap fora do índice, quase
todas com poucos links internos. Cada destino abaixo recebe links de guias do
mesmo assunto que o Google já indexa.

Nos guias do gerador `publish_search_gap_guides.py`, os links entram no cartão
"Veja também". Nos demais artigos, `apply` cria ou refaz um cartão próprio na
lateral. Rodar de novo produz os mesmos bytes.

`laudo-de-reforma`, `fiscal-nao-assina-medicao-obra-publica` e
`atraso-na-medicao-obra-publica` não entram como origem: os bytes dessas páginas estão presos a evidências já aprovadas.

    python3 -m scripts.site.related_guide_links          # confere
    python3 -m scripts.site.related_guide_links --write  # aplica
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAX_LINKS = 7
CARD_RE = re.compile(r'<div class="aside-card aside-compact" data-related-guides="1">.*?</div>', re.S)

# destino: (texto do link, origens)
TARGETS: dict[str, tuple[str, tuple[str, ...]]] = {
    # Fora do índice em 21/12/2026
    "arquivo-step-como-abrir": ("Arquivo STEP: como abrir", (
        "arquivo-dxf-o-que-e", "ifc-para-dwg", "converter-dwg-para-pdf")),
    "art-crea-o-que-e": ("ART do CREA: o que é e quem emite", (
        "cat-acervo-tecnico-empresa-ou-profissional", "alvara-de-construcao-como-tirar", "habite-se-como-tirar",
        "como-contratar-engenheiro")),
    "bdi-obra-privada": ("BDI em obra privada", (
        "bdi-obra-publica", "composicao-custo-unitario", "planilha-orcamentaria-obra", "cub-custo-unitario-basico",
        "tributos-bdi-obra-publica")),
    "calculo-luminotecnico": ("Cálculo luminotécnico", (
        "como-dimensionar-disjuntor", "planilha-demanda-eletrica-residencial", "queda-de-tensao-calculo",
        "aterramento-eletrico-tn-tt")),
    "como-ler-projeto-estrutural": ("Como ler projeto estrutural", (
        "taxa-de-aco-concreto-armado", "traco-de-concreto", "fundacao-de-casa-qual-escolher",
        "momento-de-inercia-figura-composta", "alvara-de-construcao-como-tirar")),
    "consultar-composicao-sinapi-online": ("Consultar composição do SINAPI online", (
        "sinapi-desonerado-nao-desonerado", "sinapi-ou-sicro-obra-publica", "composicao-custo-unitario",
        "composicao-propria-preco-obra-publica", "planilha-orcamentaria-obra")),
    "corte-e-aterro-calculo": ("Corte e aterro: como calcular", (
        "declividade-terreno-calculo", "coordenadas-utm-o-que-sao", "quanto-custa-construir-casa")),
    "criterio-de-medicao-nao-previsto-contrato": ("Critério de medição não previsto no contrato", (
        "prova-de-medicao-diario-de-obra-fotos",
        "divergencia-quantitativo-medicao-as-built", "cronograma-fisico-financeiro-obra-publica")),
    "data-base-orcamento-reajuste-obra-publica": ("Data-base do orçamento e reajuste", (
        "sinapi-desonerado-nao-desonerado", "cub-custo-unitario-basico", "orcamento-sigiloso-licitacao-obra",
        "calculo-reequilibrio-economico-financeiro")),
    "demolicao-nao-prevista-obra-publica": ("Demolição não prevista na obra pública", (
        "fiscal-mandou-executar-sem-aditivo", "aditivo-empreitada-por-preco-global",
        "projeto-basico-incompleto-obra-publica", "limite-aditivo-25-50-obra-publica")),
    "formula-de-manning-exemplo": ("Fórmula de Manning com exemplo", (
        "calha-telhado-dimensionamento", "declividade-terreno-calculo", "dimensionamento-caixa-dagua")),
    "geojson-o-que-e": ("GeoJSON: o que é e como abrir", (
        "shapefile-como-abrir", "coordenadas-utm-o-que-sao", "converter-kml-shp", "arquivo-dxf-o-que-e")),
    "georreferenciamento-de-imovel": ("Georreferenciamento de imóvel", (
        "coordenadas-utm-o-que-sao", "shapefile-como-abrir", "converter-kml-shp", "como-avaliar-imovel-para-venda")),
    "impugnacao-laudo-pericial-engenharia": ("Impugnação de laudo pericial de engenharia", (
        "quesitos-pericia-insalubridade-periculosidade", "ptam-ou-laudo-de-avaliacao", "vicio-construtivo-prazos",
        "modelo-laudo-avaliacao-imovel")),
    "juros-atraso-pagamento-contrato-administrativo": ("Juros por atraso no pagamento do contrato", (
        "atraso-pagamento-contrato-publico-suspender", "pagamento-parcial-etapa-empreitada-global",
        "reajuste-repactuacao-reequilibrio-diferenca")),
    "laudo-de-vistoria-imovel": ("Laudo de vistoria de imóvel", (
        "vistoria-entrega-chaves-checklist", "como-avaliar-imovel-para-venda", "infiltracao-apartamento-vizinho",
        "preco-laudo-tecnico", "habite-se-como-tirar")),
    "laudo-tecnico-engenharia": ("Laudo técnico de engenharia", (
        "preco-laudo-tecnico", "piso-ceramico-soltando", "vicio-construtivo-prazos",
        "inspecao-predial-e-obrigatoria")),
    "lei-14133-prazos-limites-obras": ("Lei 14.133: prazos e limites em obras", (
        "limite-aditivo-25-50-obra-publica", "garantia-proposta-licitacao-obra",
        "termo-recebimento-provisorio-definitivo-obra", "recurso-inabilitacao-tecnica-licitacao",
        "prorrogacao-prazo-obra-publica-documentos")),
    "medicao-por-evento-obra-publica": ("Medição por evento na obra pública", (
        "empreitada-preco-global-preco-unitario", "pagamento-parcial-etapa-empreitada-global",
        "cronograma-fisico-financeiro-obra-publica", "boletim-medicao-obra-privada")),
    "mei-pequena-empresa-precisa-de-pgr": ("MEI e pequena empresa precisam de PGR?", (
        "pgr-obrigatorio", "nr-1-inventario-de-riscos", "riscos-psicossociais-pgr-nr-1", "pgr-construcao-civil-nr-18")),
    "muro-de-arrimo-calculo": ("Muro de arrimo: cálculo do empuxo", (
        "declividade-terreno-calculo", "fundacao-de-casa-qual-escolher", "capacidade-carga-estaca",
        "taxa-de-aco-concreto-armado")),
    "nr-15-insalubridade": ("NR-15: atividades insalubres", (
        "quesitos-pericia-insalubridade-periculosidade", "pgr-obrigatorio", "apr-analise-preliminar-de-risco",
        "nr-1-inventario-de-riscos")),
    "pagamento-contrato-publico-certidao-vencida": ("Pagamento com certidão vencida", (
        "atraso-pagamento-contrato-publico-suspender",
        "impedimento-de-licitar-construtora", "pagamento-parcial-etapa-empreitada-global")),
    "patologias-construcao-civil": ("Patologias na construção civil", (
        "infiltracao-apartamento-vizinho", "inspecao-predial-nbr-16747", "plano-manutencao-predial-nbr-5674",
        "vistoria-entrega-chaves-checklist")),
    "pericia-engenharia-condominio": ("Perícia de engenharia em condomínio", (
        "infiltracao-apartamento-vizinho", "reforma-em-condominio-sindico", "inspecao-predial-e-obrigatoria",
        "plano-manutencao-predial-nbr-5674")),
    "preco-unitario-acima-referencia-proposta-global": ("Preço unitário acima da referência", (
        "empreitada-preco-global-preco-unitario", "comprovacao-exequibilidade-proposta-obra",
        "composicao-propria-preco-obra-publica", "orcamento-sigiloso-licitacao-obra")),
    "produtividade-sinapi-obra-publica": ("Produtividade no SINAPI", (
        "composicao-custo-unitario", "composicao-propria-preco-obra-publica", "caminho-critico-cronograma-exemplo",
        "administracao-local-orcamento-obra-publica")),
    "radier-o-que-e": ("Radier: o que é e quando usar", (
        "traco-de-concreto", "quanto-custa-construir-casa", "capacidade-carga-estaca")),
    "reforma-tributaria-reequilibrio-contrato-obra": ("Reforma tributária e reequilíbrio do contrato", (
        "tributos-bdi-obra-publica", "reajuste-repactuacao-reequilibrio-diferenca",
        "calculo-reequilibrio-economico-financeiro", "bdi-obra-publica")),
    "sondagem-spt-como-ler": ("Sondagem SPT: como ler o boletim", (
        "fundacao-de-casa-qual-escolher", "capacidade-carga-estaca", "declividade-terreno-calculo",
        "quanto-custa-construir-casa")),
    "tabela-sinapi-como-consultar": ("Tabela SINAPI: como consultar", (
        "sinapi-desonerado-nao-desonerado", "planilha-orcamentaria-obra", "curva-abc-orcamento-obra",
        "cub-custo-unitario-basico")),
    "termo-de-referencia-projeto-basico-obra": ("Termo de referência e projeto básico", (
        "projeto-basico-incompleto-obra-publica", "contratacao-integrada-semi-integrada-obra",
        "orcamento-incompleto-edital-obra-publica", "como-contratar-projetos-complementares")),
    "trelica-metodo-dos-nos": ("Treliça pelo método dos nós", (
        "momento-de-inercia-figura-composta", "calha-telhado-dimensionamento", "taxa-de-aco-concreto-armado")),
    "trinca-na-parede": ("Trinca na parede: quando preocupar", (
        "piso-ceramico-soltando", "vicio-construtivo-prazos", "vistoria-entrega-chaves-checklist", "inspecao-predial-nbr-16747")),
    "umidade-na-parede": ("Umidade na parede: causas", (
        "infiltracao-apartamento-vizinho", "piso-ceramico-soltando", "calha-telhado-dimensionamento",
        "como-avaliar-imovel-para-venda")),
    "vazao-tubulacao-calculo": ("Vazão em tubulação", (
        "dimensionamento-caixa-dagua", "calha-telhado-dimensionamento", "fossa-septica-sumidouro-dimensionamento")),
    "volume-de-concreto-calculo": ("Volume de concreto: como calcular", (
        "calculadora-de-tijolos-por-m2", "planilha-quantitativo-materiais", "fundacao-de-casa-qual-escolher",
        "traco-de-concreto", "taxa-de-aco-concreto-armado")),
    # Indexadas e já exibidas pelo Google, com um único link de entrada
    "fossa-septica-sumidouro-dimensionamento": ("Fossa séptica, filtro e sumidouro", (
        "dimensionamento-caixa-dagua", "habite-se-como-tirar", "alvara-de-construcao-como-tirar",
        "quanto-custa-construir-casa")),
    "piso-ceramico-soltando": ("Piso soltando ou estufado", (
        "vicio-construtivo-prazos", "vistoria-entrega-chaves-checklist",
        "reforma-em-condominio-sindico")),
    "calculadora-de-tijolos-por-m2": ("Calculadora de tijolos por m²", (
        "planilha-quantitativo-materiais", "planilha-orcamento-reforma-passo-a-passo", "quanto-custa-construir-casa")),
    "modelo-memorial-descritivo-obra": ("Modelo de memorial descritivo de obra", (
        "alvara-de-construcao-como-tirar", "habite-se-como-tirar", "como-contratar-projetos-complementares")),
    "diario-de-obra-excel": ("Diário de obra em Excel", (
        "cronograma-de-obra-excel", "boletim-medicao-obra-privada", "cronograma-fisico-financeiro-obra-privada")),
    "nr-1-inventario-de-riscos": ("NR-1: inventário de riscos", (
        "pgr-obrigatorio", "riscos-psicossociais-pgr-nr-1", "apr-analise-preliminar-de-risco")),
    # Reescritos e liberados em 21/12/2026 (lotes A a D)
    "administracao-local-prolongada-obra-publica": ("Administração local de obra", (
        "administracao-local-orcamento-obra-publica",
        "bdi-obra-publica",
        "mobilizacao-desmobilizacao-orcamento-obra",
    )),
    "analise-edital-obra-publica-construtora": ("Análise de edital de obra", (
        "projeto-basico-incompleto-obra-publica",
        "orcamento-incompleto-edital-obra-publica",
        "orcamento-sigiloso-licitacao-obra",
        "recurso-inabilitacao-tecnica-licitacao",
    )),
    "ata-reuniao-ordem-servico-obra-publica": ("Ordem de serviço de obra", (
        "diario-de-obra-pleito-contrato-publico",
        "gestao-contrato-obra-publica-indicadores",
        "cronograma-fisico-financeiro-obra-publica",
    )),
    "atraso-projeto-executivo-obra-publica": ("Projeto executivo na Lei 14.133", (
        "projeto-basico-incompleto-obra-publica",
        "contratacao-integrada-semi-integrada-obra",
        "termo-de-referencia-projeto-basico-obra",
    )),
    "auditoria-contrato-obra-publica-mensal": ("Boletim de medição de obra pública", (
        "prova-de-medicao-diario-de-obra-fotos",
        "criterio-de-medicao-nao-previsto-contrato",
        "medicao-por-evento-obra-publica",
        "glosa-por-qualidade-obra-publica",
    )),
    "clausula-matriz-risco-abusiva-edital": ("Impugnação ao edital de obra", (
        "matriz-de-riscos-obra-publica",
        "orcamento-incompleto-edital-obra-publica",
        "capacidade-tecnica-operacional-profissional-licitacao",
    )),
    "compensacao-acrescimo-supressao-aditivo": ("Supressão contratual: limite e conta", (
        "limite-aditivo-25-50-obra-publica",
        "aditivo-empreitada-por-preco-global",
        "lei-14133-prazos-limites-obras",
    )),
    "comunicacao-fiscal-contrato-obra-publica": ("Fiscal de contrato: funções", (
        "gestao-contrato-obra-publica-indicadores",
        "fiscal-mandou-executar-sem-aditivo",
        "diario-de-obra-pleito-contrato-publico",
    )),
    "consorcio-subcontratacao-obra-publica": ("Consórcio de empresas em licitação", (
        "capacidade-tecnica-operacional-profissional-licitacao",
        "cat-acervo-tecnico-empresa-ou-profissional",
        "contratacao-integrada-semi-integrada-obra",
    )),
    "controle-mudancas-obra-publica": ("Controle de mudanças em projetos", (
        "aditivo-empreitada-por-preco-global",
        "gestao-contrato-obra-publica-indicadores",
        "fiscal-mandou-executar-sem-aditivo",
    )),
    "curva-abc-reequilibrio-contrato": ("Curva ABC no reequilíbrio", (
        "curva-abc-orcamento-obra",
        "reforma-tributaria-reequilibrio-contrato-obra",
        "matriz-de-riscos-reequilibrio-economico-financeiro",
    )),
    "demora-decisao-administracao-contrato-obra": ("Fato da Administração e fato do príncipe", (
        "atraso-obra-culpa-administracao",
        "prorrogacao-prazo-obra-publica-documentos",
        "matriz-de-riscos-reequilibrio-economico-financeiro",
    )),
    "documentos-reequilibrio-obra-publica": ("Modelo de pedido de reequilíbrio", (
        "reajuste-repactuacao-reequilibrio-diferenca",
        "reforma-tributaria-reequilibrio-contrato-obra",
        "reequilibrio-economico-financeiro-obra-publica",
    )),
    "dosimetria-multa-contrato-administrativo": ("Infrações e sanções na Lei 14.133", (
        "defesa-processo-sancionador-contrato-publico",
        "impedimento-de-licitar-construtora",
        "resposta-notificacao-atraso-obra-publica",
    )),
    "erro-de-projeto-gera-aditivo-obra-publica": ("Erro de projeto em obra pública", (
        "projeto-basico-incompleto-obra-publica",
        "demolicao-nao-prevista-obra-publica",
        "limite-aditivo-25-50-obra-publica",
    )),
    "evento-previsivel-consequencias-incalculaveis-reequilibrio": ("Teoria da imprevisão", (
        "reajuste-repactuacao-reequilibrio-diferenca",
        "matriz-de-riscos-reequilibrio-economico-financeiro",
        "reequilibrio-economico-financeiro-obra-publica",
    )),
    "extincao-contrato-obra-publica-pelo-contratado": ("Rescisão do contrato pela empresa", (
        "rescisao-unilateral-contrato-obra-publica",
        "atraso-pagamento-contrato-publico-suspender",
        "seguro-garantia-execucao-contrato-publico",
    )),
    "interferencia-concessionaria-obra-publica-atraso": ("Interferências em obras", (
        "demolicao-nao-prevista-obra-publica",
        "matriz-de-riscos-obra-publica",
        "atraso-obra-culpa-administracao",
    )),
    "manutencao-habilitacao-contrato-publico": ("Documentos de habilitação", (
        "recurso-inabilitacao-tecnica-licitacao",
        "pagamento-contrato-publico-certidao-vencida",
        "impedimento-de-licitar-construtora",
    )),
    "mudanca-metodo-construtivo-obra-publica-aditivo": ("Mudança de método construtivo", (
        "contratacao-integrada-semi-integrada-obra",
        "aditivo-empreitada-por-preco-global",
        "composicao-propria-preco-obra-publica",
    )),
    "multa-atraso-parcial-contrato-publico": ("Multa de mora: base de cálculo", (
        "resposta-notificacao-atraso-obra-publica",
        "defesa-processo-sancionador-contrato-publico",
        "rescisao-unilateral-contrato-obra-publica",
    )),
    "ordem-paralisacao-obra-publica-custos": ("Obra pública paralisada", (
        "atraso-pagamento-contrato-publico-suspender",
        "prorrogacao-prazo-obra-publica-documentos",
        "rescisao-unilateral-contrato-obra-publica",
    )),
    "pedido-de-reequilibrio-negado": ("Pedido de reequilíbrio negado", (
        "reequilibrio-economico-financeiro-obra-publica",
        "data-base-orcamento-reajuste-obra-publica",
        "reforma-tributaria-reequilibrio-contrato-obra",
    )),
    "pedido-prorrogacao-prazo-antes-vencimento": ("Justificativa para prorrogação de prazo", (
        "prorrogacao-prazo-obra-publica-documentos",
        "atraso-obra-culpa-administracao",
        "lei-14133-prazos-limites-obras",
    )),
    "plano-recuperacao-obra-atrasada": ("Plano de recuperação de obra atrasada", (
        "cronograma-de-obra-excel",
        "cronograma-fisico-financeiro-obra-publica",
        "resposta-notificacao-atraso-obra-publica",
    )),
    "pleito-tecnico-obra-publica": ("Pleito contratual de obra", (
        "diario-de-obra-pleito-contrato-publico",
        "gestao-contrato-obra-publica-indicadores",
        "atraso-obra-culpa-administracao",
    )),
    "prazo-vigencia-prazo-execucao-contrato-obra": ("Contrato por escopo: vigência e execução", (
        "lei-14133-prazos-limites-obras",
        "prorrogacao-prazo-obra-publica-documentos",
        "termo-recebimento-provisorio-definitivo-obra",
    )),
    "reequilibrio-antes-da-prorrogacao-contrato": ("Prazo para pedir reequilíbrio", (
        "reajuste-repactuacao-reequilibrio-diferenca",
        "data-base-orcamento-reajuste-obra-publica",
        "termo-recebimento-provisorio-definitivo-obra",
    )),
    "reprogramacao-cronograma-obra-publica": ("Termo de apostilamento em obra", (
        "reajuste-repactuacao-reequilibrio-diferenca",
        "data-base-orcamento-reajuste-obra-publica",
        "cronograma-fisico-financeiro-obra-publica",
    )),
    "servico-executado-sem-termo-aditivo": ("Serviço executado sem termo aditivo", (
        "fiscal-mandou-executar-sem-aditivo",
        "aditivo-empreitada-por-preco-global",
        "demolicao-nao-prevista-obra-publica",
    )),
    "servico-nao-previsto-na-planilha-obra-publica": ("Justificativa técnica de aditivo", (
        "limite-aditivo-25-50-obra-publica",
        "sinapi-ou-sicro-obra-publica",
        "demolicao-nao-prevista-obra-publica",
    )),
    "subcontratacao-obra-publica-autorizacao": ("Subcontratação na Lei 14.133", (
        "cat-acervo-tecnico-empresa-ou-profissional",
        "capacidade-tecnica-operacional-profissional-licitacao",
        "termo-de-referencia-projeto-basico-obra",
    )),
    "troca-responsavel-tecnico-contrato-publico": ("Substituição de responsável técnico", (
        "art-crea-o-que-e",
        "cat-acervo-tecnico-empresa-ou-profissional",
        "capacidade-tecnica-operacional-profissional-licitacao",
    )),
    "visita-tecnica-licitacao-obra-publica": ("Visita técnica em licitação", (
        "projeto-basico-incompleto-obra-publica",
        "garantia-proposta-licitacao-obra",
        "recurso-inabilitacao-tecnica-licitacao",
    )),
    # Lote de 22/12/2026 (Ubersuggest e vidIQ)
    "ltcat-o-que-e": ("LTCAT: o que é e validade", (
        "nr-15-insalubridade", "nr-1-inventario-de-riscos", "pgr-obrigatorio",
        "quesitos-pericia-insalubridade-periculosidade")),
    "nr-16-periculosidade": ("Periculosidade: quem tem direito", (
        "nr-15-insalubridade", "quesitos-pericia-insalubridade-periculosidade", "ltcat-o-que-e",
        "impugnacao-laudo-pericial-engenharia")),
    "avcb-clcb-o-que-e": ("AVCB e CLCB: diferença e validade", (
        "habite-se-como-tirar", "alvara-de-construcao-como-tirar", "inspecao-predial-nbr-16747",
        "plano-manutencao-predial-nbr-5674")),
    "hidrante-de-incendio": ("Hidrante: pressão e reserva", (
        "dimensionamento-caixa-dagua", "inspecao-predial-nbr-16747", "plano-manutencao-predial-nbr-5674")),
    "laudo-spda": ("Laudo de SPDA: o que exigir", (
        "aterramento-eletrico-tn-tt", "inspecao-predial-nbr-16747", "plano-manutencao-predial-nbr-5674",
        "laudo-tecnico-engenharia")),
    "nbr-9050-acessibilidade": ("NBR 9050: rampa e banheiro", (
        "habite-se-como-tirar", "alvara-de-construcao-como-tirar", "declividade-terreno-calculo")),
    "tipos-de-laje": ("Tipos de laje comparados", (
        "como-ler-projeto-estrutural", "taxa-de-aco-concreto-armado", "traco-de-concreto", "trinca-na-parede")),
    "laje-nervurada": ("Laje nervurada: vão e medidas", (
        "como-ler-projeto-estrutural", "taxa-de-aco-concreto-armado", "momento-de-inercia-figura-composta")),
    "sapata-de-fundacao": ("Sapata: tipos e cálculo", (
        "fundacao-de-casa-qual-escolher", "radier-o-que-e", "capacidade-carga-estaca", "trinca-na-parede")),
    "junta-de-dilatacao": ("Junta de dilatação: distância", (
        "trinca-na-parede", "como-ler-projeto-estrutural", "taxa-de-aco-concreto-armado")),
    "projeto-as-built": ("Projeto as built: o que deve conter", (
        "habite-se-como-tirar", "termo-recebimento-provisorio-definitivo-obra", "vistoria-entrega-chaves-checklist")),
    # Lote de 28/12/2026 (Ubersuggest)
    "steel-frame": ("Steel frame: preço e comparação", (
        "quanto-custa-construir-casa", "cub-custo-unitario-basico", "fundacao-de-casa-qual-escolher",
        "radier-o-que-e", "tipos-de-laje")),
    "alvenaria-estrutural": ("Alvenaria estrutural: o que pode cortar", (
        "trinca-na-parede", "reforma-em-condominio-sindico", "junta-de-dilatacao",
        "sapata-de-fundacao", "radier-o-que-e")),
    "planta-de-casa": ("Planta de casa: teste no seu lote", (
        "alvara-de-construcao-como-tirar", "quanto-custa-construir-casa",
        "fundacao-de-casa-qual-escolher", "como-ler-projeto-estrutural")),
    "retrofit-predial": ("Retrofit: o que conferir no prédio", (
        "inspecao-predial-nbr-16747", "projeto-as-built", "nbr-9050-acessibilidade",
        "avcb-clcb-o-que-e", "inspecao-predial-e-obrigatoria")),
    "nr-12-maquinas-e-equipamentos": ("NR-12: o que conferir na máquina", (
        "nr-1-inventario-de-riscos", "pgr-obrigatorio", "apr-analise-preliminar-de-risco",
        "nr-16-periculosidade", "mei-pequena-empresa-precisa-de-pgr")),
    "nr-10-instalacoes-eletricas": ("NR-10: prontuário e regra de 2027", (
        "laudo-spda", "aterramento-eletrico-tn-tt", "como-dimensionar-disjuntor",
        "planilha-demanda-eletrica-residencial", "recarga-veiculo-eletrico-condominio")),
    "nr-17-ergonomia": ("NR-17: quando a AET é exigida", (
        "nr-1-inventario-de-riscos", "riscos-psicossociais-pgr-nr-1",
        "mei-pequena-empresa-precisa-de-pgr", "pgr-obrigatorio")),
    "nr-33-espaco-confinado": ("NR-33: o que é espaço confinado", (
        "apr-analise-preliminar-de-risco", "nr-35-zona-livre-de-queda", "pgr-construcao-civil-nr-18",
        "nr-18-guarda-corpo", "dimensionamento-caixa-dagua")),
    "cno-cadastro-nacional-de-obras": ("CNO: inscrição e INSS da obra", (
        "art-crea-o-que-e", "como-contratar-projetos-complementares", "cub-custo-unitario-basico")),
    "usucapiao-planta-e-memorial-descritivo": ("Usucapião: planta e memorial", (
        "georreferenciamento-de-imovel", "modelo-memorial-descritivo-obra",
        "modelo-laudo-avaliacao-imovel", "como-avaliar-imovel-para-venda")),
    "pncp-lei-14133": ("PNCP e Lei 14.133: como usar", (
        "lei-14133-prazos-limites-obras", "analise-edital-obra-publica-construtora",
        "garantia-proposta-licitacao-obra", "visita-tecnica-licitacao-obra-publica",
        "orcamento-sigiloso-licitacao-obra")),
}


def links_for(slug: str) -> list[tuple[str, str]]:
    """Links (endereço, texto) que o guia `slug` deve levar aos destinos do mapa."""
    return [(f"/conteudos/{target}/", label) for target, (label, sources) in TARGETS.items() if slug in sources]


def merge(slug: str, aside: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Cartão "Veja também" do gerador, sem repetir endereço já presente."""
    present = {href for href, _ in aside}
    return [*aside, *((href, label) for href, label in links_for(slug) if href not in present)]


def apply(html: str, slug: str) -> str:
    """Cria ou refaz o cartão nos artigos que não vêm do gerador de guias."""
    links = links_for(slug)
    html = CARD_RE.sub("", html)
    if not links:
        return html
    start = html.find('<aside class="article-aside"')
    end = html.find("</aside>", start)
    if start < 0 or end < 0:
        raise ValueError(f"related_guide_links_aside_missing:{slug}")
    rest = html[:end].rstrip()
    # Um endereço que a lateral já traz não é repetido.
    links = [item for item in links if f'href="{item[0]}"' not in html[start:end]]
    if not links:
        return html
    anchors = "".join(f'<a href="{href}">{label}</a>' for href, label in links)
    tail = html[len(rest):end]
    return (
        f'{rest}<div class="aside-card aside-compact" data-related-guides="1">'
        f"<strong>Veja também</strong>{anchors}</div>{tail}{html[end:]}"
    )


def generated_slugs() -> set[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from publish_search_gap_guides import GUIDES

    return {g["slug"] for g in GUIDES}


def check(root: Path = ROOT, write: bool = False) -> dict:
    changed: list[str] = []
    errors: list[str] = []
    generated = generated_slugs()
    sources = sorted({slug for _, origins in TARGETS.values() for slug in origins})
    for target, (_, origins) in TARGETS.items():
        page = root / "conteudos" / target / "index.html"
        if not page.is_file() or 'content="noindex' in page.read_text(encoding="utf-8"):
            errors.append(f"target_not_indexable:{target}")
        if target in origins or len(origins) != len(set(origins)) or len(origins) < 3:
            errors.append(f"invalid_sources:{target}")
    for slug in sources:
        if len(links_for(slug)) > MAX_LINKS:
            errors.append(f"too_many_links:{slug}")
        page = root / "conteudos" / slug / "index.html"
        if not page.is_file():
            errors.append(f"missing_source:{slug}")
            continue
        text = page.read_text(encoding="utf-8")
        if slug in generated:
            missing = [href for href, _ in links_for(slug) if f'<a href="{href}">' not in text]
            if missing and not write:
                changed.append(slug)
            continue
        updated = apply(text, slug)
        if updated != text:
            changed.append(slug)
            if write:
                page.write_text(updated, encoding="utf-8")
    return {"ok": not errors and (write or not changed), "sources": len(sources), "targets": len(TARGETS),
            "changed": changed, "errors": errors}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = check(write=parser.parse_args(argv).write)
    print(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
