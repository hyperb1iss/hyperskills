# Running skill evaluations

Start with the [experimental protocol](PROTOCOL.md).
For whole tasks in the installed Claude Code and Codex CLIs, use the [field runner](field/README.md); this page covers the case runner in `scripts/`. For shell execution, action traces, scripted turns, and subtraction experiments, see [EXTENDING.md](EXTENDING.md). The bundled pilot is a synthetic plumbing test, not an efficacy benchmark. Its oracle supplies known answers without calling a model.

## Verify the runner

From the repository root:

```sh
python3 scripts/skill_eval.py validate evals/pilot.json
mkdir -p evals/runs
python3 scripts/skill_eval.py plan evals/pilot.json \
  --output evals/runs/smoke-plan.json --repeats 1 --seed 42
python3 scripts/skill_eval.py run evals/runs/smoke-plan.json \
  --output evals/runs/smoke
python3 scripts/skill_eval.py report evals/runs/smoke
```

Plans and run directories must be new. Use a new name for another attempt. The runner checks input hashes before and after each trial and invalidates a trial if inputs changed. Keep source files frozen during execution; this detects changes but is not an immutable filesystem snapshot. Private runs are ignored by Git. A run contains the frozen plan, per-trial request, workspace, stdout/stderr, metrics when supplied, and result. Missing cost stays unknown.

Run `make test` for runner, adapter, grader, and existing repository regressions. The [seed case notes](cases/README.md) explain exactly what each grader establishes.

## Configure an experiment

Copy the suite manifest into a private experiment directory and resolve its fixture, prompt, skill, adapter, and grader paths relative to that manifest. Use absolute paths when moving a manifest out of `evals/`. Each task declares its family, development or holdout split, relevant skills, raw prompt, fixture directory, and grader argv. Declare helper files imported by a grader in `grader_inputs` so their content is frozen too. Each configuration declares its model, harness, adapter argv, and settings. Declare imported adapter helpers in `adapter_inputs` so changing them invalidates a frozen plan. Commands are argument arrays, never shell templates.

The runner calls an adapter with an absolute request JSON path appended to its argv. The request identifies the workspace, private HOME, prompt file, exposed skill directory, arm, configuration, and optional metrics output path. The adapter owns session isolation, provider configuration, and enforcement of the declared tools. It writes artifacts into the workspace. A nonzero adapter exit remains an invalid infrastructure attempt with logs, excluded from outcome differences and counted separately.

The grader receives the workspace path as its final argument and emits JSON with a boolean `passed` and individual `checks`. Grader failure remains visible. Structural checks do not settle semantic quality: inspect `requires_human_review` before interpreting success.

Metrics may contain `cost_usd`, `tokens`, and `skills_loaded`. Leave unavailable measurements absent. A self-reported read is weaker evidence than an observed tool event.

For real runs, replace the synthetic adapter with an audited provider adapter. The included `scripts/eval_claude.py` supports controlled file tasks; `scripts/eval_container.py` adds shell execution in a pinned Docker image. Consult the extension guide for configuration. Its custom discovery catalog does not reproduce native plugin discovery. Freeze the chosen CLI version and model with the run. Execute untrusted model output and its graders in a disposable environment.

## Improve a skill

Retain an incumbent run before editing the skill. Describe the failure mechanism and predicted outcome, edit the relevant skill, and create a new candidate plan. Reuse task identities, fixtures, graders, configuration, and repeats. Compare candidate and incumbent, inspect changed outcomes, and confirm worthwhile improvements on fresh holdouts. The report is descriptive; promotion follows the protocol's predeclared effect, cost, and preservation criteria.

The public seeds are development material. Supplying `--split holdout` does not turn familiar tasks into untouched evidence. Add genuinely new tasks before confirmation. No automatic skill rewrite, commit, or publication occurs during evaluation.

## Extension contracts

Add tasks by supplying a raw prompt, fixture directory, independent grader, family, split, and relevant skill names. No runner change is needed. Add providers by implementing the request-file adapter contract; keep provider flags and response parsing inside the adapter. Graders may use any language that can emit the result JSON contract. The runner uses only Python's standard library.

Manifest and request schemas carry version 1. An incompatible schema change should introduce a new version and migration, with a recorded fixture from the previous version proving how old evidence is handled. Keep old runs immutable; never silently reinterpret their metrics. Test new adapters against fake provider output before spending on a calibration run. Confirm exposure and grader isolation in the actual execution environment before measuring efficacy.

Compare two recorded revisions with:

```sh
python3 scripts/skill_eval.py compare \
  evals/runs/incumbent evals/runs/candidate
```

The comparison rejects changes to non-skill inputs and reports candidate-minus-incumbent outcomes, missing pairs, and resource totals. An identical configuration label is not evidence that a provider served an identical model: inspect recorded CLI versions and served model IDs as part of acceptance.

For the controlled Claude adapter, replace the synthetic configuration with:

```json
{
  "id": "claude-file-tools",
  "model": "<pinned model id>",
  "harness": "Claude Code <pinned version>; controlled-file-tools-catalog",
  "adapter": ["python3", "../scripts/eval_claude.py"],
  "adapter_inputs": ["../scripts/eval_trace.py"],
  "settings": {
    "effort": "high",
    "claude_version": "<exact claude --version output>",
    "expected_served_models": ["<served model id>"],
    "claude_bin": "/absolute/path/to/claude"
  }
}
```

Adapter paths in that example assume a manifest under `evals/`. Authentication must work in the isolated trial environment; the runner does not copy personal credentials into trial homes. The model and binary placeholders must be replaced before execution.

## Native Codex reviews

The [history suite](review-history.json) runs read-only reviews through [the Codex adapter](../scripts/eval_codex.py). The CLI must support named permission profiles, native user skill discovery, JSON events and last-message capture. The manifest pins the requested model, effort and exact version output. Change them in a private manifest when the installation differs. Set an absolute `settings.codex_bin` if needed.

The history and [recurrence](review-recurrence.json) suites set `settings.inline_history` to `true`. The adapter includes the same trusted fixture in every arm as review evidence and records its digest in `inline_history_sha256`. The only accepted input is a regular UTF-8 file named `history.md` at the workspace root, 1 to 32,768 bytes. Omit the setting or use `false` for file-only delivery. Hold delivery constant when comparing skill revisions. The effective prompt records what the reviewer received.

Use trusted synthetic inputs in an isolated environment. The adapter starts with fresh HOME and CODEX_HOME directories. It does not copy a login. Supply an authorized `CODEX_API_KEY` to the CLI through the environment or an audited local launcher. The optional `settings.provider_url` selects a Responses endpoint using that variable. Never put credentials in the URL, manifest or launcher arguments. Include a custom launcher in `adapter_inputs`. The trial directory contains prompts, CLI events and generated answers. Keep it private. The runner and graders inherit the parent's environment.

Before a live comparison, check the boundary on that host. Put a unique fact inside a disposable skill and a different canary next to the workspace. Verify from the CLI events that a discovery trial reads the skill and the sandbox denies the sibling read. Repeat without the skill and check which built-in skills remain. Named permission profiles are version-sensitive. A project root containing executable agent configuration can change the experiment. Keep instruction files under review inside the history, away from active configuration paths.

Keep the trial root outside directories the profile explicitly denies. On macOS some reviewers declined even the workspace read under `/private/tmp` without trying it. The adapter disables optional plugins to avoid cloning a marketplace into every fresh home. Native skill discovery remains available. Verify both the read and the denial from the events.

```bash
mkdir -p "$HOME/.cache"
run=$(mktemp -d "$HOME/.cache/hyperskills.XXXXXXXX")
for split in development holdout; do
  python3 scripts/skill_eval.py plan evals/review-history.json --split "$split" --output "$run/$split.json" --repeats 2 --seed 734
  python3 scripts/skill_eval.py run "$run/$split.json" --output "$run/$split"
  python3 scripts/skill_eval.py report "$run/$split"
done
```

Each arm has eight development trials and six holdout trials. The three families group variants of the same history. Set `"independent_tasks": false` in suites with related tasks to keep the per-task results and family means while suppressing task bootstrap intervals in reports and revision comparisons.

The baseline has no project skills. The explicit arm stages the requested skills and includes their text. Discovery stages the library under the trial user's `.agents/skills` with no synthetic catalog in the prompt. System skills can remain visible in all arms. The parent writes the final message to `review.json` for grading. A malformed review counts as a failed answer. A failed CLI turn is an adapter error.

A successful command returning the complete entrypoint is positive evidence of a read. Partial, indirect or truncated reads can go unobserved. Preloading has its own field. A read does not establish that the skill caused a decision. The CLI can omit model identity and cost. Leave them unknown and report the requested model separately. See [the cases](cases/history/README.md) for the scoring limits.
