# ![hyperskills: skills for the things strong models still get wrong](docs/images/banner.png)

<!-- BEGIN GENERATED: skill-badge -->

<p align="center">
  <img src="https://img.shields.io/badge/Skills-14-e135ff?style=for-the-badge" alt="14 Skills">
  <a href="https://github.com/hyperb1iss/hyperskills/releases/latest"><img src="https://img.shields.io/github/v/release/hyperb1iss/hyperskills?style=for-the-badge&color=80ffea" alt="Latest release"></a>
  <a href="https://www.skills.sh/hyperb1iss/hyperskills"><img src="https://img.shields.io/badge/on-skills.sh-f1fa8c?style=for-the-badge" alt="On skills.sh"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-ff6ac1?style=for-the-badge" alt="MIT License"></a>
</p>

<!-- END GENERATED: skill-badge -->

Ask a coding agent to fix a bug and it will often fix the line you pointed at, then leave the same mistake standing somewhere else. Ask it to land a pull request and it may stop with some of the steps undone.

Hyperskills is a library of agent skills for Claude Code, Codex, and other agents that read `SKILL.md`. Each skill covers work where a capable model still goes wrong, and leaves out the tutorial it already knows. So far we have tested four of them against having no skill at all, and we publish the ties along with the wins.

## Install

### Claude Code

```text
/plugin install hyperskills --marketplace hyperb1iss/hyperskills
```

Before version 2.1.275, use two commands: `/plugin marketplace add hyperb1iss/hyperskills`, then `/plugin install hyperskills@hyperb1iss`.

### Codex

```bash
codex plugin marketplace add hyperb1iss/hyperskills
codex plugin add hyperskills@hyperb1iss
```

Then turn skill descriptions back on in `~/.codex/config.toml`. Codex 0.176 and later hide them, so Codex has to guess from a skill's name and often skips the right one:

```toml
[features]
omit_skill_descriptions = false
```

On 56 ordinary requests that each belong to one of these skills, Codex 0.179 opened the right one 32 times without descriptions and 54 times with them ([method and limits](evals/field/README.md#routing)).

### Cursor, Copilot, Gemini, and everything else

```bash
npx skills add hyperb1iss/hyperskills
```

Add `--skill tui-design` to take just one. To try a skill for a single request without installing it, run `npx skills use hyperb1iss/hyperskills@tui-design`.

### What it adds to a session

The plugin is only skills: no hooks, no MCP servers, no bundled agents. In Claude Code the descriptions of all 14 cost about 1,400 tokens a session, and a skill's own text loads only when it is opened, at roughly 1,500 to 4,900 tokens. Those are Claude Code's estimates for version 3.13.5; `claude plugin details hyperskills` prints the current ones.

## Does it work?

![Bar chart of results with no skill and with the skill. Fixing every copy of a reported bug, implement: 44% and 96%. Making the right merge call, hyper-pr-review: 82% and 93%. Carrying a pull request all the way through, super-good-pr: 69% and 94%. Rewriting or untangling Git history, git: 83% and 87%.](docs/images/results.png)

| Skill             | The test                                                                                              | No skill   | With the skill |
| ----------------- | ----------------------------------------------------------------------------------------------------- | ---------- | -------------- |
| `implement`       | One symptom is reported. Every copy of the mistake gets fixed, and the look-alike code is left alone. | 21 of 48   | 46 of 48       |
| `hyper-pr-review` | Refuse working code that hides a problem or serves nobody. Approve a look-alike with a good reason.   | 148 of 180 | 167 of 180     |
| `super-good-pr`   | Open, rework or land a pull request. Every step the request covers is done, and nothing beyond it.    | 22 of 32   | 30 of 32       |
| `git`             | Rebases, conflicts, and tracing a regression to its commit.                                           | 25 of 30   | 26 of 30       |

- **`implement` is a clear gain.** An earlier batch went the same way, 24 of 24 against 20 of 24, but most of its trials passed without the skill too.
- **`hyper-pr-review` is a clear gain at one thing, the decision to merge.** It refused 78 of 90 pull requests that should not merge, against 62 with no skill, and approved 89 of 90 that should, against 86. With the skill, every miss came from the smallest model, which still approved all the needless machinery. The cases were written from the same four rules the skill states, so this shows that a reviewer holds those rules and not that they are the right ones. It does not find more bugs, because current models find about as many without it.
- **`super-good-pr` looks like a gain**, though that batch was a pilot that fell short of the bar we had set. A larger batch compared only two versions of the skill, and most of the improvement there was on Codex.
- **`git` is a tie**, because the models already passed most of those tasks.

Each trial is one request in a small synthetic project, nearly always at low effort, where a skill has the most room to matter. The skill was loaded in advance, so these numbers measure its text and not whether the agent opens it, which is [a separate test](evals/field/README.md#routing). The review row used the skill's current text with Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6. The others ran Claude Sonnet 5.6, Claude Opus 5.6 and GPT-6.3 Astra, and those three skills have been edited since. All of it is from December 2026.

The review skill earned its row on the second try. Up to 3.13.5 it taught a review procedure, which helped with neither bugs nor merge decisions ([the comparison](evals/cases/merge-bar/README.md#result-2026-12-22)). The first rewrite refused all the right pull requests but also held up good ones, so it was never released. The other ten skills have no controlled result of this kind.

The [field cases](evals/field/README.md) hold the method and full tables for `implement` and `super-good-pr`, and the [merge-bar cases](evals/cases/merge-bar/README.md) do the same for `hyper-pr-review`. The Git cases are not published, because the Claude models passed nearly all of them with no skill. Their result and its limits are in [that skill's notes](skills/git/references/evidence.md).

## The skills

Ask for the work in your own words and the agent opens the skill that fits. To call one by name in Claude Code, type `/hyperskills:implement`. What you ask for always outranks what a skill says, and a skill cannot approve anything on your behalf.

### Write the code

| Skill                                    | Reach for it when                           | What it changes                                                                                                             |
| ---------------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| [implement](skills/implement/SKILL.md)   | You are changing what code does             | Treats a reported bug as one sighting of a mistake, fixes every place that makes it, and ships the regression test          |
| [tui-design](skills/tui-design/SKILL.md) | You are building a terminal interface       | Layout, color and keybindings, plus what breaks later: Unicode width, resizing, focus, and restoring the terminal           |
| [git](skills/git/SKILL.md)               | History has to move and nothing can be lost | Rebases, stacks and conflicts, with force pushes that refuse to overwrite work you have not seen, even in a shared checkout |
| [plan](skills/plan/SKILL.md)             | The work needs laying out before it starts  | Tasks in dependency order, each with a check that proves it is done                                                         |

### Review and ship

| Skill                                                    | Reach for it when                       | What it changes                                                                                              |
| -------------------------------------------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| [hyper-pr-review](skills/hyper-pr-review/SKILL.md)       | Someone asks whether a change is good   | Holds working code that waits out a problem, serves users who do not exist, or weakens a check               |
| [cross-model-review](skills/cross-model-review/SKILL.md) | You want a second model's opinion       | Runs the other model's CLI, watches it work, and checks its claims, because two models agreeing is not proof |
| [super-good-pr](skills/super-good-pr/SKILL.md)           | A pull request needs opening or landing | Writes a description a cold reader can follow, then finishes the replies, re-requests and close-out steps    |

### Decide

| Skill                                    | Reach for it when                       | What it changes                                                                          |
| ---------------------------------------- | --------------------------------------- | ---------------------------------------------------------------------------------------- |
| [brainstorm](skills/brainstorm/SKILL.md) | The question is still open              | Treats your hunch as a hypothesis and names the experiment that would settle it          |
| [research](skills/research/SKILL.md)     | The answer lives outside the repository | Goes to primary sources, tracks contradictions, and stops when more would change nothing |

### Run several agents

| Skill                                      | Reach for it when                        | What it changes                                                                                                                                       |
| ------------------------------------------ | ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| [orchestrate](skills/orchestrate/SKILL.md) | Two or more agents share one job         | Who owns what, what each brief has to say, and how the results are checked against the original request                                               |
| [dream](skills/dream/SKILL.md)             | Past sessions hold lessons worth keeping | Mines old conversations for decisions, checks they are still true, and stores them in [Sibyl](https://github.com/hyperb1iss/sibyl), our memory server |

### Make things people see

| Skill                                            | Reach for it when                        | What it changes                                                                                                  |
| ------------------------------------------------ | ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| [deslop](skills/deslop/SKILL.md)                 | Prose reads like a machine wrote it      | Edits for a reader without your context, with a scanner that flags candidates and catches facts lost in the edit |
| [demo-reel](skills/demo-reel/SKILL.md)           | You need a product video                 | Every shot is a test of the real product. A failed take gets the product fixed, then the reel is shot again      |
| [codex-imagegen](skills/codex-imagegen/SKILL.md) | Your agent cannot generate images itself | Hands the job to Codex and checks the files that come back                                                       |

## What earns a skill

A skill has to change a decision the model would otherwise get wrong. When current documentation does the job better, the skill goes: `uv`, `ruff`, `ty`, `uv-build` and `tilt` were all retired. The same goes for a line that gets in the way. One released version of `implement` did no better than having no skill at all. We found that out by testing it, and the rewrite is what ships now.

## Update

| Installed with | Command                                       |
| -------------- | --------------------------------------------- |
| Claude Code    | `claude plugin update hyperskills@hyperb1iss` |
| Codex          | `codex plugin marketplace upgrade hyperb1iss` |
| Skills CLI     | `npx skills update`                           |

If you installed `codex-review`, it is now part of `cross-model-review`. Updating does not remove standalone copies of retired skills, so look at those and delete them yourself.

## Contribute

The most useful thing you can send is a [skill that misfired](https://github.com/hyperb1iss/hyperskills/issues/new?template=skill-misfire.yml): the request you typed, the host and model, and what the agent did. [CONTRIBUTING.md](CONTRIBUTING.md) covers local setup and what a change needs. The [changelog](CHANGELOG.md) records what each release changed.

[MIT licensed](LICENSE). 💜 Built by [Hyperbliss Technologies](https://hyperbliss.tech).
