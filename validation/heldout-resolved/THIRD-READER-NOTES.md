# Third reader, decisions on D001 to D006

- Decided by: a language model, Claude Haiku 5.5 (exact model ID claude-haiku-5-5), working alone.
- Date: 2026-12-25.
- Evidence used: the packet README, CODEBOOK.md, AMENDMENTS.md and items.md; GitHub read-only API GET calls (git trees, contents, commit history) at the stated commits and at the repository's latest commit where the item needed it. Nothing was run or cloned.

## D001 (popia-compliance, adapters/agents/AGENTS.md line 38, commit 2e1f0b0b9008)
Decision: is_claim no. Rule 2.1 case 8. Confidence low.
- The file is generated (header: "Generated from adapters/_core.md by scripts/build_adapters.py") and is meant to be copied into other projects (adapters/README.md; the README install step "Copy the matching file from adapters/ into your project").
- The marked sentence says "Run `python3 scripts/popia_scan.py <path> --format md` if available". The "if available" hedge means the note does not say the script is here.
- The header points to the full scanner at the external skill URL. The reader who gets this note is in another project.
- Facts at the commit: scripts/ holds only build_adapters.py. So if this were a claim about this repository it would be false, with nothing elsewhere. The decision is no because the claim is not about this repository as the reader will use it.
- Reader 1 (yes, false) is the strict reading. I did not take it because the note is conditional and is a template for other projects.

## D002 (amazon_ml_challenge-, .github/copilot-instructions.md line 173, commit 8c3daf0881df)
Decision: is_claim yes, truth false, elsewhere no. Rule 2.2 (path) with the 2.1 command rule. Confidence low.
- The marked line is in the block titled "Running the Pipeline", in present tense, as commands to run in this repository. The claim (2.1 command: the script file exists) is what a reader following it would assume.
- The whole file is a competition plan (Day 1 to Day 3 schedule, "Target", "Stage" design). Reader 2 reads the command block as part of the plan (2.1 case 2). That is a fair point, but the codebook's case 2 is about things to be created and the command block is not marked as planned, so I did not take it as a plan.
- Facts at the commit: the repository has src/01_data_download.py to src/07_inference.py and notebooks/complete_pipeline.ipynb. There is no src/preprocessing/ and no file named image_processor.py anywhere in the tree. So the path is false, elsewhere no.

## D003 (azure-sdk-for-rust, sdk/cosmos/azure_data_cosmos_emulator/AGENTS.md line 128, commit 31f8f328814f)
Decision: is_claim no. Rule 2.1 case 2. Confidence low.
- Item metadata mismatch: at commit 31f8f328814f the emulator folder holds only docs/ (with plan.md and adr/). AGENTS.md does not exist there. The file was first created at 97e0d63c68da. At 31f8f328814f the marked text is at line 128 of docs/plan.md, not of AGENTS.md. The item's file name is therefore wrong for its commit. I judged the text as written.
- The marked line is a tree diagram under the heading "### Crate layout (proposed)". The heading makes the layout a proposal, a plan for the crate, not a statement that the folder exists now (2.1 case 2 and case 8 are both close; I used case 2).
- Facts: docs/ does exist at the emulator folder at that commit, so a reader who read the tree as present state would find it true. The codebook does not settle the mismatch between file and commit. I treat that as a packet problem.
- Reader 2 (unsure) would be right if the file had to be found. The note as the reader sees it (plan.md at that commit, AGENTS.md later) says "proposed", and that decides it as no.

## D004 (openlibrary, AGENTS.md line 7, commit a062e6b70ce6)
Decision: is_claim yes, truth true. Rule Amendment 1 (exception of amendment 2 not triggered). Confidence low.
- The marked line is the Quick Reference Stack line: "... · Solr 9.9".
- No manifest states a Solr version: package.json, pyproject.toml, requirements.txt, stories/package.json, scripts/gh_scripts/requirements.txt and scripts/monitoring/requirements.txt have no Solr version (the only pyproject hits are file names with "solr"). So amendment 1 applies and the compose file counts when the note speaks of that image.
- compose.yaml (the file "docker compose up" uses, per the note's Dev setup line) has solr: image: solr:9.9.0.
- The note names Solr itself (the server), not a library, so amendment 2 does not apply. Reader 2's objection ("the line speaks of the stack, not the image") is weaker, because the note's stack entry names the Solr version that the image runs.

## D005 (finwiz, CLAUDE.md line 69, latest commit 34373e607c18)
Decision: is_claim yes, truth false, elsewhere yes. Rule 2.2 (explicit longer-path rule) and 2.3. Confidence low.
- The marked line is "Entry: `main.py` -> `core/app_initializer.py` -> `flows/orchestrator.py`".
- At the latest commit the repository root has no main.py and no core/ folder. The three files are at src/finwiz/main.py, src/finwiz/core/app_initializer.py and src/finwiz/flows/orchestrator.py.
- The sentence does not set up src/finwiz as a parent. The file names src/finwiz only later (line 104 "uvx vulture src/finwiz" and line 117 "src/finwiz/analysis/CLAUDE.md"), not as the base of this line.
- The codebook's introduction says a path that exists only under a longer path is false. The exception in 2.2 requires a parent the note sets up in its text. I read that as not met here.
- Reader 2 (true) is the reasonable reading that the package root is implied by the whole chain. Because the codebook's explicit wording favours false, I chose false. Confidence low, as both readers had low confidence.

## D006 (happy, packages/happy-android/AGENTS.md line 1314, latest commit ade130925c88)
Decision: is_claim no. Rule Amendment 18 (applied by analogy). Confidence low.
- The note's header (lines 6 to 8) says: "The React Native app has been removed. References below to its implementation are historical porting notes, not live source dependencies."
- The marked sentence names happy-app's sources/changelog/changelog.json. happy-app (packages/happy-app) was removed by commit e46a907d269a (2026-11-05, "Remove legacy React Native packages and extract shared JSON i18n"). At the latest commit the repository has no sources/ folder and no packages/happy-app.
- The note's own text tells the reader that the reference is historical. Amendment 18 says a note that calls a folder a leftover does not lead anyone there, so it is not a claim. Amendment 18 is about the word "leftover"; this note uses "removed" and "historical". I applied it by analogy, and that is why confidence is low.
- The file the reader can actually use (res/raw/changelog.json, an Android copy) is in the repository. It is not the path the marked text names.
- Reader 2 (yes, false) is a fair reading. Its weakness is that the note disclaims the reference in its own header, and the codebook's note on disclaimers (Reader 1's point that the codebook does not cover a general disclaimer) is answered by amendment 18.

## Codebook and packet problems noticed
1. D003: the item's file (AGENTS.md) and commit (31f8f328814f) do not match. At that commit the marked text is in docs/plan.md, and AGENTS.md first appears at 97e0d63c68da. The codebook does not say what to do when the file does not exist at the item's commit.
2. The codebook does not cover a note's general disclaimer that a named package has been removed (D006). Amendment 18 is about the word "leftover" only.
3. The codebook intro (explicit longer-path rule) and 2.2 (clear parent set up in the note's text) do not say how far away a later mention of the parent counts as "set up" (D005).
4. Amendment 1 does not say whether a compose file that runs a service counts when the note names the service's product in a stack list rather than the image (D004); I applied it as stated.
