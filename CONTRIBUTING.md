# Contributing

## Report a skill that misfired

This is the most useful contribution, and it needs no code. Use the [misfire form](https://github.com/hyperb1iss/hyperskills/issues/new?template=skill-misfire.yml). Include the request as you typed it, since those words decide which skill opens. Remove anything private first.

## Set up

```bash
git clone https://github.com/hyperb1iss/hyperskills.git
cd hyperskills
make install
```

`make install` links each skill into `~/.agents/skills` and `~/.claude/skills`, so your agent uses your checkout. If a directory with the same name is already there, it is backed up first. To try the checkout as a plugin for one session instead, run `claude --plugin-dir .`.

The checks need [uv](https://docs.astral.sh/uv/), Bash, Perl, and ffmpeg. Linting also uses `jq`, `yamllint`, and `markdownlint`, and formatting uses `npx`.

| Command              | What it does                                                         |
| -------------------- | -------------------------------------------------------------------- |
| `make all`           | Runs everything CI runs: the validators, then every test             |
| `make check`         | Checks manifests, frontmatter, size limits, and bundled references   |
| `make lint`          | Lints JSON, YAML, and Markdown                                       |
| `make format`        | Formats Markdown and JSON                                            |
| `make sync-metadata` | Regenerates the skill badge, inventory, and file tree after a change |

## Change a skill

[AGENTS.md](AGENTS.md) is the full guide, for people and agents alike. The short version:

- Name the failure your change prevents, and check that current models still make it.
- Write criteria the model can apply. Tutorials for tools it already knows get removed.
- Run the relevant [evaluation cases](evals/README.md) with and without your change, and report the result either way. A tie is a useful result.
- Put dated sources and their limits in the skill's `references/evidence.md`.
- Leave the version alone. The [release workflow](docs/releases.md) sets it.

## Change an image

`docs/images/art.html` draws the banner, results chart, social card, and plugin icon. Open it in a browser with `?banner`, `?results`, `?social`, or `?icon`, and capture the element at its natural size. If a measured result changes, update the chart, its alt text, and the table under it in the README together.
