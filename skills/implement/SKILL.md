---
name: implement
description: Use this skill when writing code, building features, fixing bugs, refactoring, or performing multi-step implementation work. Activates on mentions of implement, build this, code this, start coding, fix this bug, refactor, make changes, develop this feature, coding task, write the code, or start building.
---

# Implementation

The user's instructions take precedence over this skill; carry existing authorization forward, finish the work within scope, and do not add approval gates.

## Orient to the Change

Before editing, inspect status and existing diffs on touched files; the checkout is shared space, so never run autofix across other agents' work. Trace behavior through actual callers and consumers. Find the nearest existing instance of the pattern in the repository, and any prior work in project memory, before building new structure; name it. Search by syntax for structure and by text for names. Recheck volatile API and dependency claims against current primary evidence. "Why does this happen?" calls for a confirmed cause first, then a check that distinguishes broken from intended behavior.

## Select a Verifiable Slice

| Situation                                       | Next move                                                                                  |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Clear, low-impact edit                          | Edit, then run the relevant structural or behavioral check                                 |
| Bug with an observable failure                  | Reproduce it in a test that fails, isolate the cause, then fix it and watch that test pass |
| New behavior across boundaries                  | Implement a representative end-to-end slice with its tests                                 |
| Shared interface or schema change               | Trace consumers and compatibility before changing the contract                             |
| Large uncertain change                          | Use `plan` for dependencies and acceptance criteria                                        |
| Independent work with a useful integration path | Use authorized delegation and explicit ownership                                           |

A bug fix ships its regression test: one that fails on the unfixed code and passes on the fix, written at the entry point the bug was observed through and placed with the project's existing tests. Leave it out only when the project has no tests or the user asked for the fix alone.

Keep implementation and verification together. File count and edit count are not cadence rules. Run the cheapest check that can expose the next likely failure before building on it.

## Keep the Design Accountable

| Pressure                                                                 | Decision                                                                                                                                                        |
| ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| New modes or configuration appear                                        | Tie each to a requested behavior or demonstrated variation                                                                                                      |
| The same decision repeats across callers                                 | Give that decision one owner                                                                                                                                    |
| A wrapper only forwards calls                                            | Check whether it enforces an API, policy, or test boundary before removing it                                                                                   |
| A cast conceals incompatible data                                        | Fix or validate the contract at its actual boundary                                                                                                             |
| A fallback hides an error                                                | Preserve the failure cause and make the intended recovery explicit                                                                                              |
| Compatibility code grows                                                 | Check shipped consumers and rollout requirements before keeping or deleting it                                                                                  |
| A flag, legacy mode, fallback, or staged gate appears                    | Name the ship state (pre-launch, single consumer, production with users) and the exact failure it prevents; pre-launch and single-consumer code deletes instead |
| A value enumerates today's instances, or a tool knows its author's setup | Derive the value from a rule, or move it to configuration                                                                                                       |
| Complexity keeps increasing                                              | Re-examine ownership and data flow before adding another special case                                                                                           |

Judge the concepts and contracts, not line count: an abstraction can earn its place before a second caller when it enforces a real boundary. Remove imports and dead branches your own change creates. Route unrelated findings to the sidequest or issue workflow; do not absorb them silently.

For a scale problem, identify the contended resource and fix isolation, indexing, batching, ownership, or capacity at the cause. A temporary concurrency reduction must not quietly become permanent.

## Record the Calls the Request Did Not Make

The request is a map and the repository is the territory. Where they disagree (an edge case the request never mentioned, a constraint the user treats as obvious, two readings that produce different work), the call made there is where a run most often diverges from the result the user wanted, not the code around it. Make the call, record the alternative and the reason, and carry the record into the wrap and the handoff. When the readings differ materially and the work after the call depends on the answer, ask once with the pick stated before building on it; otherwise state the reading taken and continue. A silent call is the failure; a question at every call is the other one.

## Verify the Claim You Intend to Make

| Check                         | What it can establish                        | Common limit                                  |
| ----------------------------- | -------------------------------------------- | --------------------------------------------- |
| Type/static analysis          | Selected type and structural properties      | Does not execute runtime behavior             |
| Focused behavioral test       | The intended cases exercise the changed path | Mocks may bypass integration                  |
| Package or integration checks | Contracts between affected components hold   | May omit packaging or deployment differences  |
| Build/package validation      | The artifact can be produced                 | Does not prove it can be installed or used    |
| Consumer check                | The artifact serves its intended consumer    | Limited to the observed environment and cases |

Preserve exit codes and raw failure logs; a pipeline into `tail` can hide a failed command, and do not impose arbitrary timeouts on a check to make it finish. A filter selecting zero intended tests does not verify the change. Cached results are legitimate when their inputs match, but disclose them. A useful receipt names the command, revision or working-tree state, environment, exit status, and what actually ran.

### Check the Consumption Boundary

| Artifact                | Representative proof                                                                       |
| ----------------------- | ------------------------------------------------------------------------------------------ |
| Generated configuration | Inspect composed output for the motivating invariant                                       |
| Package                 | Install and invoke the built distribution without undeclared sibling dependencies          |
| UI                      | Exercise the changed interaction in the real surface, using `agent-browser` when available |
| CLI                     | Invoke the relevant command, including affected error/default paths                        |
| Database migration      | Apply against representative schema/data and check compatibility or rollback requirements  |
| Service                 | Confirm the running revision and exercise the changed request path                         |

Check the invariant, not merely that the command succeeded. A valid selector can match nothing, a package can build without files the importer needs, and a merged fix can leave the deployed artifact unchanged.

Detectors and guards need positive and negative evidence. Performance changes need a baseline, a representative workload, and the relevant resource measurements. For a surface you cannot observe or a live check you may not run, give the human a discriminating procedure and expected result; do not invent a screenshot or verdict.

## Recover by Updating the Hypothesis

Classify a failure before editing again (environment, stale artifact, invocation, shared-output race, runtime defect). Preserve the original error and find the first failing dependency instead of fixing downstream symptoms. Repeating variations without new evidence is the signal to reframe, regardless of attempt count. Review rounds follow the same rule, with a count attached; see the section on rounds that pile up.

A failure on the base can show that a symptom predates the change; missing changed filenames in a trace cannot. A successful rerun does not establish harmless flakiness. Detailed procedures live in `references/recovery.md`.

## Self-Review Before Requesting Review

A careful reviewer's first round often lands in a few recurring classes. For each class the diff touches, the check costs minutes before review and a round after it.

| Reviewer finding                                                                  | Self-check before review                                                                                                                                        |
| --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The test stays green if the fix is removed                                        | Delete the guard and expect red; a mock that returns what was stored, a loop the bad input never enters, and a value that is both default and floor cannot fail |
| A dropped error, report, fallback, or deliberately skipped record leaves no trace | Log it with a reason, or record a status enum where a dashboard can count it; a skip the request allows still needs the trace                                   |
| One bad item stops the whole batch                                                | Read items separately; one failure logs and skips so the rest still land                                                                                        |
| A bad config value fails open                                                     | Fail at startup on an invalid value or treat it as on; a warn that silently disables a protection until restart is a finding                                    |
| A condition, string, or block appears more than once                              | Derive it once and test the derivation; copies that already differ are the proof                                                                                |
| Safety rests on a code comment                                                    | Check the live state (consumers in service, schema versions, environments) and record the table where the claim is made                                         |
| A map, array, or retention set grows without bound                                | Prune on every exit path, or scope the set to items with evidence                                                                                               |
| A number, label, or message is wrong at an edge                                   | Fixture the edge rows: an empty field, a gap in the data, an overlapping window, a truncated list, a stale value after a failed refetch                         |

Most of these end as code changes once a reviewer raises them, so they belong before the review request, not in the description. Answer every inline thread before merge, with a reason when the answer is no change. Mixed-version behavior during deploy and the other questions a reviewer asks of the body are in `super-good-pr`.

## When Review Rounds Pile Up

Findings that keep arriving are evidence about the change, not a verdict on the reviewers. Each one can be correct while the change is aimed wrong: a pile of valid defects usually means something upstream of them was missed, such as a premise, the component that should own the behavior, or a guarantee the code imitates instead of receiving.

Count the rounds, because from inside the loop each finding looks new. The third request for changes on one change is a checkpoint, and so is a second round in one finding class. Three is the maintainer's convention; the incident behind it is in `references/evidence.md`. Before writing more code, read every round together and answer:

| Question                                                                             | What the answer changes                                                                                                                    |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| What makes the situation these findings probe possible, and does the change need it? | When a shape exists in which it cannot arise (one writer, derived state, the mechanism cut), take that shape before deciding who guards it |
| Which component should own the invariant these findings keep probing?                | When a dependency, a platform, or a caller already promises it, fix it there in its own change and delete what this one built to cover     |
| Did each fix add a mechanism (a guard, a receipt, a retry, a state field)?           | When the next round found a hole in it, the design is the defect: restructure or cut, and keep the larger head on a ref                    |
| Did a reviewer name another fix, even in passing ("or do X before reporting Y")?     | Weigh it before answering the finding where it was reported                                                                                |
| Has the diff outgrown the request?                                                   | Compare it to the request, not to the last review; hardening that survives the cut is filed separately                                     |

Take the questions in that order. The first one usually has an answer, and it is the one that deletes code on both sides of a boundary. Keeping a fix scoped to its bug does not mean imitating, inside it, a guarantee the layer underneath should give. It does not mean asking that layer for a new operation, field, or check either: a layer that has to grow for one caller is being asked to guard a situation the caller could stop creating. Tell the user the round count, what the findings share, and the direction you took, then go on with it; a third round is the point where a person looks at the shape, so they need to hear about it from you.

## Review and Commit Coherent Work

Follow the project's commit policy and commit verified logical chunks. Stage explicit owned paths or hunks and inspect the staged patch. At a commit checkpoint, compare the total diff to the task; green tests can coexist with unnecessary scope. Push and merge authority comes from the user, not this skill. The `git` skill covers shared-index handling.

Obtain independent verification when consequence or run length justifies it (shared or production state, an unattended run past a checkpoint, an acceptance check the implementer cannot alter) or when the project contract requires it. When none of those triggers applies, do not spawn a verifier to double-check a small change you can verify in a handful of tool calls. The verdict must arrive from a separate dispatch, because a model rarely corrects an error sitting in its own reasoning. Use `cross-model-review` when available; a different model exposes blind spots but does not eliminate correlated errors. Tie the verdict to the reviewed state, and report incomplete review as incomplete.

## Preserve the State and Finish

At handoff or compaction, preserve the original outcome, user corrections, changed paths, revision, checks run, unresolved findings, the calls made where the request was silent, and next step. Sweep for processes this session started before reporting done. Reinspect status on resumption.

## Evidence and References

Read `references/benchmarks.md` when interpreting benchmark or workflow claims. Read `references/recovery.md` for CI triage, intermittent failures, and incident recovery.

Reviewed 2026-09-04 and 2026-10-27; sources and their limits are in `references/evidence.md`.

## Anti-Patterns

| Anti-pattern                                  | Better move                                                            |
| --------------------------------------------- | ---------------------------------------------------------------------- |
| Verify after an arbitrary number of edits     | Verify before relying on a new uncertain contract                      |
| Run every suite for a small change            | Run required and relevant gates; expand for evidence-based reasons     |
| Accept a green badge without coverage         | Inspect what ran and what assertion it supports                        |
| Call an issue pre-existing from an empty grep | Compare controlled executions and trace causality                      |
| Treat reviewer approval as consumer proof     | Test the changed behavior where its output is used                     |
| Answer each round where its finding landed    | At the third, ask whether the situation has to exist, then who owns it |

## What This Skill is NOT

- A fixed sequence, edit budget, mandatory research phase, or agent quota.
- Permission to change adjacent code, bypass approvals, or claim unrun checks.
- A replacement for understanding the actual implementation and its consumers.
