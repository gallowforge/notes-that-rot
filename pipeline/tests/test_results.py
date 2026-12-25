import pytest

from ntr import results


def controls(stale, p1=True):
    return {"N1 claims that cannot break": {"claims": 1000, "went_stale": stale}, "P1 the published table": {"as_expected": p1, "found": 0.9}}


def test_the_gate():
    assert results.gate(controls(10), False) is None
    assert "N1" in results.gate(controls(11), True)
    assert "P1" in results.gate(controls(0, False), False)
    assert results.gate(controls(0, False), True) is None


def test_no_result_before_the_gate_and_never_more_than_six_processes():
    done, seen = set(), []
    while set(results.STEPS) - done:
        busy = {}
        while new := results.next_steps(done, busy):
            busy |= {n: results.STEPS[n][0] for n in new}
        assert busy and sum(busy.values()) <= results.PROCESSES
        if "gate" not in done:
            assert set(busy) <= {"calibrate", "study", "controls"}
        first = next(iter(busy))
        done.add(first), seen.append(first)
        if first == "controls":
            done.add("gate")
    assert seen[-1] == "tables" and seen.index("verdict") > max(seen.index(x) for x in ("study", "influence", "variants", "robust"))


@pytest.mark.parametrize("missing", ["not committed", "changes that are not committed"])
def test_it_does_not_start_without_committed_labels(monkeypatch, missing):
    monkeypatch.setattr(results, "git", lambda *a: ("" if missing == "not committed" else "x") if a[0] == "ls-files" else " M validation/x")
    with pytest.raises(SystemExit) as e:
        results.ready()
    assert e.value.code == 3


def test_every_table_is_made_from_the_results_of_the_slice():
    from ntr import tables
    from ntr.paths import DATA_DIR

    base = DATA_DIR / "stream" / "calib"
    if not (base / "verdicts.md").exists():
        pytest.skip("the results of the slice are not on this machine")
    text = tables.page(base, "")
    assert [ln.split(".")[0] for ln in text.split("\n") if ln.startswith("## ")] == [f"## {i}" for i in range(1, 15)]
    blocks = [b.split("\n") for b in text.strip().split("\n\n") if b.startswith("|")]
    assert all(len({ln.count("|") for ln in b}) == 1 for b in blocks)  # no row is shorter than its heading
    assert "no result of the study" in text and "nan" not in text.lower() and "None" not in text


def test_every_figure_is_drawn_from_the_results_of_the_slice(tmp_path):
    from ntr import result_figures
    from ntr.paths import DATA_DIR

    if not (DATA_DIR / "stream" / "calib" / "study.json").exists():
        pytest.skip("the results of the slice are not on this machine")
    result_figures.main(["calib", str(tmp_path)])
    assert len(list(tmp_path.glob("*.png"))) == len(list(tmp_path.glob("*.svg"))) == 6
