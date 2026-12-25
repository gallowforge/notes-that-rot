import gzip
import json

from ntr import study_record as r


AT = "@"  # so that no made-up address stands in the public folder


def test_a_record_goes_out_without_text_and_addresses():
    x = {"history": {"rows": [{"ltext": f"ask a{AT}b.com", "span": "x", "target": f"docs/me{AT}corp.com.txt", "false_sha": "ab", "line": 3}]}, "n": ["pkg@1.2", "user@example.com"]}
    assert r.bare(x) == {"history": {"rows": [{"target": "docs/[address].txt", "false_sha": "ab", "line": 3}]}, "n": ["pkg@1.2", "user@example.com"]}


def test_sheets_with_excerpts_stay_back_and_answers_go_out():
    back = ["validation/packet-v1/claims.md", "validation/packet-heldout-v1/still.jsonl", "validation/recall-v1/recall_sheet.txt", "validation/pilot_sheet_v02.txt",
            "validation/heldout-disagreements/items.md", "validation/docs-disagreements/items.md"]
    out = ["validation/heldout-pass-A/answers_claims_p1.csv", "validation/packet-heldout-v1/CODEBOOK.md", "validation/settled/results.json", "DEVIATIONS.md"]
    assert all(map(r.held_back, back)) and not any(map(r.held_back, out))
    assert r.internal("BRIEF.md") and r.internal("EXPLAINED.md") and r.internal("review-2-prep/x.py") and not r.internal("PROTOCOL.md")


def test_a_missing_address_is_told(tmp_path):
    for n in r.PAPERS:
        (tmp_path / "paper" / n).mkdir(parents=True)
        (tmp_path / "paper" / n / "paper.md").write_text("released with this paper: https://example.org/x.")
    assert r.not_filled(tmp_path) == []
    (tmp_path / "paper" / r.PAPERS[1] / "paper.md").write_text(f"released with this paper: [address of the data and code: {r.TO_FILL}].")
    assert r.not_filled(tmp_path) == ["no address of the data and code in paper/notes-that-rot-full/paper.md"]


def test_the_texts_hold_the_marked_place_or_an_address():
    for n in r.PAPERS:
        text = (r.ROOT / "paper" / n / "paper.md").read_text()
        assert text.count(r.TO_FILL) == 1 or "https://" in text.split("**Data and code")[1][:900]


def test_nothing_goes_out_of_the_package_without_a_licence_but_what_the_licensed_one_has():
    x = {"meta": {"scanned_at": "2026-03-27", "gd": {"files": ["A.md"], "scanned_at": "2026-03-27", "ctx_created": 5}}}
    assert r.bare(x)["meta"] == {"scanned_at": "2026-03-27", "gd": {"scanned_at": "2026-03-27"}}


def test_text_of_the_notes_is_found_in_a_folder(tmp_path, monkeypatch):
    line = "always run the linter before you commit anything to this repository or ask a colleague first"
    repos = tmp_path / "data/stream/cohort/repos"
    repos.mkdir(parents=True)
    (repos / "a__b.json.gz").write_bytes(gzip.compress(json.dumps({"history": {"rows": [{"ltext": line, "target": "src/a.py"}]}}).encode()))
    monkeypatch.setattr(r, "DATA_DIR", tmp_path / "data")
    out = tmp_path / "out"
    out.mkdir()
    (out / "ok.md").write_text("we ran the program on each repository and counted what became of src/a.py")
    assert r.lines_of_notes(out) == []
    (out / "sheet.md").write_text(f"  12 | {line}")
    assert [x.split(" in ")[1].split(":")[0] for x in r.lines_of_notes(out)] == ["sheet.md"]


def test_login_names_are_masked_and_different_paths_stay_different():
    x = {"rows": [{"target": "/Users/jane/code/a.py"}, {"target": "/home/bob.b/a.py"}, {"target": "C:\\Users\\jane\\x.txt"}, {"target": "/home/user/a.py"}, {"target": "src/home/view/a.py"}, {"target": "/home"}]}
    out = json.loads(r.without_logins(json.dumps(x)))
    assert [i["target"] for i in out["rows"]] == ["/Users/[login 1]/code/a.py", "/home/[login 2]/a.py", "C:\\Users\\[login 1]\\x.txt", "/home/user/a.py", "src/home/view/a.py", "/home"]
