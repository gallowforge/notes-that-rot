"""Look A2 of LOOKS-AFTER-REVIEW-3.md: the rise within one way of merging. Needs data/after3/commits.jsonl (`ntr.commits3 breaking`).

    python -m ntr.merge_style      writes results/after-review-3/merge-style.json
"""

from __future__ import annotations

import json
from collections import Counter

import numpy as np

from .after3 import ADDED, NAMES, population, quarter
from .commits3 import DIR
from .placebo import OUT, WAYS, by_quarter, slopes
from .rates import share_trend

STYLES = ("direct", "numbered", "merge")


def style(g: dict | None) -> str:
    return "gone" if g is None else "merge" if g["parents"] >= 2 else "numbered" if g["numbered"] else "direct"


def statements(pop: list[dict], said: dict) -> list[dict]:
    out = []
    for p in pop:
        for r in p["rows"]:
            if r["kind"] == "path" and r["what"] in ("stale", "corrected") and quarter(r["when"]):
                sha = r["false_sha"] if r["what"] == "stale" else r["event_sha"]
                g = said.get((p["name"], sha)) if quarter(r["when"]) in NAMES else None
                out.append({"repo": p["name"], "source": p["source"], "q": quarter(r["when"]), "when": r["when"], "age": (r["when"] - r["born_time"]) / 86400, "sha": sha, "corrected": float(r["what"] == "corrected"), "style": style(g), "merged_pr": bool(g and g["merged_pr"]), "files": g and g["files"]})
    return [r for r in out if r["q"] in NAMES]


def trend(s: list[dict]) -> dict:
    left = sum(r["corrected"] == 0 for r in s)
    if len(s) < 100 or min(left, len(s) - left) < 30:
        return {"n": len(s), "left_stale": left, "fitted": False, "why": "too few events"}
    return slopes([r["corrected"] for r in s], [r["when"] for r in s], [r["age"] for r in s], [r["repo"] for r in s])


def adjusted(s: list[dict]) -> dict:
    """The slope with indicators for the way of merging: every value is taken off its mean within the style, which is the same as an indicator for each."""
    q, inv = np.array([NAMES.index(r["q"]) for r in s], float), np.array([STYLES.index(r["style"]) for r in s])
    y, age, (_, rep) = np.array([r["corrected"] for r in s]), np.digitize([r["age"] for r in s], [7, 30, 90, 180]), np.unique([r["repo"] for r in s], return_inverse=True)
    X = np.column_stack([q, *[(age == b).astype(float) for b in range(1, 5)], *[(inv == k).astype(float) for k in range(1, 3)]])
    out = {}
    for w, inside in (("all projects", False), ("inside projects", True)):
        A, z = np.column_stack([X, np.ones(len(y))]), y
        if inside:
            n = np.bincount(rep)
            A = X - np.column_stack([np.bincount(rep, X[:, j])[rep] / n[rep] for j in range(X.shape[1])])
            z = y - (np.bincount(rep, y) / n)[rep]
        P = np.linalg.pinv(A.T @ A)
        b = P @ (A.T @ z)
        S = np.zeros((rep.max() + 1, A.shape[1]))
        np.add.at(S, rep, A * (z - A @ b)[:, None])
        se = float(np.sqrt((P @ (S.T @ S) @ P)[0, 0] * len(S) / (len(S) - 1)))
        out[w] = {"points_per_quarter": round(100 * b[0], 2), "ci": [round(100 * (b[0] - 1.96 * se), 2), round(100 * (b[0] + 1.96 * se), 2)]}
    return out


def verdict_a2(direct: dict, every: dict) -> str:
    if not direct["fitted"]:
        return "weakened"
    a, i = direct["all projects"], direct["inside projects"]
    if a["ci"][0] <= 0:
        return "falls"
    return "stands" if i["ci"][0] > 0 and i["points_per_quarter"] >= every["inside projects"]["points_per_quarter"] / 2 else "weakened"


def look(s: list[dict]) -> dict:
    ok = [r for r in s if r["style"] != "gone"]
    share = lambda t: by_quarter(t, "corrected")
    res = {"statements": len(s), "statements_whose_commit_is_gone": len(s) - len(ok), "commits": len({(r["repo"], r["sha"]) for r in s}), "commits_gone": len({(r["repo"], r["sha"]) for r in s if r["style"] == "gone"}),
           "mix_of_statements": {q: {k: round(c[k] / sum(c.values()), 4) for k in STYLES} for q in NAMES for c in [Counter(r["style"] for r in ok if r["q"] == q)]},
           "mix_of_commits": {q: dict(Counter(st for _, _, st in {(r["repo"], r["sha"], r["style"]) for r in ok if r["q"] == q})) for q in NAMES},
           "all": {"by_quarter": share(ok), "slopes": trend(ok)}, "within": {}}
    groups = {k: [r for r in ok if r["style"] == k] for k in STYLES}
    groups["direct, and no merged pull request"] = [r for r in groups["direct"] if not r["merged_pr"]]
    for k, t in groups.items():
        res["within"][k] = {"by_quarter": share(t), "slopes": trend(t)}
    res["with_indicators_for_the_style"] = adjusted(ok)
    first = res["mix_of_statements"][NAMES[0]]
    res["share_if_the_mix_had_stayed"] = {q: round(sum(first[k] * res["within"][k]["by_quarter"][q]["corrected"] for k in STYLES), 4) for q in NAMES if all(res["within"][k]["by_quarter"][q]["n"] for k in STYLES)}
    res["outcome"] = verdict_a2(res["within"]["direct"]["slopes"], res["all"]["slopes"])
    return res


def main() -> None:
    lines = [json.loads(l) for l in open(DIR / "commits.jsonl")]
    assert all(d["asked"] for d in lines), f"{sum(not d['asked'] for d in lines)} commits got no answer: ask again"
    s = statements(population(), {(d["repo"], d["sha"]): d["got"] for d in lines})
    res = {"added": ADDED, "both": look(s), "cohort": look([r for r in s if r["source"] != "fresh"]), "fresh": look([r for r in s if r["source"] == "fresh"])}
    (OUT / "merge-style.json").write_text(json.dumps(res, indent=1) + "\n")
    for k in ("both", "cohort", "fresh"):
        v = res[k]
        print(k, v["outcome"], v["statements"], "gone", v["commits_gone"], "of", v["commits"], "\n  mix", v["mix_of_statements"], "\n  if stayed", v["share_if_the_mix_had_stayed"], "\n  indicators", v["with_indicators_for_the_style"], "\n  all", v["all"]["slopes"])
        for g, x in v["within"].items():
            print("  ", g, {q: (y["n"], y["corrected"]) for q, y in x["by_quarter"].items()}, {w: x["slopes"].get(w) for w in WAYS})


if __name__ == "__main__":
    main()
