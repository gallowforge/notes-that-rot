"""Two descriptive looks added on 25 December 2026, after the results on the held-out repositories were known. Neither is part of the plan and neither carries a verdict.

    python -m ntr.afterwards RUN [RUN ...] --held-out      writes results/afterwards/hundred.json and rise.json

1. `hundred`: what had become of a hundred claims that were true when written, some days later: still there and true; taken out before it was wrong; corrected in the
   commit that made it wrong; wrong for a while and not any more; still wrong. Aalen-Johansen estimates of these five
   states over the age of the claim, with the claims that could not be followed to that age leaving the risk set (state occupation is estimated consistently
   without the Markov property: Datta and Satten 2001), and intervals over repositories. The study's own curves (section 7.2) are the check: "went stale"
   and "left the note before" have to be the same. "Corrected" includes a line that the commit took out. "Not any more" means that the line was changed or taken out, that
   what it names came back, or that the note itself ended. A note that ended in the very commit that made its claims wrong neither corrected them nor kept them wrong (section 7.3): they were
   taken out before they were wrong, and their share stands by itself.
2. `rise`: the share of breaking changes that the same commit corrects rose. Counted by claim, one commit can weigh hundreds of times as
   much as another. Here it is counted by commit, by the size of the commit, by whether the repository had a breaking change before 2026Q2 or not, and by whether the
   commit carries the mark of a coding agent. It says where the rise is seen. It does not say why.
"""

from __future__ import annotations

import gzip
import json
import sys

import numpy as np

from . import rates, study
from .paths import DATA_DIR, ROOT
from .policy import kind_of
from .study import excluded_files, seen_before, stream_files

TRUE, OUT, FIXED, MENDED, WRONG = STATES = ("still there and true", "taken out before it was wrong", "corrected in that commit", "wrong for a while", "still wrong")
PARTS = {"the line was taken out or changed while true": 3, "the whole note ended while the claim was true": 4, "the whole note ended in the commit that made the claim wrong": 5}
STEP = 0.25  # days
DAYS = (90, 180, 365)
DRAWS = 1000
MARK = 2  # bit of the commit's trace that says "made with a coding agent"
SIZES = (("1", 1, 1), ("2 to 9", 2, 9), ("10 and more", 10, 10**9))
SPLIT = "2026Q2"
ADDED = "25 December 2026, after the results were known"


def collect(runs: list[str], skip: set[str]) -> list[dict]:
    """One dictionary per life of a claim of an instruction file that was true when written. The same claims as in study.py."""
    why, _ = excluded_files(runs)
    out = []
    for fn in stream_files(runs):
        d = json.load(gzip.open(fn))
        name, h, hist = d["meta"]["full_name"], d.get("head") or {}, d.get("history") or {}
        if name.lower() in skip or d.get("error") or hist.get("error") or not hist.get("rows") or (hist.get("stats") or {}).get("timeout"):
            continue
        ok = {f["path"] for f in h.get("files", []) if (name, f["path"]) not in why}
        ended = {f["fid"] for f in hist.get("ended_files", []) if (name, f["fid"]) not in why}
        ch = hist.get("chain") or {}
        for r in hist["rows"]:
            if r["group"] != "agent" or r["truncated"] or r["prevalent"] or r["born_verdict"] != "true":
                continue
            if (r["fid"] not in ended) if r.get("ended_sha") or r.get("file_ended") else (r["file"] not in ok):
                continue
            stale, gone = r["event"] == "became_false", r["event"] == "removed_true" and not r["moved"]
            fixed = gone and r["removal_verdict"] == "false"
            days = r["event_days"] if r["event_days"] is not None else r["observed_days"] or 0.0
            i = r["false_idx"] if stale else r["end_idx"]
            t = ch.get("trace")
            out.append({"repo": name, "run": fn.parent.parent.name, "kind": kind_of(r), "days": days or 0.0, "to": 1 if stale else 0 if not gone else {(True, False): 2, (False, False): 3, (False, True): 4, (True, True): 5}[fixed, bool(r.get("removed_with_file"))],
                        "rest": (r["repair_days"] or 0.0) if stale else 0.0, "repaired": stale and r["repair"] in ("removed", "target_restored"),
                        "when": r["born_time"] + (days or 0.0) * 86400, "commit": i, "branch": d["meta"].get("branch"), "file": r["file"], "target": r["target"], "sha": r["event_sha"], "exact": r["born_reason"] == "exact", "mark": bool(t[min(max(i - ch["offset"], 0), len(t) - 1)] & MARK) if t and i is not None else None})
    return out


# ---- 1. a hundred claims
def occupation(days: np.ndarray, to: np.ndarray, rest: np.ndarray, repaired: np.ndarray, repo: np.ndarray, W: np.ndarray, last: float = max(DAYS)) -> np.ndarray:
    """State occupation on a grid of `STEP` days: array (draws, days in DAYS up to last, seven columns: still true,
    stale now, corrected in time, and the three parts of "taken out", then stale once and not any more). to: 0 censored, 1 stale, 2 corrected in time, 3 to 5 as in PARTS."""
    m = int(round(last / STEP)) + 1
    slot = lambda x: np.minimum(np.ceil(np.maximum(x, 0) / STEP).astype(int), m)  # an event is counted at the end of its slot
    a, z = slot(days), slot(days + rest)
    R = W.shape[1]

    def count(at, which):
        """W @ (events per repository and slot)"""
        M = np.zeros((R, m + 1), dtype=np.float32)
        np.add.at(M, (repo[which], at[which]), 1)
        return W @ M

    leave, n = count(a, np.ones(len(a), bool)), W @ np.bincount(repo, minlength=R).astype(np.float32)
    ev = {s: count(a, to == s) for s in range(1, 6)}
    enter, out, mend = ev[1], count(z, to == 1), count(z, (to == 1) & repaired)
    at_risk = n[:, None] - np.concatenate([np.zeros((len(W), 1), np.float32), np.cumsum(leave, 1)[:, :-1]], 1)
    held = np.cumsum(enter, 1) - np.concatenate([np.zeros((len(W), 1), np.float32), np.cumsum(out, 1)[:, :-1]], 1)  # stale at the start of the slot or in it
    P = np.zeros((len(W), 7))
    P[:, 0] = 1
    res, want = [], {int(round(d / STEP)): d for d in DAYS if d <= last}
    div = lambda x, y: np.divide(x, y, out=np.zeros(len(x)), where=y > 0)
    for t in range(m):
        true = P[:, 0].copy()
        for s in ev:
            step = true * div(ev[s][:, t].astype(float), at_risk[:, t].astype(float))
            P[:, 0] -= step
            P[:, s] += step
        step = P[:, 1] * div(mend[:, t].astype(float), held[:, t].astype(float))
        P[:, 1] -= step
        P[:, 6] += step
        if t in want:
            res.append(P.copy())
    return np.stack(res, 1)


def squares(shares: list[float]) -> list[int]:
    """A hundred whole statements for a picture: rounded down, and the rest to the largest remainders."""
    x = [100 * v / sum(shares) for v in shares]
    n = [int(v) for v in x]
    for i in sorted(range(len(x)), key=lambda i: n[i] - x[i])[: 100 - sum(n)]:
        n[i] += 1
    return n


def hundred(rows: list[dict]) -> dict:
    out = {}
    names = {n: i for i, n in enumerate(sorted({r["repo"] for r in rows}))}
    for k in ("path", "command", "version"):
        x = [r for r in rows if r["kind"] == k]
        col = lambda n, t=float: np.array([r[n] for r in x], dtype=t)
        repo, days = np.array([names[r["repo"]] for r in x]), col("days")
        used = np.unique(repo)
        columns = {TRUE: [0], OUT: [3, 4, 5], FIXED: [2], MENDED: [6], WRONG: [1], **{p: [c] for p, c in PARTS.items()}}
        repo = np.searchsorted(used, repo)
        R = len(used)
        W = np.vstack([np.ones(R), np.random.default_rng(study.SEED).multinomial(R, np.full(R, 1 / R), size=DRAWS)]).astype(np.float32)
        P = occupation(days, col("to", int), col("rest"), col("repaired", bool), repo, W)
        out[k] = {"claims": len(x), "repositories": R}
        for j, d in enumerate(DAYS):
            share = {n: P[:, j, c].sum(1) for n, c in columns.items()}
            one = lambda v: {"est": round(float(v[0]), 5), "ci": [round(float(c), 5) for c in np.percentile(v[1:], [2.5, 97.5])]}
            out[k][str(d)] = {"followed_that_long": int((days >= d).sum()), "repositories_followed_that_long": int(len(np.unique(repo[days >= d]))),
                              **{s: one(share[s]) for s in STATES}, "of the second state": {p: one(share[p]) for p in PARTS},
                              "whole_statements": dict(zip(STATES, squares([share[s][0] for s in STATES])))}
    return out


# ---- 2. the rise
def rise(rows: list[dict]) -> dict:
    out = {}
    quarters = [q for q in rates.QUARTERS if q[0] >= "2025Q4"]
    for k in ("path", "command", "version"):
        x = [r for r in rows if r["kind"] == k and r["to"] in (1, 2)]
        by: dict = {}
        for r in x:
            c = by.setdefault((r["repo"], r["commit"]), {"repo": r["repo"], "when": r["when"], "mark": r["mark"], "n": 0, "left": 0, "ages": []})
            c["n"] += 1
            c["left"] += r["to"] == 1
            c["ages"].append(r["days"])
        C = list(by.values())
        first = {}
        for c in C:
            first[c["repo"]] = min(first.get(c["repo"], np.inf), c["when"])
        cut = next(lo for q, lo, _ in quarters if q == SPLIT)
        groups = {"all": lambda c: True, **{f"commits that broke {n}": (lambda c, a=a, b=b: a <= c["n"] <= b) for n, a, b in SIZES},
                  "repositories with a breaking change before 2026Q2": lambda c: first[c["repo"]] <= cut, "repositories without one before 2026Q2": lambda c: first[c["repo"]] > cut,
                  "commits with the mark of an agent": lambda c: c["mark"] is True, "commits without it": lambda c: c["mark"] is False}
        res = {}
        for g, belongs in groups.items():
            y = [c for c in C if belongs(c)]
            table = {}
            for q, lo, hi in quarters:
                z = [c for c in y if lo < c["when"] <= hi]
                n, rep = sum(c["n"] for c in z), {}
                for c in z:
                    rep.setdefault(c["repo"], []).append(c["left"] == 0)
                table[q] = {"commits": len(z), "claims": n, "repositories": len(rep), "commits_that_left_none_stale": sum(c["left"] == 0 for c in z), "claims_corrected": n - sum(c["left"] for c in z),
                            "largest_commit": max((c["n"] for c in z), default=0), "claims_in_the_ten_largest_commits": sum(sorted((c["n"] for c in z), reverse=True)[:10])}
            col = lambda f: np.array([f(c) for c in y], dtype=float)
            rep = np.array([c["repo"] for c in y])
            res[g] = {"by_quarter": table, "slope of the share of commits that left a claim stale": rates.share_trend(col(lambda c: c["left"] > 0), col(lambda c: c["when"]), col(lambda c: float(np.median(c["ages"]))), rep) if y else {"fitted": False}}
        out[k] = res
    return out


def main(argv: list[str]) -> None:
    runs, held = [a for a in argv if not a.startswith("--")], "_held_out" if "--held-out" in argv else ""
    base = DATA_DIR / "stream" / runs[0]
    rows = collect(runs, seen_before() if held else set())
    S, H, T = json.loads((base / f"study{held}.json").read_text()), hundred(rows), rise(rows)
    each = {n: hundred([r for r in rows if r["run"] == n]) for n in runs} if len(runs) > 1 else {}  # the two samples were drawn differently: each alone
    for k in ("path", "command", "version"):  # the same claims and the same curves as in the main analysis
        d, bq = S["decay"][f"agent/{k}"], S["breaking_changes"][f"agent/{k}"]["by_quarter"]
        assert H[k]["claims"] == d["claims"], (k, H[k]["claims"], d["claims"])
        for j, day in enumerate(DAYS):
            x, i = H[k][str(day)], study.HORIZONS.index(day)
            stale, left = x[WRONG]["est"] + x[MENDED]["est"], x[FIXED]["est"] + x[OUT]["est"]
            assert abs(stale - d["cif_event"][i]["est"]) < 0.002 and abs(left - d["cif_competing"][i]["est"]) < 0.003, (k, day, stale, d["cif_event"][i], left, d["cif_competing"][i])
        for q, t in T[k]["all"]["by_quarter"].items():
            assert (t["claims"], t["claims_corrected"], t["commits"]) == (bq[q]["breaking_changes"], bq[q]["corrected_in_the_same_commit"], bq[q]["commits"]), (k, q, t, bq[q])
    dest = ROOT / "results" / "afterwards" if held else base / "afterwards"
    dest.mkdir(parents=True, exist_ok=True)
    head = {"added": ADDED, "plan": "not part of it: no prediction, no verdict", "grammar": S["grammar"], "history_rules": S["history_rules"], "repositories_analysed": S["repositories_analysed"]}
    if held:  # what a reader needs beside the picture: how often the readers confirmed what the program calls a change that made a claim wrong, and what its own errors could do
        E = json.loads((ROOT / "validation" / "packet-heldout-v1-results.json").read_text())["resolved"]["events"]
        for k in H:
            H[k]["confirmed_by_the_model_readers"] = {n: E[k]["real"][n] for n in ("k", "n", "wilson95")}
            H[k]["gone_stale_per_100_claim_months"] = {"as_the_program_reads_it": S["decay"][f"agent/{k}"]["stale_per_100_claim_months"]["est"], "corrected_with_the_labels": {n: S["decay_corrected"][k][n] for n in ("est", "ci")}}
    (dest / "hundred.json").write_text(json.dumps(head | {"states": STATES, "kinds": H, "samples": each}, indent=1) + "\n")
    (dest / "rise.json").write_text(json.dumps(head | {"kinds": T}, indent=1) + "\n")
    for k in H:
        x = H[k]["365"]
        print(k, H[k]["claims"], "claims in", H[k]["repositories"], "repositories;", x["followed_that_long"], "in", x["repositories_followed_that_long"], "followed for a year")
        for n, v in [*((s, x[s]) for s in STATES), *(("   " + p, v) for p, v in x["of the second state"].items())]:
            print(f"   {n}: {100 * v['est']:.1f} ({100 * v['ci'][0]:.1f} to {100 * v['ci'][1]:.1f})")


if __name__ == "__main__":
    main(sys.argv[1:])
