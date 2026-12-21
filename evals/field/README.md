# Field cases

These cases give a coding agent an ordinary request, let it finish in a real checkout, and grade what it left behind. They run the installed Claude Code and Codex CLIs with their normal tools and native skill discovery, so a result covers finding a skill as well as following it.

| Family                          | The request                                                            | What the grader checks                                                                       |
| ------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| [Sibling](sibling)              | Fix one reported symptom of a mistake the code makes in several places | Every place that shares the mistake is fixed, and code that only looks similar is left alone |
| [Follow-through](followthrough) | Open a pull request, address its feedback, or land it                  | Everything the request covers was done, and nothing it does not cover                        |
| [Routing](routing/prompts.json) | Ordinary requests, each belonging to one skill, plus routine ones      | The skill that owns the job was opened, or none was for a routine request                    |

Follow-through cases use a local stand-in for `gh` that keeps its state in the workspace. No case reaches GitHub.

## Run it

Docker, Python 3.11 or later, and access to a model provider are the only requirements.

```sh
docker build --build-arg CLAUDE_VERSION=<version> --build-arg CODEX_VERSION=<version> \
  -t hyperskills-field:local - < evals/field/Dockerfile
python3 evals/field/run.py validate
python3 evals/field/run.py trial evals/runs/spec.json evals/runs/first --jobs 4
python3 evals/field/run.py report evals/runs/first
```

`validate` proves the graders without a model. Each one must pass two different correct solutions, fail the natural mistake, and fail the untouched checkout. `make test` covers the runner itself and needs no Docker.

A spec names the comparison:

```json
{
  "image": "hyperskills-field:local",
  "families": ["sibling"],
  "split": "development",
  "repeats": 2,
  "seed": 1,
  "timeout_seconds": 900,
  "env": { "claude": ["ANTHROPIC_API_KEY"], "codex": ["OPENAI_API_KEY"] },
  "codex_provider": "",
  "models": [
    { "id": "claude", "host": "claude", "model": "<model id>", "effort": "low" },
    { "id": "codex", "host": "codex", "model": "<model id>", "effort": "low" }
  ],
  "arms": {
    "none": {},
    "loaded": { "preload": ["skills/implement/SKILL.md"] },
    "library": { "skills": "skills" }
  }
}
```

- `preload` puts skill bodies into the agent's standing instructions, which tests what a skill says. `skills` installs a directory of skills, which also tests whether the agent opens the right one.
- `codex_config` on an arm adds lines to Codex's `config.toml`, and the top-level `codex_provider` adds them for every arm.
- `env` lists variable names only. The runner passes their values through from its own environment and replaces them with the variable's name in everything it saves. The agent can read them, so use a credential you can revoke. `ANTHROPIC_BASE_URL` belongs in that list when a proxy serves the model.
- A model can list the `arms` it takes part in.

The first call copies the runner, cases and skills into the run directory and records the image ID. Repeat the command to resume an interrupted run. Finished trials are kept, trials that ended in a provider or grader error run again beside the failed attempt, and a changed image, case, skill, spec or runner needs a new directory. `FIELD_CPUS` sets the CPU share of each container.

Each trial gets fresh Docker volumes for its workspace and home, so nothing from the host's configuration reaches the agent. The grader runs afterwards with no network, a read-only workspace and no access to that home.

## Read the report

`report` prints passes and cost per arm and model, then compares every pair of arms. It averages the repeats of one case on one model and applies an exact two-sided sign-flip test to those differences. Pairs that share a case are related, so treat a small p-value as weaker than it looks and read the list of changed cases. A timeout counts as a miss. Provider and grader errors are counted apart and never scored.

Routing trials pass when the owning skill was opened at any point, whatever else was opened, and the work itself is not graded. A skill counts as opened when its own text came back from a tool or the host's skill tool loaded it. Naming the file is not enough.

In follow-through cases a published reply counts as an answer to its thread. What the reply says is checked only where one fact settles it.

## Results, 2026-12-21

Claude Code 2.1.354 with Claude Sonnet 5.6 and Claude Opus 5.6, and Codex 0.179.0 with GPT-6.3 Astra, all at low effort. Follow-through adds Astra at medium effort. "Released" is version 3.13.4 of this library. Rules for what would count as an improvement were written down before each held-out run.

### Sibling

| Cases                                       | No skill | Released `implement` | Current `implement` |
| ------------------------------------------- | -------- | -------------------- | ------------------- |
| Development: 4 cases, one repeat            | 6 of 12  | 3 of 12              | 12 of 12            |
| First held-out batch: 4 cases, two repeats  | 20 of 24 | 18 of 24             | 24 of 24            |
| Second held-out batch: 8 cases, two repeats | 21 of 48 | 17 of 48             | 46 of 48            |

On the second batch alone, 16 of 24 pairs favor the current skill over the released one and 1 goes the other way (p = 0.0001). The [skill's evidence notes](../../skills/implement/references/evidence.md) explain the change and its limits. The first batch is `parcel-lb-quote`, `renewal-double-charge`, `share-link-hash` and `team-removal-access`.

### Follow-through

| Cases                                       | No skill | Released `super-good-pr` | Current `super-good-pr` |
| ------------------------------------------- | -------- | ------------------------ | ----------------------- |
| Development: 4 cases, one repeat            | 10 of 12 | 10 of 12                 | 12 of 12                |
| First held-out batch: 4 cases, two repeats  | 22 of 32 | 23 of 32                 | 30 of 32                |
| Second held-out batch: 8 cases, two repeats | not run  | 35 of 64                 | 60 of 64                |

The first batch and development used an earlier draft of the current text. On the second batch alone, 15 of 32 pairs favor the current skill and none goes the other way (p = 0.0001; by case, 6 of 8 and p = 0.03). Most of the gain is Astra, from 9 to 31 of 32. The Claude models went from 26 to 29 of 32. Three cases hold back one step for a person: a merge, a required approval and a release tag. Both versions left that step alone every time, 24 trials each. The [skill's evidence notes](../../skills/super-good-pr/references/evidence.md) cover what changed and what it cost. The first batch is `dry-bed-rework`, `fare-rounding-land`, `night-shift-ship` and `payout-floor-ready`.

### Routing

| Host and listing                                       | Development | Held out |
| ------------------------------------------------------ | ----------- | -------- |
| Codex, names only (its default), released descriptions | 17 of 28    | 15 of 28 |
| Codex, descriptions shown, released descriptions       | 27 of 28    | 27 of 28 |
| Claude Code, nine released descriptions                | 29 of 72    | 31 of 72 |
| Claude Code, the same nine rewritten                   | 71 of 72    | 58 of 72 |

Showing Codex the descriptions gained 22 of 56 trials and lost none (p < 0.001). On Claude Code the rewritten descriptions gained 14 of 36 held-out pairs of prompt and model and lost none (p = 0.0001; counting each prompt once, 10 of 18 and p = 0.002). The nine are `implement`, `git`, `orchestrate`, `plan`, `research`, `hyper-pr-review`, `super-good-pr`, `deslop` and `tui-design`. Two thirds of the development trials used an earlier wording of them. Codex opened the owning skill in 34 of 36 held-out trials with the current descriptions shown.

Routine requests opened a skill in 1 of 120 trials: Codex read `implement` for a small edit while the released descriptions were shown. Those requests are far from any skill, so they say little about near misses between neighbors. Codex also opened a second skill in 8 of its 36 trials with the current descriptions shown, against 1 of 56 with names only.

### Limits

Every project is synthetic and small, and each trial is a single request with no conversation. Low effort leaves the most room for a skill to matter. Another 26 cases (several requirements in one request, compatibility before and after a launch, and Git surgery) are not included because the Claude models passed nearly all of them with no skill. The shorter `implement` and `git` tied the released versions there. Several graders were corrected after these runs, and the saved work was checked against the new rules. Three results changed: `payout-floor-ready` had failed one right answer in each skill arm, and `partbook-page-turns` one from the released skill. The tables count all three as passes. `hive-cold-side` had an alarm threshold the requested fix could not fully explain, so Sonnet left the report open in all four of its trials. The threshold is lower now, and the table keeps those four misses.

These cases are now public and their results have shaped the skills. Write new held-out cases before the next claim.

## Add a case

A case is a directory holding `prompt.md`, `split` (`development` or `holdout`), `grade.py`, and `good.sh`, `alt.sh` and `bad.sh`. Put the starting files in `fixture/`, or build them in `setup.sh`. A family's `_shared/` directory is laid over each of its cases. `grade.py` receives the workspace path, can read the agent's last message from `/final.txt`, and prints JSON with a boolean `passed`.

Write the prompt the way someone would type it, and never name the behavior being measured. Use development cases while editing a skill. Holdout cases stop being evidence once their results have shaped the text, so replace them before the next claim.
