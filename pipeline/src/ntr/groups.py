"""Is any group of the analysis formed by the outcome it is said to have? Shown by doing it: outcomes are dealt out by lot and the analysis runs again.

    python -m ntr.groups RUN [RUN ...] --held-out [--repositories N]      writes results/afterwards/groups.json

Two outcomes carry sentences. (1) A breaking change is *corrected in the same commit or left stale*: here a coin decides, for every breaking change. (2) A stale claim *is repaired after some days or not*:
here the coin and the day are drawn anew. What happened in the project (which claim broke, when, in which commit) stays as it is. How many of a group were corrected or repaired may
change; how many are in it, and in how many repositories and commits, may not. What does change stands in ALLOWED, each with its reason; a reason that is not needed any more is a fault, too.
Added on 25 December 2026, after the results were known (rule 39 of the author's own standard, made after a sibling study had been misled by such a group).
"""

from __future__ import annotations

import gzip
import json
import random
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

from . import afterwards, bootstrap, study
from .paths import DATA_DIR, ROOT

SIZE = {"claims", "den", "repos", "repositories", "commits", "breaking_changes", "claim_months", "introduced", "checkable", "uses", "became_stale", "events", "at_risk_after"}
FITTED = "a slope is only fitted with 30 breaking changes (or commits) of each outcome or more (section 8.4): the rule decides whether the number exists, not who is in it. Accepted only where the whole slope is missing on one side; a size that changes from one number to another is a fault"
SLOPE = r"^study/breaking_changes/.*/trend_of_share_left_stale/|^rise/.*/slope of the share of commits that left a claim stale/"
STALE = "the group is the claims that were left stale, and the coin has just decided anew which these are; the sentences about them ask what came after"
USES = "a claim that is corrected leaves the note, and one that is left stale is used on until somebody repairs it: these uses are what the study counts, not a group it compares"
# pattern of a number's name -> why it changes. Nothing else may
ALLOWED: dict[str, dict[str, str]] = {
    "corrected or left": {SLOPE: FITTED, r"^study/repair/|^study/period/.*/became_stale$": STALE, r"^study/replay/": USES},
    "repaired or not": {SLOPE: FITTED, r"^study/replay/": USES}}


def breaks(r: dict) -> bool:
    return r["born_verdict"] == "true" and not r["truncated"] and (r["event"] == "became_false" or r["event"] == "removed_true" and r["removal_verdict"] == "false" and not r["moved"] and not r["removed_with_file"])


def _repair(r: dict, i: int, ch: dict, lot: random.Random) -> dict:
    off, times = ch["offset"], ch["times"]
    last = off + len(times) - 1
    j = lot.randint(i + 1, last) if i < last else i
    day = lambda x: max(0.0, (times[x - off] - times[i - off]) / 86400)
    if lot.random() < 0.5 or j == i:
        return {"repair": "still_false", "repair_idx": None, "repair_sha": None, "repair_days": day(last), "end_idx": last}
    return {"repair": "removed", "repair_idx": j, "repair_sha": "lot", "repair_days": day(j), "end_idx": j}


def deal(d: dict, what: str, lot: random.Random) -> dict:
    """One repository's record with one outcome dealt out by lot."""
    h = d.get("history") or {}
    ch = h.get("chain")
    if not ch or not h.get("rows"):
        return d
    rows = []
    for r in h["rows"]:
        if not breaks(r) or (what == "repaired or not" and r["event"] != "became_false"):
            rows.append(r)
            continue
        i = r["false_idx"] if r["event"] == "became_false" else r["end_idx"]
        i = min(max(i, ch["offset"]), ch["offset"] + len(ch["times"]) - 1)
        if what == "repaired or not" or lot.random() < 0.5:
            keep = {} if r["event"] == "became_false" else {"event": "became_false", "false_idx": i, "false_sha": r["event_sha"], "false_reason": "lot", "removal_verdict": None, "cochange": False}
            rows.append(r | keep | {"removed_with_file": False, "moved": False} | _repair(r, i, ch, lot))
        else:
            rows.append(r | {"event": "removed_true", "removal_verdict": "false", "cochange": True, "removed_with_file": False, "moved": False, "end_idx": i, "false_idx": None, "repair": None, "repair_idx": None, "repair_days": None})
    return d | {"history": h | {"rows": rows}}


def write(files: list, run: str, what: str | None, seed: int = 1) -> None:
    dest = DATA_DIR / "stream" / run / "repos"
    assert run.startswith("dealt-")
    if dest.parent.exists():
        shutil.rmtree(dest.parent)  # made by this function only
    dest.mkdir(parents=True)
    for f in files:
        if what is None:
            (dest / f.name).symlink_to(f)
        else:
            with gzip.open(dest / f.name, "wt", compresslevel=1) as g:
                json.dump(deal(json.load(gzip.open(f)), what, random.Random(f"{seed}/{what}/{f.name}")), g)


def sizes(x, at: str = "") -> dict:
    """Every number of the results that says how many are in a group."""
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            here = f"{at}/{k}" if at else str(k)
            if k in SIZE and isinstance(v, (int, float)):
                out[here] = v
            else:
                out |= sizes(v, here)
    return out


def analysis(run: str) -> dict:
    study.B_CURVE, study.DRAWS, study.B, afterwards.DRAWS = 10, 200, 100, 5  # intervals are not looked at here
    bootstrap.interval, bootstrap.mean_of_ratios = (lambda *a, **k: [0.0, 0.0]), (lambda *a, **k: [0.0, 0.0])
    S = study.run([run], with_cox=False)
    rows = afterwards.collect([run], set())
    return {"study": S, "hundred": afterwards.hundred(rows), "rise": afterwards.rise(rows)}


def compare(a: dict, b: dict, allowed: dict[str, str]) -> tuple[list[str], set[str], int]:
    """Names of the group sizes that changed without a reason, the reasons that were needed, and how many sizes were compared."""
    x, y = sizes(a), sizes(b)
    bad, used = [], set()
    for k in sorted(set(x) | set(y)):
        if abs(x.get(k, 0) - y.get(k, 0)) > 1e-6 * max(1, abs(x.get(k, 0))):
            why = next((p for p in allowed if re.search(p, k) and (allowed[p] != FITTED or (k in x) != (k in y))), None)
            if why is None:
                bad.append(f"{k}: {x.get(k)} -> {y.get(k)}")
            else:
                used.add(why)
    return bad, used, len(set(x) | set(y))


def main(argv: list[str]) -> None:
    n = int(argv[argv.index("--repositories") + 1]) if "--repositories" in argv else 400
    runs = [a for i, a in enumerate(argv) if not a.startswith("--") and argv[i - 1] != "--repositories"]
    skip = study.seen_before() if "--held-out" in argv else set()
    files = [f for f in study.stream_files(runs) if f.name.removesuffix(".json.gz").replace("__", "/", 1).lower() not in skip]
    files = sorted(random.Random(39).sample(files, min(n, len(files))))
    write(files, "dealt-0", None)
    for i, what in enumerate(ALLOWED, 1):
        write(files, f"dealt-{i}", what)
    with ProcessPoolExecutor(3) as pool:
        real, *dealt = pool.map(analysis, [f"dealt-{i}" for i in range(3)])
    report = {"added": afterwards.ADDED, "records": len(files), "repositories": real["study"]["repositories_analysed"], "dealt": {}}
    for what, other in zip(ALLOWED, dealt):
        bad, used, m = compare(real, other, ALLOWED[what])
        report["dealt"][what] = {"group_sizes_compared": m, "changed_without_a_reason": bad, "changed_with_a_reason": {p: ALLOWED[what][p] for p in sorted(used)}, "reasons_not_needed": sorted(set(ALLOWED[what]) - used)}
        print(what, m, "sizes;", len(bad), "changed without a reason;", len(used), "reasons used; not needed:", sorted(set(ALLOWED[what]) - used))
        print("\n".join(sorted({re.sub(r"(agent|doc)/(path|command|version)", "G/K", re.sub(r"policies/[^/]*", "policies/P", re.sub(r"^study/replay/\w+", "study/replay/U", re.sub(r"20\d\dQ\d( and earlier)?", "Q", b.split(":")[0])))) for b in bad})[:90]))
    for i in range(3):
        shutil.rmtree(DATA_DIR / "stream" / f"dealt-{i}")
    (ROOT / "results" / "afterwards" / "groups.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
