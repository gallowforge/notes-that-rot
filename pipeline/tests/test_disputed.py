import csv
import json

import pytest

from ntr import disputed as d

PACKET = {"claims": ["C001", "C002"], "still": ["S001"], "events": ["E001", "E002"]}


def sheet(folder, part, rows):
    cols = d.EVENT if part == "events" else d.CLAIM
    folder.mkdir(exist_ok=True)
    with (folder / f"answers_{part}_x.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "grammar", *cols, "confidence", "note"])
        w.writerows([i, "1.1", *v, "high", ""] for i, v in rows)


@pytest.fixture
def two(tmp_path, monkeypatch):
    monkeypatch.setattr(d, "FOLDER", tmp_path)
    (tmp_path / "p").mkdir()
    for f in ("CODEBOOK.md", "AMENDMENTS.md"):
        (tmp_path / "p" / f).write_text("rules")
    for p, ii in PACKET.items():
        (tmp_path / "p" / f"{p}.jsonl").write_text("".join(json.dumps({"item": i}) + "\n" for i in ii))
        (tmp_path / "p" / f"{p}.md").write_text("# head\n" + "".join(f"\n---\n\n## {i}\n\ntext of {i}\n" for i in ii))
    a, b = tmp_path / "a", tmp_path / "b"
    yes, no = ["yes", "true", ""], ["no", "", ""]
    sheet(a, "claims", [("C001", yes), ("C002", yes)]), sheet(b, "claims", [("C001", yes), ("C002", no)])
    sheet(a, "still", [("S001", ["yes", "false", "yes"])]), sheet(b, "still", [("S001", ["yes", "false", "no"])])
    sheet(a, "events", [("E001", ["real", ""]), ("E002", ["real", ""])]), sheet(b, "events", [("E001", ["not_real", "not_a_claim"]), ("E002", ["real", ""])])
    return tmp_path, a, b


def rows(p):
    return {r["item"]: r for r in csv.DictReader(p.open(newline=""))}


def test_from_two_passes_to_final_labels(two):
    t, a, b = two
    d.again("p", a, b, t / "again")
    page = (t / "again" / "README.md").read_text()
    assert "C002, E001" in page and "not_a_claim" not in page  # which items, never the other's answer
    with (a / "changes.csv").open("w", newline="") as f:  # pass A takes one answer back, citing the rule
        csv.writer(f).writerows([d.COLUMNS, ["C002", "1.1", "no", "", "", "", "", "2.1 case 1", "high", "an example"]])
    d.pack("p", a, b, t / "out")
    text, key = (t / "out" / "items.md").read_text(), json.loads((t / "out-key.json").read_text())
    assert [k["packet_item"] for k in key] == ["E001"] and "text of E001" in text and "text of C002" not in text and "E001\n" not in text.replace("text of E001", "")
    (t / "third").mkdir()
    with (t / "third" / "answers_decided.csv").open("w", newline="") as f:
        csv.writer(f).writerows([d.COLUMNS, ["D001", "1.1", "", "", "", "real", "", "3.1", "low", "gone"]])
    d.resolve("p", a, b, t / "out", t / "third", t / "final")
    c, s, e = (rows(t / "final" / f"answers_{p}_resolved.csv") for p in PACKET)
    assert c["C002"]["is_claim"] == "no" and c["C002"]["how"] == "both passes agree after the first step" and c["C001"]["how"] == "both passes agree"
    assert s["S001"]["elsewhere"] == "yes" and "different details" in s["S001"]["note"]
    assert e["E001"]["event"] == "real" and e["E001"]["how"] == "decided by the third reader" and set(rows(t / "final" / "decisions.csv")) == {"C002", "E001"}


def test_an_incomplete_answer_stops_it(two):
    t, a, b = two
    d.pack("p", a, b, t / "out")
    (t / "third").mkdir()
    for bad in (["D001", "1.1", "yes", "", "", "", "", "2.1", "high", ""], ["D001", "1.1", "no", "", "", "", "", "", "high", ""]):  # no truth; no rule
        with (t / "third" / "answers_decided.csv").open("w", newline="") as f:
            csv.writer(f).writerows([d.COLUMNS, bad])
        with pytest.raises(SystemExit):
            d.resolve("p", a, b, t / "out", t / "third", t / "final")
    with (t / "third" / "answers_decided.csv").open("w", newline="") as f:  # one of two disputed items
        csv.writer(f).writerows([d.COLUMNS, ["D001", "1.1", "no", "", "", "", "", "2.1", "high", ""]])
    with pytest.raises(SystemExit):
        d.resolve("p", a, b, t / "out", t / "third", t / "final")


def test_it_never_reads_the_key():
    import inspect

    assert "the_key" not in inspect.getsource(d) and "-key.jsonl" not in inspect.getsource(d)
