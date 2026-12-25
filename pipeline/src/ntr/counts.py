"""How many projects and statements stand behind each choice of section 8.6: the counts beside the rows of the figure of choices.

    python -m ntr.counts RUN [RUN ...] --held-out      writes results/afterwards/counts.json

Added on 25 December 2026, after the results were known. The file of the choices holds estimates and intervals and no counts. Nothing is estimated here: the study's own analysis
is run under each choice with few draws, and only its counts are kept. Without a choice they must be those of the published result file, or the program stops.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

from . import study
from .afterwards import ADDED
from .paths import ROOT

CHOICES = (None, "S1", "S2a", "S2b", "S2c", "S3a", "S3b", "S3c", "S5a", "S5b", "S6", "S7", "S8", "S9", "S10", "S14", "S15", "S16")
GROUPS = ("agent/path", "agent/command", "agent/version", "doc/path", "doc/command", "doc/version")


def counts(out: dict) -> dict:
    return {g: {"projects": d["repositories"], "true_when_written": d["claims"], "gone_stale": d["became_false"]} for g in GROUPS if (d := out["decay"].get(g))}


def one(job: tuple) -> dict:
    runs, skip, choice = job
    if choice == "S2c":  # the projects seen before lie in runs of their own
        runs, skip = [*runs, *(r for r in study.REFERENCE if r not in runs)], None
    study.B_CURVE, study.B = 10, 100  # no interval is kept
    got = counts(study.run(runs, with_cox=False, skip=skip, variant=choice))
    print(choice or "main", "done", flush=True)
    return got


def main(argv: list[str]) -> None:
    runs = [a for a in argv if not a.startswith("--")]
    skip = study.seen_before() if "--held-out" in argv else None
    with ProcessPoolExecutor(3) as pool:
        got = dict(zip([c or "main" for c in CHOICES], pool.map(one, [(runs, skip, c) for c in CHOICES])))
    assert got["main"] == counts(json.loads((ROOT / "results/held-out/study.json").read_text())), "the counts are not those of the published results"
    (ROOT / "results/afterwards/counts.json").write_text(json.dumps({"added": ADDED, "choices": got}, indent=1) + "\n")
    print("written; without a choice the counts are those of the published results")


if __name__ == "__main__":
    main(sys.argv[1:])
