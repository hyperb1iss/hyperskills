---
name: super-good-pr
description: "Use this skill before writing or changing anything on a pull request: open one, describe a branch for reviewers, refresh a PR body, answer review comments, send it back to reviewers, or land an approved PR. Covers the title and body, evidence, rollout answers, replies, and which steps a request already covers. To judge the code itself use hyper-pr-review."
---

# Super Good PR Descriptions

Give reviewers the context they need to evaluate the final change. Lead with the concrete problem and resulting behavior, explain the design choices that matter, and support validation claims with actual evidence. The body should work for someone who did not watch the session.

A small fix may need two paragraphs and validation. A migration may need ordering, compatibility, and rollout detail. Match the explanation to reviewer uncertainty; a long section checklist does not make a small PR more credible.

## Establish the source of truth

Read the live PR body, title, base branch, head commit, and repository template before an update. Read the actual diff against that base; do not assume every PR targets `main`. For an existing PR:

```bash
gh pr view NUMBER --json title,body,baseRefName,headRefName,headRefOid,url
```

Fetch or refresh the relevant refs before deriving the local diff. A three-dot comparison uses the merge base and matches the usual PR comparison model. A stacked PR targets its preceding branch, so a diff against `main` would describe other layers too. GitHub documents these distinctions in its [PR reference](https://docs.github.com/en/pull-requests/reference/pull-requests).

Gather the original requirement, final behavior, decisive files, and checks that actually ran. Separate observed evidence from expected behavior. Avoid universal claims such as "safe" or "fully covered" when the evidence establishes only a narrower property.

## Make the title and opening carry the change

Name the behavior or design decision in the title. A reader scanning the PR list should distinguish this change from other work in the same subsystem. Prefer "Keep export retries attached to the original request" to "Improve export reliability." Follow the repository's title convention, including a Conventional Commit prefix when required; avoid packing internal symbols into the title at the expense of meaning.

Open with the situation that makes the change necessary and what the reader can expect afterward. For a fix, say how it was found and what it affects. Connect the mechanism to that result when it helps explain the fix. For a refactor, name the engineering constraint it removes and the behavior it preserves; do not invent a user-facing defect. These are relationships to explain, not three mandatory sentences or headings.

Keep the causal chain intact: trigger, consequence, changed behavior, reason the mechanism works. A list of edited files cannot supply that chain. Keep internal identifiers out of the opening until the reader knows what they represent.

Describe the final system. Leave routine development history in the commits and conversation. A rejected approach belongs in the body only when explaining its trade-off helps evaluate the chosen design. After a squash, retain that design rationale without recreating a session diary.

State boundaries that affect adoption or review. Do not enumerate untouched files or hypothetical alternatives just to fill a blast-radius section. If the request includes work that is unfinished, finish it. A draft PR can still be useful for early design feedback or external validation; label its incomplete work and readiness accurately. Do not expand the implementation scope while writing a description merely to avoid disclosing a gap.

## Shape the body

Use the repository template first. Preserve required metadata and checkboxes. An unavailable value gets the template's accepted "not applicable" or an explanation; never invent an issue ID or silently remove a required field.

Without a template, let the opening stand on its own and add headings when they help a reader find a different kind of information. Use a semantic emoji on headings you add under the house style. A body does not need every heading, an extra H1 repeating its title, or a context blockquote for a standalone fix. Prefer a specific heading such as `## 🛠️ Accept before processing` when it communicates more than a generic label.

| Section              | When it helps                                                             |
| -------------------- | ------------------------------------------------------------------------- |
| `## 💡 What changes` | Explain the problem and result                                            |
| `## 🛠️ How it works` | Explain a mechanism reviewers cannot infer from a small diff              |
| `## 🎯 Invariant`    | Identify the specific property the design must preserve                   |
| `## 🚦 Rollout`      | State deployment order, compatibility, safe stopping points, and recovery |
| `## 🧪 Validation`   | Record evidence and material limitations                                  |
| `## 🔍 Review focus` | Direct attention to actual uncertainty or difficult surfaces              |
| `## 📌 Follow-ups`   | Name deliberate deferred work and what blocks readiness                   |
| `## 🔁 Review delta` | Help returning reviewers find changes since their review                  |

Keep explanations in prose and use tables for comparisons or enumerable facts. A numbered sequence is useful when operation order matters. Preserve semantic emoji and other deliberate formatting during a prose cleanup pass; follow a repository's stricter template when it conflicts with house defaults.

Give the body a reading path: the opening explains the change; the visible sections explain the decision, evidence, and adoption concerns; optional detail supports a closer inspection. Keep a failed integration check, a required migration, or an unresolved correctness question visible. A `<details>` block can hold long command output or supplemental measurements, with a summary that says what the reader will find. It must not hide a condition that changes whether the PR is ready.

Use review guidance to connect a question to its evidence: "Start with the transaction in `accept_delivery`; its commit must precede the acknowledgment." Link the decisive code when a stable link is available. Omit inventories of every touched file and requests to "review carefully" without a concrete concern. Put a limitation next to the claim it qualifies, even when fuller receipts live in Validation.

## Answer the deploy questions in the body

When operators must watch or reverse a change, include the relevant answers in the rollout section. Refresh them as behavior changes.

| Question           | What the body states                                                                                                                                                                          |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The way back       | The flag or revert that undoes the change, and what a revert does not undo: persisted state the old code cannot read, storage that cannot shrink, a one-time side effect that would run again |
| The signal         | The named metric, alert, log line, or dashboard that shows the new behavior misbehaving after deploy, and the value that means trouble                                                        |
| The owner and when | Who confirms the signal, on which environment first, before which next step, and whether on-call is warned when a quiet alert can fire at merge                                               |
| The order          | Deploy order across parts that ship separately, and what the old half does until the new half lands                                                                                           |

When the honest answer is "no flag" or "nothing alerts on that yet", write it as a decision: why that is acceptable, the follow-up that closes it, and the number that would change the call. The same sentence left only in a reply thread is likely to be asked again; in the body with its reason, it is the answer the next round can find.

Once the signal is named, follow-ups tend to climb: does it ship in the same release, is it confirmed live on the first environment, who checks it before the next step. When a reviewer asks the next rung, answer the rest of the ladder in the same edit.

A gate that depends on a human step, such as an alert that must be live on staging before a dependent change reaches production, or a backfill that must finish before a rollback path is complete, gets a checklist line in the body with an owner and an evidence slot, ticked with the receipt when it happens. Where the step can be mechanical (a stacked PR, a deploy-step job, a startup check), make it mechanical instead.

Say what already exists in the old shape: data an earlier run wrote, records with no stored row on first read, and whether a backfill is a deploy step or a note.

A deliberate choice a reviewer could read as a bug, such as a short propagation lag or a timeout chosen against another limit, is stated as a choice with its reason. "Is that on purpose? If so, say so in the PR" is a round spent on one sentence. A call made where the request was silent gets the same treatment: the reading taken and the alternative, so the reviewer judges the call instead of rediscovering it.

## Validation evidence

Record the command or named CI job, outcome, and what it establishes. "Tests pass" leaves the reader guessing whether the changed path ran. "The retry regression passes with a simulated lost acknowledgment; delivery to the live provider was not exercised" identifies both the evidence and its limit. Use counts when the tool reports meaningful counts. A linter's successful exit does not need an invented test count. Identify skipped tests and a failing prerequisite when either limits the claim.

For a regression fix, a failing-before and passing-after reproduction can be the decisive evidence. For a deployed migration, show the relevant compatibility or state transition when available. Prefer the narrow check that exercises the changed behavior to a long inventory of unrelated green suites.

For a regression test, name the mutation that turns it red in Validation: "with the guard removed, the new case fails" says more than a pass count. The self-check that produces it lives in `implement`. When safety depends on live state, record the live check's result in the body rather than citing a code comment.

Keep receipts tied to the tested revision and relevant environment. A changed SHA requires checking what changed; it does not automatically invalidate every result:

| Change since verification                                          | Required action                                                                                    |
| ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| Source, dependency, configuration, or relevant environment changed | Run affected checks again; broaden when interactions changed                                       |
| Rebase incorporates a changed base or resolves conflicts           | Verify the integrated result and required CI for the new head                                      |
| Commit-message amend with an identical tree                        | Preserve applicable local evidence, identify the tested tree, and follow required head-specific CI |
| Squash with an identical final tree                                | Preserve applicable content evidence; rerun checks dependent on history or the new head            |
| Live external behavior is the claim                                | Recheck when external state may have changed                                                       |

GitHub's merge requirements and repository rules still govern. When a CI job is the only end-to-end proof, name its result for the current head SHA. Wait for that result before re-requesting review.

After a push that changes the described behavior, refresh an agent-owned body, updating the claims that actually changed. If the user froze the description, put factual drift in the session handoff instead.

## Diagrams and visual evidence

Use a diagram when it resolves reviewer uncertainty about request flow, state, trust boundaries, or deployment order. Use a screenshot or clip for a visual behavior change: reference it in the body file as `![after](./after.png)` and pass `--attach ./after.png` to `gh pr create` or `gh pr edit`, which uploads it and rewrites the reference. Skip diagrams that merely restate a trivial call chain.

GitHub supports Mermaid fenced blocks; its [diagram documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) explains supported rendering and version inspection. Keep labels and syntax compatible with the renderer, and verify the rendered result when available.

A diagram is a factual claim. Draw only verified components and ordering. Include a legend when needed rather than hiding meaningful distinctions. Do not place secrets, customer data, or private operational details in public attachments.

## Carry the request through

Asking for an outcome on a pull request asks for its ordinary steps. Do them without stopping to ask, then report what you did:

- **Open it, put it up for review.** Push the branch, open the PR from the template, link the issue, and request the reviewers the user or the repository names.
- **Address the feedback.** Fix or answer every thread, push, wait for the checks on the new head, reply on each thread, refresh the parts of the body that changed, and re-request the reviewers whose look you still need. A request about one comment covers that comment.
- **Land it, ship it, get it through.** Do all of the above for whatever is outstanding, including a failing check or a branch behind its base. Then merge the way the repository merges and finish its close-out steps.

Stop short only where the user, the repository, or a missing human decision draws the line: a draft requested as text stays local, a step the user kept stays theirs, a required approval is a person's to give. Do the rest, and say which step waits on whom.

A body, title, or draft a person wrote keeps their words unless they ask for the edit; asking to polish it is asking, and routine branch maintenance is not. A fact in it that this change or a reviewer proved wrong is the exception: when the request covers getting the pull request ready, correct that fact, leave the rest, and report the edit. A freeze holds. Work from the live body and re-fetch before writing. If someone changed it meanwhile, merge your edits into their version instead of overwriting it with a stale draft.

Prefer a file to shell-interpolated prose:

```bash
gh pr edit NUMBER --body-file /path/to/reviewed-pr-body.md
```

Use a securely quoted heredoc or an editing tool to create that file. Backticks and `$()` inside a double-quoted shell string can execute before GitHub receives the text. Structured connector arguments are also suitable.

Read back the saved body after a write. Inspect rendering when available to catch broken diagrams, literal escape sequences, link errors, and formatting drift. API readback confirms saved text; it does not by itself prove visual rendering. Report a rendering limitation when it matters.

## Answering reviews

Give each substantive finding a clear disposition: fixed with a commit or test, no action with a reason, deferred with a concrete follow-up, or stale with evidence. A reply can cover related comments without spamming one message per sentence.

Preserve the exchange. Once someone has answered a reply, add a follow-up instead of editing what they answered. When sharing a finding from a private review, describe the concern and reviewed revision before explaining the fix. Leave private material out.

Explain what changed and why it addresses the concern. Credit useful catches. Take valid nits when they fit the request, but inspect automated suggestions instead of accepting them mechanically. Answer the thread and leave resolution to the reviewer unless the user or repository says otherwise.

Use the project voice and required attribution. Under the Nova contract, final PR comment replies end on their own final line with:

```text
~ via nova ⚡
```

A generated-by footer in a PR body can stay; do not remove attribution as part of prose cleanup.

Put the disposition first, then the causal reason and supporting check. For an unresolved design choice, state the recommendation and the trade-off the reviewer is deciding. A reply should answer the original concern without requiring the reviewer to infer the answer from a commit link or an unrelated green suite.

When a deploy question returns, check the owner, timing and environment against current evidence. Include the answer in the reply and in the rollout section. At the review checkpoint in `implement`, explain any shared cause and the remedy. Keep independent regressions visible.

## Voice and prose cleanup

Use plain, complete sentences. Lead with the English noun before a path or SHA, keep the subject near its verb, and explain consequences in the order the reader needs them. Preserve calibrated uncertainty; remove empty hedges and inflated significance.

No em or en dashes in house-authored prose. The ban is a house convention, not evidence that punctuation identifies AI authorship. Avoid house jargon such as "load-bearing" in a PR body. Words used to describe the desired quality in chat, such as "banger" or "cinematic," are not copy for the artifact.

Run the relevant `deslop` prose checks without removing meaningful emoji, required headers, or evidence. Keep the body as short as its explanation permits and as detailed as review requires. Do not compress causal reasoning into fragments or add sections to make a small change appear substantial.

Read the draft as a reviewer returning cold: can the title and opening explain the result, can the visible body support a readiness decision, and can the detailed evidence guide inspection? Repair the missing connection or remove the redundant passage. Do not add a section simply because the draft looks short.

## Stacked PRs

Use a small navigation block naming the current layer, its base, and adjacent PRs. The body says what this layer contributes and what belongs to later layers. Confirm status before marking a predecessor merged or claiming a rebase onto the current base.

Default to one PR; split only when review domains differ (a correctness fix that should land without waiting on a surface review) or when the repository keeps one migration per PR. Split by coherent review and verification boundaries. A description should clarify the chosen stack, not prescribe universal PR-size limits or force an unrelated branch restructuring. Stack mechanics belong to `git`.

## Worked examples and basis

Consult [worked examples](references/worked-examples.md) when choosing the shape of a small fix, explaining an asynchronous correctness boundary, or making a scoped template edit. The observed review corpus and public sources behind the deploy questions and the test-mutation line are in `references/evidence.md`.

## What This Skill is NOT

- A fixed twelve-section template or a changelog generator.
- Permission to overwrite human prose, or to merge or deploy when the request stops short of it.
- A substitute for implementation review or validation.
- A reason to enlarge a small change or conceal unfinished work.
