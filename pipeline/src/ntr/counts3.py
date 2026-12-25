"""Counts that the readers of the finished text asked for, from the frozen records; no estimate.

    python -m ntr.counts3      writes results/after-review-3/counts.json
"""

from __future__ import annotations

import gzip
import json
from collections import Counter, defaultdict

from .after3 import ADDED
from .afterwards import collect
from .placebo import OUT
from .study import KINDS, excluded_files, seen_before, stream_files

RUNS = ["cohort", "fresh"]


def main() -> None:
    skip = seen_before()
    rows = collect(RUNS, skip)
    holding, both = defaultdict(set), Counter(r["kind"] for r in rows)
    for r in rows:
        holding[r["kind"]].add(r["repo"].lower())
    beyond, files, (why, _) = Counter(), Counter(), excluded_files(RUNS)
    for fn in stream_files(RUNS):
        d = json.load(gzip.open(fn))
        if d["meta"]["full_name"].lower() in skip or d.get("error"):
            continue
        name, h, ended = d["meta"]["full_name"], d.get("head") or {}, (d.get("history") or {}).get("ended_files", [])
        if not any(f["group"] == "agent" and (name, f["path"]) not in why for f in h.get("files", [])) and all((name, f["fid"]) in why for f in ended):
            continue  # no usable notes file: the study left the project out
        n = ((d.get("head") or {}).get("stats") or {}).get("over_cap", 0) + (((d.get("history") or {}).get("stats") or {}).get("ended") or {}).get("over_cap", 0)
        if n:
            beyond["projects"] += 1
            beyond["files"] += n
            files[name] = n
    res = {"added": ADDED, "statements": dict(both), "projects_that_hold_a_followed_statement": {"any kind": len(set().union(*holding.values()))} | {k: len(holding[k]) for k in KINDS},
           "notes_files_beyond_the_cap": dict(beyond) | {"in_the_ten_largest": sum(v for _, v in files.most_common(10))}}
    (OUT / "counts.json").write_text(json.dumps(res, indent=1) + "\n")
    a = json.loads((OUT.parent / "held-out/study.json").read_text())["accounting"]
    assert beyond["files"] == a["instruction files beyond the cap of 60 living"] + a["instruction files beyond the cap of 60 ended"]
    print(json.dumps(res))


if __name__ == "__main__":
    main()
