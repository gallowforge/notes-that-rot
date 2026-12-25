"""Look C of LOOKS-AFTER-REVIEW-3.md: how much each repair moves the numbers.

    python -m ntr.repaired_size table      each repair alone and all together: rate, share corrected by quarter, slope. Writes results/after-review-3/repairs.json
    python -m ntr.repaired_size chain      the study's own programs on the repaired records, up to the verdicts (long; NTR_WORKERS processes)
    python -m ntr.repaired_size compare    the verdicts and main numbers of both, side by side
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from . import study
from .after3 import ADDED, NAMES, outcome, population, quarter
from .paths import DATA_DIR, ROOT
from .placebo import OUT, by_quarter, slopes
from .repaired_rows import answers, repair

RUNS, FILE = ["cohort-repaired", "fresh-repaired"], OUT / "repairs.json"
BASE = DATA_DIR / "stream" / RUNS[0]


def look(pop: list[dict], which: set[int], said: dict) -> dict:
    n, out = Counter(), {}
    rows = [dict(r, source=p["source"]) for p in pop for r in (repair(p["name"], p["rows"], said, which, n) if which else p["rows"])]
    for r in rows:
        if r["born_verdict"] == "true":
            r["what"] = outcome(r)
    for k in study.KINDS:
        t = [r for r in rows if r["kind"] == k and r["born_verdict"] == "true"]
        months = sum((r["event_days"] if r["event_days"] is not None else r["observed_days"] or 0.0) for r in t) / study.MONTH
        b = [{"repo": r["repo"], "q": quarter(r["when"]), "when": r["when"], "age": (r["when"] - r["born_time"]) / 86400, "corrected": float(r["what"] == "corrected")} for r in t if r["what"] in ("stale", "corrected")]
        c = Counter(r["what"] for r in t)
        out[k] = {"stale": c["stale"], "corrected": c["corrected"], "ended": c["ended"], "stale_per_100_months": round(100 * c["stale"] / months, 4), "corrected_by_quarter": {q: v["corrected"] for q, v in by_quarter([x for x in b if x["q"]], "corrected").items()},
                  "slope_of_the_share_corrected": slopes([x["corrected"] for x in b], [x["when"] for x in b], [x["age"] for x in b], [x["repo"] for x in b])}
    return {"changed": dict(n)} | out


def successors(pop: list[dict]) -> dict:
    from .repaired import pair

    c = Counter((r["kind"], quarter(r["when"]), str(r["successor"])) for p in pop for r in pair(p["rows"]) if "successor" in r)
    return {k: {q: {s: c[k, q, s] for s in ("true", "nc", "false", "None")} for q in NAMES} for k in study.KINDS}


def job(v: str | None) -> tuple:
    vec: dict = {}
    return v, study.headline(study.run(RUNS, with_cox="main models", skip=study.seen_before(), variant=v, vectors=vec))


def chain() -> None:
    """Nothing is rewritten here: the programs that made the published results, on other records. Of the variants only those that the verdicts need: each sample alone, and E1."""
    from . import controls, influence, robust, verdict

    work = int(os.environ.get("NTR_WORKERS", 2))
    if not (BASE / "study_held_out.json").exists():
        study.main([*RUNS, "--held-out"])
    if not (BASE / "controls_held_out.json").exists():
        controls.main([*RUNS, "--held-out"])
    if not (BASE / "influence_held_out.json").exists():
        influence.main([*RUNS, "--held-out"])
    if not (BASE / "study_variants_held_out.json").exists():
        with ProcessPoolExecutor(work) as ex:
            got = dict(ex.map(job, [None, "S2a", "S2b"]))
        (BASE / "study_variants_held_out.json").write_text(json.dumps({"main" if v is None else f"{v}: {study.VARIANTS[v]}": h for v, h in got.items()}, indent=1))
    robust.REPETITIONS, robust.WORKERS = {"E1": robust.REPETITIONS["E1"]}, work
    if not (BASE / "robust_held_out.json").exists():
        robust.main([*RUNS, "--held-out"])
    load = lambda n: json.loads((BASE / f"{n}_held_out.json").read_text())
    C, I, R = load("controls"), {x["what"]: x for x in load("influence")}, {(r["result"], r["kind"]): r for r in load("robust")["results"]}
    T = {"tests": verdict.tests(C["calibrated"], I, R, load("study_variants"), True), "findings": verdict.findings(I, R, load("study_variants"), C)}
    (BASE / "verdicts_held_out.json").write_text(json.dumps(T, indent=1))
    print("CHAIN COMPLETE", flush=True)


def compare() -> None:
    old, new = json.loads((ROOT / "results/held-out/verdicts.json").read_text()), json.loads((BASE / "verdicts_held_out.json").read_text())
    res = json.loads(FILE.read_text())
    res["verdicts"] = {n: {"plan's program": old[part][n]["verdict"], "repaired": new[part][n]["verdict"], "results": {"plan's program": old[part][n].get("result"), "repaired": new[part][n].get("result")}} for part in ("tests", "findings") for n in old[part]}
    res["a_verdict_changes"] = [n for n, v in res["verdicts"].items() if v["plan's program"] != v["repaired"]]
    res["notes_on_the_verdicts"] = {n: {"plan's program": old[p][n].get("notes"), "repaired": new[p][n].get("notes")} for p in ("tests", "findings") for n in old[p] if old[p][n].get("notes") != new[p][n].get("notes")}
    robust = {w: json.loads(f.read_text())["results"] for w, f in (("plan's program", ROOT / "results/held-out/robust.json"), ("repaired", BASE / "robust_held_out.json"))}
    res["changed_by_the_measured_label_error"] = {w: [{"result": r["result"], "kind": r["kind"], "est": r["est"], "ci": r["ci"], "with_the_error": r["under"]["E1"]["ci"], "changes": r["under"]["E1"]["changes"]} for r in rs if set(r["under"]["E1"]["changes"]) & {"direction", "significance"}] for w, rs in robust.items()}
    FILE.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=0), res["a_verdict_changes"])


if __name__ == "__main__":
    if sys.argv[1] == "table":
        pop, said = population(), answers()
        res = {"added": ADDED, "successors_of_corrected_statements": successors(pop)} | {name: look(pop, w, said) for name, w in (("plan's program", set()), ("1", {1}), ("2", {2}), ("3", {3}), ("all three", {1, 2, 3}))}
        FILE.write_text(json.dumps(res, indent=1) + "\n")
        print(json.dumps({k: v for k, v in res.items() if k != "successors_of_corrected_statements"}))
    else:
        {"chain": chain, "compare": compare}[sys.argv[1]]()
