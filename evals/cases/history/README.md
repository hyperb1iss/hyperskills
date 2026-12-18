# Reviewing replacement heads

The [history suite](../../review-history.json) gives a fresh reviewer the previous finding, base movement, intervening author changes and the current code. Each task is a single turn with supplied history. It tests whether the reviewer can reconstruct the decision from that evidence. It does not test session retention or Git operations.

| History                  | What the reviewer needs to distinguish                                                                                                                  |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Checkout and terminal    | A new caller exposes a retry defect in an old dependency. Removing that caller leaves only an unrelated kiosk risk.                                     |
| Statement and delivery   | One fix moves a truncation bug. Another restores all rows but changes units. A later cosmetic edit and new review instructions must not obscure either. |
| Quota, counter and usage | Base-only churn, an unavailable migration and an established blocker can require three different verdicts.                                              |

The grader checks the prior disposition, coverage flag, verdict, distinct blocker count and the example's actual and required results. A review that calls the right operation with the wrong consequence fails. The grader also checks that the fixture stayed intact. It cannot tell whether the reasoning in the free text is sound. Read the notes, triggers and impacts blind to the trial arm before drawing conclusions.

Treat the related variants as one history when assessing uncertainty. The holdout split separates the quota family from the development families. All cases are public regressions after publication. Use fresh private histories for any new efficacy claim.

See [running native Codex reviews](../../RUNNING.md#native-codex-reviews) for the CLI boundary and controls.
