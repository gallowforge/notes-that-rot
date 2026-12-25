import json

from ntr import counts
from ntr.paths import ROOT

STUDY = json.loads((ROOT / "results/held-out/study.json").read_text())
GOT = json.loads((ROOT / "results/afterwards/counts.json").read_text())["choices"]


def test_without_a_choice_the_counts_are_those_of_the_published_results():
    assert GOT["main"] == counts.counts(STUDY)


def test_the_choices_move_the_counts_the_way_they_must():
    n = {c: x["agent/path"]["true_when_written"] for c, x in GOT.items()}
    assert n["S2a"] + n["S2b"] == n["main"]  # the two samples make the whole
    assert n["S1"] < n["main"] < n["S2c"]  # a cap takes away, the pilot data add
    assert n["S3a"] <= n["main"] <= n["S3b"] <= n["S3c"]  # the looser the word "copy", the fewer notes are left
    assert n["S6"] < n["main"] and n["S7"] < n["main"] and n["S10"] < n["main"] and n["S14"] < n["main"]
    assert set(GOT) == {c or "main" for c in counts.CHOICES}
