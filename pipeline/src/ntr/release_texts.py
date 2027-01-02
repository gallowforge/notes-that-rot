"""The texts of the public repository that are not part of the study: README, licences, citation, the note of the kit. Used by `ntr.study_record`."""

ADDRESS = "https://github.com/gallowforge/notes-that-rot"
PLAN = "https://github.com/gallowforge/notes-that-rot-protocol"
TITLE = "Notes that rot: how statements in the notes for coding agents go stale, and which rule catches them"
VERSION = "1.0"

README = """# Notes That Rot

Notes for coding agents (`AGENTS.md`, `CLAUDE.md` and the like) name file paths, commands and versions. A later commit can make such a statement false while it still stands in the notes: it is *stale*. We asked how often that happens, whether it is corrected, and which rule for checking would have caught it. For that, a program followed 234,222 statements in 3,575 public projects.

**Read the paper:** [short version, 6 pages](paper/notes-that-rot-short.pdf) · [full version, 24 pages](paper/notes-that-rot-full.pdf). {status_line}

## The answer

1. By our estimate {path} in 100 file paths and {version} in 100 versions that were true when written are stale a year later; statements of all dates are mixed, few could be followed for a full year, and by our labels paths could go stale more than twice as fast as counted. Within a year a later commit breaks about 10 in 100 paths and 36 in 100 versions; most of these are no longer wrong in the notes at the year's end. This estimate is not in the plan: it was added after the results were known.
2. The commit that breaks a path now mostly corrects it in the notes ({first} at the end of 2025, {last} at the end of 2026), but inside projects this rise is not shown for single direct commits or for paths written before October 2025, and it is smaller if later corrections count too. "Corrected" includes a line that the commit took out.
3. A check of a path after its file or the notes changed finds what a check every 7 days misses, for at most 2 more checks per 100 later commits: shown in one of two samples, and in both if each project counts equally. It misses nothing by construction, since "stale" means that this check fails. Only its price is a finding.

**The labels were made by language models, and no person checked any of them.** The two samples stand for no wider population. We count only what a program can look up: a command is looked up, not run, and advice in prose that goes out of date is not measured. We watched files, not agents: what a stale statement does to an agent's work was not measured here.

**Interest:** the author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used. The paper advises such a check for paths. That advice is inferred from the price of a check and was not tested.

## The plan came first

The plan was public before the first new project was opened: [notes-that-rot-protocol, version 1.2]({plan}/releases/tag/v1.2). `PROTOCOL.md` is the same text. `DEVIATIONS.md` says what went otherwise, and `results/held-out/JUDGED.md` puts each prediction beside its answer.

## Rebuild the PDFs

Needed: Linux on x86-64 with `git`, `bash`, `curl`, `tar`, `xz`, `python3` and [`uv`](https://docs.astral.sh/uv/). The first command fetches the pinned tools (Typst, Pandoc, Tectonic) and Python packages; it needs the network. Nothing after it does.

```
cd paper-kit
./paper setup
cd ..
python3 paper/make.py
cd paper-kit
./paper all ../paper/notes-that-rot-short --strict
./paper all ../paper/notes-that-rot-full --strict
cmp out/notes-that-rot-short/notes-that-rot-short.pdf ../paper/notes-that-rot-short.pdf
cmp out/notes-that-rot-full/notes-that-rot-full.pdf ../paper/notes-that-rot-full.pdf
```

`cmp` prints nothing: the files are the same, byte for byte. Each number of the paper comes from `results/` by way of `paper/src/analysis.py`.

## Compute the main numbers again

The records of the projects are four archives beside [release v{v}]({address}/releases/tag/v{v}), 96 MB in all. Put them into this folder. Only the download and `uv sync` need the network. The two computations use one processor and about 2 GB of memory; `ntr.study` ran 11 to 13 minutes on our machine.

```
sha256sum -c RECORDS.sha256
for f in records-*.tar; do tar -xf "$f"; done
cd pipeline
uv sync
uv run --offline python -m ntr.study cohort fresh --held-out
uv run --offline python -m ntr.afterwards cohort fresh --held-out
uv run --offline python -m ntr.same
uv run --offline python -m pytest -q
cd ..
python3 paper/make.py
python3 paper/test_paper.py
```

`ntr.study` computes the rates, the corrections and the price of each rule; `ntr.afterwards` what Figures 1 and 2 show. `ntr.same` compares both with the published results, number by number. `pytest` runs the tests of the programs. `test_paper.py` holds every sentence of the paper against a search for what would contradict it, and plants wrong results to see that the searches object.

## What is held back, and why

- **The text of the lines.** The records have each statement with its file, its line number, its commits and what became of it, but not the line of text around it, nor the message of the commit that broke it: some hold e-mail addresses. Where a statement itself holds an address or is a path in somebody's home folder, the address or the login name is masked. For the same reason the sheets with excerpts that the labellers saw are not here. Their notes quote a few words.
- So the hashes of the released records are not those of the frozen ones. `data/frozen/SHA256SUMS` has the frozen ones, and `SHA256SUMS.ots` beside it is the proof that this list existed before the results were computed.
- **One list of the first sample** (`full_cohort.jsonl`): it has fields from the package of Ghimire and Damian, which carries no licence. Its names are in `sample/full_cohort.txt`. For the same reason those fields are not in the records.
- `HELD-BACK.sha256` has the hash of every file that is held back.

**What you cannot do without them:** label the items again from this folder (each has its project, file and commit, so they can be read at GitHub as long as the project exists), run the second program (`pipeline/independent/`), or repeat the comparison with the true paths beside the broken ones (`ntr.placebo`), which needs the lines. The split by kind of commit cannot be computed again from the records either: it needs answers of GitHub about each commit, which are not in them. The collection itself would find other data today, because projects change and vanish.

## What is where

| Folder or file | What it is |
|---|---|
| `paper/` | Both versions, their source (`src/`), and `SENTENCES.md`: every sentence with the search for what contradicts it. `EDITS-AFTER-READERS.md`: each change after seven readings by language models. `LIMITS-OF-THE-SHORT-VERSION.md`: where each limit stands |
| `paper-kit/` | The program that sets the paper and checks it |
| `results/held-out/` | The planned results; `TABLES.md` has the tables |
| `results/afterwards/` | Analyses added after the results were known |
| `results/after-review-3/`, `LOOKS-AFTER-REVIEW-3.md` | Analyses that a review of the finished text asked for; their definitions, stamped before the numbers. The stamps: `data/stamps/looks/` |
| `results/recount/` | The second computation by another language model, with programs of its own |
| `results/seen/` | Results on the trial data |
| `forecast/`, `results/forecast/` | Questions to two readers, both language models, before the run; their two sheets, whose hashes were published with the plan; their score |
| `figures/results/` | The planned figures |
| `validation/` | The labels of each pass, how disagreements were resolved, the keys, the controls and the trials with planted answers |
| `pipeline/` | The programs, their rules (`GRAMMAR.md`) and tests |
| `DATA-DICTIONARY.md` | Every field of the records, and every rule needed to compute the main results with a program of your own |
| `CALIBRATION.md`, `PILOT.md` | What was measured before the plan was fixed |
| `RESPONSE-TO-*.md` | The answers to each review |
| `sample/` | The names of all projects drawn; for the second sample the list of candidates whose hash the plan names, and the decision on each one that was looked at |
| `SHA256SUMS` | The hash of every file here: `sha256sum -c SHA256SUMS` |

## Who, and which interest

By Ali Husain, [gallowforge.dev](https://gallowforge.dev/). The author set the goals and directed the study; language models wrote the programs and the text and made the labels. The paper says which model did what. The author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used.

Code: MIT (`LICENSE-CODE.txt`). Text, data and figures: CC BY 4.0. Parts by others: `LICENSE-TEXT.txt`. To cite: `CITATION.cff`.

Source commit of the study's own repository: `{commit}`.
"""

LICENCE_TEXT = """The text, data and figures of this repository are licensed under the Creative Commons Attribution 4.0 International licence (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/legalcode

The programs are under the MIT licence (LICENSE-CODE.txt): all .py and .sh files, and paper-kit/ but for the parts named below.

Parts by others:

- sample/calibration_slice.txt and sample/full_cohort.txt, and the fields about a project (scan time, language, stars, size) in records-calib.tar and records-cohort.tar, are derived from the dataset of Galster et al., A Dataset of Agentic AI Coding
Tool Configurations (https://doi.org/10.1145/3805760.3814922), under its CC BY 4.0 licence. We drew projects from it by lot and changed the format.
- paper-kit/fonts/: Geist, JetBrains Mono and Source Serif 4, under the SIL Open Font Licence 1.1; its text lies beside them.
- paper-kit/styles/ieee.csl: from the Citation Style Language project, under CC BY-SA 3.0.

The records name statements (paths, commands, versions), files, line numbers and commits of public projects at GitHub. The texts of those projects are not here and stay under the licences of their projects.
"""

KIT = """# The kit that sets the paper

It takes the text, the numbers and the figures of a paper and makes a PDF and a web page. Every number comes from the results file, and the build stops when the text and the data disagree. This is the copy that made the two PDFs of this repository; the main README says how to run it.

```
./paper setup                  fetch the pinned tools into .tools/ and .venv/ (the only step here that needs the network)
./paper all FOLDER --strict    run the analysis, check, build into out/
./paper check FOLDER           only the checks
./paper links FOLDER           open every cited link and note the day (needs the network)
```

The tools are pinned by SHA-256 in `tools.lock`, the Python packages in `uv.lock`. `kit/words/countries.txt` is a list of words: a paper that names one of them needs a reason.

Code: MIT (`../LICENSE-CODE.txt`). Typefaces: Geist, JetBrains Mono and Source Serif 4, SIL Open Font Licence (`fonts/`). Citation style: IEEE, from the Citation Style Language project, CC BY-SA 3.0.
"""

CITATION = """cff-version: 1.2.0
message: "If you use the data, the programs or the results, please cite the paper."
title: "{title}"
type: dataset
version: "{v}"
authors:
  - family-names: Husain
    given-names: Ali
    website: "https://gallowforge.dev/"
repository-code: "{address}"
license:
  - CC-BY-4.0
  - MIT
keywords: [coding agents, AGENTS.md, instruction files, outdated documentation, mining software repositories]
references:
  - type: generic
    title: "Notes That Rot: how claims in coding-agent instruction files go stale, and which invalidation policy catches them. Study protocol and analysis plan, version 1.2"
    authors:
      - family-names: Husain
        given-names: Ali
    year: 2026
    url: "{plan}/releases/tag/v1.2"
"""

ZENODO = {
    "title": TITLE, "upload_type": "publication", "publication_type": "preprint", "version": VERSION, "creators": [{"name": "Husain, Ali"}], "access_right": "open", "license": "cc-by-4.0",
    "description": "<p>Paper (short and full version), programs, labels, results and records of a study of how often file paths, commands and versions in the notes for coding agents go stale, and which rule for checking them catches it. A program followed 234,222 statements in 3,575 public projects. "
                   "The labels were made by language models, and no person checked any of them. Not peer reviewed. The code is under the MIT licence, the text and data under CC BY 4.0.</p>",
    "keywords": ["coding agents", "AGENTS.md", "outdated documentation", "mining software repositories", "survival analysis"],
    "related_identifiers": [{"identifier": f"{PLAN}/releases/tag/v1.2", "relation": "cites", "scheme": "url"}]}

IGNORE = """# made by the commands of the README
paper/notes-that-rot-*/data/
.venv/
__pycache__/
.pytest_cache/
paper-kit/.tools/
paper-kit/out/
records-*.tar
data/stream/
data/sample/
data/logs/
data/planted/
"""
