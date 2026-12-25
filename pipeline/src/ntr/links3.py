"""Fault 3 in numbers: is a folder above the target a symbolic link after the breaking commit? Read only, by GitHub's GraphQL; answers kept in data/after3/links.jsonl.

    python -m ntr.links3

For fault 2 the project's `.gitignore` at the commit is asked for too, where a statement in a folder with a generator's name left its note: the frozen record says "not checkable" and not why.

A name that is asked for as `commit:folder` and answers with a Blob is a link or a file of that name; the text of the blob tells the two apart (a link holds one short line that names a place).
"""

from __future__ import annotations

import json
import posixpath
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from .after3 import population
from .check import _is_generated
from .commits3 import DIR, ask
from .repaired import PATHS

KEEP = DIR / "links.jsonl"


def folders(r: dict) -> list[str]:
    """The folders above the target, from the root and from the folder of the note."""
    t, out = r["target"].strip("`").removeprefix("./").strip("/"), []
    for base in ("", posixpath.dirname(r["file"])):
        p = posixpath.normpath(posixpath.join(base, r["attrs"].get("cwd") or "", t))
        if p.startswith("..") or '"' in p or "\\" in p:
            continue
        parts = p.split("/")
        out += ["/".join(parts[:n]) for n in range(1, len(parts))]
    return list(dict.fromkeys(out))


def main() -> None:
    want = defaultdict(set)
    for p in population():
        for r in p["rows"]:
            if r["ctype"] in PATHS and r["what"] in ("stale", "corrected"):
                want[p["name"], r["false_sha"] if r["what"] == "stale" else r["event_sha"]].update(folders(r))
            if r["ctype"] in PATHS and r["what"] == "out" and r["removal_verdict"] == "nc" and r["born_reason"] == "exact" and _is_generated(r["target"].strip("/`")):
                want[p["name"], r["event_sha"]].add(".gitignore")
    todo = [(repo, sha, f) for (repo, sha), fs in sorted(want.items()) for f in sorted(fs)]
    print(len(want), "commits,", len(todo), "folders", flush=True)

    def one(part):
        q = " ".join(f'c{i}: repository(owner:"{r.split("/")[0]}", name:"{r.split("/")[1]}"){{object(expression:"{s}:{f}"){{__typename ... on Blob{{byteSize text}}}}}}' for i, (r, s, f) in enumerate(part))
        d = ask("query{" + q + "}")
        out = []
        for i, (r, s, f) in enumerate(part):
            o = ((d.get("data") or {}).get(f"c{i}") or {}).get("object")
            out.append({"repo": r, "sha": s, "folder": f, "asked": bool(d), "type": o and o["__typename"], "text": o["text"] if o and o["__typename"] == "Blob" and (o["byteSize"] < 200 or f == ".gitignore") and o.get("text") else None})
        return out

    parts = [todo[k : k + 60] for k in range(0, len(todo), 60)]
    with ThreadPoolExecutor(3) as pool, open(KEEP, "w") as f:
        for n, got in enumerate(pool.map(one, parts)):
            f.write("".join(json.dumps(g) + "\n" for g in got))
            if n % 25 == 0:
                print(n, "of", len(parts), flush=True)


if __name__ == "__main__":
    main()
