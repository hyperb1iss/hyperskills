# Changelog

## 3.13.6

- hyper-pr-review says what to refuse instead of teaching how to review. It blocks working code that waits out a problem nobody has explained, builds for users who do not exist, fixes something beside where it goes wrong, or weakens a check, and it says when a defect is too small to block. On ten held-out pairs of pull requests it refused 78 of 90 that should not merge, against 62 with no skill and 52 of 89 with the 3.13.5 text, and approved 89 of 90 that should. The pairs were written from the skill's own four rules. It finds about as many bugs as no skill does, and Claude Haiku 5.5 still approves needless machinery.
- Review reports open with the verdict and are shorter, 316 words on average against 506. The review lenses and example reports are gone.
- git explains how to adopt, start and land one of GitHub's native stacks. It lands a stack by its last approved pull request, so a layer added after the approval check is not merged with it.
- The plugin has an icon and a description that says what the skills are for. The README has a new front page with measured results, and there are contributing and security guides and a form for reporting a skill that opened at the wrong time.
- evals/cases/merge-bar publishes 27 pairs of pull requests that test whether a reviewer makes the right merge decision.

## 3.13.5

- implement treats a reported bug as one sighting of a mistake and fixes every place that shares it, instead of naming the copies and asking. On eight held-out cases it passed 46 of 48 trials, against 17 for the previous text.
- super-good-pr says what opening, reworking or landing a pull request already covers and the few places to stop, so an agent no longer waits for permission to post the replies it was asked for. It passed 60 of 64 held-out trials, against 35. Agents now reword more of an author's description than a correction needs.
- Nine skill descriptions are written as the requests they answer. Claude Code opened the right skill in 58 of 72 held-out trials, against 31. Codex 0.176 and later hide descriptions by default, and the README shows the setting that restores them.
- Reviews follow a broken guarantee across revisions, and a third review round becomes a checkpoint for what earlier rounds missed. Design and review skills ask whether a situation has to exist before asking who owns it.
- deslop edits for a reader without the writer's context and compares a revision with its source for lost or invented facts.
- git and super-good-pr use GitHub's native stacks and image uploads, and a new script checks what a stack merge will land. orchestrate gains a reference on coordinating with peer agents who share a change.
- demo-reel's verifier catches freezes shorter than half a second.
- git and super-good-pr are short enough to survive a compaction in Claude Code, which keeps 20,000 characters of a skill, and make check enforces the limit.
- evals/field runs whole tasks through the installed Claude Code and Codex CLIs. New review suites cover paired pull requests, replacement heads and rebases. The READMEs record each result with its limits, including the runs that showed no effect.

## 3.13.4

- implement now says a bug fix ships its regression test: one that fails on the unfixed code and passes on the fix. On ten held-out replays of real fix commits, the share of trials shipping such a test rose from 5 of 20 to 14 of 20 with correctness unchanged. Its self-review table also names a record the request says to skip, so a deliberate skip still leaves a trace.
- Skills surface judgment calls and ask for unsaid constraints, answer deploy questions before requesting review, and self-review first. Reviews no longer request changes for red CI alone.
- Correct stale facts and scope two rules after an audit against Claude Fable 5.2: the pinned-lease force push in git, demo-reel's verifier requirement, and several outdated paths, exit codes, and version stamps.
- Add an eval harness for measuring whether a skill changes outcomes: container trials with the network off, a failure-class screen, and replays of real fix commits graded by the tests those commits shipped. The READMEs record each result with its limits, including the runs that showed no effect.

## 3.13.3

- Encode recurring maintainer corrections across seven skills: implement names the ship state before adding a flag or fallback and finds the nearest existing pattern first; plan records ship state and keeps requirements distinct from preferences; super-good-pr defaults to one PR split only by review domain; brainstorm treats a supplied reference as the specification; git keeps ticket references out of code; orchestrate watch loops yield to user messages; hyper-pr-review recommends restructuring when a finding class recurs.

## 3.13.2

- Fan out by default: orchestrate and research now treat parallel subagents as the normal path for independent work and limit by shared resources rather than agent count.

## 3.13.1

- Compress the five process skills (brainstorm, plan, research, implement, orchestrate) to the guidance that still changes a decision for current models, keeping every table, worked example, and gotcha.
- Move dated citations out of every entrypoint into references/evidence.md so they stop loading at invocation; the contributor guide names the convention.
- Trigger independent verification by consequence and run length instead of by file count, make one review pass the default, and sharpen the verifier brief: the code may be clean, residual risk on PASS, smallest fix on FAIL.
- Add a hyper-pr-review lens for agent-authored pull requests and count repeat passes and distinct lenses as review diversity in cross-model-review.
- Record the October 2026 library review in docs.

## 3.13.0

- Add demo-reel, a skill that films the real product end to end and treats the reel as its acceptance test. The shot list doubles as the test plan, and every failed take becomes a fix before the whole reel is reshot. Bundled scripts handle deterministic 4K browser capture, sandboxed agent takes, contact sheets, and MP4 verification.
- Add two hyper-pr-review lenses: Necessity and Ownership, which runs first on platform work, and Seams and Test Credibility, for layer boundaries tested only against fakes. Existing lenses gain checks for unknown outcomes, hand-maintained mirrors that drift, and "dark" claims that are false on default paths. A new section keeps review evidence, approvals, and reply threads inspectable.
- Generate skill counts, the inventory, and marketplace metadata from source, and fail CI on drift. Each version now ships from a verified release PR, and an interrupted release can be rerun safely.

Releases prepared by the release workflow are recorded here. Earlier changes are documented in the repository history and the [September 2026 audit](docs/library-review-2026-09.md).
