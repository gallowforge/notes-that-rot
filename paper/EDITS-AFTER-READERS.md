# Changes of both texts after seven readings

25 December 2026. Four language models read the finished text: a critic (REVIEW-3), a check against the records (CHECK), a check of the cited works (CITATIONS) and a newcomer (READER). This list holds each change of the sources in `paper/src/` that followed, with the words before and after. `{{name}}` is a number that the build puts in. Decisions are those on the answers to the critic. *Room* means that the short version had to fit its pages. Tables are filled by programs: `tables.py` got three new tables (scales, kinds of commits, the repaired program) and one by quarter of writing, and gives only the interval for two shares, as the plan asks. Figure 2 was drawn anew with the true paths beside the broken ones.

## 1. `paper/src/short.md`

*Asked for by:* decision 1; CHECK 1, 6, 12; READER C1; M4, M7. *What changed:* counts projects that hold a statement; says that the year is a later count; gives the rise with the number that weakens it; gives H4 by sample; H3a is not settled.

Old:

~~~text
in {{n.repos}} public projects. After a year about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions were wrong and still there. [The share of broken paths that the same commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters]{.claim holds="slope.path.same.lo > 0 and slope.path.same.inside.lo > 0"}; the rise is smaller if corrections within <<7|parameter of a rule, fixed in the plan>> or <<30 days>> count, and unclear with <<60|parameter of a rule, fixed in the plan>>. [Checking a path again when its file came, went or moved, or the notes were edited, cost at most {{h4.margin}} per <<100>> uses more than checking every <<7 days>>]{.claim holds="h4.use.hi < h4.margin.v and h4.repo.hi < h4.margin.v"}, but may cost more in one of two samples. Of <<4>> planned tests two held with a condition, one was refuted, one gave no answer.
~~~

New:

~~~text
in {{n.holding}} public projects. By a later count, about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions were wrong and still there after a year. [The share of broken paths that the same commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but among single direct commits inside projects by {{style.direct.inside:full}} points per quarter, an interval that includes zero: there we cannot tell]{.claim holds="slope.path.same.lo > 0 and slope.path.same.inside.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. With <<7|parameter of a rule, fixed in the plan>> or <<30 days>> to correct it the rise is smaller, with <<60|parameter of a rule, fixed in the plan>> unclear. [Checking a path again when its file came, went or moved, or the notes changed, costs at most {{h4.margin}} checks per <<100>> uses more than one every <<7 days>> in the first sample, and by project in both]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}, not by use in the second. Of <<4>> planned tests two held with a condition, one is not settled, one gave no answer.
~~~

## 2. `paper/src/short.md`

*Asked for by:* CITATIONS 8. *What changed:* the source says that agents used the line when the task required it, and not always.

Old:

~~~text
When a task touched a line that was out of date, agents followed the line [@mehtiyev2026stale].
~~~

New:

~~~text
When a task needed a line that was out of date, agents often followed it [@mehtiyev2026stale].
~~~

## 3. `paper/src/short.md`

*Asked for by:* M6; READER D1; CHECK 2; READER E2; M5. *What changed:* says what the picture leaves out; the raw share of paths that went with the note; intervals beside the labels; what the upper end hangs on.

Old:

~~~text
Most others were never wrong; {{year.path.ended}} of all paths left with the whole file, in the commit that would have made them wrong. A program counted this. Two language models read a random sample of the changes that it found, and a third decided where they differed. They confirmed {{lab.new.path.event:kn}} for paths, {{lab.new.command.event:kn}} for commands and {{lab.new.version.event:kn}} for versions. The program also misses some: the rates could be up to {{times.path}} (paths), {{times.command}} (commands) and {{times.version}} times (versions) as high.
~~~

New:

~~~text
The picture holds only lines that were true when written, of all ages and dates together. So it is not the chance that a line in your notes is wrong. [Of the versions written in the last quarter of <<2025>>, {{start.version.y2025Q4.d365}} were wrong and still there a year later]{.claim holds="start.version.y2025Q4.d365.v > year.version.still.v"}. Of all paths, {{ended.path}} went when the commit that broke them also ended the whole notes file.

A program counted this. Two language models read a random sample of the changes that it found, and a third decided where they differed. They confirmed {{lab.new.path.event:kn}} for paths ({{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). The program also misses some: the rates could be up to {{times.path}} (paths), {{times.command}} (commands) and {{times.version}} times (versions) as high. For paths this upper end hangs on {{missed.path:k}} of {{missed.path:n}} labels.
~~~

## 4. `paper/src/short.md`

*Asked for by:* M4 and critic's Practice; decisions 6 and 7; CHECK 14, 15; READER A, D4, D5, E4, E6. *What changed:* a look at every use comes first, marked as an inference; no alarm is not proof; the end of a note as repair is told; checking at write time with its range; the age limit is for paths, by use.

Old:

~~~text
1. *Check a path again after an edit of the notes, and after a file that it names, or one in a folder that it names, is added, deleted or renamed.* This misses nothing that our program can see. Price: {{trigger.path.checks.use}} checks per <<100>> uses of a path ({{trigger.path.checks.repo}} in the average project), {{cost.path}} ms each. A check every <<7 days>> costs {{ttl7.path.checks.use}} ({{ttl7.path.checks.repo}}) and misses {{ttl7.path.missed.use}} ({{ttl7.path.missed.repo}}) of the stale uses.
2. *Correct the note in the commit that breaks it.* Price: a line. Of the paths left wrong, {{unrepaired.path}} had not been put right by the end.
3. *Name the file that states a version, not the version.* Price: one more file to open. We did not test this.
4. *Do not doubt a line for its age alone.* Beyond <<30 days>> this casts out {{age30.path.alarm.use}} of the uses of true paths and misses {{age30.path.missed.use}} of the stale ones.
5. *Do not delete what a scan calls wrong* unread. Of what our program called false when written, {{lab.new.false:kn}} were false.
~~~

New:

~~~text
1. *Check a path at every use, if the check is a look in the files.* One look took {{cost.path}} ms on our computer, so a rule for when to look saves little. This is for paths only, inferred from the price and not tested.
2. *Where a check is dear, run it after an edit of the notes, and after a file that the path names, or one in a folder that it names, is added, deleted or renamed.* By construction this misses nothing that our program can see. Price: {{trigger.path.checks.use}} checks per <<100>> uses of a path ({{trigger.path.checks.repo}} in the average project), and {{notice.one}} ms to compare two commits, on this computer and local copies.
3. *Do not read silence as proof.* A moved file that the program finds elsewhere, a command that exists and fails, and a line that it cannot read raise no alarm.
4. *Correct the note in the commit that breaks it.* Price: a line. Of the paths that the breaking commit left wrong, {{unrepaired.path}} were not put right by the end, or {{unrepaired.path.strict}} if the end of a whole notes file is no repair.
5. *Check a line when you write it, and do not delete unread what a scan calls wrong.* Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them; by the few labels, anywhere between {{wrote.lo}} and {{wrote.hi}} really were.
6. *Name the file that states a version, not the version.* Price: one more file to open. We did not test this.
7. *Do not doubt a path for its age alone.* By use, a limit of <<30 days>> rejects {{age30.path.alarm.use}} of the uses of true paths and misses {{age30.path.missed.use}} of the stale ones. This weighs a false doubt like a missed error.
~~~

## 5. `paper/src/short.md`

*Asked for by:* CITATIONS 1, 2, 3, 5, 10. *What changed:* like is compared with like; the first measurement of the same-commit share is credited; Treude and Baltes are quoted for the number they meant; no claim that anyone was first.

Old:

~~~text
Ghimire and Damian found that [0.99]{.typed reason="number from the cited source"} of <<100>> path statements went stale per month, and that [61%]{.typed reason="number from the cited source"} of the stale ones were fixed, over a few months [@ghimire2026map]. They were also the first to report that a checker is right about most paths that *became* wrong ([30 of 32]{.typed reason="number from the cited source"}) and wrong about most that never were right ([31%]{.typed reason="number from the cited source"} real). Our labels repeat this. Treude and Baltes found [1.27%]{.typed reason="number from the cited source"} of references stale and call that a sign that the method works, not a rate [@treude2026contextrot].
~~~

New:

~~~text
Ghimire and Damian found that [0.99]{.typed reason="number from the cited source"} of <<100>> path statements went stale per month, counting those corrected at once, and that [61%]{.typed reason="number from the cited source"} of these were fixed, most fixes in the same commit [@ghimire2026map]. So they measured this correction before us, by our arithmetic from their figures in about [37 in 100]{.typed reason="61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source"} cases; new here is its change over time. They also reported that a checker is right about most paths that *became* wrong ([30 of 32]{.typed reason="number from the cited source"}) and wrong about most that never were right ([31%]{.typed reason="number from the cited source"} real). Our labels show this again. Treude and Baltes found stale references in [23.0%]{.typed reason="number from the cited source"} of projects and read this as a feasibility signal, not a precise prevalence [@treude2026contextrot].
~~~

## 6. `paper/src/short.md`

*Asked for by:* CITATIONS 3. *What changed:* the change over time is now named above.

Old:

~~~text
New here are commands and versions, a longer watch, and a comparison of such rules on the real history of projects.
~~~

New:

~~~text
New here are also commands and versions, a longer watch, and a comparison of such rules on the real history of projects.
~~~

## 7. `paper/src/short.md`

*Asked for by:* M3, C; decision 5. *What changed:* the loose meaning of true in plain words, with what the strict one would give; the repaired program beside the plan's, at its first use.

Old:

~~~text
If the same commit corrects the notes, the statement never was stale.
~~~

New:

~~~text
If the same commit corrects the notes, the statement never was stale.

A path also counts as true if a file elsewhere in the project ends in it or has the same bare name. If such finds counted as gone, {{strict.rate26.path}} of <<100>> paths would go stale per month in <<2026>> instead of {{rate26.path}}, and {{strict.once.path}} instead of {{once.path}} of the broken ones would be corrected at once.

**A repaired program.** After the results were known, a review found three faults in the program. A line that was reworded and still wrong could count as corrected. A missing file in a folder with a name such as `bin` was never called wrong. A path that still opens through a link could be called wrong. A second version mends them; the program of the plan stays the main one, and the full version gives each main number both ways. With the repaired one, {{rep.rate26.path.fixed}} of <<100>> paths went stale per month in <<2026>> instead of {{rep.rate26.path}}, and the share corrected in the same commit rose from {{rep.rise.path.y2025Q4.fixed}} to {{rep.rise.path.y2026Q4.fixed}}% instead of {{rep.rise.path.y2025Q4}} to {{rep.rise.path.y2026Q4}}%. Of <<1,000>> uses of a path at most {{rep.exposed.path.fixed}} were stale instead of {{rep.exposed.path}}, a ceiling, since the records do not say when the added lines were put right. All {{rep.same}} answers in @tab:predictions stay the same with it.
~~~

## 8. `paper/src/short.md`

*Asked for by:* M5; CHECK 5. *What changed:* how the trial labels came about; only the interval where the plan asks for it.

Old:

~~~text
For commands the changes are the least sure, with {{lab.both.command.event:kn}} confirmed in both sets of labels together.
~~~

New:

~~~text
For commands the changes are the least sure, with {{lab.both.command.event:kn}} ({{lab.both.command.event:ci}}) confirmed in both sets of labels together. In the older set, from the trial data, one pass had filled in the common answer for [129 of 150]{.typed reason="count from the record of the labels"} changes. So the same model read all of them again, more strictly, with both sheets open, and that reading counts.
~~~

## 9. `paper/src/short.md`

*Asked for by:* M5. *What changed:* the second program is told with its weakness.

Old:

~~~text
A second program without a model settles
~~~

New:

~~~text
A second program without a model, some of whose rules were changed after a comparison with the labels, settles
~~~

## 10. `paper/src/short.md`

*Asked for by:* CHECK 5; READER E5. *What changed:* by the plan so wide a corrected share is given as an interval only.

Old:

~~~text
Corrected with the labels this becomes {{now.path.fixed:full}}, but close to half of that number rests on two labels, of the {{missed.path:n}} paths read that the program still called true although something near them had changed.
~~~

New:

~~~text
Adjusted with the labels it lies between {{now.path.fixed:ci}}, and by the plan an interval so wide stands without an estimate. It hangs on the same {{missed.path:kn}} labels.
~~~

## 11. `paper/src/short.md`

*Asked for by:* CITATIONS 5; critic's minor 3. *What changed:* credit; what else the early risk may hold.

Old:

~~~text
A path is most at risk early: [in its first
~~~

New:

~~~text
A path is most at risk early, as Ghimire and Damian saw before us [@ghimire2026map]: [in its first
~~~

## 12. `paper/src/short.md`

*Asked for by:* critic's minor 10; B; A1 to A3; decisions 1, 2, 4. *What changed:* the reader judges; the labels on corrections, the placebo and the merge style stand beside the rise, with the scale on which it is told.

Old:

~~~text
@fig:rise shows our strongest result, so we doubted it most. The rise is there inside the same projects (@tab:grace). It is there counted by commit, in small and large commits, and with or without the mark of a coding agent. The label error that we measured does not change it.
~~~

New:

~~~text
@fig:rise shows a rise that we tested in more ways than any other result. It is there inside the same projects (@tab:grace), counted by commit, in small and large commits, and with or without the mark of a coding agent. With the measured label error put in, it stays.

**Are these corrections?** Of {{fix.all:n}} drawn by lot, thirty per quarter, two language models of one maker, one of them the author's model, put {{fix.all:k}} as put right ({{fix.all:ci}}). In each quarter it was {{fix.q.lo:k}} or {{fix.q.hi:k}} of {{fix.q.lo:n}}, and with each unsure answer counted against us {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}}. Both saw the commit message and the difference. No person labelled, and thirty per quarter show no trend.

**Or are notes just rewritten more often?** The rules for this look and the next were stamped before their numbers. In the breaking commit {{scale.gone.y2025Q4}} of the other, true paths of the same notes left in the first quarter and {{scale.gone.y2026Q4}} in the last. [Inside projects the share of broken paths corrected rose faster, by {{plac.difference.inside:full}} points per quarter]{.claim holds="plac.difference.inside.lo > 0"}. [In the second sample the true paths left more often over time as well, by {{plac.placebo.inside.fresh:full}}]{.claim holds="plac.placebo.inside.fresh.lo > 0"}. How much larger the rise is depends on the scale. In points it is {{scale.corr.points}} against {{scale.gone.points}}, as a ratio {{scale.corr.ratio}} against {{scale.gone.ratio}}, and in odds {{scale.corr.odds_ratio}} against {{scale.gone.odds_ratio}}. We made this comparison of scales after seeing the data, outside the stamped rule.

**Or is it the way commits are merged?** In part we cannot tell. Among single direct commits, without a merge or a pull-request number, the share rose from {{style.direct.y2025Q4}} to {{style.direct.y2026Q4}}. [Inside projects that is {{style.direct.inside:full}} points per quarter, and the interval includes zero]{.claim holds="style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}: {{style.direct.inside.cohort:full}} in the first sample and {{style.direct.inside.fresh:full}} in the second. Such commits broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end. With the kind of commit held in the model, the rise inside projects is {{style.held.inside:full}}.
~~~

## 13. `paper/src/short.md`

*Asked for by:* critic's minor 8. *What changed:* how few breaks the last cell rests on.

Old:

~~~text
But it is partly a matter of *sooner*. The more days we allow, the smaller the rise.
~~~

New:

~~~text
**It is partly a matter of *sooner*.** The more days we allow, the smaller the rise. With <<60 days>> the last quarter rests on {{intime.path.d60.y2026Q4:n}} of {{rise.y2026Q4:n}} broken paths.
~~~

## 14. `paper/src/short.md`

*Asked for by:* critic's A2. *What changed:* one of the causes is now measured in part.

Old:

~~~text
More agents that edit notes, other kinds of commits and other projects are all possible.
~~~

New:

~~~text
More agents that edit notes and other projects are possible, and so are other kinds of commits, as far as the numbers above leave room.
~~~

## 15. `paper/src/short.md`

*Asked for by:* READER E7. *What changed:* plainer.

Old:

~~~text
In a check every <<7 days>>, a result counts for that long, and the next use runs the look-up again.
~~~

New:

~~~text
In a check every <<7 days>>, a result lasts that long, and the first use after it checks again.
~~~

## 16. `paper/src/short.md`

*Asked for by:* M4. *What changed:* the plan forbids a common size where the samples differ, so the test is told by sample.

Old:

~~~text
[The planned test held: the check after a change stays below the margin of {{h4.margin}} checks per <<100>> uses, by use and by project]{.claim holds="h4.use.hi < h4.margin.v and h4.repo.hi < h4.margin.v"}. By use the difference is {{h4.cohort:full}} checks in the first sample and {{h4.fresh:full}} in the second, and there the interval reaches above the margin. So it does if only the commits of coding agents count as uses, {{h4.agentuse:full}}.
~~~

New:

~~~text
By the rule of the plan, which takes both samples together, the test held. By sample, [the check after a change stays below the margin of {{h4.margin}} checks per <<100>> uses in the first, and by project in both]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v"}. By use the difference is {{h4.cohort:full}} checks in the first sample and {{h4.fresh:full}} in the second, where the interval reaches above the margin, so there it is not shown. So it does if only the commits of coding agents count as uses, {{h4.agentuse:full}}.
~~~

## 17. `paper/src/short.md`

*Asked for by:* READER C2, C3, E8. *What changed:* says what the mark is, why it catches less than the check, and which change is meant.

Old:

~~~text
A mark without a check also works for paths, at a price: a doubt after each such change catches {{flag.path.caught.use}} of the stale uses and casts out {{flag.path.alarm.use}} of the true ones. If any edit of the file counts as a change, it casts out {{touch.path.alarm.use}}, more than an age limit of <<30 days>> does.
~~~

New:

~~~text
One can also mark a path as doubtful after such a change and never check it. By use, the mark catches {{flag.path.caught.use}} of the stale uses and rejects {{flag.path.alarm.use}} of the true ones. It catches less than the check since it counts only changes after the last edit of the line itself. If an edit inside a named file counts too, it rejects {{touch.path.alarm.use}}, more than an age limit of <<30 days>> does.
~~~

## 18. `paper/src/short.md`

*Asked for by:* M7; decision. *What changed:* the plan's word stands in the table, the text says not settled.

Old:

~~~text
The prediction <<H3a>> (@tab:predictions) is refuted as we worded it: [stale commands were put right about as fast as stale paths]{.claim holds="h3a.lo > 0.67 and h3a.hi < 1.5"}. But the answer hangs on the large projects: with at most <<50>> statements from each project, commands were put right faster.
~~~

New:

~~~text
The prediction <<H3a>> (@tab:predictions) is not settled. [Stale commands were put right about as fast as stale paths]{.claim holds="h3a.lo > 0.67 and h3a.hi < 1.5"}, which the plan counts against it. But with at most <<50>> statements from each project, commands were put right faster, {{h3a.capped:full}} times.
~~~

## 19. `paper/src/short.md`

*Asked for by:* critic, Text: can go; a decision on the text. *What changed:* one sentence in the short version, the rest in the appendix of the full one.

Old:

~~~text
Two readers, both language models, had tried to foretell {{fore.r1:n}} results from a list of questions alone. Each had {{fore.r1:k}} right, where guessing gives {{fore.guess}}. What both foresaw we call measured, not discovered. These are {{fore.both:k}} results, among them that versions go stale fastest, that the first weeks are the riskiest and how high the rate of paths is. Neither foresaw the rise in the same commit.
~~~

New:

~~~text
Two language models that saw only the questions foretold {{fore.r1:k}} of {{fore.r1:n}} results each, where guessing gives {{fore.guess}}; both foresaw that versions go stale fastest and that the first weeks are the riskiest, neither the rise in the same commit.
~~~

## 20. `paper/src/short.md`

*Asked for by:* decision 2; READER E9. *What changed:* the scale among the limits; plainer.

Old:

~~~text
- A check after a change is right by its making: the look-up that defines "stale" is the check. Only its price is a finding.
~~~

New:

~~~text
- "Stale" means that this look-up fails, so a check after each change that matters to it cannot miss. Only its price is a finding.
- The background of the rise grew too. In proportion the true paths beside a broken one left {{scale.gone.ratio}} times as often, and all commits edited notes {{scale.every.ratio}} times as often, against {{scale.corr.ratio}} times for corrections.
~~~

## 21. `paper/src/short.md`

*Asked for by:* critic's minor 9, READER E10; the looks after review 3. *What changed:* plainer; the new looks and their order are told.

Old:

~~~text
Three more came after the second computation, among them the one at old paths. One control failed by its letter: of {{n1:n}} statements that cannot become wrong, {{n1:k}} did.
~~~

New:

~~~text
Three more came after the second computation, among them the one at old paths. After a review came the looks at true paths, kinds of commits and corrections, the repaired program and four small ones, with what each outcome would change stamped before the numbers. The comparison of scales came later still. One control missed its aim: of {{n1:n}} statements that should never become wrong, {{n1:k}} did.
~~~

## 22. `paper/src/short.md`

*Asked for by:* READER D1; outcome table. *What changed:* few of those that were true; the rise with its limit.

Old:

~~~text
A year after they were written, few paths in notes files are wrong, and more of the versions. [Checking a path again after a change finds what a check every <<7 days>> misses, for little more or for less]{.claim holds="h4.use.hi < h4.margin.v and ttl7.path.missed.use.lo > 0"}. More often than before, the commit that breaks a path also corrects it, and why is open.
~~~

New:

~~~text
Of the lines that were true when written, few paths and more of the versions were wrong and still there a year later. [Checking a path again after a change finds what a check every <<7 days>> misses, for little more or for less in the first sample and by project; by use in the second sample the price may be higher]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. More often than before, the commit that breaks a path also corrects it. Why is open, and among single direct commits inside projects we cannot tell whether it rose.
~~~

## 23. `paper/src/short.toml`

*Asked for by:* READER D1. *What changed:* the lede says that the path was true when written.

Old:

~~~text
A year after it was written, about {{year.path.in100}} file path in 100 in the notes for coding agents is wrong and still there, against {{year.version.in100}} stated versions.
~~~

New:

~~~text
Of 100 file paths that were true when written into the notes for coding agents, about {{year.path.in100}} is wrong and still there a year later, against {{year.version.in100}} of 100 stated versions.
~~~

## 24. `paper/src/full.toml`

*Asked for by:* READER D1. *What changed:* the same.

Old:

~~~text
A year after it was written, about {{year.path.in100}} file path in 100 in the notes for coding agents is wrong and still there, against {{year.version.in100}} stated versions.
~~~

New:

~~~text
Of 100 file paths that were true when written into the notes for coding agents, about {{year.path.in100}} is wrong and still there a year later, against {{year.version.in100}} of 100 stated versions.
~~~

## 25. `paper/src/figures/hundred.toml`

*Asked for by:* M6; READER D2, F1. *What changed:* the title says which lines; the sign without a meaning is gone, its words stand in the note.

Old:

~~~text
title = "A year later, {{year.path.in100}} in 100 paths and {{year.version.in100}} in 100 versions are wrong"
~~~

New:

~~~text
title = "Of lines that were right when written, {{year.path.in100}} in 100 paths and {{year.version.in100}} in 100 versions are wrong a year later"
~~~

## 26. `paper/src/figures/hundred.toml`

*Asked for by:* READER F1; M6. *What changed:* the same.

Old:

~~~text
note = "Estimates; each statement counts for as long as it was followed.
~~~

New:

~~~text
note = "Added after the results were known; not in the plan, no verdict. Lines that never were true are not in it. Estimates; each statement counts for as long as it was followed.
~~~

## 27. `paper/src/figures/rules.toml`

*Asked for by:* READER D3; M4. *What changed:* the title holds in both samples.

Old:

~~~text
title = "A check after a change misses nothing the program can see, for little more than a check every 7 days"
~~~

New:

~~~text
title = "A check after a change misses nothing the program can see; what it costs more depends on the sample"
~~~

## 28. `paper/src/figures/rules.toml`

*Asked for by:* READER D3. *What changed:* the statement behind the title.

Old:

~~~text
h4.use.hi < h4.margin.v and h4.repo.hi < h4.margin.v and ttl7.path.missed.use.lo > 0
~~~

New:

~~~text
h4.cohort.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0
~~~

## 29. `paper/src/figures/rules.toml`

*Asked for by:* READER F2, F3. *What changed:* the grey line and the hollow dot are explained.

Old:

~~~text
Lower left is better.
~~~

New:

~~~text
Lower left is better. The grey steps join the rules that no other rule beats on both counts; a hollow dot is a rule that another one beats.
~~~

## 30. `paper/src/short.md`

*Asked for by:* room; the abstract says it. *What changed:* said in the abstract and in the figure beside it.

Old:

~~~text
After a year about {{year.path.in100}} in <<100>> paths is wrong and still there, against {{year.version.in100}} in <<100>> versions.

![]
~~~

New:

~~~text
![]
~~~

## 31. `paper/src/short.md`

*Asked for by:* room. *What changed:* shorter, nothing left out.

Old:

~~~text
We cannot say why the share rose.
~~~

New:

~~~text
Why the share rose we cannot say.
~~~

## 32. `paper/src/short.md`

*Asked for by:* room. *What changed:* says the same in fewer words.

Old:

~~~text
Notes for coding agents, such as `AGENTS.md`, name file paths, commands and versions that can go out of date. With a program we followed {{n.statements}} statements that were true when written, in
~~~

New:

~~~text
Notes for coding agents (`AGENTS.md`) can go out of date. A program followed {{n.statements}} of their paths, commands and versions, true when written, in
~~~

## 33. `paper/src/short.md`

*Asked for by:* room. *What changed:* the full version tells the case.

Old:

~~~text
In `plasmicapp/plasmic` one commit deleted the file `AGENTS.md` and the next one, seven seconds later, gave another file this name. The program read it rightly, but the plan expected none. The labels were scored eight seconds before they were committed; the scores made again from the commit are the same. The full version lists all changes.
~~~

New:

~~~text
The full version says why and lists all changes.
~~~

## 34. `paper/src/short.md`

*Asked for by:* room. *What changed:* shorter, nothing left out.

Old:

~~~text
The labels have no public time stamp. By our own log they were committed at <<01:27>>, and the results were computed from <<01:44>> on. That the labels came before the results rests on this log alone.
~~~

New:

~~~text
The labels have no public time stamp: that they were committed (<<01:27>>) before the results were computed (from <<01:44>> on) rests on our own log alone.
~~~

## 35. `paper/src/short.md`

*Asked for by:* room. *What changed:* said by the next sentence.

Old:

~~~text
That paths in these files go stale was measured before us. Ghimire
~~~

New:

~~~text
Ghimire
~~~

## 36. `paper/src/short.md`

*Asked for by:* room. *What changed:* says the same in fewer words.

Old:

~~~text
[The rate for paths could be up to {{times.path}} times as high. The labels
~~~

New:

~~~text
[Paths could go wrong up to {{times.path}} times as often. The labels
~~~

## 37. `paper/src/full.md`

*Asked for by:* decision 1; CHECK 1, 6, 12; READER C1; M4, M7. *What changed:* as in the short version.

Old:

~~~text
in {{n.repos}} public projects, with a program that looks each one up at every commit. After a year about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions were wrong and still there. [The share of broken paths that the same commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters]{.claim holds="slope.path.same.inside.cohort.lo > 0 and slope.path.same.inside.fresh.lo > 0"}.
~~~

New:

~~~text
in {{n.holding}} public projects, with a program that looks each one up at every commit. By a later count, about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions were wrong and still there after a year. [The share of broken paths that the same commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but among single direct commits inside projects by {{style.direct.inside:full}} points per quarter, an interval that includes zero, so there we cannot tell]{.claim holds="slope.path.same.inside.cohort.lo > 0 and slope.path.same.inside.fresh.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}.
~~~

## 38. `paper/src/full.md`

*Asked for by:* M4; READER C1; M7. *What changed:* H4 by sample, H3a not settled.

Old:

~~~text
[Checking a path again when its file came, went or moved, or the notes were edited, cost at most {{h4.margin}} per <<100>> uses more than checking every <<7 days>>]{.claim holds="h4.use.hi < h4.margin.v and h4.repo.hi < h4.margin.v"}, but may cost more in one of two samples. It misses nothing that our program can see, which is so by construction. Of <<4>> planned tests two held with a condition, one was refuted and one gave no answer.
~~~

New:

~~~text
[Checking a path again when its file came, went or moved, or the notes were edited, costs at most {{h4.margin}} checks per <<100>> uses more than checking every <<7 days>>: shown in the first sample, and by project in both]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}, not by use in the second. It misses nothing that our program can see, which is so by construction. Of <<4>> planned tests two held with a condition, one is not settled and one gave no answer.
~~~

## 39. `paper/src/full.md`

*Asked for by:* CITATIONS 8. *What changed:* agents used such a line when the task required it.

Old:

~~~text
When a task touched a line that was out of date, agents followed the line [@mehtiyev2026stale; @xu2026override].
~~~

New:

~~~text
When a task needed a line that was out of date, agents often followed it [@mehtiyev2026stale; @xu2026override].
~~~

## 40. `paper/src/full.md`

*Asked for by:* M6; CHECK 2, 7. *What changed:* what the picture leaves out; raw shares; the lot was drawn from paths taken out while true.

Old:

~~~text
Most of the others were never wrong. The group "taken out or reworded" is not quite pure: it holds lines whose whole file ended in the same commit that would have made them wrong, {{year.path.ended}} of all paths, {{year.command.ended}} of all commands and {{year.version.ended}} of all versions. Did people take lines out because the file was about to go? We drew <<300|size of a sample taken after the results were known>> such paths by lot and found the file of {{lot.found:k}}. Of these, {{lot.d30:full}} had lost their file <<30 days>> later.
~~~

New:

~~~text
Most of the others were never wrong. The picture holds only lines that were true when written, of all ages and dates together. So it is not the chance that a line in a notes file is wrong, and no real year looked like it: the rates fell during <<2026>> (@tab:rates), and @tab:starting has the picture for each starting quarter.

The group "taken out or reworded" is not quite pure. It holds lines whose whole notes file ended in the commit that would have made them wrong, {{ended.path}} of all paths, {{ended.command}} of all commands and {{ended.version}} of all versions. Did people take lines out because the thing they name was about to go? We drew <<300|size of a sample taken after the results were known>> paths that were taken out while true and found what {{lot.found:k}} of them name. Of these, {{lot.d30:full}} had lost it <<30 days>> later.
~~~

## 41. `paper/src/full.md`

*Asked for by:* CITATIONS 12. *What changed:* a rate per month was known; only the length of the watch is new.

Old:

~~~text
2. *A longer watch.* Lines that were still true at the end, or that were taken out, count for as long as we saw them.
~~~

New:

~~~text
2. *A longer watch.* The data span more than a year, where the study before us saw half of its files for some two months or less.
~~~

## 42. `paper/src/full.md`

*Asked for by:* CITATIONS 3. *What changed:* the same-commit share was measured before us.

Old:

~~~text
3. *The commit that breaks a line.* We ask how often it also corrects the line, and how this changed over five quarters.
~~~

New:

~~~text
3. *The commit that breaks a line.* Ghimire and Damian found that it often corrects the line [@ghimire2026map]. We ask how this changed over five quarters.
~~~

## 43. `paper/src/full.md`

*Asked for by:* CITATIONS 13, 3. *What changed:* only one of the two measured it; the correction in the same commit was known.

Old:

~~~text
It was known that paths go stale, at about which rate, and that a checker is mostly wrong about lines that never were true [@ghimire2026map; @treude2026contextrot].
~~~

New:

~~~text
It was known that paths go stale, at about which rate and early in their life, that most repairs come in the breaking commit, and that a checker is mostly wrong about lines that never were true [@ghimire2026map].
~~~

## 44. `paper/src/full.md`

*Asked for by:* M4 and critic's Practice; decisions 6 and 7; CHECK 14; CITATIONS 14; READER. *What changed:* a look at every use first, marked as an inference; silence is no proof; the end of a note as repair; checking at write time; the age limit is for paths, by use.

Old:

~~~text
1. *Check a path again after an edit of the notes, and after a file that it names, or one in a folder that it names, is added, deleted or renamed.* Price: {{trigger.path.checks.use}} checks per <<100>> uses of a path, {{trigger.path.checks.repo}} in the average project, at {{cost.path}} ms each on our computer.
2. *If you cannot watch changes, check on a schedule.* A check every <<50 commits>> costs {{c50.path.checks.use}} checks per <<100>> uses and misses {{c50.path.missed.use}} of the uses of stale paths, {{c50.path.missed.repo}} in the average project.
3. *Correct the note in the commit that breaks it.* Price: a line. Of the paths that were left wrong, {{unrepaired.path}} had not been put right by the end.
4. *Name the file that states a version, not the version.* Price: one more file to open. This follows from how versions went wrong; we did not test it.
5. *Do not doubt a line for its age alone.* A limit of <<30 days>> casts out {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones.
6. *Do not delete unread what a scan calls wrong.*
~~~

New:

~~~text
1. *Check a path at every use, if the check is a look in the files.* One look took {{cost.path}} ms on our computer, so a rule for when to look saves little. This is for paths only, and it is our inference from the price; we did not test it.
2. *Where a check is dear, run it after an edit of the notes, and after a file that the path names, or one in a folder that it names, is added, deleted or renamed.* Others have advised checks after changes too [@ghimire2026map; @treude2026contextrot]. Price: {{trigger.path.checks.use}} checks per <<100>> uses of a path, {{trigger.path.checks.repo}} in the average project, and the noticing. To list the names that changed between two commits took {{notice.one}} ms, and {{notice.ten}} ms over ten commits: medians on this computer, for {{notice.projects}} local copies.
3. *If you cannot watch changes, check on a schedule.* A check every <<50 commits>> costs {{c50.path.checks.use}} checks per <<100>> uses and misses {{c50.path.missed.use}} of the uses of stale paths, {{c50.path.missed.repo}} in the average project.
4. *Do not read silence as proof.* A moved file that the program finds elsewhere, a command that exists and fails, and a line that it cannot read raise no alarm.
5. *Correct the note in the commit that breaks it.* Price: a line. Of the paths that the breaking commit left wrong, {{unrepaired.path}} were not put right by the end, or {{unrepaired.path.strict}} if the end of a whole notes file is no repair.
6. *Check a line when you write it.* Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them. The few labels put the ones that were really false anywhere between {{wrote.lo}} and {{wrote.hi}} (@sec:labels).
7. *Name the file that states a version, not the version.* Price: one more file to open. This follows from how versions went wrong; we did not test it.
8. *Do not doubt a path for its age alone.* By use, a limit of <<30 days>> rejects {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones. This weighs a false doubt like a missed error.
9. *Do not delete unread what a scan calls wrong.*
~~~

## 45. `paper/src/full.md`

*Asked for by:* CITATIONS 2, 10. *What changed:* like with like; no claim that anyone was first.

Old:

~~~text
Per month <<0.99|number from the cited source>> of <<100>> paths went stale, and <<61%|number from the cited source>> of the stale ones were fixed, most of these in the same commit. They were also the first to report the difference that our labels show again:
~~~

New:

~~~text
Per month <<0.99|number from the cited source>> of <<100>> paths went stale, counting those corrected at once, and <<61%|number from the cited source>> of these were fixed, most of the fixes in the same commit. We do not call a line stale that the breaking commit corrects, so their rate and ours are not like with like. By our arithmetic from their figures about <<0.62|0.99 without the 431 of 1,151 that were corrected at once, our arithmetic from the cited source>> of <<100>> paths per month were left stale, and <<38%|275 of the 720 that were left stale, our arithmetic from the cited source>> of those were fixed later. They also reported the difference that our labels show again:
~~~

## 46. `paper/src/full.md`

*Asked for by:* CITATIONS 9. *What changed:* true only of the shares at one time.

Old:

~~~text
So neither study takes the raw count of a checker for a rate of errors, and we do not either.
~~~

New:

~~~text
So neither study reads the share that a checker flags at one time as a share of errors, and we do not either.
~~~

## 47. `paper/src/full.md`

*Asked for by:* CITATIONS 6. *What changed:* most did not end in deletion.

Old:

~~~text
Chakrabarti followed <<247,694|number from the cited source>> instructions until they were deleted, and found deletion rarer the older a line is [@chakrabarti2026growing].
~~~

New:

~~~text
Chakrabarti followed the lives of <<247,694|number from the cited source>> instructions and found that one is the less likely to be deleted the older it is [@chakrabarti2026growing].
~~~

## 48. `paper/src/full.md`

*Asked for by:* CITATIONS 11. *What changed:* schedule and expiry are one thing in that work.

Old:

~~~text
Refresh on a schedule and expiry have been compared on a made-up timeline [@singh2026churnbench].
~~~

New:

~~~text
Scheduled refresh has been compared with no refresh on a made-up timeline [@singh2026churnbench].
~~~

## 49. `paper/src/full.md`

*Asked for by:* CITATIONS 7. *What changed:* the expiry stands in the product's documentation.

Old:

~~~text
and lets notes expire [@gazit2026copilotmemory].
~~~

New:

~~~text
and lets notes expire [@gazit2026copilotmemory; @github2026memorydocs].
~~~

## 50. `paper/src/full.md`

*Asked for by:* critic's minor 7. *What changed:* in how many projects.

Old:

~~~text
notes files; {{n.beyond}} lay beyond that.
~~~

New:

~~~text
notes files; {{n.beyond}} lay beyond that, in {{n.beyond.projects}} projects.
~~~

## 51. `paper/src/full.md`

*Asked for by:* M3; critic's minor 4, 5, 6. *What changed:* the loose meaning of true in plain words with the strict one beside it; one manifest per version; patterns; two mentions.

Old:

~~~text
The answer of a look-up is *true*, *false* or *cannot be checked*. The last is given for places outside the project, for examples and placeholders, and for files that the project is told to ignore.
~~~

New:

~~~text
*True* is meant loosely for paths. A path also counts as true if any file of the project ends in it, has the same bare name, or differs only in capital letters. So a note that names `src/util.py` stays true here when the file moves to `old/src/util.py`, although a reader who follows it finds nothing. If a find elsewhere counted as gone, {{strict.rate26.path:full}} of <<100>> paths would go stale per month in <<2026>> instead of {{rate26.path:full}}, and {{strict.rate26.command:full}} commands instead of {{rate26.command:full}}. Of the broken paths {{strict.once.path}} instead of {{once.path}} would be corrected in the same commit.

A version is judged by the file that confirmed it. In a project with several packages it can stay true when another package moves on. A path that a note names twice is one statement, and it stays stale until both places are corrected. Patterns such as `cfg/*.yml` are never judged.

The answer of a look-up is *true*, *false* or *cannot be checked*. The last is given for places outside the project, for examples and placeholders, for folders that usually hold generated files, and for files that the project is told to ignore.
~~~

## 52. `paper/src/full.md`

*Asked for by:* CHECK 16. *What changed:* the recall rests on one reading.

Old:

~~~text
read <<40 files|size of a sample named in the plan>> from end to end.
~~~

New:

~~~text
read <<40 files|size of a sample named in the plan>> from end to end. Nobody read them a second time.
~~~

## 53. `paper/src/full.md`

*Asked for by:* C; decision 5; critic's minor 3. *What changed:* the repaired program at its first use, with its size; what counts as a new line.

Old:

~~~text
We count it for as long as we saw it. A *statement-month* is one statement followed for <<month>>.
~~~

New:

~~~text
We count it for as long as we saw it. A *statement-month* is one statement followed for <<month>>. A line with new words starts a new statement, so the early life of a line also holds the unrest around an edit.

**A repaired program.** After the results were known, a review read the programs line by line and found three faults:

1. A line that the breaking commit reworded, and that was still wrong in the same note, counted as corrected. This was so for {{rep.n1}} statements.
2. A missing file was never called wrong if one of its folders has a name that generated folders often have, such as `bin` or `.claude`, even if the file had been there before. {{rep.n2}} statements should have gone stale, and {{rep.n2b}} were broken by the commit in which they left the note.
3. A path that still opens because its folder became a link was called wrong, {{rep.n3}} statements.

We wrote the tests first and then mended the three in a second version of the program. The program of the plan stays the main one. The repaired one stands beside it for each main number in @tab:repaired. The new readings come from the frozen records and from questions to GitHub about folders and ignore files. What the records do not say is when the added lines of the second fault were put right. They count as stale to the last day, so the number of stale uses is a ceiling.
~~~

## 54. `paper/src/full.md`

*Asked for by:* READER E6; A4. *What changed:* plainer.

Old:

~~~text
Such a rule can doubt a true line, which we call a false alarm.
~~~

New:

~~~text
Such a rule can reject a true line, which we call a false alarm.
~~~

## 55. `paper/src/full.md`

*Asked for by:* M5. *What changed:* how the trial labels came about.

Old:

~~~text
In the trial set, Claude Opus 5.6 decided. Agreement of two models is not proof. They can share a mistake.
~~~

New:

~~~text
In the trial set, Claude Opus 5.6 decided. There its own first pass had filled in the common answer, "really went stale", for <<129 of 150|count from the record of the labels>> lines gone stale. An agreement built on that says little. So the same model read all of these lines again, looking for faults, with both sheets open. This lowered the share that is real, and we use it. Agreement of two models is not proof. They can share a mistake.
~~~

## 56. `paper/src/full.md`

*Asked for by:* B. *What changed:* the packet on corrections.

Old:

~~~text
**A second program without a model** looks at the files of one commit alone and settles what they decide. It shares no code with the first. The same author's models wrote both, so they can share a misreading of the task.
~~~

New:

~~~text
**Corrections were labelled later.** After a review we drew {{fix.all:n}} corrections in the same commit by lot, thirty per quarter and at most one per project, and {{fix.controls:n}} controls: lines that left a note while they were true. The same two models read them, without the quarter and our verdict, but with the commit message and the difference. The codebook and what each outcome would mean were stamped before the reading. They gave the same answer to {{fix.agree:kn}}, with a kappa of {{fix.kappa}} on the corrections alone, and Claude Haiku 5.5 decided the last one. Each session was condensed once by its harness.

**A second program without a model** looks at the files of one commit alone and settles what they decide. It shares no code with the first. The same author's models wrote both, so they can share a misreading of the task. Some of its rules were changed after its answers had been compared with the labels of the trial data, so its agreement with those is partly fitted.
~~~

## 57. `paper/src/full.md`

*Asked for by:* CHECK 10. *What changed:* what the first full run reported.

Old:

~~~text
Of {{deal.bad:n}} group sizes {{deal.bad:k}} changed without a listed reason.
~~~

New:

~~~text
Of {{deal.bad:n}} group sizes <<12|count from the record of deviations>> changed in the first full run, all in two slopes with too few commits to be fitted. The list of allowed reasons did not name this then, and does now.
~~~

## 58. `paper/src/full.md`

*Asked for by:* READER E10. *What changed:* plainer.

Old:

~~~text
Of {{n1:n}} there was {{n1:k}}, so this control failed by its letter (@sec:deviations).
~~~

New:

~~~text
Of {{n1:n}} there was {{n1:k}}, so this control missed its aim (@sec:deviations).
~~~

## 59. `paper/src/full.md`

*Asked for by:* M4, M7. *What changed:* which words the text uses.

Old:

~~~text
In the text we say *held*, *refuted*, *alike* and *no answer*.
~~~

New:

~~~text
In the text we say *held* and *no answer*, and for an *alike* that turns with a reasonable other weighting *not settled*. The words of the plan stand in the tables. A test takes both samples together; where they differ, the text says in which one it is shown.
~~~

## 60. `paper/src/full.md`

*Asked for by:* M5. *What changed:* intervals beside the labels.

Old:

~~~text
In the new projects the models confirmed {{lab.new.path.event:kn}} for paths, {{lab.new.command.event:kn}} for commands and {{lab.new.version.event:kn}} for versions. In both sets together it is {{lab.both.path.event:kn}}, {{lab.both.command.event:kn}} and {{lab.both.version.event:kn}}.
~~~

New:

~~~text
In the new projects the models confirmed {{lab.new.path.event:kn}} for paths ({{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). In both sets together it is {{lab.both.path.event:kn}} ({{lab.both.path.event:ci}}), {{lab.both.command.event:kn}} ({{lab.both.command.event:ci}}) and {{lab.both.version.event:kn}} ({{lab.both.version.event:ci}}).
~~~

## 61. `paper/src/full.md`

*Asked for by:* CHECK 11; M5. *What changed:* says what the number counts; intervals.

Old:

~~~text
Of {{lab.new.false:n}} such statements in the new projects {{lab.new.false:k}} were false.
~~~

New:

~~~text
Of {{lab.new.false:n}} such statements in the new projects {{lab.new.false:k}} were false ({{lab.new.false:ci}}).
~~~

## 62. `paper/src/full.md`

*Asked for by:* CHECK 11. *What changed:* the same.

Old:

~~~text
In the trial data it was {{lab.first.false:kn}}.
~~~

New:

~~~text
In the trial data {{lab.first.false:kn}} were false.
~~~

## 63. `paper/src/full.md`

*Asked for by:* CITATIONS 10. *What changed:* no claim that anyone was first.

Old:

~~~text
This is what Ghimire and Damian reported first, with
~~~

New:

~~~text
This is what Ghimire and Damian reported before us, with
~~~

## 64. `paper/src/full.md`

*Asked for by:* CHECK 5; M5. *What changed:* only the interval, as the plan asks.

Old:

~~~text
Corrected with the labels this becomes {{now.path.fixed:full}}. How can that be, if so few of the lines called false are?
~~~

New:

~~~text
Adjusted with the labels it lies between {{now.path.fixed:ci}}. The plan says that an interval whose upper end is more than three times the lower stands without its estimate. How can it lie so high, if so few of the lines called false are?
~~~

## 65. `paper/src/full.md`

*Asked for by:* CHECK 5. *What changed:* the estimate is not printed, so its version without one label is not either.

Old:

~~~text
These {{missed.path:k}} labels carry about {{missed.path.weight}} of the corrected share; without one of them it is {{now.path.without1}}. A number that hangs on so little is not a result.
~~~

New:

~~~text
These {{missed.path:k}} labels carry about {{missed.path.weight}} of the estimate. A number that hangs on so little is not a result.
~~~

## 66. `paper/src/full.md`

*Asked for by:* CHECK 5; decision 6. *What changed:* only the interval; false when written with all three bases.

Old:

~~~text
{{born.path.raw:full}} as the program reads it, {{born.path.fixed:full}} corrected, and {{born.path.without1}} without a single label.
~~~

New:

~~~text
{{born.path.raw:full}} as the program reads it, and between {{born.path.fixed:ci}} adjusted.

**How many paths were false when they were written?** The program called {{wrote.false:k}} of {{wrote.false:n}} false. How many of these were really false depends on which labels one takes. The {{wrote.new:n}} paths of the new projects give {{wrote.new:ci}}. All {{wrote.all:n}} statements of the new projects give {{wrote.all:ci}}, and the {{wrote.both:n}} paths of both sets {{wrote.both:ci}}. So it lies anywhere between {{wrote.lo}} and {{wrote.hi}}. Of the paths that were true when written {{wrote.later}} went stale later. The labels do not decide which of the two is larger.
~~~

## 67. `paper/src/full.md`

*Asked for by:* M5; critic's M5. *What changed:* what the upper end hangs on.

Old:

~~~text
No single label moves these estimates by a tenth.
~~~

New:

~~~text
No single label moves these estimates by a tenth. But for paths the upper end hangs on the {{missed.path:k}} labels named above.
~~~

## 68. `paper/src/full.md`

*Asked for by:* CITATIONS 5. *What changed:* credit.

Old:

~~~text
It is so in both samples, {{early.cohort:full}} and {{early.fresh:full}}.
~~~

New:

~~~text
It is so in both samples, {{early.cohort:full}} and {{early.fresh:full}}. Ghimire and Damian saw this before us: of the stale paths that they could date, <<59%|number from the cited source>> went stale within a month [@ghimire2026map].

**By the quarter of writing.** @tab:starting follows the lines written in each quarter alone. [Of the paths written in the last quarter of <<2025>>, {{start.path.y2025Q4.d365}} were wrong and still there after a year, of the versions {{start.version.y2025Q4.d365}}]{.claim holds="start.version.y2025Q4.d365.v > start.path.y2025Q4.d365.v"}. Later quarters lie lower than this one at the same age, but most of their lines were not followed for a year.

<<table:starting>>

: Share wrong and still there, by the quarter of writing and the days since {#tab:starting .page note="Share, and number of statements followed for so long. An empty cell: too few were followed. Added after a review, without intervals."}
~~~

## 69. `paper/src/full.md`

*Asked for by:* CITATIONS 4. *What changed:* their result on the same question.

Old:

~~~text
The plan gives no answer (<<H2d>>).
~~~

New:

~~~text
The plan gives no answer (<<H2d>>). Ghimire and Damian found nearly equal rates for notes and READMEs inside projects with both, <<1.86|number from the cited source>> and <<1.83|number from the cited source>> per <<100>> statement-months [@ghimire2026map].
~~~

## 70. `paper/src/full.md`

*Asked for by:* critic's minor 10. *What changed:* the reader judges.

Old:

~~~text
This is our strongest result, so we doubted it most.
~~~

New:

~~~text
We tested this rise in more ways than any other result, and one test weakens it.
~~~

## 71. `paper/src/full.md`

*Asked for by:* B; A1 to A4; decisions 1 to 4. *What changed:* the labels on corrections, the placebo, the base rates, the merge style and the notes that ended, each with its limit.

Old:

~~~text
**It is not one large commit.**
~~~

New:

~~~text
**Are these corrections?** Two language models of one maker, one of them the author's model, put {{fix.all:k}} of {{fix.all:n}} as put right ({{fix.all:ci}}, exact interval). Of the others {{fix.still}} were still wrong and {{fix.other}} had left for another reason. In each quarter it was {{fix.q.lo:k}} or {{fix.q.hi:k}} of {{fix.q.lo:n}}, where the exact intervals begin at {{fix.q.end}} or higher. If each answer that one of them called unsure counts against us, it is {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}} of {{fix.q.lo:n}}. Thirty per quarter show no trend. With the labels put in, the share rose by {{fix.rise:full}} points from the first to the last quarter. They called all {{fix.controls:n}} controls lines that left for another reason, but these were easy: the files show that the thing is still there. Both models name the same weak places of the codebook. One is where a line got a new place and where it was only taken out, the other a commit that also cuts the notes. By the rule stamped before the reading, the word *corrected* stays.

**Are notes just rewritten more often?** Then the other, true lines of the same notes should leave as well. For each broken path we took the share of the unbroken paths of the same note that left it in the same commit. This was {{scale.gone.y2025Q4}} in the first quarter and {{scale.gone.y2026Q4}} in the last. [The share corrected rose faster than this one, by {{plac.difference:full}} points per quarter over all projects and {{plac.difference.inside:full}} inside projects]{.claim holds="plac.difference.lo > 0 and plac.difference.inside.lo > 0"}. That is how the stamped rule wanted it, in both samples. [But in the second sample the true paths left more often over time as well, by {{plac.placebo.inside.fresh:full}} points per quarter inside projects]{.claim holds="plac.placebo.inside.fresh.lo > 0"}. For {{plac.without}} broken paths no unbroken one stood in the note.

**Are notes edited more often in general?** Yes. Of all commits {{scale.every.y2025Q4}} edited a followed note in the first quarter and {{scale.every.y2026Q4}} in the last. We also looked for a partner to each of {{partner.asked}} breaking commits: a commit shortly before, in the same quarter, that breaks nothing and changes about as many files. For {{partner.yes}} there was one. The breaking commits among them edited a note more often by {{scale.brk.points:full}} points at the end than at the start, their partners by {{scale.like.points:full}}. The other {{partner.no}} had no partner. They are mostly large ones, with {{partner.no.files}} changed files in the middle against {{partner.yes.files}}, and with fewer commits before them in the quarter, {{partner.no.before}} against {{partner.yes.before}}. For one more GitHub gave no answer. The commits without a partner edited a note in {{partner.no.y2025Q4}} and {{partner.no.y2026Q4}} of cases, against {{partner.yes.y2025Q4}} and {{partner.yes.y2026Q4}}. So for large commits this comparison says nothing.

**How much larger the rise is depends on the scale.** @tab:scales has it in points, as a ratio and in odds. In points and in odds the rise of corrections stands far above its background. As a ratio it does not: corrections went up {{scale.corr.ratio}} times, the background {{scale.like.ratio}} to {{scale.every.ratio}} times. [In the second sample the true paths left {{scale.gone.ratio.fresh}} times as often, with a wide interval, against {{scale.corr.ratio.fresh}} times for corrections]{.claim holds="scale.gone.ratio.fresh.v > scale.corr.ratio.fresh.v"}. We made this comparison after seeing the data. It lies outside the stamped rule, which looks at points only.

<<table:scales>>

: The rise and its background on three scales {#tab:scales .page note="Last quarter against the first, both samples together. In brackets 95% intervals from drawing whole projects again. The first row holds the broken paths with an unbroken path in the same note, so its shares differ a little from those of the figure. The comparison was made after the data were seen."}

**Does the way of merging make it?** In part we cannot tell. A project that merges a whole change as one commit will look as if it corrected its notes at once. So we asked GitHub for each of the {{style.commits}} breaking commits how it came to the main branch, and got an answer for each. [Among single direct commits the share rose over all projects, but inside projects by {{style.direct.inside:full}} points per quarter]{.claim holds="style.direct.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. That interval includes zero, so there we cannot tell. It is {{style.direct.inside.cohort:full}} in the first sample and {{style.direct.inside.fresh:full}} in the second. By the stamped rule this weakens the result. With the kind of commit held in the model the rise inside projects is {{style.held.inside:full}} (@tab:styles). Direct commits broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end. Had the mix stayed as it was, the last share would be {{style.stayed}} instead of {{rise.y2026Q4}}.

<<table:styles>>

: The rise by the kind of the breaking commit {#tab:styles .page note="Points per quarter, in brackets 95% intervals. Added after a review; the rule for direct commits was stamped before the numbers."}

**Notes that ended are left out.** If a whole notes file ends in the breaking commit, its lines count neither way. If they counted as not corrected, the five shares would be {{ends.low.y2025Q4}}, {{ends.low.y2026Q1}}, {{ends.low.y2026Q2}}, {{ends.low.y2026Q3}} and {{ends.low.y2026Q4}}. If they counted as corrected, they would be {{ends.high.y2025Q4}}, {{ends.high.y2026Q1}}, {{ends.high.y2026Q2}}, {{ends.high.y2026Q3}} and {{ends.high.y2026Q4}}.

**It is not one large commit.**
~~~

## 72. `paper/src/full.md`

*Asked for by:* critic's minor 1. *What changed:* the heading said more than its paragraph.

Old:

~~~text
**It is not only agents.** It rose
~~~

New:

~~~text
**It rose with and without the mark of an agent.** It rose
~~~

## 73. `paper/src/full.md`

*Asked for by:* critic, Text; M1. *What changed:* the labels measured errors of lines gone stale.

Old:

~~~text
**The label error does not make it.** With the errors that the labels measured,
~~~

New:

~~~text
**With the measured label error put in, it stays.** With the errors that the labels measured on lines gone stale,
~~~

## 74. `paper/src/full.md`

*Asked for by:* CITATIONS 3. *What changed:* the level against the study before us, like with like.

Old:

~~~text
By the rule of the plan this level is *not established*. The same is so for versions, {{once.version}} and {{once.version.e1}}.
~~~

New:

~~~text
By the rule of the plan this level is *not established*. The same is so for versions, {{once.version}} and {{once.version.e1}}. Ghimire and Damian's figures give about <<37 in 100|61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source>> for paths, in data that end in early <<2026>> [@ghimire2026map]; this is our arithmetic, and the match is rough.
~~~

## 75. `paper/src/full.md`

*Asked for by:* critic's minor 8. *What changed:* how few breaks the last cell rests on.

Old:

~~~text
The more days we allow, the smaller the rise. [In the first sample it is no longer shown inside projects
~~~

New:

~~~text
The more days we allow, the smaller the rise. With <<60 days>> the last quarter rests on {{intime.path.d60.y2026Q4:n}} of {{rise.y2026Q4:n}} broken paths, since the others were not followed for so long. [In the first sample it is no longer shown inside projects
~~~

## 76. `paper/src/full.md`

*Asked for by:* critic's A2. *What changed:* one of the causes is now measured in part.

Old:

~~~text
More agents that edit notes, other kinds of commits, and other projects entering are all possible.
~~~

New:

~~~text
More agents that edit notes and other projects entering are possible, and so are other kinds of commits, as far as the numbers above leave room.
~~~

## 77. `paper/src/full.md`

*Asked for by:* critic's minor 2; CHECK 3. *What changed:* the end of a note as repair; the median is over all stale lines.

Old:

~~~text
The median time until then was {{repair.path.days:full}} days for paths, {{repair.command.days:full}} for commands and {{repair.version.days:full}} for versions.
~~~

New:

~~~text
If the end of a whole notes file is no repair, {{unrepaired.path.strict}} of the paths were not put right, instead of {{unrepaired.path}}. With those never put right included, the median line was right again after {{repair.path.days:full}} days for paths, {{repair.command.days:full}} for commands and {{repair.version.days:full}} for versions.
~~~

## 78. `paper/src/full.md`

*Asked for by:* M7; CHECK 8. *What changed:* not settled in the text; the plan gave no reason.

Old:

~~~text
**<<H3a>> was wrong.** We had predicted that stale commands are put right faster than stale paths, because a command that fails is noticed.
~~~

New:

~~~text
**<<H3a>> is not settled.** We had predicted that stale commands are put right faster than stale paths.
~~~

## 79. `paper/src/full.md`

*Asked for by:* M7. *What changed:* the same.

Old:

~~~text
which leaves room for both. So *alike* is not a firm answer.
~~~

New:

~~~text
which leaves room for both. The plan gave this test a small chance to show an effect (@sec:plan). So we call it not settled.
~~~

## 80. `paper/src/full.md`

*Asked for by:* M4. *What changed:* the test by sample.

Old:

~~~text
**The planned test held, with a condition** (<<H4>>). [The check after a change costs less than {{h4.margin}} checks per <<100>> uses more than a check every <<7 days>>, by use and by project]{.claim holds="h4.use.hi < h4.margin.v and h4.repo.hi < h4.margin.v"}. The plan had fixed {{h4.margin}} as a price that does not matter. By use the difference is {{h4.cohort:full}} in the first sample and {{h4.fresh:full}} in the second, so in the second alone it could be larger than that.
~~~

New:

~~~text
**The planned test: shown in the first sample, and by project in both** (<<H4>>). [The check after a change costs less than {{h4.margin}} checks per <<100>> uses more than a check every <<7 days>> in the first sample, and by project in both]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v"}. By use this is not shown in the second sample. The rule of the plan takes both samples together, and by it the test held. The plan had fixed {{h4.margin}} as a price that does not matter. By use the difference is {{h4.cohort:full}} in the first sample and {{h4.fresh:full}} in the second, so there it could be larger than that.
~~~

## 81. `paper/src/full.md`

*Asked for by:* M4. *What changed:* what the price leaves out, and where the choice between rules matters.

Old:

~~~text
**What the cheaper checks miss.**
~~~

New:

~~~text
**The price counts looks, not the noticing.** To know that a file came, went or moved one must compare commits. On our computer and local copies this took {{notice.one}} ms, more than the look itself with {{cost.path}} ms. So where the check is a look in the files, a look at every use is simpler and misses nothing that the program can see either. That is an inference from the price, for paths only. The choice between rules matters where a check is dear, as for versions with {{cost.version}} ms, or for lines that need a model or a run.

**What the cheaper checks miss.**
~~~

## 82. `paper/src/full.md`

*Asked for by:* READER C2, C3, D; critic's Practice. *What changed:* why the mark catches less; which edit is meant.

Old:

~~~text
it catches {{flag.path.caught.use}} of the stale uses and doubts {{flag.path.alarm.use}} of the true ones. What counts as a change decides this.
~~~

New:

~~~text
it catches {{flag.path.caught.use}} of the stale uses and doubts {{flag.path.alarm.use}} of the true ones. It catches less than the check after a change, since it counts only changes after the last edit of the line itself. What counts as a change decides this.
~~~

## 83. `paper/src/full.md`

*Asked for by:* critic, Text: can go. *What changed:* one sentence stays in the text; the section goes to the appendix.

Old:

~~~text
# Could it have been known? {#forecast}

A result is only news if a careful reader could not have told it beforehand. Before the run, two language models got <<17|number of questions in the forecast packet>> questions with several answers each, the definitions, and no result. Their answers were sealed.

<<table:forecast>>

: What two readers foretold {#tab:forecast .page note="Reader 1 is Claude Sonnet 5.6, reader 2 Claude Opus 5.6, the model that finished the study, in a session that saw only the packet. Near: the answer next to the right one."}

Each had {{fore.r1:k}} of {{fore.r1:n}} right. Guessing gives {{fore.guess}} on average. What both foretold we call *measured*, not discovered. These are {{fore.both:k}} results, among them that versions go stale fastest, that the first weeks are the riskiest, how high the rate for paths is, and that nothing clear is left with <<60 days>> allowed inside projects. Neither foretold that the share corrected in the same commit would rise, nor how high it would be at the end. The forecasts were scored with a program and rules that were fixed before the readers had the packet.
~~~

New:

~~~text
(taken out)
~~~

## 84. `paper/src/full.md`

*Asked for by:* CHECK 13; critic, Text. *What changed:* the forecast in the appendix, with the 60 days told as pooled.

Old:

~~~text
## Every rule for paths {#all-rules}
~~~

New:

~~~text
## What two readers foretold {#forecast}

Before the run, two language models got <<17|number of questions in the forecast packet>> questions with several answers each, the definitions, and no result. Their answers were sealed. Each had {{fore.r1:k}} of {{fore.r1:n}} right, and guessing gives {{fore.guess}} on average. What both foretold we call *measured*, not discovered. These are {{fore.both:k}} results. Among them are that versions go stale fastest, that the first weeks are the riskiest and how high the rate for paths is. The last is that with both samples together nothing clear is left with <<60 days>> allowed inside projects. Neither foretold that the share corrected in the same commit would rise, nor how high it would be at the end. The forecasts were scored with a program and rules that were fixed before the readers had the packet. Two models of one maker are weak evidence for what a reader could have known.

<<table:forecast>>

: The questions and how each reader did {#tab:forecast .page note="Reader 1 is Claude Sonnet 5.6, reader 2 Claude Opus 5.6, the model that finished the study, in a session that saw only the packet. Near: the answer next to the right one."}

## Every rule for paths {#all-rules}
~~~

## 85. `paper/src/full.md`

*Asked for by:* critic, Text. *What changed:* the one sentence.

Old:

~~~text
The plan also states what would refute the study as a whole:
~~~

New:

~~~text
Two language models that saw only the questions foretold {{fore.r1:k}} of {{fore.r1:n}} results each, where guessing gives {{fore.guess}} (@sec:forecast); neither foresaw the rise in the same commit.

The plan also states what would refute the study as a whole:
~~~

## 86. `paper/src/full.md`

*Asked for by:* decision 5. *What changed:* the table of both programs.

Old:

~~~text
## A second computation {#recount}
~~~

New:

~~~text
## The repaired program {#repaired}

The review of the programs came after the results (@sec:following). @tab:repaired has each main number both ways. Paths go stale a little faster with the repaired program, {{rep.rate26.path.fixed:full}} instead of {{rep.rate26.path:full}} in <<2026>>. The share corrected in the same commit starts lower and ends as high. The stale uses move most, and there the repaired number is a ceiling. [All {{rep.same}} answers in @tab:predictions stay the same]{.claim holds="rep.same.v == 11"}.

Two things move. <<H2d>> still has no answer, but it comes nearer to *alike*: without any one of {{rep.h2d.alike.fixed}} projects it is that, against {{rep.h2d.alike}} with the program of the plan. And with <<60 days>> allowed, [the rise for paths inside projects is just shown, {{rep.sixty.fixed:full}} points per quarter, but not with the measured label error put in, {{rep.sixty.error:ci}}]{.claim holds="rep.sixty.fixed.lo > 0 and rep.sixty.error.lo < 0"}. So it stays unclear.

<<table:repaired>>

: Each main number with the program of the plan and with the repaired one {#tab:repaired .page note="In brackets 95% intervals, for ratios before the factor of the controls. At most: the records do not say when the added stale lines were put right, so they count as stale to the last day."}

The records leave three gaps. A new wording that had stood in the note before cannot be told from an old one. A path that opened only through a link when it was written stays false. And a path whose folder became a link is followed to that commit and no further.

## A second computation {#recount}
~~~

## 87. `paper/src/full.md`

*Asked for by:* M4. *What changed:* the objection answered by sample, with the simplest rule.

Old:

~~~text
For paths it did not. The plan had fixed beforehand
~~~

New:

~~~text
For paths it did not in the first sample, nor by project; by use in the second it may. The plan had fixed beforehand
~~~

## 88. `paper/src/full.md`

*Asked for by:* decision 2; A2. *What changed:* the scale and the kind of commit among the limits.

Old:

~~~text
- *Merged commits hide steps.* A project that merges a whole change as one commit will look as if it corrected its notes at once. If more projects did this over the year, part of the rise is made by that. We did not measure it.
~~~

New:

~~~text
- *Merged commits hide steps.* More of the breaks came through pull requests at the end, and among single direct commits inside projects the interval of the rise includes zero. So we cannot rule out that the way of merging makes a part of it.
- *The background rose too.* In proportion the true paths beside a broken one left {{scale.gone.ratio}} times as often at the end as at the start, similar commits edited notes {{scale.like.ratio}} times as often and all commits {{scale.every.ratio}} times, against {{scale.corr.ratio}} times for corrections. The gap is wide in points and in odds, not in ratios (@tab:scales).
~~~

## 89. `paper/src/full.md`

*Asked for by:* READER E10. *What changed:* plainer.

Old:

~~~text
1. *One control failed by its letter.* We expected
~~~

New:

~~~text
1. *One control missed its aim.* We expected
~~~

## 90. `paper/src/full.md`

*Asked for by:* CHECK 9. *What changed:* the number that spoke against the tests.

Old:

~~~text
gave <<5.3%|result of the larger trial, in the plan's record>> false alarms at a level of <<5%|level fixed in the plan>>, and the tests were used as they are.
~~~

New:

~~~text
gave <<5.3%|result of the larger trial, in the plan's record>> false alarms at a level of <<5%|level fixed in the plan>> over all sets, but <<6.9%|result of the larger trial, in the plan's record>> in those where all three tests could run. The tests were kept as they are.
~~~

## 91. `paper/src/full.md`

*Asked for by:* the looks after review 3; decision 5. *What changed:* what was added, in which order.

Old:

~~~text
Three more looks came after it: the rise for old lines, the rise in a fixed set of projects, and other lots of <<50>> statements per project.
~~~

New:

~~~text
Three more looks came after it: the rise for old lines, the rise in a fixed set of projects, and other lots of <<50>> statements per project.
11. *Looks after a review of the finished text.* These are the true paths beside a broken one, the kinds of commits, the base rate of edits, the notes that ended, the labels on corrections, the repaired program, and four small looks: finds elsewhere, the time to notice a change, @tab:starting and the paths false when written. Definitions, and what each outcome would change in this text, were stamped before the numbers. Two came later and have no such stamp: the three scales of @tab:scales, and the breaking commits without a partner.
~~~

## 92. `paper/src/full.md`

*Asked for by:* renumbered. *What changed:* one item more before it.

Old:

~~~text
11. *The program that prints each prediction
~~~

New:

~~~text
12. *The program that prints each prediction
~~~

## 93. `paper/src/full.md`

*Asked for by:* renumbered. *What changed:* one item more before it.

Old:

~~~text
12. *Figures.* The plan lists
~~~

New:

~~~text
13. *Figures.* The plan lists
~~~

## 94. `paper/src/full.md`

*Asked for by:* READER D1; M4; outcome table. *What changed:* few of those that were true; the rise and the price with their limits.

Old:

~~~text
In these projects few paths in notes files were wrong a year after they were written, and more of the versions. Paths did not break less often at the end of <<2026>> than a year before. But the commit that broke one now mostly corrected it as well. Why, we do not know. [Checking a path again after a change finds what a check every <<7 days>> misses, for little more or for less]{.claim holds="h4.use.hi < h4.margin.v and ttl7.path.missed.use.lo > 0"}. Doubting a line for its age alone does more harm than good if a false doubt weighs like a missed error.
~~~

New:

~~~text
Of the lines that were true when written, few paths and more of the versions were wrong and still there a year later. Paths did not break less often at the end of <<2026>> than a year before. But the commit that broke one now mostly corrected it as well. Why, we do not know, and among single direct commits inside projects we cannot tell whether that share rose. [Checking a path again after a change finds what a check every <<7 days>> misses, for little more or for less in the first sample and by project; by use in the second sample the price may be higher]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. Doubting a path for its age alone does more harm than good if a false doubt weighs like a missed error.
~~~

## 95. `paper/src/full.md`

*Asked for by:* B; who did what. *What changed:* the labels on corrections in the table of models.

Old:

~~~text
| Second computation of the results on the new projects | Claude Sonnet 5.6 |
~~~

New:

~~~text
| Labels of the corrections: first pass | Claude Sonnet 5.6 |
| Labels of the corrections: second pass | Claude Opus 5.6 |
| Labels of the corrections: decision on one item | Claude Haiku 5.5 |
| Second computation of the results on the new projects | Claude Sonnet 5.6 |
~~~

## 96. `paper/src/references.bib`

*Asked for by:* CITATIONS, smaller. *What changed:* article number from Crossref.

Old:

~~~text
volume = {29},
  number = {1},
  doi = {10.1007/s10664-023-10397-6},
~~~

New:

~~~text
volume = {29},
  number = {1},
  pages = {5},
  doi = {10.1007/s10664-023-10397-6},
~~~

## 97. `paper/src/references.bib`

*Asked for by:* CITATIONS, smaller. *What changed:* pages from Crossref.

Old:

~~~text
year = {2023},
  doi = {10.1109/icsme58846.2023.00071},
~~~

New:

~~~text
year = {2023},
  pages = {553--557},
  doi = {10.1109/icsme58846.2023.00071},
~~~

## 98. `paper/src/references.bib`

*Asked for by:* CITATIONS 7. *What changed:* the post says how notes are checked; the expiry stands in the documentation.

Old:

~~~text
urldate = {2026-12-24},
  supports = {A shipped system checks the cited code locations before a stored note is used, and lets notes expire.}
}
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {A shipped system checks the cited code locations before a stored note is used.}
}

@misc{github2026memorydocs,
  author = {{GitHub}},
  title = {{About GitHub Copilot Memory}},
  year = {2026},
  howpublished = {GitHub Docs},
  url = {https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory},
  urldate = {2026-12-25},
  supports = {Stored notes expire after a period without reinforcement.}
}
~~~

## 99. `paper/src/references.bib`

*Asked for by:* CITATIONS 3, 4, 5. *What changed:* source opened again; what the text now takes from it.

Old:

~~~text
urldate = {2026-12-24},
  supports = {41,090 path claims;
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {59% of the dated stale paths went stale within a month; per 100 statement-months 1.86 for notes and 1.83 for READMEs inside projects with both; 41,090 path claims;
~~~

## 100. `paper/src/references.bib`

*Asked for by:* CITATIONS 6. *What changed:* source opened again.

Old:

~~~text
urldate = {2026-12-24},
  supports = {247,694 instruction lifetimes
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {247,694 instruction lifetimes
~~~

## 101. `paper/src/references.bib`

*Asked for by:* CITATIONS 8. *What changed:* the followed line was one that the task needed.

Old:

~~~text
urldate = {2026-12-24},
  supports = {Agents followed the stale line when the task touched it,
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {Agents often followed the stale line when the task needed it,
~~~

## 102. `paper/src/references.bib`

*Asked for by:* CITATIONS 11. *What changed:* refresh against no refresh.

Old:

~~~text
urldate = {2026-12-24},
  supports = {Compares scheduled refresh and expiry with cache age on a generated timeline of enterprise data.}
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {Compares scheduled refresh with no refresh on a generated timeline of enterprise data.}
~~~

## 103. `paper/src/references.bib`

*Asked for by:* CITATIONS 1, 9. *What changed:* source opened again.

Old:

~~~text
urldate = {2026-12-24},
  supports = {230 of 18,048 references
~~~

New:

~~~text
urldate = {2026-12-25},
  supports = {230 of 18,048 references
~~~

## 104. `paper/src/short.toml`

*Asked for by:* decision 3. *What changed:* the file with the commits without a partner is an input.

Old:

~~~text
"data/scales.json",
~~~

New:

~~~text
"data/scales.json", "data/similar-commits.json",
~~~

## 105. `paper/src/full.toml`

*Asked for by:* decision 3. *What changed:* the file with the commits without a partner is an input.

Old:

~~~text
"data/scales.json",
~~~

New:

~~~text
"data/scales.json", "data/similar-commits.json",
~~~

## 106. `paper/src/full.md`

*Asked for by:* CHECK 5. *What changed:* the plan's rule for wide intervals holds in this table too.

Old:

~~~text
The share false at the newest commit is shown because the plan asks for it, and we make no statement from it.
~~~

New:

~~~text
The share false at the newest commit is shown because the plan asks for it, and we make no statement from it; where the upper end is more than three times the lower, only the interval stands, as the plan wants.
~~~

# Part two: after two more readers

25 December 2026. A check of the edits above (CHECK-2) and a second newcomer (READER-2) read the text of commit `63b1f62`. What follows is each change of `paper/src/full.md` since then, 91 in all, with the finding that asked for it, and then the rules by which words were made the same. `RESPONSE-TO-REVIEW-3.md` answers each finding.

**The short version was written anew.** An old-and-new list would hold the whole text twice. Its earlier text is `paper/src/short.md` of commit `63b1f62`, and `LIMITS-OF-THE-SHORT-VERSION.md` says where each of its limits stands now.

**Figures and tables, both versions.** Figure 1: the title begins with "Estimate", "wrong" is "stale", and "stale for a while" is explained in the note. Figure 2: new names for its two groups. Figure 3: the title no longer speaks of samples. Figure 4 (full): 16 new rows for the rise inside projects, among them the four whose interval includes zero; five rows that repeat the main analysis to the last printed digit are not drawn, and the note says so; new title. Table of predictions: "alike, with a condition" for H3a; in the short version words without numbers. Table of the repaired program: "at most" in three more rows. The table of forecasts is gone.

## II.1

*Asked for by:* decision after the second reading; READER-2, 5.2.

Old:

~~~text
but among single direct commits inside projects by {{style.direct.inside:full}} points per quarter, an interval that includes zero, so there we cannot tell]{.claim holds="slope.path.same.inside.cohort.lo > 0 and slope.path.same.inside.fresh.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. The rise is smaller if corrections within <<7|parameter of a rule, fixed in the plan>> or <<30 days>> count, and unclear with <<60|parameter of a rule, fixed in the plan>>. We also replayed rules for trusting a line. [Checking a path again when its file came, went or moved, or the notes were edited, costs at most {{h4.margin}} checks per <<100>> uses more than checking every <<7 days>>: shown in the first sample, and by project in both]
~~~

New:

~~~text
but inside projects this is not shown for single direct commits ({{style.direct.inside}} points per quarter, {{style.direct.inside:ci}}) or for paths written before October <<2025>>]{.claim holds="slope.path.same.inside.cohort.lo > 0 and slope.path.same.inside.fresh.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0 and old.path.inside.lo < 0 and old.path.inside.hi > 0"}. If later corrections count too, the rise is smaller. We also replayed rules for trusting a statement. [Checking a path again after its file or the notes changed costs at most {{h4.margin}} checks per <<100>> later commits more than checking every <<7 days>>: shown in the first sample, and in both if each project counts the same]
~~~

## II.2

*Asked for by:* CHECK-2 5.

Old:

~~~text
, not by use in the second. It misses nothing that our program can see, which is so by construction. Of <<4>> planned tests two held with a condition, one is not settled and one gave no answer. [The labels say that the program misses some stale lines: the rate for paths could be up to {{times.path}} times as high. The labels were made by language models. No label was checked one by one by a person.]
~~~

New:

~~~text
. It misses nothing that our program can see, which is so by construction. Of <<4>> planned tests two held with a condition, one found two rates alike, with a condition, and one gave no answer. Of seven findings from trial projects six held. [The labels were made by language models, and no person checked any of them. By these labels the rates could be up to {{times.path}} times (paths) and {{times.command}} times (commands) as high.]
~~~

## II.3

*Asked for by:* READER-2, 5.1.

Old:

~~~text
By a later count, about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions were wrong and still there after a year.
~~~

New:

~~~text
By our estimate about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are false and still there a year later, all dates mixed.
~~~

## II.4

*Asked for by:* READER-2, 3.

Old:

~~~text
When a task needed a line that was out of date
~~~

New:

~~~text
When a task needed something in them that was out of date
~~~

## II.5

*Asked for by:* READER-2, 3.

Old:

~~~text
how often a line goes wrong, for how long, and which rule would have noticed.
~~~

New:

~~~text
how often a file path, a command or a version in the notes becomes false, for how long, and which rule would have noticed. We call each of these a *statement*. It is *stale* if it was true when written, a later commit made it false, and it still stands there.
~~~

## II.6

*Asked for by:* READER-2, 5.1.

Old:

~~~text
After a year about {{year.path.in100}} in <<100>> paths is wrong and still there, and {{year.version.in100}} in <<100>> versions. Most of the others were never wrong. The picture holds only lines that were true when written, of all ages and dates together. So it is not the chance that a line in a notes file is wrong, and no real year looked like it:
~~~

New:

~~~text
This is an estimate: after a year about {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are stale. Most of the others never were. The picture holds only statements that were true when written, of all ages and dates together. So it is not the chance that a statement in a notes file is false, and no real year looked like it:
~~~

## II.7

*Asked for by:* READER-2, 2.

Old:

~~~text
Did people take lines out because the thing they name was about to go? We drew <<300|size of a sample taken after the results were known>> paths that were taken out while true and found what {{lot.found:k}} of them name. Of these, {{lot.d30:full}} had lost it <<30 days>> later.
~~~

New:

~~~text
Were paths taken out just before what they name disappeared? Mostly not. We drew <<300|size of a sample taken after the results were known>> paths that were taken out while true and found what {{lot.found:k}} of them name. For {{lot.d30:full}} of these it was gone <<30 days>> later. Notes corrected shortly before the break are among them, and @fig:rise does not count them as corrections.
~~~

## II.8

*Asked for by:* READER-2, 3.

Old:

~~~text
that most repairs come in the breaking commit, and that a checker is mostly wrong about lines that never were true
~~~

New:

~~~text
that most corrections come in the breaking commit, and that a checker is mostly wrong about statements that never were true
~~~

## II.9

*Asked for by:* READER-2, 5.5; CHECK-2 12.

Old:

~~~text
1. *Check a path at every use, if the check is a look in the files.* One look took {{cost.path}} ms on our computer, so a rule for when to look saves little. This is for paths only, and it is our inference from the price; we did not test it.
~~~

New:

~~~text
1. *Check a path at every use, if the check only looks for the file.* One check took {{cost.path}} ms on our computer, in local copies, so a rule for when to check saves little. This is for paths only, and it is our inference from the price; we did not test it. The author maintains Holdfast, a tool that checks a statement when it is used, and so has an interest in this advice.
~~~

## II.10

*Asked for by:* READER-2, 3; CHECK-2 12.

Old:

~~~text
2. *Where a check is dear, run it
~~~

New:

~~~text
2. *If a check is expensive, run it
~~~

## II.11

*Asked for by:* CHECK-2 12.

Old:

~~~text
and {{notice.ten}} ms over ten commits: medians on this computer, for {{notice.projects}} local copies.
~~~

New:

~~~text
and {{notice.ten}} ms over ten commits. These are medians on this computer, for {{notice.projects}} local copies; in one of ten copies it took {{notice.one.p90}} and {{notice.ten.p90}} ms or more.
~~~

## II.12

*Asked for by:* READER-2, 5.11.

Old:

~~~text
4. *Do not read silence as proof.* A moved file that the program finds elsewhere, a command that exists and fails, and a line that it cannot read raise no alarm.
~~~

New:

~~~text
4. *Do not take silence for "true".* A file that moved and kept its name raises no alarm in our program. Neither does a command that exists and fails, nor a statement that it cannot read.
~~~

## II.13

*Asked for by:* READER D5; READER-2, 2.

Old:

~~~text
Price: a line. Of the paths that the breaking commit left wrong, {{unrepaired.path}} were not put right by the end, or {{unrepaired.path.strict}} if the end of a whole notes file is no repair.
~~~

New:

~~~text
Price: one line of text. When the breaking commit did not correct a path, {{unrepaired.path}} of these paths were still stale at the end of our data, or {{unrepaired.path.strict}} if the end of a whole notes file is no correction. We did not test this advice.
~~~

## II.14

*Asked for by:* READER-2, 2.

Old:

~~~text
Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them. The few labels put the ones that were really false anywhere between {{wrote.lo}} and {{wrote.hi}} (@sec:labels).
~~~

New:

~~~text
Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them. We have few labels; they suggest that {{wrote.lo}} to {{wrote.hi}} of these really were (@sec:labels).
~~~

## II.15

*Asked for by:* READER-2, 2.

Old:

~~~text
This weighs a false doubt like a missed error.
9.
~~~

New:

~~~text
This assumes that a false doubt is as bad as a missed error.
9.
~~~

## II.16

*Asked for by:* READER-2, 3.

Old:

~~~text
**Life of a line.** Chakrabarti
~~~

New:

~~~text
**Life of an instruction.** Chakrabarti
~~~

## II.17

*Asked for by:* READER-2, 3.

Old:

~~~text
That study does not ask whether the line is true.
~~~

New:

~~~text
That study does not ask whether the instruction is true.
~~~

## II.18

*Asked for by:* READER-2, 2.

Old:

~~~text
If a find elsewhere counted as gone, {{strict.rate26.path:full}}
~~~

New:

~~~text
If a file found only elsewhere counted as missing, {{strict.rate26.path:full}}
~~~

## II.19

*Asked for by:* READER-2, 3.

Old:

~~~text
- The same commit also takes out or rewords the line. The statement was *corrected in the same commit*.
- The line stays. The statement *goes stale*. It is *put right* when a later commit changes the line, when the notes file ends, or when what the line names comes back.
~~~

New:

~~~text
- The same commit also takes out or rewords the line. The statement was *corrected in the same commit*. By this rule a merge counts as one commit, and so does a pull request that is merged as one.
- The line stays. The statement *goes stale*. It is *corrected later* when a later commit changes the line, when the notes file ends, or when what it names comes back.
~~~

## II.20

*Asked for by:* CHECK-2 7.

Old:

~~~text
What the records do not say is when the added lines of the second fault were put right. They count as stale to the last day, so the number of stale uses is a ceiling.
~~~

New:

~~~text
What the records do not say is when the added statements of the second fault were corrected. They count as stale to the last day, so the number of stale uses and the shares still stale after a year are upper limits.
~~~

## II.21

*Asked for by:* READER-2, 3.

Old:

~~~text
One thing is not a finding. The look-up defines what "stale" means here. A rule that runs it after each change that could matter catches all stale uses by construction.
~~~

New:

~~~text
One thing is not a finding. We define *stale* as "our check fails". So a rule that runs the check after each change that could matter catches all stale uses by construction.
~~~

## II.22

*Asked for by:* READER-2, 3.

Old:

~~~text
A rule with a check runs the look-up at chosen moments
~~~

New:

~~~text
A rule with a check runs it at chosen moments
~~~

## II.23

*Asked for by:* READER-2, 3.

Old:

~~~text
*A check after a change* runs the look-up at the first use
~~~

New:

~~~text
*A check after a change* runs at the first use
~~~

## II.24

*Asked for by:* READER-2, 3.

Old:

~~~text
*A check every <<7 days>>* runs it at the first use when the last result is older than that.
~~~

New:

~~~text
*A check every <<7 days>>* runs at the first use when the last result is older than that.
~~~

## II.25

*Asked for by:* READER-2, 2.

Old:

~~~text
Each session was condensed once by its harness, during the last sheet.
~~~

New:

~~~text
The harness shortened the context of each session once, during the last sheet.
~~~

## II.26

*Asked for by:* READER-2, 2.

Old:

~~~text
Each session was condensed once by its harness.

~~~

New:

~~~text
The harness shortened the context of each session once.

~~~

## II.27

*Asked for by:* CHECK-2 1.

Old:

~~~text
The same two models read them, without the quarter and our verdict, but with the commit message and the difference.
~~~

New:

~~~text
The file that we stamped before the reading said that the author of the program would not label. The second pass was nevertheless made by the model that finished the program. The first pass alone, by Claude Sonnet 5.6, called {{fix.first:kn}} real corrections. Both models read the items without the quarter and our verdict, but with the commit message and the difference.
~~~

## II.28

*Asked for by:* CHECK-2 1.

Old:

~~~text
The same author's models wrote both, so they can share a misreading of the task.
~~~

New:

~~~text
Models of one maker wrote both, so they can share a misreading of the task.
~~~

## II.29

*Asked for by:* READER-2, 2.

Old:

~~~text
A group that is chosen by its outcome would change its members. Of {{deal.bad:n}} group sizes <<12|count from the record of deviations>> changed in the first full run, all in two slopes with too few commits to be fitted. The list of allowed reasons did not name this then, and does now.
~~~

New:

~~~text
Dealing the outcomes out again should not change the size of a group. Of {{deal.bad:n}} group sizes <<12|count from the record of deviations>> did change in the first full run, all in two slopes with too few commits to be fitted. We added that reason to the list of allowed ones after seeing it.
~~~

## II.30

*Asked for by:* decision after the second reading; READER-2, 3.

Old:

~~~text
In the text we say *held* and *no answer*, and for an *alike* that turns with a reasonable other weighting *not settled*. The words of the plan stand in the tables.
~~~

New:

~~~text
In the text we say *held* for the first and *no answer* for the last. Where another choice changes an answer, we add *with a condition* and name it.
~~~

## II.31

*Asked for by:* READER-2, 2.

Old:

~~~text
The plan also said beforehand which tests were likely to give no answer. If the trial data showed the truth, the chance to show the effect was
~~~

New:

~~~text
The plan expected little of two tests. If the trial data showed the truth, the chance to show the effect was
~~~

## II.32

*Asked for by:* READER B6; CHECK-2.

Old:

~~~text
a name in an example. In the trial data
~~~

New:

~~~text
a name in an example. The other {{lab.new.wastrue}} were true. In the trial data
~~~

## II.33

*Asked for by:* READER-2, 2.

Old:

~~~text
Adjusted with the labels it lies between {{now.path.fixed:ci}}.
~~~

New:

~~~text
Adjusted with the labels the interval is {{now.path.fixed:ci}}.
~~~

## II.34

*Asked for by:* READER-2, 2.

Old:

~~~text
The same holds for the share that is false when written: {{born.path.raw:full}} as the program reads it, and between {{born.path.fixed:ci}} adjusted.
~~~

New:

~~~text
The same holds for the share that is false when written: {{born.path.raw:full}} as the program reads it, and an interval of {{born.path.fixed:ci}} when adjusted.
~~~

## II.35

*Asked for by:* CHECK-2 6; READER-2, 2.

Old:

~~~text
So it lies anywhere between {{wrote.lo}} and {{wrote.hi}}. Of the paths that were true when written {{wrote.later}} went stale later. The labels do not decide which of the two is larger.
~~~

New:

~~~text
Together these allow {{wrote.lo}} to {{wrote.hi}}. That covers only paths that the program called false, and it also misses some. Of the paths that were true when written {{wrote.later}} went stale later. So we cannot tell whether more paths were false from the start or became false later.
~~~

## II.36

*Asked for by:* REVIEW-3 M1 (CHECK-2).

Old:

~~~text
This belongs beside each result about versions in this paper.
~~~

New:

~~~text
This belongs beside each result about versions in this paper. Of the paths that the program calls corrected in the same commit, it settles {{second.once.path.settled}} and contradicts {{second.once.path.against:kn}}, mostly because the same line still stands in the notes.
~~~

## II.37

*Asked for by:* CHECK-2 4.

Old:

~~~text
Share, and number of statements followed for so long. An empty cell: too few were followed. Added after a review, without intervals.
~~~

New:

~~~text
Share, and number of statements written early enough to be followed for so long. One that left the notes before then counts as not stale. An empty cell: fewer than 100 such statements. Added after a review, without intervals.
~~~

## II.38

*Asked for by:* CHECK-2 4.

Old:

~~~text
Later quarters lie lower than this one at the same age, but most of their lines were not followed for a year.
~~~

New:

~~~text
Later quarters lie lower than this one at the same age, but most of their statements were written too late to be followed for a year.
~~~

## II.39

*Asked for by:* CHECK-2 11.

Old:

~~~text
<<1.86|number from the cited source>> and <<1.83|number from the cited source>> per <<100>> statement-months [@ghimire2026map].
~~~

New:

~~~text
<<1.86|number from the cited source>> and <<1.83|number from the cited source>> per <<100>> statement-months [@ghimire2026map]. That is for paths, for READMEs only, and with those corrected at once counted in.
~~~

## II.40

*Asked for by:* CHECK-2 10.

Old:

~~~text
We tested this rise in more ways than any other result, and one test weakens it.
~~~

New:

~~~text
The rise is there over all projects under each choice, and inside projects under most. It is not shown inside projects for single direct commits, for old paths, or in the first sample once <<30 days>> are allowed. We tested it in more ways than any other result, and by the stamped rule it is weakened.
~~~

## II.41

*Asked for by:* CHECK-2 1; decision after the second reading.

Old:

~~~text
Two language models of one maker, one of them the author's model, put {{fix.all:k}} of {{fix.all:n}} as put right ({{fix.all:ci}}, exact interval).
~~~

New:

~~~text
Mostly yes. Two language models of one maker, one of them the model that finished the program, called {{fix.all:k}} of {{fix.all:n}} real corrections ({{fix.all:ci}}, exact interval). The other model alone called {{fix.first:kn}} that.
~~~

## II.42

*Asked for by:* READER-2, 2.

Old:

~~~text
**Are notes just rewritten more often?** Then the other, true lines of the same notes should leave as well.
~~~

New:

~~~text
**Where does the rise come from?** In part, more breaking commits touch the notes at all. They edited the notes file for {{plac.edited.y2025Q4}} of the broken paths in the first quarter and for {{plac.edited.y2026Q4}} in the last. [Among those edits alone the share corrected went from {{plac.among.y2025Q4}} to {{plac.among.y2026Q4}}, and inside projects it rose by {{plac.among.corrected.inside:full}} points per quarter, against {{plac.corrected.inside:full}} for all broken paths with an unbroken one beside them]{.claim holds="plac.among.corrected.inside.lo > 0 and plac.corrected.inside.v > plac.among.corrected.inside.v"}. An edit may itself be the correction. So this says where the rise lies and not why it came. Our first text left this out, although the stamped file had promised it; a reader found the gap.

**Are notes just rewritten more often?** That is not all of it. If it were, the other, true paths of the same notes would leave as well.
~~~

## II.43

*Asked for by:* CHECK-2 3.

Old:

~~~text
For {{plac.without}} broken paths no unbroken one stood in the note.
~~~

New:

~~~text
Among commits that edited the notes, too, corrections rose faster than the true paths left, by {{plac.among.difference.inside:full}} points. For {{plac.without}} broken paths no unbroken one stood in the notes.
~~~

## II.44

*Asked for by:* READER-2, 2.

Old:

~~~text
**Are notes edited more often in general?** Yes. Of all commits
~~~

New:

~~~text
**Are notes edited more often in general?** Yes, but breaking commits changed far more than similar commits that break nothing: they edited notes more often by {{scale.brk.points:full}} points at the end than at the start, the others by {{scale.like.points:full}}. This holds for {{partner.yes}} of {{partner.asked}} breaking commits. For the large ones, which had no similar commit to compare with, we cannot say. In detail: of all commits
~~~

## II.45

*Asked for by:* READER-2, 2.

Old:

~~~text
We also looked for a partner to each of {{partner.asked}} breaking commits: a commit shortly before, in the same quarter, that breaks nothing and changes about as many files. For {{partner.yes}} there was one. The breaking commits among them edited a note more often by {{scale.brk.points:full}} points at the end than at the start, their partners by {{scale.like.points:full}}. The other {{partner.no}} had no partner.
~~~

New:

~~~text
For each breaking commit we looked for a partner: a commit shortly before, in the same quarter, that breaks nothing and changes about as many files. {{partner.no}} had none.
~~~

## II.46

*Asked for by:* READER-2, 2.

Old:

~~~text
 So for large commits this comparison says nothing.
~~~

New:

~~~text
(taken out)
~~~

## II.47

*Asked for by:* REVIEW-3 M2a (CHECK-2).

Old:

~~~text
Had the mix stayed as it was, the last share would be {{style.stayed}} instead of {{rise.y2026Q4}}.
~~~

New:

~~~text
Had the mix stayed as it was, the last share would be {{style.stayed}} instead of {{rise.y2026Q4}}. One more sign speaks against merging as the whole reason: with corrections up to one day later counted, which covers short branches, the rise over all projects is {{slope.path.d1:full}} points per quarter instead of {{slope.path.same:full}}.
~~~

## II.48

*Asked for by:* READER-2, 5.10.

Old:

~~~text
**With the measured label error put in, it stays.** With the errors that the labels measured on lines gone stale, and with each worse pattern of errors in @tab:scenarios, the rise for paths stays. The level is less firm.
~~~

New:

~~~text
**With the measured label error put in, the rise stays, and the level is less firm.** The rise for paths stays with the errors that the labels measured on statements gone stale, and with each worse pattern of errors in @tab:scenarios.
~~~

## II.49

*Asked for by:* READER-2, 3.

Old:

~~~text
Of the paths that went stale, {{repair.path:full}} had been put right by the end, of the commands {{repair.command:full}} and of the versions {{repair.version:full}}. If the end of a whole notes file is no repair, {{unrepaired.path.strict}} of the paths were not put right, instead of {{unrepaired.path}}. With those never put right included, the median line was right again after
~~~

New:

~~~text
Of the paths that went stale, {{repair.path:full}} had been corrected by the end, of the commands {{repair.command:full}} and of the versions {{repair.version:full}}. If the end of a whole notes file is no correction, {{unrepaired.path.strict}} of the paths were still stale, instead of {{unrepaired.path}}. With those never corrected included, the median statement was corrected after
~~~

## II.50

*Asked for by:* decision after the second reading.

Old:

~~~text
**<<H3a>> is not settled.** We had predicted that stale commands are put right faster than stale paths.
~~~

New:

~~~text
**<<H3a>>: alike, with a condition.** We had predicted that stale commands are corrected faster than stale paths.
~~~

## II.51

*Asked for by:* decision after the second reading.

Old:

~~~text
But the answer hangs on the large projects. With at most <<50>> statements from each project commands were put right faster,
~~~

New:

~~~text
But this answer hangs on the large projects. With at most <<50>> statements from each project commands were corrected faster,
~~~

## II.52

*Asked for by:* decision after the second reading.

Old:

~~~text
 So we call it not settled.
~~~

New:

~~~text
 So we do not take it for a finding that the two are corrected equally fast.
~~~

## II.53

*Asked for by:* READER-2, 3.

Old:

~~~text
[Stale versions were put right more slowly
~~~

New:

~~~text
[Stale versions were corrected more slowly
~~~

## II.54

*Asked for by:* READER-2, 5.6; decision after the second reading.

Old:

~~~text
The plan had fixed {{h4.margin}} as a price that does not matter.
~~~

New:

~~~text
The plan had said that up to {{h4.margin}} more checks per <<100>> uses are too few to matter. That limit was chosen after the trial data had been seen, and it is more than the whole price of a check every <<7 days>>, {{ttl7.path.checks.use}} by use.
~~~

## II.55

*Asked for by:* READER-2, 2; own check: the old text said that nearly each use in a quiet project finds the last result expired, and the data do not show that.

Old:

~~~text
By project the check after a change is the cheaper one, by {{h4.repo.cohort:full}} and {{h4.repo.fresh:full}}: a quiet project has few changes, but its uses lie so far apart that nearly each one finds the last result expired.
~~~

New:

~~~text
By project the check after a change is the cheaper one: the difference is {{h4.repo.cohort:full}} checks in the first sample and {{h4.repo.fresh:full}} in the second. In a quiet project fewer uses fall into <<7 days>>, so that rule checks at a larger share of them: {{ttl7.path.checks.repo}} checks per <<100>> uses by project against {{ttl7.path.checks.use}} by use.
~~~

## II.56

*Asked for by:* READER-2, 3.

Old:

~~~text
**The price counts looks, not the noticing.** To know that a file came, went or moved one must compare commits. On our computer and local copies this took {{notice.one}} ms, more than the look itself with {{cost.path}} ms. So where the check is a look in the files, a look at every use is simpler and misses nothing that the program can see either.
~~~

New:

~~~text
**The price counts checks, not the noticing.** To know that a file came, went or moved one must compare commits. On our computer and local copies this took {{notice.one}} ms, more than the check itself with {{cost.path}} ms. So where the check only looks for the file, a check at every use is simpler and misses nothing that the program can see either.
~~~

## II.57

*Asked for by:* READER-2, 3.

Old:

~~~text
The choice between rules matters where a check is dear, as for versions
~~~

New:

~~~text
The choice between rules matters where a check is expensive, as for versions
~~~

## II.58

*Asked for by:* CHECK-2 12.

Old:

~~~text
One check took {{cost.command}} ms for a command and {{cost.version}} ms for a version.
~~~

New:

~~~text
One check took {{cost.command}} ms for a command and {{cost.version}} ms for a version, on that computer.
~~~

## II.59

*Asked for by:* READER-2, 3.

Old:

~~~text
Trusting each path blindly is wrong at {{harm.never.path}} of <<1,000>> uses. Doubting each path older than <<30 days>> is wrong at {{harm.age30.path}}, nearly always by doubting a true one.
~~~

New:

~~~text
Trusting each path blindly errs at {{harm.never.path}} of <<1,000>> uses. Doubting each path older than <<30 days>> errs at {{harm.age30.path}}, nearly always by doubting a true one.
~~~

## II.60

*Asked for by:* READER-2, 3.

Old:

~~~text
A mark after a change to the file is the better doubt, wrong at {{harm.flag.path}}: it catches
~~~

New:

~~~text
A mark after a change to the file is the better doubt and errs at {{harm.flag.path}}: it catches
~~~

## II.61

*Asked for by:* READER-2, 2.

Old:

~~~text
It catches less than the check after a change, since it counts only changes after the last edit of the line itself.
~~~

New:

~~~text
It catches less than the check after a change, since it ignores changes made before the statement was last edited.
~~~

## II.62

*Asked for by:* READER-2, 3.

Old:

~~~text
The count of wrong uses weighs a false doubt like a missed stale line. A reader for whom a stale line is much worse may weigh it otherwise.
~~~

New:

~~~text
This count takes a false doubt to be as bad as a missed stale statement. A reader for whom a stale one is much worse may weigh it otherwise.
~~~

## II.63

*Asked for by:* READER-2, 3.

Old:

~~~text
**Commands and versions cost more.** What makes a command or a version wrong is an edit
~~~

New:

~~~text
**Commands and versions cost more.** What makes a command or a version false is an edit
~~~

## II.64

*Asked for by:* READER-2, 2.

Old:

~~~text
The numbers in the last section are far above that.
~~~

New:

~~~text
The differences in @sec:rules are far above that.
~~~

## II.65

*Asked for by:* decision after the second reading; CHECK-2 2; READER-2, 2.

Old:

~~~text
Each main result was computed again with other choices:
~~~

New:

~~~text
Only {{choices.robust:k}} of {{choices.robust:n}} results keep direction, conclusion and size under every choice that we tried. Each main result was computed again with other choices:
~~~

## II.66

*Asked for by:* decision after the second reading; CHECK-2 2.

Old:

~~~text
[Versions go stale faster than paths, and the share of paths corrected in the same commit rises, under each choice that we computed]{.claim holds="choice.faster.lowest.v > 1 and choice.rise.lowest.v > 0"}. The price of the check after a change depends on what counts as a use. @fig:choices shows these three.

![](figures/choices.toml)

 Of all {{choices.robust:n}} results {{choices.robust:k}} keep direction, conclusion and size under each choice.

~~~

New:

~~~text
@fig:choices shows three. [Versions go stale faster than paths under each choice. The share of paths corrected in the same commit rises over all projects under each choice, but not inside projects: in {{choice.inside.open:k}} of {{choice.inside.open:n}} rows there the interval includes zero]{.claim holds="choice.faster.lowest.v > 1 and choice.rise.rest.v > 0 and choice.inside.open.v > 0"}. These are single direct commits, paths written before October <<2025>>, and the first sample with <<30 days>> and with <<60 days>> allowed. The price of the check after a change depends on what counts as a use.

![](figures/choices.toml)

~~~

## II.67

*Asked for by:* CHECK-2 7.

Old:

~~~text
The stale uses move most, and there the repaired number is a ceiling.
~~~

New:

~~~text
The stale uses move most. For them, and for the shares stale after a year, the repaired number is an upper limit.
~~~

## II.68

*Asked for by:* READER-2, 2.

Old:

~~~text
Third, the <<50>> statements per project are drawn by lot, and another lot gives another ratio.
~~~

New:

~~~text
Third, the two computations drew different sets of <<50>> statements per project.
~~~

## II.69

*Asked for by:* READER-2, 3.

Old:

~~~text
It would be true of a bad look-up as well.
~~~

New:

~~~text
It would be true of a bad check as well.
~~~

## II.70

*Asked for by:* READER-2, 3.

Old:

~~~text
The rule could have cost far more than a fixed expiry, and for versions it does:
~~~

New:

~~~text
The rule could have cost far more than a check every <<7 days>>, and for versions it does:
~~~

## II.71

*Asked for by:* READER-2, 3.

Old:

~~~text
The rule knows only changes that the look-up can see;
~~~

New:

~~~text
The rule knows only changes that the check can see;
~~~

## II.72

*Asked for by:* READER-2, 2.

Old:

~~~text
*The labels come from language models,* and no person checked one.
~~~

New:

~~~text
*The labels come from language models of one maker,* and no person checked any of them.
~~~

## II.73

*Asked for by:* CHECK-2 8.

Old:

~~~text
More of the breaks came through pull requests at the end, and among single direct commits inside projects the interval of the rise includes zero. So we cannot rule out that the way of merging makes a part of it.
~~~

New:

~~~text
Fewer of the breaks came as single direct commits at the end, {{style.mix.direct.y2026Q4}} against {{style.mix.direct.y2025Q4}}, and among those inside projects the interval of the rise includes zero. So we cannot rule out that the way of merging makes a part of it.
~~~

## II.74

*Asked for by:* READER-2, 2.

Old:

~~~text
1. *One control missed its aim.* We expected
~~~

New:

~~~text
1. *One control missed its aim, with no effect on the results.* We expected
~~~

## II.75

*Asked for by:* READER-2, 2.

Old:

~~~text
The limit at which no result would have been computed, <<1%|limit fixed in the plan>>, is far away. No effect.
~~~

New:

~~~text
The limit at which no result would have been computed, <<1%|limit fixed in the plan>>, is far away.
~~~

## II.76

*Asked for by:* READER-2, 2.

Old:

~~~text
3. *Notes that began under another name.* The plan does not say what holds while a file has a name that is no notes file's. We counted such statements, {{named.differ:n}} results were computed again without them, and {{named.differ:k}} differ. In <<27|count from the record of deviations>> projects README and CONTRIBUTING were watched from too early a commit, which added <<96|count from the record of deviations>> statements that should not count.
~~~

New:

~~~text
3. *Notes that began under another name, with no effect on the results.* The plan does not say what holds while a file has a name that is no notes file's. We counted such statements. In <<27|count from the record of deviations>> projects README and CONTRIBUTING were watched from too early a commit, which added <<96|count from the record of deviations>> statements that should not count. Without all of these {{named.differ:n}} results were computed again, and {{named.differ:k}} differ, <<H2d>> among the {{named.differ:n}}.
~~~

## II.77

*Asked for by:* CHECK-2 1, 3.

Old:

~~~text
Definitions, and what each outcome would change in this text, were stamped before the numbers. Two came later and have no such stamp:
~~~

New:

~~~text
Definitions, and what each outcome would change in this text, were stamped before the numbers. In three points we did not keep to that file. It said that the author of the program would not label, and the model that finished the program made the second pass over the corrections; the first pass alone gives {{fix.first:kn}}. It promised the shares among commits that edited the notes, and our first text left them out until a reader found the gap. And @tab:starting asks for statements written early enough, not for statements still followed. Two analyses came later and have no such stamp:
~~~

## II.78

*Asked for by:* READER-2, 3.

Old:

~~~text
few paths and more of the versions were wrong and still there a year later.
~~~

New:

~~~text
few paths and more of the versions were stale a year later.
~~~

## II.79

*Asked for by:* decision after the second reading; READER-2, 5.2.

Old:

~~~text
Why, we do not know, and among single direct commits inside projects we cannot tell whether that share rose.
~~~

New:

~~~text
In part more of these commits touch the notes at all. Why, we do not know, and inside projects the rise is not shown for single direct commits or for paths written before October <<2025>>.
~~~

## II.80

*Asked for by:* READER-2, 3.

Old:

~~~text
Doubting a path for its age alone does more harm than good if a false doubt weighs like a missed error.
~~~

New:

~~~text
Doubting a path for its age alone does more harm than good if a false doubt is as bad as a missed error.
~~~

## II.81

*Asked for by:* decision after the second reading data and code.

Old:

~~~text
the labels of each pass and all results are released with this paper. The text of the lines is not,
~~~

New:

~~~text
the labels of each pass and all results are released with this paper: <<address>>. The text of the lines is not,
~~~

## II.82

*Asked for by:* READER-2, 3.

Old:

~~~text
**Interests.** The author maintains Holdfast, which is built on one of the rules compared here.
~~~

New:

~~~text
**Interests.** The author maintains Holdfast, an open tool that checks a statement in agents' notes when it is used.
~~~

## II.83

*Asked for by:* READER-2, 4.

Old:

~~~text
Hypotheses carry the names of the plan. Supported and replicated are the plan's words for what the text calls held.
~~~

New:

~~~text
Hypotheses carry the names of the plan. Supported and replicated are the plan's words for what the text calls held, undecided for no answer. A claim is a statement, instruction files are notes files, a hazard is a rate of going stale, repair is a later correction, a time-to-live is a check after so many days, and the structural touch flag is the mark after a change.
~~~

## II.84

*Asked for by:* READER-2, 4.

Old:

~~~text
The same for correction and repair {#tab:choices-repair
~~~

New:

~~~text
The same for corrections, in the same commit and later {#tab:choices-repair
~~~

## II.85

*Asked for by:* READER-2, 3.

Old:

~~~text
So a note that names `src/util.py` stays true here when the file moves to `old/src/util.py`, although a reader who follows it finds nothing.
~~~

New:

~~~text
So the path `src/util.py` stays true here when the file moves to `old/src/util.py`, although a reader who follows it finds nothing. This is the loosest point of our definition.
~~~

## II.86

*Asked for by:* READER-2, 3.

Old:

~~~text
A path that a note names twice is one statement
~~~

New:

~~~text
A path that stands twice in the same notes is one statement
~~~

## II.87

*Asked for by:* READER-2, 3.

Old:

~~~text
edited a followed note in the first quarter
~~~

New:

~~~text
edited followed notes in the first quarter
~~~

## II.88

*Asked for by:* REVIEW-3, text; READER-2, 6.

Old:

~~~text
Two models of one maker are weak evidence for what a reader could have known.

<<table:forecast>>

: The questions and how each reader did {#tab:forecast .page note="Reader 1 is Claude Sonnet 5.6, reader 2 Claude Opus 5.6, the model that finished the study, in a session that saw only the packet. Near: the answer next to the right one."}
~~~

New:

~~~text
The readers were Claude Sonnet 5.6 and Claude Opus 5.6, the model that finished the study, each in a session that saw only the packet. Two models of one maker are weak evidence for what a reader could have known. The released files hold each question with both answers.
~~~

## II.89

*Asked for by:* REVIEW-3, M4.

Old:

~~~text
*By use* adds up all uses, so busy projects weigh most.
~~~

New:

~~~text
*By use* adds up all uses, so busy projects weigh most: the uses of stale paths are spread as if they came from {{busy.path}} projects of equal weight.
~~~

## II.90

*Asked for by:* READER-2, 4.

Old:

~~~text
with the repaired one {#tab:repaired .page note="In brackets 95% intervals, 
~~~

New:

~~~text
with the repaired one {#tab:repaired .page note="Both samples together, to compare the two programs; where the samples differ in size the plan gives no common size. In brackets 95% intervals, 
~~~

## II.91

*Asked for by:* READER-2, 6.

Old:

~~~text
To list the names that changed between two commits took
~~~

New:

~~~text
To list the names that changed between two commits (`git diff --name-status`) took
~~~

## Words made the same, full version

Applied after the changes above, except where the word means something else.

| Before (a search pattern) | After |
|---|---|
| `\blines gone stale\b` | statements gone stale |
| `\bstale lines\b` | stale statements |
| `\bLines\b` | Statements |
| `\blines\b` | statements |
| `\bline\b` | statement |
| `\bbe put right\b` | be corrected |
| `\bput right\b` | corrected |
| `\bPut right later\b` | Corrected later |
| `\bis no repair\b` | is no correction |
| `\bThree more looks\b` | Three more analyses |
| `\bFive looks\b` | Five analyses |
| `\bfour small looks\b` | four small analyses |
| `\bLooks after\b` | Analyses after |
| `\bthe look-up\b` | the check |
| `\bThe look-up\b` | The check |
| `\ba look-up\b` | a check |
| `\bwrong and still there\b` | stale |
| `\bmade them wrong\b` | made them false |
| `\bgo wrong\b` | go stale |
| `The commit that breaks a statement\.` | The commit that breaks a statement. |
| `edited a note\b` | edited the notes |
| `left a note\b` | left the notes |
| `\bof the same note\b` | of the same notes |
| `in the same note\b` | in the same notes |
| `[Tt]he pilot\b` | the trial |
| `\bbecame wrong\b` | became false |
| `\bstill wrong\b` | still false |
| `\ba scan calls wrong\b` | a scan calls false |

# Part three: after a third check

25 December 2026. CHECK-3 read the short version that was written anew (commit `f283f7a`), its list of limits and Figure 4 of the full version. `RESPONSE-TO-REVIEW-3.md` answers its points. First the changes of the full version, then each changed paragraph of the short one, of the notes and titles of figures and of the table of predictions. The counts beside eight rows of Figure 4 were corrected as well; `DEVIATIONS.md` says which and why.

After that the figures got new forms, on the same numbers: Figure 3 has bars in rows, Figure 4 has groups of rows and a price axis from −4 to 4, and Figure 2 says for each group what it counts. Their notes changed with them and stand below. In the short version the note of Figure 1 no longer repeats what "stale" means, because the text beside it says so. The preview image of the page now shows what is still stale a year later, as the title of Figure 1 does; before, it also counted what was stale for a while. To draw it so, Figure 1 rounds its squares afresh: one square of the commands went from "taken out or reworded before it was stale" to "stale for a while". The shares printed beside the squares are the same. In section 1 of the short version one word was cut, and the sentence on what Figure 1 holds was shortened and moved up. No limit was lost.

## III.1. `paper/src/full.md`

*Asked for by:* CHECK-3 3.

Old:

~~~text
By these labels the rates could be up to {{times.path}} times (paths) and {{times.command}} times (commands) as high.
~~~

New:

~~~text
By these labels, paths and commands could go stale up to {{times.path}} and {{times.command}} times as fast as counted.
~~~

## III.2. `paper/src/full.md`

*Asked for by:* CHECK-3 8.

Old:

~~~text
*Check a path at every use, if the check only looks for the file.*
~~~

New:

~~~text
*Check a path each time a person or an agent is about to rely on it, if the check only looks for the file.*
~~~

## III.3. `paper/src/full.md`

*Asked for by:* CHECK-3 8.

Old:

~~~text
in local copies, so a rule for when to check saves little.
~~~

New:

~~~text
in local copies, so checking less often saves little.
~~~

## III.4. `paper/src/full.md`

*Asked for by:* CHECK-3 7, 8.

Old:

~~~text
Price: {{trigger.path.checks.use}} checks per <<100>> uses of a path, {{trigger.path.checks.repo}} in the average project, and the noticing. To list the names that changed between two commits (`git diff --name-status`) took
~~~

New:

~~~text
For paths, to compare, it costs {{trigger.path.checks.use}} checks per <<100>> uses, {{trigger.path.checks.repo}} in the average project; for commands {{trigger.command.checks.use}}, for versions {{trigger.version.checks.use}}. The noticing comes on top. `git diff-tree -r --name-status --no-renames OLD NEW` lists what changed between two commits: added files as A, deleted ones as D, a renamed one as both. This took
~~~

## III.5. `paper/src/full.md`

*Asked for by:* CHECK-3 6.

Old:

~~~text
[Among those edits alone the share corrected went from
~~~

New:

~~~text
[Among those edits that had a true path beside the broken one, the share corrected went from
~~~

## III.6. `paper/src/full.md`

*Asked for by:* CHECK-3 10.

Old:

~~~text
or in the first sample once <<30 days>> are allowed. We tested it
~~~

New:

~~~text
or in the first sample once <<30 days>> are allowed; in the first sample alone also not for merge commits (@tab:styles). We tested it
~~~

## III.7. `paper/src/short.md`

Old:

~~~text
Notes files for coding agents (`AGENTS.md`) name paths, commands and versions that can go stale. A program followed {{n.statements}} of them, true when written, in {{n.holding}} public projects. An estimated {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are false and still there a year later, all dates mixed. [The share of broken paths that the breaking commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but inside projects this is not shown for single direct commits ({{style.direct.inside}} points per quarter, {{style.direct.inside:ci}}) or for paths written before October <<2025>>]{.claim holds="slope.path.same.lo > 0 and slope.path.same.inside.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0 and old.path.inside.lo < 0 and old.path.inside.hi > 0"}. [Checking a path after its file or the notes changed finds what a check every <<7 days>> misses, for at most {{h4.margin}} more checks per <<100>> later commits: shown in one of two samples, and in both if projects count equally]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. [The labels were made by language models, and no person checked any of them. By these labels the rates could be up to {{times.path}} (paths) and {{times.command}} times (commands) as high.]{.limit}
~~~

New:

~~~text
Notes files for coding agents (`AGENTS.md`) name paths, commands and versions that can go stale. A program followed {{n.statements}} of them, true when written, in {{n.holding}} public projects. An estimated {{year.path.in100}} in <<100>> paths and {{year.version.in100}} in <<100>> versions are false and still there a year later, all dates mixed. [The share of broken paths that the breaking commit corrects rose from {{rise.y2025Q4}} to {{rise.y2026Q4}} in five quarters, but inside projects this is not shown for single direct commits ({{style.direct.inside}} points per quarter, {{style.direct.inside:ci}}) or for paths written before October <<2025>>]{.claim holds="slope.path.same.lo > 0 and slope.path.same.inside.lo > 0 and style.direct.inside.lo < 0 and style.direct.inside.hi > 0 and old.path.inside.lo < 0 and old.path.inside.hi > 0"}. If later corrections count too, the rise is smaller. [Checking a path after its file or the notes changed finds what a check every <<7 days>> misses, for at most {{h4.margin}} more checks per <<100>> later commits: shown in one of two samples, and in both if projects count equally]{.claim holds="h4.cohort.hi < h4.margin.v and h4.repo.cohort.hi < h4.margin.v and h4.repo.fresh.hi < h4.margin.v and h4.fresh.hi > h4.margin.v and ttl7.path.missed.use.lo > 0"}. [The labels were made by language models, and no person checked any of them. By these labels, paths and commands could go stale up to {{times.path}} and {{times.command}} times as fast as counted.]{.limit}
~~~

## III.8. `paper/src/short.md`

Old:

~~~text
*Notes files* such as `AGENTS.md` and `CLAUDE.md` tell a coding agent about a project. When a task needed something in them that was out of date, agents often followed it [@mehtiyev2026stale]. We asked how often, who corrects them, and when a check pays.
~~~

New:

~~~text
*Notes files* such as `AGENTS.md` and `CLAUDE.md` tell a coding agent about a project. When a task needed something in them that was out of date, agents often followed it [@mehtiyev2026stale]. We asked how often that happens, whether it is corrected, and when a check pays.
~~~

## III.9. `paper/src/short.md`

Old:

~~~text
**The words.** A *statement* is a file path, a command or a version in a notes file. It is *true* or *false*: a program can look that up in the project. A later commit can *break* a true statement. If the statement still stands there after that commit, it is *stale*. A *use* is any later commit while the statement is there. It does not mean that an agent read it: nobody records that. *By use* counts each use the same, so busy projects weigh most. *By project* counts each project the same.
~~~

New:

~~~text
**The words.** A *statement* is a file path, a command or a version in a notes file. A program looks up in the project whether it is *true* or *false*; what it cannot check is left out. A later commit can *break* a true statement. If the statement still stands after that commit, it is *stale*. A *use* is any later commit while the statement is there. It does not mean that an agent read it: nobody records that. *By use* counts each use the same, so busy projects weigh most. *By project* counts each project the same.
~~~

## III.10. `paper/src/short.md`

Old:

~~~text
@fig:hundred is an estimate, not one real year. Few statements were followed for a full year: {{year.path.followed:k}} paths, {{year.command.followed:k}} commands and {{year.version.followed:k}} versions. [Of the versions written in the last quarter of <<2025>>, {{start.version.y2025Q4.d365}} were stale a year later]{.claim holds="start.version.y2025Q4.d365.v > year.version.still.v"}. The picture holds only statements that were true when written, so it is not the chance that a statement in your notes is false. For {{ended.path}} of all paths the commit that broke them also ended the whole notes file; they count as taken out.
~~~

New:

~~~text
@fig:hundred is an estimate, not one real year. It holds only statements true when written, so it is not the chance that a statement in your notes is false. Few statements were followed for a full year: {{year.path.followed:k}} paths, {{year.command.followed:k}} commands and {{year.version.followed:k}} versions. [Of the versions written in the last quarter of <<2025>>, {{start.version.y2025Q4.d365}} were stale a year later]{.claim holds="start.version.y2025Q4.d365.v > year.version.still.v"}. For {{ended.path}} of all paths the commit that broke them also ended the whole notes file; they count as taken out.
~~~

## III.11. `paper/src/short.md`

Old:

~~~text
**How sure is this?** Two language models read a random sample of the changes that the program found. They confirmed {{lab.new.path.event:kn}} for paths (<<95%>> interval {{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). The program also misses some. So the rates could be up to {{times.path}} times as high for paths, {{times.command}} times for commands and {{times.version}} times for versions. For paths this upper end rests on {{missed.path:k}} of {{missed.path:n}} labels.
~~~

New:

~~~text
**How sure is this?** Two language models read a random sample of the changes that the program found. They confirmed {{lab.new.path.event:kn}} for paths (<<95%>> interval {{lab.new.path.event:ci}}), {{lab.new.command.event:kn}} for commands ({{lab.new.command.event:ci}}) and {{lab.new.version.event:kn}} for versions ({{lab.new.version.event:ci}}). The program also misses some. So paths could go stale up to {{times.path}} times as fast as counted, commands {{times.command}} times and versions {{times.version}} times. For paths this upper end rests on {{missed.path:k}} of {{missed.path:n}} labels.
~~~

## III.12. `paper/src/short.md`

Old:

~~~text
We replayed the checks of point <<two>> on real histories. None of this was tried out with agents.
~~~

New:

~~~text
We replayed the checks of advice <<two>> on real histories. Advice <<three>> to <<five>> were not tested, and none of this was tried out with agents.
~~~

## III.13. `paper/src/short.md`

Old:

~~~text
1. *Check a path each time you use it, if the check only looks for the file.* Such a check took {{cost.path}} ms in local copies, so waiting saves little. We infer this from the price, for paths only. The author maintains Holdfast, a tool that does this, and so has an interest in it. No alarm does not mean true: our program is silent if a moved file keeps its name, if a command exists and fails, or if it cannot read the statement.
2. *If a check is expensive, run it after a change.* A change means that the notes were edited, or that a file which the path names, or one in a folder that it names, was added, deleted or renamed. Price: {{trigger.path.checks.use}} checks per <<100>> uses, {{trigger.path.checks.repo}} in the average project, and {{notice.one}} ms to compare two commits in a local copy (`git diff --name-status`). If you cannot watch changes, a check every <<50 commits>> costs {{c50.path.checks.use}} and misses {{c50.path.missed.use}} of the uses of stale paths, but {{c50.path.missed.repo}} in the average project.
3. *Correct the notes in the commit that breaks them.* If that commit did not, {{unrepaired.path}} of the paths were still stale at the end of our data, or {{unrepaired.path.strict}} if the removal of a whole notes file is no correction. Price: one line of text.
4. *Check a statement when you write it, and read before you delete.* Of {{lab.new.false:n}} statements that our program called false from the start, only {{lab.new.false:k}} were false. Price: one check, and one reading for each alarm.
5. *Name the file that states a version, not the version.* Versions went stale fastest. Price: one more file to open.
~~~

New:

~~~text
1. *Check a path each time a person or an agent is about to rely on it, if the check only looks for the file.* Such a check took {{cost.path}} ms in local copies, so checking less often saves little. We infer this from the price, for paths only. The author maintains Holdfast, a tool that does this, and so has an interest in it. No alarm does not mean true: our program is silent if a moved file keeps its name, if a command exists and fails, or if it cannot read the statement.
2. *If a check is expensive, run it after a change.* A change means that the notes were edited, or that a file which the path names, or one in a folder that it names, was added, deleted or renamed. For paths, to compare, it costs {{trigger.path.checks.use}} checks per <<100>> uses, {{trigger.path.checks.repo}} in the average project; for commands {{trigger.command.checks.use}}, for versions {{trigger.version.checks.use}}. To list what changed between two commits took {{notice.one}} ms in the middle case, in local copies: `git diff-tree -r --name-status --no-renames OLD NEW` marks added files A, deleted ones D and a renamed one as both. If you cannot watch changes, a check every <<50 commits>> costs {{c50.path.checks.use}} and misses {{c50.path.missed.use}} of the uses of stale paths, but {{c50.path.missed.repo}} in the average project.
3. *Correct a statement in the commit that breaks it.* If that commit did not, {{unrepaired.path}} of the paths were still stale at the end of our data, or {{unrepaired.path.strict}} if the removal of a whole notes file is no correction. Price: one line of text.
4. *Check a statement when you write it, and read before you delete.* Our program called {{wrote.false:k}} of {{wrote.false:n}} paths false in the commit that wrote them; by the few labels {{wrote.lo}} to {{wrote.hi}} of these really were. Of {{lab.new.false:n}} statements that it called false from the start, the labels found only {{lab.new.false:k}} false. Price: one check, and one reading for each alarm.
5. *Name the file that states a version, not the version.* Versions went stale fastest. Price: one more file to open. We did not test this.
~~~

## III.14. `paper/src/short.md`

Old:

~~~text
Ghimire and Damian followed paths before us [@ghimire2026map]. They saw that paths go stale early, and that most corrections come in the breaking commit, by our arithmetic for about [37 in 100]{.typed reason="61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source"} broken paths. Treude and Baltes found stale references in [23.0%]{.typed reason="number from the cited source"} of projects, which they call a feasibility signal [@treude2026contextrot]. Rules for trusting a stored note have been compared on made-up changes [@singh2026churnbench; @ren2026certificate]. New here are the change over time, commands and versions, and a comparison of such rules on real histories. We tried none of the existing tools that check paths [@ctxlint; @agentslint].
~~~

New:

~~~text
Ghimire and Damian followed paths before us [@ghimire2026map]. They saw that paths go stale early, and that most corrections come in the breaking commit, by our arithmetic for about [37 in 100]{.typed reason="61% of the 61% that were fixed, 431 of 1,151, our arithmetic from the cited source"} broken paths. They also found a checker mostly right about paths that became false, and mostly wrong about paths that never were true. Treude and Baltes found stale references in [23.0%]{.typed reason="number from the cited source"} of projects, which they call a feasibility signal [@treude2026contextrot]. Rules for trusting a stored note have been compared on made-up changes [@singh2026churnbench; @ren2026certificate]. New here are the change over time, commands and versions, and a comparison of such rules on real histories. We tried none of the existing tools that check paths [@ctxlint; @agentslint].
~~~

## III.15. `paper/src/short.md`

Old:

~~~text
**A repaired program.** A review after the results found three faults in the program. The program of the plan stays the main one, and a repaired one stands beside it. All {{rep.same}} answers in @tab:predictions stay the same, and the share of broken paths corrected in the breaking commit goes from {{rep.rise.path.y2025Q4.fixed}} to {{rep.rise.path.y2026Q4.fixed}}%. Of <<1,000>> uses of a path at most {{rep.exposed.path.fixed}} are stale with the repaired version, against {{rep.exposed.path}}.
~~~

New:

~~~text
**A repaired program.** A review after the results found three faults in the program. The program of the plan stays the main one, and a repaired one stands beside it. All {{rep.same}} answers in @tab:predictions stay the same. With it, the share of broken paths corrected in the breaking commit rises from {{rep.rise.path.y2025Q4.fixed}} to {{rep.rise.path.y2026Q4.fixed}}% over the five quarters, instead of {{rep.rise.path.y2025Q4}} to {{rep.rise.path.y2026Q4}}%. Of <<1,000>> uses of a path at most {{rep.exposed.path.fixed}} are stale with the repaired version, against {{rep.exposed.path}}.
~~~

## III.16. `paper/src/short.md`

Old:

~~~text
**Are these corrections?** Mostly yes. Two language models called {{fix.all:kn}} of them real corrections ({{fix.all:ci}}). One of the two had finished the program, although our own rule had excluded it. The other alone said {{fix.first:kn}}. Both saw the commit message. No person checked, and thirty per quarter are too few to show a trend; with each unsure answer counted against us it was {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}} of them.
~~~

New:

~~~text
**Are these corrections?** Mostly yes. Two language models called {{fix.all:kn}} of them real corrections ({{fix.all:ci}}). One of the two had finished the program, although our own rule had excluded it. The other alone said {{fix.first:kn}}. Both saw the commit message. No person checked. In each quarter {{fix.q.lo:k}} or {{fix.q.hi:k}} of {{fix.q.lo:n}} were called real, and {{fix.unsure.lo:k}} to {{fix.unsure.hi:k}} if each unsure answer counts against us. Thirty per quarter are too few to show a trend.
~~~

## III.17. `paper/src/short.md`

Old:

~~~text
**Where does the rise come from?** In part, more breaking commits touch the notes at all. For {{plac.edited.y2025Q4}} of the broken paths they did so in the first quarter, for {{plac.edited.y2026Q4}} in the last. [Among those edits alone the share corrected rose from {{plac.among.y2025Q4}} to {{plac.among.y2026Q4}}, inside projects by {{plac.among.corrected.inside:full}} points per quarter]{.claim holds="plac.among.corrected.inside.lo > 0 and plac.corrected.inside.v > plac.among.corrected.inside.v"}, against {{plac.corrected.inside}} for all. An edit may itself be the correction, so this says where the rise lies and not why it came.
~~~

New:

~~~text
**Where does the rise come from?** In part, more breaking commits touch the notes at all. For {{plac.edited.y2025Q4}} of the broken paths they did so in the first quarter, for {{plac.edited.y2026Q4}} in the last. [Among those edits that had a true path beside the broken one, the share corrected rose from {{plac.among.y2025Q4}} to {{plac.among.y2026Q4}}, inside projects by {{plac.among.corrected.inside:full}} points per quarter]{.claim holds="plac.among.corrected.inside.lo > 0 and plac.corrected.inside.v > plac.among.corrected.inside.v"}, against {{plac.corrected.inside}} for all broken paths with a true path beside them. An edit may itself be the correction, so this says where the rise lies and not why it came.
~~~

## III.18. `paper/src/short.md`

Old:

~~~text
**Where is it not shown?** In three places, all inside projects. [One is single direct commits, without a merge or a pull-request number: {{style.direct.inside:full}} points per quarter]{.claim holds="style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. They broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end, so a part of the rise may be the way in which commits are merged. [Another is paths written before October <<2025>>: {{old.path.inside:full}}]{.claim holds="old.path.inside.lo < 0 and old.path.inside.hi > 0"}. [The third is the first sample, once corrections up to <<30 days>> later count too]{.claim holds="slope.path.d7.inside.cohort.lo > 0 and slope.path.d30.inside.cohort.lo < 0 and slope.path.d60.inside.cohort.lo < 0"}. So paths are corrected *sooner*. We do not say that more are corrected in the end, and we cannot say why.
~~~

New:

~~~text
**Where is it not shown?** Three places matter most, all inside projects. [One is single direct commits, without a merge or a pull-request number: {{style.direct.inside:full}} points per quarter]{.claim holds="style.direct.inside.lo < 0 and style.direct.inside.hi > 0"}. They broke {{style.mix.direct.y2025Q4}} of the paths at the start and {{style.mix.direct.y2026Q4}} at the end, so a part of the rise may be the way in which commits are merged. [Another is paths written before October <<2025>>: {{old.path.inside:full}}]{.claim holds="old.path.inside.lo < 0 and old.path.inside.hi > 0"}. So a part of it may come from statements and projects that enter later. [The third is the first sample, once corrections up to <<30 days>> later count too]{.claim holds="slope.path.d7.inside.cohort.lo > 0 and slope.path.d30.inside.cohort.lo < 0 and slope.path.d60.inside.cohort.lo < 0"}. So paths are corrected *sooner*. We do not say that more are corrected in the end, and we cannot say why.
~~~

## III.19. `paper/src/short.md`

Old:

~~~text
**The price.** The plan compared it with a check every <<7 days>>: the first use after that time checks again. That rule costs {{ttl7.path.checks.use}} checks per <<100>> uses and misses {{ttl7.path.missed.use}} of the uses of stale paths, or {{ttl7.path.checks.repo}} and {{ttl7.path.missed.repo}} by project. [By use the difference is {{h4.cohort:full}} checks in the first sample, below the limit of {{h4.margin}}, and {{h4.fresh:full}} in the second, where it may be higher than that]{.claim holds="h4.cohort.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}. So it may if only the commits of coding agents count as uses. [By project the check after a change is the cheaper one in both samples]{.claim holds="h4.repo.cohort.hi < 0 and h4.repo.fresh.hi < 0"}. For commands and versions the check after a change costs more: {{trigger.command.checks.use}} and {{trigger.version.checks.use}} checks per <<100>> uses.
~~~

New:

~~~text
**The price.** The plan compared it with a check every <<7 days>>: the first use after that time checks again. That rule costs {{ttl7.path.checks.use}} checks per <<100>> uses and misses {{ttl7.path.missed.use}} of the uses of stale paths, or {{ttl7.path.checks.repo}} and {{ttl7.path.missed.repo}} by project. [By use the difference is {{h4.cohort:full}} checks in the first sample, below the limit of {{h4.margin}}, and {{h4.fresh:full}} in the second, where it may be higher than that]{.claim holds="h4.cohort.hi < h4.margin.v and h4.fresh.hi > h4.margin.v"}. So it may if only the commits of coding agents count as uses. [By project the check after a change is the cheaper one in both samples]{.claim holds="h4.repo.cohort.hi < 0 and h4.repo.fresh.hi < 0"}.
~~~

## III.20. `paper/src/short.md`

Old:

~~~text
**Doubt without a check** is a poor guide, if a false doubt is as bad as a missed error. To doubt each path older than <<30 days>> rejects {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones. To doubt a path after a change rejects {{flag.path.alarm.use}} and misses more than a check would. If an edit inside a named file counts as a change too, it rejects {{touch.path.alarm.use}}.
~~~

New:

~~~text
**Doubt without a check** is a poor guide, if a false doubt is as bad as a missed error. To doubt each path older than <<30 days>> rejects {{age30.path.alarm.use}} of the uses of true paths and still misses {{age30.path.missed.use}} of the stale ones. To doubt a path once what it names was added, deleted or renamed, after the last edit of the statement, rejects {{flag.path.alarm.use}} and misses more than a check would. If an edit inside a named file counts as a change too, it rejects {{touch.path.alarm.use}}.
~~~

## III.21. `paper/src/short.md`

Old:

~~~text
These came after the results were known: @fig:hundred, @tab:grace, the repaired program, the labels on corrections, the ratios, and the analyses of true paths, edited notes, kinds of commits and old paths. For all but the figure, the table, the ratios and the old paths we had stamped the definitions beforehand. One control missed its aim: of {{n1:n}} statements that should never go stale, {{n1:k}} did. The full version lists all changes.
~~~

New:

~~~text
These came after the results were known: @fig:hundred, the shares by the quarter of writing, @tab:grace, the paths false when written, the time to list changes, the repaired program, the labels on corrections, the ratios, and the analyses of true paths, edited notes, kinds of commits and old paths. For all but the figure, the table, the ratios and the old paths we had stamped the definitions beforehand. Not every stamped rule was kept, above all who labels (@sec:same). One control missed its aim: of {{n1:n}} statements that should never go stale, {{n1:k}} did. The full version lists all changes.
~~~

## III.22. `paper/src/figures/hundred.toml`

Old:

~~~text
note = "Estimates: each statement counts for as long as it was followed, and all dates are mixed. Added after the results were known; not in the plan, no verdict. Statements that never were true are not in it. Squares are rounded. Still stale: a later commit made the statement false, and it still stands in the notes. Stale for a while: it was stale, and within the year it was corrected, what it names came back, or the notes file ended. Still stale, 95% intervals: versions {{year.version.still.exact:ci}}, paths {{year.path.still.exact:ci}}, commands {{year.command.still.exact:ci}}. A program found the changes; of a random sample two language models confirmed {{read.version:k}} of {{read.version:n}} for versions, {{read.path:k}} of {{read.path:n}} for paths and {{read.command:k}} of {{read.command:n}} for commands."
~~~

New:

~~~text
note = "Estimates: each statement counts for as long as it was followed, and all dates are mixed. Added after the results were known; not in the plan, no verdict. Statements that never were true are not in it. Squares are rounded. Still stale: a later commit made the statement false, and it still stands in the notes. Stale for a while: within the year it was corrected, what it names came back, or the notes file ended. In brackets: 95% interval. A program found the changes; of a random sample two language models confirmed {{read.version:k}} of {{read.version:n}} for versions, {{read.path:k}} of {{read.path:n}} for paths and {{read.command:k}} of {{read.command:n}} for commands."
~~~

## III.23. `paper/src/figures/rise.toml`

Old:

~~~text
note = "95% intervals. The lower rows, an analysis added after a review, take each broken path that had true paths beside it in the same notes, and show how many of those left in the same commit. As a ratio the two are closer: these went up {{scale.gone.ratio}} times, the corrections {{scale.corr.ratio}} times. The last quarter ends on 23 December. Not drawn: the time before, {{rise.before}} of {{rise.before:n}}. Left out: paths whose whole notes file ended in that commit. With these counted as not corrected the last share is {{ends.low.y2026Q4}}, with these counted as corrected {{ends.high.y2026Q4}}."
~~~

New:

~~~text
note = "95% intervals. The lower rows, an analysis added after a review, take each broken path that had true paths beside it in the same notes, and show how many of those left in the same commit. As a ratio the two are closer: these went up {{scale.gone.ratio}} times, the corrections {{scale.corr.ratio}} times. The last quarter ends on 23 December. Not drawn: the {{rise.before:n}} broken paths before October 2025, of which {{rise.before}} were corrected. Left out: paths whose whole notes file ended in that commit. With these counted as not corrected the last share is {{ends.low.y2026Q4}}, with these counted as corrected {{ends.high.y2026Q4}}."
~~~

## III.24. `paper/src/figures/rules.toml`

Old:

~~~text
kind = "frontier"
~~~

New:

~~~text
kind = "trade"
~~~

## III.25. `paper/src/figures/rules.toml`

Old:

~~~text
title = "A check every 7 days misses some stale paths; a check after a change costs more by use and less by project"
holds = "ttl7.path.missed.use.lo > 0 and ttl7.path.missed.repo.lo > 0 and h4.use.lo > 0 and h4.repo.hi < 0"
~~~

New:

~~~text
title = "A check every 7 days misses some stale paths; one after a change is cheaper by project, not by use"
holds = "ttl7.path.missed.use.lo > 0 and ttl7.path.missed.repo.lo > 0 and h4.cohort.hi > 0 and h4.fresh.lo > 0 and h4.repo.cohort.hi < 0 and h4.repo.fresh.hi < 0"
~~~

## III.26. `paper/src/figures/rules.toml`

Old:

~~~text
note = "Both samples together. A use is a later commit while the path is in the notes. By use each use counts the same, by project each project. “After a change”: the notes were edited, or a file that the path names, or one in a folder that it names, was added, deleted or renamed. “After 7 days”: at the first use when the last check is older than that. Lower left is better. The grey steps join the rules that no other rule beats on both counts; a hollow dot is a rule that another one beats. Vertical bars: 95% intervals over projects. “Never” and “after a change” have none, because they miss everything and nothing by construction. What the program itself misses is not in the picture."
~~~

New:

~~~text
note = "Both samples together. By use the two differ: the price of a check after a change, less that of one every 7 days, is {{h4.cohort}} checks in the first and {{h4.fresh}} in the second. A use is a later commit while the path is in the notes. By use each use counts the same, by project each project. “After a change”: the notes were edited, or a file that the path names, or one in a folder that it names, was added, deleted or renamed. “After 7 days”: at the first use when the last check is older than that. Shorter bars are better, on both sides. Hollow bars: a rule that another one beats on both counts. Thin lines: 95% intervals over projects. “Never” and “after a change” have none, because they miss everything and nothing by construction. What the program itself misses is not in the picture."
~~~

## III.27. `paper/src/figures/choices.toml`

Old:

~~~text
note = "Going stale: how many times as fast versions go stale as paths. Correction: how fast the share of broken paths corrected in the same commit rises. Price: what a check after a change costs more than a check every 7 days, for paths, by use unless the row says otherwise. Bars: 95% intervals. Shaded: the interval of the main analysis. Hollow: the interval includes the dashed line or lies on its other side. No mark: not computed. The counts are paths followed, and broken paths in the rows “Inside projects:”, which came after the results. Not drawn: {{choice.same}} choices that give the main analysis again to the last printed digit. The two samples differ in size, so the main analysis is no common size."
~~~

New:

~~~text
note = "Going stale: how many times as fast versions go stale as paths. Correction: how fast the share of broken paths corrected in the same commit rises. Price: what a check after a change costs more than a check every 7 days, for paths, by use unless the row says otherwise. Bars: 95% intervals. A bar that ends in an arrow runs on beyond the axis. The counts are paths followed; in the last group, which came after the results, they are the broken paths on which that slope rests. Not drawn: {{choice.same}} choices that give the main analysis again to the last printed digit. The two samples differ in size, so the main analysis is no common size."
~~~

## III.28. `paper/src/tables.py`

Old:

~~~text
"H2d": ("Paths in README and CONTRIBUTING go stale at another rate than in notes files", "Equal rates and quite different ones both fit the data"),
~~~

New:

~~~text
"H2d": ("Paths in README and CONTRIBUTING go stale at another rate than in notes files", "Equal and quite different rates both fit the data; faster in README and CONTRIBUTING if no project counts with more than <<50>>"),
~~~
