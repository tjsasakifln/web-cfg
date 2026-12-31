"""Text, tables and figures of the fictitious valuation report.

report_html(r) is the guide version. report_html(r, full=True) is the PDF, which adds
the sample sheets, the model spreadsheet and matrices, symbols and the signature page.
Requirements follow NBR 14653-1:2019 (item 9) and NBR 14653-2:2011 (items 7 to 10, Annex A).
"""
from __future__ import annotations

from itertools import count
import math

import valuation_report_figures as figures
from valuation_report_analysis import correlation

PHOTO = "/assets/avaliacao-imobiliaria/laudo-exemplo-foto-{}.jpg"
NAMES = ("Constante", "Área privativa, ln(m²)", "Padrão alto (0 ou 1)", "Distância ao centro (km)", "Preço pedido (0 ou 1)")
SHORT = ("área", "padrão", "distância", "tipo de preço")
ROMAN = {0: "não alcançado", 1: "I", 2: "II", 3: "III"}
DASH = "\u2013"


def num(value, places=2):
    text = f"{value:,.{places}f}"
    return text.replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "\u2212")


def brl(value, places=0): return "R$\u00a0" + num(value, places)
def pct(value, places=1): return num(value * 100, places) + "%"
def signed_pct(value): return ("+" if value > 0 else "") + pct(value)
def probability(value): return "menor que 0,01%" if value < 0.0001 else pct(value, 2)
def average(rows, key): return sum(r[key] for r in rows) / len(rows)


def table(caption, head, rows, kind=""):
    kind = kind or ("table-short" if len(head) == 2 else "")
    out = [f'<div class="table-scroll"><table{f" class={chr(34)}{kind}{chr(34)}" if kind else ""}><caption>{caption}</caption><thead><tr>', *(f'<th scope="col">{h}</th>' for h in head), "</tr></thead><tbody>"]
    for row in rows:
        out.append(f'<tr><th scope="row">{row[0]}</th>' + "".join(f"<td>{c}</td>" for c in row[1:]) + "</tr>")
    return "".join(out) + "</tbody></table></div>"


def group_mean(r, key, value):
    picked = [p for s, p in zip(r["data"]["sample"], r["observed"]) if s[key] == value]
    return len(picked), brl(sum(picked) / len(picked))


# Table 1 of NBR 14653-2:2011: what each grade asks for, in our own words.
GRADES = (
    ("Imóvel avaliado", "Todas as características analisadas", "Características usadas no modelo", "Situação hipotética"),
    ("Quantidade de dados", "6 × (k + 1)", "4 × (k + 1)", "3 × (k + 1)"),
    ("Identificação da amostra", "Tudo o que foi analisado, com foto e vistoria do autor no local", "Tudo o que foi analisado", "O que entrou no modelo"),
    ("Extrapolação", "Nenhuma", "Uma variável, até o dobro do maior dado ou metade do menor, com efeito de até 15% no valor", "Mesmos limites de medida, com efeito de até 20% no valor"),
    ("Significância de cada variável", "Até 10%", "Até 20%", "Até 30%"),
    ("Significância do modelo", "Até 1%", "Até 2%", "Até 5%"))


def report_html(r, level=3, image=str, full=False):
    d, m, a = r["data"], r["model"], r["analysis"]; p, sample, b = d["property"], d["sample"], m["b"]
    n, k = m["n"], m["k"]; figure_number = count(1)
    h = lambda text: f"<h{level}>{text}</h{level}>"
    sub = lambda text: f"<h{level + 1}>{text}</h{level + 1}>"
    para = lambda text: f"<p>{text}</p>"
    fig = lambda title, picture, caption: figures.figure(next(figure_number), title, picture, caption)
    pair = lambda *items: '<div class="laudo-par">' + "".join(items) + "</div>"
    coefficient = lambda i: num(r["shown"][i], 6)
    signed = lambda i: ("+ " if b[i] >= 0 else "\u2212 ") + num(abs(r["shown"][i]), 6)
    x = r["target"]; ones = [1, *x]
    corr, i, j = r["max_correlation"]; std_max = max(map(abs, r["std"])); top = a["top"] + 1
    closed = [s for s in sample if not s["offer"]]
    worst = max(m["p"][1:])

    out = [
        h("1. Resumo da avaliação"),
        table("Resultado do exemplo fictício", ["Item", "Resposta"], [
            ("Imóvel", f'{p["kind"]}, {num(p["area_m2"], 0)} m² de área privativa'), ("Endereço", p["address"]), ("Solicitante", d["client"]),
            ("Objetivo", d["objective"]), ("Finalidade", d["purpose"]), ("Data-base", d["reference_date"]),
            ("Método", "Comparativo direto de dados de mercado, com regressão linear"), ("Amostra", f"{n} apartamentos"),
            ("Valor de mercado", f'<strong>{brl(r["value"])}</strong>'),
            ("Intervalo de confiança de 80%", f'{brl(r["low_total"])} a {brl(r["high_total"])}'),
            ("Fundamentação", f'Grau {ROMAN[r["grade"]]}, com {r["points"]} pontos'), ("Precisão", f'Grau {ROMAN[r["precision"]]}')]),

        h("2. Contratação e normas"),
        table("O que foi combinado", ["Item", "Definição"], d["engagement"]),
        table("Normas seguidas", ["Norma", "Uso neste laudo"], d["standards"]),

        h("3. Pressupostos, ressalvas e condições limitantes"),
        table("Condições em que o valor é válido", ["Tipo", "Condição"], d["assumptions"]),

        h("4. Documentos"), para(p["documents"]),
        table("Documentos analisados", ["Documento", "Origem", "O que foi conferido"], p["document_table"]),

        h("5. Vistoria e descrição do imóvel"),
        para(f'Visita fictícia em {d["inspection_date"]}, com acesso a todos os ambientes. {p["description"]}'),
        "<ul>" + "".join(f"<li>{t}</li>" for t in p["inspection"]) + "</ul>",
        table("Região", ["Item", "Situação"], p["region"]), table("Terreno", ["Item", "Situação"], p["land"]),
        table("Prédio", ["Item", "Situação"], p["building"]), table("Apartamento", ["Item", "Informação"], p["characteristics"]),
        table("Falhas aparentes e efeito no valor", ["Item observado", "Local", "Situação", "Efeito"], p["findings"]),
        para("A planta, os ambientes e as fotos estão nos anexos B e C."),

        h("6. Diagnóstico do mercado"),
        table("Mercado na data-base", ["Aspecto", "Análise"], [(t, v.format(low=min(s["exposure_days"] for s in closed), high=max(s["exposure_days"] for s in closed))) for t, v in d["market"]]),
        table("Preço médio por m² na amostra", ["Grupo", "Dados", "Preço médio"],
              [(label, *group_mean(r, key, value)) for label, key, value in (("Negócios fechados", "offer", 0), ("Preços pedidos", "offer", 1), ("Padrão alto", "finish_high", 1), ("Padrão médio", "finish_high", 0))]),
        para("São médias simples, em que o efeito das outras características ainda está misturado. O modelo do item 9 faz a separação."),

        h("7. Escolha do método"),
        table("Métodos analisados", ["Método", "Decisão", "Motivo"], d["methods"]),
        para("O tratamento foi feito por regressão linear, que mede o efeito de cada característica ao mesmo tempo e permite testar o resultado."),

        h("8. Pesquisa e amostra"),
        table("Planejamento da pesquisa", ["Item", "Definição"], d["research"]), table("Origem dos dados", ["Dados", "Fonte", "Coleta"], d["sources"]),
        table("Dados usados", ["Dado", "Área (m²)", "Padrão", "Distância (km)", "Tipo de preço", "Preço total", "R$/m²"],
              [(q, num(s["area_m2"], 0), "Alto" if s["finish_high"] else "Médio", num(s["distance_km"], 1), "Pedido" if s["offer"] else "Fechado", brl(s["price"]), num(o, 0))
               for q, (s, o) in enumerate(zip(sample, r["observed"]), 1)], "long"),
        para(f'O endereço, a fonte, os dormitórios, o andar e a idade de cada dado estão no anexo D{"" if full else " do PDF"}.'),
        table("Limites da amostra e posição do imóvel avaliado", ["Característica", "Menor", "Média", "Maior", "Imóvel avaliado"], [
            (label, num(min(s[key] for s in sample), places), num(average(sample, key), places), num(max(s[key] for s in sample), places), num(p[key], places))
            for label, key, places in (("Área privativa (m²)", "area_m2", 0), ("Distância ao centro (km)", "distance_km", 1), ("Idade (anos)", "age", 0))]
              + [("Preço por m²", brl(min(r["observed"])), brl(sum(r["observed"]) / n), brl(max(r["observed"])), brl(r["centre"]) + " (estimado)")]),
        para("O imóvel está dentro dos limites da amostra em todas as características. Não houve extrapolação."),
        sub("Distribuição dos dados"),
        pair(fig("Dados por faixa de área", figures.frequency([s["area_m2"] for s in sample], [50, 60, 70, 80, 90, 100, 110, 120], "Área privativa, m²", 0, "Histograma: quantidade de dados por faixa de área"), "A faixa de 80 a 90 m² contém o imóvel avaliado. Não há dado entre 90 e 100 m²."),
             fig("Dados por faixa de distância", figures.frequency([s["distance_km"] for s in sample], [.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], "Distância ao centro, km", 1, "Histograma: quantidade de dados por faixa de distância"), "A faixa de 1,0 a 1,5 km contém o imóvel avaliado.")),
        pair(fig("Preço por m² e área", figures.price_by(r, "area_m2", [50, 60, 70, 80, 90, 100, 110, 120], "Área privativa, m²", 0, "Gráfico de pontos: preço por metro quadrado e área"), "Preços observados, sem ajuste."),
             fig("Preço por m² e distância", figures.price_by(r, "distance_km", [.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], "Distância ao centro, km", 1, "Gráfico de pontos: preço por metro quadrado e distância"), "Preços observados, sem ajuste.")),
        table("Dados por padrão e tipo de preço", ["Variável", "Dados com valor 1", "Dados com valor 0", "Mínimo da norma"], [
            ("Padrão alto", sum(s["finish_high"] for s in sample), sum(not s["finish_high"] for s in sample), "3 em cada grupo"), ("Preço pedido", sum(s["offer"] for s in sample), len(closed), "3 em cada grupo")]),

        h("9. Modelo estatístico"),
        table("Variáveis do modelo", ["Variável", "Como foi definida", "Efeito esperado", "Efeito encontrado"],
              [(v["name"], v["definition"], v["expected"], "Aumenta" if b[q] > 0 else "Reduz") for q, v in enumerate(d["variables"], 1)]),
        para("A variável explicada é o preço por m². Para cada variável, a hipótese inicial é de que ela não afeta o preço. A significância mostra se os dados permitem rejeitar essa hipótese."),
        table("Formas de equação testadas", ["Preço", "Área", "Distância", "R² em R$/m²", "Pior significância", "Valor do imóvel"],
              [(*f["form"], num(f["r2"], 3), pct(f["worst"], 2), brl(f["value"])) for f in a["forms"]]),
        para(f'Foi adotada a quarta forma, com ln no preço e na área. Ela dá o efeito de cada característica em porcentagem e tem ajuste próximo ao das demais. Entre as seis formas, o valor varia de {brl(min(f["value"] for f in a["forms"]))} a {brl(max(f["value"] for f in a["forms"]))}.'),
        pair(fig("Preço e área na escala da equação", figures.transformed(r, 0, [3.9, 4.1, 4.3, 4.5, 4.7, 4.9], "ln(área)", 1, "Gráfico de pontos: ln do preço por metro quadrado e ln da área"), "Os pontos seguem uma tendência de queda, sem curva definida."),
             fig("Preço e distância na escala da equação", figures.transformed(r, 2, [.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], "Distância ao centro, km", 1, "Gráfico de pontos: ln do preço por metro quadrado e distância"), "Os pontos seguem uma tendência de queda, sem curva definida.")),
        sub("Equação adotada"),
        f'<p class="laudo-formula">ln(R$/m²) = {coefficient(0)} {signed(1)} × ln(área) {signed(2)} × padrão alto {signed(3)} × distância {signed(4)} × preço pedido</p>',
        para("A mesma equação, com o preço por m² na forma direta:"),
        f'<p class="laudo-formula">R$/m² = {num(math.exp(r["shown"][0]), 2)} × área<sup>{num(r["shown"][1], 6)}</sup> × {num(math.exp(b[2]), 4)}<sup>padrão alto</sup> × {num(math.exp(b[3]), 4)}<sup>distância</sup> × {num(math.exp(b[4]), 4)}<sup>preço pedido</sup></p>',
        table("Resultado da regressão", ["Variável", "Coeficiente", "Erro padrão", "t", "Significância bicaudal"],
              [(NAMES[q], num(b[q], 4), num(m["se"][q], 4), num(m["t"][q], 2), probability(m["p"][q])) for q in range(5)]),
        table("Qualidade do ajuste", ["Medida", "Resultado"], [
            ("Dados, variáveis e graus de liberdade", f'{n}, {k} e {m["df"]}'), ("Coeficiente de determinação (R²)", num(m["r2"], 3)), ("R² ajustado", num(m["r2adj"], 3)),
            ("Estatística F e significância", f'{num(m["f"], 2)} e {probability(m["pf"])}'), ("Erro padrão da regressão", num(m["s"], 4))]),
        table("Análise de variância", ["Fonte", "Soma dos quadrados", "Graus de liberdade", "Quadrado médio", "F"], [
            ("Regressão", num(m["sst"] - m["sse"], 4), k, num((m["sst"] - m["sse"]) / k, 4), num(m["f"], 2)),
            ("Resíduos", num(m["sse"], 4), m["df"], num(m["sse"] / m["df"], 4), DASH), ("Total", num(m["sst"], 4), n - 1, DASH, DASH)]),
        sub("Coerência com o mercado"),
        table("Efeito de cada característica no preço por m²", ["Mudança, com o resto igual", "Efeito no preço por m²"], [
            (label, signed_pct(math.exp(v) - 1)) for label, v in (
                ("Área 10% maior", b[1] * math.log(1.1)), ("Padrão alto em vez de médio", b[2]), ("1 km mais longe do centro", b[3]), ("Preço pedido em vez de fechado", b[4]))]),
        table("Elasticidade no ponto do imóvel avaliado", ["Variável", "Elasticidade", "Leitura"], [
            ("Área", num(a["elasticity_area"], 3), f'Área 1% maior reduz o preço por m² em {num(-a["elasticity_area"], 2)}%. O preço total sobe {num(1 + a["elasticity_area"], 2)}%'),
            ("Distância ao centro", num(a["elasticity_distance"], 3), f'Distância 1% maior reduz o preço por m² em {num(-a["elasticity_distance"], 2)}%')]),
        para("Os quatro efeitos têm o sentido esperado: o m² vale menos em apartamentos maiores e mais distantes, e vale mais em padrão alto e em preço pedido."),
        pair(fig("Efeito da área no preço por m²", figures.area_effect(r), CURVE), fig("Efeito da distância ao centro no preço por m²", figures.distance_effect(r), CURVE)),
        table("Características testadas e deixadas de fora", ["Característica", "Significância ao entrar no modelo", "Decisão"],
              [(label, pct(a["tried"][key]["p"][5]), "Fora: acima de 10%") for label, key in (("Dormitórios", "bedrooms"), ("Idade", "age"), ("Andar", "floor"), ("Época do negócio, em meses até a data-base", "month"))]
              + [("Vagas e conservação", "Sem teste", "Iguais em toda a amostra e no imóvel")]),
        para(d["homogeneity"]),
        table("Efeitos combinados testados", ["Combinação", "Significância ao entrar no modelo", "Decisão"],
              [(f"{SHORT[q[0]]} e {SHORT[q[1]]}".capitalize(), pct(f["p"][5]), "Fora: acima de 10%") for q, f in a["crossed"].items()]),
        para(f'A combinação de {SHORT[a["closest"][0]]} e {SHORT[a["closest"][1]]} ficou perto do limite. Só um dado reúne padrão médio e negócio fechado, o que não basta para medir esse efeito. Com ela, o valor seria {brl(a["combined"])}, diferença de {signed_pct(a["combined"] / r["total"] - 1)}.'),

        h("10. Verificação do modelo"),
        table("Pressupostos da regressão", ["Pressuposto", "Verificação", "Resultado"], [
            ("Quantidade de dados", f"Mínimo de 3 × (k + 1) = {3 * (k + 1)} dados", f"Atendido: {n} dados"),
            ("Resíduos próximos da curva normal", f'Jarque-Bera = {num(a["jb"][0], 2)}; significância {pct(a["jb"][1])}', "Atendido: acima de 10%"),
            ("Variância constante", f'White, forma reduzida: LM = {num(a["white"][0], 2)}; significância {pct(a["white"][1])}. Park, pela área: {pct(a["park"])}. Breusch-Pagan, pelo preço estimado: {pct(r["bp_p"])}', "Atendido: acima de 10% nos três testes"),
            ("Resíduos independentes", f'Durbin-Watson, com os dados em ordem de preço estimado: {num(r["dw"], 2)}', "Perto de 2, sem sinal de dependência"),
            ("Variáveis pouco correlacionadas, duas a duas", f'Maior correlação entre duas variáveis: {num(corr, 2)}, entre {SHORT[i]} e {SHORT[j]}', "Atendido: abaixo de 0,80"),
            ("Variáveis pouco correlacionadas, em conjunto", f'Maior R² de uma variável explicada pelas outras: {num(max(a["auxiliary"]), 3)}', "Sem dependência forte"),
            ("Dados atípicos", f'Maior resíduo padronizado: {num(std_max, 2)}. Ajustado pelo peso h: {num(abs(a["adjusted"][a["farthest"]]), 2)}, no dado {a["farthest"] + 1}', f'O dado {a["farthest"] + 1} é o mais distante. Foi conferido e mantido'),
            ("Dados influentes", f'Maior distância de Cook: {num(max(r["cook"]), 3)}, no dado {top}', "Abaixo de 1, referência usual")]),
        table("Resíduos comparados à curva normal", ["Faixa de resíduo padronizado", "Na amostra", "Na curva normal"], [(f"De \u2212{z} a {z}", pct(v, 0), e) for z, v, e in zip(("1", "1,64", "1,96"), r["within"], ("68%", "90%", "95%"))]),
        pair(fig("Preço observado e preço estimado", figures.adherence(r), "Quanto mais perto da linha, menor a diferença entre o preço da amostra e o do modelo."),
             fig("Resíduos e preço estimado", figures.residuals(r), "Os pontos se espalham em volta de zero, sem formar curva ou funil.")),
        pair(fig("Resíduos e área", figures.residuals_by(r, "area_m2", [50, 60, 70, 80, 90, 100, 110, 120], "Área privativa, m²", 0, "Gráfico de pontos: resíduos padronizados e área"), "Sem padrão definido."),
             fig("Resíduos e distância", figures.residuals_by(r, "distance_km", [.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], "Distância ao centro, km", 1, "Gráfico de pontos: resíduos padronizados e distância"), "Sem padrão definido.")),
        pair(fig("Distribuição dos resíduos", figures.histogram(r), "A linha é a curva normal esperada para 24 dados."),
             fig("Resíduos em ordem e curva normal", figures.quantiles(r), "Pontos próximos da linha indicam distribuição próxima da normal.")),
        fig("Influência de cada dado", figures.cook(r), f'O dado {top} tem a maior influência. Foi conferido e mantido. Sem ele, o valor seria {brl(a["without"])}, diferença de {signed_pct(a["without"] / r["total"] - 1)}, e a significância da área iria a {pct(a["without_p"][1])}, dentro do limite do grau II.'),
        sub("Validação"),
        para("Cada dado foi retirado, o modelo foi refeito com os outros 23 e o preço do dado retirado foi estimado."),
        table("Resultado da validação", ["Medida", "Resultado"], [("Erro médio, sem considerar o sinal", pct(a["mean_error"])), ("Maior erro", pct(a["max_error"])), ("Dados com erro de até 10%", f'{a["within_10"]} de {n}')]),

        h("11. Cálculo do valor"),
        table("Características do imóvel na equação", ["Variável", "Valor", "Na equação"], [
            ("Área privativa", f'{num(p["area_m2"], 0)} m²', num(x[0], 6)), ("Padrão", "Alto", x[1]), ("Distância ao centro", f"{num(x[2], 1)} km", num(x[2], 1)), ("Tipo de preço", "Fechado", 0)]),
        "<ol>",
        f'<li>ln(R$/m²) = {coefficient(0)} {signed(1)} × {num(x[0], 6)} {signed(2)} × {x[1]} {signed(3)} × {num(x[2], 1)} {signed(4)} × 0 = {num(r["log_value"], 6)}</li>',
        f'<li>Preço por m² = e<sup>{num(r["log_value"], 6)}</sup> = {brl(r["centre"], 2)}</li>',
        f'<li>Meia largura do intervalo de confiança, em ln = t × s × raiz de h = {num(r["t_critical"], 3)} × {num(m["s"], 4)} × raiz de {num(a["target_leverage"], 4)} = {num(r["t_critical"] * m["s"] * math.sqrt(a["target_leverage"]), 4)}</li>',
        f'<li>Intervalo de confiança de 80%: {brl(r["low"], 2)} a {brl(r["high"], 2)} por m²</li>',
        f'<li>Valor total = {num(p["area_m2"], 0)} m² × {brl(r["centre"], 2)} = {brl(r["total"], 2)}</li>',
        f'<li>Valor arredondado = {brl(r["value"])}, diferença de {pct(abs(r["value"] / r["total"] - 1), 2)}. A norma admite até 1%</li>', "</ol>",
        table("Faixas em torno do valor calculado", ["Faixa", "De", "Até", "O que indica"], [
            ("Intervalo de confiança de 80%", brl(r["low_total"]), brl(r["high_total"]), "Onde deve estar o valor central de imóveis iguais"),
            ("Intervalo de predição de 80%", *map(brl, r["single"]), "Onde deve estar o preço de uma venda isolada"),
            ("Campo de arbítrio de 15%", brl(r["total"] * .85), brl(r["total"] * 1.15), "Até onde o avaliador pode ajustar o valor, com justificativa"),
            ("Valores admissíveis", brl(max(r["low_total"], r["total"] * .85)), brl(min(r["high_total"], r["total"] * 1.15)), "Parte comum ao intervalo de confiança e ao campo de arbítrio")]),
        fig("Faixas de valor", figures.ranges([("Intervalo de confiança de 80%", r["low_total"], r["high_total"]), ("Intervalo de predição de 80%", *r["single"]), ("Campo de arbítrio de 15%", r["total"] * .85, r["total"] * 1.15)], r["total"]), "A linha tracejada marca a estimativa central."),
        para("Foi adotada a estimativa central. O campo de arbítrio não foi usado, porque nenhuma característica relevante do imóvel ficou sem representação no modelo ou na amostra."),

        h("12. Graus de fundamentação e precisão"),
        para("São os graus que esta conta alcançaria se os dados fossem reais e estivessem conferidos."),
        table(f"O que a norma pede em cada grau, com k = {k} variáveis", ["Item", "Grau III", "Grau II", "Grau I"], GRADES),
        table("Pontos de fundamentação", ["Item", "Grau", "Pontos", "Situação neste exemplo"], [(t, ROMAN[g], g, why) for t, g, why in r["items"]] + [("Total", ROMAN[r["grade"]], r["points"], "Ver tabela abaixo")]),
        table("Grau alcançado", ["Exigência", "Grau III", "Grau II", "Neste exemplo"], [
            ("Pontos mínimos", 16, 10, r["points"]),
            ("Quantidade de dados, extrapolação e os dois testes de significância", "Todos no grau III", "Todos no grau II ou III", f'Quantidade no grau {ROMAN[r["items"][1][1]]}; demais no grau III'),
            ("Outros itens", "Grau II ou III", "Grau I ou acima", "Graus III e II")]),
        para(f'Resultado: <strong>grau {ROMAN[r["grade"]]} de fundamentação</strong>. Os pontos bastariam para o grau III, mas ele exige {6 * (k + 1)} dados, e a amostra tem {n}.'),
        table("Grau de precisão", ["Grau", "Largura máxima do intervalo de confiança de 80%"], [("III", "30% do valor central"), ("II", "40% do valor central"), ("I", "50% do valor central"), ("Neste exemplo", pct(r["amplitude"]))]),
        para(f'Resultado: <strong>grau {ROMAN[r["precision"]]} de precisão</strong>.'),

        h("13. Conclusão"),
        para(f'O valor de mercado do imóvel fictício, na data-base de {d["reference_date"]}, é de <strong>{brl(r["value"])}</strong>, para venda à vista e livre de ônus. Neste exemplo, a conta corresponde ao grau {ROMAN[r["grade"]]} de fundamentação e ao grau {ROMAN[r["precision"]]} de precisão.'),
        para(f'Município Fictício, {d["issue_date"]}.'),

        h("14. Onde cada exigência da norma é atendida"),
        table("Conteúdo do laudo completo", ["Exigência", "NBR 14653-1, item 9", "NBR 14653-2, item 10.1", "Onde está"], [
            ("Solicitante", "a", "a", "Itens 1 e 2"), ("Objetivo", "b", "c", "Item 1"), ("Finalidade", "c", "b", "Item 1"),
            ("Identificação e descrição do imóvel", "d", "e", "Item 5; anexos A, B e C"), ("Documentação", "e", DASH, "Item 4"),
            ("Pressupostos, ressalvas e limites", "f", "d", "Item 3"), ("Diagnóstico do mercado", DASH, "f", "Item 6"),
            ("Dados utilizados", "g", "i", "Item 8; anexo D"), ("Descrição das variáveis e critérios", DASH, "j", "Item 9"),
            ("Memória de cálculo", "h", "k", "Itens 9 a 11; anexo E"), ("Método e justificativa", "i", "g", "Item 7"),
            ("Gráfico de preços observados e estimados", DASH, "k", "Item 10"), ("Especificação da avaliação", "j", "h", "Item 12"),
            ("Resultado e data de referência", "k", "l", "Itens 1 e 13"), ("Qualificação e assinatura", "l", "m", "Item 15 e anexo G. Vazios no exemplo"),
            ("Local e data do laudo", "m", DASH, "Item 13")]),
        table("Requisitos do modelo de regressão", ["Requisito", "NBR 14653-2", "Onde está"], [
            ("Planejamento da pesquisa e fontes", "8.2.1.1 e 8.2.1.3", "Item 8"), ("Resumo gráfico das variáveis", "8.2.1.4.1", "Item 8"),
            ("Quantidade mínima e equilíbrio dos dados", "A.2, a e b", "Itens 8 e 10"), ("Hipóteses sobre as variáveis", "A.1.4", "Item 9"),
            ("Variáveis relevantes, irrelevantes e combinadas", "A.2, f", "Item 9"), ("Linearidade e formas da equação", "A.2.1.1", "Itens 8 e 9"),
            ("Normalidade", "A.2.1.2", "Item 10"), ("Variância constante", "A.2.1.3", "Item 10"), ("Independência dos resíduos", "A.2.1.4", "Item 10"),
            ("Correlação entre variáveis", "A.2.1.5", "Item 10; anexo E"), ("Dados atípicos e influentes", "A.2.1.6", "Item 10"), ("Resíduos comparados a cada variável", "A.2, h", "Item 10"),
            ("Testes de significância", "A.3", "Itens 9 e 10"), ("Poder de explicação", "A.4", "Item 9"), ("Preço na forma direta", "A.9", "Item 9"),
            ("Coerência e elasticidades", "9.2.1.5", "Item 9"), ("Campo de arbítrio e valores admissíveis", "8.2.1.5 e A.10", "Item 11"),
            ("Graus de fundamentação e precisão", "9.2", "Item 12"), ("Símbolos e unidades", "4", "Anexo F")]),

        h("15. Responsabilidade técnica"),
        para("No laudo contratado, esta parte traz o nome, a qualificação, o registro e a assinatura do engenheiro responsável, com o número da ART. Neste exemplo fictício os campos ficam vazios."),
    ]
    rooms = p["rooms"]; area = lambda q: q["box"][2] * q["box"][3]
    photos = "".join(f'<figure><img src="{image(PHOTO.format(name))}" alt="{label}" width="800" height="600" loading="lazy" decoding="async"/><figcaption>Foto {q}. {label}.</figcaption></figure>' for q, (name, label) in enumerate(d["photos"], 1))
    out += [
        h("Anexo A. Localização do imóvel e dos dados"),
        fig("Croqui de localização", figures.location(r), "A letra A marca o imóvel avaliado. Os números são os dados da amostra. A distância ao centro é a usada no cálculo; a direção é esquemática."),
        h("Anexo B. Planta e ambientes"),
        fig("Planta esquemática", figures.floor_plan(rooms), "Áreas medidas até o eixo das paredes. As aberturas em branco são portas; os traços azuis são janelas."),
        table("Ambientes vistoriados", ["Ambiente", "Área (m²)", "Piso", "Paredes", "Teto", "Estado"], [(q["name"], num(area(q)), *q["finish"]) for q in rooms] + [("Total", num(sum(map(area, rooms))), *[DASH] * 4)]),
        table("Conferência de medidas no local", ["Ambiente", "Na planta, de parede a parede", "Medida no local", "Diferença na área"], [(t, f"{num(u)} × {num(v)} m", f"{num(w)} × {num(z)} m", pct(w * z / (u * v) - 1, 2)) for t, u, v, w, z in p["measured"]]),
        h("Anexo C. Relatório fotográfico"),
        para("Imagens ilustrativas criadas para este exemplo. Não mostram um imóvel real."), f'<div class="laudo-fotos">{photos}</div>']
    if full: return "\n".join(out + detailed_annexes(r, h, sub, para))
    return "\n".join(out).replace(' class="long"', "")


def detailed_annexes(r, h, sub, para):
    d, m, a = r["data"], r["model"], r["analysis"]; sample = d["sample"]
    source = lambda q: d["source_short"][q > 8]
    sheets = "".join(table(f"Dado {q}", ["Item", "Informação"], [
        ("Endereço", s["address"]), ("Área privativa", f'{num(s["area_m2"], 0)} m²'), ("Padrão", "Alto" if s["finish_high"] else "Médio"),
        ("Composição", f'{s["bedrooms"]} dormitórios, 1 vaga'), ("Andar e idade", f'{s["floor"]}º andar, {s["age"]} anos'), ("Conservação", "Boa"),
        ("Ao centro", f'{num(s["distance_km"], 1)} km'), ("Preço", f'{brl(s["price"])} ({brl(s["price"] / s["area_m2"])}/m²)'),
        ("Condição", s["terms"]), ("Exposição", f'{s["exposure_days"]} dias de anúncio'), ("Fonte", source(q)), ("Coleta", s["collected"])], "ficha")
        for q, s in enumerate(sample, 1))
    inverse, x = m["inv"], [1, *r["target"]]; labels = ("Constante", "ln(área)", "Padrão", "Distância", "Tipo de preço")
    return [
        '<div class="nova-folha"></div>', h("Anexo D. Fichas dos dados de mercado"), para("Endereços, fontes e negócios fictícios."), f'<div class="fichas">{sheets}</div>',
        h("Anexo E. Planilha do modelo e matrizes"),
        table("Valores usados na regressão", ["Dado", "ln(área)", "Padrão", "Distância", "Tipo de preço", "ln(R$/m²)", "Estimado", "Resíduo", "Padronizado"],
              [(q, num(v[0], 4), v[1], num(v[2], 1), v[3], num(math.log(o), 4), num(f, 4), num(e, 4), num(z)) for q, (v, o, f, e, z) in enumerate(zip(r["xs"], r["observed"], m["fitted"], m["residuals"], r["std"]), 1)], "long"),
        table("Preço estimado, influência e validação de cada dado", ["Dado", "R$/m² observado", "R$/m² estimado", "Peso h", "Distância de Cook", "Previsto sem o dado", "Erro da previsão"],
              [(q, num(o, 0), num(f, 0), num(w, 3), num(c, 3), num(v, 0), pct(e)) for q, (o, f, w, c, v, e) in enumerate(zip(r["observed"], r["estimates"], a["hats"], r["cook"], a["left_out"], a["errors"]), 1)], "long"),
        table("Correlação entre as variáveis", ["Variável", "ln(área)", "Padrão", "Distância", "Tipo de preço"], [(labels[q + 1], *(num(correlation(r["columns"][q], r["columns"][w])) for w in range(4))) for q in range(4)]),
        table("Dependência de cada variável em relação às outras", ["Variável", "R² pelas outras três", "Fator de inflação da variância"], [(labels[q + 1], num(v, 3), num(w)) for q, (v, w) in enumerate(zip(a["auxiliary"], a["vif"]))]),
        table("Matriz inversa de XᵀX", ["", *labels], [(labels[q], *(num(v, 6) for v in row)) for q, row in enumerate(inverse)]),
        para(f'O peso h do imóvel avaliado usa essa matriz e o vetor (1; {num(x[1], 6)}; {x[2]}; {num(x[3], 1)}; 0): h = xᵀ(XᵀX)<sup>\u22121</sup>x = {num(a["target_leverage"], 4)}. Ele entra no intervalo de confiança do item 11.'),
        h("Anexo F. Símbolos e termos"),
        table("Símbolos e unidades", ["Símbolo", "Significado", "Unidade ou escala"], d["symbols"]), table("Termos usados", ["Termo", "Significado"], d["terms"]),
        h("Anexo G. ART e assinatura"),
        para("Neste exemplo, os campos abaixo ficam vazios. No laudo do seu imóvel, eles vêm preenchidos, com a ART registrada no Crea."),
        table("Campos do laudo contratado", ["Campo", "O que você recebe"], [("Responsável técnico", "Nome, título profissional e registro no Crea"), ("ART", "Número e cópia da ART do serviço"), ("Assinatura", "Assinatura do responsável, com local e data")]),
    ]


CURVE = "Linha: preço do modelo para um imóvel igual ao avaliado, mudando só esta característica. Faixa clara: intervalo de confiança de 80%. Pontos: dados ajustados às demais características do imóvel."
SECTIONS = ("Resumo da avaliação", "Contratação e normas", "Pressupostos, ressalvas e condições limitantes", "Documentos", "Vistoria e descrição do imóvel", "Diagnóstico do mercado", "Escolha do método",
            "Pesquisa e amostra", "Modelo estatístico", "Verificação do modelo", "Cálculo do valor", "Graus de fundamentação e precisão", "Conclusão", "Onde cada exigência da norma é atendida", "Responsabilidade técnica")
ANNEXES = ("A. Localização do imóvel e dos dados", "B. Planta e ambientes", "C. Relatório fotográfico", "D. Fichas dos 24 dados de mercado", "E. Planilha do modelo e matrizes", "F. Símbolos e termos", "G. ART e assinatura")
