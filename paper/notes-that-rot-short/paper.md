::: abstract
Notes files for coding agents (`AGENTS.md`) name paths, commands and versions that can go stale. A program followed {{n.statements}} of them, true when written, in {{n.holding}} public projects. An estimated {{year.path.in100}} in [100]{.typed reason="unit in which shares are told"} paths and {{year.version.in100}} in [100]{.typed reason="unit in which shares are told"} versions are false and still there a year later, all dates mixed. [The share of broken paths that the breaking commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but inside projects this is not shown for single direct commits ({{style.direct.inside}} points per quarter, {{style.direct.inside:ci}}) or for paths written before October [2025]{.typed reason="a year of the calendar"}]{.claim holds="slope.path.same.lo > 0 and slope.path.same.inside.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0 and old.path.inside.lo < 0 and old.path.inside.hi > 0"}. If later corrections count too, the rise is smaller. [Checking a path after its file or the notes changed finds what a check every [7 days]{.typed reason="parameter of a rule, fixed in the plan"} misses, for at most {{h4.margin}} more checks per [100]{.typed reason="unit in which shares are told"} later commits: shown in one of two samples, and in both if projects count equally]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. [The labels were made by language models, and no person checked any of them. By these labels, paths and commands could go stale up to {{times.path}} and {{times.command}} times as fast as counted.]{.limit}
:::

# The answer {#answer}

*Notes files* such as `AGENTS.md` and `CLAUDE.md` tell a coding agent about a project. When a task needed something in them that was out of date, agents often followed it [@mehtiyev2026stale]. We asked how often that happens, whether it is corrected, and when a check pays.

**The words.** A *statement* is a file path, a command or a version in a notes file. A program looks up in the project whether it is *true* or *false*; what it cannot check is left out. A later commit can *break* a true statement. If the statement still stands after that commit, it is *stale*. A *use* is any later commit while the statement is there. It does not mean that an agent read it: nobody records that. *By use* counts each use the same, so busy projects weigh most. *By project* counts each project the same.

**An example, made up.** The notes say "Tests live in `tests/unit`". A commit moves that folder to `checks/fast` and leaves the notes alone. The path is now stale, and each commit from then on is a use of a stale path. Had the same commit changed the notes, the path would have been *corrected in the breaking commit*.

![](figures/hundred.toml)

@fig:hundred is an estimate, not one real year. It holds only statements true when written, so it is not the chance that a statement in your notes is false. Few statements were followed for a full year: {{year.path.followed:k}} paths, {{year.command.followed:k}} commands and {{year.version.followed:k}} versions. [Of the versions written in the last quarter of [2025]{.typed reason="a year of the calendar"}, {{start.version.y2025Q4.d365}} were stale a year later]{.claim holds="start.version.y2025Q4.d365.v > year.version.still.v"}. For {{ended.path}} of all paths the commit that broke them also ended the whole notes file; they count as taken out.

**How sure is this?** Two language models read a random sample of the changes that the program found. They confirmed {{lab.new.path.event:kn}} for paths ([95%]{.typed reason="level of the intervals, fixed in the plan"} interval {{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). The program also misses some. So paths could go stale up to {{times.path}} times as fast as counted, commands {{times.command}} times and versions {{times.version}} times. For paths this upper end rests on {{missed.path:k}} of {{missed.path:n}} labels.

## What to do {#advice}

We replayed the checks of advice [2]{.typed reason="number of a point in the list"} on real histories. Advice [3]{.typed reason="number of a point in the list"} to [5]{.typed reason="number of a point in the list"} were not tested, and none of this was tried out with agents.

1. *Check a path each time a person or an agent is about to rely on it, if the check only looks for the file.* Such a check took {{cost.path}} ms in local copies, so checking less often saves little. We infer this from the price, for paths only. The author maintains Holdfast, a tool that does this, and so has an interest in it. No alarm does not mean true: our program is silent if a moved file keeps its name, if a command exists and fails, or if it cannot read the statement.
2. *If a check is expensive, run it after a change.* A change means that the notes were edited, or that a file which the path names, or one in a folder that it names, was added, deleted or renamed. For paths, to compare, it costs {{trigger.path.checks.use}} checks per [100]{.typed reason="unit in which shares are told"} uses, {{trigger.path.checks.repo}} in the average project; for commands {{trigger.command.checks.use}}, for versions {{trigger.version.checks.use}}. To list what changed between two commits took {{notice.one}} ms in the middle case, in local copies: `git diff-tree -r --name-status --no-renames OLD NEW` marks added files A, deleted ones D and a renamed one as both. If you cannot watch changes, a check every [50 commits]{.typed reason="parameter of a rule, fixed in the plan"} costs {{c50.path.checks.use}} and misses {{c50.path.missed.use}} of the uses of stale paths, but {{c50.path.missed.repo}} in the average project.
3. *Correct a statement in the commit that breaks it.* If that commit did not, {{unrepaired.path}} of the paths were still stale at the end of our data, or {{unrepaired.path.strict}} if the removal of a whole notes file is no correction. Price: one line of text.
4. *Check a statement when you write it, and read before you delete.* Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them; by the few labels {{wrote.lo}} to {{wrote.hi}} of these really were. Of {{lab.new.false:n}} statements that it called false from the start, the labels found only {{lab.new.false:k}} false. Price: one check, and one reading for each alarm.
5. *Name the file that states a version, not the version.* Versions went stale fastest. Price: one more file to open. We did not test this.

# What was known {#known}

Ghimire and Damian followed paths before us [@ghimire2026map]. They saw that paths go stale early, and that most corrections come in the breaking commit, by our arithmetic for about [37 in 100]{.typed reason="61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source"} broken paths. They also found a checker mostly right about paths that became false, and mostly wrong about paths that never were true. Treude and Baltes found stale references in [23.0%]{.typed reason="number from the cited source"} of projects, which they call a feasibility signal [@treude2026contextrot]. Rules for trusting a stored note have been compared on made-up changes [@singh2026churnbench; @ren2026certificate]. New here are the change over time, commands and versions, and a comparison of such rules on real histories. We tried none of the existing tools that check paths [@ctxlint; @agentslint].

# How we measured {#method}

**Projects.** The *first sample* is [2,000]{.typed reason="size of each sample, fixed in the plan"} projects drawn by lot from a public list of projects with notes files [@galster2026dataset]. The *second sample* is [2,000]{.typed reason="size of each sample, fixed in the plan"} drawn in December [2026]{.typed reason="a year of the calendar"} from GitHub's search. Neither stands for all of GitHub. {{n.repos}} projects could be analysed.

**Statements.** The program looks up each statement at every commit of the main branch. A path is true if the file or folder is there, a command if the project defines it, a version if the version that the project states allows it. The rule for paths is loose: a file elsewhere with the same bare name counts too. Without such finds {{strict.rate26.path}} instead of {{rate26.path}} of [100]{.typed reason="unit in which shares are told"} paths would go stale per month in [2026]{.typed reason="a year of the calendar"}, and {{strict.once.path}} instead of {{once.path}} of the broken ones would be corrected in the breaking commit.

**A repaired program.** A review after the results found three faults in the program. The program of the plan stays the main one, and a repaired one stands beside it. All {{rep.same}} answers in @tab:predictions stay the same. With it, the share of broken paths corrected in the breaking commit rises from {{rep.rise.path.y2025Q4.fixed}} to {{rep.rise.path.y2026Q4.fixed}}% over the five quarters, instead of {{rep.rise.path.y2025Q4}} to {{rep.rise.path.y2026Q4}}%. Of [1,000]{.typed reason="unit in which shares are told"} uses of a path at most {{rep.exposed.path.fixed}} are stale with the repaired version, against {{rep.exposed.path}}.

**Labels.** Two language models, Claude Sonnet 5.6 and Claude Opus 5.6, labelled the samples, and Claude Haiku 5.5 decided where they differed; Opus had finished the program. The program is mostly right that a statement *became* false. About statements that it calls false from the start it is mostly wrong, so we give no share of paths that are false today. A second program without a model, partly tuned to labels, could settle {{second.stale.path.settled}} of the stale paths and contradicts {{second.stale.path.against}} of those, but [only {{second.stale.version.settled}} of the versions, and contradicts {{second.stale.version.against}}]{.claim holds="second.stale.version.against.v > second.stale.path.against.v"}.

**The plan** was public before the first new project was opened [@plan]. It says that up to {{h4.margin}} more checks per [100]{.typed reason="unit in which shares are told"} uses are too few to matter. That limit was chosen after the results on the trial projects were seen. Claude Sonnet 5.6 computed the results again with programs of its own, but for two steps that it could not redo. All four tests got the same answer. Brackets hold [95%]{.typed reason="level of the intervals, fixed in the plan"} intervals.

# Results {#results .results}

## Versions go stale fastest {#stale}

[Versions went stale {{faster.cohort}} ({{faster.cohort:ci}}) times as fast as paths in the first sample and {{faster.fresh}} ({{faster.fresh:ci}}) times in the second]{.claim holds="faster.cohort.lo > 1 and faster.fresh.lo > 1"}. The samples differ too much for one common number. [In the first sample {{rate26.path.cohort}} ({{rate26.path.cohort:ci}}) of [100]{.typed reason="unit in which shares are told"} paths went stale per month of [2026]{.typed reason="a year of the calendar"}, in the second {{rate26.path.fresh}} ({{rate26.path.fresh:ci}})]{.claim holds="rate26.path.fresh.lo > rate26.path.cohort.hi"}. In both together the rate fell from quarter to quarter: {{rate.path.y2026Q1}}, {{rate.path.y2026Q2}}, {{rate.path.y2026Q3}} and {{rate.path.y2026Q4}}. [A path is most at risk early: in its first [30 days]{.typed reason="parameter of a rule, fixed in the plan"} its rate is {{early}} ({{early:ci}}) times that of days [31 to 180]{.typed reason="days, fixed in the plan"}]{.claim holds="early.lo > 1"}.

## Paths are corrected sooner {#same}

![](figures/rise.toml)

The breaking commit now corrects most of the paths that it breaks (@fig:rise). The share rose in both samples, also inside projects (@tab:grace).

**Are these corrections?** Mostly yes. Two language models called {{fix.all:kn}} of them real corrections ({{fix.all:ci}}). One of the two had finished the program, although our own rule had excluded it. The other alone said {{fix.first:kn}}. Both saw the commit message. No person checked. In each quarter {{fix.q.lo:k}} or {{fix.q.hi:k}} of {{fix.q.lo:n}} were called real, and {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}} if each unsure answer counts against us. Thirty per quarter are too few to show a trend.

**Where does the rise come from?** In part, more breaking commits touch the notes at all. For {{plac.edited.y2025Q4}} of the broken paths they did so in the first quarter, for {{plac.edited.y2026Q4}} in the last. [Among those edits that had a true path beside the broken one, the share corrected rose from {{plac.among.y2025Q4}} to {{plac.among.y2026Q4}}, inside projects by {{plac.among.corrected.inside}} ({{plac.among.corrected.inside:ci}}) points per quarter]{.claim holds="plac.among.corrected.inside.lo > 0 and plac.corrected.inside.v > plac.among.corrected.inside.v"}, against {{plac.corrected.inside}} for all broken paths with a true path beside them. An edit may itself be the correction, so this says where the rise lies and not why it came.

**Are notes just rewritten more often?** That is not all of it. [Inside projects corrections rose faster than the true paths beside them left, by {{plac.difference.inside}} ({{plac.difference.inside:ci}}) points per quarter]{.claim holds="plac.difference.inside.lo > 0"}. But in the second sample those true paths left more often over time too, and all commits edited notes {{scale.every.ratio}} times as often at the end as at the start. And as a ratio the two are closer: corrections went up {{scale.corr.ratio}} times, the true paths {{scale.gone.ratio}} times. We compared ratios only after seeing the data.

**Where is it not shown?** Three places matter most, all inside projects. [One is single direct commits, without a merge or a pull-request number: {{style.direct.inside}} ({{style.direct.inside:ci}}) points per quarter]{.claim holds="style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. They broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end, so a part of the rise may be the way in which commits are merged. [Another is paths written before October [2025]{.typed reason="a year of the calendar"}: {{old.path.inside}} ({{old.path.inside:ci}})]{.claim holds="old.path.inside.lo < 0 and old.path.inside.hi > 0"}. So a part of it may come from statements and projects that enter later. [The third is the first sample, once corrections up to [30 days]{.typed reason="parameter of a rule, fixed in the plan"} later count too]{.claim holds="slope.path.d7.inside.cohort.lo > 0 and slope.path.d30.inside.cohort.lo < 0 and slope.path.d60.inside.cohort.lo < 0"}. So paths are corrected *sooner*. We do not say that more are corrected in the end, and we cannot say why.

| A correction counts within | First sample | Second sample |
|:----------------------|----------------:|----------------:|
| the same commit | {{slope.path.same.inside.cohort}} ({{slope.path.same.inside.cohort:ci}}) | {{slope.path.same.inside.fresh}} ({{slope.path.same.inside.fresh:ci}}) |
| [7 days]{.typed reason="parameter of a rule, fixed in the plan"} | {{slope.path.d7.inside.cohort}} ({{slope.path.d7.inside.cohort:ci}}) | {{slope.path.d7.inside.fresh}} ({{slope.path.d7.inside.fresh:ci}}) |
| [30 days]{.typed reason="parameter of a rule, fixed in the plan"} | {{slope.path.d30.inside.cohort}} ({{slope.path.d30.inside.cohort:ci}}) | {{slope.path.d30.inside.fresh}} ({{slope.path.d30.inside.fresh:ci}}) |
| [60 days]{.typed reason="parameter of a rule, fixed in the plan"} | {{slope.path.d60.inside.cohort}} ({{slope.path.d60.inside.cohort:ci}}) | {{slope.path.d60.inside.fresh}} ({{slope.path.d60.inside.fresh:ci}}) |

: The more days a correction may take, the smaller the rise {#tab:grace note="Rise of the share of broken paths corrected in time, inside projects, in percentage points per quarter, with 95% intervals. Counted for each sample alone after the results were known. With 60 days the last quarter rests on {{intime.path.d60.y2026Q4:n}} of {{rise.y2026Q4:n}} broken paths."}

## When to check a path {#rules}

![](figures/rules.toml)

We replayed each rule on the real commits (@fig:rules). A check after a change misses nothing that the program can see, by construction: "stale" means that this check fails. Only its price is a finding.

**The price.** The plan compared it with a check every [7 days]{.typed reason="parameter of a rule, fixed in the plan"}: the first use after that time checks again. That rule costs {{ttl7.path.checks.use}} checks per [100]{.typed reason="unit in which shares are told"} uses and misses {{ttl7.path.missed.use}} of the uses of stale paths, or {{ttl7.path.checks.repo}} and {{ttl7.path.missed.repo}} by project. [By use the difference is {{h4.cohort}} ({{h4.cohort:ci}}) checks in the first sample, below the limit of {{h4.margin}}, and {{h4.fresh}} ({{h4.fresh:ci}}) in the second, where it may be higher than that]{.claim holds="h4.cohort.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}. So it may if only the commits of coding agents count as uses. [By project the check after a change is the cheaper one in both samples]{.claim holds="h4.repo.cohort.hi < 0 and h4.repo.fresh.hi < 0"}.

**Doubt without a check** is a poor guide, if a false doubt is as bad as a missed error. To doubt each path older than [30 days]{.typed reason="parameter of a rule, fixed in the plan"} rejects {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones. To doubt a path once what it names was added, deleted or renamed, after the last edit of the statement, rejects {{flag.path.alarm.use}} and misses more than a check would. If an edit inside a named file counts as a change too, it rejects {{touch.path.alarm.use}}.

## What became of each prediction {#predictions}

[Of [four]{.typed reason="the number of tests in the plan"} planned tests two held with a condition, one found the two rates alike, with a condition, and one gave no answer (@tab:predictions)]{.claim holds="h3a.lo > 0.67 and h3a.hi < 1.5 and h3a.capped.lo > 1"}. Of seven findings that we had seen before on trial projects, six held.

| The plan predicted | We found | Answer |
|:------------------------------------|:------------------------------------|:-----------|
| **Open when the plan was fixed** | | |
| Paths in README and CONTRIBUTING go stale at another rate than in notes files | Equal and quite different rates both fit the data; faster in README and CONTRIBUTING if no project counts with more than [50]{.typed reason="a limit fixed in the plan"} | no answer |
| Stale commands are corrected faster than stale paths | About as fast; faster if no project counts with more than [50]{.typed reason="a limit fixed in the plan"} of each | alike, with a condition |
| Stale versions and stale paths are corrected at different rates | Versions more slowly; not shown if no project counts with more than [50]{.typed reason="a limit fixed in the plan"} | held, with a condition |
| A check after a change costs at most {{h4.margin}} checks per [100]{.typed reason="unit in which shares are told"} uses more than one every [7 days]{.typed reason="parameter of a rule, fixed in the plan"} | Yes in the first sample, and by project in both; not shown by use in the second, nor if only agents' commits count as uses | held, with a condition |
| **Seen on the trial projects before, tried again** | | |
| Versions go stale faster than paths | Yes, in both samples | held |
| A path goes stale most easily in its first [30 days]{.typed reason="parameter of a rule, fixed in the plan"} | Yes, in both samples | held |
| The breaking commit corrects more of the broken paths than before | Yes; inside projects not shown for single direct commits, for old paths, or in the first sample with [30 days]{.typed reason="parameter of a rule, fixed in the plan"} allowed | held, with a condition |
| The same for commands | One project decides the answer | not established |
| A check every [30 days]{.typed reason="parameter of a rule, fixed in the plan"} misses more than [5%]{.typed reason="limit fixed in the plan"} of the stale uses of paths | Yes, in both samples | held |
| Doubting a path after a change doubts fewer true ones than doubting it after [30 days]{.typed reason="parameter of a rule, fixed in the plan"} | Yes, if only added, deleted and renamed files count as a change | held |
| The same against [90 days]{.typed reason="parameter of a rule, fixed in the plan"} | Yes, under the same condition | held |

: All predictions of the plan {#tab:predictions .page note="The answers come from the plan's own program; the full version has the numbers. Alike: the interval of the ratio includes 1 and lies between 0.67 and 1.50, which the plan names as speaking against the prediction. No answer: it includes 1 and reaches beyond these limits. Not established: the answer hangs on one project."}

# What these numbers do not say {#limits .limits}

- A statement that the program cannot read is not counted. A true statement can still be useless.
- We watched files, not agents. Whether a stale statement does harm is not measured here.
- All this is about the main branches of public projects, up to [23 December 2026]{.typed reason="the last day of the data, fixed in the plan"}.
- The labels are few and come from related models. If these share a mistake, the error is larger than we say.

# Changes from the plan {#deviations .deviations}

These came after the results were known: @fig:hundred, the shares by the quarter of writing, @tab:grace, the paths false when written, the time to list changes, the repaired program, the labels on corrections, the ratios, and the analyses of true paths, edited notes, kinds of commits and old paths. For all but the figure, the table, the ratios and the old paths we had stamped the definitions beforehand. Not every stamped rule was kept, above all who labels (@sec:same). One control missed its aim: of {{n1:n}} statements that should never go stale, {{n1:k}} did. The full version lists all changes.

# What follows {#conclusion .conclusion}

Of the statements that were true when written, few paths and more of the versions were stale a year later. [A check after a change finds what a check every [7 days]{.typed reason="parameter of a rule, fixed in the plan"} misses, for little more or for less in the first sample and by project; by use in the second sample the price may be higher]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. The commit that breaks a path corrects it more often than before, but inside projects this is not shown for single direct commits or for old paths, and the reason is open. [All this is what a program can see, checked with labels that language models made. The true rates may be higher.]{.limit}

# Statements {#statements .unnumbered}

**Data and code** are released with this paper: https://github.com/gallowforge/notes-that-rot. **Interests:** the author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used. **Time stamps:** a hash of the project records was sent to public time-stamp servers before the results were computed. That the labels were final before then rests on our own log alone. **Use of AI:** The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. Language-model agents wrote code, ran the experiments, made labels and reviewed drafts, as stated in each section. Claude Fable 5.2 wrote the first version of the program and of the plan, ran the trial and made the first search of related work. Claude Opus 5.6 finished the program and the plan, reviewed the plan in sessions of its own, ran the study, wrote this text and made one pass of each set of labels. Claude Sonnet 5.6 made the other pass and the second computation, and Claude Haiku 5.5 decided where they differed on the new projects. As far as our records show, no person has read the programs line by line, checked a label or compared each citation with its source.
