"""Model checks of the fictitious valuation report, item by item of NBR 14653-2:2011, Annex A."""
from __future__ import annotations
import math
import re

from valuation_statistics import fit


def correlation(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def chi2_one(value): return math.erfc(math.sqrt(value / 2))
def chi2_two(value): return math.exp(-value / 2)


def normal_quantile(p):
    lo, hi = -8.0, 8.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if .5 * math.erfc(-mid / math.sqrt(2)) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def leverages(model, xs):
    inv = model["inv"]; rows = [[1.0, *x] for x in xs]; size = range(len(inv))
    return [sum(v[i] * inv[i][j] * v[j] for i in size for j in size) for v in rows]


def jarque_bera(residuals):
    n = len(residuals); deviation = math.sqrt(sum(e * e for e in residuals) / n)
    skew = sum(e ** 3 for e in residuals) / n / deviation ** 3
    kurtosis = sum(e ** 4 for e in residuals) / n / deviation ** 4
    value = n / 6 * (skew ** 2 + (kurtosis - 3) ** 2 / 4)
    return value, chi2_two(value)


FORMS = (("R$/m²", "área", "distância"), ("R$/m²", "ln(área)", "distância"), ("ln(R$/m²)", "área", "distância"),
         ("ln(R$/m²)", "ln(área)", "distância"), ("ln(R$/m²)", "ln(área)", "ln(distância)"), ("1/(R$/m²)", "1/área", "1/distância"))
SCALE = {"ln": (math.log, math.exp), "1/": (lambda v: 1 / v, lambda v: 1 / v)}


def scale(label): return SCALE.get(label[:2], (float, float))


def alternative_forms(sample, prop, prices):
    """Each form is compared in reais per square metre, so the fits share one scale."""
    out = []; mean = sum(prices) / len(prices); total = sum((p - mean) ** 2 for p in prices)
    for y, area, distance in FORMS:
        (to, back), fa, fd = scale(y), scale(area)[0], scale(distance)[0]
        row = lambda s, offer: [fa(s["area_m2"]), s["finish_high"], fd(s["distance_km"]), offer]
        m = fit([row(s, s["offer"]) for s in sample], [to(p) for p in prices])
        r2 = 1 - sum((p - back(f)) ** 2 for p, f in zip(prices, m["fitted"])) / total
        value = back(sum(c * v for c, v in zip(m["b"], [1, *row(prop, 0)]))) * prop["area_m2"]
        out.append(dict(form=(y, area, distance), r2=r2, worst=max(m["p"][1:]), value=value))
    return out


def analyse(r):
    m, xs, sample = r["model"], r["xs"], r["data"]["sample"]
    e, n = m["residuals"], m["n"]; ys = [math.log(o) for o in r["observed"]]; hats = leverages(m, xs)
    added = lambda extra: fit([[*x, v] for x, v in zip(xs, extra)], ys)
    tried = {key: added([s[key] for s in sample]) for key in ("bedrooms", "age", "floor")}
    # Months from the closing of the deal to the reference date; asking prices are current.
    current = int(r["data"]["reference_date"].split("/")[1])
    closing = [re.search(r"Fechado em (\d+)/", s["terms"]) for s in sample]
    tried["month"] = added([current - int(c[1]) if c else 0 for c in closing])
    crossed = {pair: added([x[pair[0]] * x[pair[1]] for x in xs]) for pair in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))}
    auxiliary = [fit([[x[j] for j in range(4) if j != i] for x in xs], [x[i] for x in xs])["r2"] for i in range(4)]
    squares = [v * v for v in e]
    white = n * fit([[f, f * f] for f in m["fitted"]], squares)["r2"]
    park = fit([[x[0]] for x in xs], [math.log(v) for v in squares])["p"][1]
    left_out = [math.exp(y - v / (1 - h)) for y, v, h in zip(ys, e, hats)]
    errors = [p / o - 1 for p, o in zip(left_out, r["observed"])]
    order = sorted(range(n), key=lambda i: r["std"][i])
    top = max(range(n), key=lambda i: r["cook"][i])
    keep = [i for i in range(n) if i != top]
    without = fit([xs[i] for i in keep], [ys[i] for i in keep])
    adjusted = [z / math.sqrt(1 - h) for z, h in zip(r["std"], hats)]
    farthest = max(range(n), key=lambda i: abs(adjusted[i]))
    closest = min(crossed, key=lambda pair: crossed[pair]["p"][5])
    i, j = closest; x = r["target"]
    combined = math.exp(sum(c * v for c, v in zip(crossed[closest]["b"], [1, *x, x[i] * x[j]]))) * r["data"]["property"]["area_m2"]
    return dict(adjusted=adjusted, farthest=farthest, closest=closest, combined=combined, without_p=without["p"], tried=tried, crossed=crossed, vif=[1 / (1 - v) for v in auxiliary], auxiliary=auxiliary,
                jb=jarque_bera(e), white=(white, chi2_two(white)), park=park, left_out=left_out, errors=errors,
                mean_error=sum(map(abs, errors)) / n, max_error=max(map(abs, errors)), within_10=sum(abs(v) <= .10 for v in errors),
                quantiles=[(normal_quantile((k + .5) / n), r["std"][i]) for k, i in enumerate(order)],
                forms=alternative_forms(sample, r["data"]["property"], r["observed"]), top=top,
                without=math.exp(sum(c * v for c, v in zip(without["b"], [1, *r["target"]]))) * r["data"]["property"]["area_m2"],
                hats=hats, target_leverage=leverages(m, [r["target"]])[0],
                elasticity_area=m["b"][1], elasticity_distance=m["b"][3] * r["target"][2])
