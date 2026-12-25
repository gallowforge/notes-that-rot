"""The program with three faults repaired that review 3 found (LOOKS-AFTER-REVIEW-3.md, section 4). The plan's program, history rules 3, stays as it is and gives the main numbers; this one stands beside it.

1. `pair`: a statement that leaves a note in the commit that breaks it, while the same commit writes into the same note a statement about the same thing that is false there, was not corrected: it goes stale.
2. `check`: a path that was once found at its exact place may become false even if a folder in it has a generator's name. What the project's ignore file covers stays not checkable.
3. `check`: a path that opens through a symbolic link inside the repository is there.

`pair` works on rows, so it is the same for a new walk and for the frozen records.
"""

from __future__ import annotations

import posixpath

from . import history
from . import check as plain

VERSION = "3, repaired after review 3"
PATHS = ("path", "cmd_script", "cmd_go")


def same_thing(a: dict, b: dict) -> bool:
    """Do two statements of one type name the same thing? The same target (with another folder, filter or file argument); a path with the same last name; a version of the same tool."""
    if a["ctype"] != b["ctype"]:
        return False
    if a["target"] == b["target"]:
        return True
    if a["ctype"] in PATHS:
        last = lambda r: r["target"].strip("`/").split("/")[-1].lower()
        return last(a) == last(b) != ""
    return a["ctype"] == "version" and a["target"].split("@")[0].lower() == b["target"].split("@")[0].lower()


def note_of(r: dict, i: int) -> str:
    f = r["fid"]
    for at, to in r["moves"]:
        if at < i:
            f = to
    return f


def pair(rows: list[dict]) -> list[dict]:
    """The rows with fault 1 repaired. Every correction gets `successor`: what the check says about the statement that took its place (true, false, nc), or None. The same target goes before the same last name."""
    born: dict = {}
    for r in rows:
        born.setdefault((r["fid"], r["born_idx"]), []).append(r)
    out, taken = [], set()
    for r in rows:
        if not (r["event"] == "removed_true" and r["born_verdict"] == "true" and r["removal_verdict"] == "false" and not r["moved"] and not r.get("removed_with_file")):
            out.append(r)
            continue
        i = r["end_idx"]
        new = [s for s in born.get((note_of(r, i), i), []) if s is not r and id(s) not in taken and same_thing(r, s)]
        s = min(new, key=lambda s: (s["target"] != r["target"], ("true", "nc", "false").index(s["born_verdict"])), default=None)
        r = r | {"successor": s and s["born_verdict"]}
        if s is not None:
            taken.add(id(s))
            if s["born_verdict"] == "false":
                r |= {"event": "became_false", "cochange": False, "false_idx": i, "false_sha": r["event_sha"], "false_reason": "reworded, still wrong", "removal_verdict": None,
                      **{k: s[k] for k in ("repair", "repair_idx", "repair_sha", "repair_days", "end_idx", "removed_with_file")}}
        out.append(r)
    return out


def through_links(tree, path: str) -> str | None:
    """The place a path leads to when folders in it are symbolic links inside the repository. None: no link on the way, or it leads out, nowhere, or in a circle."""
    seen, went = set(), False
    while path not in seen:
        seen.add(path)
        parts = path.split("/")
        for n in range(1, len(parts) + 1):
            at = "/".join(parts[:n])
            e = tree.entry(at)
            if e and e[0] == "120000":
                text = tree.repo.read_blobs([e[2]]).get(e[2])  # `tree.read` gives no text for a link
                to = text.decode("utf-8", errors="replace").strip() if text else ""
                if not to or to.startswith("/"):
                    return None
                path = posixpath.normpath(posixpath.join(posixpath.dirname(at), to, *parts[n:]))
                if path.startswith(".."):
                    return None
                went = True
                break
        else:
            return path if went and tree.kind(path) else None
    return None


def check(claim, tree, ifile, gitignore=None, fuzzy=True, anchored=False, hint=None):
    v = plain.check(claim, tree, ifile, gitignore, fuzzy=fuzzy, anchored=anchored, hint=hint)
    if claim.ctype not in PATHS or v.verdict == "true" or not v.watch:
        return v
    places = v.watch[:-1] if hint else v.watch  # the last one is the place where it was found before
    for p in places:
        if to := through_links(tree, p):
            return plain.Verdict("true", "link", to, v.watch + [to])
    if v.reason == "generated" and anchored and hint in places:
        return plain.Verdict("false", "missing", None, v.watch)
    return v


def analyse_history(meta: dict, *args, **kw) -> dict:
    old, history.check = history.check, check
    try:
        r = history.analyse_history(meta, *args, **kw)
    finally:
        history.check = old
    return r | {"rows": pair(r["rows"]), "repaired": VERSION}
