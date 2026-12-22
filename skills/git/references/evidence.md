# Evidence and limits

## 2026-09-04 review

Checked on 2026-09-04 against the official [push](https://git-scm.com/docs/git-push), [fetch](https://git-scm.com/docs/git-fetch), [commit](https://git-scm.com/docs/git-commit), and [range-diff](https://git-scm.com/docs/git-range-diff) manuals. Explicit leases protect an inspected remote expectation. Range-diff helps compare patch series; it is not a semantic-equivalence proof or a reliable replacement for tree comparison after squashing. Local branch ownership, worktree layout, and publishing authorization remain repository policy.

## 2026-10-27 review

Moved here from the entrypoint during the library audit so the citations stop loading at invocation; no change to the sources.

## 2026-11-11 review

Anthropic's [Fable 5.2 prompting guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), read 2026-11-11 through the vendor's bundled migration notes, reports that approval rules in a prompt are applied as written, so a rule should name the exact actions it covers; in its testing an unscoped approval rule made the model hold back about half of its routine requests. The force-push row in the anti-pattern table said "only when approved" while the rebase table and the safety rules treat a pinned-lease push to your own branch as routine, so the row now carries the same scope. Vendor testing on simulated tasks, not a measurement of this skill.

## 2026-12-16 review

The stacked-chain row replaced a hand cascade (`--onto` per layer, push bottom-first) with GitHub's native stacks, checked against `gh stack sync --help`, `gh stack merge --help`, and the vendored gh-stack skill from github/gh-stack v0.3.0 on gh 2.106.0. Per that help, `sync` rebases merged parents with `--onto` against the commit GitHub merged and pushes atomically with per-branch leases, and `merge` lands a PR plus every unmerged PR below it in one all-or-nothing operation; the extension's skill states that `gh pr merge` cannot merge a stack. Exit code 9 means stacked PRs are unavailable on the repository; there the squash-merge `--onto` row still applies layer by layer.

## 2026-12-18 review

The installed `gh stack merge --help` gives stack numbers precedence over PR numbers. It describes an interactive selector and says noninteractive execution or `--yes` merges the resolved target without prompting. The fake CLI in `tests/test_stack_target.py` exercises the read-only comparison with merged layers, an unapproved tip and changed heads. It cannot verify the live API, picker or merge queue. Reads and the eventual merge are separate operations.

On Git 2.56.1 two one-line patches to `x.py` changed `print("x")` to `print("a b")` and `print("ab")` respectively. Both yielded the stable patch ID `d99ebe4cfae89febbc966a2e772de756104532ae`. They print different strings.

## 2026-12-21 review

Observed with ten whole-task Git cases run through the installed Claude Code 2.1.354 and Codex 0.179.0 CLIs: Claude Sonnet 5.6, Claude Opus 5.6 and GPT-6.3 Astra at low effort, with no skill, this skill as released, and the shorter text that replaced it.

- The released body was longer than 20,000 characters, so its end was missing whenever Claude Code reattached the skill after a compaction. The safety and anti-pattern lists repeated rules the sections above them already state, and were cut.
- With the released text loaded, Astra stopped partway through one development case. It quoted this skill: "Your Git instructions prohibit rebasing genuinely shared branches." The user had asked for the branch to be brought up to date with a teammate's commits on it, and Astra finished the same task with no skill. The rebase row now says who has to agree and when, and a paragraph says a teammate's commit is work to carry along rather than a reason to stop.
- On five held-out cases, two repeats each, the shorter text passed 26 of 30, the released text 26 of 30, and no skill 25 of 30. That is a tie on thirty trials each. It does not rule out a small difference in either direction.

Limits: both Claude models passed nearly every case with nothing loaded, so these cases cannot show what the skill adds for them. They stay out of the repository for that reason. Astra had twelve of the thirteen misses, eleven of them on two cases and in every arm. In one, a rebase had to carry the branch's change into code that main had rewritten. In the other, Astra traced a regression to the right commit, read only the file with the symptom, and missed that the same commit broke a second file. The skill does not address either yet.

## 2026-12-22 review

The entrypoint now says how to adopt, start and land a native stack, and limits the hand cascade to repositories that cannot use one. Each command and flag was read in the [gh-stack CLI reference](https://github.com/github/gh-stack/blob/v0.3.0/docs/src/content/docs/reference/cli.md), [FAQ](https://github.com/github/gh-stack/blob/v0.3.0/docs/src/content/docs/faq.md) and [workflow guide](https://github.com/github/gh-stack/blob/v0.3.0/docs/src/content/docs/guides/workflows.md) at v0.3.0. None of them was run against a live stack for this review.

- `link` takes PRs from bottom to top, corrects base branches that do not match the chain, and writes no local tracking. `sync` works from local tracking, so a linked stack needs `gh stack checkout` first.
- The workflow guide says `gh pr merge` does not work with stacked PRs. A PR that was never linked still merges into whatever branch it targets, which for a hand-made chain is the parent layer.
- After a partial merge, GitHub rebases the remaining branches and points the lowest unmerged PR at the stack's base. Through a merge queue, the selected PRs enter together but may land in separate groups.
- Exit code 9 means stacked PRs are not enabled for the repository.

The landing section used to warn that `gh stack merge 42`, meant for PR 42, could land an unrelated stack 42, and required the interactive picker for a partial merge because of it. That collision cannot happen, so both are gone.

- GitHub's [CLI reference](https://docs.github.com/en/pull-requests/reference/stacked-prs-cli-commands) says "stack and pull request numbers never overlap". The [`link` source](https://github.com/github/gh-stack/blob/v0.3.0/cmd/link.go#L128-L131) at v0.3.0 gives the reason: stack, PR and issue numbers share one number space per repository.
- Public API data agrees. On 2026-12-22, none of 478 stacks across 13 public repositories had a number that also resolved to an issue or PR. The sample supports the documented rule and would not prove it alone.
- Given a PR number, [`merge`](https://github.com/github/gh-stack/blob/v0.3.0/cmd/merge.go#L204-L244) finds no stack with that number, looks up the stack that contains the PR, and submits that PR. GitHub's [merge API](https://github.com/github/gh-stack/blob/v0.3.0/docs/src/content/docs/reference/merge-api.md) merges or queues every PR up to and including it. This was read in the source and docs, not run as a live merge.
- Landing passes the topmost approved PR for a whole stack too. Given a stack number, `merge` [targets whichever PR is on top](https://github.com/github/gh-stack/blob/v0.3.0/cmd/merge.go#L181-L194) when it reads the stack, so a ready PR added after the check would land without review. Neither form notices a push to an approved layer, because the command [sends no expected head SHA](https://github.com/github/gh-stack/blob/v0.3.0/internal/github/merge_async.go#L225-L230).
