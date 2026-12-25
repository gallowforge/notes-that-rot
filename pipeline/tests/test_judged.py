"""The table of predictions, against the written rule and not against the program that applied it."""
import json
import math

import pytest

from ntr import judged

have = (judged.RESULTS / "verdicts.json").exists()
pytestmark = pytest.mark.skipif(not have, reason="no held-out results here")


def test_the_words_are_the_plans():
    P = judged.plan()
    W = judged.wording(P)
    flat = " ".join(P.split())
    for r in W["rows"].values():
        assert r["means"] in P and r["against"] in P and r.get("wording", "") in flat
    assert W["larger"] in flat and set(W["controls"]) == {"N1", "N2", "N3", "N4", "N5", "P1", "P2"}
    assert W["rows"]["H3a, commands repaired faster"]["direction"] == "direction predicted"
    assert W["rows"]["H3a, commands repaired faster"]["wording"].endswith("is above 1.")


def test_nothing_is_left_out_and_nothing_twice():
    J, V = judged.judge(), json.loads((judged.RESULTS / "verdicts.json").read_text())
    names = [x["judged_as"] for x in J["predictions"]]
    assert sorted(names) == sorted([*V["tests"], *V["findings"]])


def test_the_answers_follow_the_written_rule():
    """Section 3 read again, without ntr.verdict: Holm over four p-values, then the table of answers, then the three checks of section 8.8."""
    J = {x["judged_as"][:3].strip(): x for x in judged.judge()["predictions"] if not x["seen_on_the_slice_before_the_plan"]}
    order, significant, going = sorted(J, key=lambda h: J[h]["p"]), {}, True
    for i, h in enumerate(order):
        going = going and J[h]["p"] <= 0.05 / (4 - i)
        significant[h] = going
    want = {}
    for h, x in J.items():
        if h == "H4":
            a, b = x["result"]["by_use"]["est"], x["result"]["by_repository"]["est"]
            want[h] = "supported" if significant[h] and max(a, b) < 0.02 else "undecided"
        elif significant[h]:
            want[h] = "supported" if h != "H3a" or x["result"]["est"] > 1 else "contradicted"
        else:
            lo, hi = x["result"]["ci"]
            want[h] = "alike" if 0.67 < lo < 1 < hi < 1.5 else "undecided"
    assert {h: x["before_the_checks"] for h, x in J.items()} == want
    for x in J.values():
        turned = [n for n in x["notes"] if "no pooled size" not in n]
        assert x["verdict"] == ("undecided" if x["before_the_checks"] == "undecided" else "not established" if turned else x["before_the_checks"])


def test_the_larger_claim_by_hand():
    S = json.loads((judged.RESULTS / "study.json").read_text())["replay"]
    L = judged.larger(S)
    x = S["commits/agent/path"]
    p = x["policies"]["touched-struct"]
    missed, flagged = p["recall"]["den"] - p["recall"]["num"], p["false_alarm_rate"]["num"]
    assert math.isclose(L["uses_changed_per_1000"]["path, touched-struct"]["by_use"], 1000 * (missed + flagged) / x["uses"], abs_tol=0.01)
    assert L["uses_changed_per_1000"]["path, never"]["by_use"] == round(x["stale_per_1000_uses"]["est"], 2)
    tiny = json.loads(json.dumps(S))
    for k in judged.KINDS:
        y = tiny[f"commits/agent/{k}"]
        y["stale_uses"], y["stale_per_1000_uses_repository_weighted"]["est"] = 0, 0.0
        for q in y["policies"].values():
            q["false_alarm_rate"]["est"] = q["false_alarm_rate_repository_weighted"]["est"] = q["missed_per_1000_uses_repository_weighted"]["est"] = 0.0
    assert judged.larger(tiny)["wrong_by_the_plan"] and not L["wrong_by_the_plan"]


def test_a_changed_plan_is_not_judged(monkeypatch):
    monkeypatch.setattr(judged, "PLAN", "0" * 64)
    with pytest.raises(SystemExit):
        judged.plan()
