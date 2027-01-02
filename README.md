# Notes That Rot

Notes for coding agents (`AGENTS.md`, `CLAUDE.md` and the like) name file paths, commands and versions. A later commit can make such a statement false while it still stands in the notes: it is *stale*. We asked how often that happens, whether it is corrected, and which rule for checking would have caught it. For that, a program followed 234,222 statements in 3,575 public projects.

**Read the paper:** [short version, 6 pages](paper/notes-that-rot-short.pdf) · [full version, 24 pages](paper/notes-that-rot-full.pdf). Preprint, not peer reviewed.

## The answer

1. By our estimate 1 in 100 file paths and 9 in 100 versions that were true when written are stale a year later; statements of all dates are mixed, few could be followed for a full year, and by our labels paths could go stale more than twice as fast as counted. Within a year a later commit breaks about 10 in 100 paths and 36 in 100 versions; most of these are no longer wrong in the notes at the year's end. This estimate is not in the plan: it was added after the results were known.
2. The commit that breaks a path now mostly corrects it in the notes (38% at the end of 2025, 85% at the end of 2026), but inside projects this rise is not shown for single direct commits or for paths written before October 2025, and it is smaller if later corrections count too. "Corrected" includes a line that the commit took out.
3. A check of a path after its file or the notes changed finds what a check every 7 days misses, for at most 2 more checks per 100 later commits: shown in one of two samples, and in both if each project counts equally. It misses nothing by construction, since "stale" means that this check fails. Only its price is a finding.

**The labels were made by language models, and no person checked any of them.** The two samples stand for no wider population. We count only what a program can look up: a command is looked up, not run, and advice in prose that goes out of date is not measured. We watched files, not agents: what a stale statement does to an agent's work was not measured here.

**Interest:** the author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used. The paper advises such a check for paths. That advice is inferred from the price of a check and was not tested.

## The plan came first

The plan was public before the first new project was opened: [notes-that-rot-protocol, version 1.2](https://github.com/gallowforge/notes-that-rot-protocol/releases/tag/v1.2). `PROTOCOL.md` is the same text. `DEVIATIONS.md` says what went otherwise, and `results/held-out/JUDGED.md` puts each prediction beside its answer.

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

The records of the projects are four archives beside [release v1.0](https://github.com/gallowforge/notes-that-rot/releases/tag/v1.0), 96 MB in all. Put them into this folder. Only the download and `uv sync` need the network. The two computations use one processor and about 2 GB of memory; `ntr.study` ran 11 to 13 minutes on our machine.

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

Source commit of the study's own repository: `7657c20f852750c15b037039cb09983958b5ad86`.
