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

The installed `gh stack merge --help` gives stack numbers precedence over PR numbers. It describes an interactive selector and says noninteractive execution or `--yes` merges the resolved target without prompting. The fake CLI in `tests/test_stack_target.py` exercises the read-only comparison with colliding numbers, an unapproved tip and changed heads. It cannot verify the live API, picker or merge queue. Reads and the eventual merge are separate operations.

On Git 2.56.1 two one-line patches to `x.py` changed `print("x")` to `print("a b")` and `print("ab")` respectively. Both yielded the stable patch ID `d99ebe4cfae89febbc966a2e772de756104532ae`. They print different strings.
