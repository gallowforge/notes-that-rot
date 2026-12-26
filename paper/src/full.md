::: abstract
Notes for coding agents, such as `AGENTS.md`, name file paths, commands and versions that can go out of date. We followed {{n.statements}} such statements that were true when written, in {{n.holding}} public projects, with a program that looks each one up at every commit. By our estimate about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are false and still there a year later, all dates mixed. [The share of broken paths that the same commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but inside projects this is not shown for single direct commits ({{style.direct.inside}} points per quarter, {{style.direct.inside:ci}}) or for paths written before October <<2025>>]{.claim holds="slope.path.same.inside.cohort.lo > 0 and slope.path.same.inside.fresh.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0 and old.path.inside.lo < 0 and old.path.inside.hi > 0"}. If later corrections count too, the rise is smaller. We also replayed rules for trusting a statement. [Checking a path again after its file or the notes changed costs at most {{h4.margin}} checks per <<100>> later commits more than checking every <<7 days>>: shown in the first sample, and in both if each project counts the same]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}. It misses nothing that our program can see, which is so by construction. Of <<4>> planned tests two held with a condition, one found two rates alike, with a condition, and one gave no answer. Of seven findings from trial projects six held. [The labels were made by language models, and no person checked any of them. By these labels, paths and commands could go stale up to {{times.path}} and {{times.command}} times as fast as counted.]{.limit}
:::

# Introduction {#introduction}

A coding agent reads a project's notes before it starts. The notes say where the tests are, which command builds the project and which version of a language it uses. Then somebody moves the tests. The line in the notes stays, and the next agent looks in a folder that is gone.

Such notes live in files like `AGENTS.md` and `CLAUDE.md`. We call them *notes files*. When a task needed something in them that was out of date, agents often followed it [@mehtiyev2026stale; @xu2026override]. What this costs is less clear [@sheikh2026carrier], and we do not measure it. We measure how often it can happen: how often a file path, a command or a version in the notes becomes false, for how long, and which rule would have noticed. We call each of these a *statement*. It is *stale* if it was true when written, a later commit made it false, and it still stands there. @fig:hundred shows the first answer.

![](figures/hundred.toml)

This is an estimate: after a year about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are stale. Most of the others never were. The picture holds only statements that were true when written, of all ages and dates together. So it is not the chance that a statement in a notes file is false, and no real year looked like it: the rates fell during <<2026>> (@tab:rates), and @tab:starting has the picture for each starting quarter.

The group "taken out or reworded" is not quite pure. It holds statements whose whole notes file ended in the commit that would have made them false, {{ended.path}} of all paths, {{ended.command}} of all commands and {{ended.version}} of all versions. Were paths taken out just before what they name disappeared? Mostly not. We drew <<300|size of a sample taken after the results were known>> paths that were taken out while true and found what {{lot.found:k}} of them name. For {{lot.d30:full}} of these it was gone <<30 days>> later. Notes corrected shortly before the break are among them, and @fig:rise does not count them as corrections.

**What this study adds,** in five points:

1. *Three kinds of statement.* Paths have been followed before us. We add commands and versions.
2. *A longer watch.* The data span more than a year, where the study before us saw half of its files for some two months or less.
3. *The commit that breaks a statement.* Ghimire and Damian found that it often corrects the statement [@ghimire2026map]. We ask how this changed over five quarters.
4. *Rules compared on real history.* An age limit, a check on a schedule and a check after a change are replayed on the same commits, with what each misses and costs.
5. *A plan that could fail.* It was public before the first new project was opened [@plan]. Each prediction stands in @tab:predictions with its answer.

**What it does not add.** It was known that paths go stale, at about which rate and early in their life, that most corrections come in the breaking commit, and that a checker is mostly wrong about statements that never were true [@ghimire2026map]. All seven findings in @tab:predictions had been seen on trial data before the plan. We tried them again on projects that nobody here had opened, and six held.

**What to do about your own notes file, and what it costs.** A *use* is a later commit while the statement is there.

1. *Check a path each time a person or an agent is about to rely on it, if the check only looks for the file.* One check took {{cost.path}} ms on our computer, in local copies, so checking less often saves little. This is for paths only, and it is our inference from the price; we did not test it. The author maintains Holdfast, a tool that checks a statement when it is used, and so has an interest in this advice.
2. *If a check is expensive, run it after an edit of the notes, and after a file that the path names, or one in a folder that it names, is added, deleted or renamed.* Others have advised checks after changes too [@ghimire2026map; @treude2026contextrot]. For paths, to compare, it costs {{trigger.path.checks.use}} checks per <<100>> uses, {{trigger.path.checks.repo}} in the average project; for commands {{trigger.command.checks.use}}, for versions {{trigger.version.checks.use}}. The noticing comes on top. `git diff-tree -r --name-status --no-renames OLD NEW` lists what changed between two commits: added files as A, deleted ones as D, a renamed one as both. This took {{notice.one}} ms, and {{notice.ten}} ms over ten commits. These are medians on this computer, for {{notice.projects}} local copies; in one of ten copies it took {{notice.one.p90}} and {{notice.ten.p90}} ms or more.
3. *If you cannot watch changes, check on a schedule.* A check every <<50 commits>> costs {{c50.path.checks.use}} checks per <<100>> uses and misses {{c50.path.missed.use}} of the uses of stale paths, {{c50.path.missed.repo}} in the average project.
4. *Do not take silence for "true".* A file that moved and kept its name raises no alarm in our program. Neither does a command that exists and fails, nor a statement that it cannot read.
5. *Correct the note in the commit that breaks it.* Price: one line of text. When the breaking commit did not correct a path, {{unrepaired.path}} of these paths were still stale at the end of our data, or {{unrepaired.path.strict}} if the end of a whole notes file is no correction. We did not test this advice.
6. *Check a statement when you write it.* Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them. We have few labels; they suggest that {{wrote.lo}} to {{wrote.hi}} of these really were (@sec:labels).
7. *Name the file that states a version, not the version.* Price: one more file to open. This follows from how versions went wrong; we did not test it.
8. *Do not doubt a path for its age alone.* By use, a limit of <<30 days>> rejects {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones. This assumes that a false doubt is as bad as a missed error.
9. *Do not delete unread what a scan calls false.* Of {{lab.new.false:n}} statements that our program called false when they were written, {{lab.new.false:k}} were false.

# Related work {#related}

**Truth of notes files.** Ghimire and Damian checked file paths in the notes of <<3,346|number from the cited source>> projects [@ghimire2026map]. They found that "about <<5%|number from the cited source>> of path claims point to paths we cannot find, but we estimate that only <<2.2%|number from the cited source>> are real errors". Per month <<0.99|number from the cited source>> of <<100>> paths went stale, counting those corrected at once, and <<61%|number from the cited source>> of these were fixed, most of the fixes in the same commit. We do not call a statement stale that the breaking commit corrects, so their rate and ours are not like with like. By our arithmetic from their figures about <<0.62|0.99 without the 431 of 1,151 that were corrected at once, our arithmetic from the cited source>> of <<100>> paths per month were left stale, and <<38%|275 of the 720 that were left stale, our arithmetic from the cited source>> of those were fixed later. They also reported the difference that our labels show again: "Nearly all sampled stale claims are real errors (<<30 of 32|number from the cited source>>), but only <<31%|number from the cited source>> of never-valid claims are." They conclude: "This is why the adjusted rate, not the raw rate, is the number to trust." Half of the files in their study were seen for <<67|number from the cited source>> days or less.

Treude and Baltes ran a checker for ordinary documentation on <<612|number from the cited source>> notes files [@treude2026contextrot]. They found <<230 of 18,048|number from the cited source>> references stale. A reading of <<50>> of them found <<32|number from the cited source>> genuine, and they ask to read the share of affected projects "as a feasibility signal". So neither study reads the share that a checker flags at one time as a share of errors, and we do not either.

**Life of an instruction.** Chakrabarti followed the lives of <<247,694|number from the cited source>> instructions and found that one is the less likely to be deleted the older it is [@chakrabarti2026growing]. That study does not ask whether the instruction is true. Testing procedures are the most common content of these files [@chatlatanagulchai2026readmes], which is a reason to follow commands.

**Ordinary documentation.** In the most popular projects outdated references had been outdated for years on average [@tan2024docer]. The checker of that study can run on each proposed change [@tan2023docertool].

**Rules for trusting a stored note.** Scheduled refresh has been compared with no refresh on a made-up timeline [@singh2026churnbench]. Others tie a note to the content of the files that supported it [@hsu2026eagraph], or store a check that runs when the note is read [@ren2026certificate]. One product checks the cited places before it uses a note, and lets notes expire [@gazit2026copilotmemory; @github2026memorydocs]. We found no comparison of such rules on the real history of projects, by our search of <<24 December 2026|day of our search>>.

**Tools.** Programs that check notes files exist, for paths and for commands [@ctxlint; @agentslint]. We tried none of them and claim nothing about them.

# Method {#method}

## Projects {#projects}

The study has two samples of <<2,000>> projects each. The *first sample* was drawn by lot from a public list of projects with notes files, scanned between September 2025 and March 2026 [@galster2026dataset]. Both closest studies use this list. We left out the <<500|size of the trial slice, named in the plan>> projects on which we had tried the program. The *second sample* was drawn in December 2026 from GitHub's search, in three bands of popularity and twelve programming languages. The order of the candidates was fixed and its hash public before the first was opened.

Neither sample is "the typical project". The first holds projects that adopted such notes early and kept them until the scan. The second holds projects that were still active in 2026 and gives popular ones more room than they have on GitHub. Where the two differ, we give both.

Of the {{n.drawn}} projects {{n.gone}} were gone, {{n.slow}} took too long to fetch, and {{n.nofile}} had no usable notes file, now or earlier. That leaves {{n.repos}}. We followed notes files to their end, also the {{n.ended}} that no longer exist. Left out were {{n.mirror}} files that repeat another file of the same project and {{n.copy}} whose text stands in another project too, since copies are common on GitHub [@lopes2017dejavu]. From each project we followed at most <<60 living and 60 ended|limits fixed in the plan>> notes files; {{n.beyond}} lay beyond that, in {{n.beyond.projects}} projects. The data end on <<lastday>> (UTC).

## Statements {#statements-method}

A *statement* is a file path, a command or a version in a notes file that can be looked up in the project (the plan calls it a claim). The program finds statements by fixed patterns, without a language model.

| Kind | Example | True if |
|:---------|:-----------------------|:------------------------------------------|
| path | "Tests live in `tests/unit`" | a file or folder is there, seen from the top of the project, from the notes file or from a working folder that the notes name |
| command | "Run `make test`" | the project defines that name, for example in its `Makefile` or `package.json`, or the script file exists |
| version | "Use Node 20" | the version that the project states for this tool or library allows it |

: The three kinds of statement {#tab:kinds}

*True* is meant loosely for paths. A path also counts as true if any file of the project ends in it, has the same bare name, or differs only in capital letters. So the path `src/util.py` stays true here when the file moves to `old/src/util.py`, although a reader who follows it finds nothing. This is the loosest point of our definition. If a file found only elsewhere counted as missing, {{strict.rate26.path:full}} of <<100>> paths would go stale per month in <<2026>> instead of {{rate26.path:full}}, and {{strict.rate26.command:full}} commands instead of {{rate26.command:full}}. Of the broken paths {{strict.once.path}} instead of {{once.path}} would be corrected in the same commit.

A version is judged by the file that confirmed it. In a project with several packages it can stay true when another package moves on. A path that stands twice in the same notes is one statement, and it stays stale until both places are corrected. Patterns such as `cfg/*.yml` are never judged.

The answer of a check is *true*, *false* or *cannot be checked*. The last is given for places outside the project, for examples and placeholders, for folders that usually hold generated files, and for files that the project is told to ignore. Of the statements it read, the program could not check {{born.path.nc}} of the paths, {{born.command.nc}} of the commands and {{born.version.nc}} of the versions.

The program does not find every statement. Before the plan was public, the language model that finished the program read <<40 files|size of a sample named in the plan>> from end to end. Nobody read them a second time. The program had found <<86%|share reported in the plan>> of the paths, <<66%|share reported in the plan>> of the commands and <<45%|share reported in the plan>> of the versions in them. All results describe the statements that it finds.

## Following a statement {#following}

We follow the main branch commit by commit. A statement is *true when written* if the check succeeds in the commit that wrote it. Only these enter the main results. A later commit can *break* it: the check would then fail. Two things can happen.

- The same commit also takes out or rewords the line. The statement was *corrected in the same commit*. By this rule a merge counts as one commit, and so does a pull request that is merged as one.
- The line stays. The statement *goes stale*. It is *corrected later* when a later commit changes the line, when the notes file ends, or when what it names comes back.

A statement can also be taken out while it is true, or still be true at the end. We count it for as long as we saw it. A *statement-month* is one statement followed for <<month>>. A line with new words starts a new statement, so the early life of a statement also holds the unrest around an edit.

**A repaired program.** After the results were known, a review read the programs line by line and found three faults:

1. A statement that the breaking commit reworded, and that was still false in the same notes, counted as corrected. This was so for {{rep.n1}} statements.
2. A missing file was never called wrong if one of its folders has a name that generated folders often have, such as `bin` or `.claude`, even if the file had been there before. {{rep.n2}} statements should have gone stale, and {{rep.n2b}} were broken by the commit in which they left the note.
3. A path that still opens because its folder became a link was called wrong, {{rep.n3}} statements.

We wrote the tests first and then mended the three in a second version of the program. The program of the plan stays the main one. The repaired one stands beside it for each main number in @tab:repaired. The new readings come from the frozen records and from questions to GitHub about folders and ignore files. What the records do not say is when the added statements of the second fault were corrected. They count as stale to the last day, so the number of stale uses and the shares still stale after a year are upper limits.

## Rules for trusting a statement {#rules-method}

Nobody records when an agent reads a notes file. We take each later commit on the main branch as a *use* of each statement that is there, and repeat the comparison with other uses: only commits with the mark of a coding agent [@robbes2026perils], and moments spread evenly in time. A use is *stale* if the statement is false at that moment.

Each rule was then replayed on the same commits. A rule without a check only casts doubt: on a statement older than so many days, or on a statement whose file has changed since. Such a rule can reject a true statement, which we call a false alarm. A rule with a check runs it at chosen moments and trusts the result until the next one. It raises no false alarm, and it can miss a statement that went stale since the last check.

*A check after a change* runs at the first use after one of two things: an edit of the notes file, or an addition, deletion or renaming of a file that the path names or that lies in a folder which it names. *A check every <<7 days>>* runs at the first use when the last result is older than that.

One thing is not a finding. We define *stale* as "our check fails". So a rule that runs the check after each change that could matter catches all stale uses by construction. What such a rule costs, and what the others miss, is measured.

We count in two ways. *By use* adds up all uses, so busy projects weigh most: the uses of stale paths are spread as if they came from {{busy.path}} projects of equal weight. *By project* takes the mean over projects. Neither is the main one. A number without either word is counted by use.

## What the labels are for {#labels-method}

A program that looks things up can be wrong. To learn how often, language models read samples of its answers against the projects: is this a statement about the project, is it true, did it really go stale? They were not told what the program had said, but the items about statements gone stale give it away. There are three sets of labels (@tab:labels): one from the trial data, one for README and CONTRIBUTING files, and one from the new projects. By our own log the last was labelled, resolved and committed before any result on the new projects was computed; the statements at the end say what a public time stamp covers and what it does not.

Two models labelled each set, neither with the answers of the other. In the set from the new projects the first pass was made by Claude Sonnet 5.6 and the second by Claude Opus 5.6, the model that also finished the program. The harness shortened the context of each session once, during the last sheet. Where they differed, each model read its own disputed items again, and Claude Haiku 5.5 decided what was left. In the trial set, Claude Opus 5.6 decided. There its own first pass had filled in the common answer, "really went stale", for <<129 of 150|count from the record of the labels>> statements gone stale. An agreement built on that says little. So the same model read all of these statements again, looking for faults, with both sheets open. This lowered the share that is real, and we use it. Agreement of two models is not proof. They can share a mistake.

| Set of labels | Statements when written | Later state | Statements gone stale |
|:-------------------------|:--------------------|:--------------------|:--------------------|
| Trial data | {{agree.first.claims}} of {{agree.first.claims:n}}; {{kappa.first.claims:full}} | {{agree.first.still}} of {{agree.first.still:n}}; {{kappa.first.still:full}} | {{agree.first.events}} of {{agree.first.events:n}}; {{kappa.first.events:full}} |
| New projects | {{agree.new.claims}} of {{agree.new.claims:n}}; {{kappa.new.claims:full}} | {{agree.new.still}} of {{agree.new.still:n}}; {{kappa.new.still:full}} | {{agree.new.events}} of {{agree.new.events:n}}; {{kappa.new.events:full}} |

: How often the two passes gave the same answer {#tab:labels note="Share of equal answers and number of items; then Cohen's kappa with its 95% interval, which is 0 for agreement by chance and 1 for full agreement. In the set for README and CONTRIBUTING only statements gone stale were labelled, 97 of them; the passes agreed on 95."}

**Corrections were labelled later.** After a review we drew {{fix.all:n}} corrections in the same commit by lot, thirty per quarter and at most one per project, and {{fix.controls:n}} controls: statements that left the notes while they were true. The file that we stamped before the reading said that the author of the program would not label. The second pass was nevertheless made by the model that finished the program. The first pass alone, by Claude Sonnet 5.6, called {{fix.first:kn}} real corrections. Both models read the items without the quarter and our verdict, but with the commit message and the difference. The codebook and what each outcome would mean were stamped before the reading. They gave the same answer to {{fix.agree:kn}}, with a kappa of {{fix.kappa}} on the corrections alone, and Claude Haiku 5.5 decided the last one. The harness shortened the context of each session once.

**A second program without a model** looks at the files of one commit alone and settles what they decide. It shares no code with the first. Models of one maker wrote both, so they can share a misreading of the task. Some of its rules were changed after its answers had been compared with the labels of the trial data, so its agreement with those is partly fitted.

## Controls {#controls}

Before the plan, the whole chain ran on made-up project histories with planted answers. It found them within the limits set beforehand, but for one rule that turned out too strict for the number of trials; the plan tells this case. On the new projects these controls ran:

- *Statements that cannot break,* such as a notes file that names itself. We expected none of them to go stale. Of {{n1:n}} there was {{n1:k}}, so this control missed its aim (@sec:deviations).
- *Dates dealt out by lot.* Inside each project the dates of the breaking commits were shuffled <<5,000|number of shuffles, fixed in the plan>> times. The slope of @sec:same for paths then lies near nil: the middle <<95%>> of the shuffles give {{n2.path:ci}} points per quarter.
- *Halves made by a coin.* Two random halves should differ at the <<5%|level fixed in the plan>> level in about <<5%|level fixed in the plan>> of the splits. They did in {{n3}} when projects were split. So the intervals of all rate ratios are widened by a factor of {{factor}}, as the plan asks.
- *A published table.* On the first sample our program found {{p1.found}} of the {{p1.found:n}} statements that Ghimire and Damian had published, and gave {{p1.same}} of those the same outcome.
- *Outcomes dealt out by lot.* This was added after the results. Dealing the outcomes out again should not change the size of a group. Of {{deal.bad:n}} group sizes <<12|count from the record of deviations>> did change in the first full run, all in two slopes with too few commits to be fitted. We added that reason to the list of allowed ones after seeing it.

## The plan and its answers {#plan}

The plan names <<4>> tests and seven findings of the trial data to be tried again. One program gives all answers, by rules that were public before. A result counts only if it keeps its answer without any single project, with the measured label error put in, and if the two samples do not contradict each other. Otherwise it is called *not established*. If the samples agree in direction and differ in size, the plan allows no common size, and we give two.

For a ratio of two rates the plan has four answers. *Supported* and *contradicted* need a p-value below the level that Holm's correction for four tests gives. *Alike* means that the test shows no difference "and the corrected <<95%>> interval contains <<1>> and lies inside <<0.67>> to <<1.50>>". "Everything else" is *undecided*. In the text we say *held* for the first and *no answer* for the last. Where another choice changes an answer, we add *with a condition* and name it. A test takes both samples together; where they differ, the text says in which one it is shown.

The plan expected little of two tests. If the trial data showed the truth, the chance to show the effect was <<0.16|power computed in the plan>> for <<H2d>> and <<0.25|power computed in the plan>> for <<H3a>>, and close to nil when the label error is counted in full.

## Statistics {#statistics}

Statements of one project change together. So all intervals come from drawing whole projects again and again [@field2007bootstrap], and models have errors grouped by project. Brackets hold <<95%>> intervals. Ratios of rates come from models with the age of the statement, the calendar quarter, the popularity of the project and the sample in them. Paths, commands and versions are never added up. The plan has all models [@plan].

## Who did what {#who}

Language models did most of the work, all under the author's direction. The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. Language-model agents wrote code, ran the experiments, made labels and reviewed drafts, as stated in each section. In detail:

| Task | Model |
|:-----------------------------------------|:------------------------|
| First version of the programs and of the plan, and the trial | Claude Fable 5.2 |
| First search of related work | Claude Fable 5.2, in a session of its own |
| Final form of the plan and of the programs, all counted runs, analysis, figures and text | Claude Opus 5.6 |
| Labels of the trial data: first pass, and decision where the passes differed | Claude Opus 5.6 |
| Labels of the trial data: second pass | Claude Sonnet 5.6 |
| Labels of README and CONTRIBUTING: first pass | Claude Opus 5.6 |
| Labels of README and CONTRIBUTING: second pass | Claude Sonnet 5.6 |
| Labels of README and CONTRIBUTING: decision on two items | Claude Haiku 5.5 |
| Labels of the new projects: first pass | Claude Sonnet 5.6 |
| Labels of the new projects: second pass | Claude Opus 5.6 |
| Labels of the new projects: decision on what was left | Claude Haiku 5.5 |
| Labels of the corrections: first pass | Claude Sonnet 5.6 |
| Labels of the corrections: second pass | Claude Opus 5.6 |
| Labels of the corrections: decision on one item | Claude Haiku 5.5 |
| Second computation of the results on the new projects | Claude Sonnet 5.6 |
| Forecast: one reader each | Claude Sonnet 5.6, Claude Opus 5.6 |
| Two reviews of the plan, and a recount of the trial results | Claude Opus 5.6, each in a session of its own |

: Work done by language models, all made by Anthropic {#tab:who}

Most of the part that decides whether a statement is true still stands as Claude Fable 5.2 wrote it. Claude Opus 5.6 finished the program and also made one pass of each set of labels. The reviews of the plan come from that same model, so they are not independent. A separate session is not a separate judgement. As far as our records show, no person has read the programs line by line, checked a label or compared each citation with its source.

# Results {#results .results}

## What the labels say {#labels}

**The program is mostly right about statements that became false.** In the new projects the models confirmed {{lab.new.path.event:kn}} for paths ({{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). In both sets together it is {{lab.both.path.event:kn}} ({{lab.both.path.event:ci}}), {{lab.both.command.event:kn}} ({{lab.both.command.event:ci}}) and {{lab.both.version.event:kn}} ({{lab.both.version.event:ci}}). So results about commands stand on the weakest ground.

**It is mostly wrong about statements that it calls false from the start.** Of {{lab.new.false:n}} such statements in the new projects {{lab.new.false:k}} were false ({{lab.new.false:ci}}). Of the {{lab.new.noclaim:n}} others {{lab.new.noclaim:k}} were no statement about the project as it is: a file that the reader should create, a route of a web service that looks like a path, a name in an example. The other {{lab.new.wastrue}} were true. In the trial data {{lab.first.false:kn}} were false. When the program says "true when written" it is right: {{lab.new.true:kn}} and {{lab.first.true:kn}}. That is why our main results begin with statements that were true once.

This is what Ghimire and Damian reported before us, with <<30 of 32|number from the cited source>> against <<31%|number from the cited source>> [@ghimire2026map]. It matters to whoever reads the output of such a checker. A count of statements that "do not match the project" mixes two things, and the larger one is mostly not an error.

**We state no share of paths that are false today.** The program calls {{now.path.raw:full}} of the paths false at the newest commit. Adjusted with the labels the interval is {{now.path.fixed:ci}}. The plan says that an interval whose upper end is more than three times the lower stands without its estimate. How can it lie so high, if so few of the statements called false are? Two corrections pull against each other. Most statements that were called false from the start go out. But of the {{now.path.calledtrue}} statements that the program calls true, a few are false. The models had read {{missed.path:n}} paths that the program still called true although something near them had changed, and called {{missed.path:k}} false. One stands in the trial set and one in the new set. These {{missed.path:k}} labels carry about {{missed.path.weight}} of the estimate. A number that hangs on so little is not a result.

The same holds for the share that is false when written: {{born.path.raw:full}} as the program reads it, and an interval of {{born.path.fixed:ci}} when adjusted.

**How many paths were false when they were written?** The program called {{wrote.false:k}} of {{wrote.false:n}} false. How many of these were really false depends on which labels one takes. The {{wrote.new:n}} paths of the new projects give {{wrote.new:ci}}. All {{wrote.all:n}} statements of the new projects give {{wrote.all:ci}}, and the {{wrote.both:n}} paths of both sets {{wrote.both:ci}}. Together these allow {{wrote.lo}} to {{wrote.hi}}. That covers only paths that the program called false, and it also misses some. Of the paths that were true when written {{wrote.later}} went stale later. So we cannot tell whether more paths were false from the start or became false later.

**The rates of going stale are firmer, but open upwards.** Per <<100>> statement-months the program counts {{rate.path:full}} paths. Corrected for false alarms and for what it misses, this is {{rate.path.fixed:full}}. For commands {{rate.command:full}} becomes {{rate.command.fixed:full}}, for versions {{rate.version:full}} becomes {{rate.version.fixed:full}}. The best estimates are a little lower than the raw ones. The intervals reach far more up than down: the rate could be up to {{times.path}} times as high for paths, {{times.command}} times for commands and {{times.version}} times for versions. No single label moves these estimates by a tenth. But for paths the upper end hangs on the {{missed.path:k}} labels named above.

**The second program** settles {{second.stale.path.settled}} of the paths called stale and contradicts {{second.stale.path.against:kn}} of those. For commands it settles {{second.stale.command.settled}} and contradicts {{second.stale.command.against:kn}}. [For versions it settles only {{second.stale.version.settled}} and contradicts {{second.stale.version.against:kn}}, or {{second.stale.version.against:full}}]{.claim holds="second.stale.version.against.v > second.stale.path.against.v"}. This belongs beside each result about versions in this paper. Of the paths that the program calls corrected in the same commit, it settles {{second.once.path.settled}} and contradicts {{second.once.path.against:kn}}, mostly because the same line still stands in the notes.

## How often a statement goes stale {#stale}

@tab:rates gives the rate by quarter. [In the four quarters of <<2026>> it fell for each kind]{.claim holds="rate.path.y2026Q4.hi < rate.path.y2026Q1.lo and rate.command.y2026Q4.hi < rate.command.y2026Q1.lo and rate.version.y2026Q4.hi < rate.version.y2026Q1.lo"}.

<<table:rates>>

: Statements gone stale per <<100>> statement-months, as the program reads them {#tab:rates .page note="In brackets 95% intervals. The mean gives each quarter of 2026 the same weight. The two samples differ much for paths and commands; the text gives each."}

The means hide a difference between the samples. [Paths went stale at {{rate26.path.cohort:full}} in the first sample and {{rate26.path.fresh:full}} in the second]{.claim holds="rate26.path.fresh.lo > rate26.path.cohort.hi"}. For commands it was {{rate26.command.cohort:full}} and {{rate26.command.fresh:full}}, for versions {{rate26.version.cohort:full}} and {{rate26.version.fresh:full}}. We do not know why the notes of the second sample go stale faster for paths and commands. A reader who wants one number for "a project" will not find it here.

[Versions went stale faster than paths, {{faster.cohort:full}} times as fast in the first sample and {{faster.fresh:full}} in the second]{.claim holds="faster.cohort.lo > 1 and faster.fresh.lo > 1"}. This compares the kinds *as they are checked here*. A version can fail at any release, a command only when its name goes. And the second program contradicts {{second.stale.version.against}} of the stale versions that it settles.

[In its first <<30 days>> a path goes stale at {{early:full}} times the rate of days <<31 to 180>>]{.claim holds="early.lo > 1"}. It is so in both samples, {{early.cohort:full}} and {{early.fresh:full}}. Ghimire and Damian saw this before us: of the stale paths that they could date, <<59%|number from the cited source>> went stale within a month [@ghimire2026map].

**By the quarter of writing.** @tab:starting follows the statements written in each quarter alone. [Of the paths written in the last quarter of <<2025>>, {{start.path.y2025Q4.d365}} were stale after a year, of the versions {{start.version.y2025Q4.d365}}]{.claim holds="start.version.y2025Q4.d365.v > start.path.y2025Q4.d365.v"}. Later quarters lie lower than this one at the same age, but most of their statements were written too late to be followed for a year.

<<table:starting>>

: Share stale, by the quarter of writing and the days since {#tab:starting .page note="Share, and number of statements written early enough to be followed for so long. One that left the notes before then counts as not stale. An empty cell: fewer than 100 such statements. Added after a review, without intervals."}

**README and CONTRIBUTING.** Do notes for agents go stale faster than other documents of the same project? The plan gives no answer (<<H2d>>). Ghimire and Damian found nearly equal rates for notes and READMEs inside projects with both, <<1.86|number from the cited source>> and <<1.83|number from the cited source>> per <<100>> statement-months [@ghimire2026map]. That is for paths, for READMEs only, and with those corrected at once counted in. The rate for README and CONTRIBUTING was {{h2d:full}} times that of notes files, and with the label error put in {{h2d.e1:full}}. A ratio of <<1>> fits the data, and so does one of <<1.5|a value inside the interval, named to show its width>>. The plan had foreseen that this test was weak. The large projects blur it: with at most <<50>> statements from each project the ratio is {{h2d.capped:full}}. These <<50>> are drawn by lot, and of {{lots.h2d:n}} other lots {{lots.h2d:k}} give an interval above <<1>>. The plan lets the main analysis decide, so there is no answer, but the question is not closed.

## Corrected in the same commit {#same}

![](figures/rise.toml)

The rise is there over all projects under each choice, and inside projects under most. It is not shown inside projects for single direct commits, for old paths, or in the first sample once <<30 days>> are allowed; in the first sample alone also not for merge commits (@tab:styles). We tested it in more ways than any other result, and by the stamped rule it is weakened.

**It is in both samples** (@tab:samples), and inside the same projects: the share rose by {{slope.path.same.inside.cohort:full}} points per quarter in the first sample and {{slope.path.same.inside.fresh:full}} in the second. With the dates dealt out by lot, no such slope appears (@sec:controls).

<<table:by_sample>>

: Broken paths that the same commit corrected, in each sample alone {#tab:samples .page note="In brackets 95% intervals."}

**Are these corrections?** Mostly yes. Two language models of one maker, one of them the model that finished the program, called {{fix.all:k}} of {{fix.all:n}} real corrections ({{fix.all:ci}}, exact interval). The other model alone called {{fix.first:kn}} that. Of the others {{fix.still}} were still false and {{fix.other}} had left for another reason. In each quarter it was {{fix.q.lo:k}} or {{fix.q.hi:k}} of {{fix.q.lo:n}}, where the exact intervals begin at {{fix.q.end}} or higher. If each answer that one of them called unsure counts against us, it is {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}} of {{fix.q.lo:n}}. Thirty per quarter show no trend. With the labels put in, the share rose by {{fix.rise:full}} points from the first to the last quarter. They called all {{fix.controls:n}} controls statements that left for another reason, but these were easy: the files show that the thing is still there. Both models name the same weak places of the codebook. One is where a statement got a new place and where it was only taken out, the other a commit that also cuts the notes. By the rule stamped before the reading, the word *corrected* stays.

**Where does the rise come from?** In part, more breaking commits touch the notes at all. They edited the notes file for {{plac.edited.y2025Q4}} of the broken paths in the first quarter and for {{plac.edited.y2026Q4}} in the last. [Among those edits that had a true path beside the broken one, the share corrected went from {{plac.among.y2025Q4}} to {{plac.among.y2026Q4}}, and inside projects it rose by {{plac.among.corrected.inside:full}} points per quarter, against {{plac.corrected.inside:full}} for all broken paths with an unbroken one beside them]{.claim holds="plac.among.corrected.inside.lo > 0 and plac.corrected.inside.v > plac.among.corrected.inside.v"}. An edit may itself be the correction. So this says where the rise lies and not why it came. Our first text left this out, although the stamped file had promised it; a reader found the gap.

**Are notes just rewritten more often?** That is not all of it. If it were, the other, true paths of the same notes would leave as well. For each broken path we took the share of the unbroken paths of the same notes that left it in the same commit. This was {{scale.gone.y2025Q4}} in the first quarter and {{scale.gone.y2026Q4}} in the last. [The share corrected rose faster than this one, by {{plac.difference:full}} points per quarter over all projects and {{plac.difference.inside:full}} inside projects]{.claim holds="plac.difference.lo > 0 and plac.difference.inside.lo > 0"}. That is how the stamped rule wanted it, in both samples. [But in the second sample the true paths left more often over time as well, by {{plac.placebo.inside.fresh:full}} points per quarter inside projects]{.claim holds="plac.placebo.inside.fresh.lo > 0"}. Among commits that edited the notes, too, corrections rose faster than the true paths left, by {{plac.among.difference.inside:full}} points. For {{plac.without}} broken paths no unbroken one stood in the notes.

**Are notes edited more often in general?** Yes, but breaking commits changed far more than similar commits that break nothing: they edited notes more often by {{scale.brk.points:full}} points at the end than at the start, the others by {{scale.like.points:full}}. This holds for {{partner.yes}} of {{partner.asked}} breaking commits. For the large ones, which had no similar commit to compare with, we cannot say. In detail: of all commits {{scale.every.y2025Q4}} edited followed notes in the first quarter and {{scale.every.y2026Q4}} in the last. For each breaking commit we looked for a partner: a commit shortly before, in the same quarter, that breaks nothing and changes about as many files. {{partner.no}} had none. They are mostly large ones, with {{partner.no.files}} changed files in the middle against {{partner.yes.files}}, and with fewer commits before them in the quarter, {{partner.no.before}} against {{partner.yes.before}}. For one more GitHub gave no answer. The commits without a partner edited the notes in {{partner.no.y2025Q4}} and {{partner.no.y2026Q4}} of cases, against {{partner.yes.y2025Q4}} and {{partner.yes.y2026Q4}}.

**How much larger the rise is depends on the scale.** @tab:scales has it in points, as a ratio and in odds. In points and in odds the rise of corrections stands far above its background. As a ratio it does not: corrections went up {{scale.corr.ratio}} times, the background {{scale.like.ratio}} to {{scale.every.ratio}} times. [In the second sample the true paths left {{scale.gone.ratio.fresh}} times as often, with a wide interval, against {{scale.corr.ratio.fresh}} times for corrections]{.claim holds="scale.gone.ratio.fresh.v > scale.corr.ratio.fresh.v"}. We made this comparison after seeing the data. It lies outside the stamped rule, which looks at points only.

<<table:scales>>

: The rise and its background on three scales {#tab:scales .page note="Last quarter against the first, both samples together. In brackets 95% intervals from drawing whole projects again. The first row holds the broken paths with an unbroken path in the same notes, so its shares differ a little from those of the figure. The comparison was made after the data were seen."}

**Does the way of merging make it?** In part we cannot tell. A project that merges a whole change as one commit will look as if it corrected its notes at once. So we asked GitHub for each of the {{style.commits}} breaking commits how it came to the main branch, and got an answer for each. [Among single direct commits the share rose over all projects, but inside projects by {{style.direct.inside:full}} points per quarter]{.claim holds="style.direct.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. That interval includes zero, so there we cannot tell. It is {{style.direct.inside.cohort:full}} in the first sample and {{style.direct.inside.fresh:full}} in the second. By the stamped rule this weakens the result. With the kind of commit held in the model the rise inside projects is {{style.held.inside:full}} (@tab:styles). Direct commits broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end. Had the mix stayed as it was, the last share would be {{style.stayed}} instead of {{rise.y2026Q4}}. One more sign speaks against merging as the whole reason: with corrections up to one day later counted, which covers short branches, the rise over all projects is {{slope.path.d1:full}} points per quarter instead of {{slope.path.same:full}}.

<<table:styles>>

: The rise by the kind of the breaking commit {#tab:styles .page note="Points per quarter, in brackets 95% intervals. Added after a review; the rule for direct commits was stamped before the numbers."}

**Notes that ended are left out.** If a whole notes file ends in the breaking commit, its statements count neither way. If they counted as not corrected, the five shares would be {{ends.low.y2025Q4}}, {{ends.low.y2026Q1}}, {{ends.low.y2026Q2}}, {{ends.low.y2026Q3}} and {{ends.low.y2026Q4}}. If they counted as corrected, they would be {{ends.high.y2025Q4}}, {{ends.high.y2026Q1}}, {{ends.high.y2026Q2}}, {{ends.high.y2026Q3}} and {{ends.high.y2026Q4}}.

**It is not one large commit.** The largest commit broke {{rise.largest}} paths. The ten largest commits per quarter hold {{top10.lo}} to {{top10.hi}} of its broken paths. Counted by commit, the share of commits that left no broken path behind rose from {{rise.commits.first}} ({{rise.commits.first:kn}}) to {{rise.commits.last}} ({{rise.commits.last:kn}}). It rose for commits that broke one path, from {{split.one.first:kn}} to {{split.one.last:kn}}, and for those that broke two to nine, from {{split.few.first:kn}} to {{split.few.last:kn}}. These counts were added after the results were known.

**It rose with and without the mark of an agent.** It rose for commits that carry the mark of a coding agent, from {{split.agent.first:kn}} to {{split.agent.last:kn}}, and for those that do not, from {{split.nomark.first:kn}} to {{split.nomark.last:kn}}. A missing mark does not mean that no agent took part.

**It is not shown for one fixed set of old statements.** Take only the paths that were written before October <<2025>>. The share corrected in the same commit rose there too, from {{old.path.y2025Q4}} to {{old.path.y2026Q4}} of {{old.path.n}} broken paths. But inside projects the rise is {{old.path.inside:full}} points per quarter, and an interval this wide shows nothing. Take instead only the projects that had notes before that date and commits in each of the five quarters. There it is {{steady.path.inside:full}} inside projects, less than in either sample as a whole. So part of the rise may come from the statements and projects that enter later. The second computation (@sec:recount) looked at this first; our programs give the same.

**With the measured label error put in, the rise stays, and the level is less firm.** The rise for paths stays with the errors that the labels measured on statements gone stale, and with each worse pattern of errors in @tab:scenarios. Over all quarters {{once.path}} of the broken paths were corrected in the same commit; with the label error put in it is {{once.path.e1}}, outside the interval of the first. By the rule of the plan this level is *not established*. The same is so for versions, {{once.version}} and {{once.version.e1}}. Ghimire and Damian's figures give about <<37 in 100|61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source>> for paths, in data that end in early <<2026>> [@ghimire2026map]; this is our arithmetic, and the match is rough.

**Statements did not break less often.** Per <<100>> statement-months {{breaks.path.y2025Q4:full}} paths broke in the last quarter of <<2025>> and {{breaks.path.y2026Q4:full}} in the last of <<2026>>. What changed is what the breaking commit did about the notes.

**But it is partly a matter of "sooner".** Suppose a correction some days later counts as well. @tab:shares has the shares and @tab:grace the slopes. The more days we allow, the smaller the rise. With <<60 days>> the last quarter rests on {{intime.path.d60.y2026Q4:n}} of {{rise.y2026Q4:n}} broken paths, since the others were not followed for so long. [In the first sample it is no longer shown inside projects with <<30 days>> or more]{.claim holds="slope.path.d7.inside.cohort.lo > 0 and slope.path.d30.inside.cohort.lo < 0 and slope.path.d60.inside.cohort.lo < 0"}, [in the second it is still there with <<60 days>>, but only just]{.claim holds="0 < slope.path.d60.inside.fresh.lo and slope.path.d60.inside.fresh.lo < 1"}. So we say that paths are corrected sooner. We do not say that more of them are corrected in the end.

<<table:shares>>

: Broken statements corrected in time, by the days allowed {#tab:shares .page note="Share, and number of statements that a commit broke in that quarter. Rows with days allowed use only statements that were followed for so long, so their numbers are smaller, most of all in the last quarter."}

<<table:grace_samples>>

: How fast the share of broken paths corrected in time rose inside the same projects {#tab:grace note="Percentage points per quarter, with 95% intervals. Counted for each sample alone after the results were known, since the plan gives no common size where the samples differ."}

**For commands the rise is not established.** Inside projects it is {{slope.command.same.inside.cohort:full}} points per quarter in the first sample and {{slope.command.same.inside.fresh:full}} in the second. One project decides the answer for both samples together: without `OpenAgentsInc/openagents` it would count as found again.

**Why it rose we cannot say.** More agents that edit notes and other projects entering are possible, and so are other kinds of commits, as far as the numbers above leave room. Even the date and the age of the notes cannot be told apart inside a project, since both advance together. Our data describe the change and do not explain it.

## Corrected later {#repair}

Of the paths that went stale, {{repair.path:full}} had been corrected by the end, of the commands {{repair.command:full}} and of the versions {{repair.version:full}}. If the end of a whole notes file is no correction, {{unrepaired.path.strict}} of the paths were still stale, instead of {{unrepaired.path}}. With those never corrected included, the median statement was corrected after {{repair.path.days:full}} days for paths, {{repair.command.days:full}} for commands and {{repair.version.days:full}} for versions. Mostly the statement was changed or taken out, for {{route.path.removed}} of the stale paths; for {{route.path.target_restored}} what the statement names came back.

**<<H3a>>: alike, with a condition.** We had predicted that stale commands are corrected faster than stale paths. The rate was {{h3a:full}} times that of paths. The interval contains <<1>> and lies inside <<0.67>> to <<1.50>>, so the answer is *alike*, which the plan names as speaking against <<H3a>>. But this answer hangs on the large projects. With at most <<50>> statements from each project commands were corrected faster, {{h3a.capped:full}} times, and so it is under {{lots.h3a:k}} of {{lots.h3a:n}} other lots. Inside projects the ratio is {{h3a.inside:full}}, which leaves room for both. The plan gave this test a small chance to show an effect (@sec:plan). So we do not take it for a finding that the two are corrected equally fast.

**<<H3b>> held, with a condition.** [Stale versions were corrected more slowly than stale paths, at {{h3b:full}} times their rate]{.claim holds="h3b.hi < 1"}. With at most <<50>> statements per project the interval reaches <<1>>: {{h3b.capped:full}}.

## Which rule catches a stale path {#rules}

![](figures/rules.toml)

Of <<1,000>> uses of a path {{exposed.path.use:full}} were stale, of a command {{exposed.command.use:full}}, of a version {{exposed.version.use:full}}. No project carries this alone: the largest holds {{exposed.path.largest}}, {{exposed.command.largest}} and {{exposed.version.largest}} of the stale uses. The labels put what the program itself misses at about {{undetected.path}} of the stale paths, and cannot exclude much more (@sec:labels).

**The planned test: shown in the first sample, and by project in both** (<<H4>>). [The check after a change costs less than {{h4.margin}} checks per <<100>> uses more than a check every <<7 days>> in the first sample, and by project in both]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v"}. By use this is not shown in the second sample. The rule of the plan takes both samples together, and by it the test held. The plan had said that up to {{h4.margin}} more checks per <<100>> uses are too few to matter. That limit was chosen after the trial data had been seen, and it is more than the whole price of a check every <<7 days>>, {{ttl7.path.checks.use}} by use. By use the difference is {{h4.cohort:full}} in the first sample and {{h4.fresh:full}} in the second, so there it could be larger than that. It could be larger, too, if only the commits of coding agents count as uses, {{h4.agentuse:full}}, and in README and CONTRIBUTING, {{h4.docs:full}}. By project the check after a change is the cheaper one: the difference is {{h4.repo.cohort:full}} checks in the first sample and {{h4.repo.fresh:full}} in the second. In a quiet project fewer uses fall into <<7 days>>, so that rule checks at a larger share of them: {{ttl7.path.checks.repo}} checks per <<100>> uses by project against {{ttl7.path.checks.use}} by use.

**The price counts checks, not the noticing.** To know that a file came, went or moved one must compare commits. On our computer and local copies this took {{notice.one}} ms, more than the check itself with {{cost.path}} ms. So where the check only looks for the file, a check at every use is simpler and misses nothing that the program can see either. That is an inference from the price, for paths only. The choice between rules matters where a check is expensive, as for versions with {{cost.version}} ms, or for statements that need a model or a run.

**What the cheaper checks miss.** A check every <<7 days>> misses {{ttl7.path.missed.use:full}} of the stale uses by use and {{ttl7.path.missed.repo:full}} by project. [A check every <<30 days>> misses more than <<5%|limit fixed in the plan>>, by use and by project]{.claim holds="miss30.use.cohort.lo > 0.05 and miss30.use.fresh.lo > 0.05 and miss30.repo.cohort.lo > 0.05 and miss30.repo.fresh.lo > 0.05"}: by use {{miss30.use.cohort:full}} in the first sample and {{miss30.use.fresh:full}} in the second, by project {{miss30.repo.cohort:full}} and {{miss30.repo.fresh:full}}.

**Doubt without a check goes wrong more often than trust.** Trusting each path blindly errs at {{harm.never.path}} of <<1,000>> uses. Doubting each path older than <<30 days>> errs at {{harm.age30.path}}, nearly always by doubting a true one. A mark after a change to the file is the better doubt and errs at {{harm.flag.path}}: it catches {{flag.path.caught.use}} of the stale uses and doubts {{flag.path.alarm.use}} of the true ones. It catches less than the check after a change, since it ignores changes made before the statement was last edited. What counts as a change decides this. Our mark counts additions, deletions and renamings of the files that a path names or that lie in a folder which it names. If any edit of these files counts, the mark catches no more and doubts {{touch.path.alarm.use}} of the true uses, {{touch.path.alarm.repo}} by project. That is more than an age limit of <<30 days>> does ({{age30.path.alarm.use}} and {{age30.path.alarm.repo}}), and more than one of <<90 days>> ({{age90.path.alarm.use}} and {{age90.path.alarm.repo}}). This count takes a false doubt to be as bad as a missed stale statement. A reader for whom a stale one is much worse may weigh it otherwise.

**Commands and versions cost more.** What makes a command or a version false is an edit inside a file that changes for many other reasons. The check after a change then costs {{trigger.command.checks.use}} checks per <<100>> uses of a command and {{trigger.version.checks.use}} of a version. One check took {{cost.command}} ms for a command and {{cost.version}} ms for a version, on that computer.

@tab:rules in the appendix has each rule for paths.

## What became of each prediction {#predictions}

<<table:predictions>>

: All predictions of the plan {#tab:predictions .page note="In brackets 95% intervals. The answers come from the plan's own program. Alike: the interval includes 1 and lies between 0.67 and 1.50, which the plan names as speaking against H3a. No answer: it includes 1 and reaches beyond these limits. Not established: the answer hangs on one project. For H4 the two samples differ by use, so no common size is given."}

Two language models that saw only the questions foretold {{fore.r1:k}} of {{fore.r1:n}} results each, where guessing gives {{fore.guess}} (@sec:forecast); neither foresaw the rise in the same commit.

The plan also states what would refute the study as a whole: that among the rules without a check the choice changes fewer than <<1 in 1,000|limit fixed in the plan>> uses. The differences in @sec:rules are far above that.

## The same results with other choices {#choices}

Only {{choices.robust:k}} of {{choices.robust:n}} results keep direction, conclusion and size under every choice that we tried. Each main result was computed again with other choices: other weights, each sample alone, copies kept, looser or stricter matches, other uses. @tab:choices, @tab:choices-repair and @tab:choices-rules name for each of the {{choices.robust:n}} results the choices that change it. @fig:choices shows three. [Versions go stale faster than paths under each choice. The share of paths corrected in the same commit rises over all projects under each choice, but not inside projects: in {{choice.inside.open:k}} of {{choice.inside.open:n}} rows there the interval includes zero]{.claim holds="choice.faster.lowest.v > 1 and choice.rise.rest.v > 0 and choice.inside.open.v > 0"}. These are single direct commits, paths written before October <<2025>>, and the first sample with <<30 days>> and with <<60 days>> allowed. The price of the check after a change depends on what counts as a use.

![](figures/choices.toml)

**The label error.** The labels say how many events are wrong, not which. So events were undone at random and the whole analysis repeated, in nine patterns (@tab:scenarios). With the error as measured, {{e1.change:k}} of {{e1.change:n}} results change direction or conclusion. Among results about paths, only three change under any pattern: <<H2d>>, and the rise inside projects with <<30 days>> and with <<60 days>> allowed.

<<table:scenarios>>

: Results that change when label errors are put in {#tab:scenarios .page note="Each row undoes events at random in another pattern and repeats the whole analysis. For the patterns after the second row the errors are as many as at the upper end of the interval, or more in a part of the data."}

## The repaired program {#repaired}

The review of the programs came after the results (@sec:following). @tab:repaired has each main number both ways. Paths go stale a little faster with the repaired program, {{rep.rate26.path.fixed:full}} instead of {{rep.rate26.path:full}} in <<2026>>. The share corrected in the same commit starts lower and ends as high. The stale uses move most. For them, and for the shares stale after a year, the repaired number is an upper limit. [All {{rep.same}} answers in @tab:predictions stay the same]{.claim holds="rep.same.v == 11"}.

Two things move. <<H2d>> still has no answer, but it comes nearer to *alike*: without any one of {{rep.h2d.alike.fixed}} projects it is that, against {{rep.h2d.alike}} with the program of the plan. And with <<60 days>> allowed, [the rise for paths inside projects is just shown, {{rep.sixty.fixed:full}} points per quarter, but not with the measured label error put in, {{rep.sixty.error:ci}}]{.claim holds="rep.sixty.fixed.lo > 0 and rep.sixty.error.lo < 0"}. So it stays unclear.

<<table:repaired>>

: Each main number with the program of the plan and with the repaired one {#tab:repaired .page note="Both samples together, to compare the two programs; where the samples differ in size the plan gives no common size. In brackets 95% intervals, for ratios before the factor of the controls. The rates per 100 statement-months stand before that factor too, so their intervals can be a little narrower than those in @tab:rates. At most: the records do not say when the added stale statements were corrected, so they count as stale to the last day."}

The records leave three gaps. A new wording that had stood in the note before cannot be told from an old one. A path that opened only through a link when it was written stays false. And a path whose folder became a link is followed to that commit and no further.

## A second computation {#recount}

A second language model, <<Claude Sonnet 5.6|name of a model>>, computed the results again. It had the plan, a description of the data and the frozen records, and it saw no result on the new projects. It wrote programs of its own, and its numbers were locked before anyone compared them. All four tests got the same answer, and the same six findings held (@tab:recount). The rise for commands it calls *not replicated*, where the program of the plan says *not established*: inside projects neither shows it.

<<table:recount>>

: Main results, in this study and in the second computation {#tab:recount .page note="In brackets 95% intervals. Both samples together, to compare the two computations; where the samples differ in size the plan gives no common size. The words are those of the plan. The intervals of H2d, H3a and H3b in their first rows are widened by the factor of the controls, which each computation found for itself."}

A program put {{recount.agree:n}} numbers of the two side by side. {{recount.agree:k}} agree within narrow limits, which were set after the numbers were known. The other {{recount.differ}} have three reasons that we could show. First, the second model had no records of the trial projects, so it looked for copied files among the new projects alone. On the same files our program gives its numbers: {{recount.same:k}} of {{recount.same:n}} estimates are equal to within the last printed digit. Second, it kept `CONTRIBUTING.md` in two projects where our program leaves the file out. Third, the two computations drew different sets of <<50>> statements per project.

So the results do not hang on one program that reads the records. Whether the records are right this cannot show, since both computations started from the same ones. Two steps could not be done again: the search for copies among the trial projects, and the analysis with the real labels put in.

# The strongest objection {#objection}

*"Your program decides what is stale. Your winning rule runs your program. And you maintain a tool that is built on this rule. Of course it wins."*

The first half is right, and we do not offer it as a finding. That a check after a change misses nothing is true by construction. It would be true of a bad check as well.

What the data could have refuted is the price. The rule could have cost far more than a check every <<7 days>>, and for versions it does: {{trigger.version.checks.use}} checks per <<100>> uses against {{ttl7.version.checks.use}}. For paths it did not in the first sample, nor by project; by use in the second it may. The plan had fixed beforehand which price would count as too high. But that limit was chosen after the trial data had been seen, and those data left the answer open.

Three things stay open. The rule knows only changes that the check can see; if the labels are right it misses about {{undetected.path}} of the stale paths, and perhaps many more. A commit is not a reader: if agents read notes at other moments, the prices change, and with the commits of agents alone the test no longer holds with certainty. And a reader may prefer a simple rule. A check every <<50 commits>> needs no list of what a statement depends on, costs {{c50.path.checks.use}} checks per <<100>> uses, and catches {{c50.path.caught.use}} of the stale uses by use and {{c50.path.caught.repo}} by project. For a busy project that may be enough.

# Threats to validity {#limits .limits}

**What is measured.**

- *False is not harmful.* We watched files, not agents. A stale statement can be harmless, and a true one misleading.
- *A command is looked up, not run.* It counts as true if the project defines it, even if it fails. Commands that fail for other reasons are missed, so the rate for commands is a lower one.
- *Statements that the program cannot read are not counted,* most of all versions, of which it found fewer than half. If those go stale at another rate, our rates do not describe them.

**How well it is measured.**

- *The labels come from language models of one maker,* and no person checked any of them. If both models share a mistake, the error is larger than we say, in a direction that we do not know.
- *The labels are few.* They leave room for higher rates more than for lower ones.
- *Versions are the weak side.* The second program settles only {{second.stale.version.settled}} of the stale ones.
- *Few statements were seen for a full year:* {{year.path.followed:k}} paths, {{year.command.followed:k}} commands and {{year.version.followed:k}} versions. @fig:hundred lets the others count for as long as they were followed. If statements that are seen for a short time go stale at another rate later, the picture shifts.

**What it stands for.**

- *Public projects with notes files, up to <<lastday>>.* Nothing here speaks about private code. The two samples differ, and neither is a sample of all of GitHub.
- *Projects that had gone by then are missing,* {{n.gone}} of those drawn. If abandoned projects have worse notes, our rates are too low.
- *Merged commits hide steps.* Fewer of the breaks came as single direct commits at the end, {{style.mix.direct.y2026Q4}} against {{style.mix.direct.y2025Q4}}, and among those inside projects the interval of the rise includes zero. So we cannot rule out that the way of merging makes a part of it.
- *The background rose too.* In proportion the true paths beside a broken one left {{scale.gone.ratio}} times as often at the end as at the start, similar commits edited notes {{scale.like.ratio}} times as often and all commits {{scale.every.ratio}} times, against {{scale.corr.ratio}} times for corrections. The gap is wide in points and in odds, not in ratios (@tab:scales).

**Who measured.** The author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used. Rules, margins and tests were public before the run, and the data are released, so that others can choose otherwise.

# Changes from the plan {#deviations .deviations}

The plan is version <<1.2>> [@plan]. What went otherwise than planned, and what it did to the results:

1. *One control missed its aim, with no effect on the results.* We expected none of the statements that cannot break to go stale. One of {{n1:n}} did. In `plasmicapp/plasmic` one commit deleted `AGENTS.md`, a link to another file, and the next one, seven seconds later, gave the other file this name. For one commit the file was gone. The program read it rightly. The limit at which no result would have been computed, <<1%|limit fixed in the plan>>, is far away.
2. *The labels were scored eight seconds before they were committed.* The plan has the other order. The answers had been final for ten minutes, and the scores made again from the commit are the same. No effect.
3. *Notes that began under another name, with no effect on the results.* The plan does not say what holds while a file has a name that is no notes file's. We counted such statements. In <<27|count from the record of deviations>> projects README and CONTRIBUTING were watched from too early a commit, which added <<96|count from the record of deviations>> statements that should not count. Without all of these {{named.differ:n}} results were computed again, and {{named.differ:k}} differ, <<H2d>> among the {{named.differ:n}}.
4. *A guard was repaired while the data were collected.* It would have stopped the analysis at projects that no longer exist. No number can change through this.
5. *A third kind of time limit got a second attempt.* The list of projects to try again had left one kind out. One project was affected.
6. *A rule of the trials with planted answers failed.* It had allowed too few false alarms for the number of trials. A larger trial, written down before it ran, gave <<5.3%|result of the larger trial, in the plan's record>> false alarms at a level of <<5%|level fixed in the plan>> over all sets, but <<6.9%|result of the larger trial, in the plan's record>> in those where all three tests could run. The tests were kept as they are. This was before the date of the plan and is told in it.
7. *Two more changes came before the date of the plan.* The check of <<100>> items by the author was dropped, so no label was checked by a person. And the two passes over the trial data were compared before the last was finished, so the rules for the label error were written with those numbers known.
8. *The forecasts were compared with the trial data later than planned,* so that the model that ran the study did not know them. The rule of comparison is the same.
9. *Five analyses were added after the results were known:* @fig:hundred, the count by commit in @sec:same, the fate of paths taken out, the outcomes dealt out by lot, and the rise in each sample with days allowed (@tab:grace). They answer no prediction.
10. *The second computation was added* (@sec:recount). Three more analyses came after it: the rise for old statements, the rise in a fixed set of projects, and other lots of <<50>> statements per project.
11. *Analyses after a review of the finished text.* These are the true paths beside a broken one, the kinds of commits, the base rate of edits, the notes that ended, the labels on corrections, the repaired program, and four small analyses: finds elsewhere, the time to notice a change, @tab:starting and the paths false when written. Definitions, and what each outcome would change in this text, were stamped before the numbers. In three points we did not keep to that file. It said that the author of the program would not label, and the model that finished the program made the second pass over the corrections; the first pass alone gives {{fix.first:kn}}. It promised the shares among commits that edited the notes, and our first text left them out until a reader found the gap. And @tab:starting asks for statements written early enough, not for statements still followed. Two analyses came later and have no such stamp: the three scales of @tab:scales, and the breaking commits without a partner.
12. *The program that prints each prediction beside its answer was written after the results.* The answers come from the program that was public before.
13. *Figures.* The plan lists <<13|number of planned figures>> figures. This paper shows a selection, two of them drawn anew, and the tables of @sec:all-choices take the place of the largest. All are released.

# Conclusion {#conclusion .conclusion}

Of the statements that were true when written, few paths and more of the versions were stale a year later. Paths did not break less often at the end of <<2026>> than a year before. But the commit that broke one now mostly corrected it as well. In part more of these commits touch the notes at all. Why, we do not know, and inside projects the rise is not shown for single direct commits or for paths written before October <<2025>>. [Checking a path again after a change finds what a check every <<7 days>> misses, for little more or for less in the first sample and by project; by use in the second sample the price may be higher]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. Doubting a path for its age alone does more harm than good if a false doubt is as bad as a missed error. [All this is what a program can see. It was checked with labels that language models made, and these leave room for higher rates.]{.limit}

# Statements {#statements .unnumbered}

**Data and code.** The plan, the programs, the lists of projects, each statement with its commits, the labels of each pass and all results are released with this paper: <<address>>. The text of the lines is not, because some of them hold addresses. So the records with the time stamp are held back, and their hashes are released.

**Interests.** The author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used. The language models that did much of the work are made by Anthropic.

**Time stamps.** A hash of the {{n.drawn}} frozen project records was sent to public time-stamp servers at <<00:59>> UTC on <<25 December 2026>>; the time of its Bitcoin block is <<01:04>>. The labels have no public time stamp. By our own log they were committed at <<01:27>>, and the results were computed from <<01:44>> on. That the labels came before the results rests on this log alone.

**Funding.** None.

**Use of AI.** The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. Language-model agents wrote code, ran the experiments, made labels and reviewed drafts, as stated in each section. @sec:who names the models.

# Appendix {#appendix .unnumbered}

## The predictions in the exact words of the plan {#exact}

<<table:exact>>

: Each prediction as the plan judges it, what would speak for it and against it, and the answer {#tab:exact .page note="Hypotheses carry the names of the plan. Supported and replicated are the plan's words for what the text calls held, undecided for no answer. A claim is a statement, instruction files are notes files, a hazard is a rate of going stale, repair is a later correction, a time-to-live is a check after so many days, and the structural touch flag is the mark after a change."}

## What two readers foretold {#forecast}

Before the run, two language models got <<17|number of questions in the forecast packet>> questions with several answers each, the definitions, and no result. Their answers were sealed. Each had {{fore.r1:k}} of {{fore.r1:n}} right, and guessing gives {{fore.guess}} on average. What both foretold we call *measured*, not discovered. These are {{fore.both:k}} results. Among them are that versions go stale fastest, that the first weeks are the riskiest and how high the rate for paths is. The last is that with both samples together nothing clear is left with <<60 days>> allowed inside projects. Neither foretold that the share corrected in the same commit would rise, nor how high it would be at the end. The forecasts were scored with a program and rules that were fixed before the readers had the packet. The readers were Claude Sonnet 5.6 and Claude Opus 5.6, the model that finished the study, each in a session that saw only the packet. Two models of one maker are weak evidence for what a reader could have known. The released files hold each question with both answers.

## Every rule for paths {#all-rules}

<<table:rules>>

: What each rule catches and costs, for paths {#tab:rules .page note="Without intervals; the released tables have them. The models confirmed 88 of 105 stale paths in both sets of labels. The labels estimate that the program misses about 6% of the stale paths. The largest project holds 7% of the stale uses."}

## Every main result and the choices that change it {#all-choices}

<<table:choices_rates>>

: Results about truth and going stale, and each choice under which one leaves its interval or changes its conclusion {#tab:choices .page note="In brackets 95% intervals, before the factor of the controls, so those of the rates can be a little narrower than in @tab:rates. Where the samples differ in size, the main analysis is not to be read as a common size; the rows for each sample alone stand beside it. The share false at the newest commit is shown because the plan asks for it, and we make no statement from it; where the upper end is more than three times the lower, only the interval stands, as the plan wants."}

<<table:choices_repair>>

: The same for corrections, in the same commit and later {#tab:choices-repair .page note="In brackets 95% intervals, before the factor of the controls."}

<<table:choices_rules>>

: The same for the rules {#tab:choices-rules .page note="In brackets 95% intervals, before the factor of the controls, so they can be a little narrower than those in @sec:rules and @tab:predictions. The other side: the interval lies on the other side of the value at which nothing differs, or of the margin."}
