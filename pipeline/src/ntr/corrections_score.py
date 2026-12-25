"""Look B of LOOKS-AFTER-REVIEW-3.md: the labels on "corrected in the breaking commit", joined with the key.

    python -m ntr.corrections_score      writes results/after-review-3/corrections.json
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter

import numpy as np
from scipy.stats import beta

from .after3 import ADDED, NAMES, population, quarter
from .corrections_packet import KEY
from .paths import ROOT
from .placebo import OUT

V = ROOT / "validation"
VALUES = ("put_right", "still_wrong", "other_reason", "cannot_tell")


def sheet(folder: str) -> dict[str, dict]:
    rows = {r["item"]: r for r in csv.DictReader(open(V / folder / "answers.csv"))}
    assert all(r["answer"] in VALUES and (r["how"] in ("new_place", "taken_out", "")) for r in rows.values()), folder
    return rows


def exact(k: int, n: int) -> dict:
    """The exact interval of Clopper and Pearson."""
    return {"k": k, "n": n, "share": round(k / n, 4), "ci": [round(float(beta.ppf(0.025, k, n - k + 1)), 4) if k else 0.0, round(float(beta.ppf(0.975, k + 1, n - k)), 4) if k < n else 1.0]}


def kappa(a: list, b: list) -> float | None:
    n, pa, pb = len(a), Counter(a), Counter(b)
    e = sum(pa[x] * pb[x] for x in pa) / n**2
    return None if e == 1 else round((sum(x == y for x, y in zip(a, b)) / n - e) / (1 - e), 4)


def count(rows: list[str]) -> dict:
    c, n = Counter(rows), sum(r != "cannot_tell" for r in rows)
    return {"items": len(rows), **{v: exact(c[v], n) for v in VALUES[:3]}, "cannot_tell": c["cannot_tell"]}


def by_labels(pop: list[dict], put: dict[str, tuple[int, int]], draws: int = 4000) -> dict:
    """The main share times the share put right, by quarter, and its rise: projects drawn again for the first, a beta distribution for the second."""
    names = [p["name"] for p in pop]
    K, N = np.zeros((len(names), 5)), np.zeros((len(names), 5))
    for i, p in enumerate(pop):
        for r in p["rows"]:
            if r["kind"] == "path" and r["what"] in ("stale", "corrected") and (q := quarter(r["when"])) in NAMES:
                N[i, NAMES.index(q)] += 1
                K[i, NAMES.index(q)] += r["what"] == "corrected"
    rng = np.random.default_rng(20261229)
    k, n = np.array([put[q] for q in NAMES], float).T
    est = K.sum(0) / N.sum(0) * k / n
    d = np.empty((draws, 5))
    for s in range(0, draws, 500):
        W = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=min(500, draws - s)).astype(float)
        d[s : s + len(W)] = (W @ K) / (W @ N) * rng.beta(k + 0.5, n - k + 0.5, size=(len(W), 5))
    q = lambda v: [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])]
    return {"by_quarter": {x: {"program": round(float(K.sum(0)[j] / N.sum(0)[j]), 4), "by_labels": round(float(est[j]), 4), "ci": q(d[:, j])} for j, x in enumerate(NAMES)},
            "rise_first_to_last_quarter": {"program": round(float((K.sum(0) / N.sum(0))[4] - (K.sum(0) / N.sum(0))[0]), 4), "by_labels": round(float(est[4] - est[0]), 4), "ci": q(d[:, 4] - d[:, 0])}}


def word(put: dict, controls: dict, rise: dict) -> str:
    """The table at the end of section 3 of the plan of these looks."""
    if controls["other_reason"]["k"] < 27:
        return "the labels do not tell the two apart: reported and not used; the paper says 'takes out or rewords'"
    every, quarters = put["all"]["put_right"]["share"], [put[q]["put_right"]["share"] for q in NAMES]
    if every >= 0.9 and min(quarters) >= 0.8:
        return "'corrects' stays, with the numbers"
    if every >= 0.75 and rise["ci"][0] > 0:
        return "'takes out or rewords'; the share by the labels stands beside it"
    return "the paper does not speak of corrections, and look A counts as fallen"


def main() -> None:
    assert hashlib.sha256(KEY.read_bytes()).hexdigest() == (V / "packet-corrections-v1-key.sha256").read_text().split()[0], "not the key that was committed before the passes"
    key = {k["item"]: k for k in map(json.loads, open(KEY))}
    A, B, third = sheet("corrections-pass-A"), sheet("corrections-pass-B"), sheet("corrections-third")
    assert set(A) == set(B) == set(key) and set(third) == {i for i in key if A[i]["answer"] != B[i]["answer"]}
    final = {i: (third[i] if i in third else A[i])["answer"] for i in key}
    pick = lambda what, q=None: [i for i in key if key[i]["what"] == what and q in (None, key[i]["quarter"])]
    put = {q or "all": count([final[i] for i in pick("corrected", q)]) for q in (*NAMES, None)}
    controls = count([final[i] for i in pick("out")])
    per = {f"{s} sample": count([final[i] for i in pick("corrected") if (key[i]["source"] == "fresh") == (s == "second")]) for s in ("first", "second")}
    rise = by_labels(population(), {q: (put[q]["put_right"]["k"], put[q]["put_right"]["n"]) for q in NAMES})
    both = [i for i in pick("corrected") if final[i] == "put_right" and i not in third]
    res = {"added": ADDED, "readers": {"A": "claude-sonnet-5-6", "B": "claude-opus-5-6, the model that finished the program", "third": "claude-haiku-5-5"},
           "agreement": {"items": len(key), "same_answer": sum(A[i]["answer"] == B[i]["answer"] for i in key), "kappa": kappa([A[i]["answer"] for i in key], [B[i]["answer"] for i in key]),
                         "same_answer_on_corrections": sum(A[i]["answer"] == B[i]["answer"] for i in pick("corrected")), "kappa_on_corrections": kappa([A[i]["answer"] for i in pick("corrected")], [B[i]["answer"] for i in pick("corrected")])},
           "each_pass_alone": {n: {"put_right": sum(s[i]["answer"] == "put_right" for i in pick("corrected")), "of": len(pick("corrected")), "by_quarter": {q: sum(s[i]["answer"] == "put_right" for i in pick("corrected", q)) for q in NAMES}} for n, s in (("A", A), ("B", B))},
           "how_it_was_put_right": {"both_put_right": len(both), "same_how": sum(A[i]["how"] == B[i]["how"] for i in both), "A": dict(Counter(A[i]["how"] for i in both)), "B": dict(Counter(B[i]["how"] for i in both))},
           "low_confidence": {n: {"items": sum(s[i]["confidence"] == "low" for i in key), "corrections": sum(s[i]["confidence"] == "low" for i in pick("corrected"))} for n, s in (("A", A), ("B", B))},
           "corrections": put | per, "controls": controls, "share_by_the_labels": rise, "outcome": word(put, controls, rise["rise_first_to_last_quarter"]),
           "not_put_right": [{"item": i, "quarter": key[i]["quarter"], "sample": key[i]["source"], "repo": key[i]["repo"], "sha": key[i]["sha"], "target": key[i]["target"], "answer": final[i], "note_A": A[i]["note"], "note_B": B[i]["note"]} for i in pick("corrected") if final[i] != "put_right"],
           "controls_not_other_reason": [{"item": i, "answer": final[i], "note_A": A[i]["note"]} for i in pick("out") if final[i] != "other_reason"]}
    # the worst case for every row that a reader was not sure of
    worst = {q: exact(sum(final[i] == "put_right" and "low" not in (A[i]["confidence"], B[i]["confidence"]) for i in pick("corrected", q)), len(pick("corrected", q))) for q in NAMES}
    res["if_every_unsure_item_were_not_put_right"] = worst
    (OUT / "corrections.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
