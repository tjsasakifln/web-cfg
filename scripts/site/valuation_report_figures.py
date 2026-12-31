"""SVG figures of the fictitious valuation report. Every point comes from the calculation."""
from __future__ import annotations
import math

INK, LINE, POINT, BAND, GRID = "#343434", "#1d6fb5", "#b4531f", "#d5e4f2", "#dfe4e8"
W, H, LEFT, RIGHT, TOP, BASE = 520, 340, 62, 494, 34, 284


def num(value, places=0):
    text = f"{value:,.{places}f}"
    return text.replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "\u2212")


def text(x, y, label, anchor="middle", size=14, weight="normal"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{INK}">{label}</text>'


def svg(body, label, width=W, height=H):
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{label}" width="{width}" height="{height}" font-family="Arial,Helvetica,sans-serif">{body}</svg>'


def figure(number, title, picture, caption):
    return f'<figure class="laudo-grafico">{picture}<figcaption><strong>Figura {number}. {title}.</strong> {caption}</figcaption></figure>'


def scatter(xs, ys, x_ticks, y_ticks, x_label, y_label, places, y_places=0):
    p = Plot(x_ticks, y_ticks, x_label, y_label, places, y_places)
    for n, (a, b) in enumerate(zip(xs, ys), 1): p.dot(a, b, f"Dado {n}")
    return p


def price_by(r, key, grid, x_label, places, label):
    xs = [s[key] for s in r["data"]["sample"]]
    return scatter(xs, r["observed"], grid, ticks(r["observed"], 1000), x_label, "R$/m²", places).svg(label)


def transformed(r, column, grid, x_label, places, label):
    """Both variables on the scale used in the equation (NBR 14653-2, A.2.1.1)."""
    ys = [math.log(v) for v in r["observed"]]
    return scatter(r["columns"][column], ys, grid, ticks(ys, .2), x_label, "ln(R$/m²)", places, 1).svg(label)


def residuals_by(r, key, grid, x_label, places, label):
    p = scatter([s[key] for s in r["data"]["sample"]], r["std"], grid, [-3, -2, -1, 0, 1, 2, 3], x_label, "Resíduo padronizado", places)
    p.line([(grid[0], 0), (grid[-1], 0)])
    for limit in (-2, 2): p.line([(grid[0], limit), (grid[-1], limit)], "6 5", "#5a6672")
    return p.svg(label)


def frequency(values, edges, x_label, places, label):
    width = edges[1] - edges[0]
    counts = [sum(a <= v < b or (b == edges[-1] and v == b) for v in values) for a, b in zip(edges, edges[1:])]
    assert sum(counts) == len(values)
    p = Plot(edges, ticks([0, *counts], 2), x_label, "Quantidade de dados", places)
    for a, c in zip(edges, counts):
        if c: p.out.append(f'<rect x="{p.x(a) + 1:.1f}" y="{p.y(c):.1f}" width="{p.x(a + width) - p.x(a) - 2:.1f}" height="{BASE - p.y(c):.1f}" fill="{LINE}"/>{text(p.x(a + width / 2), p.y(c) - 5, c)}')
    return p.svg(label)


def quantiles(r):
    grid = [-2.5, -1.5, -.5, .5, 1.5, 2.5]
    p = Plot(grid, grid, "Valor esperado na curva normal", "Resíduo padronizado", 1, 1)
    p.line([(-2.5, -2.5), (2.5, 2.5)])
    for a, b in r["analysis"]["quantiles"]: p.dot(a, b, num(b, 2))
    return p.svg("Gráfico de pontos: resíduos em ordem e valores esperados na curva normal")


def cook(r):
    p = Plot([0, 5, 10, 15, 20, 25], [0, .25, .5, .75, 1], "Número do dado", "Distância de Cook", 0, 2)
    p.line([(0, 1), (25, 1)], "6 5", "#5a6672")
    for n, c in enumerate(r["cook"], 1):
        p.out.append(f'<rect x="{p.x(n) - 5:.1f}" y="{p.y(c):.1f}" width="10" height="{BASE - p.y(c):.1f}" fill="{POINT}"><title>Dado {n}: {num(c, 3)}</title></rect>')
    top = r["analysis"]["top"] + 1
    p.out.append(text(p.x(top), p.y(r["cook"][top - 1]) - 6, f"Dado {top}", weight="bold"))
    return p.svg("Gráfico de barras: distância de Cook de cada dado, todas abaixo de 1")


def ranges(rows, centre, unit=1000):
    """One line per range, on the same scale in thousands of reais."""
    lo = math.floor(min(a for _, a, _ in rows) / 50000) * 50000; hi = math.ceil(max(b for _, _, b in rows) / 50000) * 50000
    x = lambda v: 30 + (v - lo) / (hi - lo) * 460
    bottom = 40 + 62 * len(rows); out = []
    for v in range(lo, hi + 1, 50000): out.append(f'<path d="M{x(v):.1f} 24V{bottom}" stroke="{GRID}"/>{text(x(v), bottom + 18, num(v / unit))}')
    for i, (label, a, b) in enumerate(rows):
        y = 62 + 62 * i
        out.append(f'{text(30, y - 14, label, "start", weight="bold")}<rect x="{x(a):.1f}" y="{y - 6}" width="{x(b) - x(a):.1f}" height="16" fill="{LINE}"/>')
    out.append(f'<path d="M{x(centre):.1f} 24V{bottom}" stroke="{POINT}" stroke-width="2" stroke-dasharray="5 4"/>{text(260, bottom + 40, "Valor total, em milhares de reais")}')
    return svg("".join(out), "Gráfico das faixas de valor em torno da estimativa central", 520, bottom + 52)


class Plot:
    def __init__(self, xs, ys, x_label, y_label, x_places=0, y_places=0):
        """xs and ys are the ticks; the first and last set the limits."""
        self.xs, self.ys = xs, ys
        self.out = [f'<path d="M{LEFT} {self.y(t):.1f}H{RIGHT}" stroke="{GRID}"/>{text(LEFT - 7, self.y(t) + 5, num(t, y_places), "end")}' for t in ys]
        self.out += [text(self.x(t), BASE + 20, num(t, x_places)) for t in xs]
        self.out += [f'<path d="M{LEFT} {BASE}H{RIGHT}" stroke="#5a6672"/>', text((LEFT + RIGHT) / 2, H - 10, x_label), text(8, 16, y_label, "start")]

    def x(self, v): return LEFT + (v - self.xs[0]) / (self.xs[-1] - self.xs[0]) * (RIGHT - LEFT)
    def y(self, v): return BASE - (v - self.ys[0]) / (self.ys[-1] - self.ys[0]) * (BASE - TOP)

    def line(self, points, dash="", colour=LINE):
        path = "M" + "L".join(f"{self.x(a):.1f} {self.y(b):.1f}" for a, b in points)
        self.out.append(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="2"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def band(self, low, high):
        path = "M" + "L".join(f"{self.x(a):.1f} {self.y(b):.1f}" for a, b in [*low, *reversed(high)])
        self.out.insert(0, f'<path d="{path}Z" fill="{BAND}"/>')

    def dot(self, a, b, title, radius=4.5):
        self.out.append(f'<circle cx="{self.x(a):.1f}" cy="{self.y(b):.1f}" r="{radius}" fill="{POINT}" stroke="#fff"><title>{title}</title></circle>')

    def mark(self, a, b, label):
        x, y = self.x(a), self.y(b)
        self.out.append(f'<path d="M{x:.1f} {TOP + 8}V{y:.1f}" stroke="{LINE}" stroke-dasharray="3 3"/>{text(x + 6, TOP + 14, label, "start", weight="bold")}')
        self.out.append(f'<path d="M{x:.1f} {y - 8:.1f}l8 8l-8 8l-8-8z" fill="{LINE}" stroke="#fff" stroke-width="2"/>')

    def svg(self, label): return svg("".join(self.out), label)


def ticks(values, step):
    lo, hi = math.floor(min(values) / step) * step, math.ceil(max(values) / step) * step
    return [lo + i * step for i in range(round((hi - lo) / step) + 1)]


def adherence(r):
    grid = ticks(r["observed"] + r["estimates"], 1000)
    p = Plot(grid, grid, "Preço observado, R$/m²", "Preço estimado, R$/m²")
    p.line([(grid[0], grid[0]), (grid[-1], grid[-1])])
    for n, (o, e) in enumerate(zip(r["observed"], r["estimates"]), 1): p.dot(o, e, f"Dado {n}")
    return p.svg("Gráfico de pontos: preço observado e preço estimado para os 24 dados")


def residuals(r):
    p = Plot(ticks(r["estimates"], 500), [-3, -2, -1, 0, 1, 2, 3], "Preço estimado, R$/m²", "Resíduo padronizado")
    a, b = p.xs[0], p.xs[-1]
    p.line([(a, 0), (b, 0)])
    for limit in (-2, 2): p.line([(a, limit), (b, limit)], "6 5", "#5a6672")
    for n, (e, z) in enumerate(zip(r["estimates"], r["std"]), 1): p.dot(e, z, f"Dado {n}: {num(z, 2)}")
    return p.svg("Gráfico de pontos: resíduo padronizado de cada dado, todos entre menos 2 e 2")


def histogram(r):
    edges = [-2.5 + .5 * i for i in range(11)]
    counts = [sum(a <= z < a + .5 for z in r["std"]) for a in edges[:-1]]
    assert sum(counts) == len(r["std"])
    bell = [(x / 20, len(r["std"]) * .5 * math.exp(-(x / 20) ** 2 / 2) / math.sqrt(2 * math.pi)) for x in range(-50, 51)]
    p = Plot([-2.5, -1.5, -.5, .5, 1.5, 2.5], ticks([0, *counts, max(v for _, v in bell)], 2), "Resíduo padronizado", "Quantidade de dados", 1)
    for a, c in zip(edges, counts):
        if c: p.out.append(f'<rect x="{p.x(a) + 1:.1f}" y="{p.y(c):.1f}" width="{p.x(a + .5) - p.x(a) - 2:.1f}" height="{BASE - p.y(c):.1f}" fill="{POINT}"><title>{c} dados</title></rect>')
    p.line(bell)
    return p.svg("Histograma dos resíduos padronizados com a curva normal")


def effect(r, column, grid, step, x_label, places, to_model, value, label):
    """Model curve for one characteristic with the others fixed at the property's."""
    target, b = r["target"], r["model"]["b"]
    def at(v):
        x = list(target); x[column] = to_model(v)
        return [math.exp(q) for q in r["interval"](x)]
    span = [grid[0] + (grid[-1] - grid[0]) * i / 40 for i in range(41)]
    curve = [(v, *at(v)) for v in span]
    # Sample prices brought to the property's other characteristics.
    dots = [math.exp(math.log(o) - sum(b[k + 1] * (x[k] - target[k]) for k in range(4) if k != column)) for o, x in zip(r["observed"], r["xs"])]
    p = Plot(grid, ticks([*dots, *(c[2] for c in curve), *(c[3] for c in curve)], step), x_label, "R$/m²", places)
    p.band([(v, lo) for v, _, lo, _ in curve], [(v, hi) for v, _, _, hi in curve])
    p.line([(v, c) for v, c, _, _ in curve])
    for n, (x, d) in enumerate(zip(r["xs"], dots), 1): p.dot(math.exp(x[0]) if column == 0 else x[column], d, f"Dado {n}")
    p.mark(value, r["centre"], "Imóvel avaliado")
    return p.svg(label)


def area_effect(r):
    return effect(r, 0, [50, 60, 70, 80, 90, 100, 110, 120], 1000, "Área privativa, m²", 0, math.log, r["data"]["property"]["area_m2"], "Gráfico: o preço por metro quadrado cai conforme a área aumenta")


def distance_effect(r):
    return effect(r, 2, [.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], 1000, "Distância ao centro, km", 1, float, r["data"]["property"]["distance_km"], "Gráfico: o preço por metro quadrado cai conforme a distância ao centro aumenta")


def location(r):
    cx, cy, km = 260, 252, 60
    out = [f'<circle cx="{cx}" cy="{cy}" r="{k * km}" fill="none" stroke="#b8c1c9" stroke-dasharray="4 4"/>' for k in (1, 2, 3, 4)]
    out.append(f'<rect x="{cx - 6}" y="{cy - 6}" width="12" height="12" fill="{INK}"/>{text(cx, cy + 22, "Centro", weight="bold")}')
    place = lambda distance, angle: (cx + distance * km * math.cos(math.radians(angle)), cy + distance * km * math.sin(math.radians(angle)))
    for n, s in enumerate(r["data"]["sample"], 1):
        x, y = place(s["distance_km"], s["bearing"])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{POINT}"/><text x="{x:.1f}" y="{y + 4:.1f}" font-size="11" font-weight="bold" text-anchor="middle" fill="#fff">{n}</text>')
    p = r["data"]["property"]; x, y = place(p["distance_km"], p["bearing"])
    out.append(f'<path d="M{x:.1f} {y - 13:.1f}l13 13l-13 13l-13-13z" fill="{LINE}" stroke="#fff" stroke-width="2"/>{text(x, y + 5, "A", weight="bold").replace(INK, "#fff")}')
    # Ring labels go where no marker is close.
    marks = [place(s["distance_km"], s["bearing"]) for s in [*r["data"]["sample"], p]]
    for k in (1, 2, 3, 4):
        x, y = max((place(k, angle) for angle in range(0, 360, 5)), key=lambda q: min(math.dist(q, v) for v in [*marks, (cx, cy + 18)]))
        out.append(f'<rect x="{x - 18:.1f}" y="{y - 9:.1f}" width="36" height="18" fill="#fff"/>{text(x, y + 4, f"{k} km", size=12)}')
    return svg("".join(out), "Croqui: posição esquemática do imóvel avaliado e dos 24 dados em relação ao centro", 520, 512)


def floor_plan(rooms):
    k, m = 46, 24
    out = []
    for room in rooms:
        x, y, w, h = (v * k for v in room["box"])
        out.append(f'<rect x="{m + x:.1f}" y="{m + y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#fff" stroke="{INK}" stroke-width="4"/>')
    for x1, y1, x2, y2 in DOORS:
        out.append(f'<path d="M{m + x1 * k:.1f} {m + y1 * k:.1f}L{m + x2 * k:.1f} {m + y2 * k:.1f}" stroke="#fff" stroke-width="6"/>')
    for x1, y1, x2, y2 in WINDOWS:
        out.append(f'<path d="M{m + x1 * k:.1f} {m + y1 * k:.1f}L{m + x2 * k:.1f} {m + y2 * k:.1f}" stroke="{LINE}" stroke-width="5"/>')
    for room in rooms:
        x, y, w, h = room["box"]; lines = room.get("label", room["name"]).split("|")
        cx, cy = m + (x + w / 2) * k, m + (y + h / 2) * k - (len(lines) - 1) * 7
        for i, line in enumerate(lines): out.append(text(cx, cy + i * 14, line, size=12, weight="bold"))
        out.append(text(cx, cy + len(lines) * 14 + 1, f"{num(w * h, 2)} m²", size=12))
    out.append(text(m + 10.25 * k / 2, m + 8 * k + 20, "10,25 m") + f'<text transform="translate(16 {m + 4 * k}) rotate(-90)" font-size="14" text-anchor="middle" fill="{INK}">8,00 m</text>')
    return svg("".join(out), "Planta esquemática do apartamento fictício, com três dormitórios e 82 m²", 520, 422)


# Openings on the wall axes, in metres.
DOORS = [(0, 4, 0, 4.8), (4, 3.75, 4, 4.45), (1, 5, 1.8, 5), (2.5, 6, 2.5, 6.7), (5.5, 3.6, 6.2, 3.6), (7.5, 3.6, 8.2, 3.6), (5.2, 4.6, 5.9, 4.6), (7.6, 4.6, 8.3, 4.6), (9.2, 3.6, 9.9, 3.6), (9.2, 5.2, 9.9, 5.2)]
WINDOWS = [(1, 0, 3, 0), (4.8, 0, 6.2, 0), (8, 0, 9.4, 0), (.6, 8, 1.8, 8), (2.9, 8, 3.7, 8), (4.9, 8, 6.3, 8), (7.6, 8, 8.2, 8), (9.2, 8, 9.8, 8)]
