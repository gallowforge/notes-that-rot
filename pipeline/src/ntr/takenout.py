"""Were statements taken out of a note because they were about to become wrong? Added on 25 December 2026, after the results were known; not in the plan.

    python -m ntr.takenout cohort fresh       draws 300 path claims, asks GitHub (read only, every answer cached), writes results/afterwards/taken-out.json

`ntr.afterwards` counts a claim as "taken out before it was wrong" when it left its note while its target was there. If the commit that removes the target comes
a little later, the claim was taken out in time, and the picture would call that something else than a correction. So: 300 such claims, at most one from a repository,
drawn at random from those that could be watched for 30 days after; is the target gone 7 and 30 days later? The same is known for claims that stayed: how many breaking
changes there are in 30 days (study.json), which is what chance alone would give.
"""

from __future__ import annotations

import gzip
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from posixpath import dirname, normpath

from . import gh
from .afterwards import ADDED, collect
from .paths import ROOT
from .study import seen_before
from .stats import wilson

N, SEED, LAST = 300, 20261225, datetime(2026, 12, 23, tzinfo=timezone.utc)


def there(repo: str, path: str, sha: str) -> bool | None:
    """Is there a file or folder of this name at this commit? None: GitHub gave neither yes nor no."""
    r = gh.api(f"repos/{repo}/contents/{path}", {"ref": sha})
    return True if r.get("status") == 200 else False if r.get("status") == 404 else None


def look(c: dict) -> dict:
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    p = c["target"].strip("`").removeprefix("./").strip("/")
    for path in dict.fromkeys([p, normpath(f"{dirname(c['file'])}/{p}").strip("/")]):
        if path and there(c["repo"], path, c["sha"]):
            break
    else:
        return c | {"found": False}
    t0, out = datetime.fromtimestamp(c["when"], timezone.utc), {"found": True, "path": path}
    r = gh.api(f"repos/{c['repo']}/commits", {"path": path, "sha": c["branch"], "since": iso(t0), "until": iso(t0 + timedelta(days=30)), "per_page": 100})
    if r.get("status") != 200:
        return c | {"found": False}
    later = [(datetime.fromisoformat(x["commit"]["committer"]["date"].replace("Z", "+00:00")), x["sha"]) for x in r["body"] if x["sha"] != c["sha"]]
    for days in (7, 30):
        seen = [x for x in later if x[0] <= t0 + timedelta(days=days)]
        out[f"gone_after_{days}_days"] = there(c["repo"], path, max(seen)[1]) is False if seen else False
    return c | out


def main(argv: list[str]) -> None:
    rows = [r for r in collect(argv, seen_before()) if r["kind"] == "path" and r["to"] == 3 and r["exact"] and datetime.fromtimestamp(r["when"], timezone.utc) + timedelta(days=30) <= LAST]
    rng, by = random.Random(SEED), {}
    for r in rows:
        by.setdefault(r["repo"], []).append(r)
    drawn = [rng.choice(sorted(by[n], key=lambda r: (r["file"], r["target"], r["when"]))) for n in rng.sample(sorted(by), min(N, len(by)))]
    with ThreadPoolExecutor(4) as pool:
        res = list(pool.map(look, [{k: r[k] for k in ("repo", "branch", "file", "target", "sha", "when")} for r in drawn]))
    ok = [r for r in res if r["found"]]
    out = {"added": ADDED, "population": len(rows), "repositories": len(by), "drawn": len(drawn), "target_found_at_the_commit": len(ok)}
    for d in (7, 30):
        k = sum(r[f"gone_after_{d}_days"] for r in ok)
        out[f"gone_after_{d}_days"] = {"k": k, "n": len(ok), "est": round(k / len(ok), 4), "ci": [round(x, 4) for x in wilson(k, len(ok))[1:]]}
    out["cases"] = res
    f = ROOT / "results" / "afterwards" / "taken-out.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print({k: v for k, v in out.items() if k != "cases"})


if __name__ == "__main__":
    main(sys.argv[1:])
