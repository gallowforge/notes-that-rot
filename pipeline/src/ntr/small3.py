"""Look D of LOOKS-AFTER-REVIEW-3.md: the price of noticing a change, Figure 1 by starting quarter, and checking when a line is written.

    python -m ntr.small3 diff       D2, on the local clones of the pilot projects (read only)
    python -m ntr.small3 curves     D3 and D4, from the frozen records
"""

from __future__ import annotations

import json
import subprocess
import sys
import time

import numpy as np

from . import study
from .after3 import ADDED, NAMES, population, quarter
from .paths import DATA_DIR, ROOT
from .placebo import OUT
from .stats import wilson

DAYS = (30, 60, 90, 120, 180, 240, 300, 365)


def diff() -> dict:
    """Five runs each, the median of the five; the first run warms the cache and is not counted."""
    git = lambda d, *a: subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "GIT_NO_LAZY_FETCH": "1", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TERMINAL_PROMPT": "0"})
    rows, base = [], []
    for d in sorted((DATA_DIR / "clones").glob("*.git")):
        shas = git(d, "rev-list", "--first-parent", "-n", "11", "HEAD").stdout.split()
        if len(shas) < 11:
            continue
        files = sum(1 for _ in git(d, "ls-tree", "-r", "--name-only", "HEAD").stdout.splitlines())
        row = {"files": files}
        for name, old in (("one commit back", shas[1]), ("ten commits back", shas[10])):
            t = []
            for _ in range(6):
                a = time.perf_counter()
                r = git(d, "diff-tree", "-r", "--name-status", "--no-renames", old, shas[0])
                t.append(1000 * (time.perf_counter() - a))
            row[name] = None if r.returncode else float(np.median(t[1:]))
        a = time.perf_counter()
        git(d, "rev-parse", "HEAD")
        base.append(1000 * (time.perf_counter() - a))
        rows.append(row)
    res = {"projects": len(rows), "files_median": float(np.median([r["files"] for r in rows])), "starting_git_alone_ms_median": round(float(np.median(base)), 2)}
    for n in ("one commit back", "ten commits back"):
        t = [r[n] for r in rows if r[n] is not None]
        res[n] = {"projects": len(t), "ms_median": round(float(np.median(t)), 2), "ms_90th_percentile": round(float(np.percentile(t, 90)), 2), "ms_largest": round(max(t), 1)}
    return res


def by_start(pop: list[dict]) -> dict:
    """The band of Figure 1 "wrong and still there", by days since writing, for statements written in one quarter: the share of those that are stale and not yet put right after so many days, among all that could be followed that far. A statement that left its
    note counts as not there. Those that became not checkable, or stayed in another note only, before that day are left out."""
    out = {}
    for k in ("path", "version"):
        out[k] = {}
        for q in NAMES[:-1]:
            s = [(r, p) for p in pop for r in p["rows"] if r["kind"] == k and r["born_verdict"] == "true" and quarter(r["born_time"]) == q]
            tip = {p["name"]: p["chain"]["times"][-1] for p in pop}
            cell = {}
            for d in DAYS:
                could = [r for r, p in s if tip[p["name"]] - r["born_time"] >= d * 86400 and not (r["what"] in ("unchecked", "merged") and r["event_days"] < d)]
                if len(could) < 100:
                    break
                wrong = sum(r["what"] == "stale" and r["event_days"] <= d and not (r["repair"] in ("removed", "target_restored", "merged") and r["event_days"] + r["repair_days"] <= d) for r in could)
                ever = sum(r["what"] == "stale" and r["event_days"] <= d for r in could)
                cell[d] = {"followed": len(could), "projects": len({r["repo"] for r in could}), "wrong_and_there": round(wrong / len(could), 4), "ever_went_stale": round(ever / len(could), 4)}
            out[k][q] = {"written": len(s), "after_days": cell}
    return out


def when_written() -> dict:
    said = json.loads((ROOT / "results/held-out/study.json").read_text())
    new, both = json.loads((ROOT / "validation/packet-heldout-v1-results.json").read_text()), said["born_corrected"]
    b = said["born"]["agent/path"]
    new_ = new["resolved"]["claims"]["path/false"]["labels"]
    out = {}
    for name, (k, n) in {"all kinds, new projects": (14, 48), "paths, new projects": (new_.get("false", 0), sum(new_.values())), "paths, both label sets": (both["path"]["labels_flagged_false"]["false"], sum(both["path"]["labels_flagged_false"].values()))}.items():
        lo, hi = wilson(k, n)[1:]
        out[name] = {"k": k, "n": n, "ci": [round(lo, 4), round(hi, 4)], "really_false": round(b["flagged_false"] * k / n), "really_false_ci": [round(b["flagged_false"] * lo), round(b["flagged_false"] * hi)]}
    return {"paths_introduced": b["introduced"], "called_false": b["flagged_false"], "true": b["true"], "by_labels": out,
            "corrected_share_of_the_study": both["path"], "went_stale_later": said["decay"]["agent/path"]["became_false"]}


if __name__ == "__main__":
    what = sys.argv[1]
    f = OUT / "small.json"
    res = json.loads(f.read_text()) if f.exists() else {"added": ADDED}
    if what == "diff":
        res["D2"] = diff()
    else:
        pop = population()
        res["D3"], res["D4"] = by_start(pop), when_written()
    f.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "added"}))
