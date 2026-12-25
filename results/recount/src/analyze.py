"""All results of the second analysis. usage: analyze.py work/data.pkl work/out.json [full|short]"""
import json, math, pickle, sys, time
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from multiprocessing import Pool
import numpy as np
from scipy.stats import norm
import core

KINDS = core.KINDS
P = len(core.POLICIES)
PI = core.PIDX
SEED = 20261225
NBOOT = 200_000
NSPLIT = 20_000
MARGIN = 0.02
t0 = time.time()


def log(*a):
    print(f"[{time.time() - t0:7.0f}s]", *a, flush=True)


# ------------------------------------------------------------------ data
class Data:
    def __init__(self, repos):
        self.names = [r["name"] for r in repos]
        self.N = len(repos)
        self.fresh = np.array([r["source"] == "fresh" for r in repos])
        self.lstars = np.array([math.log10(r["stars"] + 1) for r in repos])
        self.repos = repos
        cl = [(i, c) for i, r in enumerate(repos) for c in r["claims"]]
        self.claims = [c for _, c in cl]
        n = len(cl)
        a = lambda f, t: np.fromiter((f(c) for c in self.claims), t, n)
        self.repo = np.fromiter((i for i, _ in cl), np.int64, n)
        self.kind = a(lambda c: KINDS.index(c["kind"]), np.int8)
        self.agent = a(lambda c: c["group"] == "agent", bool)
        self.born = a(lambda c: c["born"], float)
        self.days = a(lambda c: c["days"], float)
        self.observed = a(lambda c: c["observed"], float)
        self.stale = a(lambda c: c["stale"], bool)
        self.comp = a(lambda c: c["comp"], bool)
        self.corrected = a(lambda c: c["corrected"], bool)
        self.ended_break = a(lambda c: c["ended_break"], bool)
        self.exact = a(lambda c: c["exact"], bool)
        self.fage = a(lambda c: c["fage"], np.int8)
        ft = ["AGENTS.md", "CLAUDE.md", "copilot", "other"]
        self.ftype = a(lambda c: ft.index(c["ftype"]), np.int8)
        self.repaired = a(lambda c: c.get("repaired", False), bool)
        self.repair_by_end = a(lambda c: c.get("repair_by_end", False), bool)
        self.repair_days = a(lambda c: c.get("repair_days") or 0.0, float)
        self.break_commit = a(lambda c: -1 if c["break_commit"] is None else c["break_commit"], np.int64)
        self.cannot_break = a(lambda c: c["cannot_break"], bool)
        fo = {}
        self.folder = a(lambda c: fo.setdefault(c["folder"], len(fo)), np.int64)
        self.nfolder = len(fo)
        self.rp = np.zeros((n, 2 + 3 * P))
        self.has_rp = np.zeros(n, bool)
        self.rp_true, self.rp_corr = {}, {}
        for j, c in enumerate(self.claims):
            if c["rp"] is not None:
                self.has_rp[j] = True
                self.rp[j] = flat(c["rp"])
            if c["stale"]:
                self.rp_true[j] = flat(c["rp_true"])
                self.rp_corr[j] = flat(c["rp_corr"])
        self.n = n


def flat(rp):
    if rp is None:
        return np.zeros(2 + 3 * P)
    u, s, res = rp
    return np.array([u, s] + [x for t in res for x in t], float)


def col(pol, what):  # what: 0 caught, 1 false alarms, 2 checks
    return 2 + 3 * PI[pol] + what


class Pieces:
    def __init__(self, idx, born, days, event, cap=None):
        ci, ag, pe, mo, ev = [], [], [], [], []
        for j, b, d, e in zip(idx.tolist(), born.tolist(), days.tolist(), event.tolist()):
            pc = core.split_followup(b, d, cap)
            if cap is not None and d > cap:
                e = False
            for k, (a, q, m) in enumerate(pc):
                ci.append(j); ag.append(a); pe.append(q); mo.append(m); ev.append(e and k == len(pc) - 1)
        self.ci = np.array(ci, np.int64)
        self.age = np.array(ag, np.int8)
        self.period = np.array(pe, np.int8)
        self.months = np.array(mo)
        self.event = np.array(ev, bool)


# ------------------------------------------------------------------ hazard models
def design(D, pc, mask, tested, cats, use_age=True, use_period=True, repo_covs=True, repo_key=True):
    """mask: per claim; tested: list of per-claim 0/1 arrays; cats: list of (per-claim int array, nlevels)"""
    sel = mask[pc.ci]
    ci = pc.ci[sel]
    ev = pc.event[sel].astype(float)
    months = pc.months[sel]
    age = pc.age[sel].astype(np.int64)
    per = pc.period[sel].astype(np.int64)
    info = {}
    for name, arr, n, use in (("age", age, 6, use_age), ("period", per, 6, use_period)):
        if not use:
            arr[:] = 0
            continue
        counts = np.bincount(arr, weights=ev, minlength=n)
        present = np.flatnonzero(np.bincount(arr, minlength=n))
        mp = core.merge_levels([counts[i] for i in present])
        lut = np.zeros(n, np.int64)
        lut[present] = mp
        arr[:] = lut[arr]
        info[name] = dict(events_by_level=counts.tolist(), merged=lut.tolist())
    repo = D.repo[ci]
    key = repo.copy()
    for t in tested:
        key = key * 2 + t[ci].astype(np.int64)
    for c, n in cats:
        key = key * n + c[ci].astype(np.int64)
    key = key * 6 + age
    key = key * 6 + per
    u, first, inv = np.unique(key, return_index=True, return_inverse=True)
    y = np.bincount(inv, weights=ev)
    t = np.bincount(inv, weights=months)
    r = repo[first]
    f = ci[first]
    cols = [np.ones(len(u))] if repo_covs else []
    ntest = len(tested)
    for x in tested:
        cols.append(x[f].astype(float))
    for arr in (age, per):
        a = arr[first]
        lv = np.bincount(arr, weights=ev)
        ref = int(np.argmax(lv))
        for l in np.unique(a):
            if l != ref:
                cols.append((a == l).astype(float))
    for c, n in cats:
        a = c[f]
        lv = np.bincount(c[ci], weights=ev, minlength=n)
        ref = int(np.argmax(lv))
        for l in np.unique(a):
            if l != ref:
                cols.append((a == l).astype(float))
    if repo_covs:
        x = D.lstars[r]
        if x.std() > 0:
            cols.append(x)
        s = D.fresh[r].astype(float)
        if s.min() != s.max():
            cols.append(s)
    X = np.column_stack(cols)
    return X, y, t, r, ntest, info


def fit(D, pc, mask, tested, cats, groups, inside=False, **kw):
    """groups: list of per-claim bool arrays, all compared groups including the reference"""
    ev = pc.event
    sizes = [int(np.sum(ev & (mask & g)[pc.ci])) for g in groups]
    total = int(np.sum(ev & mask[pc.ci]))
    out = dict(events=total, by_group=sizes)
    if total < 100 or min(sizes) < 30:
        out["too_few"] = True
        return out
    if inside:
        X, y, t, r, nt, _ = design(D, pc, mask, tested, cats, repo_covs=False, **kw)
        o = np.argsort(r, kind="stable")
        X, y, t, r = X[o], y[o], t[o], r[o]
        tot = np.bincount(r, weights=y, minlength=D.N)
        keep = tot[r] > 0
        X, y, t, r = X[keep], y[keep], t[keep], r[keep]
        _, g = np.unique(r, return_inverse=True)
        nz = X.std(axis=0) > 0
        X = X[:, nz]
        beta, V = core.cond_poisson(X, y, t, g, int(g.max()) + 1)
        idx = list(range(nt))
    else:
        X, y, t, r, nt, info = design(D, pc, mask, tested, cats, **kw)
        beta, mu, H = core.poisson_fit(X, y, np.log(t))
        _, cl = np.unique(r, return_inverse=True)
        V = core.cluster_se(X, y, mu, H, cl, int(cl.max()) + 1)
        idx = list(range(1, nt + 1))
        out["clusters"] = int(cl.max()) + 1
        out["levels"] = info
    out["b"] = [float(beta[i]) for i in idx]
    out["se"] = [float(math.sqrt(V[i, i])) for i in idx]
    return out


def hr(b, se, f=1.0):
    z = abs(b) / (se * f)
    return dict(hr=math.exp(b), lo=math.exp(b - 1.96 * se * f), hi=math.exp(b + 1.96 * se * f),
                p=float(2 * norm.sf(z)), log=b, se=se, factor=f)


# ------------------------------------------------------------------ split controls (N3, N4, N5)
G = {}


def _n3(split_range):
    X, y, logt, rc, cl, ncl, coins, beta0 = G["n3"]
    out = []
    for s in range(*split_range):
        Xs = np.column_stack([X, coins[s][rc]])
        b, mu, H = core.poisson_fit(Xs, y, logt, np.r_[beta0, 0.0], tol=1e-7)
        V = core.cluster_se(Xs, y, mu, H, cl, ncl)
        out.append(abs(b[-1]) / (1.96 * math.sqrt(V[-1, -1])))
        out.append(b[-1])
    return out


def _n4(split_range):
    X, y, t, g, ng, pair, npair = G["n4"]
    out = []
    beta0 = None
    for s in range(*split_range):
        coin = np.random.default_rng([SEED, 4, s]).integers(0, 2, npair)
        Xs = np.column_stack([X, coin[pair]])
        b, V = core.cond_poisson(Xs, y, t, g, ng, None if beta0 is None else np.r_[beta0, 0.0], tol=1e-7)
        if beta0 is None:
            beta0 = b[:-1]
        out.append(abs(b[-1]) / (1.96 * math.sqrt(V[-1, -1])))
        out.append(b[-1])
    return out


def split_summary(res):
    a = np.array(res).reshape(-1, 2)
    ratio, b = a[:, 0], a[:, 1]
    return dict(factor=max(1.0, float(np.quantile(ratio, 0.95))), share_significant=float(np.mean(ratio > 1)),
                geo_mean_hr=float(math.exp(b.mean())), splits=len(a))


def n3_n4(D, pc, mask):
    X, y, t, r, _, _ = design(D, pc, mask, [], [])
    _, cl = np.unique(r, return_inverse=True)
    rng = np.random.default_rng([SEED, 3])
    coins = rng.integers(0, 2, (NSPLIT, D.N)).astype(np.float64)
    beta0 = core.poisson_fit(X, y, np.log(t))[0]
    G["n3"] = (X, y, np.log(t), r, cl, int(cl.max()) + 1, coins, beta0)
    chunks = [(i, min(i + 500, NSPLIT)) for i in range(0, NSPLIT, 500)]
    with Pool(6) as pool:
        n3 = split_summary([x for part in pool.map(_n3, chunks) for x in part])
    log("N3", n3)
    # N4: cells by repository x folder x age x period, conditional on the repository
    sel = mask[pc.ci]
    ci = pc.ci[sel]
    ev = pc.event[sel].astype(float)
    X6, y6, t6, r6 = None, None, None, None
    age, per = pc.age[sel].astype(np.int64), pc.period[sel].astype(np.int64)
    for arr in (age, per):
        counts = np.bincount(arr, weights=ev, minlength=6)
        present = np.flatnonzero(np.bincount(arr, minlength=6))
        lut = np.zeros(6, np.int64)
        lut[present] = core.merge_levels([counts[i] for i in present])
        arr[:] = lut[arr]
    pairkey = D.repo[ci] * (D.nfolder + 1) + D.folder[ci]
    _, pairid = np.unique(pairkey, return_inverse=True)
    key = (pairid * 6 + age) * 6 + per
    _, first, inv = np.unique(key, return_index=True, return_inverse=True)
    y = np.bincount(inv, weights=ev)
    t = np.bincount(inv, weights=pc.months[sel])
    r = D.repo[ci][first]
    cols = []
    for arr in (age, per):
        ref = int(np.argmax(np.bincount(arr, weights=ev)))
        a = arr[first]
        cols += [(a == l).astype(float) for l in np.unique(a) if l != ref]
    X = np.column_stack(cols)
    pair = pairid[first]
    tot = np.bincount(r, weights=y, minlength=D.N)
    keep = tot[r] > 0
    X, y, t, r, pair = X[keep], y[keep], t[keep], r[keep], pair[keep]
    o = np.argsort(r, kind="stable")
    X, y, t, r, pair = X[o], y[o], t[o], r[o], pair[o]
    _, g = np.unique(r, return_inverse=True)
    _, pair = np.unique(pair, return_inverse=True)
    G["n4"] = (X, y, t, g, int(g.max()) + 1, pair, int(pair.max()) + 1)
    with Pool(6) as pool:
        n4 = split_summary([x for part in pool.map(_n4, chunks) for x in part])
    log("N4", n4)
    return n3, n4, coins


def n5(D, coins, per_repo, setmask):
    """per_repo: {name: (num, den)} over the repositories of D. Widening factor per number."""
    idx = np.flatnonzero(setmask)
    N = len(idx)
    rng = np.random.default_rng([SEED, 5])
    W = np.stack([np.bincount(rng.integers(0, N, N), minlength=N) for _ in range(4000)]).astype(np.float64)
    res = {}
    for name, (num, den) in per_repo.items():
        num, den = num[idx], den[idx]
        tn, td = W @ num, W @ den
        ratios, sig = [], 0
        for s0 in range(0, NSPLIT, 500):
            S = coins[s0:s0 + 500][:, idx].T
            an, ad = num[:, None] * S, den[:, None] * S
            Bn, Bd = W @ an, W @ ad
            On, Od = tn[:, None] - Bn, td[:, None] - Bd
            with np.errstate(invalid="ignore", divide="ignore"):
                d = Bn / Bd - On / Od
                an1, ad1 = an.sum(0), ad.sum(0)
                e = an1 / ad1 - (num.sum() - an1) / (den.sum() - ad1)
            ok = np.isfinite(e) & (np.mean(np.isfinite(d), axis=0) >= 0.95)
            d = np.where(np.isfinite(d), d, np.nan)[:, ok]
            e = e[ok]
            if not len(e):
                continue
            q = np.nanquantile(d, [0.025, 0.975], axis=0) if np.isnan(d).any() else np.quantile(d, [0.025, 0.975], axis=0)
            r = np.where(e > 0, e - q[0], q[1] - e)
            with np.errstate(invalid="ignore", divide="ignore"):
                ratios += np.where(r > 0, np.abs(e) / r, np.inf).tolist()
        if len(ratios) < NSPLIT / 2:
            res[name] = dict(factor=1.0, splits=len(ratios), note="too few usable splits")
            continue
        a = np.array(ratios)
        res[name] = dict(factor=max(1.0, float(np.quantile(a, 0.95))), share_significant=float(np.mean(a > 1)), splits=len(a))
    return res


# ------------------------------------------------------------------ ratio metrics over repositories
class Ratios:
    def __init__(self, D):
        self.D = D
        self.items = {}

    def add(self, name, num, den, both=True, scale=1.0, **meta):
        num, den = np.asarray(num, float), np.asarray(den, float)
        self.items[name] = (num * scale, den, meta)
        if both:
            has = den > 0
            share = np.zeros_like(num)
            share[has] = num[has] / den[has] * scale
            self.items[name + "|by_repo"] = (share, has.astype(float), meta)


def boot(M, setmask, B=NBOOT, seed=(SEED, 1)):
    """M: (N, K). Draws of the column sums, repositories of the set drawn with replacement."""
    idx = np.flatnonzero(setmask)
    n = len(idx)
    Ms = M[idx]
    rng = np.random.default_rng(list(seed))
    out = np.empty((B, M.shape[1]), np.float32)
    for s in range(0, B, 2000):
        b = min(2000, B - s)
        draws = rng.integers(0, n, (b, n)) + n * np.arange(b)[:, None]
        W = np.bincount(draws.ravel(), minlength=n * b).reshape(b, n).astype(np.float64)
        out[s:s + b] = W @ Ms
    return out


class Boot:
    def __init__(self, R, setmask, names, B=NBOOT):
        self.R, self.setmask = R, setmask
        self.names = list(names)
        M = np.column_stack([R.items[n][k] for n in self.names for k in (0, 1)])
        self.draws = boot(M, setmask, B)
        self.pos = {n: i for i, n in enumerate(self.names)}

    def ratio_draws(self, name):
        i = self.pos[name]
        num, den = self.draws[:, 2 * i].astype(float), self.draws[:, 2 * i + 1].astype(float)
        ok = den > 0
        return num[ok] / den[ok]

    def est(self, name, factor=1.0, null=None, loo=True):
        num, den, meta = self.R.items[name]
        m = self.setmask
        sn, sd = num[m].sum(), den[m].sum()
        if sd <= 0:
            return dict(est=None, num=float(sn), den=float(sd))
        e = sn / sd
        d = self.ratio_draws(name)
        lo, hi = np.quantile(d, [0.025, 0.975])
        out = dict(est=float(e), lo=float(e + factor * (lo - e)), hi=float(e + factor * (hi - e)), num=float(sn), den=float(sd))
        if factor != 1.0:
            out.update(factor=factor, uncorrected=[float(lo), float(hi)])
        if null is not None:
            for k, nl in (("p", e + (null - e) / factor), ("p_uncorrected", null)):
                out[k] = float(min(1.0, 2 * min(np.mean(d <= nl + 1e-12), np.mean(d > nl + 1e-12))))
        nrep = (den > 0) & m
        out["repos"] = int(nrep.sum())
        w = den[m]
        out["effective_repos"] = float(w.sum() ** 2 / (w ** 2).sum())
        if loo:
            rd = sd - den
            with np.errstate(invalid="ignore", divide="ignore"):
                v = np.where(m & (rd > 0), (sn - num) / rd, e)
            i, j = int(np.argmin(v)), int(np.argmax(v))
            far = i if e - v[i] > v[j] - e else j
            top = np.argsort(-np.abs(v - e))[:5]
            keep = m.copy(); keep[top] = False
            out["without_one"] = dict(min=float(v[i]), max=float(v[j]), repo=self.R.D.names[far], value=float(v[far]),
                                      without_five=float(num[keep].sum() / den[keep].sum()) if den[keep].sum() else None)
            out["outside_ci_without_one"] = bool(v[i] < out["lo"] or v[j] > out["hi"])
        return out


# ------------------------------------------------------------------ slopes
def slope(q, stale, age, repo, inside):
    """least squares of left-stale on quarter number with age bands; clustered by repository"""
    if len(q) == 0:
        return dict(too_few=True, n=0)
    n, ns = len(q), int(stale.sum())
    out = dict(breaking=n, left_stale=ns, corrected=n - ns)
    if n < 100 or ns < 30 or n - ns < 30:
        out["too_few"] = True
        return out
    band = np.array([core.age_band(a, [7, 30, 90, 180]) for a in age])
    cols = [q.astype(float)] + [(band == l).astype(float) for l in np.unique(band)[1:]]
    X = np.column_stack(cols)
    y = stale.astype(float)
    _, cl = np.unique(repo, return_inverse=True)
    G_ = int(cl.max()) + 1
    if inside:
        cnt = np.bincount(cl)
        X = X - np.stack([np.bincount(cl, weights=X[:, j]) / cnt for j in range(X.shape[1])], 1)[cl]
        y = y - (np.bincount(cl, weights=y) / cnt)[cl]
    else:
        X = np.column_stack([X, np.ones(n)])
    Hi = np.linalg.pinv(X.T @ X)
    b = Hi @ (X.T @ y)
    r = y - X @ b
    U = np.stack([np.bincount(cl, weights=X[:, j] * r) for j in range(X.shape[1])], 1)
    V = Hi @ (U.T @ U) @ Hi * G_ / (G_ - 1)
    se = math.sqrt(V[0, 0])
    out.update(est=100 * b[0], lo=100 * (b[0] - 1.96 * se), hi=100 * (b[0] + 1.96 * se), se=100 * se, repos=G_)
    return out


def slope_of(D, mask, stale=None, corrected=None, days=None, inside=False):
    stale = D.stale if stale is None else stale
    corrected = D.corrected if corrected is None else corrected
    days = D.days if days is None else days
    bt = D.born + days * core.DAY
    m = mask & (stale | corrected) & (bt > core.Q_EDGES[0])
    q = np.searchsorted(core.Q_EDGES, bt[m], side="left") - 1
    return slope(q, stale[m], days[m], D.repo[m], inside)


def shuffled(D, mask, reps=5000, recompute_age=False):
    """N2: dates of the breaking commits dealt out again inside each repository; slope inside repositories"""
    bt = D.born + D.days * core.DAY
    m = mask & (D.stale | D.corrected) & (bt > core.Q_EDGES[0])
    idx = np.flatnonzero(m)
    key = D.repo[idx] * 10_000_000 + D.break_commit[idx]
    u, first, inv = np.unique(key, return_index=True, return_inverse=True)
    crepo = D.repo[idx][first]
    cq = np.searchsorted(core.Q_EDGES, bt[idx][first], side="left") - 1
    age = D.days[idx]
    band = np.array([core.age_band(a, [7, 30, 90, 180]) for a in age])
    cl = np.unique(D.repo[idx], return_inverse=True)[1]
    cnt = np.bincount(cl)
    Z = np.column_stack([(band == l).astype(float) for l in np.unique(band)[1:]])
    demean = lambda v: v - (np.bincount(cl, weights=v) / cnt)[cl]
    Z = np.column_stack([demean(Z[:, j]) for j in range(Z.shape[1])])
    Qz = np.linalg.qr(Z)[0]
    y = demean(D.stale[idx].astype(float))
    ry = y - Qz @ (Qz.T @ y)
    order = np.argsort(crepo, kind="stable")
    rng = np.random.default_rng([SEED, 2])
    out = []
    for _ in range(reps):
        perm = np.lexsort((rng.random(len(u)), crepo))
        newq = np.empty(len(u), float)
        newq[order] = cq[perm]
        x = demean(newq[inv])
        rx = x - Qz @ (Qz.T @ x)
        out.append(100 * (rx @ ry) / (rx @ rx))
    a = np.array(out)
    return dict(mean=float(a.mean()), q025=float(np.quantile(a, 0.025)), q975=float(np.quantile(a, 0.975)), shuffles=reps)


# ------------------------------------------------------------------ label error (approximation, see report)
NOT_REAL = {(True, 0): (15, 60), (True, 1): (11, 64), (True, 2): (11, 64), (False, 0): (7, 90),
            (False, 1): (7, 90), (False, 2): (7, 90)}  # (instruction file?, kind): (not real, real)


def undo(D, rep, mode):
    """returns masks (dropped, still_true, corrected) of stale claims whose event is undone"""
    rng = np.random.default_rng([SEED, 9, rep])
    share = {k: rng.beta(a + 0.5, b + 0.5) for k, (a, b) in NOT_REAL.items()}
    st = np.flatnonzero(D.stale)
    key = D.repo[st] * 10_000_000 + D.break_commit[st]
    u, inv = np.unique(key, return_inverse=True)
    draw = rng.random(len(u))[inv]
    how = rng.integers(0, 3, len(u))[inv] if mode == "thirds" else np.full(len(st), dict(drop=0, true=1, corr=2)[mode])
    p = np.array([share[(bool(D.agent[j]), int(D.kind[j]))] for j in st])
    un = draw < p
    masks = []
    for h in range(3):
        m = np.zeros(D.n, bool)
        m[st[un & (how == h)]] = True
        masks.append(m)
    return masks


def altered(D, rep, mode):
    drop, true, corr = undo(D, rep, mode)
    stale = D.stale & ~(drop | true | corr)
    days = D.days.copy()
    comp = D.comp.copy()
    for j in np.flatnonzero(true):
        c = D.claims[j]
        if c["repair"] == "removed":
            days[j] = D.days[j] + D.repair_days[j]
            comp[j] = True
        elif c["repair"] == "merged":
            days[j] = D.days[j] + D.repair_days[j]
        else:
            days[j] = D.observed[j]
    comp = comp | corr
    corrected = D.corrected | corr
    return dict(drop=drop, true=true, corr=corr, stale=stale, days=days, comp=comp, corrected=corrected)


def rubin(ests):
    b = np.array([e[0] for e in ests])
    w = np.mean([e[1] ** 2 for e in ests])
    m = len(b)
    return float(b.mean()), float(math.sqrt(w + (1 + 1 / m) * b.var(ddof=1)))
