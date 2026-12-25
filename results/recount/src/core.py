"""Pure functions of the second analysis. Written from PROTOCOL.md and DATA-DICTIONARY.md only."""
import math
import datetime as dt
from bisect import bisect_left, bisect_right
import numpy as np

DAY = 86400.0
MONTH = 30.44
AGE_CUTS = [7, 30, 90, 180, 365]
KINDS = ["path", "command", "version"]


def ts(y, m, d=1):
    return dt.datetime(y, m, d, tzinfo=dt.timezone.utc).timestamp()


# period 0 = everything before 1 Oct 2025, 1 = 2025Q4, 2..5 = 2026Q1..Q4
Q_EDGES = [ts(2025, 10), ts(2026, 1), ts(2026, 4), ts(2026, 7), ts(2026, 10)]
QNAMES = ["pre", "2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"]


def kind_of(ctype):
    if ctype == "path":
        return "path"
    if ctype == "version":
        return "version"
    return "command"


def period_of(t):
    """start < t <= end"""
    return bisect_left(Q_EDGES, t)


def age_band(days, cuts=AGE_CUTS):
    """band i holds ages in (cuts[i-1], cuts[i]]"""
    return bisect_left(cuts, days)


def split_followup(born, days, cap=None):
    """Pieces (age_band, period, claim_months); the last piece is where the end lies."""
    d = max(days, 0.01)
    if cap is not None:
        d = min(d, cap)
    pts = [0.0]
    for c in AGE_CUTS:
        if 0 < c < d:
            pts.append(float(c))
    for e in Q_EDGES:
        x = (e - born) / DAY
        if 0 < x < d:
            pts.append(x)
    pts.append(d)
    pts = sorted(set(pts))
    out = []
    for a, b in zip(pts, pts[1:]):
        mid = (a + b) / 2
        out.append((age_band(mid), period_of(born + mid * DAY), (b - a) / MONTH))
    return out


def similarity(a, b):
    """a, b: sets of sketch values"""
    u = sorted(a | b)[:64]
    if not u:
        return 0.0
    return sum(1 for x in u if x in a and x in b) / len(u)


# ---------------------------------------------------------------- replay
AGE_D = [7, 30, 90, 180]
EVERY_C = [10, 50, 200]
EVERY_D = [1, 7, 30]
TTL_D = [7, 30, 90]
POLICIES = (["never"] + [f"age{d}" for d in AGE_D] + ["touched_any", "touched_struct", "check_use"]
            + [f"every{n}c" for n in EVERY_C] + [f"every{n}d" for n in EVERY_D] + [f"ttl{d}" for d in TTL_D]
            + ["combined_any", "combined_struct", "combined_struct_no_note"])
PIDX = {p: i for i, p in enumerate(POLICIES)}
STRUCT_TYPES = ("path", "cmd_script", "cmd_go", "cmd_pymodule")


def replay(b, last, f, line_touch, target_touch, struct_touch, versions, ct, offset, ctype):
    """ct: non-decreasing commit times, ct[pos-offset]. f: position it became false, or None.
    Returns (uses, stale_uses, [(caught, false_alarms, checks) per policy]) or None."""
    if last <= b:
        return None
    lo = b + 1
    uses = last - b
    fp = f if f is not None else last + 1
    stale = max(0, last - max(fp, lo) + 1)
    res = [None] * len(POLICIES)

    def from_pos(p):  # stale uses caught when first caught from position p
        if p is None or p > last:
            return 0
        return last - max(p, lo) + 1

    res[PIDX["never"]] = (0, 0, 0)
    touches = sorted(set(line_touch)) or [b]
    segs = []
    for k, L in enumerate(touches):
        nxt = touches[k + 1] if k + 1 < len(touches) else last + 1
        a, z = max(L, lo), min(nxt - 1, last)
        if a <= z:
            segs.append((L, a, z))

    def ranges(first_of):
        caught = fa = 0
        for L, a, z in segs:
            s = first_of(L, a)
            if s is None:
                continue
            s = max(s, a)
            if s > z:
                continue
            x = max(s, fp)
            if x <= z:
                caught += z - x + 1
            y = min(z, fp - 1)
            if s <= y:
                fa += y - s + 1
        return caught, fa

    for d in AGE_D:
        c, fa = ranges(lambda L, a: offset + bisect_right(ct, ct[L - offset] + d * DAY))
        res[PIDX[f"age{d}"]] = (c, fa, 0)
    structural = ctype in STRUCT_TYPES
    st = struct_touch if structural else target_touch
    for name, arr in (("touched_any", target_touch), ("touched_struct", st)):
        arr = sorted(arr)

        def first_touch(L, a, arr=arr):
            i = bisect_right(arr, L)
            return arr[i] if i < len(arr) else None

        c, fa = ranges(first_touch)
        res[PIDX[name]] = (c, fa, 0)
    res[PIDX["check_use"]] = (stale, 0, uses)
    for n in EVERY_C:
        checks = last // n - (b - 1) // n
        caught = 0
        if f is not None:
            r = -(-f // n) * n
            if r <= last:
                caught = from_pos(r)
        res[PIDX[f"every{n}c"]] = (caught, 0, checks)
    tb, tl = ct[b - offset], ct[last - offset]
    for n in EVERY_D:
        S = n * DAY
        checks = max(0, int(tl // S) - int(math.ceil(tb / S)) + 1)
        caught = 0
        if f is not None and f <= last:
            r = math.ceil(ct[f - offset] / S) * S
            if r <= tl:
                u = offset + bisect_left(ct, r)
                caught = from_pos(max(u, f))
        res[PIDX[f"every{n}d"]] = (caught, 0, checks)
    end_i = last - offset
    for d in TTL_D:
        t = tb
        i = b - offset + 1
        checks = 0
        first = None
        while True:
            i = bisect_right(ct, t + d * DAY, i)
            if i > end_i:
                break
            checks += 1
            if first is None and f is not None and i + offset >= f:
                first = i + offset
            t = ct[i]
            i += 1
        res[PIDX[f"ttl{d}"]] = (from_pos(first), 0, checks)
    for name, arr, note in (("combined_any", target_touch, True), ("combined_struct", st, True),
                            ("combined_struct_no_note", st, False)):
        trg = set(x for x in arr if b < x <= last)
        if note:
            trg.update(x for x in versions if b < x <= last)
        first = None
        if f is not None:
            later = [x for x in trg if x >= f]
            if later:
                first = min(later)
        res[PIDX[name]] = (from_pos(first), 0, len(trg))
    return uses, stale, res


# ---------------------------------------------------------------- models
def poisson_fit(X, y, logt, beta0=None, tol=1e-9, maxit=60):
    p = X.shape[1]
    if beta0 is None:
        beta = np.zeros(p)
        beta[0] = math.log(max(y.sum(), 0.5) / np.exp(logt).sum())
    else:
        beta = beta0.copy()

    def ll(b):
        eta = X @ b + logt
        return float(y @ eta - np.exp(eta).sum())

    cur = ll(beta)
    for _ in range(maxit):
        mu = np.exp(X @ beta + logt)
        g = X.T @ (y - mu)
        H = (X * mu[:, None]).T @ X
        step = np.linalg.solve(H, g)
        s = 1.0
        while True:
            nb = beta + s * step
            with np.errstate(over="ignore"):
                new = ll(nb)
            if new >= cur - 1e-10 or s < 1e-4:
                break
            s /= 2
        beta, cur = nb, new
        if np.max(np.abs(s * step)) < tol:
            break
    mu = np.exp(X @ beta + logt)
    H = (X * mu[:, None]).T @ X
    return beta, mu, H


def cluster_se(X, y, mu, H, cl, ncl):
    """sandwich with factor k/(k-1); cl = cluster index 0..ncl-1 of each row (all non-empty)"""
    r = y - mu
    U = np.stack([np.bincount(cl, weights=X[:, j] * r, minlength=ncl) for j in range(X.shape[1])], axis=1)
    Hi = np.linalg.inv(H)
    V = Hi @ (U.T @ U) @ Hi * ncl / (ncl - 1)
    return V


def cond_poisson(X, y, t, g, ng, beta0=None, tol=1e-9, maxit=60):
    """Conditional Poisson (multinomial within group). g sorted group index 0..ng-1. Returns beta, V (clustered by group)."""
    p = X.shape[1]
    start = np.flatnonzero(np.r_[True, g[1:] != g[:-1]])
    n = np.add.reduceat(y, start)
    beta = np.zeros(p) if beta0 is None else beta0.copy()

    def parts(b):
        e = t * np.exp(X @ b)
        s = np.add.reduceat(e, start)
        pr = e / s[g]
        return pr

    def ll(pr):
        m = y > 0
        return float(y[m] @ np.log(pr[m]))

    pr = parts(beta)
    cur = ll(pr)
    for _ in range(maxit):
        m = n[g] * pr
        grad = X.T @ (y - m)
        xbar = np.add.reduceat(X * pr[:, None], start, axis=0)
        H = (X * m[:, None]).T @ X - (xbar * n[:, None]).T @ xbar
        step = np.linalg.solve(H, grad)
        s = 1.0
        while True:
            nb = beta + s * step
            npr = parts(nb)
            new = ll(npr)
            if new >= cur - 1e-10 or s < 1e-4:
                break
            s /= 2
        beta, pr, cur = nb, npr, new
        if np.max(np.abs(s * step)) < tol:
            break
    m = n[g] * pr
    U = np.add.reduceat(X * (y - m)[:, None], start, axis=0)
    xbar = np.add.reduceat(X * pr[:, None], start, axis=0)
    H = (X * m[:, None]).T @ X - (xbar * n[:, None]).T @ xbar
    Hi = np.linalg.inv(H)
    V = Hi @ (U.T @ U) @ Hi * ng / (ng - 1)
    return beta, V


def merge_levels(counts, minimum=5):
    """counts: events per ordered level. Returns list level->merged group id."""
    groups = [[i] for i in range(len(counts))]
    tot = list(counts)
    while len(groups) > 1:
        bad = [i for i, c in enumerate(tot) if c < minimum]
        if not bad:
            break
        i = bad[-1]  # a level joins the next lower one; the lowest joins the next higher
        j = i - 1 if i > 0 else 1
        a, b = sorted((i, j))
        groups[a] += groups[b]
        tot[a] += tot[b]
        del groups[b], tot[b]
    out = [0] * len(counts)
    for k, g in enumerate(groups):
        for i in g:
            out[i] = k
    return out


def km_cif(time, status, horizons):
    """status 0 censored, 1 event, 2 competing. Weighted version: see km_cif_w."""
    return km_cif_w(np.asarray(time, float), np.asarray(status), np.ones(len(time)), horizons)


def km_prepare(time, status):
    order = np.argsort(time, kind="stable")
    t = time[order]
    ut, start = np.unique(t, return_index=True)
    return order, ut, start, status[order]


def km_eval(prep, w, horizons):
    """returns dict h -> (1-KM with competing censored, CIF of event, number at risk)"""
    order, ut, start, st = prep
    ws = w[order]
    d1 = np.add.reduceat(ws * (st == 1), start)
    d2 = np.add.reduceat(ws * (st == 2), start)
    n = np.add.reduceat(ws, start)
    atrisk = n[::-1].cumsum()[::-1]
    safe = np.where(atrisk > 0, atrisk, 1)
    km = np.cumprod(1 - d1 / safe)
    S = np.cumprod(1 - (d1 + d2) / safe)
    Sprev = np.r_[1.0, S[:-1]]
    cif = np.cumsum(Sprev * d1 / safe)
    out = {}
    for h in horizons:
        i = np.searchsorted(ut, h, side="right") - 1
        j = np.searchsorted(ut, h, side="left")
        risk = float(atrisk[j]) if j < len(ut) else 0.0
        out[h] = (0.0, 0.0, risk) if i < 0 else (float(1 - km[i]), float(cif[i]), risk)
    return out


def km_cif_w(time, status, w, horizons):
    return km_eval(km_prepare(time, status), w, horizons)


def holm(pvals, alpha=0.05, m=4):
    """returns {name: (level, significant)}"""
    out = {}
    stopped = False
    for k, (name, p) in enumerate(sorted(pvals.items(), key=lambda x: x[1])):
        level = alpha / (m - k)
        sig = (not stopped) and p < level
        if not sig:
            stopped = True
        out[name] = (level, sig)
    return out
