#!/usr/bin/env python3
"""Builds both versions of the paper from paper/src: python3 paper/make.py
Then, from the folder of the paper kit: ./paper all PATH/paper/notes-that-rot-short --strict     (and notes-that-rot-full)
One text per version, one analysis, one list of references. The numbers come from the committed result files. In the text:
    <<95>> <<2026>>          a number that is part of a name or a choice of the plan (NAMES)
    <<verdict:H3a>>          the answer of the plan's own program (results/held-out/judged.json)
    <<judged>> <<choices>>   tables that a program fills from the results, in the plan's own words"""
import json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, ROOT = HERE / "src", HERE.parent
sys.path.insert(0, str(SRC))
VERSIONS = {"short": "notes-that-rot-short", "full": "notes-that-rot-full"}
DATA = {"study": "results/held-out/study.json", "verdicts": "results/held-out/verdicts.json", "judged": "results/held-out/judged.json", "sensitivity": "results/held-out/sensitivity.json", "robust": "results/held-out/robust.json",
        "named": "results/held-out/named.json", "controls": "results/held-out/controls.json", "period": "results/held-out/period.json", "hundred": "results/afterwards/hundred.json", "rise": "results/afterwards/rise.json", "taken-out": "results/afterwards/taken-out.json",
        "groups": "results/afterwards/groups.json", "graces": "results/afterwards/graces.json", "counts": "results/afterwards/counts.json", "draws": "results/afterwards/draws.json", "recount": "results/recount/compare.json", "same-files": "results/recount/same-files.json", "forecast": "results/forecast/held-out.json", "labels-held-out": "validation/packet-heldout-v1-results.json", "labels-first": "validation/packet-v1-results.json",
        "labels-docs": "validation/packet-docs-v1-results.json", "settled": "validation/settled/results-held-out.json",
        "placebo": "results/after-review-3/placebo.json", "merge-style": "results/after-review-3/merge-style.json", "scales": "results/after-review-3/scales.json", "similar-commits": "results/after-review-3/similar-commits.json", "corrections": "results/after-review-3/corrections.json", "repairs": "results/after-review-3/repairs.json", "repaired-main": "results/after-review-3/repaired-main.json", "small": "results/after-review-3/small.json", "counts3": "results/after-review-3/counts.json"}
t = lambda text, reason: f'[{text}]{{.typed reason="{reason}"}}'
NAMES = {}
STATUS = (SRC / "status.txt").read_text().strip()                              # the one switch for the line on every page and figure of both versions


def main():
    import tables
    NAMES.update(tables.NAMES)
    bib = re.split(r"(?=^@)", (SRC / "references.bib").read_text(), flags=re.M)
    for version, name in VERSIONS.items():
        if not (SRC / f"{version}.md").exists():
            continue
        d = HERE / name
        d.mkdir(exist_ok=True)
        text = (SRC / f"{version}.md").read_text()
        text = re.sub(r"<<table:(\w+)>>", lambda m: getattr(tables, m[1])(ROOT), text)
        text = re.sub(r"<<verdict:([^>]+)>>", lambda m: tables.verdict(ROOT, m[1]), text)
        text = re.sub(r"<<([^<>]+)>>", lambda m: NAMES[m[1]] if m[1] in NAMES else t(*m[1].split("|")), text)
        text = re.sub(r"\{\{([\w.]+):full\}\}", r"{{\1}} ({{\1:ci}})", text)      # the text says once that brackets hold 95% intervals
        (d / "paper.md").write_text(text)
        toml, n = re.subn(r'(?m)^status = "[^"]*"$', f'status = "{STATUS}"', (SRC / f"{version}.toml").read_text())
        assert n == 1, version
        (d / "paper.toml").write_text(toml)
        cited = set(re.findall(r"@([a-z][A-Za-z0-9]+)", text))
        (d / "references.bib").write_text("".join(e for e in bib if e.startswith("@") and re.match(r"@\w+\{([^,]+),", e)[1] in cited))
        for f in ("analysis.py", "hundred_and_rise.py"):
            shutil.copy(SRC / f, d / f)
        want = {"data": {f"{k}.json": ROOT / v for k, v in DATA.items()}, "figures": {f: SRC / "figures" / f for f in re.findall(r"\]\(figures/([\w-]+\.toml)\)", text)}}
        for sub, files in want.items():
            (d / sub).mkdir(exist_ok=True)
            for old in (d / sub).iterdir():
                if old.name not in files:
                    old.unlink()                                    # written by this program only
            for n, f in files.items():
                shutil.copy(f, d / sub / n)
        if version == "short":                                                # the main figure stands in one column beside the first section, which tells what its note leaves out
            f = d / "figures/hundred.toml"
            x = f.read_text().replace('print = "page"', 'print = "column"')
            for old, new in ((r'What became of 100 statements that were true when they were written in a notes file for a coding agent', "What became of 100 statements that were true when written"),
                             (r' A program found the changes; [^"]*?for commands\.', ""), (r" Added after the results were known; not in the plan, no verdict\..*?Squares are rounded\.", " Added after the results were known."),
                             (r" Still stale: a later commit[^.]*\.", "")):
                x, n = re.subn(old, new, x)
                assert n == 1, old
            f.write_text(x)
        print(d)


if __name__ == "__main__":
    main()
