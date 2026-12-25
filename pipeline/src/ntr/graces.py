"""The slopes of the share corrected in time, for each of the two samples alone, with the four times of grace of section 7.2.

    python -m ntr.graces RUN [RUN ...] --held-out      writes results/afterwards/graces.json

Added on 25 December 2026, after the results were known. The plan gives no common size where the two samples differ (section 8.8), and they do for these slopes. The planned tables have the four times of grace for both samples together only.
Nothing new is estimated: the study's own analysis runs on one sample at a time, as in its variants S2a and S2b. The slopes without grace must be those that the verdicts already hold for each sample, or the program stops.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

from . import study
from .afterwards import ADDED
from .paths import ROOT

SAMPLES = {"cohort": "S2a", "fresh": "S2b"}
WAYS = ("adjusted_for_claim_age", "adjusted_for_claim_age, inside repositories")
COUNTS = ("breaking_changes", "repositories")      # those that each slope is fitted on: fewer were followed for so many days


def one(job: tuple) -> dict:
    runs, skip, variant = job
    study.B_CURVE, study.B = 10, 100                                                # curves are not looked at here; the slopes draw nothing
    out = study.run(runs, with_cox=False, skip=skip, variant=variant)["breaking_changes"]
    return {k: {grace: {**{w: v.get(w) for w in WAYS}, **{n: v[n] for n in COUNTS}} for grace, v in out[f"agent/{k}"]["trend_of_share_left_stale"].items()} for k in ("path", "command", "version")}


def compare(got: dict, verdicts: dict) -> list[str]:
    """The slopes without grace against those of the verdicts, sample by sample."""
    bad = []
    for k in ("path", "command"):
        f = next(v for n, v in verdicts["findings"].items() if n.startswith(f"the share of breaking changes to {k} claims"))
        for part, w in zip(f["samples"], WAYS):
            for s in SAMPLES:
                a, b = got[s][k]["not corrected in the breaking commit"][w], part[s]
                if abs(a["points_per_quarter"] - b["est"]) > 0.006 or max(abs(x - y) for x, y in zip(a["ci"], b["ci"])) > 0.006:
                    bad.append(f"{s}, {k}, {w}: {a} against {b}")
    return bad


def main(argv: list[str]) -> None:
    runs = [a for a in argv if not a.startswith("--")]
    skip = study.seen_before() if "--held-out" in argv else None
    with ProcessPoolExecutor(2) as pool:
        got = dict(zip(SAMPLES, pool.map(one, [(runs, skip, v) for v in SAMPLES.values()])))
    bad = compare(got, json.loads((ROOT / "results/held-out/verdicts.json").read_text()))
    assert not bad, bad
    (ROOT / "results/afterwards/graces.json").write_text(json.dumps({"added": ADDED, "samples": got}, indent=1) + "\n")
    print("written; the slopes without grace are those of the verdicts")


if __name__ == "__main__":
    main(sys.argv[1:])
