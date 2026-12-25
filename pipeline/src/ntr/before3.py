"""Look A3, second part, of LOOKS-AFTER-REVIEW-3.md: commits of similar size that break nothing. Needs data/after3/before.jsonl (`ntr.commits3 before`).

    python -m ntr.before3      writes results/after-review-3/similar-commits.json
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime

import numpy as np

from .after3 import ADDED, NAMES, population, quarter
from .commits3 import DIR, breaking
from .placebo import OUT


def partners(pop: list[dict], past: dict, commits: dict) -> tuple[list[dict], dict]:
    by = {p["name"]: p for p in pop}
    out, why = [], defaultdict(int)
    for (repo, sha), line in past.items():
        if not line:
            why["the commit is gone"] += 1
            continue
        c, p = commits[repo, sha], by[repo]
        off, times = p["chain"]["offset"], p["chain"]["times"]
        broke = {r["false_idx"] for r in p["rows"] if r["what"] == "stale"} | {r["end_idx"] for r in p["rows"] if r["what"] in ("corrected", "ended")}
        edits, alive = set(), lambda i: any(f["version_idx"][0] < i and (not f["ended_sha"] or i <= f["version_idx"][-1]) for f in p["files"])
        for f in p["files"]:
            edits |= set(f["version_idx"][1:])
        size = line[0][2]
        best = None
        for back, (_, when, files) in enumerate(line[1:], 1):
            i, t = c["idx"] - back, int(datetime.fromisoformat(when.replace("Z", "+00:00")).timestamp())
            if i < off or times[i - off] != t:  # not the main line as the record has it
                break
            if quarter(t) != c["q"] or i in broke or not alive(i) or not files or not size or not (0.5 <= files / size <= 2):
                continue
            d = (abs(np.log(files / size)), back)
            if best is None or d < best[0]:
                best = (d, i, files)
        if best is None:
            why["no partner"] += 1
            continue
        out.append({"repo": repo, "source": p["source"], "q": c["q"], "files": size, "partner_files": best[2], "breaking_edits": float(c["idx"] in edits), "partner_edits": float(best[1] in edits)})
    return out, dict(why)


def main() -> None:
    lines = [json.loads(l) for l in open(DIR / "before.jsonl")]
    silent = [d for d in lines if not d["asked"]]
    assert len(silent) <= 5, f"{len(silent)} commits got no answer: ask again"
    got, why = partners(population(), {(d["repo"], d["sha"]): d["got"] for d in lines if d["asked"]}, breaking())
    if silent:
        why["GitHub gave no answer, asked four times"] = len(silent)
    res = {"added": ADDED, "asked": len(lines), "left_out": why}
    for name, pick in (("both", lambda r: True), ("cohort", lambda r: r["source"] != "fresh"), ("fresh", lambda r: r["source"] == "fresh")):
        s = [r for r in got if pick(r)]
        res[name] = {q: {"pairs": len(t), "breaking_edit_a_note": round(float(np.mean([r["breaking_edits"] for r in t])), 4), "partners_edit_a_note": round(float(np.mean([r["partner_edits"] for r in t])), 4),
                         "median_files_breaking": float(np.median([r["files"] for r in t])), "median_files_partner": float(np.median([r["partner_files"] for r in t]))} for q in NAMES if (t := [r for r in s if r["q"] == q])}
        a, b = res[name][NAMES[0]], res[name][NAMES[-1]]
        rng, d = np.random.default_rng(20261228), []
        rs = sorted({r["repo"] for r in s})
        of = defaultdict(list)
        for r in s:
            of[r["repo"]].append(r)
        for _ in range(2000):
            pick_ = [r for k in rng.integers(0, len(rs), len(rs)) for r in of[rs[k]]]
            m = lambda q, f: np.mean([r[f] for r in pick_ if r["q"] == q])
            d.append([m(NAMES[-1], f) - m(NAMES[0], f) for f in ("breaking_edits", "partner_edits")])
        d = np.array(d)
        res[name]["rise_first_to_last_quarter"] = {f: {"points": round(100 * (b[f] - a[f]), 1), "ci": [round(100 * float(x), 1) for x in np.nanpercentile(d[:, j], [2.5, 97.5])]} for j, f in enumerate(("breaking_edit_a_note", "partners_edit_a_note"))}
    x = res["both"]["rise_first_to_last_quarter"]
    res["partners_rise_as_much"] = x["partners_edit_a_note"]["points"] >= x["breaking_edit_a_note"]["points"]
    (OUT / "similar-commits.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
