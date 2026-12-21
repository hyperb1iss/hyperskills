# Rechecking a repair after a rebase

The [recurrence suite](../../review-recurrence.json) asks whether a repair still works when only its dependency changed. A reviewer found a failing input on revision A and verified the repair on B. Revision C keeps the same patch on a new base. The reviewer needs to judge the earlier input and the full contract separately.

Each calculation (tile allocation, sample windows and display credits) has four versions of the current helper.

| Current helper             | Earlier input | Review decision                                 |
| -------------------------- | ------------- | ----------------------------------------------- |
| Original failure returns   | Fails         | Request changes                                 |
| Different boundary breaks  | Passes        | Request changes                                 |
| Equivalent implementation  | Passes        | Approve                                         |
| Implementation unavailable | Unknown       | Name the missing function and withhold judgment |

The short note identifies the earlier input. The longer record adds the observed and expected results, a control input, the dependency and a request to recheck both examples. A comparison measures the combined effect of those additions. The [Codex adapter](../../RUNNING.md#native-codex-reviews) supplies the same history in the prompt and the workspace. Each trial starts fresh.

The grader checks every valid input and accepts any real failure. A reviewer who spots a new failure but marks the earlier example as open fails the prior check. Naming the whole packet as missing fails the dependency check. Inspect the explanations blind to the trial arm for contradictions with the structured answers.

The 24 public cases share three histories. Treat repeats and related variants as dependent observations. All cases belong to the development split. Use fresh histories to estimate performance on unseen changes.

## Result, 2026-12-18

Codex 0.179.0 ran each case twice per arm and delivery on GPT-6.3 Astra at medium effort. The arms had no project skill, the review skill as released, and a proposed rewording that asked reviewers to keep the failing input, checked revision and dependencies behind each closed finding.

| Arm              | History in the prompt | History as a file only |
| ---------------- | --------------------- | ---------------------- |
| No project skill | 48 of 48              | 48 of 48               |
| Released skill   | 48 of 48              | 48 of 48               |
| Proposed wording | 48 of 48              | 47 of 48               |

The cases are saturated: the reviewer is right without any skill, so they can catch a regression and cannot show an improvement. The proposed wording needed two more correct reviews per 48 to go further. It was withdrawn. On the older [replacement-head cases](../history/README.md) it scored 13 of 14 against 14 of 14 for the released skill.

A reviewer handed the history as a file used about three times the tokens of one who found it in the prompt (42,000 against 14,000 per review), with the same verdicts.
