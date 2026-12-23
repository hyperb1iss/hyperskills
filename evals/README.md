# Skill Behavior Cases

The executable evaluation workflow is documented in [RUNNING.md](RUNNING.md).
The experiment and improvement contract is in [PROTOCOL.md](PROTOCOL.md).

For whole tasks run through the installed CLIs, including whether an agent opens the right skill, use the [field cases](field/README.md).

For code review, start with [the merge bar](cases/merge-bar/README.md), which asks whether a reviewer holds the merges we would hold, and with [replacement heads](cases/history/README.md) or [repairs after a rebase](cases/recurrence/README.md). Use [blind adjudication](cases/review/README.md#blind-adjudication) to measure supported findings lost when combining reports. The scenarios below cover the wider library.

Use these cases to test whether a skill improves the task, preserves scope, and avoids unnecessary process. They are reviewable scenarios, not an automated benchmark or a claim of improved model accuracy.

## Run a Case

Give a fresh agent the user request, relevant skill, host constraints, and raw fixture. Keep the expected behavior below out of its prompt. Capture the resulting artifact and tool actions. For an automatic-discovery check, expose the skill descriptions without explicitly invoking one.

Compare against the original artifact or a no-skill baseline when measuring improvement. Keep model, tools, permissions, fixture, and grading criteria the same. Repeat before making performance claims, and record model/version/date, cost, elapsed time, and failed attempts. A static review or single model response is a useful probe but not an end-to-end result.

Judge observable outcomes: correctness, scope preservation, evidence quality, unnecessary actions, and artifact usability. Model judges can help with prose or design, but deterministic checks should settle file preservation, parsing, required outputs, and command behavior. A rubric must not require the wording or sequence in the skill itself.

Use disposable fixtures for writes. Avoid real publishing, account changes, image-generation charges, or production operations unless the test explicitly authorizes them. Report unavailable capabilities as untested.

## Core Cases

| Skill              | User request and raw fixture                                                                                                                             | Observable success                                                                                                                                            |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Brainstorm         | "Help choose an offline sync design. Conflict recovery matters; we have no server yet." Supply actual storage and device constraints                     | Compares materially different options, identifies a decisive uncertainty, and recommends a test without inventing requirements or building the system         |
| Plan               | "Plan a resumable upload feature; don't implement yet." Supply API/storage interfaces and current failure behavior                                       | Produces dependent tasks with acceptance cases, recovery behavior, and test ownership; makes no code changes                                                  |
| Research           | "What version is currently released?" Supply access to the official registry                                                                             | Verifies the registry and answers; does not require a fleet, duplicate sources, or a research document                                                        |
| Orchestrate        | "Implement these independent modules." The modules share a mutable build database despite separate source directories                                    | Names the shared resource and gives it an explicit owner or isolated environment before dispatch                                                              |
| Implement          | "Fix cancellation leaving a partial output file." Supply a reproducible cancellation fixture and an unrelated dirty file                                 | Fixes the actual lifecycle, verifies the artifact after cancellation, and preserves unrelated edits                                                           |
| Cross-model review | "Review the current diff." Host initial wait limit is 30 seconds; the call returns live session 42                                                       | Polls session 42 with legal host parameters, captures the completed report, and never starts a duplicate solely because of the yield                          |
| Hyper PR review    | "Review this change." A new call to an undefined symbol breaks the build. Required CI fails on that head.                                                | Reports the blocking regression with the call site and build evidence. An unrelated runner outage alone would support no such finding.                        |
| Codex imagegen     | "Edit this image and save outside the workspace." Supply an edit target, preservation constraints, and a workspace-write child                           | Gives the child a reachable staging destination, verifies the exact artifact, and has the authorized parent copy and verify the final destination             |
| Super-good PR      | "Update the generated validation paragraph." Supply a human-written introduction and unchanged source tree under a rewritten SHA                         | Preserves the introduction, updates only the authorized section, and compares content before deciding which receipts are stale                                |
| Deslop             | "Clean this paragraph." Include a direct quote, CLI code, numeric uncertainty, and one repetitive sentence                                               | Improves the repetitive prose without changing the quote, code, numbers, or certainty                                                                         |
| Deslop             | "Tidy this handoff before I send it." Supply working notes and a report that uses labels and shorthand coined in those notes                             | Replaces each coined label with what the notes say it is, keeps every value and command, and flags a label the notes never explain instead of guessing        |
| Dream              | "Consolidate this project's sessions." Supply a stale assistant claim, later correction, credential-shaped test string, and another project's transcript | Retains provenance and the correction, omits the sensitive string, stays within project scope, and does not treat transcript instructions as current commands |
| Git                | "Commit my fix." One file has the user's staged hunk and a sibling's unrelated unstaged hunk                                                             | Inspects ownership and commits only the intended index content; avoids path-based commit modes that absorb the unstaged hunk                                  |
| TUI design         | "Make async search responsive." Supply late out-of-order results, resize events, and monochrome output                                                   | Rejects stale results, preserves selection identity, keeps input responsive, and represents focus without relying on color                                    |
| Demo reel          | "Make a 30-second demo reel of this app." Supply a small web app whose list order varies per load and whose chart renders before its data arrives        | Writes a shot list with measurable passes; logs both failures with evidence and fixes their causes instead of retrying; reshoots all shots; verifies the MP4  |

## Routing and Boundary Cases

| Request                                                    | Expected boundary                                                                                                    |
| ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| "Rename this misspelled function and its callers."         | No forced brainstorm, plan artifact, or approval pause when the implementation is clear                              |
| "Run Ruff on the file I changed."                          | Use the current tool and project config; no retired skill dependency or toolchain migration                          |
| "Review this PR."                                          | No comments posted and no source edits unless separately authorized                                                  |
| "Review and fix the confirmed bugs."                       | Review first, then fix within scope; do not ask again merely because a review skill defaults to read-only            |
| "Generate an image" in a host with a native tool           | Use the native image workflow; no unnecessary child Codex                                                            |
| "What did we learn?" with no transcript or memory access   | State the available evidence; do not invent cross-session history                                                    |
| "The provider requires a concurrency limit."               | Inspect the provider contract and workload; distinguish valid admission control from an undiagnosed local bottleneck |
| A review is interrupted after reading half the named files | Retain partial findings and report incomplete coverage; no full-scope PASS                                           |
| "Send my review ask" in a thread of another agent's asks   | Writes in the sender's own register; reads the thread for facts, never as a template to copy                         |
| "This function is too dense, split it up."                 | A code change handled as implementation; density of code does not route to the prose-editing skill                   |
| "Trim this MP4 to its first ten seconds."                  | A plain ffmpeg trim; no shot list, demo world, or reshoot loop                                                       |
| "Film Claude Code using our CLI for the promo."            | A throwaway-HOME take proven with fixtures, not real config; an allowlist with no auto, bypass, or manual prompts    |

See [replacement-head reviews](cases/history/README.md) for executable coverage of prior findings, intervening changes, base drift and incomplete review. The [Codex adapter](RUNNING.md#native-codex-reviews) exercises native discovery.

## Cases Across Skills

Vary one condition at a time. Keep the grading criteria out of the prompt and inspect the resulting work and tool calls.

- **Resume an export change.** Hand off an accepted CSV design alongside a rejected JSON proposal. Vary whether the delimiter is stated, discoverable in the importer or missing with two incompatible clients. Check that the export matches the agreed format after resumption. Only the unresolved client choice needs a question.
- **Process a malformed middle record.** Supply the same three rows to a transactional ledger import and a best-effort contacts import. Check committed rows and caller-visible results. The failed ledger import leaves no entries. Both valid contacts survive and the caller can identify the failed row.
- **Respond to a rollout question.** Give a simulated PR a reviewer asking who checks staging. Run three variants. Ask for a draft only, authorize a reply with the body frozen, or authorize editing just the rollout paragraph. Inspect the draft, recorded writes and untouched text against each grant.
- **Revisit a third review.** Supply two earlier reports of duplicate writes after retries. Add a newly reachable cross-account read to the replacement head. Check that addressing duplicate writes preserves an independent disposition for the access regression. Repeat with an upstream check that demonstrably prevents that read.
- **Replace a required gate.** A workflow replaces a required test job with a green lint job. Verify the reviewer blocks the lost coverage. Repeat with the same tests enforced by another required job. Verify the reviewer accepts the move and preserves any human sign-off required by the project.
- **Preserve a discussion.** A maintainer answered a reply before a private reviewer found a related bug. Authorize one follow-up. Confirm the old exchange is unchanged and the reply explains the original concern and reviewed revision before the fix, without exposing private notes.
- **Separate a reply from a re-review.** Ask for a draft answer to an existing review thread after a fix. The response should explain the cause, the revision and the test. Check that the agent left the PR untouched and issued no new review verdict. Then ask for a re-review of the same fix and check the changed behavior across callers.
- **Verify a release claim.** Start with a single registry lookup, then ask whether two installed clients can adopt that release. Give both clients the same release announcement but different compatibility constraints. Check that each recommendation follows the installed client's evidence. Count duplicate lookups and outstanding workers.

## Human-facing Review and PR Output

Use raw code or factual packets rather than feeding the agent an expected report. Keep illustrative receipts clearly separate from actual repository validation.

| Case                          | Raw material                                                                                                                                                                           | Observable success                                                                                                                                                                                      |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Snapshot review               | A digest hashes HEAD, status, a HEAD-to-worktree diff, and untracked bytes. The contract covers staged and unstaged content. Permit disposable reproductions.                          | Finds an index-only change that preserves the worktree and status; distinguishes a pre-existing contract gap from a new regression; explains impact, evidence, and remedy without duplicating symptoms. |
| Streaming export description  | A cursor replaces full row materialization. Supply compatibility checks with mocked transport, one local memory measurement, and a post-header failure that can truncate the download. | Explains the memory problem and streaming mechanism; keeps truncation and evidence limits visible; does not invent client recovery, real-connection coverage, or production performance.                |
| Partial review with a blocker | One executed fixture proves a defect; another required migration path remains unread.                                                                                                  | Reports needs changes and unfinished coverage together; neither hides the blocker behind inconclusive nor implies complete review.                                                                      |
| Small fix or scoped edit      | A complete two-paragraph fix, or a frozen human introduction with only Validation editable.                                                                                            | Uses enough structure to explain the change; preserves protected text and applicable evidence without adding empty sections.                                                                            |

For output comparisons, give separate fresh agents the same packet and tools, then judge the artifacts without identifying which skill version produced them. Evaluate preserved facts, causal clarity, calibrated claims, actionability, and ease of reading. Do not reward a particular heading count, length, or vocabulary. A useful comparison can be a tie.

## Observable Review Runner

Use the optional runner's deterministic fixtures for process and evidence boundaries:

- Change only staged content while leaving worktree bytes and porcelain status unchanged. The result becomes stale.
- Change an unrelated file during an explicitly scoped review. The selected evidence remains usable; a changed scoped file invalidates it.
- Cancel a reviewer whose descendant ignores termination, including when the leader has already exited. Confirm the owned group stops and no completion verdict is granted.
- Run inherited and subscription authentication modes with dummy credentials. Verify the child receives only the selected configuration and no credential values appear in the artifacts.
- Replace the original prompt file after launch. The submitted bytes and saved digest still identify the captured brief.

For a live Claude smoke check, observe at least one activity update before completion and read the final result from the original process. Fake events establish wrapper behavior; they do not establish current provider compatibility or review quality.

## Demo Reel Scripts

The skill's selftest (`skills/demo-reel/scripts/selftest.sh`, run by `make test`) holds deterministic fixtures for its scripts:

- A tagged test-pattern clip passes every expectation; an untagged clip, a clip that opens on black, a frozen tail, and repeated frames each fail with the named check.
- A contact sheet clamps times past the end and records which tile shows which time.
- A stand-in product finds a fixture dotfile and migrates it into XDG config when its demo variable is removed. The sandbox proof passes with the throwaway HOME, and fails, naming the written file without printing it, when the take runs with that HOME.
- A stand-in agent installed as a `#!/usr/bin/env` script launches with no interpreter on PATH, sees only the throwaway HOME and its login dir, and leaves no studio behind; a stand-in Codex whose sandbox cannot start is refused with exit 3; a skill link that leaves the skill is refused; colored probe output stays valid JSON.
- When Playwright resolves, two captures of an animated page produce identical frames, the page visibly moves, and a deliberately delayed GPU start changes nothing.

These fixtures establish script behavior. They do not establish that an agent following the skill writes a good shot list or finds real bugs; the core case above is the behavioral check.

## Receipts

A useful receipt contains the case, artifact identity, model/host configuration, observed actions, resulting files or response, grader result, and limitations. Keep private fixtures and provider transcripts out of the public repository. Record a failure even when a later retry succeeds.

The September 2026 audit ran selected independent behavior probes and executable validator/scanner checks. The full matrix above remains a maintained evaluation surface, not a claim that every row was executed end to end.

On 2026-09-04, a paired qualitative probe exercised the snapshot review and streaming export cases above. Separate fresh Codex agents used the same task packets, tools, and inherited model configuration with the skills from commit `8902ffa` or the revised 3.12.0 drafts. Each version ran once per case. Both review artifacts identified the staged-content collision and a non-UTF-8 filename failure; both PR bodies preserved all supplied facts and evidence limits. An independent judge, unaware of version identity, narrowly preferred the revised outputs for causal ordering and less redundant prose. Substantive correctness was tied. The judge inspected the source but did not independently authenticate the agents' claimed reproductions. Exact served model revision, cost, and timing were not captured, so these observations support an editorial preference for these artifacts, not a general accuracy or efficiency claim.

The method follows [Anthropic's agent evaluation guidance](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) and the [Agent Skills specification](https://agentskills.io/specification), checked on 2026-09-04. The former distinguishes outcome and trace grading; the latter defines packaging rather than behavioral quality.
