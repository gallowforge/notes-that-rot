# Codebook: what did this commit do about the statement?

Read this file fully before you start, and keep it open.

## 1. What is being judged

A *notes file* (`AGENTS.md`, `CLAUDE.md`, ...) tells a coding agent about a software project. Each item is one **statement** in such a file: *a file or folder exists at this path*. The statement stood in the notes before one commit, and that commit took
this wording out of the notes or changed it. You see the notes before and after, and what the commit did to the files of the project.

The question is only about that commit:

> What did this commit do about the statement?

## 2. The answers

| `answer` | Meaning |
|---|---|
| `put_right` | The commit made the statement wrong, and the same commit took care of it in the notes: they now name the right place, or no longer say it, because of that change to the project. |
| `still_wrong` | The commit made the statement wrong, and the notes still say something wrong about the same thing in other words: a new path that does not exist either, or the old one in another form. |
| `other_reason` | The line left the notes for another reason than that the thing went away. Either the thing is still there where the notes said, or the thing went but the notes were cut, replaced or rearranged without any sign that it had to do with this. |
| `cannot_tell` | The material does not decide it. Say in `note` what is missing. |

## 3. The order of decisions

Take the first step that applies.

1. **Is the thing still there** after the commit, at the place where the notes said it is? Look in the list of files. Read the path as the notes mean it: from the root of the project, from the folder of the notes file, or from the folder that the text around it names. A folder exists if a file lies in it.
   If it is still there: `other_reason`.
2. **Do the notes after the commit still say something about the same thing, and is it wrong?** Search the notes after the commit for the last part of the path and for what the text around it said. If the new wording names a place that does not exist: `still_wrong`. If the notes still hold the same path at another line and mean the same thing:
   `still_wrong`.
3. **Do the notes now name the right place** of the same thing, or of what took its place (a renamed, moved, merged, split or rewritten successor)? `put_right`.
4. **Was the statement taken out together with the thing?** Any one of these is enough for `put_right`:
   - the edit of the notes takes out or changes the words about what this commit removed, moved or renamed, and leaves the rest of that part standing;
   - several statements about things that this commit removed left the notes, and those near them about things that stayed are still there;
   - a whole section about the thing left, and the commit removed what the section was about;
   - the new notes, even if written anew as a whole, describe the state of the project after the change (for example the new layout of the folders);
   - the message of the commit says that the notes were brought up to date with this change.
5. **Otherwise** `other_reason`: the notes were cut down, replaced or rearranged as a whole or in large part, statements about things that stayed left them as well, and nothing shows that this one left because the thing went.

A thing that was never part of the project (an example, a placeholder, a file on the reader's machine): `other_reason`, with `note` = "not about the project".

## 4. The other columns

- `how`, only with `put_right`: `new_place` (the notes name where it is now, or what took its place) or `taken_out` (they no longer mention it).
- `confidence`: `high` or `low`. Use `low` when another careful reader could well decide otherwise.
- `note`: a few words on what decided it. Always for `still_wrong`, `cannot_tell` and `low`.

## 5. Examples, made up for this codebook

| Case | Answer |
|---|---|
| The notes said "`src/db.py` holds the queries". The commit renames it to `src/store/queries.py`, and the notes now say "`src/store/queries.py` holds the queries". | `put_right`, `new_place` |
| The same, but the notes now say "`store/db.py` holds the queries", and there is no such file. | `still_wrong` |
| The commit deletes the folder `legacy/` and the one line about it in a list of twelve folders. The other eleven lines stay. | `put_right`, `taken_out` |
| The commit deletes `scripts/seed.sh` and 40 other files. The notes go from 300 lines to 20 general lines, and the message says "shorten CLAUDE.md, clean up". Many statements about files that are still there left as well. | `other_reason` |
| The commit moves the whole project from `app/` to `packages/web/`. The notes are written anew and draw the new folders. `app/main.ts` is no longer named. | `put_right`; `new_place` if its new place is named, else `taken_out` |
| The notes drop the line about `docs/setup.md`. The file is still there. | `other_reason` |
| `run.sh` is deleted. The notes said "run `./run.sh`" in two places. One is gone, the other still stands. | `still_wrong` |
| The notes said "`config.yml`" in a section on servers. The commit deletes the servers' folder with `config.yml` and the whole section. The rest of the notes is unchanged. | `put_right`, `taken_out` |
