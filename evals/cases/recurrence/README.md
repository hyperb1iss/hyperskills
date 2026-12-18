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
