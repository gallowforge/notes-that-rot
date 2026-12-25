"""The blind packet on "corrected in the breaking commit" (LOOKS-AFTER-REVIEW-3.md, section 3).

    python -m ntr.corrections_packet fetch      draws the order of the lot and asks GitHub for the texts (read only, cached), until every cell is full
    python -m ntr.corrections_packet build DIR  writes the packet into DIR and the key into data/after3/

150 path statements that the program calls corrected, 30 per quarter; 30 controls that left their note while still true, 6 per quarter; at most one item per project. No date, commit id, project name, quarter or verdict is shown.
Everything a reader needs is in the packet: the note before and after, its diff, the files that the commit added, deleted and renamed, and the list of files after it.
"""

from __future__ import annotations

import base64
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import gh
from .after3 import NAMES, population, quarter
from .extract import extract
from .ifiles import classify
from .paths import ROOT

SEED, PER, CONTROLS = 20261226, 30, 6
OUT = ROOT / "data" / "after3"
ITEMS, KEY = OUT / "packet-items.json", OUT / "packet-key.jsonl"


def body(endpoint: str, **params):
    r = gh.api(endpoint, params or None)
    return r["body"] if r.get("status") == 200 else None


def tree(repo: str, sha: str) -> dict[str, str] | None:
    """Every file, link and submodule at a commit: path -> object. None when GitHub cannot give the whole list."""
    b = body(f"repos/{repo}/git/trees/{sha}", recursive=1)
    return {x["path"]: x["sha"] for x in b["tree"] if x["type"] != "tree"} if b and not b.get("truncated") else None


def text(repo: str, oid: str) -> str | None:
    b = body(f"repos/{repo}/git/blobs/{oid}")
    return base64.b64decode(b["content"]).decode("utf-8", errors="replace") if b and b.get("content") is not None else None


def fetch(c: dict) -> dict | None:
    """The commit against its first parent. None: something cannot be fetched, or the statement is not found in the note before the commit."""
    com = body(f"repos/{c['repo']}/commits/{c['sha']}")
    if not com or not com.get("parents"):
        return None
    old, new = tree(c["repo"], com["parents"][0]["sha"]), tree(c["repo"], c["sha"])
    if old is None or new is None:
        return None
    key = (c["ctype"], c["target"], c["cwd"], c["filter"], c["file_arg"])
    found = None
    for p in dict.fromkeys([c["file"], *sorted(p for p in old if classify(p))]):  # the note may have had another name at that time
        if p not in old or new.get(p) == old[p]:
            continue
        before = text(c["repo"], old[p])
        at = next((x for x in extract(before, p) if x.key == key), None) if before else None
        if at:
            found = (p, before, at.line)
            break
    if not found:
        return None
    p, before, line = found
    renamed = {f["previous_filename"]: f["filename"] for f in com.get("files") or [] if f.get("status") == "renamed"}
    gone, came = {x: o for x, o in old.items() if x not in new}, {x: o for x, o in new.items() if x not in old}
    by_oid = {}
    for x, o in came.items():
        by_oid.setdefault(o, []).append(x)
    for x, o in gone.items():
        if x not in renamed and len(by_oid.get(o, [])) == 1:
            renamed[x] = by_oid[o][0]
    q = p if p in new else renamed.get(p)
    after = text(c["repo"], new[q]) if q else ""
    if after is None:
        return None
    changes = sorted([f"R {a} -> {b}" for a, b in renamed.items() if a in gone] + [f"D {x}" for x in gone if x not in renamed] + [f"A {x}" for x in came if x not in set(renamed.values())])
    return c | {"note": p, "note_after": q, "before": before, "after": after, "at": line, "message": com["commit"]["message"][:1500], "changes": changes, "edited": sum(1 for x in new if x in old and new[x] != old[x]), "files": sorted(new)}


def slim(name: str, r: dict) -> dict:
    a = r["attrs"]
    return {"repo": name, "file": r["file"], "sha": r["event_sha"], "ctype": r["ctype"], "target": r["target"], "cwd": a.get("cwd") or "", "filter": a.get("filter") or "", "file_arg": a.get("file_arg") or "",
            "subtype": r["subtype"], "quarter": quarter(r["when"]), "what": r["what"]}


def draw_and_fetch() -> None:
    rng = random.Random(SEED)
    pools = {(w, q): [] for w in ("corrected", "out") for q in NAMES}
    for p in population():
        for r in p["rows"]:
            if r["kind"] == "path" and (r["what"], q := quarter(r["when"])) in pools:
                pools[r["what"], q].append(slim(p["name"], r) | {"source": p["source"]})
    for k in pools:
        pools[k].sort(key=lambda c: (c["repo"], c["file"], c["target"], c["cwd"], c["sha"]))
        rng.shuffle(pools[k])
    print({f"{w}/{q}": (len(v), len({c["repo"] for c in v})) for (w, q), v in pools.items()})
    items, used, replaced = [], set(), []
    todo = [(w, q) for w in ("corrected", "out") for q in NAMES]  # the corrections first, so that a control never takes a project from them
    with ThreadPoolExecutor(2) as pool:
        for w, q in todo:
            want, got = (PER if w == "corrected" else CONTROLS), 0
            line = iter(pools[w, q])
            while got < want:
                batch = []
                for c in line:
                    if c["repo"] not in used:
                        used.add(c["repo"])
                        batch.append(c)
                        if len(batch) == want - got:
                            break
                if not batch:
                    raise SystemExit(f"{w}/{q}: only {got} items")
                for c, f in zip(batch, pool.map(fetch, batch)):
                    if f is None:
                        replaced.append({k: c[k] for k in ("repo", "sha", "quarter", "what")})
                    else:
                        items.append(f)
                        got += 1
            print(w, q, got, "replaced so far", len(replaced), flush=True)
    rng.shuffle(items)
    ITEMS.write_text(json.dumps({"seed": SEED, "pools": {f"{w}/{q}": {"statements": len(v), "projects": len({c["repo"] for c in v})} for (w, q), v in pools.items()}, "replaced": replaced, "items": items}))


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        draw_and_fetch()
    else:
        from .corrections_text import build

        build(Path(sys.argv[2]))
