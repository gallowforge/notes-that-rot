import copy
import json

from ntr import graces
from ntr.paths import ROOT

VERDICTS = json.loads((ROOT / "results/held-out/verdicts.json").read_text())
GOT = json.loads((ROOT / "results/afterwards/graces.json").read_text())["samples"]


def test_the_slopes_without_grace_are_those_of_the_verdicts():
    assert graces.compare(GOT, VERDICTS) == []


def test_another_slope_or_the_samples_exchanged_are_noticed():
    bad = copy.deepcopy(GOT)
    bad["fresh"]["path"]["not corrected in the breaking commit"][graces.WAYS[1]]["points_per_quarter"] += 0.01
    assert len(graces.compare(bad, VERDICTS)) == 1 and "fresh, path" in graces.compare(bad, VERDICTS)[0]
    assert len(graces.compare({"cohort": GOT["fresh"], "fresh": GOT["cohort"]}, VERDICTS)) == 8


def test_every_time_of_grace_is_there_for_every_kind():
    want = ["not corrected in the breaking commit"] + [f"not corrected within {d} day{'s' * (d > 1)}" for d in (1, 7, 30, 60)]
    assert all(list(GOT[s][k]) == want and all(set(v) == {*graces.WAYS, *graces.COUNTS} for v in GOT[s][k].values()) for s in ("cohort", "fresh") for k in ("path", "command", "version"))
