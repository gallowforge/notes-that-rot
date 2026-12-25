"""The figures of the method (PROTOCOL.md, section 9, numbers 1, 2, 3, 11 and 12), from the records, the labels and the result files.

    python -m ntr.method_figures FOLDER

No example is picked by hand. The examples of figure 2 and the claim of figure 12 follow from a rule that is written beside them, and the program prints
how many candidates the rule had.
"""

import csv
import gzip
import json
import sys
import textwrap
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt

from . import study
from .packet import ROOT
from .paths import DATA_DIR
from .policy import kind_of
from .power_figure import AXIS, GRID, INK, INK2, STYLE
from .result_figures import KINDS, clean, save
from .validate import kind_of_key, label_of, sheets

BASE, RUNS, V = DATA_DIR / "stream" / "cohort", ["cohort", "fresh"], ROOT / "validation"
PACKETS = {"packet-v1": ("first packet", "pass-A", "pass-B", "resolved"), "packet-heldout-v1": ("held-out packet", "heldout-pass-A", "heldout-pass-B", "heldout-resolved")}
TYPES = {"path": {"inline": "path in inline code", "bare": "file name alone", "tree": "entry of a tree diagram", "link": "link target"},
         "command": {"cmd_pkg_script": "package script", "cmd_make": "make target", "cmd_script": "script that is run", "cmd_go": "Go package"},
         "version": {"dep": "dependency", "npm": "npm package", "node": "Node", "python": "Python", "go": "Go", "java": "Java"}}
day = lambda t: datetime.fromtimestamp(t, timezone.utc)


def records(run: str):
    for f in sorted((DATA_DIR / "stream" / run / "repos").glob("*.json.gz")):
        yield json.load(gzip.open(f))


# ---- 1: the funnel

def stages() -> dict:
    """Per sample: how many repositories are left after each exclusion of section 4.3, by the study's own rules."""
    skip = {x.lower() for x in study.seen_before()}
    why, _ = study.excluded_files(RUNS)
    out = {}
    for run in RUNS:
        c = Counter()
        for d in records(run):
            name = d["meta"]["full_name"]
            assert name.lower() not in skip, name
            c["drawn"] += 1
            if d.get("error"):
                c["gone" if d["error"].startswith("gone") else "too large"] += 1
                continue
            h = d.get("history") or {}
            living = [f["path"] for f in d["head"].get("files", []) if f["group"] == "agent"]
            ended = [f["fid"] for f in h.get("ended_files", [])]
            c["notes"] += len(living) + len(ended)
            for f in living + ended:
                c["note " + why.get((name, f), "kept")] += 1
            if not living and not ended:
                c["no note"] += 1
            elif all((name, f) in why for f in living + ended):
                c["only copies"] += 1
            elif h.get("error") or not h.get("rows"):
                c["analysed"] += 1
                c["no claim to follow"] += 1
            else:
                c["analysed"] += 1
        out[run] = dict(c)
    n = json.loads((BASE / "study_held_out.json").read_text())["repositories_analysed"]
    assert sum(c["analysed"] for c in out.values()) == n, (out, n)
    return out


def funnel(folder: Path) -> None:
    S, log = stages(), json.loads((DATA_DIR / "sample" / "full_fresh_log.json").read_text())
    o = log["outcomes"]
    head = {"cohort": ("Cohort: a published list of repositories with a note", [("in the published list", 4466, ""), ("not in the calibration slice", 3966, "500 seen before the plan was fixed")]),
            "fresh": ("Fresh sample: found by search in December 2026", [("candidates, in a fixed order", log["candidates"], ""), ("looked at until the sample was full", log["looked_at"], ""),
                      ("fit the conditions", o["ok"], f"{o['no_usable_instruction_file']:,} without a usable note, {o['not_pushed_to_in_2026']} without a push in 2026, {sum(o.values()) - o['ok'] - o['no_usable_instruction_file'] - o['not_pushed_to_in_2026']} other")])}
    fig, axes = plt.subplots(1, 2, figsize=(16, 4.4))
    for ax, run in zip(axes, RUNS):
        s, (title, rows) = S[run], head[run]
        get = lambda k: s.get(k, 0)
        read = s["drawn"] - get("gone") - get("too large")
        have = read - get("no note")
        rows = rows + [("drawn for the study", s["drawn"], "" if run == "cohort" else f"{o['ok'] - s['drawn']} more than needed"), ("read", read, f"{get('gone')} gone, {get('too large')} took too long to clone"),
                       ("have a note, now or earlier", have, f"{get('no note')} without one of 200 bytes"), ("analysed", s["analysed"], f"{get('only copies')} whose notes are all copies"),
                       ("with claims to follow", s["analysed"] - get("no claim to follow"), f"{get('no claim to follow')} without")]
        top = rows[0][1]
        for i, (name, n, lost) in enumerate(rows):
            ax.barh(-i, n / top, color=STYLE["path"][0] if i >= len(rows) - 5 else "#a9b4c0", height=0.62)
            ax.text(-0.015, -i, name, ha="right", va="center", fontsize=9, color=INK)
            ax.text(n / top + 0.012, -i, f"{n:,}", ha="left", va="center", fontsize=9.5, color=INK, fontweight="bold")
            if lost:
                ax.text(1.17, -i, textwrap.fill(lost, 34), ha="left", va="center", fontsize=8, color=INK2)
        ax.text(1.17, 0.75, "left out at this step", fontsize=8, color=INK2, style="italic")
        ax.set_xlim(0, 1.12)
        ax.set_ylim(-len(rows) + 0.4, 1.1)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK, x=-0.02)
        ax.axis("off")
    notes = "   ".join(f"{'Cohort' if r == 'cohort' else 'Fresh sample'}: {S[r]['notes']:,} notes, {S[r].get('note mirror', 0) + S[r].get('note copy', 0):,} left out as copies ({S[r].get('note mirror', 0):,} inside a repository, {S[r].get('note copy', 0):,} across repositories)." for r in RUNS)
    fig.text(0.012, 0.0, notes, fontsize=8.5, color=INK2)
    fig.subplots_adjust(left=0.12, right=0.86, wspace=1.45)
    save(fig, folder, "01-funnel")
    print("funnel:", json.dumps(S))


# ---- 2: the kinds of claim

def examples() -> tuple[dict, Counter]:
    """Per type of claim: from the two packets, the claim both passes and the checker call true, in the repository with the most stars; at most 60 characters long."""
    stars = {m["full_name"].lower(): m.get("stars") or 0 for f in ("full_cohort", "full_fresh", "calibration_slice", "fresh_pilot") for m in map(json.loads, (DATA_DIR / "sample" / f"{f}.jsonl").read_text().splitlines())}
    best, n = {}, Counter()
    for p, (_, a, b, _) in PACKETS.items():
        who = [{r["item"]: label_of(r) for part in sheets(str(V / x))[::2] for r in part} for x in (a, b)]
        text = {d["item"]: d for part in ("claims", "still") for d in map(json.loads, (V / p / f"{part}.jsonl").read_text().splitlines())}
        for k in map(json.loads, (V / f"{p}-key.jsonl").read_text().splitlines()):
            i = k["item"]
            if i[0] not in "CS" or k["pipeline_verdict"] != "true" or any(w[i] != "true" for w in who) or len(text[i]["claim_text"]) > 60:
                continue
            t = (kind_of_key(k), k["subtype"] if k["ctype"] in ("path", "version") else k["ctype"])
            n[t] += 1
            best[t] = max(best.get(t, (-1, "", {})), (stars[k["repo"].lower()], f"{p}/{i}", text[i]), key=lambda x: x[:2])
    return {t: d for t, (_, _, d) in best.items()}, n


def taxonomy(folder: Path) -> None:
    n = defaultdict(Counter)
    for run in RUNS:
        for d in records(run):
            for r in (d.get("history") or {}).get("rows") or []:
                if r["group"] == "agent" and not r["truncated"]:
                    k = kind_of(r)
                    n[k][r["subtype"] if k != "command" else r["ctype"]] += 1
    ex, cand = examples()
    rows = [(k, t, words) for k in KINDS for t, words in TYPES[k].items()]
    fig, ax = plt.subplots(figsize=(13, 0.36 * (len(rows) + 6)))
    y = 0.0
    X = (0.0, 0.27, 0.31, 0.7)
    for x, h, ha in zip(X, ("type of claim", "claims", "a real one", "repository"), ("left", "right", "left", "left")):
        ax.text(x, 1, h, fontsize=8.5, color=INK2, style="italic", ha=ha, va="center")
    for k in KINDS:
        total = sum(n[k].values())
        ax.plot([0, 1], [y + 0.5, y + 0.5], color=GRID, linewidth=0.8)
        ax.plot([0.004], [y], marker=STYLE[k][2], color=STYLE[k][0], markersize=8)
        ax.text(0.02, y, f"{k.capitalize()} claims", fontsize=10.5, fontweight="bold", color=INK, va="center")
        ax.text(X[1], y, f"{total:,}", fontsize=10, fontweight="bold", color=INK, va="center", ha="right")
        y -= 1
        for t, words in TYPES[k].items():
            d = ex.get((k, t))
            ax.text(0.02, y, words, fontsize=9.5, color=INK, va="center")
            ax.text(X[1], y, f"{n[k][t]:,}", fontsize=9.5, color=INK, va="center", ha="right")
            ax.text(X[2], y, " ".join(d["claim_text"].replace("`", "").replace("*", "").strip("│├└─ ").split()) if d else "none in the packet", fontsize=9, color=INK if d else INK2, va="center", family="DejaVu Sans Mono" if d else None)
            ax.text(X[3], y, f"{d['repository']}, {Path(d['file']).name}" if d else "", fontsize=9, color=INK2, va="center")
            y -= 1
        rest = total - sum(n[k][t] for t in TYPES[k])
        ax.text(0.02, y, "all other types", fontsize=9.5, color=INK2, va="center")
        ax.text(X[1], y, f"{rest:,}", fontsize=9.5, color=INK2, va="center", ha="right")
        y -= 1.2
    ax.set_xlim(-0.005, 1.0)
    ax.set_ylim(y + 0.5, 1.6)
    ax.axis("off")
    fig.text(0.13, 0.08, "Claims in the instruction files of the held-out repositories, followed from the commit that wrote them.\nEach example is the true claim of its type from the most starred repository in the two packets of labelled claims.", fontsize=8.5, color=INK2)
    save(fig, folder, "02-kinds-of-claim")
    print("candidates for the examples:", {f"{k}/{t}": cand[(k, t)] for k, t, _ in rows})


# ---- 3: calibration

def calibration(folder: Path) -> None:
    c = json.loads((BASE / "calibration.json").read_text())
    F, x, b, m = c["published_full_cohort"], c["context_file"], c["bridge"], c["C_main_mode_at_snapshot"]["files_also_in_their_sample"]
    A, B, M = x["A_their_table_on_slice"], x["B_replication_mode"], b["4 main mode at the scan date, their files"]
    P, R, I = "#666666", STYLE["path"][0], STYLE["command"][0]
    names = [f"published, all {F['projects']:,} projects", f"published, the {A['projects']:,} projects of this study", "replication mode, the same projects", "main instrument, the same files"]
    share = M["corrected_in_the_breaking_commit"] / (M["corrected_in_the_breaking_commit"] + M["left_stale"])
    panels = [("Paths missing at the scan, %", [(100 * F["missing_rate"], [100 * v for v in F["missing_rate_ci"]]), (100 * A["missing_rate"], [100 * v for v in A["ci"]["missing_rate"]]), (100 * B["missing_rate"], [100 * v for v in B["ci"]["missing_rate"]]), (100 * m["false_of_checkable"], [100 * v for v in m["wilson"]])]),
              ("Broken paths per 100 claim-months", [(F["stale_per_100_claim_months"], None), (A["stale_per_100_claim_months"], A["ci"]["stale_per_100_claim_months"]), (B["stale_per_100_claim_months"], B["ci"]["stale_per_100_claim_months"]), (M["breaking_per_100_claim_months"], None)]),
              ("Of these fixed, in the same commit or later, %", [(100 * F["fixed_share"], None), (100 * A["fixed_share"], [100 * v for v in A["ci"]["fixed_share"]]), (100 * B["fixed_share"], [100 * v for v in B["ci"]["fixed_share"]]), None])]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 2.9), sharey=True)
    for ax, (title, pts) in zip(axes, panels):
        for i, (p, col, mk) in enumerate(zip(pts, (P, P, R, I), ("D", "D", "o", "s"))):
            if p is None:
                ax.text(0.03, -i, "not defined in the same way", transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK2, va="center")
                continue
            e, ci = p
            if ci:
                ax.plot(ci, [-i, -i], color=col, linewidth=1.8, solid_capstyle="round")
            ax.plot([e], [-i], marker=mk, color=col, markersize=7, markerfacecolor="white" if i == 0 else col, markeredgewidth=1.5)
            ax.annotate(f"{e:.1f}" if e > 3 or title.startswith("Paths") else f"{e:.2f}", (e, -i), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8.5, color=INK)
        ax.set_ylim(-3.5, 0.6)
        ax.set_xlim(left=0, right=ax.get_xlim()[1] * 1.05)
        clean(ax, title, "x")
    axes[0].set_yticks([-i for i in range(4)], names)
    L = x["claim_level"]
    fig.text(0.005, -0.06, f"Claim by claim: {L['in_both']:,} of the {L['their_claims']:,} published claims ({100 * L['share_of_theirs_reproduced']:.1f}%) were found again, and {L['same_outcome']:,} of these ({100 * L['same_outcome'] / L['in_both']:.1f}%) have the published outcome. "
             "Bars: 95% intervals, where the source gives one or the data allow one.\nThe main instrument leaves out what cannot be checked and follows claims that later left the note, so its values are not meant to be equal.", fontsize=8.5, color=INK2)
    save(fig, folder, "03-calibration", 1.0)


# ---- 11: validation

def settled(name: str) -> dict:
    """item -> true, false, real, not_real or unsettled, by the separate program (as in `ntr.settled`)."""
    f = DATA_DIR / "settle" / ("packet.out.jsonl" if name == "packet-v1" else f"{name}.out.jsonl")
    return {d["id"]: "not_real" if d["answer"] == "corrected" else d["answer"] for d in map(json.loads, f.read_text().splitlines())}


def validation(folder: Path) -> None:
    from .stats import wilson

    rows = [(f"{k}, called {v}", "C", k, v) for k in KINDS for v in ("true", "false")] + [(f"{k}, went stale", "E", k, None) for k in KINDS]
    cells = {}
    for p, (_, a, b, res) in PACKETS.items():
        key = {k["item"]: k for k in map(json.loads, (V / f"{p}-key.jsonl").read_text().splitlines())}
        who = {}
        for n, d in (("A", a), ("B", b), ("resolved", res)):
            c, e, s = sheets(str(V / d))
            who[n] = {r["item"]: label_of(r) for r in c + s} | {r["item"]: r["event"] for r in e}
        mech = settled(p)
        assert set(mech) == set(key), p
        for text, part, kind, v in rows:
            ii = [i for i, k in key.items() if i[0] == part and kind_of_key(k) == kind and k.get("pipeline_verdict") == v]
            want = v or "real"
            cells[p, text] = {n: (sum(w[i] == want for i in ii), len(ii)) for n, w in who.items()} | {"settled": Counter("same" if mech[i] == want else "open" if mech[i] == "unsettled" else "other" for i in ii)}
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.9), sharey=True, gridspec_kw={"width_ratios": [1, 1, 0.9]})
    y = [-i - (i >= 6) * 0.5 for i in range(len(rows))]
    for ax, (p, (name, *_)) in zip(axes, PACKETS.items()):
        for yy, (text, _, kind, _) in zip(y, rows):
            c, (col, _, m) = cells[p, text], STYLE[kind]
            k, n = c["resolved"]
            _, lo, hi = wilson(k, n)
            ax.plot([100 * lo, 100 * hi], [yy, yy], color=col, linewidth=1.8, solid_capstyle="round")
            ax.plot([100 * k / n], [yy], marker=m, color=col, markersize=7)
            for w, dy in (("A", 0.27), ("B", -0.27)):
                ax.text(100 * c[w][0] / n, yy + dy, w, fontsize=6.5, color=INK2, ha="center", va="center")
            ax.text(113, yy, f"{k}/{n}", fontsize=8.5, color=INK, va="center", ha="right")
        ax.set_xlim(0, 114)
        ax.set_xticks([0, 25, 50, 75, 100])
        clean(ax, f"Confirmed by the labels, {name}, %", "x")
    ax = axes[2]
    for yy, (text, _, kind, _) in zip(y, rows):
        s = cells["packet-v1", text]["settled"] + cells["packet-heldout-v1", text]["settled"]
        n, x0 = sum(s.values()), 0.0
        for part, face, hatch in (("same", STYLE[kind][0], None), ("other", INK, None), ("open", "white", "////")):
            w = 100 * s[part] / n
            ax.barh(yy, w, left=x0, height=0.56, facecolor=face, edgecolor="white" if part != "open" else AXIS, hatch=hatch, linewidth=1)
            x0 += w
        ax.text(102, yy, f"{s['same']} : {s['other']} : {s['open']}", fontsize=8.5, color=INK, va="center")
    ax.set_xlim(0, 128)
    ax.set_xticks([0, 25, 50, 75, 100])
    clean(ax, "The separate program, % (same : other : not settled)", "x")
    axes[0].set_yticks(y, [r[0] for r in rows])
    fig.legend(handles=[plt.Line2D([], [], color=INK2, marker="o", linewidth=1.8, label="resolved labels, 95% interval (A and B: the two passes)"), plt.Rectangle((0, 0), 1, 1, color=INK2, label="same answer as the checker"),
                        plt.Rectangle((0, 0), 1, 1, color=INK, label="other answer"), plt.Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=AXIS, hatch="////", label="not settled")], loc="upper left", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.005, 1.0))
    fig.text(0.005, -0.03, "All labels were made by language models. A verdict on a sentence that is no claim about the repository counts as not confirmed; most of the \"false\" verdicts that fail are of this sort.", fontsize=8.5, color=INK2)
    save(fig, folder, "11-validation", 0.94)


# ---- 12: one claim's life

def life() -> tuple[dict, dict, int]:
    """The confirmed event of the held-out packet in the repository with the most stars, among the claims that were repaired."""
    key = {k["item"]: k for k in map(json.loads, (V / "packet-heldout-v1-key.jsonl").read_text().splitlines())}
    real = [key[r["item"]] for r in csv.DictReader((V / "heldout-resolved" / "answers_events_resolved.csv").open()) if r["event"] == "real"]
    by, found = defaultdict(list), []
    for k in real:
        by[k["repo"].lower()].append(k)
    for run in RUNS:
        for f in (DATA_DIR / "stream" / run / "repos").glob("*.json.gz"):
            if ks := by.get(f.name[:-8].replace("__", "/", 1).lower()):
                d = json.load(gzip.open(f))
                for k in ks:
                    r = next((r for r in d["history"]["rows"] if r["group"] == "agent" and (r["target"], r["born_sha"], r["false_sha"]) == (k["target"], k["born_sha"], k["false_sha"])), None)
                    if r and r["repair"] in ("removed", "target_restored"):
                        found.append((d["meta"].get("stars") or 0, k["item"], r, d))
    _, item, r, d = max(found, key=lambda x: x[:2])
    return r | {"item": item}, d, len(found)


def timeline(folder: Path) -> None:
    r, d, n = life()
    h = d["history"]
    off, times = h["chain"]["offset"], h["chain"]["times"]
    at = lambda i: times[i - off]
    a, b, c = at(r["born_idx"]), at(r["false_idx"]), at(r["repair_idx"])
    note = next(f for f in h["files"] if f["group"] == "agent" and f["fid"] == r["fid"])
    lo, hi = a - 12 * 86400, c + 12 * 86400
    uses = [t for t in times if b <= t < c]
    fig, ax = plt.subplots(figsize=(12, 3.2))
    col = STYLE[kind_of(r)][0]
    ax.fill_between([day(a), day(b)], 0.9, 1.1, facecolor=col, edgecolor=col, linewidth=1.2)
    ax.fill_between([day(b), day(c)], 0.9, 1.1, facecolor="white", edgecolor=col, hatch="////", linewidth=1.2)
    ax.vlines([day(t) for t in times if lo <= t <= hi], 0.32, 0.5, color=AXIS, linewidth=0.8)
    ax.vlines([day(t) for t in uses], 0.32, 0.5, color=INK, linewidth=0.9)
    ax.vlines([day(at(i)) for i in note["version_idx"] if lo <= at(i) <= hi], -0.1, 0.12, color=col, linewidth=2)
    words = (r["false_subject"] or "").strip()
    how = "the note drops the line" if r["repair"] == "removed" else "the target is back"
    for t, text, ha, dx in ((a, "written: true", "right", -4), (b, f"goes stale after {r['event_days']:.0f} days" + (f"\n\"{textwrap.shorten(words, 60)}\"" if words else ""), "left", 4), (c, f"repaired after {r['repair_days']:.0f} more days:\n{how}", "left", 4)):
        ax.vlines([day(t)], -0.1, 1.42, color=INK2, linewidth=0.9, linestyle=":")
        ax.annotate(f"{day(t):%-d %b %Y}\n{text}", (day(t), 1.42), xytext=(dx, 2), textcoords="offset points", fontsize=8.8, color=INK, ha=ha, va="bottom")
    ax.set_yticks([1, 0.41, 0.01], ["the claim", f"commits ({len(uses)} while stale)", f"changes to {Path(r['file']).name}"])
    ax.set_xlim(day(lo), day(hi))
    ax.set_ylim(-0.2, 2.1)
    clean(ax, f"{d['meta']['full_name']}: \"{textwrap.shorten(r['ltext'].strip(), 90)}\"", "x")
    fig.text(0.005, -0.05, f"Rule for the choice: of the {n} events in the held-out packet that the labels confirm and that were repaired, the one in the repository with the most stars. Filled: true. Hatched: stale.", fontsize=8.5, color=INK2)
    save(fig, folder, "12-one-claim", 1.0)
    print("claim of figure 12:", r["item"], d["meta"]["full_name"], "of", n)


def main(argv: list[str]) -> None:
    folder = Path(argv[0])
    folder.mkdir(parents=True, exist_ok=True)
    for f in (funnel, taxonomy, calibration, validation, timeline):
        f(folder)
        print("made:", f.__name__, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
