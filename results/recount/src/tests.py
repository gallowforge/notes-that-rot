"""Tests on made-up records with a known answer."""
import math, random
import numpy as np
import core, load

D = core.DAY


def brute(b, last, f, lt, tt, st, vers, ct, offset, ctype):
    """replay, one use at a time"""
    uses = list(range(b + 1, last + 1))
    T = lambda p: ct[p - offset]
    stale = [u for u in uses if f is not None and u >= f]
    out = {}

    def rec(name, flagged, checks):
        out[name] = (sum(1 for u in flagged if u in set(stale)), sum(1 for u in flagged if u not in set(stale)), checks)

    rec("never", [], 0)
    L = lambda u: max(x for x in lt if x <= u)
    for d in core.AGE_D:
        rec(f"age{d}", [u for u in uses if T(u) - T(L(u)) > d * D], 0)
    s = st if ctype in core.STRUCT_TYPES else tt
    rec("touched_any", [u for u in uses if any(L(u) < x <= u for x in tt)], 0)
    rec("touched_struct", [u for u in uses if any(L(u) < x <= u for x in s)], 0)

    def caught(checks):
        h = [c for c in checks if f is not None and c >= f]
        return [u for u in stale if h and u >= min(h)]

    rec("check_use", stale, len(uses))
    for n in core.EVERY_C:
        ch = [p for p in range(b, last + 1) if p % n == 0]
        rec(f"every{n}c", caught(ch), len(ch))
    for n in core.EVERY_D:
        S = n * D
        runs = [k * S for k in range(int(T(b) // S) - 1, int(T(last) // S) + 2) if T(b) <= k * S <= T(last)]
        got = []
        if f is not None and f <= last:
            h = [r for r in runs if r >= T(f)]
            if h:
                got = [u for u in stale if T(u) >= h[0]]
        rec(f"every{n}d", got, len(runs))
    for d in core.TTL_D:
        t = T(b)
        ch = []
        for u in uses:
            if T(u) - t > d * D:
                ch.append(u)
                t = T(u)
        rec(f"ttl{d}", caught(ch), len(ch))
    for name, arr, note in (("combined_any", tt, True), ("combined_struct", s, True), ("combined_struct_no_note", s, False)):
        trg = [x for x in arr if x > b] + ([x for x in vers if x > b] if note else [])
        ch = sorted({min(u for u in uses if u >= x) for x in trg if any(u >= x for u in uses)})
        rec(name, caught(ch), len(ch))
    return len(uses), len(stale), [out[p] for p in core.POLICIES]


def test_replay():
    rng = random.Random(1)
    n = 0
    for it in range(4000):
        offset = rng.choice([0, 0, 17])
        L = rng.randint(2, 120)
        t = 1.76e9
        times = []
        for _ in range(L):
            t += rng.choice([0, 100, D / 2, D, 3 * D, 9 * D, 40 * D, -D])
            times.append(t)
        ct = list(np.maximum.accumulate(times))
        b = offset + rng.randint(0, L - 2)
        last = rng.randint(b + 1, offset + L - 1)
        f = rng.choice([None, rng.randint(b + 1, last), last + 1])
        pos = lambda k: sorted(rng.sample(range(offset, offset + L), min(k, L)))
        lt = sorted({b} | {x for x in pos(rng.randint(0, 3)) if x > b})
        tt = pos(rng.randint(0, 8))
        st = [x for x in tt if rng.random() < 0.5]
        ctype = rng.choice(["path", "cmd_make", "version"])
        vers = pos(rng.randint(0, 4))
        a = core.replay(b, last, f, lt, tt, st, vers, ct, offset, ctype)
        e = brute(b, last, f, lt, tt, st, vers, ct, offset, ctype)
        if a[0] != e[0] or a[1] != e[1] or a[2] != e[2]:
            raise AssertionError((it, b, last, f, [(p, x, y) for p, x, y in zip(core.POLICIES, a[2], e[2]) if x != y]))
        n += 1
    print("replay ok", n)


def test_split():
    born = core.ts(2025, 12, 31)
    p = core.split_followup(born, 100)
    assert abs(sum(x[2] for x in p) - 100 / 30.44) < 1e-9
    assert [(a, q) for a, q, _ in p] == [(0, 1), (0, 2), (1, 2), (2, 2), (3, 2), (3, 3)], p
    # end exactly on a quarter boundary belongs to the earlier quarter; age exactly 30 to the lower band
    p = core.split_followup(core.ts(2025, 12, 2), 30)
    assert p[-1][:2] == (1, 1), p
    assert core.period_of(core.ts(2026, 1)) == 1 and core.period_of(core.ts(2026, 1) + 1) == 2
    assert abs(core.split_followup(born, 0)[0][2] - 0.01 / 30.44) < 1e-12
    print("split ok")


def test_merge():
    assert core.merge_levels([10, 10, 3, 10]) == [0, 1, 1, 2]
    assert core.merge_levels([1, 10, 10]) == [0, 0, 1]
    assert core.merge_levels([10, 1, 1]) == [0, 0, 0]
    assert core.merge_levels([2, 2, 2]) == [0, 0, 0]
    print("merge ok")


def test_models():
    rng = np.random.default_rng(3)
    nrep = 1500
    cl = np.repeat(np.arange(nrep), 4)
    x1 = np.tile([0, 1, 0, 1], nrep)
    x2 = np.tile([0, 0, 1, 1], nrep)
    frail = np.repeat(rng.gamma(2, 0.5, nrep), 4)
    t = rng.uniform(1, 10, 4 * nrep)
    y = rng.poisson(t * 0.1 * frail * np.exp(np.log(2) * x1 + np.log(0.5) * x2)).astype(float)
    X = np.column_stack([np.ones_like(x1), x1, x2]).astype(float)
    b, mu, H = core.poisson_fit(X, y, np.log(t))
    V = core.cluster_se(X, y, mu, H, cl, nrep)
    assert abs(b[1] - math.log(2)) < 0.1 and abs(b[2] - math.log(0.5)) < 0.1, b
    b2, V2 = core.cond_poisson(X[:, 1:], y, t, cl, nrep)
    assert abs(b2[0] - math.log(2)) < 0.1 and abs(b2[1] - math.log(0.5)) < 0.1, b2
    assert 0.02 < math.sqrt(V[1, 1]) < 0.1 and 0.02 < math.sqrt(V2[0, 0]) < 0.1
    # two cells, closed form
    Xs = np.array([[1, 0], [1, 1.0]])
    b, mu, H = core.poisson_fit(Xs, np.array([10.0, 30]), np.log([100.0, 100]))
    assert abs(math.exp(b[1]) - 3) < 1e-8
    print("models ok")


def test_km():
    # 4 subjects: event at 1, competing at 2, censored 3, event 4
    r = core.km_cif([1, 2, 3, 4], np.array([1, 2, 0, 1]), [1, 4])
    assert abs(r[1][0] - 0.25) < 1e-12 and abs(r[1][1] - 0.25) < 1e-12
    assert abs(r[4][0] - 1.0) < 1e-12 and abs(r[4][1] - (0.25 + 0.5)) < 1e-12, r
    h = core.holm({"a": 0.001, "b": 0.02, "c": 0.026, "d": 0.01})
    assert h["a"][1] and h["d"][1] and h["b"][1] and h["c"][1]
    h = core.holm({"a": 0.001, "b": 0.03, "c": 0.04, "d": 0.01})
    assert h["a"][1] and h["d"][1] and not h["b"][1] and not h["c"][1]
    print("km, holm ok")


def test_record():
    """a made-up record: one of each outcome, one mirror and one copy"""
    T0 = core.ts(2026, 1, 10)
    times = [T0 + i * D for i in range(21)]
    base = dict(group="agent", ctype="path", subtype="inline", target="a", attrs={}, fid="AGENTS.md", file="AGENTS.md", file_type="AGENTS.md",
                born_verdict="true", born_reason="exact", born_idx=0, born_time=T0, truncated=False, prevalent=False,
                moved=False, removed_with_file=False, removal_verdict=None, repair=None, repair_days=None, false_idx=None,
                line_touch=[0], target_touch=[], struct_touch=[], moves=[], observed_days=20)
    rows = [
        dict(base, event="became_false", event_days=10, false_idx=10, repair="removed", repair_days=5, end_idx=15,
             target_touch=[10], struct_touch=[10]),
        dict(base, event="removed_true", event_days=4, removal_verdict="false", end_idx=4),
        dict(base, event="removed_true", event_days=4, removal_verdict="false", removed_with_file=True, end_idx=4),
        dict(base, event="still_true", event_days=20, end_idx=20),
        dict(base, event="removed_true", event_days=3, moved=True, end_idx=3),
        dict(base, born_verdict="false", event=None, event_days=None, end_idx=20),
        dict(base, event="still_true", event_days=20, end_idx=20, fid="CLAUDE.md"),
    ]
    rec = dict(meta=dict(full_name="x/y", stars=9), history=dict(chain=dict(offset=0, times=times, trace=[0] * 21),
               files=[dict(fid="AGENTS.md", group="agent", first_time=T0, version_idx=[0, 4, 15]),
                      dict(fid="CLAUDE.md", group="agent", first_time=T0, version_idx=[0])], rows=rows))
    claims, _ = load.process_rows(rec, {"CLAUDE.md"})
    assert len(claims) == 5
    assert sum(c["stale"] for c in claims) == 1
    assert sum(c["corrected"] for c in claims) == 1 and sum(c["ended_break"] for c in claims) == 1
    assert sum(c["comp"] for c in claims) == 2
    u, s, res = claims[0]["rp"]
    assert (u, s) == (14, 5), (u, s)  # positions 1..14, stale 10..14
    assert res[core.PIDX["combined_struct"]] == (5, 0, 2)  # checks at 4 (note edit) and 10
    assert res[core.PIDX["ttl7"]][2] == 1  # one check at position 8, before the break
    assert res[core.PIDX["ttl7"]][0] == 0
    infos = [dict(fps={"A": ("agent", "h1", list(range(64)))}), dict(fps={"B": ("agent", "h2", list(range(10, 64)) + list(range(100, 110)))}),
             dict(fps={"C": ("agent", "h3", list(range(1000, 1064)))}), dict(fps={"D": ("agent", "h3", None), "E": ("agent", "h3", None)})]
    d = load.find_copies(infos)
    assert d.get(2) == {"C"} and d.get(3) == {"D", "E"}, d
    assert d.get(0) == {"A"} and d.get(1) == {"B"}, d
    print("record ok")


if __name__ == "__main__":
    test_split(); test_merge(); test_km(); test_models(); test_record(); test_replay()
