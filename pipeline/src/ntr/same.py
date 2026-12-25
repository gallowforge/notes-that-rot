"""Does a computation from the released records give the published numbers?

    python -m ntr.same        after `ntr.study cohort fresh --held-out` and `ntr.afterwards cohort fresh --held-out`

Compares each number of the main analysis with `results/held-out/study.json`, and what `ntr.afterwards` wrote with the committed files.
"""

import json
import sys

from .paths import DATA_DIR, ROOT
from .record import git



def leaves(x, at=()):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, (*at, k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, (*at, i))
    else:
        yield at, x


def main() -> int:
    bad = 0
    pairs = [("main analysis", DATA_DIR / "stream/cohort/study_held_out.json", (ROOT / "results/held-out/study.json").read_text())]
    pairs += [(f"afterwards: {n}", ROOT / f"results/afterwards/{n}.json", git("show", f"HEAD:results/afterwards/{n}.json")) for n in ("hundred", "rise")]
    for name, mine, published in pairs:
        a, b = (dict(leaves(json.loads(t))) for t in (mine.read_text(), published))
        off = [k for k in sorted(a.keys() | b.keys(), key=str) if a.get(k, "missing") != b.get(k, "missing")]
        print(f"{name}: {len(b)} values, {len(off)} differ")
        for k in off[:10]:
            print("  ", " / ".join(map(str, k)), "here", a.get(k, "missing"), "published", b.get(k, "missing"))
        bad += len(off)
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
