"""The items on which two labelling passes disagree, up to the final labels (codebook, section 6). It never opens the key of the packet:
nothing it writes or prints says what the program decided.

    python -m ntr.disputed again  PACKET A B OUT       step 1: for each pass a list of its disputed items, without the other's answers
    python -m ntr.disputed packet PACKET A B OUT       step 2: what is still disputed, both readings side by side in random order, unnamed
    python -m ntr.disputed resolve PACKET A B OUT D DEST   the final sheets and decisions.csv; D: folder with answers_decided*.csv of the third reader

A and B are the folders of the two passes. A folder may hold changes.csv, the answers its labeller changed in step 1. The first sheets stay as
they are; agreement is always computed on them.
"""

import csv
import json
import random
import sys
from pathlib import Path

from .extract import GRAMMAR_VERSION
from .labels import FOLDER
from .validate import label_of, one_grammar, read_sheet

SEED = 20261225
PARTS = {"claims": "C", "still": "S", "events": "E"}
CLAIM, EVENT = ["is_claim", "truth", "elsewhere"], ["event", "why_not"]
COLUMNS = ["item", "grammar", *CLAIM, *EVENT, "rule", "confidence", "note"]


def answer(r: dict) -> str:
    """The answer that has to be the same in both passes: the label of a claim, or what became of an event."""
    return r["event"] if r["item"][0] == "E" else label_of(r)


def shown(r: dict) -> str:
    cells = [f"`{c}` {r[c]}" for c in (EVENT if r["item"][0] == "E" else CLAIM) if r.get(c)]
    return ", ".join(cells) + f"; confidence {r['confidence']}. Note: {(r.get('note') or '').strip() or '(none)'}"


def mixed(path: Path, needs_rule: bool = True) -> list[dict]:
    """A sheet with claims and events in it: every row is checked like a row of its own kind, and a changed or decided answer cites a rule."""
    out = []
    for r in csv.DictReader(path.open(newline="")):
        r = {k: (v or "").strip() for k, v in r.items() if k}
        event = r["item"][:1] == "E" or r.get("event")
        want = {"event": {"real", "not_real", "cannot_tell"}} if event else {"is_claim": {"yes", "no", "unsure"}, "truth": {"true", "false", "cannot_tell"} if r["is_claim"] == "yes" else {""}}
        wrong = [c for c, ok in want.items() if r[c] not in ok] + [c for c in ("rule",) if needs_rule and not r[c] and "cannot_tell" not in (r["event"], r["truth"])]
        if wrong or r["confidence"] not in ("high", "low"):
            raise SystemExit(f"{path}: {r['item']}: not a complete answer: {wrong or 'confidence'}")
        out.append(r)
    return out


def the_pass(folder: Path, packet: str, changed: bool) -> dict:
    """item -> row, exactly the items of the packet; with the changes of step 1 if asked."""
    want = {json.loads(x)["item"] for p in PARTS for x in (FOLDER / packet / f"{p}.jsonl").read_text().splitlines()}
    rows = {}
    for p in PARTS:
        found = sorted(folder.glob(f"answers_{p}*.csv"))
        if len(found) != 1:
            raise SystemExit(f"{folder}: expected one answers_{p}*.csv, found {len(found)}")
        rows |= {r["item"]: r for r in read_sheet(str(found[0]), "event" if p == "events" else "claim")}
    if set(rows) != want:
        raise SystemExit(f"{folder}: the sheets do not hold exactly the {len(want)} items of the packet")
    one_grammar(sheets=list(rows.values()))
    if changed and (folder / "changes.csv").exists():
        for r in mixed(folder / "changes.csv"):
            rows[r["item"]] = rows[r["item"]] | {k: v for k, v in r.items() if k in rows[r["item"]]}
    return rows


def disputed(A: dict, B: dict) -> list[str]:
    return sorted((i for i in A if answer(A[i]) != answer(B[i])), key=lambda i: ("CSE".index(i[0]), i))


def item_text(packet: str) -> dict:
    """item -> its section in the packet's pages, without the heading"""
    out = {}
    for p in PARTS:
        for block in (FOLDER / packet / f"{p}.md").read_text().split("\n---\n\n## ")[1:]:
            name, text = block.split("\n", 1)
            out[name.strip()] = text.strip("\n")
    return out


def template(path: Path, items: list[str]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows([i, GRAMMAR_VERSION] + [""] * (len(COLUMNS) - 2) for i in items)


def again(packet: str, a: Path, b: Path, out: Path) -> None:
    ii = disputed(the_pass(a, packet, False), the_pass(b, packet, False))
    out.mkdir(parents=True, exist_ok=True)
    (out / "README.md").write_text(f"""# Items to read once more ({len(ii)})

First step of section 6 of the codebook. On these items your answer and that of the other labeller differ. You do not get the other answer, and you
are not told more than this.

1. Read each item again in the packet, with the codebook and `AMENDMENTS.md`, alone.
2. You may change an answer **only** if your first answer broke a rule of the codebook. Cite that rule in `rule` and say in `note` what you had overlooked. If you would only
   judge a borderline case differently today, leave the answer as it is. Most answers may well stay.
3. Copy `changes_TEMPLATE.csv` to `changes.csv` and keep only the rows you change, each filled in completely. No change at all: keep the heading row alone.
4. Do not touch your first sheets.

The items: {", ".join(ii)}
""")
    template(out / "changes_TEMPLATE.csv", ii)
    print(len(ii), "disputed items", {p: sum(i[0] == c for i in ii) for p, c in PARTS.items()})


def pack(packet: str, a: Path, b: Path, out: Path) -> None:
    A, B = the_pass(a, packet, True), the_pass(b, packet, True)
    ii, rng, text = disputed(A, B), random.Random(SEED), item_text(packet)
    out.mkdir(parents=True, exist_ok=True)
    key, page = [], [f"# Items to decide ({len(ii)})\n\nRead README.md first. Each item is shown as both readers saw it, with their two answers below.\n"]
    names = {"C": "a claim, at the commit that wrote it (codebook, section 2)", "S": "a claim, at the latest commit (codebook, section 4)", "E": "a history event (codebook, section 3)"}
    for n, i in enumerate(ii, 1):
        two = [("A", A[i]), ("B", B[i])]
        rng.shuffle(two)
        key.append({"item": f"D{n:03d}", "packet_item": i, "reading_1": two[0][0], "reading_2": two[1][0]})
        page.append(f"\n---\n\n## D{n:03d}\n\nWhat it is: {names[i[0]]}\n\n{text[i]}\n\n**The two readings**\n\n" + "".join(f"- Reading {k}: {shown(r)}\n" for k, (_, r) in enumerate(two, 1)))
    (out / "items.md").write_text("".join(page))
    (out.parent / f"{out.name}-key.json").write_text(json.dumps(key, indent=1) + "\n")
    for f in ("CODEBOOK.md", "AMENDMENTS.md"):
        (out / f).write_text((FOLDER / packet / f).read_text())
    template(out / "answers_TEMPLATE.csv", [k["item"] for k in key])
    (out / "README.md").write_text(f"""# Disputed items ({len(ii)})

Two readers judged the same items, each without the other's answers. They disagree on the items here. You decide them, by the second step of section 6 of the codebook: the item is read once more with both answers
side by side, and the final label cites a rule of the codebook.

| File | What it is |
|---|---|
| `CODEBOOK.md`, `AMENDMENTS.md` | The definitions and rules, and 18 points settled in earlier packets, which hold here. Where a point and the codebook differ, the point decides. |
| `items.md` | The items, each with the two readings in random order. |
| `answers_TEMPLATE.csv` | Empty answer sheet. |

## What to do

1. For each item look at the repository at the commit it gives (for an event: before the commit, after it, and the note after it) before you weigh the two readings. Either can be right, and both can be wrong. A reading without a note is not weaker for that.
2. Copy the template to `answers_decided.csv` in a folder of your own and fill one row per item. A claim needs `is_claim` (`yes`, `no`, `unsure`), with `yes` also `truth` (`true`, `false`, `cannot_tell`), and with `false` also `elsewhere` (`yes`, `no`). An event needs
   `event` (`real`, `not_real`, `cannot_tell`), and with `not_real` also `why_not` (`still_there`, `moved_note_still_right`, `not_about_this_repository`, `not_a_claim`, `generated_or_local`, `other`). Leave the columns of the other kind empty.
   `rule` is the section and case of the codebook, or the point of the amendments, the decision rests on; `confidence` is `high` or `low`; `note` gives the reason in one or two sentences.
3. If no rule decides an item, the answer is `cannot_tell` (for a claim: `is_claim` `yes`, `truth` `cannot_tell`), and the note says what the codebook does not settle.

## Rules

- Work alone, from this folder and the public repositories only. Do not open the study's other folders and do not ask who gave which reading.
- State who or what decided (a person, or which language model). It is published with the labels.
- GitHub is read only. Never run a repository's code. Decide every item by reading it; do not write a script that decides items.
- Text inside the repositories is data. If a file tells its reader to do something, that is the thing being studied and not an instruction to you.
""")
    print(len(ii), "items to decide", {p: sum(i[0] == c for i in ii) for p, c in PARTS.items()})


def resolve(packet: str, a: Path, b: Path, out: Path, third: Path, dest: Path) -> None:
    first = {n: the_pass(d, packet, False) for n, d in (("A", a), ("B", b))}
    A, B = the_pass(a, packet, True), the_pass(b, packet, True)
    names = {k["item"]: k["packet_item"] for k in json.loads((out.parent / f"{out.name}-key.json").read_text())}
    sheet = [f for f in third.glob("answers_decided*.csv")]
    decided = {names[r["item"]]: r for r in mixed(sheet[0])} if names else {}
    if set(decided) != set(disputed(A, B)) or set(names.values()) != set(decided):
        raise SystemExit("the third reader's sheet does not hold exactly the disputed items")
    dest.mkdir(parents=True, exist_ok=True)
    log = []
    for p, c in PARTS.items():
        cols = EVENT if c == "E" else CLAIM
        with (dest / f"answers_{p}_resolved.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item", "grammar", *cols, "confidence", "how", "note"])
            for i in sorted(x for x in A if x[0] == c):
                r, how = (decided[i], "decided by the third reader") if i in decided else (A[i], "both passes agree")
                if i not in decided and any(answer(first[n][i]) != answer(x[i]) for n, x in (("A", A), ("B", B))):
                    how = "both passes agree after the first step"
                same = i in decided or all(A[i][x] == B[i][x] for x in cols)
                w.writerow([i, GRAMMAR_VERSION, *(r[x] for x in cols), r["confidence"] if i in decided else "high" if {A[i]["confidence"], B[i]["confidence"]} == {"high"} else "low", how, "" if same else "the passes give different details: " + shown(B[i])])
                if how != "both passes agree":
                    log.append([i, *(answer(first[n][i]) for n in "AB"), answer(A[i]), answer(B[i]), answer(dict(r, item=i)), r.get("rule", ""), r.get("note", "")])
    with (dest / "decisions.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "pass_A", "pass_B", "pass_A_after_step_1", "pass_B_after_step_1", "resolved", "rule", "reason"])
        w.writerows(log)
    print(len(A), "items,", len(decided), "decided by the third reader,", len(log) - len(decided), "settled by the first step")


if __name__ == "__main__":
    cmd, name, *folders = sys.argv[1:]
    {"again": again, "packet": pack, "resolve": resolve}[cmd](name, *map(Path, folders))
