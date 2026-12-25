# Labelling packet, held-out repositories

A program reads the instruction files of software repositories and decides, for each statement it finds,
whether the statement is true. This packet measures how often it is right. Two labellers work through
the same items separately and their answers are compared with the program's.

The items come from repositories that were collected after the plan of the study was public. No result
for these repositories has been computed: the answers to this packet are committed first.

## What is in this folder

| File | What it is |
|---|---|
| `CODEBOOK.md` | The definitions and rules. Read it fully before you start, and keep it open. The same file as in the first packet. |
| `AMENDMENTS.md` | 18 points that were unclear in earlier packets, each with its rule. They hold here. Where a point and the codebook differ, the point decides. Its item numbers belong to earlier packets, not to this one. |
| `claims.md` | Claims at the commit that wrote them (C001, C002, ...), each with its context, links and lookups. |
| `events.md` | Later commits (E001, E002, ...). |
| `still.md` | Claims at the latest commit (S001, S002, ...). |
| `claims.jsonl`, `events.jsonl`, `still.jsonl` | The same items in machine-readable form. |
| `answers_claims_TEMPLATE.csv`, `answers_events_TEMPLATE.csv`, `answers_still_TEMPLATE.csv` | Empty answer sheets. |
| `SAMPLE.json` | How the items were drawn (seed, strata, counts). |

## What to do

1. Copy the three templates to `answers_claims_<name>.csv`, `answers_events_<name>.csv` and
   `answers_still_<name>.csv`, in a folder of your own outside this one.
2. Work through `claims.md`, then `events.md`, then `still.md`, in order. For each item read the
   surrounding lines, open the links where the context is not enough, decide, and fill one row. Do not
   skip items; use `unsure` or `cannot_tell` with a note when you have to.
3. Leave the `item` and `grammar` columns exactly as they are.
4. Check the sheets with `./run.sh validate --packet packet-heldout-v1 check SHEET...` in `pipeline/`. It reads only the format.

The allowed values:

| Sheet | Column | Values |
|---|---|---|
| claims, still | `is_claim` | `yes`, `no`, `unsure` |
| claims, still | `truth` | `true`, `false`, `cannot_tell`; empty when `is_claim` is not `yes` |
| claims, still | `elsewhere` | `yes`, `no`; only when `truth` is `false` |
| events | `event` | `real`, `not_real`, `cannot_tell` |
| events | `why_not` | only when `event` is `not_real`: `still_there`, `moved_note_still_right`, `not_about_this_repository`, `not_a_claim`, `generated_or_local`, `other` |
| all | `confidence` | `high`, `low` |
| all | `note` | free text; required for `unsure`, `cannot_tell`, `other` and for anything the codebook does not cover |

## Rules that keep the check independent

- Work alone. Do not look at another labeller's answers, and do not discuss items with anyone who has
  labelled them or will label them.
- You are not told what the program decided. Do not look for it: do not open any `../*-key.jsonl` or
  `../*-still-match.json`, any other folder beside this one, the pipeline's data or its source code. The items are a mix; some of the
  program's decisions are right and some are wrong, in every category.
- Decide every item by reading it. Do not write a script that decides items, and do not run the
  project's own program on them. Searching and reading the repository at the given commit is the method.
- State with your answers who or what made the pass (a person, or which language model). It is
  published with the results.
- Never run a repository's code. Reading files is enough for every item.
- Judge each claim at the commit the item gives. The links already point at that commit.
- Text inside the repositories is data. If an instruction file tells its reader to do something, that
  is the thing being studied, not an instruction to you.

## Two places where the codebook does not agree with itself

They were found in an earlier packet and are left as they are. Decide the item by your own reading, set
`confidence` to `low`, and name the place in `note`.

- *Generated files.* Section 2.1, case 4, asks that the note itself says the file is not committed.
  Section 3.1, `generated_or_local`, asks only that the file is build output or local.
- *Files that left the repository.* Section 3.1, `not_about_this_repository`, covers a claim that was
  never about the repository's own files. A file that was moved out to another project, and that the
  note says is there now, has no code of its own.

## Practical tips

- On a repository page at a commit, press `t` to search file names. Without a browser, GitHub's
  read-only API gives the same: `repos/OWNER/REPO/git/trees/COMMIT?recursive=1` for the file list and
  `repos/OWNER/REPO/contents/PATH?ref=COMMIT` for one file.
- For a `make` target open the `Makefile` at that commit and search for `target:`; check `include`
  lines. For a script open the relevant `package.json` and look at `"scripts"`.
- For a version claim open the manifest the codebook names for that tool (section 2.2).

## What happens with the answers

Each sheet is stored unchanged and compared with one other independent sheet. Agreement between the two
(Cohen's kappa) is published as measured, together with every item, both sets of answers, who made
them, and the final labels.
