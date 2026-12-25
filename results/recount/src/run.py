"""usage: run.py data.pkl out.json [--short]   (--short: only the headline numbers, for the choice variants)"""
import json, math, pickle, sys
from multiprocessing import Pool
import numpy as np
import core
from analyze import *  # noqa
import analyze as A

DATA, OUT = sys.argv[1], sys.argv[2]
SHORT = "--short" in sys.argv
repos, funnel = pickle.load(open(DATA, "rb"))
D = Data(repos)
RES = dict(funnel=funnel)
SETS = dict(pooled=np.ones(D.N, bool), cohort=~D.fresh, fresh=D.fresh)
allidx = np.arange(D.n)
kindm = [D.kind == k for k in range(3)]
in_set = {s: m[D.repo] for s, m in SETS.items()}


def save():
    with open(OUT, "w") as fh:
        json.dump(RES, fh, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def decay_pieces(days, stale, keep=None):
    idx = allidx if keep is None else np.flatnonzero(keep)
    return Pieces(idx, D.born[idx], days[idx], stale[idx])


def repair_pieces(stale, repaired):
    idx = np.flatnonzero(stale & D.agent)
    return Pieces(idx, D.born[idx] + D.days[idx] * core.DAY, D.repair_days[idx], repaired[idx])


early_mask = D.agent & kindm[0] & (D.observed >= 180)


def early_pieces(days, stale, keep=None):
    m = early_mask if keep is None else early_mask & keep
    idx = np.flatnonzero(m)
    pc = Pieces(idx, D.born[idx], days[idx], stale[idx], cap=180)
    pc.age = (pc.age >= 2).astype(np.int8)  # 0: days 0-30, 1: days 31-180
    return pc


log("claims", D.n, "repos", D.N)
PC = decay_pieces(D.days, D.stale)
RP = repair_pieces(D.stale, D.repaired)
EP = early_pieces(D.days, D.stale)
log("pieces", len(PC.ci), len(RP.ci), len(EP.ci))

# ------------------------------------------------------------ A. sample
sample = {}
for s, m in SETS.items():
    S = dict(repositories=int(m.sum()))
    for gname, gm in (("instruction", D.agent), ("comparison", ~D.agent)):
        for k, kn in enumerate(KINDS):
            x = gm & kindm[k] & in_set[s]
            S[f"{gname}|{kn}"] = dict(
                claims=int(x.sum()), repos_with_claims=int(len(np.unique(D.repo[x]))), events=int(D.stale[x].sum()),
                repos_with_events=int(len(np.unique(D.repo[x & D.stale]))),
                claim_months=float(np.maximum(D.days[x], 0.01).sum() / 30.44), corrected_at_once=int(D.corrected[x].sum()),
                note_ended_in_breaking_commit=int(D.ended_break[x].sum()), removed_while_true_competing=int(D.comp[x].sum()),
                repaired=int((D.stale & D.repaired)[x].sum()), uses=int(D.rp[x, 0].sum()), stale_uses=int(D.rp[x, 1].sum()))
    sample[s] = S
RES["A_sample"] = sample
x = D.cannot_break & D.agent
RES["control_N1"] = dict(claims=int(x.sum()), gone_stale=int(D.stale[x].sum()))
x = D.agent
RES["control_P2"] = dict(check_use_caught=float(D.rp[x, col("check_use", 0)].sum()), stale=float(D.rp[x, 1].sum()),
                         check_use_checks=float(D.rp[x, col("check_use", 2)].sum()), uses=float(D.rp[x, 0].sum()),
                         never_caught=float(D.rp[x, col("never", 0)].sum()))
save()


# ------------------------------------------------------------ per repository arrays
def per_repo(mask, w=None):
    return np.bincount(D.repo[mask], weights=None if w is None else w[mask], minlength=D.N).astype(float)


def replay_agg(rp):
    out = np.zeros((D.N, 2, 3, rp.shape[1]))
    np.add.at(out, (D.repo[D.has_rp], (~D.agent[D.has_rp]).astype(int), D.kind[D.has_rp]), rp[D.has_rp])
    return out


AGG = replay_agg(D.rp)


def n5_inputs():
    out = {}
    months = np.maximum(D.days, 0.01) / 30.44
    for k, kn in enumerate(KINDS):
        x = D.agent & kindm[k]
        a = AGG[:, 0, k]
        out[f"rate|{kn}"] = (per_repo(x & D.stale), per_repo(x, months))
        out[f"recall|{kn}"] = (a[:, col("ttl30", 0)], a[:, 1])
        out[f"h4|{kn}"] = (a[:, col("combined_struct", 2)] - a[:, col("ttl7", 2)], a[:, 0])
    return out


FACT = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    log("factors", s)
    rm = m[D.repo]
    n3, n4, coins = n3_n4(D, PC, D.agent & kindm[0] & rm)
    n5res = n5(D, coins, n5_inputs(), m)
    FACT[s] = dict(N3=n3, N4=n4, N5=n5res, hazard=max(n3["factor"], n4["factor"]))
    log("N5", {k: round(v["factor"], 3) for k, v in n5res.items()})
RES["factors"] = FACT
save()

# ------------------------------------------------------------ hazard models
cats_k = [(D.ftype, 4), (D.fage, 3)]


def run_model(name, mask, pcs=None, inside=False, days=None, stale=None):
    """returns dict label -> fit of one coefficient"""
    pc, rp, ep = pcs or (PC, RP, EP)
    if name == "h2d":
        m = mask & kindm[0]
        r = fit(D, pc, m, [~D.agent], [], [D.agent, ~D.agent], inside)
        return {"h2d": pick(r, 0)}
    if name in ("kinds", "repair"):
        p = pc if name == "kinds" else rp
        m = mask & D.agent
        r = fit(D, p, m, [kindm[1], kindm[2]], cats_k, kindm, inside)
        a, b = ("kinds_command", "kinds_version") if name == "kinds" else ("h3a", "h3b")
        return {a: pick(r, 0), b: pick(r, 1)}
    if name == "early":
        m = mask & early_mask
        ev = ep.event & m[ep.ci]
        sizes = [int(np.sum(ev & (ep.age == 0))), int(np.sum(ev & (ep.age == 1)))]
        out = dict(events=sum(sizes), by_group=sizes)
        if sum(sizes) < 100 or min(sizes) < 30:
            out["too_few"] = True
            return {"early": out}
        lv = np.bincount(ep.age[m[ep.ci]], weights=ep.event[m[ep.ci]].astype(float), minlength=2)
        sign = 1 if lv[1] >= lv[0] else -1  # reference = level with most events
        if not inside:
            X, y, t, r, _, _ = design(D, ep, m, [], [])
            beta, mu, H = core.poisson_fit(X, y, np.log(t))
            _, cl = np.unique(r, return_inverse=True)
            V = core.cluster_se(X, y, mu, H, cl, int(cl.max()) + 1)
            j = 1
        else:
            X, y, t, r, _, _ = design(D, ep, m, [], [], repo_covs=False)
            o = np.argsort(r, kind="stable"); X, y, t, r = X[o], y[o], t[o], r[o]
            keep = np.bincount(r, weights=y, minlength=D.N)[r] > 0
            X, y, t, r = X[keep], y[keep], t[keep], r[keep]
            _, g = np.unique(r, return_inverse=True)
            beta, V = core.cond_poisson(X, y, t, g, int(g.max()) + 1)
            j = 0
        out.update(b=sign * float(beta[j]), se=float(math.sqrt(V[j, j])))
        return {"early": out}


def pick(r, i):
    if r.get("too_few"):
        return r
    return dict(events=r["events"], by_group=r["by_group"], b=r["b"][i], se=r["se"][i])


def fin(r, f):
    if r.get("too_few"):
        return r
    return dict(events=r["events"], events_by_group=r["by_group"], **hr(r["b"], r["se"], f))


NULLBAND = (0.67, 1.50)
MODELS = ["h2d", "kinds", "repair", "early"]
HAZ = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    rm = m[D.repo]
    HAZ[s] = {}
    for name in MODELS:
        for k, r in run_model(name, rm).items():
            HAZ[s][k] = fin(r, FACT[s]["hazard"])
            HAZ[s][k]["uncorrected"] = fin(r, 1.0)
    log("hazards", s, {k: round(v.get("hr", float("nan")), 3) for k, v in HAZ[s].items()})
RES["hazards"] = HAZ
save()

# choices: two-kind models instead of the joint one; cap of 50; inside repositories; exact only
alt = {}
f = FACT["pooled"]["hazard"]
for name, k, lab in (("kinds", 2, "kinds_version"), ("repair", 1, "h3a"), ("repair", 2, "h3b"), ("kinds", 1, "kinds_command")):
    p = PC if name == "kinds" else RP
    m = D.agent & (kindm[0] | kindm[k])
    r = fit(D, p, m, [kindm[k]], cats_k, [kindm[0], kindm[k]])
    alt[f"pairwise|{lab}"] = fin(pick(r, 0), f)
for name in MODELS:
    for k, r in run_model(name, np.ones(D.n, bool), inside=True).items():
        alt[f"inside_repositories|{k}"] = fin(r, f)
    for k, r in run_model(name, D.exact).items():
        alt[f"exact_only|{k}"] = fin(r, f)
    rng = np.random.default_rng([A.SEED, 11])
    order = rng.permutation(D.n)
    key = (D.repo[order] * 3 + D.kind[order]) * 2 + D.agent[order]
    o2 = np.argsort(key, kind="stable")
    ks = key[o2]
    rank = np.arange(D.n) - np.searchsorted(ks, ks, side="left")
    capm = np.zeros(D.n, bool)
    capm[order[o2[rank < 50]]] = True
    for k, r in run_model(name, capm).items():
        alt[f"cap50|{k}"] = fin(r, f)
RES["hazard_alternatives"] = alt
log("alternatives done")
save()


# ------------------------------------------------------------ rates
def rate_arrays(pc, group_kind):
    """per repository: events and claim-months of 2026 quarters, by claim and by repository"""
    sel = group_kind[pc.ci] & (pc.period >= 2)
    ci = pc.ci[sel]
    q = pc.period[sel].astype(np.int64) - 2
    u, inv = np.unique(ci * 4 + q, return_inverse=True)
    ev = np.bincount(inv, weights=pc.event[sel].astype(float))
    mo = np.bincount(inv, weights=pc.months[sel])
    ci, q = u // 4, u % 4
    r = D.repo[ci]
    n = np.bincount(r * 4 + q, minlength=D.N * 4)
    w = 1.0 / n[r * 4 + q]
    agg = lambda v: np.bincount(r * 4 + q, weights=v, minlength=D.N * 4).reshape(D.N, 4)
    return np.hstack([agg(ev), agg(mo), agg(ev * w), agg(mo * w)])


RA = np.hstack([rate_arrays(PC, D.agent & kindm[k]) for k in range(3)])
rates = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    draws = boot(RA, m, seed=(A.SEED, 6))
    tot = RA[m].sum(0)
    for k, kn in enumerate(KINDS):
        for w, wn in enumerate(("by_claim", "by_repo")):
            c = k * 16 + w * 8
            fac = FACT[s]["N5"][f"rate|{kn}"]["factor"] if w == 0 else 1.0
            val = lambda v: 100 * np.mean(v[..., c:c + 4] / v[..., c + 4:c + 8], axis=-1)
            e = float(val(tot))
            lo, hi = np.quantile(val(draws.astype(float)), [0.025, 0.975])
            out = dict(est=e, lo=e + fac * (lo - e), hi=e + fac * (hi - e), factor=fac, uncorrected=[lo, hi],
                       quarters={f"2026Q{i + 1}": float(100 * tot[c + i] / tot[c + 4 + i]) for i in range(4)},
                       quarter_events=[float(tot[c + i]) for i in range(4)] if w == 0 else None,
                       quarter_claim_months=[float(tot[c + 4 + i]) for i in range(4)] if w == 0 else None)
            v = val(tot - RA[m])
            names = np.array(D.names)[m]
            i, j = int(np.argmin(v)), int(np.argmax(v))
            far = i if e - v[i] > v[j] - e else j
            out["without_one"] = dict(min=v[i], max=v[j], repo=str(names[far]), value=v[far])
            out["outside_ci_without_one"] = bool(v[i] < out["lo"] or v[j] > out["hi"])
            rates[f"{s}|{kn}|{wn}"] = out
    del draws
RES["D_rates_2026"] = rates
log("rates done")
save()

# ------------------------------------------------------------ replay metrics and shares
R = Ratios(D)
NOTENDED = {}
for k, kn in enumerate(KINDS):
    a = AGG[:, 0, k]
    uses, stale = a[:, 0], a[:, 1]
    true = uses - stale
    for pol in core.POLICIES:
        c, fa, ch = a[:, col(pol, 0)], a[:, col(pol, 1)], a[:, col(pol, 2)]
        R.add(f"{kn}|{pol}|recall", c, stale)
        R.add(f"{kn}|{pol}|false_alarm", fa, true)
        R.add(f"{kn}|{pol}|checks_per_use", ch, uses)
        R.add(f"{kn}|{pol}|uncaught_per_1000", stale - c, uses, scale=1000)
    R.add(f"{kn}|stale_per_1000_uses", stale, uses, scale=1000)
    for base in ("combined_struct", "combined_struct_no_note"):
        num = a[:, col(base, 2)] - a[:, col("ttl7", 2)]
        R.add(f"{kn}|h4_{base}", num, uses)
    for st in ("touched_struct", "touched_any"):
        for d in (30, 90):
            R.add(f"{kn}|fa_{st}_minus_age{d}", a[:, col(st, 1)] - a[:, col(f"age{d}", 1)], true)
    x = D.agent & kindm[k]
    bt = D.born + D.days * core.DAY
    br = x & (D.stale | D.corrected)
    q = np.searchsorted(core.Q_EDGES, bt, side="left")
    for i in range(1, 6):
        b = br & (q == i)
        R.add(f"{kn}|corrected_share|{core.QNAMES[i]}", per_repo(b & D.corrected), per_repo(b))
        key = D.repo[b] * 10_000_000 + D.break_commit[b]
        u, first, inv = np.unique(key, return_index=True, return_inverse=True)
        sh = np.bincount(inv, weights=D.corrected[b].astype(float)) / np.bincount(inv)
        rr = D.repo[b][first]
        R.add(f"{kn}|corrected_share_by_commit|{core.QNAMES[i]}", np.bincount(rr, weights=sh, minlength=D.N),
              np.bincount(rr, minlength=D.N), both=False)
    s_ = x & D.stale
    R.add(f"{kn}|repaired", per_repo(s_ & D.repaired), per_repo(s_))
    R.add(f"{kn}|repaired_without_note_end", per_repo(s_ & D.repaired & ~D.repair_by_end), per_repo(s_ & ~D.repair_by_end))
    R.add(f"{kn}|repaired_by_note_end_share", per_repo(s_ & D.repair_by_end), per_repo(s_), both=False)
    for d in (1, 30, 180):
        R.add(f"{kn}|repaired_within_{d}_simple", per_repo(s_ & D.repaired & (D.repair_days <= d)), per_repo(s_))

names = list(R.items)
if SHORT:
    names = [n for n in names if any(t in n for t in ("h4_", "ttl30|recall", "fa_touched", "corrected_share", "repaired", "stale_per"))]
metrics = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    log("bootstrap", s, len(names))
    B = Boot(R, m, names)
    out = {}
    for n in names:
        byrepo = n.endswith("|by_repo")
        kn = n.split("|")[0]
        fac, null = 1.0, None
        if not byrepo and n.endswith("|recall"):
            fac = FACT[s]["N5"][f"recall|{kn}"]["factor"]
        if "|h4_" in n:
            null = MARGIN
            if not byrepo:
                fac = FACT[s]["N5"][f"h4|{kn}"]["factor"]
        out[n] = B.est(n, fac, null)
    metrics[s] = out
    del B
RES["metrics"] = metrics
log("metrics done")
save()

# ------------------------------------------------------------ survival at 365 days, repair curves
curves = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    idx0 = np.flatnonzero(m)
    for k, kn in enumerate(KINDS):
        for label, x, tvar, status, hz in (
                ("decay", D.agent & kindm[k] & m[D.repo], D.days, np.where(D.stale, 1, np.where(D.comp, 2, 0)),
                 [30, 90, 180, 365]),
                ("repair", D.agent & kindm[k] & D.stale & m[D.repo], D.repair_days, D.repaired.astype(int),
                 [1, 30, 180, 100000])):
            j = np.flatnonzero(x)
            prep = core.km_prepare(tvar[j], status[j])
            r = D.repo[j]
            base = core.km_eval(prep, np.ones(len(j)), hz)
            rng = np.random.default_rng([A.SEED, 7])
            dr = {h: [] for h in hz}
            for _ in range(2000):
                w = np.bincount(idx0[rng.integers(0, len(idx0), len(idx0))], minlength=D.N).astype(float)
                e = core.km_eval(prep, w[r], hz)
                for h in hz:
                    dr[h].append(e[h][:2])
            # by repository: each claim weighs one over the number of claims of its repository
            cnt = np.bincount(r, minlength=D.N)
            byr = core.km_eval(prep, 1.0 / cnt[r], hz)
            for h in hz:
                q = np.quantile(np.array(dr[h]), [0.025, 0.975], axis=0)
                curves[f"{s}|{kn}|{label}|{h}"] = dict(
                    one_minus_km=base[h][0], km_lo=q[0, 0], km_hi=q[1, 0], cum_incidence=base[h][1], cif_lo=q[0, 1],
                    cif_hi=q[1, 1], at_risk=base[h][2], by_repo_one_minus_km=byr[h][0], by_repo_cum_incidence=byr[h][1])
    log("curves", s)
RES["curves"] = curves
save()


# ------------------------------------------------------------ slopes, N2
def slopes(mask, **kw):
    return {("inside" if i else "all"): slope_of(D, mask, inside=i, **kw) for i in (False, True)}


SL = {}
for s, m in SETS.items():
    if SHORT and s != "pooled":
        continue
    for k, kn in enumerate(KINDS):
        SL[f"{s}|{kn}"] = slopes(D.agent & kindm[k] & m[D.repo])
        if s == "pooled" or not SHORT:
            x = D.agent & kindm[k] & m[D.repo]
            if not SL[f"{s}|{kn}"]["inside"].get("too_few"):
                SL[f"{s}|{kn}"]["N2_shuffled"] = shuffled(D, x)
RES["slopes"] = SL
log("slopes done")
save()
if SHORT:
    sys.exit()

# ------------------------------------------------------------ leave one repository out
_L = {}


def _loo_h(args):
    name, r = args
    return {k: (v.get("b"), v.get("se")) for k, v in run_model(name, D.repo != r).items()}


LOO = {}
with Pool(6) as pool:
    for name in MODELS:
        base = run_model(name, np.ones(D.n, bool))
        evm = {"h2d": D.stale & kindm[0], "kinds": D.stale & D.agent, "repair": D.stale & D.agent & D.repaired,
               "early": D.stale & early_mask}[name]
        cand = np.unique(D.repo[evm])
        res = pool.map(_loo_h, [(name, int(r)) for r in cand], chunksize=2)
        for k, v in base.items():
            b = np.array([x[k][0] for x in res]); se = np.array([x[k][1] for x in res])
            top = cand[np.argsort(-np.abs(b - v["b"]))[:5]]
            five = run_model(name, ~np.isin(D.repo, top))[k]
            i, j = int(np.argmin(b)), int(np.argmax(b))
            far = i if v["b"] - b[i] > b[j] - v["b"] else j
            z = np.abs(b) / (se * f)
            LOO[k] = dict(refits=len(cand), hr_min=math.exp(b[i]), hr_max=math.exp(b[j]), repo=D.names[cand[far]],
                          value=hr(b[far], se[far], f), five=[D.names[x] for x in top], without_five=fin(five, f),
                          all=[dict(repo=D.names[cand[t]], **hr(b[t], se[t], f))
                               for t in np.argsort(-np.abs(b - v["b"]))[:10]],
                          p_range=[float(2 * norm.sf(z.max())), float(2 * norm.sf(z.min()))],
                          lo_range=[float(np.exp(b - 1.96 * f * se).min()), float(np.exp(b - 1.96 * f * se).max())],
                          hi_range=[float(np.exp(b + 1.96 * f * se).min()), float(np.exp(b + 1.96 * f * se).max())])
            LOO[k]["_refits"] = [(float(x), float(y)) for x, y in zip(b, se)]
        log("loo", name, len(cand))
    RES["loo_hazards"] = LOO
    save()

# H4 without each of the most influential repositories (p-value redrawn)
h4loo = {}
for n in ("path|h4_combined_struct", "path|h4_combined_struct|by_repo"):
    num, den, _ = R.items[n]
    e = num.sum() / den.sum()
    v = np.where(den.sum() - den > 0, (num.sum() - num) / np.maximum(den.sum() - den, 1e-9), e)
    top = np.argsort(-np.abs(v - e))[:10]
    fac = FACT["pooled"]["N5"]["h4|path"]["factor"] if not n.endswith("by_repo") else 1.0
    rows = []
    for t in top:
        keep = np.ones(D.N, bool); keep[t] = False
        d = boot(np.column_stack([num, den]), keep, 100_000, (A.SEED, 8)).astype(float)
        d = d[:, 0] / d[:, 1]
        ev = v[t]
        nl = ev + (MARGIN - ev) / fac
        lo, hi = np.quantile(d, [0.025, 0.975])
        rows.append(dict(repo=D.names[t], est=ev, lo=ev + fac * (lo - ev), hi=ev + fac * (hi - ev),
                         p=min(1.0, 2 * min(np.mean(d <= nl), np.mean(d > nl)))))
    h4loo[n] = rows
RES["loo_h4"] = h4loo
save()

# slopes and recall / false alarms without each repository
sl_loo = {}
for k, kn in enumerate(KINDS[:2]):
    x = D.agent & kindm[k]
    bt = D.born + D.days * core.DAY
    br = x & (D.stale | D.corrected) & (bt > core.Q_EDGES[0])
    for inside in (False, True):
        vals = [(slope_of(D, x & (D.repo != r), inside=inside), int(r)) for r in np.unique(D.repo[br])]
        est = np.array([v[0]["est"] for v in vals])
        i, j = int(np.argmin(est)), int(np.argmax(est))
        sl_loo[f"{kn}|{'inside' if inside else 'all'}"] = dict(
            min=est[i], min_repo=D.names[vals[i][1]], max=est[j], max_repo=D.names[vals[j][1]],
            highest_upper_end=max(v[0]["hi"] for v in vals))
        log("slope loo", kn, inside)
RES["loo_slopes"] = sl_loo
save()

# ------------------------------------------------------------ label error E1 (approximation)
E1 = {}
for mode in ("thirds", "drop", "true", "corr"):
    acc = {}

    def put(k, est, se):
        acc.setdefault(k, []).append((est, se))

    for rep in range(20):
        al = altered(D, rep, mode)
        keep = ~al["drop"]
        pcs = (decay_pieces(al["days"], al["stale"], keep), repair_pieces(al["stale"], D.repaired),
               early_pieces(al["days"], al["stale"], keep))
        for name in MODELS:
            for k, r in run_model(name, keep, pcs).items():
                if not r.get("too_few"):
                    put(k, r["b"], r["se"])
        for k, kn in enumerate(KINDS[:2]):
            for i, lab in ((False, "all"), (True, "inside")):
                v = slope_of(D, D.agent & kindm[k] & keep, al["stale"], al["corrected"], al["days"], i)
                if not v.get("too_few"):
                    put(f"slope|{kn}|{lab}", v["est"], v["se"])
        rp = D.rp.copy()
        rp[al["drop"]] = 0
        for j in np.flatnonzero(al["true"]):
            rp[j] = D.rp_true[j]
        for j in np.flatnonzero(al["corr"]):
            rp[j] = D.rp_corr[j]
        a = replay_agg(rp)[:, 0, 0]
        true = a[:, 0] - a[:, 1]
        R2 = Ratios(D)
        R2.add("h4", a[:, col("combined_struct", 2)] - a[:, col("ttl7", 2)], a[:, 0])
        R2.add("recall", a[:, col("ttl30", 0)], a[:, 1])
        for d in (30, 90):
            R2.add(f"fa{d}", a[:, col("touched_struct", 1)] - a[:, col(f"age{d}", 1)], true)
        B = Boot(R2, SETS["pooled"], list(R2.items), B=10_000)
        for n in R2.items:
            d = B.ratio_draws(n)
            num, den, _ = R2.items[n]
            put(n, float(num.sum() / den.sum()), float(d.std()))
    out = {}
    for k, v in acc.items():
        est, se = rubin(v)
        base = k
        if k in ("h2d", "kinds_command", "kinds_version", "h3a", "h3b", "early"):
            out[k] = hr(est, se, f)
        else:
            kk = k.split("|")[0]
            fac = 1.0
            if k == "h4":
                fac = FACT["pooled"]["N5"]["h4|path"]["factor"]
            if k == "recall":
                fac = FACT["pooled"]["N5"]["recall|path"]["factor"]
            out[k] = dict(est=est, lo=est - 1.96 * fac * se, hi=est + 1.96 * fac * se, se=se, factor=fac)
            if k.startswith("h4"):
                out[k]["p"] = float(2 * norm.sf(abs(MARGIN - est) / (se * fac)))
        out[k]["repetitions"] = len(v)
    E1[mode] = out
    log("E1", mode)
    RES["label_error_E1_approx"] = E1
    save()


# ------------------------------------------------------------ E. own checks
def trend(mask):
    bt = D.born + D.days * core.DAY
    q = np.searchsorted(core.Q_EDGES, bt, side="left")
    out = {}
    for k, kn in enumerate(KINDS):
        x = D.agent & kindm[k] & mask
        o = {}
        for i in range(1, 6):
            b = x & (D.stale | D.corrected) & (q == i)
            o[core.QNAMES[i]] = dict(breaking=int(b.sum()), corrected=int((b & D.corrected).sum()),
                                     share=float((b & D.corrected).sum() / b.sum()) if b.sum() else None,
                                     repos=int(len(np.unique(D.repo[b]))))
        o["slope_left_stale"] = slopes(x)
        out[kn] = o
    return out


E = {"main": trend(np.ones(D.n, bool))}
fn = np.array([r["first_note"] if r["first_note"] is not None else 1e18 for r in D.repos])
every = np.array([set(range(1, 6)) <= set(r["periods"]) for r in D.repos])
for lab, edge in (("balanced_note_before_2025Q4", core.Q_EDGES[0]), ("balanced_note_before_2026Q1", core.Q_EDGES[1])):
    m = every & (fn <= edge)
    E[lab] = trend(m[D.repo]); E[lab]["repositories"] = int(m.sum())
br = D.agent & (D.stale | D.corrected)
for lab, w in (("without_10_most_breaking", br), ("without_10_most_events", D.agent & D.stale)):
    E[lab] = {}
    for k, kn in enumerate(KINDS):
        top = np.argsort(-per_repo(w & kindm[k]))[:10]
        E[lab][kn] = trend(~np.isin(D.repo, top))[kn]
        E[lab][kn]["left_out"] = [D.names[i] for i in top]
# size of the breaking commit: claims of instruction files it broke, all kinds
key = D.repo * 10_000_000 + D.break_commit
size = np.zeros(D.n, int)
u, inv = np.unique(key[br], return_inverse=True)
size[br] = np.bincount(inv)[inv]
for cut in (1, 5, 20):
    E[f"only_commits_breaking_at_most_{cut}"] = trend(size <= cut)
E["claims_written_before_2025Q4_only"] = trend(D.born < core.Q_EDGES[0])
q = np.searchsorted(core.Q_EDGES, D.born + D.days * core.DAY, side="left")
nq = np.zeros(D.N, int)
pairs = np.unique(np.stack([D.repo[br & (q >= 1)], q[br & (q >= 1)]]), axis=1)
np.add.at(nq, pairs[0], 1)
E["repos_with_breaks_in_3_or_more_quarters"] = trend((nq >= 3)[D.repo])
# one vote per repository within the balanced panel
m = every & (fn <= core.Q_EDGES[1])
bt = D.born + D.days * core.DAY
pan = {}
for k, kn in enumerate(KINDS):
    pan[kn] = {}
    for i in range(1, 6):
        b = D.agent & kindm[k] & (D.stale | D.corrected) & (q == i) & m[D.repo]
        n_, c_ = per_repo(b), per_repo(b & D.corrected)
        has = n_ > 0
        pan[kn][core.QNAMES[i]] = dict(repos=int(has.sum()), mean_share=float(np.mean(c_[has] / n_[has])) if has.any() else None)
E["balanced_2026Q1_one_vote_per_repository"] = pan
RES["E_checks"] = E
save()
log("done")
