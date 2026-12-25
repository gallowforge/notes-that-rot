"""Looks A1, A3 (first part) and A4 of LOOKS-AFTER-REVIEW-3.md, from the frozen records alone.

    python -m ntr.placebo      writes results/after-review-3/placebo.json
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np

from .after3 import ADDED, NAMES, population, quarter
from .paths import ROOT
from .rates import share_trend

OUT = ROOT / "results" / "after-review-3"
WAYS = {"all projects": "adjusted_for_claim_age", "inside projects": "adjusted_for_claim_age, inside repositories"}


def note_at(r: dict, i: int) -> str:
    """The note that held a statement just before position i: the one it was written in, or the one it had moved to by then."""
    f = r["fid"]
    for at, to in r["moves"]:
        if at < i:
            f = to
    return f


def slopes(y, when, age, repo) -> dict:
    """The study's trend model on any outcome between 0 and 1 (always: the rule on few events is asked by the caller)."""
    if len(y) < 100:
        return {"n": len(y), "fitted": False}
    t = share_trend(np.asarray(y, float), np.asarray(when, float), np.asarray(age, float), np.asarray(repo), always=True)
    return {"n": t.get("breaking_changes"), "projects": t.get("repositories"), "fitted": t["fitted"]} | ({w: t[k] for w, k in WAYS.items()} if t["fitted"] else {})


def by_quarter(rows: list[dict], *fields: str) -> dict:
    out = {}
    for q in NAMES:
        s = [r for r in rows if r["q"] == q]
        out[q] = {"n": len(s), "projects": len({r["repo"] for r in s})} | {f: round(float(np.mean([r[f] for r in s])), 4) if s else None for f in fields}
    return out


def neighbours(pop: list[dict], kinds: tuple[str, ...]) -> list[dict]:
    """One entry per broken path statement (its note lives on): was it corrected, and what share of the unbroken statements of the same note left it in the same commit."""
    out = []
    for p in pop:
        at, held = defaultdict(list), defaultdict(list)
        edits = {f["fid"]: set(f["version_idx"]) for f in p["files"]}
        for r in p["rows"]:
            if r["born_verdict"] != "true":
                continue
            if r["kind"] == "path" and r["what"] in ("stale", "corrected"):
                i = r["false_idx"] if r["what"] == "stale" else r["end_idx"]
                at[i, note_at(r, i)].append(r)
            if r["kind"] in kinds:
                for f in {r["fid"], *(to for _, to in r["moves"])}:
                    held[f].append(r)
        for (i, f), broken in at.items():
            ids, lines = {id(r) for r in broken}, {r["ltext"] for r in broken}
            stay = went = other_line_stay = other_line_went = 0
            for r in held[f]:
                if id(r) in ids or not (r["born_idx"] < i <= r["end_idx"]) or note_at(r, i) != f:
                    continue
                if r["false_idx"] is not None and r["false_idx"] <= i:  # wrong already, or broken here
                    continue
                if r["end_idx"] == i and r["what"] != "there":  # it left here
                    if r["what"] == "out" and r["removal_verdict"] == "true":
                        went += 1
                        other_line_went += r["ltext"] not in lines
                    elif r["what"] == "merged" and r["removal_verdict"] == "true":  # another note still says it: it did not vanish
                        stay += 1
                        other_line_stay += r["ltext"] not in lines
                    continue  # else: not checkable, or broken
                stay += 1
                other_line_stay += r["ltext"] not in lines
            for r in broken:
                out.append({"repo": p["name"], "source": p["source"], "q": quarter(r["when"]), "when": r["when"], "age": (r["when"] - r["born_time"]) / 86400, "commit": (p["name"], i), "note": (p["name"], i, f), "corrected": float(r["what"] == "corrected"),
                            "edited": float(i in edits.get(f, ())), "stay": stay, "went": went, "stay2": other_line_stay, "went2": other_line_went})
    return [r for r in out if r["q"]]


def contrast(rows: list[dict], a: str = "went", b: str = "stay") -> dict:
    s = [r | {"placebo": r[a] / (r[a] + r[b]), "difference": r["corrected"] - r[a] / (r[a] + r[b])} for r in rows if r[a] + r[b]]
    when, age, repo = [r["when"] for r in s], [r["age"] for r in s], [r["repo"] for r in s]
    q = by_quarter(s, "corrected", "placebo", "difference")
    for v in q.values():
        v["above_chance"] = round((v["corrected"] - v["placebo"]) / (1 - v["placebo"]), 4) if v["n"] else None
    return {"broken_statements": len(s), "without_an_unbroken_neighbour": len(rows) - len(s), "by_quarter": q, "slopes": {f: slopes([r[f] for r in s], when, age, repo) for f in ("corrected", "placebo", "difference")}}


def verdict_a1(c: dict) -> str:
    b, p, d = (c["slopes"][k] for k in ("corrected", "placebo", "difference"))
    if d["all projects"]["ci"][0] <= 0 or p["inside projects"]["points_per_quarter"] >= b["inside projects"]["points_per_quarter"]:
        return "falls"
    ok = d["inside projects"]["ci"][0] > 0 and all(p[w]["points_per_quarter"] <= b[w]["points_per_quarter"] / 2 for w in WAYS)
    return "stands" if ok else "weakened"


def edits(pop: list[dict]) -> dict:
    """A3, first part: of the commits of the main line while a followed note was there, the share that edits one."""
    out = {}
    for sample in ("both", "cohort", "fresh"):
        tot, hit, per = Counter(), Counter(), defaultdict(lambda: defaultdict(lambda: [0, 0]))
        for p in pop:
            if sample != "both" and (p["source"] == "fresh") != (sample == "fresh"):
                continue
            off, times = p["chain"]["offset"], p["chain"]["times"]
            alive, touched = np.zeros(len(times), bool), np.zeros(len(times), bool)
            for f in p["files"]:
                v = f["version_idx"]
                alive[max(0, v[0] + 1 - off) : (v[-1] - off + 1) if f["ended_sha"] else None] = True
                touched[[x - off for x in v[1:] if x >= off]] = True
            for j in np.flatnonzero(alive):
                if q := quarter(times[j]):
                    if q in NAMES:
                        tot[q] += 1
                        hit[q] += bool(touched[j])
                        c = per[q][p["name"]]
                        c[0] += 1
                        c[1] += bool(touched[j])
        out[sample] = {q: {"commits": tot[q], "that_edit_a_note": hit[q], "share": round(hit[q] / tot[q], 4), "projects": len(per[q]), "mean_over_projects": round(float(np.mean([b / a for a, b in per[q].values()])), 4)} for q in NAMES}
    return out


def ended(pop: list[dict]) -> dict:
    out = {}
    for sample in ("both", "cohort", "fresh"):
        c = Counter((quarter(r["when"]), r["what"]) for p in pop if sample == "both" or (p["source"] == "fresh") == (sample == "fresh") for r in p["rows"] if r["kind"] == "path" and r["born_verdict"] == "true")
        out[sample] = {}
        for q in NAMES:
            s, k, e = (c[q, w] for w in ("stale", "corrected", "ended"))
            out[sample][q] = {"stale": s, "corrected": k, "note_ended": e, "as_printed": round(k / (s + k), 4), "ended_as_not_corrected": round(k / (s + k + e), 4), "ended_as_corrected": round((k + e) / (s + k + e), 4)}
    return out


def main() -> None:
    pop = population()
    rows = neighbours(pop, ("path",))
    res = {"added": ADDED, "A1": {}, "A3 all commits": edits(pop), "A4": ended(pop)}
    for name, pick in (("both", lambda r: True), ("cohort", lambda r: r["source"] != "fresh"), ("fresh", lambda r: r["source"] == "fresh")):
        s = [r for r in rows if pick(r)]
        c = contrast(s)
        res["A1"][name] = c | {"outcome": verdict_a1(c)}
    more = res["A1 second forms"] = {}
    more["neighbours of all three kinds"] = contrast(neighbours(pop, ("path", "command", "version")))
    more["neighbours from other source lines only"] = contrast(rows, "went2", "stay2")
    ed = [r for r in rows if r["edited"]]
    more["broken statements whose note was edited in the commit"] = {"share_edited": by_quarter(rows, "edited"), "among_those": contrast(ed)}
    seen, once = set(), []
    for r in rows:  # each note and commit once; each unbroken statement once
        if r["note"] not in seen:
            seen.add(r["note"])
            once.append(r)
    more["each unbroken statement once"] = {q: {"unbroken": sum(r["stay"] + r["went"] for r in once if r["q"] == q), "vanished": sum(r["went"] for r in once if r["q"] == q)} for q in NAMES}
    for v in more["each unbroken statement once"].values():
        v["share"] = round(v["vanished"] / v["unbroken"], 4)
    more["notes that lost all unbroken statements"] = {q: {"notes_and_commits": sum(r["q"] == q and r["stay"] + r["went"] > 0 for r in once), "lost_all": sum(r["q"] == q and r["went"] > 0 and r["stay"] == 0 for r in once)} for q in NAMES}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "placebo.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=None))


if __name__ == "__main__":
    main()
