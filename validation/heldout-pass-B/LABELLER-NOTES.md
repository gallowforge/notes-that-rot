# Note on the labelling pass p2

- Labeller: a language model, Claude Opus 5.6 (model ID `claude-opus-5-6`), run as an agent in Claude Code. No person took part in the decisions.
- Date: 2026-12-25.
- Sheets: `answers_claims_p2.csv` (120), `answers_events_p2.csv` (60), `answers_still_p2.csv` (100).

## How I worked

- I read README.md, CODEBOOK.md and AMENDMENTS.md first, then worked in order: claims, events, still, in batches of about 12 to 18 items.
- For every item I read the lines around it and looked at the file list of the repository at the stated commit. Where needed I read further parts of the note, the manifest, the Makefile or neighbouring files. For events I looked at the state before and after the commit, and at the note after it.
- Source: GitHub's API, GET requests only, 727 in total. The answers are kept in `cache/`.
- Small scripts in `tools/` fetch and show evidence, write the rows I decided, and check the form. No script decided an item or suggested an answer.
- No repository was cloned and no repository code was run. I opened no key, no answers of others and no pipeline code.
- The work was one long session. Its earlier part was condensed to a written summary once, during the still sheet: S044 to S077 were viewed before that point and written after it, from the decisions noted in the summary, with new lookups for S066, S068, S071 and S076.
- After the first pass I changed the confidence of E060 (high to low) to match S022, the same case. S076 went from low to high within its own batch, because the note itself names the parent folder. The row of C073 was rewritten once to repair its columns. No other row was changed after it was written.

## Unclear places in the codebook

The two contradictions the README names:

1. Generated files (2.1 case 4 against 3.1 `generated_or_local`): C037, C083, C088. Read as no claim, confidence low. S032 is the reverse case: probably written at run time, but listed by the note among the files to edit; read as a claim.
2. Files that left the repository (3.1): no item needed this rule in its pure form.

Not covered, or covered in two ways:

3. Short references: names without an extension, bare file names, paths relative to a language package or source root (C007, C008, C015, C045, C063, S007, S010, S016, S023, S045). I read them as claims, and as true when the file is under a parent the note sets up. Confidence is high when the note names that parent, low when it is only implied. Under a literal reading of 2.2 some of these would be false.
4. The note is not in the repository at the stated commit (C073): unsure.
5. A commit that moves the note itself (E030). "The note still says it" needs a rule for a note at a new path.
6. Text the program cut wrongly or took from a description (C025, C059, C078, C080, C102, C109, C120). I judged what the text says, not the fragment. The codebook does not say which of the two counts.
7. A pinned version below a stated minimum (C032). The `cannot_tell` rule speaks of a lower minimum, not of a lower pin.
8. The version from which a feature exists, against a requirement (C036, C082, C111, C114). 2.1 case 7 fits, but the wording is often close to a requirement.
9. "For example" and "Examples:" in front of concrete paths (C069, S004, S012, S043). Amendment 9 depends on whether "any file of the kind would do", which is a matter of reading. S053 is the same question for a tree without the word example.
10. Notes written for other projects: adapters, templates, and lines addressed to projects made from the template (C023, S022, E060). 2.1 case 8 covers another project, but not a template repository that is also an instance of itself.
11. Synthetic test repositories inside a repository (C034, S050, S052). It is open whether "this repository" is the outer one or the test one.
12. Conditional statements, "if available" and "when that file exists" (C023, C070, C083).
13. Amendment 18 speaks of a folder that is called a leftover and whose use is forbidden. I applied it also to a single file called "legacy and unused" (S036).
14. A general disclaimer at the top of a note ("references below are historical") against a line that still gives an instruction (S079). Read as no claim, confidence low.
15. `elsewhere` when a file of the same name exists but is a different document (S042). I answered no.
16. A tool run through a package manager, such as `pnpm turbo` (C048): an installed tool and not a script. Read under 2.1 case 6.
17. A command in a section that names no working directory, in a repository with several manifests (C104).
