"""Three looks that the blind recount of the results led to, made with the study's own programs.

    python -m ntr.draws RUN [RUN ...] --held-out      writes results/afterwards/draws.json

Added on 25 December 2026, after the results were known and after the recount had been read. Nothing here is part of the plan and nothing gets a verdict.

1. `cap`: sensitivity S1 counts at most 50 statements of a kind per repository, drawn by lot. The recount's hazard ratios under this choice were not the study's (1.33 against 1.28 for README and
   CONTRIBUTING). Two things differ: the lot, and what is drawn from. The study draws from every statement of the kind that was ever found and then keeps those that were true when written; the recount
   draws from the statements that are analysed. Here both rules are drawn DRAWS times, to see how much each of the two matters.
2. `old statements`: the trend of the share left stale for one fixed set of statements, those written before 1 October 2025.
3. `fixed panel`: the same trend in one fixed set of repositories, those with a notes file before 1 October 2025 and with commits in all five quarters.
"""

from __future__ import annotations

import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import rates, study
from .afterwards import ADDED
from .counts import counts
from .paths import ROOT

DRAWS = 200
EDGE = rates.QUARTERS[1][1]  # 1 October 2025, 00:00 UTC
MODELS = {"H2d": ("group/path", "doc"), "H3a": ("repair_kinds", "command"), "H3b": ("repair_kinds", "version"), "versions against paths": ("kinds", "version")}
RULES = {"study": "50 drawn from all statements of the kind, then those that were true when written", "recount": "50 drawn from the statements that are analysed"}
G: dict = {}


def cells(L: np.ndarray, found: dict, rule: str) -> list[tuple[int, np.ndarray]]:
    """One entry per repository, group and kind: how many statements the lot is drawn from, and the rows of L that are among them."""
    by = defaultdict(list)
    for j, (i, g, k) in enumerate(L[:, :3].astype(int).tolist()):
        if rule == "study" or L[j, 5] == 0:
            by[i, g, k].append(j)
    return [(found[c] if rule == "study" else len(js), np.array(js)) for c, js in sorted(by.items())]


def draw(where: list[tuple[int, np.ndarray]], rng) -> np.ndarray:
    keep = [js if n <= study.CAP else js[(p := rng.choice(n, study.CAP, replace=False))[p < len(js)]] for n, js in where]
    return np.sort(np.concatenate(keep))


def one(job: tuple[str, int]) -> dict:
    rule, s = job
    L, C, covars, extra, repairs, broke, fresh_of = G["inputs"]
    keep = draw(G[rule], np.random.default_rng([study.SEED, s]))
    at = [G["repair of"][j] for j in keep.tolist() if j in G["repair of"]]
    m = study.models(L[keep], C[keep], [covars[j] for j in keep], [extra[j] for j in keep], [repairs[a] for a in at], [broke[a] for a in at], fresh_of, only={x for x, _ in MODELS.values()})
    return {h: (x["hr"], x["se"]) for h, (model, v) in MODELS.items() if (x := m[model]["hazard_ratio"][v])}


def spread(got: list[dict], factor: float) -> dict:
    out = {}
    for h in MODELS:
        b, se = np.log([g[h][0] for g in got]), factor * np.array([g[h][1] for g in got])
        lo, hi = np.exp(b - 1.96 * se), np.exp(b + 1.96 * se)
        q = lambda v: [round(float(x), 4) for x in np.quantile(v, [0.025, 0.5, 0.975])]
        out[h] = {"hazard_ratio_2.5_50_97.5": q(np.exp(b)), "lower_end": q(lo), "upper_end": q(hi), "draws": len(got),
                  "draws_with_an_interval_above_1": int((lo > 1).sum()), "draws_with_an_interval_below_1": int((hi < 1).sum())}
    return out


def panel(runs: list[str], skip: set[str]) -> set[str]:
    """Repositories with a followed notes file before EDGE and with commits in every quarter from 2025Q4 on."""
    why, _ = study.excluded_files(runs)
    out = set()
    for fn in study.stream_files(runs):
        d = json.load(gzip.open(fn))
        name, hist = d["meta"]["full_name"], d.get("history") or {}
        if name.lower() in skip or not hist.get("rows"):
            continue
        first = [f["first_time"] for f in hist["files"] if f["group"] == "agent" and (name, f["fid"]) not in why and (name, f.get("file")) not in why]
        t = np.array(hist["chain"]["times"], dtype=float)
        if first and min(first) <= EDGE and all(((t > lo) & (t <= hi)).any() for _, lo, hi in rates.QUARTERS[1:]):
            out.add(name)
    return out


def trend(rows: dict, keep: np.ndarray) -> dict:
    t = rates.share_trend(*(rows[k][keep] for k in ("left", "when", "age", "repo")))
    if not t["fitted"]:
        return t
    return {"breaking_changes": t["breaking_changes"], "repositories": t["repositories"], "share_left_stale": {q: x["crude"] for q, x in t["share_left_stale"].items()} if "share_left_stale" in t else None,
            "all": t["adjusted_for_claim_age"], "inside repositories": t["adjusted_for_claim_age, inside repositories"]}


def main(argv: list[str]) -> None:
    runs = [a for a in argv if not a.startswith("--")]
    skip = study.seen_before() if "--held-out" in argv else set()
    study.B_CURVE, study.B = 10, 100  # no interval of the study is kept
    found: Counter = Counter()

    def note(items, key, name):  # stands where the study draws its lot: counts what there is to draw from, and takes nothing away
        if items and "born_verdict" in items[0]:
            found.update((name, g, k) for g, k in map(key, items))
        return items

    real, study.capped = study.capped, note
    v: dict = {}
    try:
        out = study.run(runs, with_cox=False, skip=skip, variant="S1", vectors=v)
    finally:
        study.capped = real
    assert counts(out) == counts(json.loads((ROOT / "results/held-out/study.json").read_text())), "the statements are not those of the published results"
    L, C, covars, extra, repairs, broke, fresh_of = G["inputs"] = v["model inputs"]
    at = [j for j in range(len(L)) if L[j, 4] == 1 and L[j, 5] == 0]
    assert len(at) == len(repairs) and all(int(L[j, 0]) == r[0] and study.KINDS[int(L[j, 2])] == r[2] for j, r in zip(at, repairs)), "repairs and statements do not match"
    G["repair of"] = {j: a for a, j in enumerate(at)}
    repos = v["repos"]
    index = {r: i for i, r in enumerate(repos)}
    by_index = {(index[name], study.GROUPS.index(g), study.KINDS.index(k)): n for (name, g, k), n in found.items()}
    for rule in RULES:
        G[rule] = cells(L, by_index, rule)
    factor = json.loads((ROOT / "results/held-out/controls.json").read_text())["calibrated"]["factor_on_hazard_ratios"]
    cap = {}
    with ProcessPoolExecutor(int(os.environ.get("NTR_WORKERS", 5))) as pool:  # forked: the rows are shared
        for rule, says in RULES.items():
            cap[rule] = {"rule": says, "statements_left": int(len(draw(G[rule], np.random.default_rng([study.SEED, 0])))), **spread(list(pool.map(one, [(rule, s) for s in range(DRAWS)], chunksize=5)), factor)}
            print(rule, json.dumps(cap[rule]), flush=True)
    chosen = panel(runs, skip)
    inside = np.array([r in chosen for r in repos])
    old, fixed = {}, {}
    for k in study.KINDS:
        rows = v["breaking changes", f"agent/{k}"][0]
        full = trend(rows, np.ones(len(rows["left"]), bool))
        said = out["breaking_changes"][f"agent/{k}"]["trend_of_share_left_stale"]["not corrected in the breaking commit"]
        assert full["inside repositories"] == said["adjusted_for_claim_age, inside repositories"]
        old[k] = trend(rows, rows["when"] - rows["age"] * 86400 < EDGE)
        fixed[k] = trend(rows, inside[rows["repo"]])
    res = {"added": ADDED + ", and after the blind recount had been read", "factor_on_standard_errors": factor, "cap": cap, "old statements": old, "fixed panel": {"repositories": int(inside.sum()), **fixed}}
    (ROOT / "results/afterwards/draws.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"old": old, "fixed": res["fixed panel"]}))


if __name__ == "__main__":
    main(sys.argv[1:])
