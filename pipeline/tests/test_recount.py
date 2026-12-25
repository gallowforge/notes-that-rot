import json

import numpy as np

from ntr import draws, recount, study
from ntr.paths import ROOT

STUDY = json.loads((ROOT / "results/held-out/study.json").read_text())
GOT = json.loads((ROOT / "results/recount/compare.json").read_text())
DRAWN = json.loads((ROOT / "results/afterwards/draws.json").read_text())


def lives(cells):
    """cells: (repository, group, kind, how many followed from their first commit, how many that stood there before)."""
    return np.array([(r, g, k, 10.0, 0, p, 5) for r, g, k, a, b in cells for p in [0] * a + [1] * b], float)


def test_the_two_lists_to_draw_from():
    L = lives([(0, 0, 0, 30, 0), (1, 0, 0, 100, 40), (1, 1, 0, 60, 0)])
    found = {(0, 0, 0): 400, (1, 0, 0): 140, (1, 1, 0): 60}
    small, big, docs = draws.cells(L, found, "study")
    assert (small[0], len(small[1]), big[0], len(big[1]), docs[0]) == (400, 30, 140, 140, 60)
    assert [(n, len(js)) for n, js in draws.cells(L, found, "recount")] == [(30, 30), (100, 100), (60, 60)]


def test_the_lot_takes_fifty_of_all_that_were_found():
    L = lives([(0, 0, 0, 100, 0), (1, 0, 0, 20, 0)])
    rng = np.random.default_rng(1)
    left = [draws.draw(draws.cells(L, {(0, 0, 0): 400, (1, 0, 0): 20}, "study"), rng) for _ in range(400)]
    first = np.array([(x < 100).sum() for x in left])
    assert abs(first.mean() - 50 * 100 / 400) < 0.6 and first.max() <= study.CAP  # 50 of the 400 found, a quarter of them followed
    assert all((x >= 100).sum() == 20 and len(np.unique(x)) == len(x) for x in left)
    assert all(len(draws.draw(draws.cells(L, {}, "recount"), rng)) == 70 for _ in range(5))


def test_what_counts_as_the_same_number():
    e = {"type": "estimate", "study": 1.0, "study_ci": [0.8, 1.2], "recount": 1.0, "recount_ci": [0.8, 1.2]}
    assert recount.agree(e) and recount.agree(e | {"recount": 1.019}) and not recount.agree(e | {"recount": 1.03}) and not recount.agree(e | {"recount_ci": [0.8, 1.3]})
    c = {"type": "count", "study": 10_000, "recount": 10_050}
    assert recount.agree(c) and not recount.agree(c | {"recount": 10_060}) and recount.agree({"type": "count", "study": 10, "recount": 13}) and not recount.agree({"type": "count", "study": 10, "recount": 14})


def test_a_difference_needs_a_reason_that_was_computed():
    p = {"what": "stale uses, agent/command", "study": 100, "recount": 120}
    assert recount.reason(p, {}, {}) is None
    assert recount.reason(p, {p["what"]: {"study_on_these_files": 119, "recount": 120, "same": False}}, {}) is None
    assert recount.reason(p, {p["what"]: {"study_on_these_files": 120, "recount": 120, "same": True}}, {})
    cap = {r: {"H2d": {"hazard_ratio_2.5_50_97.5": [1.2, 1.3, 1.4]}} for r in ("study", "recount")}
    q = {"what": "ratio h2d, at most 50 per project", "study": 1.28, "recount": 1.33}
    assert recount.reason(q, {}, cap) and recount.reason(q | {"recount": 1.5}, {}, cap) is None


def test_the_written_comparison_is_the_one_the_program_makes():
    ps = recount.pairs()
    assert [(p["what"], p["study"], p["recount"]) for p in ps] == [(p["what"], p["study"], p["recount"]) for p in GOT["pairs"]] and len({p["what"] for p in ps}) == len(ps)
    assert all(p["agree"] == recount.agree(p) and (p["agree"] or p["why"]) for p in GOT["pairs"])


def test_the_looks_stand_on_the_published_statements():
    for k in study.KINDS:
        q = STUDY["breaking_changes"][f"agent/{k}"]["by_quarter"]
        for part in ("old statements", "fixed panel"):
            assert 0 < DRAWN[part][k]["breaking_changes"] < sum(x["breaking_changes"] for n, x in q.items() if "earlier" not in n)
    S1 = json.loads((ROOT / "results/held-out/sensitivity.json").read_text())["table"]["S1 at most 50 claims of a kind per repository"]
    lo, _, hi = DRAWN["cap"]["study"]["H2d"]["hazard_ratio_2.5_50_97.5"]
    assert lo <= S1["RQ2 hazard ratio, README and CONTRIBUTING against instruction files"]["path"]["est"] <= hi
