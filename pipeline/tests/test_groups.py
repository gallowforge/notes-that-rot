import random

from ntr import afterwards, groups

CH = {"offset": 10, "times": [1.7625e9 + 86400 * i for i in range(400)], "trace": [0] * 400}


def row(i, event, **more):
    r = {"born_verdict": "true", "truncated": False, "event": event, "false_idx": None, "end_idx": 409, "removal_verdict": None, "moved": False, "removed_with_file": False, "event_sha": "x", "event_days": 5.0,
         "repair": None, "repair_idx": None, "repair_days": None, "last_file_ended": False, "n": i, "prevalent": False}
    return r | more


ROWS = [row(0, "still_true"), row(1, "removed_true", removal_verdict="true", end_idx=30), row(2, "removed_true", removal_verdict="false", end_idx=40), row(3, "became_false", false_idx=40, repair="removed", repair_idx=60, end_idx=60),
        row(4, "became_false", false_idx=350, repair="still_false"), row(5, "removed_true", removal_verdict="false", end_idx=45, removed_with_file=True), row(6, "removed_true", removal_verdict="false", end_idx=45, moved=True)]


def test_the_lot_changes_the_outcome_and_not_the_break():
    d, seen = {"history": {"rows": ROWS, "chain": CH}}, {2: set(), 3: set(), 4: set()}
    for s in range(40):
        out = groups.deal(d, "corrected or left", random.Random(s))["history"]["rows"]
        assert [r["n"] for r in out] == list(range(7)) and all(out[i] is ROWS[i] for i in (0, 1, 5, 6))  # no break, or a case that is counted neither way
        for i, at in ((2, 40), (3, 40), (4, 350)):
            assert groups.breaks(out[i]) and (out[i]["false_idx"] if out[i]["event"] == "became_false" else out[i]["end_idx"]) == at
            seen[i].add(out[i]["event"])
        only = groups.deal(d, "repaired or not", random.Random(s))["history"]["rows"]
        assert [r["event"] for r in only] == [r["event"] for r in ROWS] and only[2] is ROWS[2]
    assert all(v == {"became_false", "removed_true"} for v in seen.values())


def lives(seed):
    lot, of_repo, when = random.Random(seed), random.Random(5), lambda q: 1.7625e9 + 7.5e6 * q
    return [{"repo": f"r{of_repo.randint(0, 30)}", "kind": "path", "commit": i // 3, "when": when(i // 3 % 5), "days": 3.0, "mark": i // 3 % 2 == 0, "to": lot.choice((1, 2))} for i in range(600)]


def test_the_groups_of_the_rise_stay_and_a_group_by_outcome_is_noticed(monkeypatch):
    a, b = ({"rise": afterwards.rise(lives(s))} for s in (1, 2))
    bad, _, n = groups.compare(a, b, {})
    assert not bad and n > 100
    # broken on purpose: the biggest commits are looked for among those that corrected everything
    real = afterwards.rise
    broken = lambda rows: real([r for r in rows if not any(x["to"] == 1 for x in rows if (x["repo"], x["commit"]) == (r["repo"], r["commit"]))])
    bad, _, _ = groups.compare({"rise": broken(lives(1))}, {"rise": broken(lives(2))}, {})
    assert bad


def test_a_change_needs_its_reason():
    a, b = {"x": {"den": 5, "est": 1}, "y": {"claims": 7}}, {"x": {"den": 6, "est": 2}, "y": {"claims": 7}}
    assert groups.compare(a, b, {})[0] == ["x/den: 5 -> 6"] and groups.compare(a, b, {"^x/": "why"})[:2] == ([], {"^x/"})


def test_a_slope_may_be_missing_and_may_not_change_its_members():
    at = lambda n: {"rise": {"path": {"slope of the share of commits that left a claim stale": {"repositories": n} if n else {"fitted": False}}}}
    rules = groups.ALLOWED["corrected or left"]
    assert groups.compare(at(154), at(None), rules)[:2] == ([], {groups.SLOPE})
    assert groups.compare(at(154), at(153), rules)[0]
