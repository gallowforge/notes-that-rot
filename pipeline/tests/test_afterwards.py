import numpy as np

from ntr import afterwards as A


def run(rows, W=None):
    d, to, rest, rep, repo = (np.array(c) for c in zip(*rows))
    R = repo.max() + 1
    P = A.occupation(d.astype(float), to.astype(int), rest.astype(float), rep.astype(bool), repo.astype(int), np.ones((1, R), np.float32) if W is None else W)
    return np.stack([P[..., 0], P[..., 2], P[..., 3:6].sum(-1), P[..., 6], P[..., 1]], -1)  # true, corrected, taken out, wrong for a while, still wrong


def test_without_censoring_it_is_plain_counting():
    # one of each: still there; corrected in time; taken out; stale from day 100, repaired after 200 days; stale from day 100 to the end; stale after a year
    rows = [(400, 0, 0, 0, 0), (50, 2, 0, 0, 0), (100, 3, 0, 0, 0), (100, 1, 200, 1, 0), (100, 1, 300, 0, 0), (370, 1, 10, 1, 0)]
    P = run(rows)[0]
    assert np.allclose(P[0] * 6, [5, 1, 0, 0, 0])  # day 90
    assert np.allclose(P[1] * 6, [2, 1, 1, 0, 2])  # day 180
    assert np.allclose(P[2] * 6, [2, 1, 1, 1, 1])  # day 365
    assert np.allclose(P.sum(1), 1)


def test_a_claim_that_could_not_be_followed_leaves_the_risk_set():
    # half are lost on day 10; of the others one of two goes stale on day 20: half, not a quarter
    P = run([(10, 0, 0, 0, 0), (10, 0, 0, 0, 0), (20, 1, 400, 0, 0), (400, 0, 0, 0, 0)])[0]
    assert np.allclose(P[2], [0.5, 0, 0, 0, 0.5])


def test_a_stale_claim_lost_from_sight_is_not_counted_as_repaired():
    P = run([(20, 1, 5, 0, 0), (20, 1, 40, 1, 0), (20, 1, 400, 0, 0), (400, 0, 0, 0, 0)])[0]
    assert np.allclose(P[2], [0.25, 0, 0, 0.375, 0.375])


def test_repaired_on_the_same_day_and_weights():
    P = run([(20, 1, 0, 1, 0), (400, 0, 0, 0, 1)], np.array([[1, 1], [3, 1], [0, 2]], np.float32))
    assert np.allclose(P[:, 2, 3], [0.5, 0.75, 0]) and np.allclose(P[:, 2, 4], 0)


def test_the_rise_is_counted_by_commit():
    when = {"2025Q4": 1.7625e9, "2026Q4": 1.794e9}
    row = lambda repo, commit, q, to: {"repo": repo, "kind": "path", "commit": commit, "when": when[q], "to": to, "days": 5.0, "mark": commit % 2 == 0}
    rows = [row("a", 1, "2025Q4", 1), *[row("a", 2, "2026Q4", 2)] * 12, row("b", 3, "2026Q4", 1), row("b", 3, "2026Q4", 2)]
    T = A.rise(rows)["path"]
    q = T["all"]["by_quarter"]["2026Q4"]
    assert (q["commits"], q["claims"], q["commits_that_left_none_stale"], q["claims_corrected"], q["largest_commit"]) == (2, 14, 1, 13, 12)
    assert T["commits that broke 10 and more"]["by_quarter"]["2026Q4"]["commits"] == 1 and T["commits that broke 2 to 9"]["by_quarter"]["2026Q4"]["commits"] == 1
    assert T["repositories without one before 2026Q2"]["by_quarter"]["2026Q4"]["repositories"] == 1
    assert T["commits with the mark of an agent"]["by_quarter"]["2026Q4"]["claims"] == 12


def test_a_hundred_whole_statements():
    assert A.squares([0.662, 0.263, 0.053, 0.015, 0.007]) == [66, 26, 5, 2, 1] and sum(A.squares([1 / 3] * 3)) == 100


def test_against_shares_that_can_be_worked_out():
    """Constant hazards per day, observation cut at a random day: the shares after a year are known exactly."""
    rng, n = np.random.default_rng(3), 60_000
    a, fix, out, mend = 0.0006, 0.0004, 0.001, 0.004
    all_ = a + fix + out
    t, cause = rng.exponential(1 / all_, n), rng.choice([1, 2, 3], n, p=[a / all_, fix / all_, out / all_])
    r, cut = rng.exponential(1 / mend, n), rng.uniform(0, 600, n)
    to = np.where(t <= cut, cause, 0)
    rest = np.where(to == 1, np.minimum(r, cut - t), 0)
    P = run(list(zip(np.minimum(t, cut), to, rest, (to == 1) & (r <= cut - t), np.zeros(n, int))))[0, 2]
    T = 365
    true, gone = np.exp(-all_ * T), 1 - np.exp(-all_ * T)
    stale = a / (all_ - mend) * (np.exp(-mend * T) - np.exp(-all_ * T))
    assert np.allclose(P, [true, fix / all_ * gone, out / all_ * gone, a / all_ * gone - stale, stale], atol=0.01)
