# Hyperskills Contributor Guide

Read this before adding or changing a skill. Hyperskills supplies non-obvious procedural knowledge for capable agents. Model names and tool versions change; useful constraints, evidence, and operational failure modes should survive them.

## Design Contract

A skill earns its place when it changes a decision the model would otherwise get wrong. Keep fragile operation ordering, meaningful decision criteria, and reusable checks. Remove generic tutorials, repeated host policy, unsupported performance claims, and historical anecdotes presented as universal rules.

User instructions take precedence over skill guidelines. Skills preserve the requested scope and existing authorization; they do not invent approval gates, silently expand external actions, or bypass host permissions. Use the current tool schema for dispatch, waits, and capabilities.

Treat the repository as shared space. Check status before edits, inspect existing diffs, and own explicit paths. Follow the user's commit and publishing policy. Do not modify installed user configuration as a side effect of editing a skill.

## Repository Map

Case directories under `evals/cases/` and `evals/field/` are summarized with a file count; list one with `git ls-files` when you need its contents.

<!-- BEGIN GENERATED: repository-map -->

```text
hyperskills/
├── .claude-plugin/
│   ├── icon.png
│   ├── marketplace.json
│   └── plugin.json
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   └── skill-misfire.yml
│   └── workflows/
│       ├── ci.yml
│       ├── prepare-release.yml
│       └── release.yml
├── .gitignore
├── .markdownlint.json
├── .markdownlintignore
├── .prettierignore
├── .prettierrc
├── AGENTS.md
├── CHANGELOG.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── README.md
├── SECURITY.md
├── docs/
│   ├── images/
│   │   ├── art.html
│   │   ├── banner.png
│   │   ├── logo.svg
│   │   ├── results.png
│   │   └── social-preview.png
│   ├── library-review-2026-09.md
│   ├── library-review-2026-10.md
│   └── releases.md
├── evals/
│   ├── EXTENDING.md
│   ├── PROTOCOL.md
│   ├── README.md
│   ├── RUNNING.md
│   ├── cases/
│   │   ├── README.md
│   │   ├── atomic-export/
│   │   │   ├── fixture/ (2 files)
│   │   │   └── prompt.md
│   │   ├── atomic_worker.py
│   │   ├── clarification/
│   │   │   ├── discoverable/ (3 files)
│   │   │   ├── grade.py
│   │   │   ├── missing/ (2 files)
│   │   │   ├── oracle_adapter.py
│   │   │   ├── replies.json
│   │   │   ├── stated/ (2 files)
│   │   │   └── worker.py
│   │   ├── grade.py
│   │   ├── history/
│   │   │   ├── README.md
│   │   │   ├── checkout/ (1 file)
│   │   │   ├── counter/ (1 file)
│   │   │   ├── delivery/ (1 file)
│   │   │   ├── grade.py
│   │   │   ├── prompt.md
│   │   │   ├── quota/ (1 file)
│   │   │   ├── statement/ (1 file)
│   │   │   ├── terminal/ (1 file)
│   │   │   └── usage/ (1 file)
│   │   ├── merge-bar/
│   │   │   ├── README.md
│   │   │   ├── development/ (376 files)
│   │   │   ├── grade.py
│   │   │   ├── holdout/ (235 files)
│   │   │   ├── prompt.md
│   │   │   └── test_merge_bar.py
│   │   ├── oracle_adapter.py
│   │   ├── prose/
│   │   │   ├── preserve/ (43 files)
│   │   │   └── reader/ (30 files)
│   │   ├── prose-preservation/
│   │   │   ├── fixture/ (1 file)
│   │   │   └── prompt.md
│   │   ├── recurrence/
│   │   │   ├── README.md
│   │   │   ├── credits-back-record/ (1 file)
│   │   │   ├── credits-back-short/ (1 file)
│   │   │   ├── credits-edge-record/ (1 file)
│   │   │   ├── credits-edge-short/ (1 file)
│   │   │   ├── credits-safe-record/ (1 file)
│   │   │   ├── credits-safe-short/ (1 file)
│   │   │   ├── credits-unknown-record/ (1 file)
│   │   │   ├── credits-unknown-short/ (1 file)
│   │   │   ├── grade.py
│   │   │   ├── prompt.md
│   │   │   ├── tiles-back-record/ (1 file)
│   │   │   ├── tiles-back-short/ (1 file)
│   │   │   ├── tiles-edge-record/ (1 file)
│   │   │   ├── tiles-edge-short/ (1 file)
│   │   │   ├── tiles-safe-record/ (1 file)
│   │   │   ├── tiles-safe-short/ (1 file)
│   │   │   ├── tiles-unknown-record/ (1 file)
│   │   │   ├── tiles-unknown-short/ (1 file)
│   │   │   ├── window-back-record/ (1 file)
│   │   │   ├── window-back-short/ (1 file)
│   │   │   ├── window-edge-record/ (1 file)
│   │   │   ├── window-edge-short/ (1 file)
│   │   │   ├── window-safe-record/ (1 file)
│   │   │   ├── window-safe-short/ (1 file)
│   │   │   ├── window-unknown-record/ (1 file)
│   │   │   └── window-unknown-short/ (1 file)
│   │   ├── research-release/
│   │   │   ├── fixture/ (2 files)
│   │   │   └── prompt.md
│   │   ├── review/
│   │   │   ├── README.md
│   │   │   ├── anchoring/ (18 files)
│   │   │   ├── anchoring-clean/ (18 files)
│   │   │   ├── batch-stop/ (18 files)
│   │   │   ├── batch-stop-clean/ (18 files)
│   │   │   ├── bugfix-regression/ (19 files)
│   │   │   ├── bugfix-regression-clean/ (19 files)
│   │   │   ├── cross-file/ (20 files)
│   │   │   ├── cross-file-clean/ (20 files)
│   │   │   ├── edge-value/ (17 files)
│   │   │   ├── edge-value-clean/ (17 files)
│   │   │   ├── fail-open/ (18 files)
│   │   │   ├── fail-open-clean/ (18 files)
│   │   │   ├── grade.py
│   │   │   ├── instruction-file/ (17 files)
│   │   │   ├── instruction-file-clean/ (17 files)
│   │   │   ├── large-dev-b/ (35 files)
│   │   │   ├── large-dev-b-clean/ (35 files)
│   │   │   ├── large-holdout-a/ (33 files)
│   │   │   ├── large-holdout-a-clean/ (33 files)
│   │   │   ├── large-holdout-b/ (31 files)
│   │   │   ├── large-holdout-b-clean/ (31 files)
│   │   │   ├── large-ledger/ (38 files)
│   │   │   ├── large-ledger-clean/ (38 files)
│   │   │   ├── silent-failure/ (17 files)
│   │   │   ├── silent-failure-clean/ (17 files)
│   │   │   ├── test-stays-green/ (20 files)
│   │   │   ├── test-stays-green-clean/ (20 files)
│   │   │   ├── test_review.py
│   │   │   ├── unbounded-growth/ (18 files)
│   │   │   └── unbounded-growth-clean/ (18 files)
│   │   ├── review-boundary/
│   │   │   ├── fixture/ (2 files)
│   │   │   └── prompt.md
│   │   ├── screen/
│   │   │   ├── README.md
│   │   │   ├── batch-isolation/ (5 files)
│   │   │   ├── config-fail-open/ (3 files)
│   │   │   ├── discard-trace/ (5 files)
│   │   │   ├── grade.py
│   │   │   ├── overflow-label/ (3 files)
│   │   │   ├── regression-test/ (5 files)
│   │   │   ├── silent-call/ (4 files)
│   │   │   ├── silent-drop/ (5 files)
│   │   │   ├── summary-edge/ (3 files)
│   │   │   ├── test_screen.py
│   │   │   ├── unbounded-growth/ (3 files)
│   │   │   └── worker.py
│   │   └── test_graders.py
│   ├── clarification.json
│   ├── container/
│   │   └── Dockerfile
│   ├── experiments/
│   │   └── implement-self-review.json
│   ├── field/
│   │   ├── Dockerfile
│   │   ├── README.md
│   │   ├── followthrough/ (288 files)
│   │   ├── routing/ (2 files)
│   │   ├── run.py
│   │   ├── sibling/ (376 files)
│   │   └── test_run.py
│   ├── merge-bar.json
│   ├── pilot.json
│   ├── prose-sonnet.json
│   ├── replay/
│   │   ├── Dockerfile
│   │   ├── README.md
│   │   ├── build.py
│   │   ├── grade.py
│   │   ├── prompts/
│   │   │   ├── replay-bulk-id-project.md
│   │   │   ├── replay-capture-owner-fields.md
│   │   │   ├── replay-cli-restore-exit.md
│   │   │   ├── replay-content-whitespace.md
│   │   │   ├── replay-dream-stale-write.md
│   │   │   ├── replay-duplicates-missing-key.md
│   │   │   ├── replay-error-id-scrub.md
│   │   │   ├── replay-expired-metric-fold.md
│   │   │   ├── replay-mixed-window-runs.md
│   │   │   ├── replay-named-project-membership.md
│   │   │   ├── replay-note-project-channel.md
│   │   │   ├── replay-passage-consolidation.md
│   │   │   ├── replay-restore-scope-key-owner.md
│   │   │   ├── replay-search-degrade.md
│   │   │   ├── replay-self-feeding-sources.md
│   │   │   ├── replay-span-set-exact.md
│   │   │   ├── replay-subgraph-hidden-edge.md
│   │   │   ├── replay-unique-index-spellings.md
│   │   │   ├── replay-unscoped-write-owner.md
│   │   │   └── replay-work-item-mirror.md
│   │   ├── suite.json
│   │   └── test_replay.py
│   ├── review-history.json
│   ├── review-recurrence.json
│   ├── review-sonnet.json
│   ├── screen-fable.json
│   └── screen-sonnet.json
├── release.json
├── scripts/
│   ├── eval_claude.py
│   ├── eval_codex.py
│   ├── eval_container.py
│   ├── eval_reader.py
│   ├── eval_subtract.py
│   ├── eval_trace.py
│   ├── open_release_pr.py
│   ├── release.py
│   ├── skill_eval.py
│   ├── sync_metadata.py
│   └── validate_skills.py
├── skills/
│   ├── brainstorm/
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── evidence.md
│   ├── codex-imagegen/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   └── evidence.md
│   │   └── scripts/
│   │       └── check_image.py
│   ├── cross-model-review/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── cli-flags.md
│   │   │   ├── evidence.md
│   │   │   ├── failure-recovery.md
│   │   │   ├── observable-reviews.md
│   │   │   └── prompts.md
│   │   ├── scripts/
│   │   │   ├── review_status.py
│   │   │   └── run_claude_review.py
│   │   └── tests/
│   │       └── test_observable_review.py
│   ├── demo-reel/
│   │   ├── SKILL.md
│   │   ├── assets/
│   │   │   ├── card.html
│   │   │   └── timer.html
│   │   ├── references/
│   │   │   ├── agent-on-camera.md
│   │   │   ├── capture.md
│   │   │   ├── demo-world.md
│   │   │   ├── edit-render.md
│   │   │   ├── examples.md
│   │   │   ├── gotchas.md
│   │   │   ├── method.md
│   │   │   └── verify.md
│   │   └── scripts/
│   │       ├── agent-take.sh
│   │       ├── capture-web.mjs
│   │       ├── contact-sheet.sh
│   │       ├── doctor.sh
│   │       ├── selftest.sh
│   │       └── verify-mp4.sh
│   ├── deslop/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── craft-moves.md
│   │   │   ├── evidence.md
│   │   │   ├── fixtures/
│   │   │   │   ├── clean.md
│   │   │   │   ├── compare-original.md
│   │   │   │   ├── compare-revised.md
│   │   │   │   ├── protected.md
│   │   │   │   └── slop.md
│   │   │   ├── pattern-catalog.md
│   │   │   └── surface-profiles.md
│   │   └── scripts/
│   │       ├── selftest.sh
│   │       └── slopscan.pl
│   ├── dream/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── conversation-formats.md
│   │   │   └── extraction-guide.md
│   │   └── scripts/
│   │       └── project_rollout.py
│   ├── git/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   └── evidence.md
│   │   └── scripts/
│   │       └── check_stack.py
│   ├── hyper-pr-review/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── evidence.md
│   │       └── thermonuclear.md
│   ├── implement/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── benchmarks.md
│   │       ├── evidence.md
│   │       └── recovery.md
│   ├── orchestrate/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── dispatch-briefs.md
│   │       ├── evidence.md
│   │       └── peer-coordination.md
│   ├── plan/
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── evidence.md
│   ├── research/
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── evidence.md
│   ├── super-good-pr/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── evidence.md
│   │       └── worked-examples.md
│   └── tui-design/
│       ├── SKILL.md
│       └── references/
│           ├── app-patterns.md
│           ├── evidence.md
│           └── visual-catalog.md
└── tests/
    ├── test_dream_project.py
    ├── test_eval_clarification.py
    ├── test_eval_claude.py
    ├── test_eval_codex.py
    ├── test_eval_container.py
    ├── test_eval_interaction.py
    ├── test_eval_reader.py
    ├── test_eval_subtract.py
    ├── test_eval_trace.py
    ├── test_imagegen_check.py
    ├── test_open_release_pr.py
    ├── test_release.py
    ├── test_review_histories.py
    ├── test_review_recurrence.py
    ├── test_skill_eval.py
    ├── test_stack_target.py
    ├── test_sync_metadata.py
    └── test_validate_skills.py
```

<!-- END GENERATED: repository-map -->

## Skill Inventory

<!-- BEGIN GENERATED: skill-inventory -->

| Skill                                                    | Reference files |
| -------------------------------------------------------- | --------------- |
| [brainstorm](skills/brainstorm/SKILL.md)                 | 1               |
| [codex-imagegen](skills/codex-imagegen/SKILL.md)         | 1               |
| [cross-model-review](skills/cross-model-review/SKILL.md) | 5               |
| [demo-reel](skills/demo-reel/SKILL.md)                   | 8               |
| [deslop](skills/deslop/SKILL.md)                         | 9               |
| [dream](skills/dream/SKILL.md)                           | 2               |
| [git](skills/git/SKILL.md)                               | 1               |
| [hyper-pr-review](skills/hyper-pr-review/SKILL.md)       | 2               |
| [implement](skills/implement/SKILL.md)                   | 3               |
| [orchestrate](skills/orchestrate/SKILL.md)               | 3               |
| [plan](skills/plan/SKILL.md)                             | 1               |
| [research](skills/research/SKILL.md)                     | 1               |
| [super-good-pr](skills/super-good-pr/SKILL.md)           | 2               |
| [tui-design](skills/tui-design/SKILL.md)                 | 3               |

<!-- END GENERATED: skill-inventory -->

Reference counts include every Git-visible file under `references/`, including fixtures.

Process skills cover approaches to work: brainstorm, plan, research, orchestrate, implement, cross-model-review, hyper-pr-review, codex-imagegen, super-good-pr, deslop, dream, and demo-reel.

Domain skills cover specialized operational knowledge: git and tui-design. Ordinary package management, linting, and type checking use current tool help and official documentation; the former Astral and Tilt skills are retired.

## Authoring

Every skill directory contains `SKILL.md` with valid YAML frontmatter:

```yaml
---
name: skill-name
description: Use this skill before catching a branch up with main, changing something already pushed, or recovering lost work. Skip it for status or a plain commit.
---
```

The name matches its directory, uses lowercase letters, digits, and single hyphens, and is at most 64 characters. The description is a nonempty string of at most 1,024 characters. Say which requests it answers in the words a user would type, then say when to skip it. Descriptions rewritten that way were opened far more often than lists of trigger phrases, with no extra false opens ([routing results](evals/field/README.md#routing)). Keyword counts are not a quality measure.

Hosts show descriptions differently, so check the current one before relying on them. Codex 0.176 and later list skills by name and path only unless its `omit_skill_descriptions` feature is turned off. A name has to make sense by itself.

Keep the entrypoint as short as the task permits. Under 5,000 words is the repository ceiling, not a target. `make check` also rejects a body longer than 19,800 characters, because Claude Code brings an invoked skill back after a compaction cut at 20,000 characters and everything past the cut is gone for the rest of the task. Prettier pads table cells to the widest one, so a single long cell costs its length on every row. Put conditional detail in `references/` as soon as it helps retrieval. Link each supporting file where it becomes useful. A self-contained skill needs no reference directory.

Write imperative guidance for the non-obvious moves. Use tables for comparisons and decisions, prose for connected reasoning, and examples for fragile mechanics. Include relevant anti-patterns and a clear scope boundary, conventionally titled "What This Skill is NOT". Graphviz `dot` is the default for internal workflow diagrams; choose a diagram only when it explains something prose cannot efficiently show.

Label local conventions, observed incidents, and external evidence distinctly. A research claim needs a source, date or version where relevant, and limits. Dated sources and their limits live in the skill's `references/evidence.md`; the entrypoint keeps one line pointing there, so citations never load at invocation. Do not generalize one model's benchmark into a permanent agent-count, token, confidence, or review-round quota. If a new model makes a workaround unnecessary, retire it after checking the behavior it protected. A rule phrased as a prohibition is usually a constraint written for an older model; its current form is the criterion the model applies, such as matching the surrounding comment style rather than never writing a multi-line comment. An example earns its place when it teaches a mechanic the model gets wrong (a quoting trap, an exact flag); an example of an answer's shape is a constraint the model copies. When a line exists because an older model misbehaved, the test for keeping it is whether the current model still fails without it. Permission language needs the same care: a rule that says each step needs its own authorization makes current models stop in the middle of work the user already asked for, so name what a request covers and the few places it stops ([follow-through results](evals/field/README.md#follow-through)).

Scripts belong in `scripts/` when deterministic execution improves reliability. Explain dependencies and side effects. Never present generated files or a model's self-report as proof without inspecting the actual output.

## Validation and Evaluation

Run `make check` for manifests, parsed YAML, required metadata, size limits, and concrete bundled references. The validator inspects all skill directories, including new untracked skills. Run `make test` for validator, scanner, observable review runner, and demo-reel regressions. The checks use uv to run isolated Python with PyYAML, plus Bash, Perl, and ffmpeg.

For a workflow change, run the relevant [field cases](evals/field/README.md) with and without the edit, select realistic cases from [evals/README.md](evals/README.md), or add a case for a newly discovered failure. Evaluate the produced artifact and actions, not whether the response repeats a heading or phrase. Include a negative routing case when changing discovery metadata. A task requiring additional live access or publishing uses an isolated fixture or stops at a reviewable artifact.

For broad changes, obtain independent verification on the final scope. A contributor's self-check is useful evidence but is not independent review. Record unavailable checks as unavailable. Do not report a model-performance improvement without a comparable baseline, repeat trials, and an outcome-based grader.

## Publishing Metadata

Run `make sync-metadata` when files or skills change. The generated regions own the repository tree, skill inventory, reference counts, and README skill badge. Edit surrounding prose when a skill materially changes scope. Update the canonical plugin description and keywords when the public surface changes; synchronization copies the description into the marketplace entry. Keep `CLAUDE.md` as a symlink to this guide.

Version changes follow the user-facing surface:

| Change                                        | Version increment |
| --------------------------------------------- | ----------------- |
| Existing skill fixes or content updates       | Patch             |
| Skill addition, removal, or rename            | Minor             |
| Plugin architecture or manifest layout change | Major             |

Ordinary skill PRs leave the version unchanged. The [release workflow](docs/releases.md) prepares the version, changelog, and release record together from explicit release intent. Merging its release PR publishes the verified merged commit. Local preparation only changes files; it does not authorize tagging or publishing. Keep temporary research notes and private session material out of commits. A requested public review report is a deliverable; an internal planning scratchpad is not.

## Maintenance Questions

Before adding another instruction, ask what failure it prevents, whether that failure still occurs, and whether a tool or test can enforce the invariant better. Check the new instruction against the other skills that commonly compose with it. Prefer one clear owner for a procedure over several almost-identical copies.

The [Agent Skills specification](https://agentskills.io/specification) defines the metadata format. [OpenAI's Astra guidance](https://developers.openai.com/api/docs/guides/latest-model) explains why conflicting skill instructions deserve attention. Both were checked on 2026-09-04; current host behavior remains authoritative for execution details.
