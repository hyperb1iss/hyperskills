# Reviewer CLI Mechanics

Every flag below was found in the installed `--help` of Claude Code 2.1.322 and codex-cli 0.167.0 on 2026-11-11, and the Claude flags were checked against the official CLI references on 2026-09-04. Help output shows that a flag exists, not how it behaves; run `--help` when the installed version differs.

## Codex

For a diff review, inspect `codex review --help` and select the supported scope:

| Scope                                | Command                                                         |
| ------------------------------------ | --------------------------------------------------------------- |
| Branch                               | `codex review --base <base>`                                    |
| Commit                               | `codex review --commit <sha>`                                   |
| Staged, unstaged, and untracked work | `codex review --uncommitted`                                    |
| Custom question or document          | `codex exec --sandbox read-only -C <repo> "<brief>" </dev/null` |

Some versions reject a custom prompt combined with `review` scope flags. Use `exec` for focused questions when that combination is unsupported. With prompt text on stdin, use `codex exec ... - < "$review_prompt"`; with an argument prompt, close unused stdin. Do not mix the two forms accidentally.

Capture the process transcript separately from the final message when `--output-last-message` is supported. A read-only reviewer may be unable to create its own report inside the workspace; let the parent shell capture output. Never add write permissions simply to obtain a report.

[Codex CLI reference](https://developers.openai.com/codex/cli/reference) and [non-interactive mode](https://developers.openai.com/codex/noninteractive) describe the current surfaces. A sandbox flag constrains the child; it does not grant authorization beyond the parent task.

## Claude

Use the [observable runner](observable-reviews.md) for the restricted source review command, credential selection and output. Keep the command in one place. Inspect `claude --help` on the installed version before changing its flags.

- Restrict the available tools with `--tools`. Permission rules alone leave the other tools available. A broad Bash rule can allow writes through Git.
- Pass the brief after `--` so a variadic option cannot consume it. Include trusted project rules explicitly. Safe mode can omit project instructions and still allow managed hooks.
- Treat file tools as a way to trace code. For execution, use a disposable environment with appropriate isolation and no credentials.

The [Claude CLI reference](https://code.claude.com/docs/en/cli-reference) describes the flags. A restricted tool list provides no filesystem or network isolation.
