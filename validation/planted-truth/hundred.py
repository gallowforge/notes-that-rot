"""`ntr.afterwards` ("what had become of a hundred claims") on planted git histories whose claims' fates are known.

    pipeline/.venv/bin/python validation/planted-truth/hundred.py [REPOSITORIES]        writes hundred.json beside this file

The histories are written as git repositories and go through the whole pipeline: clone, history walk, records, `afterwards.collect`, `afterwards.hundred`. The known answer is the table of
fates the generator kept. From it the five shares are computed here a second time, claim by claim and event by event, with no code of the study and no grid of days. The largest difference allowed,
0.5 points, was written down before the first run.
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "pipeline" / "src"))
from ntr import afterwards as A  # noqa: E402
from ntr.planted import CLOSE, DAY, Plan, make  # noqa: E402
from ntr.planted_report import remove  # noqa: E402

LIMIT = 0.005
PLANS = {"many changes, half left": Plan(breaking={"path": 3.0, "command": 3.0, "version": 12.0}, removal=4.0, cut_clones=0.0),
         "few repairs": Plan(breaking={"path": 4.0, "command": 4.0, "version": 12.0}, left=0.8, repair={"path": 5.0, "command": 5.0, "version": 5.0}, cut_clones=0.0)}


def fates(claims: list[dict], day: float) -> list[float]:
    """Product-limit estimate of the five states at one age, from the fates themselves: walk over the events in order of the claim's age, with the claims then in sight."""
    moves = []  # (age, order: arrivals and moves before losses, claim's move)
    for c in claims:
        age = lambda t: (int(t) - int(c["born"])) / DAY
        last = (CLOSE_AT[c["repo"]] - int(c["born"])) / DAY
        if c["event"] == "became_false":
            moves.append((age(c["event_t"]), 0, "true", "wrong"))
            moves.append((age(c["repair_t"]), 1, "wrong", "mended") if c["repair_t"] is not None else (last, 2, "wrong", "lost"))
        elif c["event"] == "still_true":
            moves.append((last, 2, "true", "lost"))
        else:
            moves.append((age(c["event_t"]), 0, "true", "fixed" if c["event"] == "corrected" else "out"))
    seen, share = Counter(true=len(claims)), {"true": 1.0, "out": 0.0, "fixed": 0.0, "mended": 0.0, "wrong": 0.0}
    for age, _, a, b in sorted(moves):
        if age > day:
            break
        if b != "lost":
            step = share[a] / seen[a]
            share[a] -= step
            share[b] += step
        seen[a] -= 1
        seen[b] += 1
    return [share[x] for x in ("true", "out", "fixed", "mended", "wrong")]


CLOSE_AT: dict = {}


def main(repos: int) -> None:
    out, worst = {}, 0.0
    A.DRAWS = 20
    for i, (name, plan) in enumerate(PLANS.items()):
        run = f"planted-hundred-{i}"
        try:
            T = make(plan, run, 11 + i, repos, workers=5)
            rows = A.collect([run], set())
            got = A.hundred(rows)
            claims = [c | {"repo": t["repo"]} for t in T["repositories"] for c in t["claims"] if c["group"] == "agent"]
            import gzip
            for t in T["repositories"]:  # the last commit of the planted history: up to there a claim is in sight
                d = json.load(gzip.open(A.DATA_DIR / "stream" / run / "repos" / (t["repo"].replace("/", "__") + ".json.gz")))
                CLOSE_AT[t["repo"]] = d["history"]["chain"]["times"][-1]
            res = {}
            for k in ("path", "command", "version"):
                mine = [c for c in claims if c["kind"] == k]
                for day in A.DAYS:
                    want, have = fates(mine, day), [got[k][str(day)][s]["est"] for s in A.STATES]
                    diff = max(abs(a - b) for a, b in zip(want, have))
                    worst = max(worst, diff)
                    res[f"{k}, day {day}"] = {"planted": [round(100 * x, 2) for x in want], "found": [round(100 * x, 2) for x in have], "largest_difference_points": round(100 * diff, 2)}
                res[f"{k}, claims"] = {"planted": len(mine), "found": got[k]["claims"], "fates": dict(Counter(c["event"] for c in mine))}
            out[name] = res
        finally:
            remove(run)
    report = {"repositories": repos, "states": A.STATES, "limit_points": 100 * LIMIT, "largest_difference_points": round(100 * worst, 3), "passed": worst <= LIMIT, "sets": out}
    (HERE / "hundred.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=0)[:3500])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
