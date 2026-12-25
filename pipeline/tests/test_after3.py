"""The looks after review 3, on rows made by hand."""

import json

import numpy as np

from ntr import before3, commits3, corrections_text, merge_style, placebo
from ntr.after3 import outcome, quarter
from ntr.rates import QUARTERS

T0 = dict((q, lo) for q, lo, _ in QUARTERS)["2026Q1"] + 1000


def row(target, what, end, born=0, **kw):
    verdict = {"corrected": "false", "ended": "false", "out": "true"}.get(what)
    event = {"stale": "became_false", "there": "still_true", "unchecked": "censored_nc"}.get(what, "removed_true")
    r = {"repo": "a/b", "kind": "path", "ctype": "path", "target": target, "fid": "N", "moves": [], "born_idx": born, "end_idx": end, "false_idx": end if what == "stale" else None, "what": what, "event": event, "removal_verdict": verdict, "moved": what == "merged", "removed_with_file": what == "ended",
         "born_verdict": "true", "born_reason": "exact", "ltext": target, "born_time": T0, "when": T0 + 86400, "event_days": 1.0, "repair": None, "attrs": {}, "file": "N", "event_sha": f"s{end}", "false_sha": f"s{end}"}
    return r | kw


def pop(rows, versions=(0, 5)):
    return [{"name": "a/b", "source": "fresh", "rows": rows, "files": [{"fid": "N", "version_idx": list(versions), "ended_sha": None}], "chain": {"offset": 0, "times": [T0 + 1000 * i for i in range(10)], "trace": [0] * 10}}]


def test_the_placebo_counts_only_unbroken_statements_that_stood_in_the_same_note():
    rows = [row("broken", "corrected", 5), row("gone too", "out", 5), row("stays", "there", 9), row("stays 2", "there", 9), row("later", "there", 9, born=5), row("left before", "out", 3), row("stale before", "stale", 3), row("other note", "there", 9, fid="M"),
            row("not checkable", "unchecked", 5), row("still said elsewhere", "merged", 5, removal_verdict="true")]
    got = placebo.neighbours(pop(rows), ("path",))
    here = [r for r in got if r["commit"][1] == 5]
    assert len(here) == 1 and (here[0]["went"], here[0]["stay"]) == (1, 3)  # stays, stays 2, and the one that another note still says
    assert here[0]["corrected"] == 1 and here[0]["edited"] == 1


def test_a_statement_that_goes_stale_at_the_commit_is_no_neighbour_of_the_broken_one():
    got = placebo.neighbours(pop([row("a", "corrected", 5), row("b", "stale", 5), row("c", "there", 9)]), ("path",))
    assert [(r["corrected"], r["went"], r["stay"]) for r in got] == [(1.0, 0, 1), (0.0, 0, 1)]


def test_a_moved_statement_counts_in_the_note_it_stood_in():
    got = placebo.neighbours(pop([row("a", "corrected", 5), row("moved here", "there", 9, fid="M", moves=[(2, "N")]), row("moved away", "there", 9, moves=[(3, "M")])]), ("path",))
    assert (got[0]["went"], got[0]["stay"]) == (0, 1)


def made(rise_broken, rise_unbroken, seed=1, n=4000):
    rng, rows = np.random.default_rng(seed), []
    names = placebo.NAMES
    lohi = {q: (lo, hi) for q, lo, hi in QUARTERS}
    for j in range(n):
        q = j % 5
        lo, hi = lohi[names[q]]
        rows.append({"repo": f"r{rng.integers(150)}", "q": names[q], "when": lo + 1 + rng.random() * min(hi - lo, 7e6), "age": 40.0, "corrected": float(rng.random() < 0.3 + rise_broken * q), "went": int(rng.binomial(10, 0.05 + rise_unbroken * q)), "stay": 0})
        rows[-1]["stay"] = 10 - rows[-1]["went"]
    return rows


def test_the_rule_says_stands_falls_and_weakened_where_it_should():
    assert placebo.verdict_a1(placebo.contrast(made(0.12, 0.0))) == "stands"
    assert placebo.verdict_a1(placebo.contrast(made(0.12, 0.12))) == "falls"
    assert placebo.verdict_a1(placebo.contrast(made(0.0, 0.0))) == "falls"
    assert placebo.verdict_a1(placebo.contrast(made(0.14, 0.09))) == "weakened"


def test_the_way_of_merging_is_read_from_parents_and_the_first_line_only():
    say = lambda message, parents=1: merge_style.style(commits3.slim_commit({"parents": {"totalCount": parents}, "message": message, "changedFilesIfAvailable": 1, "associatedPullRequests": {"nodes": []}}))
    assert say("Fix (#12)\n\nbody") == "numbered" and say("Fix\n\ncloses (#12)") == "direct" and say("Merge pull request #3 from x", 2) == "merge" and say("") == "direct"
    assert merge_style.style(None) == "gone"
    assert commits3.slim_commit({"parents": {"totalCount": 1}, "message": "x"})["merged_pr"] is None


def test_a_rise_that_is_only_a_change_of_the_mix_is_gone_within_direct_commits():
    rng, rows, lohi = np.random.default_rng(3), [], {q: (lo, hi) for q, lo, hi in QUARTERS}
    for j in range(6000):
        q = j % 5
        merged = rng.random() < 0.1 + 0.18 * q  # more and more merges; inside each way nothing changes
        lo, hi = lohi[placebo.NAMES[q]]
        rows.append({"repo": f"r{rng.integers(200)}", "sha": str(j), "q": placebo.NAMES[q], "when": lo + 1 + rng.random() * 7e6, "age": 40.0, "corrected": float(rng.random() < (0.9 if merged else 0.3)), "style": "merge" if merged else "direct", "merged_pr": False})
    v = merge_style.look(rows + [r | {"style": "numbered"} for r in rows if r["style"] == "direct"][:600])
    assert v["all"]["slopes"]["all projects"]["ci"][0] > 0 and v["outcome"] == "falls"
    s = v["with_indicators_for_the_style"]["all projects"]["ci"]
    assert s[0] < 0 < s[1]


def test_only_questions_are_sent():
    try:
        commits3.ask("mutation{x}")
    except AssertionError:
        return
    raise SystemExit("a mutation would have been sent")


def test_the_main_line_is_followed_through_first_parents():
    n = lambda i, p: {"oid": i, "committedDate": "2026-01-01T00:00:00Z", "changedFilesIfAvailable": 1, "parents": {"nodes": [{"oid": p}] if p else []}}
    assert [x[0] for x in commits3.slim_past({"history": {"nodes": [n("a", "b"), n("side", "c"), n("b", "c"), n("c", "not given")]}})] == ["a", "b", "c"]


def test_the_partner_has_a_similar_size_and_breaks_nothing():
    p = pop([row("a", "corrected", 5), row("b", "stale", 3)], versions=(0, 2, 5))
    from datetime import datetime, timezone
    day = lambda i: datetime.fromtimestamp(T0 + 1000 * i, timezone.utc).isoformat()
    line = [["s5", day(5), 10], ["s4", day(4), 100], ["s3", day(3), 10], ["s2", day(2), 9], ["s1", day(1), 6]]
    got, why = before3.partners(p, {("a/b", "s5"): line}, {("a/b", "s5"): {"idx": 5, "q": quarter(T0)}})
    assert got[0]["partner_files"] == 9 and got[0]["partner_edits"] == 1 and got[0]["breaking_edits"] == 1 and not why  # 4 is too large, 3 breaks a statement, 2 is nearest and edits the note


def test_the_part_of_the_difference_around_a_line():
    old = [f"line {i}" for i in range(1, 60)]
    new = old[:29] + old[30:]
    part, minus, plus = corrections_text.hunk(old, new, 30)
    assert "-line 30" in part and (minus, plus) == (1, 0)
    assert corrections_text.message("Fix\n\nCo-authored-by: A <a" + "@" + "b.co>\nsee c" + "@" + "d.org") == "Fix\n\nsee (address)"
    assert "needle" in corrections_text.cut("x" * 900 + "needle" + "y" * 900, "needle")


def test_outcomes():
    assert outcome({"event": "removed_true", "moved": False, "removal_verdict": "false", "removed_with_file": True}) == "ended"
    assert outcome({"event": "removed_true", "moved": True, "removal_verdict": "false"}) == "merged"
    json.dumps(outcome({"event": "still_true"}))
