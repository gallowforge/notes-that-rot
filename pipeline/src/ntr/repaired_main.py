"""Look C of LOOKS-AFTER-REVIEW-3.md: every main number with the plan's program and with the repaired one, side by side. Needs data/stream/cohort-repaired/study_held_out.json (`ntr.repaired_size chain`).

    python -m ntr.repaired_main      writes results/after-review-3/repaired-main.json
"""

from __future__ import annotations

import json

from .after3 import ADDED
from .afterwards import WRONG, collect, hundred
from .paths import DATA_DIR
from .placebo import OUT
from .repaired_size import RUNS
from .study import KINDS, headline, seen_before

QUARTERS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4")


def main() -> None:
    both = {n: json.loads((DATA_DIR / "stream" / r / "study_held_out.json").read_text()) for n, r in (("plan", "cohort"), ("repaired", RUNS[0]))}
    H = {n: headline(s) for n, s in both.items()}
    year = {n: hundred(collect(r, seen_before())) for n, r in (("plan", ["cohort", "fresh"]), ("repaired", RUNS))}
    res = {"added": ADDED, "stale_uses_are_a_ceiling": "the records do not say when a statement of the second repair was put right, so it counts as stale at every later use", "results": {}, "still wrong after a year": {}, "corrected in the same commit": {}, "gone stale": {}}
    for name, d in H["plan"].items():
        if isinstance(d, dict):
            res["results"][name] = {k: {n: H[n][name][k] for n in H} for k in d if k in H["repaired"].get(name, {})}
    for k in KINDS:
        res["still wrong after a year"][k] = {n: {x: y[k]["365"][WRONG][x] for x in ("est", "ci")} for n, y in year.items()}
        res["corrected in the same commit"][k] = {q: {n: {"est": e["share_corrected_at_once"]["est"], "ci": e["share_corrected_at_once"]["ci"], "k": e["corrected_in_the_same_commit"], "n": e["breaking_changes"]} for n, s in both.items() for e in [s["breaking_changes"][f"agent/{k}"]["by_quarter"][q]]} for q in QUARTERS}
        res["gone stale"][k] = {n: s["decay"][f"agent/{k}"]["became_false"] for n, s in both.items()}
    (OUT / "repaired-main.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["still wrong after a year"]), json.dumps(res["gone stale"]), json.dumps(res["corrected in the same commit"]["path"]))


if __name__ == "__main__":
    main()
