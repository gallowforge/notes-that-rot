"""Look D1 of LOOKS-AFTER-REVIEW-3.md: the rate and the share corrected if a match somewhere else in the project does not save a statement. Nothing is counted anew:
the plan's own variants S16 and S6 hold it. Adds "a match elsewhere counts as gone" to results/after-review-3/small.json.

    python -m ntr.elsewhere3
"""

from __future__ import annotations

import json

from .paths import DATA_DIR
from .placebo import OUT

WANT = {"stale per 100 months, all": "RQ2 gone stale per 100 claim-months, all follow-up", "stale per 100 months, 2026": "RQ2 gone stale per 100 claim-months, 2026", "same-commit": "RQ3", "trend": "trend of the share left stale, points per quarter (not corrected in the breaking commit"}


def table() -> dict:
    v = json.loads((DATA_DIR / "stream/cohort/study_variants_held_out.json").read_text())
    pick = [k for k in v if k == "main" or k.startswith(("S16:", "S6:"))]
    assert len(pick) == 3, pick
    return {k: {n: {x: d[x] for x in ("path", "command") if x in d} for n, d in v[k].items() if isinstance(d, dict) and any(w in n for w in (WANT["stale per 100 months, all"], WANT["stale per 100 months, 2026"], WANT["trend"], "same commit", "in the breaking commit"))} for k in pick}


if __name__ == "__main__":
    f = OUT / "small.json"
    res = json.loads(f.read_text())
    res["D1: a match elsewhere counts as gone"] = table()
    f.write_text(json.dumps(res, indent=1) + "\n")
    for k, d in res["D1: a match elsewhere counts as gone"].items():
        print("==", k)
        for n, x in d.items():
            print("  ", n[:140], {a: (b["est"], b["ci"]) for a, b in x.items()})
