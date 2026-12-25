"""The main analysis once more without the claims that were written before their note had the name of an instruction file.

The plan follows a note back through renames (PROTOCOL.md, section 5.5). A few notes began as another kind of document, `docs/plan.md` for example, which
no agent reads by itself; their claims count from the day they were written there. This choice was added on 25 December 2026, after the plan
was public and before any result on the held-out repositories. It stands beside the main analysis and changes nothing in it.

README and CONTRIBUTING are observed from the commit that added the repository's first instruction file (section 4.1). Where that file began under another name
the records start them at the earlier commit; here their claims from before the right commit are left out as well.

    python -m ntr.named RUN [RUN ...] [--held-out]     writes named.json (or named_held_out.json) beside study.json of the first run

Which claims these are comes from `review-2-prep/earlier_names.py`: validation/earlier-names/notes.json, run -> repository -> "notes": note -> index of the first commit
under the name of an instruction file (null: it never had one before its end); "window": index of the commit from which README and CONTRIBUTING count, if it is another than in the records.
"""

import gzip
import json
import shutil
import sys

from . import study
from .influence import side
from .paths import DATA_DIR, ROOT
from .sensitivity import PANELS

LIST = ROOT / "validation" / "earlier-names" / "notes.json"


def early(r: dict, late: dict) -> bool:
    """Was this claim written before its note had such a name, or, in README and CONTRIBUTING, before the repository had an instruction file?"""
    if r["group"] != "agent":
        return r["born_idx"] < (late.get("window") or 0)
    return r["fid"] in late["notes"] and (late["notes"][r["fid"]] is None or r["born_idx"] < late["notes"][r["fid"]])


def without(d: dict, late: dict) -> tuple[dict, int]:
    """One repository's record without the early claims, and how many they are."""
    h = d.get("history") or {}
    rows = [r for r in h.get("rows") or [] if not early(r, late)]
    return d | {"history": h | {"rows": rows}}, len(h.get("rows") or []) - len(rows)


def make(run: str, first: dict) -> int:
    """data/stream/RUN-named: the records of the run, linked where nothing changes."""
    src, dest, left_out = DATA_DIR / "stream" / run / "repos", DATA_DIR / "stream" / f"{run}-named" / "repos", 0
    if dest.exists():
        shutil.rmtree(dest)  # made by this function only
    dest.mkdir(parents=True)
    by_file = {n.replace("/", "__") + ".json.gz": x for n, x in first.items()}
    for f in src.glob("*.json.gz"):
        if f.name not in by_file:
            (dest / f.name).symlink_to(f)
            continue
        d, n = without(json.load(gzip.open(f)), by_file[f.name])
        left_out += n
        with gzip.open(dest / f.name, "wt", compresslevel=1) as g:
            json.dump(d, g)
    return left_out


def compare(main: dict, other: dict) -> list[dict]:
    """Every headline result of section 8.6 in both analyses; it differs by the rule of `ntr.sensitivity`."""
    out = []
    for _, n, null, _, _, kinds in PANELS:
        for k, m in (main.get(n) or {}).items():
            x = (other.get(n) or {}).get(k)
            if (kinds == "all" or k == kinds) and m.get("ci") and x and x.get("ci"):
                differs = side(x["ci"], null) != side(m["ci"], null) if null is not None else not m["ci"][0] <= x["est"] <= m["ci"][1]
                out.append({"result": n, "kind": k, "main": {"est": m["est"], "ci": m["ci"]}, "without_the_early_claims": {"est": x["est"], "ci": x["ci"]}, "differs": bool(differs)})
    return out


def main(argv: list[str]) -> None:
    runs, held = [a for a in argv if not a.startswith("--")], "_held_out" if "--held-out" in argv else ""
    base, first = DATA_DIR / "stream" / runs[0], json.loads(LIST.read_text())
    n = {r: make(r, first.get(r, {})) for r in runs}
    S = study.run([f"{r}-named" for r in runs], with_cox="main models", skip=study.seen_before() if held else None)
    res = {"claims_left_out": n, "results": compare(study.headline(json.loads((base / f"study{held}.json").read_text())), study.headline(S))}
    (base / f"named{held}.json").write_text(json.dumps(res, indent=1))
    print(sum(n.values()), "claims left out;", len(res["results"]), "results,", sum(r["differs"] for r in res["results"]), "differ")


if __name__ == "__main__":
    main(sys.argv[1:])
