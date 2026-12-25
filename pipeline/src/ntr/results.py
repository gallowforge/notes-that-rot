"""Steps 20 to 24 of FULL-RUN.md, one after the other or side by side, as one unit under the machine's limits.

    ./run.sh detach ntr-results results                      starts it, or takes it up again: a step that ended well is not repeated
    ./run.sh detach ntr-results results --p1-looked-at       after a stop at P1, once its cause has been looked for and written down

It starts only when the labels of the held-out packet are committed, the frozen records are unchanged, and the test on synthetic repositories
was made with this code. It stops before every other result if claims that cannot break went stale in more than 1% of the cases (N1), or if
the published table does not come out again (P1). It prints which step has ended, and of the controls only N1 and P1. What the steps
print goes to a log of their own (data/logs/results-STEP.log).
"""

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from .paths import DATA_DIR, ROOT

PACKET, LOGS, BASE = "packet-heldout-v1", DATA_DIR / "logs", DATA_DIR / "stream" / "cohort"
PROCESSES = 6
# memory of a step in GB, measured on 4,000 copies of repositories already seen (one analysis: 1.1), rounded up; the unit has 6 in all
MEMORY, GB = 5.7, {"calibrate": 1.2, "study": 1.3, "controls": 3.0, "influence": 1.3, "period": 1.0, "variants": 3.9, "settle": 0.4, "robust": 5.2, "named": 1.3, "verdict": 0.2, "tables": 0.2}
RUNS = ["cohort", "fresh"]
N1_LIMIT = 0.01
PY, SELF = sys.executable, ROOT / "pipeline"
NTR = lambda module, *a: [PY, "-u", "-m", f"ntr.{module}", *a]
# step -> (processes, steps that have to be done first, commands one after the other)
STEPS = {
    "calibrate": (1, [], [NTR("calibrate", "cohort")]),
    "study": (1, [], [NTR("study", *RUNS, "--held-out")]),
    "controls": (4, ["calibrate"], [NTR("controls", *RUNS, "--held-out")]),
    "influence": (1, ["study", "gate"], [NTR("influence", *RUNS, "--held-out")]),
    "period": (1, ["gate"], [NTR("period", *RUNS, "--held-out")]),
    "variants": (3, ["gate"], [NTR("study", *RUNS, "--held-out", "--variants"), NTR("sensitivity", "cohort", "--held-out")]),
    "settle": (1, ["gate"], [NTR("settled", "held-out-items"), [PY, "-u", "independent/settle.py", "../data/settle/changes-held-out.jsonl", "../data/settle/changes-held-out.out.jsonl", "1"], NTR("settled", "held-out-score")]),
    "robust": (4, ["study", "gate"], [NTR("robust", *RUNS, "--held-out")]),
    "named": (1, ["study", "gate"], [NTR("named", *RUNS, "--held-out")]),
    "verdict": (1, ["study", "influence", "variants", "robust"], [NTR("verdict", "cohort", "--held-out")]),
    "tables": (1, ["verdict", "settle", "period", "named"], [NTR("numbers", "--collect-held-out"), NTR("tables", "cohort", "--held-out", str(ROOT / "results" / "held-out" / "TABLES.md")), NTR("result_figures", "cohort", "--held-out", str(ROOT / "figures" / "results"))]),
}


def say(*x: object) -> None:
    print(f"{datetime.now():%F %T}", *x, flush=True)


def stop(why: str) -> None:
    say("STOP:", why)
    raise SystemExit(3)  # run.sh does not start a unit again that ended with 3


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def ready() -> str:
    """Everything that has to hold before the first result; returns what the results depend on, as one hash."""
    need = [f"validation/{PACKET}-results.json", "validation/heldout-resolved/answers_claims_resolved.csv", "validation/heldout-resolved/answers_events_resolved.csv", "validation/heldout-resolved/answers_still_resolved.csv"]
    if missing := [f for f in need if not git("ls-files", f)]:
        stop(f"not committed: {missing}")
    if dirty := git("status", "--porcelain", "--", "validation", "pipeline/src", "pipeline/independent"):
        stop(f"changes that are not committed: {dirty.splitlines()[:5]}")
    if subprocess.run(["sha256sum", "--quiet", "-c", "frozen/SHA256SUMS"], cwd=DATA_DIR, capture_output=True).returncode:
        stop("the frozen records have changed")
    if subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_planted.py"], cwd=SELF, capture_output=True).returncode:
        stop("the test on synthetic repositories does not belong to this code, or did not pass")
    return hashlib.sha256((git("rev-parse", "HEAD:validation") + git("rev-parse", "HEAD:pipeline/src") + git("rev-parse", "HEAD:pipeline/independent")).encode()).hexdigest()


def gate(controls: dict, looked_at: bool) -> str | None:
    """Why nothing further may be computed, or None."""
    n1, p1 = controls["N1 claims that cannot break"], controls["P1 the published table"]
    say(f"N1: {n1['went_stale']} of {n1['claims']} claims that cannot break went stale")
    say("P1:", json.dumps({k: v for k, v in p1.items() if k != "expected"}))
    if not n1["claims"] or n1["went_stale"] > N1_LIMIT * n1["claims"]:
        return "N1 is above 1%: no result is reported until the cause is repaired and the whole set has been processed again"
    if not p1.get("as_expected") and not looked_at:
        return "P1 is outside its limits: its cause is looked for before anything else, and the abstract names it"
    return None


def next_steps(done: set[str], busy: dict[str, int]) -> list[str]:
    """The steps that can start now, in the order of the table, as far as processes and memory go. The gate is no step of its own here."""
    free, room, out = PROCESSES - sum(busy.values()), MEMORY - sum(GB[n] for n in busy), []
    for n, (p, after, _) in STEPS.items():
        if n not in done and n not in busy and set(after) <= done and p <= free and GB[n] <= room:
            out.append(n)
            free, room = free - p, room - GB[n]
    return out


def main(argv: list[str]) -> None:
    state, mark = ready(), LOGS / "results-done.json"
    old = json.loads(mark.read_text()) if mark.exists() else {}
    done = set(old["done"]) - {"gate"} if old.get("state") == state else set()
    say("the labels are committed, the records are the frozen ones; done before:", sorted(done) or "nothing")
    running: dict[str, tuple] = {}
    while set(STEPS) - done - {"gate"} or running:
        if "controls" in done and "gate" not in done:
            if why := gate(json.loads((BASE / "controls_held_out.json").read_text()), "--p1-looked-at" in argv):
                for p, *_ in running.values():
                    p.terminate()
                stop(why)
            done.add("gate")
        for n in next_steps(done, {n: STEPS[n][0] for n in running}):
            procs, _, commands = STEPS[n]
            log = (LOGS / f"results-{n}.log").open("a")
            running[n] = (subprocess.Popen(commands[0], cwd=SELF, stdout=log, stderr=log, env=os.environ | {"NTR_WORKERS": str(procs)}), commands[1:], log, time.time())
            say("started:", n)
        time.sleep(1)
        for n, (p, rest, log, t) in list(running.items()):
            if p.poll() is None:
                continue
            if p.returncode:
                for q, *_ in running.values():
                    q.terminate()
                stop(f"{n} failed, see data/logs/results-{n}.log")
            if rest:
                running[n] = (subprocess.Popen(rest[0], cwd=SELF, stdout=log, stderr=log, env=os.environ | {"NTR_WORKERS": str(STEPS[n][0])}), rest[1:], log, t)
                continue
            del running[n]
            done.add(n)
            mark.write_text(json.dumps({"state": state, "done": sorted(done)}))
            say(f"ended: {n}, {(time.time() - t) / 60:.0f} minutes")
    say("RESULTS COMPLETE")


if __name__ == "__main__":
    main(sys.argv[1:])
