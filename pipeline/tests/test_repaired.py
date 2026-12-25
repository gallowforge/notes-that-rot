"""The reviewer's made-up repositories (review 3), written before the repair. For each: what the plan's program says, which stays as it is, and what the repaired one has to say."""

import pytest

from ntr import history, repaired

FILL = "This note is long enough to count as a note. " * 6 + "\n"


@pytest.fixture
def both(builder, monkeypatch):
    def run():
        monkeypatch.setattr(history, "clone_dir", lambda name: builder.path)
        old = history.analyse_history({"full_name": "t/t"})
        new = repaired.analyse_history({"full_name": "t/t"})
        assert not old.get("error") and not new.get("error")
        return old["rows"], new["rows"]

    return run


def row(rows, target, nth=0):
    return [r for r in rows if r["target"] == target][nth]


def said(r):
    return "corrected" if r["event"] == "removed_true" and r["removal_verdict"] == "false" else r["event"]


def test_case_1_a_new_folder_above_an_unchanged_line_is_no_correction(builder, both):
    b = "Run this:\n\n```bash\n{}./scripts/x.sh\n```\n"
    builder.commit({"scripts/x.sh": "x", "web/a.js": "x", "AGENTS.md": FILL + b.format("")})
    builder.commit({"AGENTS.md": FILL + b.format("cd web\n")}, delete=["scripts/x.sh"], days=9)
    old, new = both()
    t = next(r["target"] for r in old if "x.sh" in r["target"])
    assert said(row(old, t)) == "corrected"
    r = row(new, t)
    assert said(r) == "became_false" and r["repair"] == "still_false" and r["event_days"] == 9


def test_case_1b_a_version_reworded_and_still_wrong(builder, both):
    pkg = '{{"dependencies": {{"react": "^{}.0.0"}}}}'
    builder.commit({"package.json": pkg.format(18), "AGENTS.md": FILL + "Built with React 18.\n"})
    builder.commit({"package.json": pkg.format(19), "AGENTS.md": FILL + "Built with React 18.2.\n"})
    old, new = both()
    t = next(r["target"] for r in old if r["ctype"] == "version" and r["born_verdict"] == "true")
    assert said(row(old, t)) == "corrected" and said(row(new, t)) == "became_false"


def test_a_version_reworded_and_right_is_a_correction(builder, both):
    pkg = '{{"dependencies": {{"react": "^{}.0.0"}}}}'
    builder.commit({"package.json": pkg.format(18), "AGENTS.md": FILL + "Built with React 18.\n"})
    builder.commit({"package.json": pkg.format(19), "AGENTS.md": FILL + "Built with React 19.\n"})
    old, new = both()
    t = next(r["target"] for r in old if r["ctype"] == "version")
    assert said(row(old, t)) == said(row(new, t)) == "corrected"


def test_case_1c_a_new_wording_that_cannot_be_checked_stays_a_correction_and_is_counted(builder, both):
    builder.commit({"src/core/engine.py": "x", "a.py": "x", "AGENTS.md": FILL + "See `src/core/engine.py`.\n"})
    builder.commit({"AGENTS.md": FILL + "See `core/engine.py`.\n"}, delete=["src/core/engine.py"])
    old, new = both()
    assert said(row(old, "src/core/engine.py")) == said(row(new, "src/core/engine.py")) == "corrected"
    assert row(new, "src/core/engine.py")["successor"] == "nc"


def test_case_1d_a_wrong_new_path_is_no_correction(builder, both):
    builder.commit({"src/core/engine.py": "x = 1\n" * 9, "src/a.py": "x", "AGENTS.md": FILL + "See `src/core/engine.py`.\n"})
    builder.commit({"AGENTS.md": FILL + "See `src/kernel/engine.py`.\n"}, rename=[("src/core/engine.py", "lib/engine.py")], days=3)
    builder.commit({"AGENTS.md": FILL + "See `lib/engine.py`.\n"}, days=4)
    old, new = both()
    assert said(row(old, "src/core/engine.py")) == "corrected"
    r = row(new, "src/core/engine.py")
    assert said(r) == "became_false" and (r["repair"], r["repair_days"]) == ("removed", 4)


def test_a_right_new_path_is_a_correction(builder, both):
    builder.commit({"src/core/engine.py": "x = 1\n" * 9, "AGENTS.md": FILL + "See `src/core/engine.py`.\n"})
    builder.commit({"AGENTS.md": FILL + "See `lib/engine.py`.\n"}, rename=[("src/core/engine.py", "lib/engine.py")])
    old, new = both()
    assert said(row(old, "src/core/engine.py")) == said(row(new, "src/core/engine.py")) == "corrected"
    assert row(new, "src/core/engine.py")["successor"] == "true"


def test_case_2_tracked_files_in_folders_with_a_generators_name_can_go_stale(builder, both):
    builder.commit({".claude/commands/x.md": "x", "bin/run.sh": "x", "a.py": "x", "AGENTS.md": FILL + "Use `.claude/commands/x.md` and `bin/run.sh`.\n"})
    builder.commit(delete=[".claude/commands/x.md", "bin/run.sh"])
    old, new = both()
    for t in (".claude/commands/x.md", "bin/run.sh"):
        assert said(row(old, t)) == "censored_nc" and said(row(new, t)) == "became_false"


def test_a_generated_file_that_the_project_ignores_stays_not_checkable(builder, both):
    builder.commit({"bin/run.sh": "x", "a.py": "x", "AGENTS.md": FILL + "Use `bin/run.sh`.\n"})
    builder.commit({".gitignore": "bin/\n"}, delete=["bin/run.sh"])
    old, new = both()
    assert said(row(old, "bin/run.sh")) == said(row(new, "bin/run.sh")) == "censored_nc"


def test_a_generated_path_that_never_was_there_stays_not_checkable(builder, both):
    builder.commit({"a.py": "x", "AGENTS.md": FILL + "The output is in `dist/app.js`.\n"})
    old, new = both()
    assert row(old, "dist/app.js")["born_verdict"] == row(new, "dist/app.js")["born_verdict"] == "nc"


def test_case_3_a_file_found_elsewhere_still_counts_as_there(builder, both):
    builder.commit({"src/util.py": "x = 1\n" * 9, "AGENTS.md": FILL + "See `src/util.py`.\n"})
    builder.commit(rename=[("src/util.py", "old/src/util.py")])
    old, new = both()
    assert said(row(old, "src/util.py")) == said(row(new, "src/util.py")) == "still_true"  # a choice of the plan, not a fault


def test_case_4_a_folder_replaced_by_a_link_to_its_new_place(builder, both):
    builder.commit({"docs/guide.md": "x = 1\n" * 9, "a.py": "x", "AGENTS.md": FILL + "Read `docs/guide.md`.\n"})
    builder._git("mv", "docs", "handbook")
    (builder.path / "docs").symlink_to("handbook")
    builder.commit()
    old, new = both()
    assert said(row(old, "docs/guide.md")) == "became_false" and said(row(new, "docs/guide.md")) == "still_true"


def test_a_link_that_leads_nowhere_or_round_in_circles_is_no_way_in(builder, both):
    builder.commit({"docs/guide.md": "x", "more/x.md": "x", "a.py": "x", "AGENTS.md": FILL + "Read `docs/guide.md` and `more/x.md`.\n"})
    builder._git("rm", "-q", "-r", "docs", "more")
    (builder.path / "docs").symlink_to("../outside")
    (builder.path / "more").symlink_to("more")
    builder.commit()
    _, new = both()
    assert said(row(new, "docs/guide.md")) == said(row(new, "more/x.md")) == "became_false"


def test_case_5_a_line_taken_out_before_the_file_goes_is_no_break(builder, both):
    builder.commit({"src/x.py": "x", "AGENTS.md": FILL + "See `src/x.py`.\n"})
    builder.commit({"AGENTS.md": FILL})
    builder.commit(delete=["src/x.py"])
    for rows in both():
        assert row(rows, "src/x.py")["event"] == "removed_true" and row(rows, "src/x.py")["removal_verdict"] == "true"


def test_case_5b_and_5c_the_same_two_commits_direct_and_merged(builder, both):
    builder.commit({"src/x.py": "x", "src/y.py": "y", "AGENTS.md": FILL + "See `src/x.py` and `src/y.py`.\n"})
    builder.commit(delete=["src/x.py"])
    builder.commit({"AGENTS.md": FILL + "See `src/y.py`.\n"})
    builder._git("checkout", "-q", "-b", "side")
    builder.commit(delete=["src/y.py"])
    builder.commit({"AGENTS.md": FILL})
    builder._git("checkout", "-q", "main")
    d = f"{builder.t + 9} +0000"
    builder._git("merge", "-q", "--no-ff", "-m", "m", "side", env={"GIT_AUTHOR_DATE": d, "GIT_COMMITTER_DATE": d})
    for rows in both():
        assert (said(row(rows, "src/x.py")), row(rows, "src/x.py")["repair"]) == ("became_false", "removed")
        assert said(row(rows, "src/y.py")) == "corrected"


def test_case_6_a_note_cut_to_one_sentence_cannot_be_told_from_a_correction(builder, both):
    builder.commit({"src/x.py": "x", "src/y.py": "y", "AGENTS.md": FILL + "See `src/x.py` and `src/y.py`.\n"})
    builder.commit({"AGENTS.md": FILL}, delete=["src/x.py"])
    for rows in both():
        assert said(row(rows, "src/x.py")) == "corrected" and row(rows, "src/y.py")["removal_verdict"] == "true"


def test_case_7_a_version_is_held_against_the_manifest_that_confirmed_it(builder, both):
    pkg = '{{"name": "{}", "dependencies": {{"react": "^{}.0.0"}}}}'
    builder.commit({"a/package.json": pkg.format("a", 18), "b/package.json": pkg.format("b", 18), "AGENTS.md": FILL + "Built with React 18.\n"})
    builder.commit({"a/package.json": pkg.format("a", 19)})
    old, new = both()
    t = next(r["target"] for r in old if r["ctype"] == "version")
    assert said(row(old, t)) == said(row(new, t))  # which of the two it is depends on the package: a choice of the plan


def test_case_8_one_of_two_mentions_corrected_leaves_the_statement_stale(builder, both):
    builder.commit({"src/x.py": "x", "AGENTS.md": FILL + "See `src/x.py`.\n\nAgain: `src/x.py`.\n"})
    builder.commit({"AGENTS.md": FILL + "Again: `src/x.py`.\n"}, delete=["src/x.py"])
    for rows in both():
        assert said(row(rows, "src/x.py")) == "became_false"


def test_case_9_a_pattern_is_never_judged(builder, both):
    builder.commit({"cfg/a.yml": "x", "src/a.py": "x", "AGENTS.md": FILL + "Edit `cfg/*.yml`.\n"})
    builder.commit(delete=["cfg/a.yml"])
    for rows in both():
        assert not [r for r in rows if "*" in r["target"] and r["born_verdict"] == "true"]
