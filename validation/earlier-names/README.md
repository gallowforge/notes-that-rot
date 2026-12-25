# Notes that began under another name

The study follows a note back through renames. This folder lists the notes that had a name that is no instruction file's when claims were written in them: 74 in the 4,000 held-out repositories, 19 in the data seen before.
Why this matters and what was done about it is in `DEVIATIONS.md`, 25 December 2026.

- `counts.json`: the counts for each set (`cohort` and `fresh` are the held-out ones, `calib` and `fresh215` those seen before).
- `notes.json`: set, repository, then `notes`: the note and the index of the first commit under the name of an instruction file; `window`: the index of the commit from which README and CONTRIBUTING should count, where it is another than in the records.

Made by `review-2-prep/earlier_names.py`: GitHub was asked whether each note stands under its present name at the commit of its first claim, and where it does not, the names were read from a new clone by the study's own code.
The program reads which claims exist and when they were written. It reads no verdict.

A note without any claim is not looked at. Where such a note is the first of its repository and had another name, the window of README and CONTRIBUTING is not corrected.
