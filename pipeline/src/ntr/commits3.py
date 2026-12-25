"""What GitHub says about the breaking commits (looks A2 and A3, second part, of LOOKS-AFTER-REVIEW-3.md). Read only: every request is a GraphQL query, every answer is kept in data/after3/.

    python -m ntr.commits3 breaking     parents, first line of the message, changed files and pull request of each commit that breaks a path statement
    python -m ntr.commits3 before       for one breaking commit per project and quarter, by lot: its ancestors with their number of changed files
"""

from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .after3 import NAMES, population, quarter
from .paths import ROOT

DIR = ROOT / "data" / "after3"
SEED = 20261227
COMMIT = "parents{totalCount} message changedFilesIfAvailable associatedPullRequests(first:3){nodes{merged}}"
LEAN = "parents{totalCount} message"
PAST = "history(first:31){nodes{oid committedDate changedFilesIfAvailable parents(first:1){nodes{oid}}}}"


def ask(query: str, tries: int = 5) -> dict:
    assert query.lstrip().startswith("query"), "only queries are sent"
    for k in range(tries):
        try:
            r = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True, timeout=30)
            d = json.loads(r.stdout or "{}")
            if d.get("data"):
                return d
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            pass
        time.sleep(3 * (k + 1))
    return {}


def batch(part: list[tuple[str, str]], fields: str, slim) -> list[dict]:
    one = lambda i, r, sha: f'c{i}: repository(owner:"{r.split("/")[0]}", name:"{r.split("/")[1]}"){{object(oid:"{sha}"){{... on Commit{{{fields}}}}}}}'
    d = ask("query{" + " ".join(one(i, *x) for i, x in enumerate(part)) + "}", 1 if len(part) > 1 else 2)
    if not d and len(part) == 1 and fields == COMMIT:  # a commit too large to count its files: parents and message only
        fields = LEAN
        d = ask("query{" + one(0, *part[0]) + "}", 4)
    if not d and len(part) > 1:  # too much for one answer: in halves
        h = len(part) // 2
        return batch(part[:h], fields, slim) + batch(part[h:], fields, slim)
    return [{"repo": r, "sha": sha, "asked": bool(d), "got": slim(((d.get("data") or {}).get(f"c{i}") or {}).get("object"))} for i, (r, sha) in enumerate(part)]


def fetch(todo: list[tuple[str, str]], fields: str, keep, size: int, slim) -> None:
    kept = [json.loads(l) for l in open(keep)] if keep.exists() else []
    done = {(d["repo"], d["sha"]) for d in kept if d["asked"]}
    keep.write_text("".join(json.dumps(d) + "\n" for d in kept if d["asked"]))  # what got no answer is asked again
    todo = [t for t in todo if t not in done]
    print(len(todo), "to ask,", len(done), "kept", flush=True)
    parts = [todo[s : s + size] for s in range(0, len(todo), size)]
    with open(keep, "a") as f, ThreadPoolExecutor(3) as pool:
        for n, job in enumerate(as_completed([pool.submit(batch, p, fields, slim) for p in parts])):
            got = job.result()
            f.write("".join(json.dumps(d) + "\n" for d in got))
            f.flush()
            if n % 20 == 0:
                print(n * size, time.strftime("%H:%M:%S"), flush=True)


def slim_commit(o: dict | None) -> dict | None:
    if not o:
        return None
    first = (o["message"] or "").splitlines()[0] if o["message"] else ""
    return {"parents": o["parents"]["totalCount"], "numbered": bool(re.search(r"\(#\d+\)", first)), "merge_line": first.startswith("Merge "), "files": o.get("changedFilesIfAvailable"), "merged_pr": any(n["merged"] for n in o["associatedPullRequests"]["nodes"]) if "associatedPullRequests" in o else None}


def slim_past(o: dict | None) -> list | None:
    """The main line back from the commit, as far as it lies within the 31 commits given: [id, time, changed files]."""
    if not o:
        return None
    by, out = {n["oid"]: n for n in o["history"]["nodes"]}, []
    at = o["history"]["nodes"][0]["oid"] if by else None
    while at in by:
        n = by[at]
        out.append([at, n["committedDate"], n["changedFilesIfAvailable"]])
        at = n["parents"]["nodes"][0]["oid"] if n["parents"]["nodes"] else None
    return out


def breaking() -> dict[tuple[str, str], dict]:
    """(repo, sha) -> position, quarter and kinds of break, for the commits that break at least one path statement."""
    out = {}
    for p in population():
        for r in p["rows"]:
            if r["kind"] == "path" and r["what"] in ("stale", "corrected", "ended") and quarter(r["when"]):
                sha, i = (r["false_sha"], r["false_idx"]) if r["what"] == "stale" else (r["event_sha"], r["end_idx"])
                c = out.setdefault((p["name"], sha), {"idx": i, "q": quarter(r["when"]), "stale": 0, "corrected": 0, "ended": 0})
                c[r["what"]] += 1
    return out


def one_per_cell(commits: dict) -> list[tuple[str, str]]:
    cells: dict = {}
    for k, c in sorted(commits.items()):
        if c["q"] in NAMES and c["stale"] + c["corrected"]:
            cells.setdefault((k[0], c["q"]), []).append(k)
    rng = random.Random(SEED)
    return [rng.choice(v) for _, v in sorted(cells.items())]


if __name__ == "__main__":
    b = breaking()
    if sys.argv[1] == "breaking":
        fetch(sorted(k for k, c in b.items() if c["q"] in NAMES), COMMIT, DIR / "commits.jsonl", 25, slim_commit)
    else:
        fetch(one_per_cell(b), PAST, DIR / "before.jsonl", 4, slim_past)
