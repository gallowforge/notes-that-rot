"""The statements behind the looks added after review 3 (LOOKS-AFTER-REVIEW-3.md): the same rows as in the main analysis, with the commit of every event.

    population(["cohort", "fresh"])      a list of repositories, each {"name", "source", "branch", "rows", "files", "chain"}; the counts must be those of results/held-out/study.json

A row belongs here by the rules of `ntr.study.run` (which files count, copies out, not truncated, not there before the window). Nothing is computed beyond counts.
"""

from __future__ import annotations

import gzip
import json
import pickle

from . import study
from .paths import ROOT
from .rates import QUARTERS

KEEP = pickle_file = ROOT / "data" / "after3" / "population.pkl"
NAMES = [q for q, _, _ in QUARTERS if q >= "2025Q4"]
ADDED = "added on 25 December 2026, after the results were known, in answer to a review (LOOKS-AFTER-REVIEW-3.md)"


def quarter(t: float) -> str | None:
    return next((q for q, lo, hi in QUARTERS if lo < t <= hi), None)


def outcome(r: dict) -> str:
    """For a statement that was true when written. broken: stale | corrected | ended (its note ended in the breaking commit); else out (left while true) | merged | unchecked (not checkable any more) | there."""
    if r["event"] == "became_false":
        return "stale"
    if r["event"] == "removed_true":
        if r["moved"]:
            return "merged"
        if r["removal_verdict"] == "false":
            return "ended" if r.get("removed_with_file") else "corrected"
        return "out"
    return "unchecked" if r["event"] == "censored_nc" else "there"


def read(runs: list[str]) -> list[dict]:
    why, _ = study.excluded_files(runs)
    skip, out = study.seen_before(), []
    for fn in study.stream_files(runs):
        d = json.load(gzip.open(fn))
        name, h, hist = d["meta"]["full_name"], d.get("head") or {}, d.get("history") or {}
        if name.lower() in skip or d.get("error"):
            continue
        ok_files = {f["path"] for f in h.get("files", []) if (name, f["path"]) not in why}
        ok_ended = {f["fid"] for f in hist.get("ended_files", []) if (name, f["fid"]) not in why}
        has_head = any(f["group"] == "agent" and f["path"] in ok_files for f in h.get("files", []))
        if (not has_head and not ok_ended) or hist.get("error") or not hist.get("rows") or (hist.get("stats") or {}).get("timeout"):
            continue
        usable = lambda x: x["group"] == "agent" and (x["fid"] in ok_ended if x.get("ended_sha") or x.get("file_ended") else x["file"] in ok_files)
        rows = [dict(r, kind=study.kind_of(r)) for r in hist["rows"] if usable(r) and not r["truncated"]]
        for r in rows:
            r["when"] = r["born_time"] + (r["event_days"] if r["event_days"] is not None else r["observed_days"] or 0.0) * 86400  # the clock of the study
            r["what"] = outcome(r) if r["born_verdict"] == "true" else "not true when written"
        out.append({"name": name, "source": d["meta"].get("source"), "branch": d["meta"].get("branch"), "language": d["meta"].get("language"), "rows": rows, "files": [f for f in hist["files"] if usable(f)], "chain": hist["chain"]})
    return out


def check(pop: list[dict]) -> None:
    said = json.loads((ROOT / "results/held-out/study.json").read_text())
    for k in study.KINDS:
        t = [r for p in pop for r in p["rows"] if r["kind"] == k and r["born_verdict"] == "true"]
        n = lambda w: sum(r["what"] == w for r in t)
        d = said["decay"][f"agent/{k}"]
        assert (len(t), n("stale"), n("corrected") + n("ended") + n("out")) == (d["claims"], d["became_false"], d["removed_while_true"]), (k, len(t), n("stale"), d["claims"], d["became_false"])


def population(runs: list[str] = ("cohort", "fresh")) -> list[dict]:
    if KEEP.exists():
        return pickle.loads(KEEP.read_bytes())
    pop = read(list(runs))
    check(pop)
    KEEP.parent.mkdir(parents=True, exist_ok=True)
    KEEP.write_bytes(pickle.dumps(pop))
    return pop


if __name__ == "__main__":
    from collections import Counter

    pop = population()
    print(len(pop), Counter((r["kind"], r["what"]) for p in pop for r in p["rows"]))
