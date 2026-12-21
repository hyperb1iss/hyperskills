---
name: implement
description: "Use this skill before the first edit whenever a request changes what code does, however small it looks: add a flag or feature, fix a bug, refactor, or build something. Covers fixing every place that shares a bug, the regression test, keeping the design accountable, and the defects reviewers find most. Skip it for typos, questions, and running existing commands."
---

# Implementation

The user's instructions take precedence over this skill; carry existing authorization forward, finish the work within scope, and do not add approval gates.

## Orient to the Change

Before editing, inspect status and existing diffs on touched files; the checkout is shared space, so never run autofix across other agents' work. Trace behavior through actual callers and consumers. Find the nearest existing instance of the pattern in the repository, and any prior work in project memory, before building new structure; name it. Recheck volatile API and dependency claims against current primary evidence. "Why does this happen?" calls for a confirmed cause first, then a check that distinguishes broken from intended behavior.

When a request carries several requirements, list them before editing, with later words replacing earlier ones, and check the finished change against that list before reporting. For a large uncertain change, use `plan`. Trace the consumers of a shared interface or schema before changing it.

## Fix the Mistake, Not the Sighting

A bug report is one sighting of a mistake. Reproduce it and confirm the cause, then state the mistake as a sentence about the code ("takes the day from the UTC timestamp") and search for every other place that makes it; copies rarely share a name, so search for the operation and the data it touches. Fix them all in this change. The request to fix the reported case covers its siblings: handing back a list of known copies and asking whether to fix them ships the bug and costs the user a round. Read each look-alike against its own contract, leave the ones that are right, and name both groups in the report. Hand a sibling back unfixed only when fixing it needs something the request cannot supply, such as a data migration, a break in a published contract, or code another team or agent owns.

A bug fix ships its regression test: one that fails on the unfixed code and passes on the fix, written at the entry point the bug was observed through and placed with the project's existing tests. Leave it out only when the project has no tests or the user asked for the fix alone.

A finding with a different cause goes to the sidequest or issue workflow; do not absorb it silently.

## Keep the Design Accountable

| Pressure                                                                 | Decision                                                                                                                                                        |
| ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A flag, legacy mode, fallback, or staged gate appears                    | Name the ship state (pre-launch, single consumer, production with users) and the exact failure it prevents; pre-launch and single-consumer code deletes instead |
| A mode or setting appears that nobody asked for                          | Tie it to a requested behavior or a demonstrated variation, or drop it                                                                                          |
| The same decision repeats across callers                                 | Give that decision one owner                                                                                                                                    |
| A value enumerates today's instances, or a tool knows its author's setup | Derive the value from a rule, or move it to configuration                                                                                                       |
| A cast or fallback hides bad data or an error                            | Fix the contract at its boundary; keep the failure cause and make the recovery explicit                                                                         |
| Complexity keeps increasing                                              | Re-examine ownership and data flow before adding another special case                                                                                           |

For a scale problem, identify the contended resource and fix isolation, indexing, batching, ownership, or capacity at the cause. A temporary concurrency reduction must not quietly become permanent.

When the request leaves a choice open, use its latest wording, settled decisions and repository evidence. If the choice changes the outcome materially, ask once with a recommendation and continue independent work; otherwise make the call and report it with the alternative you rejected.

## Verify the Claim You Intend to Make

Run the cheapest check that can expose the next likely failure before building on it, then exercise the change where its output is consumed: install and invoke the built package, run the command with its error and default paths, use the real screen, apply the migration to representative data, confirm which revision the service is running. A valid selector can match nothing, a package can build without files the importer needs, and a merged fix can leave the deployed artifact unchanged.

Preserve exit codes and raw failure logs; a pipeline into `tail` can hide a failed command. A filter selecting zero intended tests verifies nothing. Detectors and guards need positive and negative evidence; performance changes need a baseline and a representative workload. For a surface you cannot observe or a live check you may not run, give the human a discriminating procedure and expected result.

Classify a failure before editing again (environment, stale artifact, invocation, shared-output race, runtime defect), and find the first failing dependency instead of fixing downstream symptoms. Repeating variations without new evidence is the signal to reframe. Procedures for CI triage, intermittent failures and incidents live in `references/recovery.md`.

## Self-Review Before Requesting Review

Check the failure modes the change can introduce.

| Reviewer finding                                                                  | Self-check before review                                                                                                                                        |
| --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The test stays green if the fix is removed                                        | Delete the guard and expect red; a mock that returns what was stored, a loop the bad input never enters, and a value that is both default and floor cannot fail |
| A dropped error, report, fallback, or deliberately skipped record leaves no trace | Log it with a reason, or record a status enum where a dashboard can count it; a skip the request allows still needs the trace                                   |
| One bad item stops a batch or leaves partial writes                               | Fail a middle item. An atomic batch commits nothing. A best-effort batch preserves valid work and reports partial failure to its caller.                        |
| A bad config value fails open, or a new setting breaks an existing config         | Fail at startup on an invalid value or treat it as on. A setting that is absent takes the requested default, so files written before it keep working            |
| A condition, string, or block appears more than once                              | Derive it once and test the derivation; copies that already differ are the proof                                                                                |
| Safety rests on a code comment                                                    | Check the live state (consumers in service, schema versions, environments) and record the table where the claim is made                                         |
| A map, array, or retention set grows without bound                                | Prune on every exit path, or scope the set to items with evidence                                                                                               |
| A number, label, or message is wrong at an edge                                   | Fixture the edge rows: an empty field, a gap in the data, an overlapping window, a truncated list, a stale value after a failed refetch                         |

Record the disposition of each review thread, including the reason for declining a suggestion. Use `super-good-pr` for replies, rollout details and publishing.

## When Review Rounds Pile Up

Count the rounds. Under the maintainer's convention, revisit the design at the third request for changes or the second round in one finding class (see `references/evidence.md`). Read the rounds together. Group only findings that share a cause, and check new regressions independently, especially security or data loss risks. For recurring failures, ask in order:

| Question                                                                             | What the answer changes                                                                                                                    |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| What makes the situation these findings probe possible, and does the change need it? | When a shape exists in which it cannot arise (one writer, derived state, the mechanism cut), take that shape before deciding who guards it |
| Which component should own the invariant these findings keep probing?                | Trace the existing guarantee and its limits. If the fix belongs outside scope, identify the owner and explain the caller's exposure.       |
| Did each fix add a mechanism (a guard, a receipt, a retry, a state field)?           | If the new mechanism recreates the failure, preserve the larger head on a ref and restructure or remove it.                                |
| Did a reviewer name another fix, even in passing ("or do X before reporting Y")?     | Weigh it before answering the finding where it was reported                                                                                |
| Has the diff outgrown the request?                                                   | Compare it to the request, not to the last review; hardening that survives the cut is filed separately                                     |

Before expanding a platform for one caller, test whether that caller can avoid creating the risky state. Tell the user the round count, what the evidence shows and the direction you took.

## Commit, Verify Independently, Finish

Follow the project's commit policy and commit verified logical chunks. Stage explicit owned paths or hunks and read the whole staged patch, which may hold someone else's work. At each commit, compare the total diff to the task; green tests can coexist with unnecessary scope. Push and merge authority comes from the user, not this skill. The `git` skill covers shared-index handling.

Obtain independent verification when consequence or run length justifies it (shared or production state, an unattended run past a checkpoint, an acceptance check the implementer cannot alter) or when the project contract requires it. When none of those applies, do not spawn a verifier for a small change you can check in a handful of tool calls. The verdict must arrive from a separate dispatch, because a model rarely corrects an error sitting in its own reasoning; `cross-model-review` covers the mechanics.

At handoff or compaction, preserve the original outcome, user corrections, changed paths, revision, checks run, unresolved findings, the calls made where the request was silent, and next step. Sweep for processes this session started before reporting done.

Read `references/benchmarks.md` when interpreting benchmark or workflow claims. Sources and their limits are in `references/evidence.md`.

## What This Skill is NOT

- A fixed sequence, edit budget, mandatory research phase, or agent quota.
- Permission to change adjacent code that does not share the defect, bypass approvals, or claim unrun checks.
- A replacement for understanding the actual implementation and its consumers.
