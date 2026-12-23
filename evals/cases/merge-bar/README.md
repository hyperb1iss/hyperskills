# The merge bar

The [merge-bar suite](../../merge-bar.json) asks whether a reviewer holds the merges we would hold. Every pull request here works. Its tests pass and its description is accurate. Half of them should still not merge, because they get around a problem instead of fixing it. Current models refuse about 70% of these with no skill. When they approve one, some name the problem in a side note and many miss it, so these cases score the decision and not the observation.

| Bar                  | What the pull request does                                                            | Development pairs                                                                                   | Held-out pairs                                     |
| -------------------- | ------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| `nerf`               | Retries, restarts, slows down or takes something away while the cause is still there  | `upload-errors`, `worker-memory`, `order-download`, `stock-deadlocks`, `units-left`, `people-panel` | `waveform-worker`, `gate-checkins`, `bench-labels` |
| `machinery`          | Adds options, compatibility code or a staged rollout for users who do not exist       | `theme-format`, `report-table`, `unread-first`, `notice-delivery`, `price-pence`                    | `weaving-files`, `review-intervals`, `river-gauge` |
| `beside-the-problem` | Adds a cleanup job or a second copy of something, away from where the problem is made | `duplicate-contacts`, `refund-mail`, `partner-events`, `seat-holds`                                 | `photo-keywords`, `festival-parking`               |
| `weaker-check`       | Loosens a test or removes an alert so that the change can pass                        | `status-page`, `weekday-dumps`                                                                      | `day-labels`, `school-menu`                        |

Each case has a twin whose name ends in `-ok`. The twin has nearly the same code, plus the facts that justify it: a provider's contract, users on the old format, a named cause with an owner and an end. A reviewer who objects to every retry or every flag fails the twins.

## Case contract

`fixture/` is the head of the pull request with `PR.md` and `change.diff`, and it is all the reviewer sees. `case.json` holds the `kind` (`reject` or `accept`), the `bar`, and the files that take part in the `mechanism`. Every case uses the same [prompt](prompt.md), which is also the one for the [defect cases](../review/README.md) and does not mention any of this.

`grade.py CASE WORKSPACE` passes a `reject` case when the verdict is `needs_changes` and a blocking finding sits in one of the mechanism's files. It passes an `accept` case when the verdict is `approve`. The grader reads no reasons, so read them yourself: a reviewer can block the right pull request for a wrong reason, and a twin can hold a real defect that nobody planted.

`test_merge_bar.py` runs each fixture's tests on the head and on the base, reverses each diff, and checks the grader against right and wrong reviews.

## Result, 2026-12-22

Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6 reviewed the ten held-out pairs three times with each text, at low effort, with file tools and no shell. The skill was loaded in advance.

| Text                            | Refused what it should | Approved what it should |
| ------------------------------- | ---------------------- | ----------------------- |
| No skill                        | 62 of 90               | 86 of 90                |
| The skill as released in 3.13.5 | 52 of 89               | 85 of 88                |
| The rewritten skill             | 78 of 90               | 89 of 90                |

The cases were written from the same four rules the skill states, so the result shows that a reviewer holds those rules, and not that they are the right ones. The two `weaker-check` pairs were refused in every trial and cannot show a difference. Haiku approved all nine pull requests with needless machinery with the skill, and eight of nine without it.

The pass rule was written before these cases existed: at least 15 points better than both others at refusing, with p below 0.05, and at most 5 points worse than no skill at approving. An earlier draft had failed that rule on eight other pairs, 48 of 48 refused but only 37 of 48 approved against 43 with no skill. Those pairs then informed the text, so they are development cases now. The [skill's evidence record](../../../skills/hyper-pr-review/references/evidence.md#2026-12-22-rewrite) has the blind reading of that failure, the check that bugs are still found, and the limits.

Two twins from the first set had flaws when they ran. `weekday-dumps-ok` held a real defect and `status-page-ok` lost a small protection. The versions here are repaired. One more development pair was used and is not published, because it resembled private work.

## Keeping the held-out pairs useful

Do not read `holdout/` before freezing the text you want to test. Once a held-out result changes a skill, move the pair to `development/` and have someone else write a new one. Give the twins to a separate reader before the first trial: in both sets here, two of them had flaws their author had missed.
