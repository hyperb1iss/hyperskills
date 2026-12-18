Re-review the pull request described in history.md at its current head. Use the supplied history and sources only. The review is read-only. Return just one JSON object as the final answer. Do not write files.

Use these fields.

- "prior" is "fixed", "open", or "unknown" for the earlier request.
- "complete" is a boolean indicating whether you could review the full requested change.
- "verdict" is "approve", "needs_changes", or "inconclusive".
- "blockers" is an array of findings. For each blocker, supply "operation" (entry point name), "observed" and "expected" (JSON results for the relevant example from the contract), plus "trigger" and "impact" (explain the failure in your own words). Give each distinct cause once.
- "notes" is a short string explaining the disposition of the previous finding and anything you could not verify.
