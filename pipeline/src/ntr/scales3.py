"""After looks A1 and A3 of LOOKS-AFTER-REVIEW-3.md were known: their rises in points, as ratios and as odds, with intervals; and the breaking commits that found a partner beside those that found none.
Not planned in that file, and marked so in the result: the stamped rule compares points only.

    python -m ntr.scales3      writes results/after-review-3/scales.json
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np

from .after3 import NAMES, population, quarter
from .before3 import partners
from .commits3 import DIR, breaking
from .placebo import OUT, neighbours

NOTE = "added on 25 December 2026, after looks A1 and A3 were known; outside the rule that was stamped before them, and it decides nothing"
FIRST, LAST = NAMES[0], NAMES[-1]
SAMPLES = (("both", lambda s: True), ("cohort", lambda s: s != "fresh"), ("fresh", lambda s: s == "fresh"))


def three(a, b) -> dict:
    return {"points": 100 * (b - a), "ratio": b / a, "odds_ratio": (b / (1 - b)) / (a / (1 - a))}


def rise(per: dict[str, dict[str, tuple[float, float]]], seed: int = 20261225, draws: int = 4000) -> dict:
    """per: project -> quarter -> (sum of the outcome, number). Intervals from drawing whole projects again."""
    names = sorted(per)
    num, den = (np.array([[per[p].get(q, (0, 0))[j] for q in NAMES] for p in names], float) for j in (0, 1))
    W = np.random.default_rng(seed).multinomial(len(names), np.full(len(names), 1 / len(names)), size=draws).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        B = (W @ num) / (W @ den)
    est = num.sum(0) / den.sum(0)
    ends = lambda x: [round(float(v), 4) for v in np.nanpercentile(x, [2.5, 97.5])]
    b = three(B[:, 0], B[:, -1])
    return {"by_quarter": {q: {"n": int(den[:, j].sum()), "est": round(float(est[j]), 4), "ci": ends(B[:, j])} for j, q in enumerate(NAMES)}, "first_to_last": {k: {"est": round(float(v), 4), "ci": ends(b[k][np.isfinite(b[k])])} for k, v in three(est[0], est[-1]).items()}}


def add_up(rows, value) -> dict:
    out: dict = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for r in rows:
        c = out[r["repo"]][r["q"]]
        c[0] += value(r)
        c[1] += 1
    return out


def main() -> None:
    pop = population()
    rows = [r for r in neighbours(pop, ("path",)) if r["stay"] + r["went"]]
    lines = [json.loads(l) for l in open(DIR / "before.jsonl")]
    commits = breaking()
    pairs, _ = partners(pop, {(d["repo"], d["sha"]): d["got"] for d in lines if d["asked"]}, commits)
    res: dict = {"added": NOTE}
    for name, pick in SAMPLES:
        s, t = [r for r in rows if pick(r["source"])], [r for r in pairs if pick(r["source"])]
        every: dict = defaultdict(lambda: defaultdict(lambda: [0, 0]))
        for p in pop:
            if not pick(p["source"]):
                continue
            off, times = p["chain"]["offset"], p["chain"]["times"]
            alive, touched = np.zeros(len(times), bool), np.zeros(len(times), bool)
            for f in p["files"]:
                v = f["version_idx"]
                alive[max(0, v[0] + 1 - off) : (v[-1] - off + 1) if f["ended_sha"] else None] = True
                touched[[x - off for x in v[1:] if x >= off]] = True
            for j in np.flatnonzero(alive):
                if (q := quarter(times[j])) in NAMES:
                    every[p["name"]][q][0] += bool(touched[j])
                    every[p["name"]][q][1] += 1
        res[name] = {"broken paths corrected in the same commit": rise(add_up(s, lambda r: r["corrected"])), "unbroken paths of the same notes that vanish": rise(add_up(s, lambda r: r["went"] / (r["went"] + r["stay"]))),
                     "all commits that edit a followed note": rise(every), "breaking commits, with a partner, that edit a note": rise(add_up(t, lambda r: r["breaking_edits"])), "similar commits that break nothing and edit a note": rise(add_up(t, lambda r: r["partner_edits"]))}
    with_, by = {(r["repo"], r["q"]) for r in pairs}, {p["name"]: p for p in pop}
    kept = defaultdict(list)
    for d in lines:
        if not d["asked"] or not d["got"]:
            continue
        c = commits[d["repo"], d["sha"]]
        when = by[d["repo"]]["chain"]
        edits = {i for f in by[d["repo"]]["files"] for i in f["version_idx"][1:]}
        same_q = sum(quarter(int(np.datetime64(w.replace("Z", "")).astype("datetime64[s]").astype(int))) == c["q"] for _, w, _ in d["got"][1:])
        kept[(d["repo"], c["q"]) in with_].append({"q": c["q"], "files": d["got"][0][2], "same_q": same_q, "edits": c["idx"] in edits, "fresh": by[d["repo"]]["source"] == "fresh", "line": len(when["times"])})
    side = {}
    for k, w in ((True, "with a partner"), (False, "without a partner")):
        s = kept[k]
        f = [r["files"] for r in s if r["files"]]
        side[w] = {"commits": len(s), "size_unknown": len(s) - len(f), "files_changed": {"q25": float(np.percentile(f, 25)), "median": float(np.median(f)), "q75": float(np.percentile(f, 75))}, "ancestors_in_the_same_quarter_median": float(np.median([r["same_q"] for r in s])),
                   "no_ancestor_in_the_same_quarter": sum(r["same_q"] == 0 for r in s), "share_of_the_second_sample": round(float(np.mean([r["fresh"] for r in s])), 4), "commits_on_the_main_line_median": float(np.median([r["line"] for r in s])),
                   "edits_a_note": {q: {"k": sum(r["edits"] for r in s if r["q"] == q), "n": sum(r["q"] == q for r in s)} for q in NAMES}, "quarters": dict(Counter(r["q"] for r in s))}
    res["with and without a partner"] = side
    (OUT / "scales.json").write_text(json.dumps(res, indent=1) + "\n")
    for n in ("both", "cohort", "fresh"):
        for k, v in res[n].items():
            print(n, k, [(e["est"], e["ci"]) for e in v["by_quarter"].values()], v["first_to_last"])
    print(json.dumps(side))


if __name__ == "__main__":
    main()
