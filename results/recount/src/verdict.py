"""Apply the plan's verdict rules (sections 3, 8.8) to work/main.json; assemble RESULTS.json."""
import json, math, pickle, sys
import numpy as np
from scipy.stats import norm
import core
from analyze import Data, slope, shuffled, SEED

R = json.load(open("work/main.json"))
M, H, F = R["metrics"], R["hazards"], R["factors"]


def answer(h, level, predicted=None):
    if h["p"] < level:
        if predicted is None:
            return "supported"
        return "supported" if (h["hr"] - 1) * predicted > 0 else "contradicted"
    if h["lo"] <= 1 <= h["hi"] and h["lo"] >= 0.67 and h["hi"] <= 1.50:
        return "alike"
    return "undecided"


def samples(k, null=0.0):
    a, b = H["cohort"][k], H["fresh"][k]
    sa = (math.log(a["hi"]) - math.log(a["lo"])) / 3.92
    sb = (math.log(b["hi"]) - math.log(b["lo"])) / 3.92
    z = (math.log(a["hr"]) - math.log(b["hr"])) / math.hypot(sa, sb)
    p = float(2 * norm.sf(abs(z)))
    opposite = math.log(a["hr"]) * math.log(b["hr"]) < 0
    return dict(cohort=a["hr"], fresh=b["hr"], p_difference=p, contradict=bool(p < 0.05 and opposite))


h4a, h4b = M["pooled"]["path|h4_combined_struct"], M["pooled"]["path|h4_combined_struct|by_repo"]
above = [x["p"] for x in (h4a, h4b) if x["est"] > 0.02]
h4p = min(1.0, 2 * min(above)) if above else max(h4a["p"], h4b["p"])
pv = {"H2d": H["pooled"]["h2d"]["p"], "H3a": H["pooled"]["h3a"]["p"], "H3b": H["pooled"]["h3b"]["p"], "H4": h4p}
holm = core.holm(pv)
B = {}
for name, k, pred in (("H2d", "h2d", None), ("H3a", "h3a", 1), ("H3b", "h3b", None)):
    level, sig = holm[name]
    h = H["pooled"][k]
    before = answer(h, level if sig or h["p"] >= level else -1, pred)
    f = F["pooled"]["hazard"]
    loo = R["loo_hazards"][k]
    changed = []
    for i, (b, se) in enumerate(loo["_refits"]):
        x = dict(hr=math.exp(b), lo=math.exp(b - 1.96 * f * se), hi=math.exp(b + 1.96 * f * se), p=2 * norm.sf(abs(b) / (f * se)))
        if answer(x, level, pred) != before:
            changed.append(x)
    five = answer(loo["without_five"], level, pred)
    e1 = {m: answer(v[{"h2d": "h2d", "h3a": "h3a", "h3b": "h3b"}[k]], level, pred)
          for m, v in R["label_error_E1_approx"].items()}
    s = samples(k)
    final = before
    reasons = []
    if before != "undecided":
        if changed:
            reasons.append("repository")
        if any(v != before for v in e1.values()):
            reasons.append("label error (approximation)")
        if s["contradict"]:
            reasons.append("samples")
        if reasons:
            final = "not established"
    B[name] = dict(estimate=h, holm_level=level, holm_significant=sig, before_checks=before, final=final, reasons=reasons,
                   repositories_that_change_answer=len(changed), answer_without_five=five, label_error_answers=e1,
                   samples=s, without_one_range=[loo["hr_min"], loo["hr_max"]], most_influential=loo["repo"],
                   small=bool(h["lo"] >= 0.67 and h["hi"] <= 1.5 and before == "supported"))
level, sig = holm["H4"]
both_below = h4a["est"] < 0.02 and h4b["est"] < 0.02
before = "supported" if both_below and sig else ("contradicted" if above and sig else "undecided")
loo_bad = [x for v in R["loo_h4"].values() for x in v if not (x["est"] < 0.02 and x["p"] < level)]
e1 = {m: bool(v["h4"]["est"] < 0.02 and v["h4|by_repo"]["est"] < 0.02 and max(v["h4"]["p"], v["h4|by_repo"]["p"]) < level)
      for m, v in R["label_error_E1_approx"].items()}
sm = {}
for n in ("path|h4_combined_struct", "path|h4_combined_struct|by_repo"):
    a, b = M["cohort"][n], M["fresh"][n]
    z = (a["est"] - b["est"]) / math.hypot((a["hi"] - a["lo"]) / 3.92, (b["hi"] - b["lo"]) / 3.92)
    sm[n] = dict(cohort=a["est"], fresh=b["est"], p_difference=float(2 * norm.sf(abs(z))),
                 opposite_sides_of_margin=bool((a["est"] - 0.02) * (b["est"] - 0.02) < 0))
reasons = []
if before == "supported":
    if loo_bad:
        reasons.append("repository")
    if not all(e1.values()):
        reasons.append("label error (approximation)")
    if any(v["p_difference"] < 0.05 and v["opposite_sides_of_margin"] for v in sm.values()):
        reasons.append("samples")
B["H4"] = dict(by_use=h4a, by_repository=h4b, p=h4p, holm_level=level, holm_significant=sig, before_checks=before,
               final="not established" if reasons else before, reasons=reasons, without_one_failures=len(loo_bad),
               label_error_holds=e1, samples=sm)
R["B_confirmatory"] = B

# C: the seven findings
C = {}


def status(intervals, null, side):
    """side +1: expected above null"""
    if all((lo - null) * side > 0 and (hi - null) * side > 0 for lo, hi in intervals):
        return "replicated"
    if any((lo - null) * side < 0 and (hi - null) * side < 0 for lo, hi in intervals):
        return "the opposite"
    return "not replicated"


def finding(name, intervals, null, side, loo_ok, e1_ok, sample_est):
    before = status(intervals, null, side)
    reasons = []
    if before != "not replicated":
        if not loo_ok:
            reasons.append("repository")
        if not e1_ok:
            reasons.append("label error (approximation)")
    C[name] = dict(before_checks=before, final="not established" if reasons else before, reasons=reasons,
                   samples=sample_est, intervals=intervals)


for name, k in (("versions_vs_paths_HR", "kinds_version"), ("first_30_days_HR", "early")):
    h = H["pooled"][k]
    loo = R["loo_hazards"][k]
    e1ok = all(v[k]["lo"] > 1 for v in R["label_error_E1_approx"].values())
    finding(name, [(h["lo"], h["hi"])], 1, 1, loo["lo_range"][0] > 1, e1ok, samples(k))
    C[name].update(estimate=h, without_one=[loo["hr_min"], loo["hr_max"]], most_influential=loo["repo"],
                   without_five=loo["without_five"])
for kn in ("path", "command"):
    s = R["slopes"][f"pooled|{kn}"]
    n2 = s["N2_shuffled"]
    outside = not (n2["q025"] <= s["inside"]["est"] <= n2["q975"])
    l = R["loo_slopes"]
    loo_ok = l[f"{kn}|all"]["highest_upper_end"] < 0 and l[f"{kn}|inside"]["highest_upper_end"] < 0
    e1ok = all(v[f"slope|{kn}|{w}"]["hi"] < 0 for v in R["label_error_E1_approx"].values() for w in ("all", "inside"))
    nm = f"slope_left_stale_{kn}"
    finding(nm, [(s[w]["lo"], s[w]["hi"]) for w in ("all", "inside")], 0, -1, loo_ok, e1ok,
            {x: {w: R["slopes"][f"{x}|{kn}"][w]["est"] for w in ("all", "inside")} for x in ("cohort", "fresh")})
    if not outside and C[nm]["before_checks"] == "replicated":
        C[nm].update(before_checks="not replicated", final="not replicated")
    C[nm].update(all=s["all"], inside=s["inside"], shuffled=n2, outside_shuffled_range=outside,
                 without_one={w: l[f"{kn}|{w}"] for w in ("all", "inside")})
for nm, metric, null, side, e1key in (("ttl30_recall_paths", "path|ttl30|recall", 0.95, -1, "recall"),
                                      ("touch_minus_age30_false_alarms", "path|fa_touched_struct_minus_age30", 0, -1, "fa30"),
                                      ("touch_minus_age90_false_alarms", "path|fa_touched_struct_minus_age90", 0, -1, "fa90")):
    vals = [M["pooled"][metric], M["pooled"][metric + "|by_repo"]]
    loo_ok = all((v["without_one"]["max"] < null if side < 0 else v["without_one"]["min"] > null) for v in vals)
    e1ok = all(v[e1key]["hi"] < null and v[e1key + "|by_repo"]["hi"] < null for v in R["label_error_E1_approx"].values())
    finding(nm, [(v["lo"], v["hi"]) for v in vals], null, side, loo_ok, e1ok,
            {x: [M[x][metric]["est"], M[x][metric + "|by_repo"]["est"]] for x in ("cohort", "fresh")})
    C[nm].update(by_use=vals[0], by_repository=vals[1])
R["C_findings"] = C

# choices that need the claim data: slope interval by bootstrap, shuffles with the age recomputed
repos, _ = pickle.load(open("work/data.pkl", "rb"))
D = Data(repos)
extra = {}
bt = D.born + D.days * core.DAY
for k, kn in enumerate(("path", "command")):
    br = D.agent & (D.kind == k) & (D.stale | D.corrected) & (bt > core.Q_EDGES[0])
    q = (np.searchsorted(core.Q_EDGES, bt[br], side="left") - 1).astype(float)
    y = D.stale[br].astype(float)
    band = np.array([core.age_band(a, [7, 30, 90, 180]) for a in D.days[br]])
    X = np.column_stack([q] + [(band == l).astype(float) for l in range(1, 5)])
    repo = D.repo[br]
    u, cl = np.unique(repo, return_inverse=True)
    G = len(u)
    for inside in (False, True):
        Z, t = X, y
        if inside:
            cnt = np.bincount(cl)
            Z = X - np.stack([np.bincount(cl, weights=X[:, j]) / cnt for j in range(X.shape[1])], 1)[cl]
            t = y - (np.bincount(cl, weights=y) / cnt)[cl]
        else:
            Z = np.column_stack([X, np.ones(len(y))])
        XX = np.zeros((G, Z.shape[1], Z.shape[1]))
        np.add.at(XX, cl, Z[:, :, None] * Z[:, None, :])
        Xy = np.zeros((G, Z.shape[1]))
        np.add.at(Xy, cl, Z * t[:, None])
        rng = np.random.default_rng([SEED, 12])
        vals = []
        for _ in range(4000):
            w = np.bincount(rng.integers(0, G, G), minlength=G)
            vals.append(100 * (np.linalg.pinv(np.tensordot(w, XX, 1)) @ (w @ Xy))[0])
        extra[f"bootstrap_slope|{kn}|{'inside' if inside else 'all'}"] = [float(np.quantile(vals, .025)),
                                                                          float(np.quantile(vals, .975))]
    # slope without claim age
    for inside in (False, True):
        Z = q[:, None]
        t = y
        if inside:
            cnt = np.bincount(cl)
            Z = Z - (np.bincount(cl, weights=q) / cnt)[cl][:, None]
            t = y - (np.bincount(cl, weights=y) / cnt)[cl]
        else:
            Z = np.column_stack([Z, np.ones(len(y))])
        extra[f"slope_without_age|{kn}|{'inside' if inside else 'all'}"] = float(100 * np.linalg.lstsq(Z, t, rcond=None)[0][0])
R["extra_choices"] = extra
for v in R["loo_hazards"].values():
    v.pop("_refits")
try:
    R["variant_without_copy_rule"] = {k: v for k, v in json.load(open("work/nocopy.json")).items()
                                      if k in ("funnel", "A_sample", "hazards", "D_rates_2026", "metrics", "slopes", "factors")}
except FileNotFoundError:
    print("no nocopy result yet")
json.dump(R, open("RESULTS.json", "w"), indent=1)
for k, v in B.items():
    print(k, v["before_checks"], v["final"], v["reasons"], v["holm_level"])
for k, v in C.items():
    print(k, v["before_checks"], v["final"], v["reasons"])
print(json.dumps(extra, indent=1))
