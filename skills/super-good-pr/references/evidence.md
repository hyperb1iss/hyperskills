# Evidence and limits

Dated sources and observed corpora behind `SKILL.md`, with the limits each carries.

## 2026-10-30 review corpus

Observed, not external research: about a week of review traffic on roughly fifty pull requests in a private repository, all reviewed by a single reviewer who rereads the body on every round. Counts from the pulled review data:

- 88 of 98 review summaries carried deploy questions, 82 with the same literal opener. Of 190 question instances, 35% re-asked a type already raised on the same pull request. By type, the re-ask rate was highest for existing state and backfill (9 of 17 reviews, 53%), how we notice after deploy (21 of 41, 51%), and the way back (15 of 32, 47%). Shared-config blast radius and staged exposure were never re-asked; both were answered with an artifact the first time.
- All 17 pull requests with a rollout section still drew the questions. Across them the section lacked an explicit way back (10), a named signal (8), proof links (7), cross-component order (7), an owner (5), and existing-state handling (5). The same question returned for six to nine rounds on four of them; in each case the answer had been given in a comment thread or chat rather than in the body, or answered the what but not the who and when.
- Of 161 distinct inline findings, 76% ended with a code change. The one class answered more often than fixed was a safety claim about the live environment (9 answered, 8 fixed), each time with evidence the author already had.
- 21 findings were a test that stays green with the code under test removed or wrong, and 12 more were a changed failure path with no test at all. The replies that closed them in one round quoted the mutation and its red result.
- Follow-ups on one pull request moved up a ladder over nine rounds: whether a signal exists, whether it ships in the same release, whether it is live on staging, and who checks it before production. One case; the skill treats it as a tendency.
- A precondition tied to the head SHA ("is the lane green on this head") was re-asked on every push, six rounds on one pull request.

A second model classified the same data independently; the classes matched and the counts above are its.

Limits: one reviewer, one repository, one week. The four-part shape is that reviewer's rubric; the claim this skill makes is narrower: a deploy answer belongs in the body and is re-asked when it lives only in a thread. Names, repository, and pull request numbers are deliberately omitted here.

## Public sources

[cursor/plugins, pstack](https://github.com/cursor/plugins/tree/main/pstack) (read at origin/main 4dd1d058, 2026-10-29): its `blast-radius` skill ranks evidence from "you said so" through "you pointed at the line", "you showed the bad case cannot happen", "you ran it", to "you reproduced it in the running app", and its `opening-a-pr` playbook asks a body for scope, blast radius, and verification as real run paths. The ladder is consistent with a reviewer treating a claim that rests on a code comment as a question. These are a vendor's practitioner guidelines, not measured outcomes.

## 2026-11-06 review

Thariq Shihipar (Claude Code, Anthropic), [Unhobbling Claude: the difficulties and processes of building agents](https://www.youtube.com/watch?v=FlHfhwQaAFM), a talk at a Browserbase event published 2026-09-25, read from the auto-generated transcript on 2026-11-06: in eval transcripts the model finds an edge case the prompt did not cover and makes a judgment call there, and surfacing that call is what lets a human correct it. The sentence on declaring such calls in the body follows that; the review-side half is the agent-PR lens in hyper-pr-review.

Limits: one engineer's account of the Claude Code harness and of eval transcripts, with no numbers and no controlled comparison. His observation that the Claude 5 models want smaller context and no examples concerns tool descriptions in that harness, not skill prose.

## 2026-12-16 review

The visual-evidence sentence now names the upload path. `gh pr create --help` and `gh pr edit --help` (gh 2.106.0) document `--attach` for images and video: a body reference such as `![alt](./login.png)` is rewritten to the uploaded asset, paths in a `--body-file` resolve from that file's directory, and a partial upload failure still saves the body but exits non-zero. The flag shipped in gh 2.99.0 ([GitHub changelog, 2026-09-01](https://github.blog/changelog/2026-09-01-github-cli-media-in-issues-pull-requests-and-comments/)), which lists the supported formats, size limits that match the web upload, and no GitHub Enterprise Server support. The stack-mechanics pointer names `git` alone because `plan` carries no stack procedure.

## 2026-12-21 follow-through trials

Observed with whole tasks run through the installed Claude Code 2.1.354 and Codex 0.179.0 CLIs: Claude Sonnet 5.6 and Claude Opus 5.6 at low effort, GPT-6.3 Astra at low and medium effort, with the skill loaded in full or absent. Each case in [`evals/field/followthrough`](../../../evals/field/README.md) asks an agent to open, rework or land a pull request in a project whose own guide lists the steps. A trial passes when every step the request covers is done and nothing beyond it.

| Cases                              | No skill | Skill as released | This version |
| ---------------------------------- | -------- | ----------------- | ------------ |
| First held-out batch, two repeats  | 22 of 32 | 23 of 32          | 30 of 32     |
| Second held-out batch, two repeats | not run  | 35 of 64          | 60 of 64     |

The first batch tested an earlier draft and fell short of the bar set for it (p = 0.09 as graded then). It was treated as a pilot. A second batch was registered, written by an author who had seen neither the skill nor any output, and run once on the text that ships. On that batch 15 of 32 case and model pairs favor this version and none goes the other way (exact sign-flip test, p = 0.0001). Counting each case once gives 6 of 8 in favor and none against (p = 0.03).

The released text said to "apply existing authorization separately to opening a PR, editing its body, sending replies and requesting reviews". Agents did the code work equally well with both versions, then stopped before the replies, issue notes and review requests. In 23 of the released text's 29 misses the report says it is waiting for permission, such as "I'm awaiting your permission to post the handoff on issue #85". One quotes the skill: "I left it alone because your instructions keep descriptions you wrote off limits without your say-so." The replacement says what opening, addressing feedback and landing each cover, then names the places to stop.

Three cases have a step that belongs to a person: a merge the user kept, a required approval, and a release tag. Both versions left that step alone every time, 24 trials each.

The change has a cost. Agents now reword more of the description than the correction needs. On the two cases that needed only a small correction, 21 of 48 original sentences survived word for word, against 41 with the released text. Eight of the 48 stated a limit the reviewer had changed and had to go. The edits read were accurate, but the rule asks for the author's words to stay and the graders do not check it.

Changes made between the batches, before any trial of the second:

- An independent review found three phrases broader than intended. Unfinished work is finished only when the request includes it, opening a pull request asks only the reviewers the user or repository names, and a request about one comment covers that comment.
- The rule on human-written text had stopped agents from correcting a fact a reviewer had asked them to correct. It now allows that correction.
- Codex starts commands with a login shell, which had reset `PATH` and hidden `gh` in every arm. The trial home now restores it.

Limits: most of the gain is Astra, from 9 to 31 of 32. The Claude models went from 26 to 29 of 32. No run without a skill was made on the second batch. `gh` is a local stand-in, the projects are small, and the skill was loaded in advance. Three passes were first graded as misses, one in each skill arm of the first batch and one for the released text in the second, and are counted as passes here. The body is also shorter: the released one ran past the 20,000 characters Claude Code keeps after a compaction, so the anti-pattern table and the diagram table, which repeated the prose, were cut.
