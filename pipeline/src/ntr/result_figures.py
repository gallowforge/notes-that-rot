"""The figures of the results (PROTOCOL.md, section 9), from the result files alone. Colour, line style and marker each tell the kinds of claim apart.

    python -m ntr.result_figures RUN [--held-out] FOLDER

Every panel carries its exact counts. The figure of all choices (number 13) is made by `ntr.sensitivity`.
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patheffects import withStroke

from .numbers import KIND
from .paths import DATA_DIR
from .power_figure import AXIS, GRID, INK, INK2, STYLE

KINDS = tuple(STYLE)
WAYS = (("", "by use"), ("_repository_weighted", "by repository"))
POLICIES = {"never": "never", "check-at-use": "at every use", "trigger+check": "after any change", "trigger-struct+check": "after a structural change", "ttl-7d": "7 days", "ttl-30d": "30 days", "ttl-90d": "90 days",
            "every-10-commits": "10 commits", "every-50-commits": "50 commits", "every-200-commits": "200 commits"}
FLAGS = {"age>7d": "older than 7 days", "age>30d": "30 days", "age>90d": "90 days", "age>180d": "180 days", "touched": "any touch", "touched-struct": "structural touch"}


def clean(ax, title: str, grid: str = "both") -> None:
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8.5, colors=INK2, length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)


def bar(ax, x: float, d: dict, k: str, scale: float = 1, filled: bool = True, up: bool = True) -> None:
    c, _, m = STYLE[k]
    lo, hi = (scale * v for v in d["ci"])
    e = scale * d.get("est", d.get("hr", 0))
    ax.plot(*(([x, x], [lo, hi]) if up else ([lo, hi], [x, x])), color=c, linewidth=1.8, solid_capstyle="round")
    ax.plot(*(([x], [e]) if up else ([e], [x])), marker=m, color=c, markersize=7, markerfacecolor=c if filled else "white", markeredgewidth=1.5)


def place(ax, points: list[tuple[float, float, str]], others: list[tuple[float, float]] = ()) -> None:
    """A name beside every point, moved away from the markers and from other names; a thin line leads back when it had to go far."""
    fig = ax.figure
    draw = fig.canvas.get_renderer()
    at = [ax.transData.transform((x, y)) for x, y, _ in points]
    u = fig.dpi / 72
    taken = [(px - 6 * u, py - 6 * u, px + 6 * u, py + 6 * u) for px, py in [*at, *(ax.transData.transform(q) for q in others)]]
    frame = ax.get_window_extent()
    for (x, y, text), (px, py) in sorted(zip(points, at), key=lambda t: (-t[1][1], t[1][0])):
        t = ax.text(x, y, text, fontsize=7.8)
        b = t.get_window_extent(draw)
        w, h = b.width, b.height
        t.remove()
        best = None
        for dist in (9, 16, 24, 34, 46, 60, 76, 94, 114):
            for dx, dy in ((1, 0), (1, 0.6), (0, 1), (1, -0.6), (-1, 0), (-1, 0.6), (0, -1), (-1, -0.6)):
                cx, cy = px + dx * (dist * u + w / 2) if dx else px, py + dy * (dist * u + h / 2)
                box = (cx - w / 2 - u, cy - h / 2 - u, cx + w / 2 + u, cy + h / 2 + u)
                if box[0] < frame.x0 or box[1] < frame.y0 + 2 * u or box[2] > frame.x1 + 30 * u or box[3] > frame.y1:
                    continue
                if not any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in taken):
                    best = (cx, cy, box, dist)
                    break
            if best:
                break
        if not best:
            raise SystemExit(f"no room for the name {text}")
        cx, cy, box, dist = best
        taken.append(box)
        ax.annotate(text, (x, y), xytext=((cx - px) / u, (cy - py) / u), textcoords="offset points", ha="center", va="center", fontsize=7.8, color=INK,
                    arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.7, "shrinkA": 1, "shrinkB": 4} if dist > 16 else None,
                    path_effects=[withStroke(linewidth=2.5, foreground="white")])


def save(fig, folder: Path, name: str, top: float | None = None) -> None:
    if top is not None:
        fig.tight_layout(rect=(0, 0, 1, top), w_pad=2)
    for ext in ("png", "svg"):
        fig.savefig(folder / f"{name}.{ext}", dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def kinds_legend(fig, extra: list = ()) -> None:
    H = [plt.Line2D([], [], color=c, marker=m, linestyle=ls, linewidth=1.6, markersize=6, label=f"{k} claims") for k, (c, ls, m) in STYLE.items()]
    fig.legend(handles=H + list(extra), loc="upper left", ncol=6, frameon=False, fontsize=9, bbox_to_anchor=(0.005, 1.0))


def prevalence(S: dict, folder: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.1))
    for i, k in enumerate(KINDS):
        raw = S["head"][f"agent/{k}"]["flagged_false_of_checkable"]
        bar(ax, -i, S["cross_section_corrected"][k], k, 100, up=False)
        ax.plot([100 * raw["est"]], [-i - 0.24], marker="|", color=INK2, markersize=10, markeredgewidth=1.6)
    ax.set_yticks([-i for i in range(3)], [f"{KIND[k]}\n{int(S['head'][f'agent/{k}']['flagged_false_of_checkable']['den']):,} claims" for k in KINDS])
    ax.set_ylim(-2.6, 0.5)
    ax.set_xlim(left=0)
    clean(ax, "Claims that are false at the latest commit, %", "x")
    fig.legend(handles=[plt.Line2D([], [], color=INK2, marker="o", linewidth=1.8, label="corrected with the labels, 95% interval"), plt.Line2D([], [], color=INK2, marker="|", linestyle="", markersize=10, markeredgewidth=1.6, label="raw reading of the checker")],
               loc="lower left", bbox_to_anchor=(0.1, -0.09), ncol=2, frameon=False, fontsize=8.5)
    save(fig, folder, "04-false-at-the-latest-commit", 1.0)


def decay(S: dict, folder: Path) -> None:
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(13.5, 4.2))
    days = [0, 30, 90, 180, 365]
    for i, k in enumerate(KINDS):
        d, (col, ls, m) = S["decay"][f"agent/{k}"], STYLE[k]
        for ax, what in ((a, "cif_event"), (b, "cif_competing")):
            x = [z["day"] for z in d[what]]
            ax.plot([0, *(z + 5 * (i - 1) for z in x)], [0, *(100 * z["est"] for z in d[what])], color=col, linestyle=ls, linewidth=1.4)
            for z in d[what]:
                bar(ax, z["day"] + 5 * (i - 1), z, k, 100)
        q = {n: z["stale_per_100_claim_months"] for n, z in S["period"][f"agent/{k}"]["by_quarter"].items() if "earlier" not in n and z["stale_per_100_claim_months"].get("ci")}
        c.plot([j + 0.07 * (i - 1) for j, _ in enumerate(q)], [z["est"] for z in q.values()], color=col, linestyle=ls, linewidth=1.4)
        for j, z in enumerate(q.values()):
            bar(c, j + 0.07 * (i - 1), z, k)
        names = list(q)
    for ax in (a, b):
        ax.set_xticks(days)
        ax.set_xlabel("days since the claim was written", fontsize=8.5, color=INK2)
        ax.set_ylim(bottom=0)
    c.set_xticks(range(len(names)), [f"{n[4:]}\n{n[:4]}" for n in names])
    c.set_yscale("log")
    t = [x for x in (0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30) if c.get_ylim()[0] <= x <= c.get_ylim()[1]]
    c.set_yticks(t, [f"{x:g}" for x in t])
    c.minorticks_off()
    n = "; ".join(f"{KIND[k]} {S['decay'][f'agent/{k}']['claims']:,} ({S['decay'][f'agent/{k}']['became_false']:,} stale)" for k in KINDS)
    clean(a, "Gone stale, %")
    clean(b, "Removed while still true, %")
    clean(c, "Gone stale per 100 claim-months (log scale)")
    kinds_legend(fig)
    fig.text(0.005, -0.03, f"Claims that were true when written: {n}. Bars: 95% intervals over repositories.", fontsize=8.5, color=INK2)
    save(fig, folder, "05-going-stale", 0.93)


def ratios(S: dict, folder: Path) -> None:
    rows = [("Going stale: command against path", "kinds", "command", "command"), ("Going stale: version against path", "kinds", "version", "version"),
            *((f"Going stale: README etc. against notes, {k}", f"group/{k}", None, k) for k in KINDS), *((f"Going stale: first 30 days against 31 to 180, {k}", f"early/{k}", None, k) for k in KINDS),
            *((f"Going stale: per quarter, {k}", f"trend/{k}", None, k) for k in KINDS), ("Repair: command against path", "repair_kinds", "command", "command"), ("Repair: version against path", "repair_kinds", "version", "version")]
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    y, names = 0.0, []
    for text, model, var, k in rows:
        for inside in (False, True):
            m = S["models"].get(model + (", inside repositories" if inside else "")) or {}
            h = m.get("hazard_ratio") or {}
            x = (h.get(var) if var else next(iter(h.values()), None)) if m.get("fitted") else None
            if x:
                bar(ax, y - (0.32 if inside else 0), x, k, filled=not inside, up=False)
        m = S["models"].get(model) or {}
        names.append((y - 0.16, f"{text}  ({m.get('events') or 0:,} events{'' if m.get('fitted') else ', not fitted'})"))
        y -= 1
    ax.axvline(1, color=INK, linewidth=1, linestyle=":")
    ax.set_xscale("log")
    t = [x for x in (0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50) if ax.get_xlim()[0] <= x <= ax.get_xlim()[1]]
    ax.set_xticks(t, [f"{x:g}" for x in t])
    ax.minorticks_off()
    ax.set_yticks([p for p, _ in names], [n for _, n in names])
    clean(ax, "Hazard ratio, 95% interval as fitted (log scale)", "x")
    kinds_legend(fig, [plt.Line2D([], [], color=INK2, marker="o", markerfacecolor="white", linestyle="", label="hollow: inside repositories")])
    save(fig, folder, "07-hazard-ratios", 0.95)


def correction(S: dict, folder: Path) -> None:
    fig, axes = plt.subplots(1, 4, figsize=(14.5, 4), gridspec_kw={"width_ratios": [1, 1, 1, 1.25]})
    for ax, k in zip(axes, KINDS):
        q = {n: z for n, z in S["breaking_changes"][f"agent/{k}"]["by_quarter"].items() if "earlier" not in n}
        n = [z["breaking_changes"] for z in q.values()]
        fixed = [z["corrected_in_the_same_commit"] for z in q.values()]
        # changes in whose commit the note itself ended are in neither part and not in the total
        left = [z["breaking_changes"] - z["corrected_in_the_same_commit"] for z in q.values()]
        x = range(len(q))
        ax.bar(x, fixed, color=STYLE[k][0], width=0.72, edgecolor="white", linewidth=1.5)
        ax.bar(x, left, bottom=fixed, color="white", edgecolor=STYLE[k][0], hatch="////", width=0.72, linewidth=1.2)
        for i, (a, b) in enumerate(zip(fixed, n)):
            ax.text(i, b, f"{100 * a / b:.0f}%" if b else "", ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.set_xticks(list(x), [f"{a[4:]}\n{a[:4]}" for a in q])
        clean(ax, f"Breaking changes to {k} claims", "y")
    ax = axes[3]
    for i, k in enumerate(KINDS):
        r, (col, ls, _) = S["repair"][f"agent/{k}"], STYLE[k]
        z = [p for p in r.get("still_unrepaired_after") or [] if p["est"] is not None]
        ax.plot([0, *(p["day"] for p in z)], [100, *(100 * p["est"] for p in z)], color=col, linestyle=ls, linewidth=1.6, marker=STYLE[k][2], markersize=6)
    ax.set_xticks([0, 30, 90, 180, 365])
    ax.set_ylim(0, 103)
    ax.set_xlabel("days since the claim went stale", fontsize=8.5, color=INK2)
    clean(ax, "Stale claims not yet repaired, %")
    kinds_legend(fig, [plt.Rectangle((0, 0), 1, 1, color=INK2, label="corrected in the same commit (share above the bar)"), plt.Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=INK2, hatch="////", label="left stale")])
    fig.text(0.005, -0.03, "Stale claims followed for repair: " + "; ".join(f"{KIND[k]} {S['repair'][f'agent/{k}']['events']:,}" for k in KINDS) + ".", fontsize=8.5, color=INK2)
    save(fig, folder, "08-corrected-and-repaired", 0.92)


def frontier(S: dict, folder: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(14, 8.4))
    names = []
    for col, k in enumerate(KINDS):
        t = S["replay"][f"commits/agent/{k}"]
        for line, (w, words) in enumerate(WAYS):
            ax, (c, _, m) = axes[line, col], STYLE[k]
            P = {n: (t["policies"][n]["checks_per_use" + w]["est"], t["policies"][n]["missed_per_1000_uses" + w]["est"]) for n in POLICIES}
            for group, ls in ((("ttl-7d", "ttl-30d", "ttl-90d"), "-"), (("every-10-commits", "every-50-commits", "every-200-commits"), ":")):
                ax.plot([P[n][0] for n in group], [P[n][1] for n in group], color=INK2, linewidth=1, linestyle=ls, zorder=1)
            for n, (x, y) in P.items():
                ax.plot([x], [y], marker=m, color=c, markersize=7, markerfacecolor="white" if n.startswith("trigger") else c, markeredgewidth=1.6, clip_on=False, zorder=3)
            ax.set_xscale("symlog", linthresh=0.001, linscale=0.35)
            ax.set_xticks([0, 0.001, 0.01, 0.1, 1], ["0", "0.001", "0.01", "0.1", "1"])
            ax.minorticks_off()
            ax.set_xlim(-0.0003, 1.6)
            ax.set_ylim(0, 1.1 * max(y for _, y in P.values()))
            names.append((ax, [(x, y, POLICIES[n]) for n, (x, y) in P.items()]))
            if line:
                ax.set_xlabel("checks per use", fontsize=8.5, color=INK2)
            if not col:
                ax.set_ylabel(f"{words}\nstale uses not caught, per 1,000 uses", fontsize=8.5, color=INK2)
            clean(ax, f"{k.capitalize()} claims" + (f" ({t['uses']:,} uses, {t['stale_uses']:,} of a stale claim)" if not line else ""))
    fig.legend(handles=[plt.Line2D([], [], color=INK2, linestyle="-", linewidth=1, label="every so many days (time-to-live)"), plt.Line2D([], [], color=INK2, linestyle=":", linewidth=1, label="every so many commits"),
                        plt.Line2D([], [], color=INK2, marker="o", markerfacecolor="white", linestyle="", label="hollow: only after a change to a file the claim depends on")], loc="upper left", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.005, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.955), w_pad=2)
    for ax, points in names:
        place(ax, points)
    save(fig, folder, "09-policies-that-check")


def flags(S: dict, folder: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.5), sharey=True)
    names = []
    for ax, k in zip(axes, KINDS):
        c, _, m = STYLE[k]
        t = S["replay"][f"commits/agent/{k}"]["policies"]
        for w, words in WAYS:
            P = {n: (100 * t[n]["false_alarm_rate" + w]["est"], 100 * t[n]["recall" + w]["est"]) for n in FLAGS}
            ages = [n for n in FLAGS if n.startswith("age")]
            ax.plot([P[n][0] for n in ages], [P[n][1] for n in ages], color=c if not w else INK2, linewidth=1, linestyle="-" if not w else ":", zorder=1)
            for n, (x, y) in P.items():
                ax.plot([x], [y], marker=m, color=c, markersize=7, markerfacecolor="white" if w else c, markeredgewidth=1.6, zorder=3)
        ax.set_xlim(0, 104)
        ax.set_ylim(0, 108)
        at = lambda w: {n: (100 * t[n]["false_alarm_rate" + w]["est"], 100 * t[n]["recall" + w]["est"]) for n in FLAGS}
        names.append((ax, [(*q, FLAGS[n]) for n, q in at("").items()], list(at("_repository_weighted").values())))
        ax.set_xlabel("false alarms, % of the uses of a claim that is right", fontsize=8.5, color=INK2)
        clean(ax, f"{k.capitalize()} claims")
    axes[0].set_ylabel("stale uses caught, %", fontsize=8.5, color=INK2)
    fig.legend(handles=[plt.Line2D([], [], color=INK2, marker="o", linestyle="-", label="by use"), plt.Line2D([], [], color=INK2, marker="o", markerfacecolor="white", linestyle=":", label="by repository")], loc="upper left", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.005, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=2)
    for ax, points, others in names:
        place(ax, points, others)
    save(fig, folder, "10-policies-without-a-check")


def main(argv: list[str]) -> None:
    run, out = (a for a in argv if not a.startswith("--"))
    S = json.loads((DATA_DIR / "stream" / run / f"study{'_held_out' if '--held-out' in argv else ''}.json").read_text())
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    for f in (prevalence, decay, ratios, correction, frontier, flags):
        f(S, folder)
        print("made:", f.__name__)


if __name__ == "__main__":
    main(sys.argv[1:])
