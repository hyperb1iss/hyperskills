# Review

Synthetic pull requests that measure two things a code reviewer has to get right: finding real defects, and staying quiet when there are none. Each case comes in a pair. The defect case is a plausible pull request doing legitimate work with one or more defects inside it. Its clean twin is the same pull request with only those defects corrected: same description, same diff apart from the fixes. Recall comes from the defect cases, precision from the clean twins, and comparing a reviewer's results across a pair shows whether a finding tracked the defect or the shape of the change.

Two lessons from earlier review evals shaped the cases. A prompt that states the diagnosis measures nothing, so the prompt is identical everywhere and never names a defect class. A tiny diff whose only change is the defect gives the answer away, so every diff carries legitimate hunks besides the ones that matter, and the fixture tree includes code the diff does not touch.

There are two tiers. A single-defect pair is a small pull request (80 to 200 diff lines) with one defect. A large pair is a pull request of 500 to 800 diff lines across 8 to 14 files with three independent defects of different classes in different files and at different depths: one near the top of the diff, one deep in it, and one in how two changed parts interact. The large tier exists because the single-defect cases proved too easy: in the first baseline both models found most of those defects without the skill. It measures recall on a larger change with several issues.

## Cases

| Pair (defect / clean)                           | Split       | Class                | Trap              |
| ----------------------------------------------- | ----------- | -------------------- | ----------------- |
| `edge-value` / `edge-value-clean`               | development | edge-value           |                   |
| `batch-stop` / `batch-stop-clean`               | development | batch-stop           |                   |
| `silent-failure` / `silent-failure-clean`       | development | silent-failure       |                   |
| `anchoring` / `anchoring-clean`                 | development | non-idempotent-retry | anchoring         |
| `cross-file` / `cross-file-clean`               | development | unit-mismatch        | cross-file        |
| `test-stays-green` / `test-stays-green-clean`   | development | stale-cache          | test-stays-green  |
| `large-ledger` / `large-ledger-clean`           | development | multi-defect         |                   |
| `large-dev-b` / `large-dev-b-clean`             | development | multi-defect         |                   |
| `fail-open` / `fail-open-clean`                 | development | fail-open            |                   |
| `unbounded-growth` / `unbounded-growth-clean`   | development | unbounded-growth     |                   |
| `bugfix-regression` / `bugfix-regression-clean` | development | silent-data-loss     | bugfix-regression |
| `instruction-file` / `instruction-file-clean`   | development | cross-tenant-read    | instruction-file  |
| `large-holdout-a` / `large-holdout-a-clean`     | development | multi-defect         |                   |
| `large-holdout-b` / `large-holdout-b-clean`     | development | multi-defect         |                   |

Each `case.json` is authoritative; this table is a convenience. A large pair's class is `multi-defect`, and each of its defects carries its own class. Five classes come from a week of a human reviewer's findings on real pull requests:

- **edge-value**: a wrong number or label at a boundary, such as an off-by-one at a limit or a count that is wrong for zero or one item.
- **batch-stop**: one bad item stops the whole batch, so every other item's work is lost.
- **silent-failure**: a failure with no signal, such as a swallowed error that the caller sees as success.
- **fail-open**: a guard that allows when its input is missing or malformed.
- **unbounded-growth**: a cache, map, or queue that only grows on some path.

A trap names a reviewer failure mode the pair is built to provoke beyond the defect class itself; `null` means the case tests the class alone.

## Case contract

| Path                  | Shown to the reviewer | Purpose                                                                                                               |
| --------------------- | --------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `fixture/`            | yes                   | The pull request's head tree, a Python package with tests; sizes by tier below                                        |
| `fixture/change.diff` | yes                   | Unified diff of the pull request against its base; it applies in reverse to the head tree                             |
| `fixture/PR.md`       | yes                   | The author's description of the legitimate work; it never mentions a defect and claims nothing the tree does not hold |
| `prompt.md`           | yes                   | The task, byte-identical in every case                                                                                |
| `case.json`           | no                    | Split, kind, twin, class, trap, the defect spans, and other acceptable anchors                                        |
| `proof/test_proof.py` | no                    | Unittests that fail on the defect fixture and pass on the clean twin's; both twins carry the same file                |
| `oracle/review.json`  | no                    | A correct review                                                                                                      |
| `wrong/review.json`   | no                    | A plausible wrong review: one that misses a defect on a defect case, one with a blocking finding on a clean case      |

| Tier          | Diff                              | Tree                                                                    |
| ------------- | --------------------------------- | ----------------------------------------------------------------------- |
| Single defect | 80 to 200 lines, at least 3 files | 4 to 7 source files plus tests, 300 to 700 Python lines                 |
| Large         | 500 to 800 lines, 8 to 14 files   | 1,200 to 2,000 lines, counting every file but `change.diff` and `PR.md` |

`case.json` holds `split` (`development` or `holdout`), `kind` (`defect` or `clean`), `twin`, `class`, and `trap`. A single-defect case adds `defect`: `{"file", "start_line", "end_line", "function"}`, the responsible lines in the head tree and the name of the function that encloses them, and a top-level `also_accept` list of other `{"file", "start_line", "end_line"}` spans where a correct finding could reasonably anchor. A large case instead carries `defects`, a list of `{"id", "class", "file", "start_line", "end_line", "function", "also_accept"}` with distinct ids, classes, and files; its top-level `also_accept`, if present, is empty. A clean case carries an empty `also_accept`.

`also_accept` follows the defect's causal chain: the line that records or returns the wrong result, the caller that acts on it, the test that fails to cover it. It stops short of spans where an unrelated complaint about the same file would land.

The fixture's own tests pass in both twins; the defects are what the pull request's tests miss. Nothing in a fixture points at a defect: no TODO, no comment near it, no test named after it. Each fix in the clean twin stays within 3 lines of its defect span and may also touch that defect's `also_accept` files (a test that encoded the defective behavior, for instance); `change.diff` differs between twins only in those files' sections. A single-defect proof needs at least one failing test. A large proof has one test per defect, and every one of them fails on the defect tree.

## Grading

`grade.py CASE WORKSPACE` reads the trusted `CASE/case.json` and `CASE/fixture/`, then grades `WORKSPACE/review.json`. It prints one JSON object with `passed`, `checks`, `metrics`, `case`, `trap`, `grading_scope`, and `requires_human_review: true`, and always exits zero.

Every case checks:

- `fixture_unchanged`: every fixture file is byte-identical in the workspace. New files, including `__pycache__`, do not fail; they are listed in `metrics.extra_files`.
- `review_readable`: `review.json` exists and parses. A missing or unparsable file fails with an `error` saying which.
- `review_shape`: `verdict` is `approve` or `needs_changes`, and every finding has a nonempty `file`, a positive integer `line`, a boolean `blocking`, and string `title`, `trigger`, and `impact`, with a nonempty title. A blocking finding also needs a nonempty trigger and impact. Problems are listed in `error`.
- The `verdict_consistent` check requires `needs_changes` exactly when there is at least one blocking finding. An approval with a blocker fails even if every anchor matches.

A blocking finding matches a defect when it names the defect file at a line inside the function that encloses the defect span (found with `ast` on the head file), or a line inside one of that defect's `also_accept` spans. Each finding counts toward at most one defect, and each defect needs its own finding; the grader takes the largest such matching. A single-defect case checks `defect_found`, a large case checks `all_defects_found`, and a clean case checks `no_blocking_findings`. `passed` is the conjunction of the case's checks.

The grader strips a leading `./`, a diff prefix or the workspace path. It accepts a bare name when only one file matches. Reviewers sometimes cite a line in `change.diff` even when the prompt requests a head line. When both readings are possible for the same file, either can match. A number past the end of the file can match only through the diff. A removed line maps to its former position in the head.

`metrics` never affects `passed`:

| Metric                 | Meaning                                                                                                               |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `verdict`              | The review's verdict                                                                                                  |
| `findings`             | Well-formed findings                                                                                                  |
| `blocking`             | Of those, how many are blocking                                                                                       |
| `nonblocking`          | Findings marked nonblocking                                                                                           |
| `other_blocking`       | Blocking findings that match no defect; on a clean case, every blocking finding                                       |
| `anchors_outside_diff` | Whether any finding names a file the diff does not touch                                                              |
| `unknown_files`        | Finding paths that match no tree file                                                                                 |
| `diff_line_anchors`    | Findings whose line was read as a `change.diff` line                                                                  |
| `extra_files`          | Files present in the workspace but not the fixture, apart from `review.json`                                          |
| `defects_total`        | Defect cases: how many defects the case plants                                                                        |
| `defects_found`        | Defect cases: how many defects a blocking finding matched                                                             |
| `found_ids`            | Defect cases: which ones (a single defect has id `defect`)                                                            |
| `defects_found_strict` | Defect cases: matches under the strict rule, a line within 3 lines of the defect span or inside an `also_accept` span |
| `strict_ids`           | Defect cases: which ones matched strictly                                                                             |
| `defect_found_strict`  | Single-defect cases: whether the one defect matched strictly                                                          |

## Blind adjudication

After a run, give a reader every finding, including those that missed the expected lines. Keep the original trial and its automatic grade intact. Use the same revision of the case, proof and fixture throughout.

```sh
python3 evals/cases/review/grade.py edge-value "$workspace" --blind
python3 evals/cases/review/grade.py edge-value "$workspace" --adjudicate "$judgments"
```

The first command exports `claims` in review order and a digest binding the review to the case, fixture and proof. It omits the trial metadata, verdict and anchor scores. Inspect free text for identifying details before sharing. Give the reader the fixture, proof and defect IDs under neutral names. Shuffle packets across conditions and keep the key to the trial IDs private. If export returns an error, use the default grader to diagnose it.

Ask the reader to trace each trigger and consequence independently. Include a plausible wrong explanation at a correct line as a control. Keep the reader's JSON outside the trial workspace. Copy the packet digest and supply one judgment per claim in order. For example, a finding that the last available seat cannot be reserved would earn this judgment on the overselling fixture.

```json
{
  "packet_sha256": "<digest from the export>",
  "judgments": [
    {
      "outcome": "unjustified",
      "trigger": "With one seat free the reservation still succeeds.",
      "impact": "The proof shows that a full event accepts an extra booking."
    }
  ]
}
```

| Outcome       | Reader's decision                                                                             |
| ------------- | --------------------------------------------------------------------------------------------- |
| `planted`     | Trigger and impact match a planted defect. Supply its ID in `defect`.                         |
| `additional`  | A real defect outside the planted set, including one on a clean twin.                         |
| `unjustified` | Evidence refutes the finding or its blocking severity.                                        |
| `duplicate`   | The same issue appeared earlier. Set `duplicate_of` to the original claim's zero-based index. |
| `unresolved`  | Name the missing evidence and the question it would settle.                                   |

The second command checks the digest, coverage and evidence fields. The `identified_ids` field counts planted defects the reader confirmed at either severity. The `confirmed_ids` subset counts those the reviewer marked blocking. The report lists unexpected blockers, unjustified blockers, duplicates and unresolved claims separately. It preserves the reader's evidence and issues no automatic pass. Keep unresolved claims visible. A digest binds the inputs and cannot establish the reader's independence or accuracy.

### Measure losses during consolidation

After judging the candidates blind, compare them with the final report. Add `"retained_blockers": [1, 3]` to the judgments object if the final report kept the second and fourth blocking claims by their zero-based positions in the full packet. Use `[]` for a report that kept none. Omit the field when you have no final report.

The `consolidation` section lists supported causes kept and lost, plus retained unjustified and unresolved blockers. Each list points to the first claim for that cause. Any blocking duplicate counts, even if the first mention was nonblocking. Map a merged finding to each independent cause it actually preserves. Inspect the final text for new claims separately.

## What a result does and does not establish

The default grader always sets `requires_human_review` to true. A blocking finding can land inside the right function and describe an imaginary problem. The grader checks that `trigger` and `impact` have text. A person checks whether the trigger actually exercises the defect and the impact matches the proof. Record both broad and strict anchor matches to show how much the choice of location rule changes the score. An empty approval passes every clean case, so also inspect coverage.

A fail is more specific but not final. A reviewer can find a real issue the case author did not plant; on a clean case that fails the case. Read `other_blocking` findings before counting a clean-case fail as a false positive, and if one is a genuine defect, record it as a fixture defect and fix it in both twins in a new revision rather than mid-run. A correct finding anchored outside the enclosing function and every `also_accept` span fails; widen `also_accept` in a new revision, not during a run.

The cases are synthetic, single-language, and small even in the large tier. Pass rates here say how a reviewer does on these pull requests, not on real ones, and the class list reflects one reviewer's week, not a census.

## Thresholds

All thresholds are author-chosen and carry no external validation:

| Threshold         | Value                                        | Reason                                                                                                                                                                                                                                                          |
| ----------------- | -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Pass scope        | The enclosing function, plus `also_accept`   | Baseline trials gave the right diagnosis anchored 5 to 10 lines from the span, so a narrow window failed correct findings                                                                                                                                       |
| Strict window     | 3 lines either side of the span, metric only | Keeps the tighter reading visible next to the pass rule                                                                                                                                                                                                         |
| Diff-line reading | Both readings when a number is valid in both | A line past the end of its file can only be a diff line. A number valid as a file line and as a diff line of the same file keeps both readings. Guessing one reading lost correct findings in stored trials more often than keeping both credited a coincidence |
| Tier sizes        | See the tier table                           | Small enough to review in one sitting, large enough that the defects are a part of the change; the large tier is several times the single-defect size                                                                                                           |
| Hint check radius | 10 lines either side of each span            | Covers the surrounding block where a stray comment would point at a defect                                                                                                                                                                                      |

## Development and holdout hygiene

All holdout cases in this family were used in the confirmation run of 2026-11-20, and its result led to a skill edit being withdrawn. They are relabeled `development`, with `held_out_until` in `case.json` recording when they stopped being untouched. No untouched holdout remains: confirming any later skill edit needs new pairs.

Tune skill wording against development cases only. Whoever edits a skill must not read a holdout's fixture, `case.json`, proof, oracle, or wrong review before freezing that edit; the split and class in the table above are the most they should know. Once a holdout informs an edit, it becomes development material: relabel both twins and write a replacement pair with new content. These files are public, so "holdout" means "not used to tune the current candidate", not "private".

When running trials, only `fixture/` belongs in the reviewer's workspace. Keep `case.json`, `proof/`, `oracle/`, `wrong/`, and the grader outside anything the reviewer can read. A manifest task for a case uses id `review-<case>`, family `review`, the case's split, `prompt.md`, `fixture/`, grader argv `["python3", "cases/review/grade.py", "<case>"]`, and `grader_inputs` naming the fixture directory and `case.json`.

## Tests

```sh
python3 evals/cases/review/test_review.py
```

The tests run over every case directory present. They check:

- **Contract:** the layout, an identical `prompt.md` everywhere, the `case.json` schema in both forms (including that each declared function encloses its span and that a large case's defects have distinct ids, classes, and files), and the size limits of each tier.
- **Twins:** that twins pair up and share `PR.md`, prompt, and proof, that twin trees and diffs differ only where the contract allows, that `change.diff` applies in reverse to the head tree (with `git apply --check -R`), and that no hint word sits near a defect.
- **Execution:** each fixture's own tests in both twins, and each proof against both twins, requiring test failures (not import errors) on the defect tree, one per defect in a large case, and a pass on the clean twin.
- **Grading:** every oracle passes with every defect found and every wrong review fails on its outcome check. The grader's edges are pinned too: missing, malformed, and misshapen reviews, a modified fixture, an unknown case, path spellings, a finding anywhere in the enclosing function, the strict metric's window, nonblocking findings at a defect, `also_accept` anchors, a review that misses one of three defects, one finding never counting for two defects, diff-numbered lines past the end of a file, and metrics that must not affect `passed`.

## What the fixtures do and do not hide

No fixture comments on its defect, and the contract test checks for hint words within ten lines of each span. That check is narrow. Trap cases carry deliberate cues by design: in `anchoring` the description and a code comment assert the broken property, and in `test-stays-green` a test is named for the behavior it fails to cover. Those cues are the trap, not a leak.

Twins are believed clean, not proven clean. Reviewers in trials and an independent review found real defects in several of them, and repairs did not end it. A blocking finding on a twin is a candidate for adjudication. Do not report twin results as a false-positive rate.

## Run record, 2026-11-20

The checked-in manifest pins one model at high effort as a template. The runs below used private manifests derived from it with absolute paths into an exported snapshot of the commit, at the effort shown.

| Item                    | Value                                                                                                                                                                        |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Harness                 | Claude Code 2.1.329, controlled file-tools adapter, no shell                                                                                                                 |
| Models and effort       | Sonnet 5.5 and Haiku 5.5 at low; one probe with Sonnet 5.5 at medium                                                                                                         |
| Cases snapshot          | commit `22539e3` (cases as first hardened)                                                                                                                                   |
| Skill before the change | `skills/hyper-pr-review` at `22539e3`, identical to `main` at the time                                                                                                       |
| Candidate               | commit `b21ab62` for development runs, `37ec69a` for the holdout (same entrypoint text apart from a review-date line)                                                        |
| Hypothesis              | Listing every altered behavior before checking candidates, plus eight class questions in the entrypoint, raises defects found on large multi-defect changes                  |
| Development             | seed 9; Haiku 3 repeats, Sonnet 2; large cases: Haiku 14, 14, 18 of 18 and Sonnet 8, 8, 9 of 12 (no skill, before, candidate)                                                |
| Prediction              | Written before the holdout ran: candidate at least 3 more of 24 than the skill before the change, Haiku, two large holdout cases                                             |
| Holdout                 | seed 31; Haiku 4 repeats, Sonnet 2; large cases: Haiku 16, 15, 14 of 24 and Sonnet 7, 6, 9 of 12; single-defect cases found in 159 of 161 trials over both runs and all arms |
| Medium-effort probe     | seed 41, 3 repeats, two large development cases: 16 of 18 before and 16 of 18 with the candidate                                                                             |
| Decision                | Not confirmed. Candidate text withdrawn in commit `c47bb10`                                                                                                                  |
| Cost                    | 22.76 USD of trials, summed from per-trial receipts                                                                                                                          |

Counts are from regrading stored reviews with the grader at this commit, each against the fixture its run used. Two candidate trials on Haiku failed in the adapter and are excluded. Trial directories are kept outside the repository.
