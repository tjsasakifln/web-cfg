"""Pure-Python least squares used by the fictitious valuation report."""
from __future__ import annotations
import math


def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x > (a + 1) / (a + b + 2): return 1 - betainc(b, a, 1 - x)
    c, d = 1.0, 1 / (1 - (a + b) * x / (a + 1)); f = d
    for m in range(1, 400):
        n = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        d = 1 / (1 + n * d); c = 1 + n / c; f *= c * d
        n = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        d = 1 / (1 + n * d); c = 1 + n / c; step = c * d; f *= step
        if abs(step - 1) < 1e-14: break
    return front * f / a


def t_two_tailed(t, df): return betainc(df / 2, .5, df / (df + t * t))
def f_upper(f, d1, d2): return betainc(d2 / 2, d1 / 2, d2 / (d2 + d1 * f))


def t_quantile(two_tailed, df):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_two_tailed(mid, df) > two_tailed: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def inverse(m):
    n = len(m); a = [list(r) + [float(i == j) for j in range(n)] for i, r in enumerate(m)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i])); a[i], a[p] = a[p], a[i]
        v = a[i][i]; a[i] = [x / v for x in a[i]]
        for r in range(n):
            if r != i:
                k = a[r][i]; a[r] = [x - k * y for x, y in zip(a[r], a[i])]
    return [r[n:] for r in a]


def fit(xs, ys):
    X = [[1.0, *r] for r in xs]; n, p = len(X), len(X[0]); k = p - 1; df = n - p
    inv = inverse([[sum(r[i] * r[j] for r in X) for j in range(p)] for i in range(p)])
    xty = [sum(r[i] * y for r, y in zip(X, ys)) for i in range(p)]
    b = [sum(inv[i][j] * xty[j] for j in range(p)) for i in range(p)]
    hat = [sum(c * v for c, v in zip(b, r)) for r in X]; mean = sum(ys) / n
    sse = sum((y - h) ** 2 for y, h in zip(ys, hat)); sst = sum((y - mean) ** 2 for y in ys)
    s2 = sse / df; se = [math.sqrt(s2 * inv[i][i]) for i in range(p)]
    f = ((sst - sse) / k) / s2
    return dict(n=n, k=k, df=df, b=b, se=se, t=[c / e for c, e in zip(b, se)], p=[t_two_tailed(c / e, df) for c, e in zip(b, se)],
                r2=1 - sse / sst, r2adj=1 - (sse / df) / (sst / (n - 1)), f=f, pf=f_upper(f, k, df), s=math.sqrt(s2), inv=inv,
                fitted=hat, residuals=[y - h for y, h in zip(ys, hat)], sse=sse, sst=sst)


def mean_interval(m, x, confidence=.8):
    v = [1.0, *x]; centre = sum(c * w for c, w in zip(m['b'], v))
    lev = sum(v[i] * m['inv'][i][j] * v[j] for i in range(len(v)) for j in range(len(v)))
    half = t_quantile(1 - confidence, m['df']) * m['s'] * math.sqrt(lev)
    return centre, centre - half, centre + half
