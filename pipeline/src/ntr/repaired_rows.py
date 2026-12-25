"""The frozen records read again with the three repairs of `ntr.repaired`, as runs of their own, so that the study's own programs can be used on them unchanged.

    python -m ntr.repaired_rows [1] [2] [3]      writes data/stream/{cohort,fresh}-repaired[-N...]/repos (all three repairs without a number)

What the records cannot give, and what is done instead:
  1  a new wording that had stood in the note before is not in the records as new: such a pair is not seen
  2  what happened to a statement after it became "not checkable" was not followed: it counts as stale at that commit, its repair is unknown (as in the plan's variant S5a).
     The replay counts every later use of it as stale, up to the last day: its number of stale uses is a ceiling, and that of the plan's program a floor. Paths that the project's ignore file covers at that commit stay not checkable
  3  a statement that still opens through a link is followed up to that commit and no further. A statement that opened only through a link when it was written stays "false when written"
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter

import pathspec

from . import study
from .check import _is_generated
from .commits3 import DIR
from .links3 import folders
from .paths import DATA_DIR
from .repaired import PATHS, pair


def answers() -> dict:
    lines = [json.loads(l) for l in open(DIR / "links.jsonl")]
    assert all(d["asked"] for d in lines), f"{sum(not d['asked'] for d in lines)} folders got no answer"
    return {(d["repo"], d["sha"], d["folder"]): d for d in lines}


def is_link(d: dict | None) -> bool:
    """A Blob where a folder was asked for: a link if its text is one short line that names a place."""
    t = d and d["type"] == "Blob" and d["text"]
    return bool(t) and "\n" not in t.strip() and " " not in t.strip()


def ignored(name: str, r: dict, said: dict) -> bool:
    d = said.get((name, r["event_sha"], ".gitignore"))
    if not d or not d["text"]:
        return False
    try:
        spec = pathspec.PathSpec.from_lines("gitignore", d["text"].splitlines())
    except Exception:
        return False
    t = r["target"].strip("`").removeprefix("./").strip("/")
    return spec.match_file(t) or spec.match_file(t + "/")


def repair(name: str, rows: list[dict], said: dict, which: set[int], n: Counter) -> list[dict]:
    if 1 in which:
        new = pair(rows)
        n["1: corrected, now stale"] += sum(a["event"] != b["event"] for a, b in zip(rows, new))
        rows = new
    out = []
    for r in rows:
        broken_now = r["event"] == "became_false" or (r["event"] == "removed_true" and r["removal_verdict"] == "false")
        if r["born_verdict"] == "true" and r["ctype"] in PATHS:
            sha = r["false_sha"] if r["event"] == "became_false" else r["event_sha"]
            if 3 in which and broken_now and any(is_link(said.get((name, sha, f))) for f in folders(r)):
                n["3: broken, now still opens through a link"] += 1
                r = r | {"event": "censored_nc", "end_idx": r["false_idx"] if r["event"] == "became_false" else r["end_idx"], "event_sha": sha, "false_reason": "link", "false_idx": None, "repair": None, "removal_verdict": None}
            elif 2 in which and r["born_reason"] == "exact" and r["event"] == "censored_nc" and r["false_reason"] == "generated":
                n["2: not checkable, now stale"] += 1
                r = r | {"event": "became_false", "false_idx": r["end_idx"], "false_sha": r["event_sha"], "false_reason": "missing", "repair": "unknown", "repair_days": 0.0}
            elif 2 in which and r["born_reason"] == "exact" and r["event"] == "removed_true" and r["removal_verdict"] == "nc" and _is_generated(r["target"].strip("/`")):
                if ignored(name, r, said):
                    n["2: left the note, covered by the ignore file, unchanged"] += 1
                else:
                    n["2: left the note, now broken by that commit"] += 1
                    r = r | {"removal_verdict": "false", "cochange": True}
        out.append(r)
    return out


def main(argv: list[str]) -> None:
    which = {int(a) for a in argv} or {1, 2, 3}
    tail = "-repaired" + ("" if which == {1, 2, 3} else "-" + "".join(map(str, sorted(which))))
    said, n = answers(), Counter()
    for run in ("cohort", "fresh"):
        to = DATA_DIR / "stream" / (run + tail) / "repos"
        to.mkdir(parents=True, exist_ok=True)
        for fn in study.stream_files([run]):
            d = json.load(gzip.open(fn))
            h = d.get("history") or {}
            if h.get("rows"):
                h["rows"] = repair(d["meta"]["full_name"], h["rows"], said, which, n)
            with gzip.open(to / fn.name, "wt", compresslevel=1) as f:
                json.dump(d, f)
    print(tail, dict(n))


if __name__ == "__main__":
    main(sys.argv[1:])
