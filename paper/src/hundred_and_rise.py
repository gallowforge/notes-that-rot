"""Fills the two figures `hundred` (page 1) and `rise` (results) and the numbers of their words. In analysis.py:

    from hundred_and_rise import add
    read = lambda p: json.loads((ROOT / "results" / p).read_text())
    add(R, read("afterwards/hundred.json"), read("afterwards/rise.json"), read("held-out/study.json"))"""

STATES = [("true", "still there and true", "still there and true", "calm"), ("out", "taken out before it was wrong", "taken out or reworded before it was stale", "open"),
          ("once", "corrected in that commit", "corrected in that commit", "mended"), ("while", "wrong for a while", "stale for a while", "late"),
          ("still", "still wrong", "still stale", "alert")]
KINDS = [("version", "Versions", "Use Node 20"), ("path", "File paths", "Tests live in tests/unit"), ("command", "Commands", "Run make test")]


def add(R, after, rise, study):
    assert after["states"] == [long for _, long, _, _ in STATES], after["states"]
    rows = []
    for k, name, like in KINDS:
        d = after["kinds"][k]
        y = d["365"]
        off = 1 / sum(y[long]["est"] for _, long, _, _ in STATES)  # the file keeps five digits; the sum is one
        shares = {}
        for s, long, label, _ in STATES:
            e = y[long]
            dp = 2 if min(e["est"], e["ci"][0]) < .01 else 1  # 0.35 would be a coin toss with one decimal
            shares[s] = {"v": 100 * e["est"] * off, "lo": 100 * e["ci"][0], "hi": 100 * e["ci"][1], "dp": dp}
            R.put(f"year.{k}.{s}", e["est"], *e["ci"], unit="pct", dp=1, says=f"{name.lower()}, a year after they were written: {label}")
            if s == "still":
                R.put(f"year.{k}.still.exact", e["est"], *e["ci"], unit="pct", dp=dp, says=f"{name.lower()} still wrong a year after they were written, with the digits its interval needs")
        R.put(f"year.{k}.in100", round(100 * y["still wrong"]["est"]), says=f"{name.lower()} still wrong after a year, of a hundred, to the nearest whole one")
        c = d["confirmed_by_the_model_readers"]
        R.put(f"read.{k}", c["k"] / c["n"], *c["wilson95"], k=c["k"], n=c["n"], unit="pct", dp=0, says=f"changes said to make {name.lower()} wrong that two language models confirmed")
        rows.append({"label": name, "like": like, "n": d["claims"], "all": d["repositories"], "followed": y["followed_that_long"], "groups": y["repositories_followed_that_long"], "shares": shares})
    R.figure("hundred", {"became": "A year later", "n_label": "statements", "keep": ["still"],
                         "states": {s: {"label": label, "style": style} for s, _, label, style in STATES},
                         "key": [{"states": ["true", "out"]}, {"lead": "A later commit made it false:", "states": ["once", "while", "still"]}],
                         "count": {"state": "still", "label": "still stale"},
                         "followed": ["{n} statements in {all} repositories", "{followed} in {groups} of them followed for a full year"],
                         "brief": "{n} in {all} repositories, {followed} in {groups} for a full year",
                         "rows": rows,
                         "social": {"lead": "An estimate: of statements true when written, those stale a year later", "file": "AGENTS.md", "scope": "example lines, estimated numbers"}})

    q, c = study["breaking_changes"]["agent/path"]["by_quarter"], rise["kinds"]["path"]["all"]["by_quarter"]
    names = list(q)
    assert names[0] == "2025Q3 and earlier" and names[1:] == list(c), names
    points = []
    for name in names:
        k, n, e = q[name]["corrected_in_the_same_commit"], q[name]["breaking_changes"], q[name]["share_corrected_at_once"]
        R.put("rise.before" if name == names[0] else f"rise.y{name}", k / n, *e["ci"], k=k, n=n, unit="pct", dp=0, says=f"file paths made wrong and corrected in the same commit, {name}")
        if name != names[0]:
            assert (k, n) == (c[name]["claims_corrected"], c[name]["claims"]), name
            points.append({"x": name[4:], "sub": name[:4], "v": 100 * k / n, "lo": 100 * e["ci"][0], "hi": 100 * e["ci"][1], "k": k, "n": n})
    for tag, name in (("first", names[1]), ("last", names[-1])):
        k, n = c[name]["commits_that_left_none_stale"], c[name]["commits"]
        R.put(f"rise.commits.{tag}", k / n, k=k, n=n, unit="pct", dp=0, says=f"commits that made file paths wrong and corrected all of them, {name}")
