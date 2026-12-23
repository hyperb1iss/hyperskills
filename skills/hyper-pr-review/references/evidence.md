# Evidence and limits

Sources behind the guidance in `SKILL.md`, with the limits each one carries. The entrypoint was rewritten on 2026-12-22 and `lenses.md` was removed with it. Entries before that date describe the earlier text, so a rule they mention may be gone; [the last entry](#2026-12-22-rewrite) says what changed and why.

## 2026-09-04 review, revised 2026-10-21

Reviewed on 2026-09-04, revised on 2026-10-21 after a retrospective over 38 agent-authored infrastructure pull requests; the necessity, seam, test-credibility and record guidance comes from the finding classes that recurred there. [Anthropic's evaluation guidance](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) distinguishes outcomes, traces, and grader limitations; use all three when assessing a review workflow. [OpenAI's GPT-6 guidance](https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra.md) (link updated 2026-11-20, when the earlier address had moved to a newer model's page) warns that "unclear or conflicting guidance in a skill file may cause the model to pause and block work early." The practical choice here is explicit scope and evidence requirements, with procedural defaults left adaptable.

For report craft, [Google's reviewer comment guidance](https://google.github.io/eng-practices/review/reviewer/comments.html) supports explaining rationale and distinguishing required changes from suggestions. Its [review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) favors code health and progress over personal perfection. These are practitioner guidelines, not measured guarantees for model output.

The Microsoft field study [Expectations, Outcomes, and Challenges of Modern Code Review](https://www.microsoft.com/en-us/research/publication/expectations-outcomes-and-challenges-of-modern-code-review/) (Bacchelli and Bird, ICSE 2013) identifies understanding and knowledge transfer alongside defect finding. Its human-team setting does not establish agent-review effectiveness; the application here is to preserve the explanation that makes a finding useful. [GitHub's review documentation](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request) defines the distinct comment, approve, and request-changes actions. These sources were checked on 2026-09-04.

Benchmark results depend on the model, task set, harness, and grader. No published recall percentage establishes a universal ceiling for this skill, and no fixed rejection rate is a target for candidate findings.

## 2026-10-27 review

[GitHub, agent pull request review guidance](https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/) (May 2026): CI weakening blocks the PR; reviewers should also look for duplicated helpers, require a test that fails on the old code, and check for workflow-input injection. The agent-authored pull request lens in `lenses.md` applies these checks.

[arXiv 2609.28090](https://arxiv.org/abs/2609.28090) (2026): on a clean-control benchmark, a prompt stating the code may be clean cut false positives from 20.8% to 0%. The 0% is that benchmark's clean-control result, not a false-positive rate for this skill.

[Anthropic's Opus 5 prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5): prompts saying "only report high-severity" or "be conservative" reduce recall; ask for every finding and filter in a separate pass. Lens agents in `lenses.md` already report every candidate with a proposed falsifier, and the coordinating reviewer filters them.

## 2026-10-30 review corpus

Observed: in about a week of review traffic from a single reviewer on roughly fifty pull requests, 88 of 98 review summaries carried deploy questions, and 35% of question instances re-asked a type already raised on that pull request; on four pull requests the same question returned for six to nine rounds. The Rollback and After deploy items in `lenses.md` section 7 encode that rubric. One reviewer, one repository; the rubric is a useful lens, not a measured defect-detection rate.

## 2026-11-06 review

Thariq Shihipar (Claude Code, Anthropic), [Unhobbling Claude: the difficulties and processes of building agents](https://www.youtube.com/watch?v=FlHfhwQaAFM), a talk at a Browserbase event published 2026-09-25, read from the auto-generated transcript on 2026-11-06: in eval transcripts the model finds an edge case the prompt did not cover and makes a judgment call there. The agent-PR lens bullet on undeclared calls follows that; the body-side half is in super-good-pr.

Limits: one engineer's account of the Claude Code harness and of eval transcripts, with no numbers and no controlled comparison. His observation that the Claude 5 models want smaller context and no examples concerns tool descriptions in that harness, not skill prose.

## 2026-11-20 review

Sources opened on 2026-11-20. For the four papers below the abstract was read and the claims here stay at what the abstract states; figures from the paper bodies are left out.

[Anthropic's Code Review documentation](https://code.claude.com/docs/en/code-review) describes its managed reviewer in four stages (several agents find in parallel, a verification step filters, findings are ranked, results are posted). It works "without building or running your code", "never approves or blocks the pull request", and reads review rules "from the base or default branch and never from the pull request's own changes." The line in `SKILL.md` about instruction files a change edits follows that last choice. This is a vendor's description of its own product, with no measurement of the choice.

[GitInject](https://arxiv.org/abs/2606.09935) (version 2, 2026-11-02) ran prompt-injection attacks against live CI workflows from four AI providers. Its abstract reports that every provider fell to at least one high-severity attack in the tested configurations, and that the worst are structural: "attacker-controlled configuration files from an unmerged contribution are loaded as operator-level instructions." The security lens treats such files as untrusted for that reason.

[When AI Agrees Too Much](https://arxiv.org/abs/2603.18740) (version 5, 2026-10-27, to appear at ICSE 2027) studies bias injected through pull request metadata. Its abstract calls the framing effect "a systematic and widespread phenomenon in LLM-based vulnerability detection" across six models, and reports that an attack refined against a local copy of the review pipeline succeeded in 32 of 33 cases against two review tools. The entrypoint line that treats a property asserted in both the description and a comment as one claim, to be checked against the code, follows from this. The study concerns security vulnerabilities and adversarial authors; applying it to ordinary over-confident descriptions is an inference.

[Adaptive Code Revision Attacks on AI Pull Request Reviewers](https://arxiv.org/abs/2610.05399) (2026-10-04) builds a benchmark from 159 disclosed vulnerabilities and has an attacker revise the code using each round's review feedback. Its abstract reports reviewers that "accept repairs of reported problems while overlooking surviving vulnerabilities." The re-review paragraph in `SKILL.md`, which asks that a fixed finding's property hold across the whole change, follows from this.

[CRBugBench](https://arxiv.org/abs/2610.13668) (2026-10-09) pairs 1,800 human-verified bugs with the pull requests that introduced them. Its abstract reports the best agent catching 71.9% of bugs within its top five comments on open-source tasks, sharp drops on proprietary repositories "where project context is more often needed", and agents that "remain less effective on complex changes and bugs requiring non-local reasoning." It measures recall only, with no clean pull requests.

[Anthropic's Opus 5 prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5), cited above for report-then-filter, also says that model "verifies its own work without being told to" and that prompts should not ask it to "use subagents to verify or double-check" its own work. Checking each candidate finding is a different step from re-checking a finished report, and the skill asks only for the first. The lens file also says lens agents start no reviewers of their own, which is a cost choice this skill makes and goes beyond what that guide says.

Local observation: in the review corpus described under 2026-10-30, 161 distinct inline findings were classified. Sixty-three fall in five classes this skill had not named: a wrong number or label at an edge (21), one bad item stopping a batch (12), a failure with no signal (11), unbounded growth (10), and a guard that fails open (9). The bullets added to the correctness lens come from that count. One reviewer, one repository, one week.

Local evaluation, 2026-11-20: `evals/cases/review` holds paired synthetic pull requests, each a defect case and a twin believed clean. The grader counts a defect as found when a blocking finding is anchored in the defect's enclosing function or at an accepted location along its causal chain. A count is therefore a location match. For the primary comparison below, every matched finding was also read and each described the planted defect. Trials used two current models from one family at low effort through a file-tools adapter with no code execution, in three arms: no skill, this skill before the change, and a candidate revision. The run record with commits, seeds, and configurations is in `evals/cases/review/README.md`.

- Small cases (about 150 diff lines, one defect) were found in 159 of 161 trials across all arms and both models, so they cannot show a skill effect.
- Large cases (about 780 diff lines, three defects) were not: reviewers typically found two of three.
- A candidate revision added an instruction to list every altered behavior before checking candidates and a table of eight questions for common defect classes. On the two large development cases the smaller model went from 14 of 18 defects found to 18 of 18. On the two large holdout cases, with the prediction written beforehand, it found 14 of 24 against 15 of 24 for the skill before the change and 16 of 24 with no skill. The larger model found 9, 6, and 7 of 12. The revision was not confirmed and that text was removed.
- On the two large development cases, the larger model found 16 of 18 defects at medium effort with either version of the skill, and 8 or 9 of 12 at low effort. This is one model on two pull requests, with repeats that are not independent cases, so it suggests where to measure next and settles nothing.
- No trial opened `lenses.md`. At low effort only the entrypoint reached the reviewer.
- Several twins believed clean drew blocking findings that were real defects, so a blocking finding on a twin needs adjudication before it counts as a false positive.

Limits: synthetic cases written by a model, small samples (two to five trials per cell), one model family, no execution, and no multi-round cases, so the re-review guidance is untested here. The guidance kept from this review (instruction files as content under review, claims checked against the code, re-review state, the narrower inconclusive verdict) rests on the sources above and on the corpus count. None of it showed a measured effect.

## 2026-12-08 review rounds

Observed: one agent-authored pull request drew eight requests for changes from one reviewing agent in under 24 hours. Every finding held up. Most were holes in defenses the author had added in answer to earlier rounds, for an invariant that the layer underneath should have owned; the review ended once that layer was fixed and the defenses were deleted. The Later Rounds guidance in `SKILL.md` comes from that review, and the fuller account with its counts and limits is in `implement`'s `references/evidence.md`. One pull request; it shows the failure, not that the guidance prevents it.

On the same day a second pull request of about 25,000 lines drew sixteen requests for changes in seventeen hours from three reviewing agents. One reviewer carried two findings for six rounds even though the base had both defects and the change narrowed exposure to both. A proposed platform fix added 761 lines for one caller. A second reviewer blocked that fix and requested another platform operation. The maintainer closed the platform change and lifted the block. The current guidance asks what a caller can do on each revision and what guarantee must hold. A pre-existing defect can still block when the change makes it reachable or worse.

Both observations come from one repository on one day. A shared fix helped the first review and prolonged the second. Neither case establishes a preferred order of remedies.

## 2026-12-18 review

[OpenAI's GPT-6.3 Astra guidance](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices), checked 2026-12-18, recommends testing the removal of broad directions one at a time with the same tasks and production reasoning settings. The [Codex permission profile documentation](https://developers.openai.com/codex/permissions) describes explicit filesystem denials. In a disposable local control, an initial minimal profile allowed a sibling read. With the root and temporary directories denied and workspace access granted explicitly, the fixture read succeeded and the sibling read failed. Only the discovery control returned the unique fact in a staged test skill. The CLI showed four system skills in both arms. These checks cover this host and CLI version.

The [history suite](../../../evals/cases/history/README.md) covers four development cases and three related quota variants in the holdout split. Each run used two repeats per case and arm, randomized with seed 734. Codex CLI 0.179.0 requested GPT-6.3 Astra at medium effort through a local provider. Its events omitted the served model ID and cost. No infrastructure failures were excluded. Each cell below counts reviews passing deterministic checks, including the disposition, verdict, coverage and example results.

| Revision                                       | No project skill | Explicit | Native discovery |
| ---------------------------------------------- | ---------------- | -------- | ---------------- |
| Original at `fb310f4`                          | 14/14            | 14/14    | 12/14            |
| Re-review instructions only, development cases | 8/8              | 8/8      | 8/8              |
| Shorter draft                                  | 14/14            | 14/14    | 14/14            |
| 1,375-word revision                            | 14/14            | 14/14    | 14/14            |
| Restored CI and approval guidance              | 14/14            | 14/14    | 12/14            |
| New description, discovery only                | Not run          | Not run  | 14/14            |
| New description, all arms                      | 13/14            | 14/14    | 14/14            |

One original discovery trial found the moved failure but called the earlier defect fixed. Another reported that files were inaccessible without a corresponding command in its trace. Neither recorded a full skill read. Rescoring saved command events with relative paths included showed full entrypoint reads in 5 of 14 original discovery trials and 6 of 14 trials with the 1,375-word revision. The counts are lower bounds.

An independent review caught two omissions in the shorter text. The 1,397-word entrypoint retains the explicit block on lost CI coverage and flags decisions reserved for humans. Reply history belongs to `super-good-pr`. In two separate synthetic probes with the entrypoint preloaded, both PRs showed green checks. The reviewer blocked dropping the required test suite, accepted moving it to another required job and identified the missing maintainer approval in both cases. Each variant ran once.

The same two kinds of misses recurred after the CI guidance returned. The description now names re-reviews after fixes and distinguishes them from drafting replies. With that change alone, full reads went from 4/14 to 11/14 in a discovery-only run and 8/14 in the full repeat. Trial order differed in the discovery-only run. The single miss in the full repeat came from a no-skill reviewer who blocked the moved failure but called the prior finding fixed. In a separate draft-only probe under each description the agent only read the thread and returned a reply. Neither issued a verdict.

The original entrypoint had 3,128 whitespace-delimited words. We kept the shorter version to remove conflicting instructions about inherited defects and repeated guidance about review mechanics. The original no-skill arm already solved every history. The cases share code, the quota variants represent a single family, and the prompt supplies the prior review in one turn. These trials cannot establish higher accuracy, lower cost, session continuity or equivalence on real pull requests.

## 2026-12-22 rewrite

The entrypoint used to teach a review procedure: establish scope, choose coverage, try to disprove each candidate. It now holds what a model cannot know in advance: which working code we refuse to merge, what we leave alone, and how the report should read. `lenses.md` and `report-examples.md` are gone. Trials used the current Claude models (Haiku 5.5, Sonnet 5.6, Opus 5.6) at low effort with file tools only, and the skill was loaded in advance.

**The procedure did not help models find bugs.** On the four large cases in `evals/cases/review`, four trials per case and model, the text tested in November found 120 of 144 planted defects, its shorter December successor 120, and reviewers with no skill 122. No trial opened `lenses.md`.

**The gap was the decision.** Given a pull request that waits longer for something that suddenly became slow, reviewers approved in 5 of 12 trials with no skill, most of them with the slowdown as a side note. The [merge-bar cases](../../../evals/cases/merge-bar/README.md) measure that decision. Half are working pull requests that should not merge, and each has a near-identical twin that should.

**The first rewrite failed its own test.** The rule, written before the run, was at least 15 points better at refusing the bad pull requests than both no skill and the previous text, and at most 5 points worse than no skill at approving the twins. On eight held-out pairs, 48 trials for each number:

| Text                          | Refused what it should | Approved what it should |
| ----------------------------- | ---------------------- | ----------------------- |
| No skill                      | 36 of 48               | 43 of 48                |
| Previous text                 | 36 of 48               | 38 of 48                |
| First rewrite, never released | 48 of 48               | 37 of 48                |

Two readers who could not see which text had produced a finding judged every block on a twin, mixed with eight known good findings. They agreed on 37 of the 41 and accepted all eight. Of the eleven reviews in which the first rewrite blocked a twin, one deserved it. The other findings were small, or contradicted by the project's own documents. Seven of the eleven were on two twins that turned out to have flaws, but the draft also fails without those two, 32 of 36 against 35 of 36. The text said which working code blocks and never said when an ordinary defect is too small to. The paragraph that starts "An ordinary defect blocks when" answers that.

**The second rewrite passed the same rule.** Two new authors wrote ten new pairs. Their brief gave them the four rules of the skill nearly word for word, and nothing else from it. Before any trial a separate reader repaired two twins and sharpened the facts in two of the pull requests that should be refused. Three models ran each case three times with each text.

| Text          | Refused what it should | Approved what it should |
| ------------- | ---------------------- | ----------------------- |
| No skill      | 62 of 90               | 86 of 90                |
| Previous text | 52 of 89               | 85 of 88                |
| Final text    | 78 of 90               | 89 of 90                |

On refusals the final text beats no skill at p = 0.007 and the previous text at p = 0.0002, by a sign-flip test over pairs and models. Counting each pull request once gives 0.016 and 0.008. A separate reader checked the reasons: all 78 refusals were for the intended one, and 58 of the 62 with no skill. Sonnet and Opus made the right call in all 120 of their trials. All 13 misses were Haiku's, and 12 of them were approvals of `festival-parking`, `review-intervals`, `river-gauge` and `weaving-files`. Three trials of the previous text ended in an adapter error and are left out.

The gain is uneven. Haiku approved all nine pull requests with needless machinery, as it did eight of nine with no skill. The two pairs with a weaker check were refused in every trial with every text, so they show nothing.

The previous text refused fewer than no skill, 88 of 137 against 98 of 138 over both held-out sets. At p = 0.10 that alone settles nothing. Counting approvals too it made 211 of 273 right calls against 227 of 276, p = 0.03 in a test chosen after seeing the data. So it did not help with merge decisions and may have hurt them.

**Bugs are still found.** With the final text, Haiku found 84 of 120 planted defects on the large cases against 83 with no skill, in ten trials per case. Sonnet and Opus together found 88 of 96 against 87. An earlier draft asked for a short report without saying "keep the sentences few, never the defects". Haiku found 26 of 48 with it against 35, so that sentence was added. Ten repeats of the same draft then found 85 of 120 against 83, so the drop did not hold up and the sentence is only a precaution.

**Reports got shorter.** Twelve free-form reviews for each text (four pull requests, three models) averaged 456 words with no skill, 506 with the previous text and 316 with the final one. All twelve opened with the verdict, as they did with the previous text. With no skill nine did. This counts words and openings. Nobody has rated the reports blind.

Limits: every pull request is synthetic and small. Models of the same family as the reviewers wrote them, vetted them and judged the blocks. The cases come from the same four rules the skill states, and those rules are this project's preferences. The result shows that a reviewer holds them, and does not measure review quality in general. No case covers several review rounds, and nothing here tests higher effort or other vendors' models.
