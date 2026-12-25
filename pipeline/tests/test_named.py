from ntr import named


def test_only_claims_from_before_the_name_are_left_out():
    row = lambda fid, born, group="agent": {"fid": fid, "born_idx": born, "group": group}
    d = {"meta": {}, "history": {"rows": [row("A.md", 3), row("A.md", 5), row("B.md", 1), row("C.md", 1), row("A.md", 1, "doc")], "files": [1]}}
    out, n = named.without(d, {"notes": {"A.md": 5, "C.md": None}, "window": None})
    assert n == 2 and [(r["fid"], r["born_idx"], r["group"]) for r in out["history"]["rows"]] == [("A.md", 5, "agent"), ("B.md", 1, "agent"), ("A.md", 1, "doc")]
    assert len(d["history"]["rows"]) == 5 and out["history"]["files"] == [1]


def test_a_readme_counts_from_the_first_instruction_file():
    row = lambda born, group: {"fid": "README.md", "born_idx": born, "group": group}
    d = {"history": {"rows": [row(2, "doc"), row(4, "doc"), row(5, "doc"), row(2, "agent")]}}
    out, n = named.without(d, {"notes": {}, "window": 4})
    assert n == 1 and [(r["born_idx"], r["group"]) for r in out["history"]["rows"]] == [(4, "doc"), (5, "doc"), (2, "agent")]


def test_a_result_differs_by_side_or_by_leaving_the_interval():
    a, b = named.PANELS[1][1], named.PANELS[2][1]
    main = {a: {"path": {"est": 1.0, "ci": [0.8, 1.2]}}, b: {"command": {"est": 1.5, "ci": [1.1, 2.0]}}}
    same = named.compare(main, {a: {"path": {"est": 1.1, "ci": [0.5, 3]}}, b: {"command": {"est": 1.4, "ci": [1.01, 2.0]}}})
    other = named.compare(main, {a: {"path": {"est": 1.3, "ci": [1, 2]}}, b: {"command": {"est": 1.4, "ci": [0.9, 2.0]}}})
    assert [r["differs"] for r in same] == [False, False] and [r["differs"] for r in other] == [True, True]
