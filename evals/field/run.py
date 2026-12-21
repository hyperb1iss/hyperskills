#!/usr/bin/env python3
"""Run whole tasks through the installed Claude Code and Codex CLIs, then grade the result.

    run.py validate [FAMILY ...]        check every grader against good, alternate and bad solutions
    run.py trial SPEC.json OUT          run a spec; rerun the same command to resume
    run.py report OUT [OUT ...]         passes per arm, and paired differences between arms

Each trial gets fresh Docker volumes for its workspace and home, so nothing from
this machine reaches the agent and nothing it writes lands here. README.md
describes the spec, the image and the cases.
"""
from __future__ import annotations

import argparse
import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
NAME = re.compile(r'[A-Za-z0-9._]+(?:-[A-Za-z0-9._]+)*')
# These say nothing about the agent's work. They are run again, reported, and never scored.
INVALID = ('agent_error', 'grade_error')
CONTAINER_PATH = '/home/agent/bin:/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
DIFF_IGNORES = ('.git', '__pycache__', '.pytest_cache', 'node_modules')


@dataclass(frozen=True)
class Case:
    """A directory with a grader, or a routing prompt whose right answer is the skill it should open."""

    id: str
    split: str
    prompt: str
    directory: Path
    skill: str | None = None


def cases(families=(), split=None, root=HERE):
    found = [Case(f'{path.parent.parent.name}/{path.parent.name}', (path.parent / 'split').read_text().strip(), path.read_text(), path.parent)
             for path in sorted(root.glob('*/*/prompt.md'))]
    for skill, splits in json.loads((root / 'routing' / 'prompts.json').read_text()).items():
        found += [Case(f'routing/{skill}-{name}-{index}', name, prompt, root / 'routing', skill)
                  for name, prompts in splits.items() for index, prompt in enumerate(prompts)]
    unknown = set(families) - {case.id.split('/')[0] for case in found}
    if unknown:
        raise SystemExit(f'unknown family: {", ".join(sorted(unknown))}')
    return [case for case in found if (not families or case.id.split('/')[0] in families) and split in (None, case.split)]


# Docker ---------------------------------------------------------------------

def docker(*args, **kwargs):
    return subprocess.run(['docker', *args], text=True, capture_output=True, errors='replace', **kwargs)


def container(image, mounts, command, *, env=(), network=False, root=False, stdin=None, timeout=300):
    """Run one command. A volume is mounted by name, anything else as a read-only path."""
    name = f'field-{uuid.uuid4().hex[:12]}'
    args = ['run', '--rm', '-i', '--name', name, '--pull', 'never', '--security-opt', 'no-new-privileges',
            '--workdir', '/workspace', '--tmpfs', '/tmp:rw,nosuid,nodev,mode=1777', '--memory', '3g',
            '--cpus', os.environ.get('FIELD_CPUS', '1'), '--env', 'HOME=/home/agent', '--env', f'PATH={CONTAINER_PATH}']
    if not root:
        args += ['--cap-drop', 'ALL', '--user', '1000:1000']
    if not network:
        args += ['--network', 'none']
    for variable in env:
        args += ['--env', variable]
    for source, target, writable in mounts:
        # nocopy stops an empty volume from taking the image directory's owner.
        flags = ('rw' if writable else 'ro') + (',nocopy' if isinstance(source, str) else '')
        args += ['--volume', f'{source}:{target}:{flags}']
    try:
        return docker(*args, image, *command, input=stdin, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        docker('rm', '--force', name)
        output = exc.stdout or ''
        return subprocess.CompletedProcess(args, 124, output if isinstance(output, str) else output.decode(errors='replace'), 'timeout')


class Sandbox:
    """A case unpacked into its own workspace and home volumes."""

    def __init__(self, image, directory, home=None):
        self.image, self.directory, self.home = image, directory, home
        self.workspace, self.agent_home = (f'field-{kind}-{uuid.uuid4().hex[:12]}' for kind in ('ws', 'home'))

    def __enter__(self):
        self.unpacked = tempfile.TemporaryDirectory()
        self.files = Path(self.unpacked.name).resolve() / 'case'
        shutil.copytree(self.directory, self.files)
        shared = self.directory.parent / '_shared'
        if shared.is_dir():
            shutil.copytree(shared, self.files, dirs_exist_ok=True)
        seed = self.files.parent / 'home'
        seed.mkdir()
        if self.home:
            self.home(seed)
        try:
            self.check(self.run(['bash', '-c', '[ ! -d /c/fixture ] || cp -a /c/fixture/. /workspace/; cp -a /seed/. /home/agent/; '
                                 'mkdir -p /home/agent/bin; chown -R 1000:1000 /workspace /home/agent'],
                                extra=[(self.files, '/c', False), (seed, '/seed', False)], root=True), 'unpack')
            if (self.files / 'setup.sh').is_file():
                self.check(self.script('setup'), 'setup')
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        docker('volume', 'rm', '--force', self.workspace, self.agent_home)
        self.unpacked.cleanup()

    @staticmethod
    def check(result, step):
        if result.returncode:
            raise RuntimeError(f'{step} exited {result.returncode}: {(result.stdout + result.stderr)[-600:]}')

    def run(self, command, *, extra=(), inspect=False, **kwargs):
        """Inspection sees a read-only workspace and never the agent's home, which leads PATH."""
        home = [] if inspect else [(self.agent_home, '/home/agent', True)]
        return container(self.image, [(self.workspace, '/workspace', not inspect), *home, *extra], command, **kwargs)

    def script(self, name):
        return self.run(['bash', f'/c/{name}.sh'], extra=[(self.files, '/c', False)])

    def grade(self, final=''):
        report = self.files.parent / 'final.txt'
        report.write_text(final)
        result = self.run(['python3', '/c/grade.py', '/workspace'], inspect=True,
                          extra=[(self.files, '/c', False), (report, '/final.txt', False)])
        self.check(result, 'grade.py')
        grade = json.loads(result.stdout)
        if type(grade.get('passed')) is not bool:
            raise ValueError('grade.py must print a boolean "passed"')
        return grade

    def diff(self):
        if not (self.files / 'fixture').is_dir():
            return ''
        ignores = [flag for name in DIFF_IGNORES for flag in ('-x', name)]
        return self.run(['diff', '-ruN', *ignores, '/c/fixture', '/workspace'], inspect=True,
                        extra=[(self.files, '/c', False)]).stdout


# Agents ---------------------------------------------------------------------

def home_builder(host, arm, provider):
    """Return a function that writes the agent's home: its skills, its standing instructions, its config."""
    def build(home):
        config = home / ('.claude' if host == 'claude' else '.codex')
        config.mkdir()
        # Codex starts commands with a login shell, which would otherwise reset PATH and hide the tools.
        (home / '.bash_profile').write_text(f'export PATH={CONTAINER_PATH}\n')
        if arm.get('skills'):
            target = config / 'skills' if host == 'claude' else home / '.agents' / 'skills'
            shutil.copytree(arm['skills'], target, ignore=shutil.ignore_patterns('__pycache__'))
        if arm.get('preload'):
            bodies = [Path(path).read_text().split('---\n', 2)[-1] for path in arm['preload']]
            (config / ('CLAUDE.md' if host == 'claude' else 'AGENTS.md')).write_text('\n\n'.join(bodies))
        if host == 'claude':
            (home / '.claude.json').write_text(json.dumps({'hasCompletedOnboarding': True, 'bypassPermissionsModeAccepted': True}))
        else:
            (config / 'config.toml').write_text(provider + '\n' + arm.get('codex_config', '') + '\n')
    return build


def agent_command(model):
    if model['host'] == 'claude':
        return ['claude', '-p', '--model', model['model'], '--effort', model['effort'], '--output-format', 'stream-json',
                '--verbose', '--dangerously-skip-permissions', '--disallowedTools', 'WebFetch,WebSearch', '--strict-mcp-config']
    return ['codex', 'exec', '--skip-git-repo-check', '--dangerously-bypass-approvals-and-sandbox', '--json',
            '--model', model['model'], '-c', f'model_reasoning_effort="{model["effort"]}"', '-']


def squeeze(text):
    return re.sub(r'\W+', ' ', text)


def skill_lines(directory):
    """For each skill, the start of every long line that no other skill shares."""
    lines = {path.parent.name: {squeeze(line)[:70].strip() for line in path.read_text().split('---\n', 2)[-1].splitlines() if len(line) > 60}
             for path in Path(directory).glob('*/SKILL.md')}
    shared = collections.Counter(line for own in lines.values() for line in own)
    return {name: {line for line in own if shared[line] == 1} for name, own in lines.items()}


def returned_text(content):
    return content if isinstance(content, str) else '\n'.join(block.get('text', '') for block in content or [] if isinstance(block, dict))


def parse(host, stream, skills=None):
    """Reduce a CLI event stream to the final message, the skills opened and the usage.

    A path in a command proves nothing, and the exit code belongs to the whole command line.
    A skill counts as opened when its own text came back, or when Claude Code's Skill tool loaded it.
    """
    seen = {'finished': False, 'final': '', 'tokens': 0, 'cost_usd': None, 'error': None}
    calls, opened = {}, set()

    def read(text):
        text = squeeze(text)
        opened.update(name for name, lines in (skills or {}).items() if sum(line in text for line in lines) >= 3)

    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind = event.get('type')
        if host == 'claude':
            if kind in ('assistant', 'user') and not event.get('parent_tool_use_id'):
                content = event['message'].get('content')
                for block in content if isinstance(content, list) else []:
                    if block.get('type') == 'tool_use':
                        calls[block['id']] = block
                    elif block.get('type') == 'tool_result' and not block.get('is_error'):
                        call = calls.get(block.get('tool_use_id'), {})
                        if call.get('name') == 'Skill':
                            opened.add(str(call['input'].get('skill')).split(':')[-1])
                        else:
                            read(returned_text(block.get('content')))
            elif kind == 'result':
                usage = event.get('usage') or {}
                seen.update(finished=not event.get('is_error'), final=event.get('result') or '', cost_usd=event.get('total_cost_usd'))
                seen['tokens'] = sum(usage.get(key) or 0 for key in (
                    'input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
        elif kind == 'item.completed':
            item = event['item']
            if item.get('type') == 'command_execution':
                read(item.get('aggregated_output') or '')
            elif item.get('type') == 'agent_message':
                seen['final'] = item.get('text', '')
        elif kind == 'turn.completed':
            usage = event.get('usage') or {}
            seen.update(finished=True, tokens=(usage.get('input_tokens') or 0) + (usage.get('output_tokens') or 0))
        elif kind in ('turn.failed', 'error'):
            seen.update(finished=False, error=json.dumps(event)[:300])
    return {**seen, 'skills': sorted(opened)}


# Trials ---------------------------------------------------------------------

def plan(spec, selected):
    """Every arm of one case, model and repeat runs next to the others, in random order."""
    trials, rng = [], random.Random(spec.get('seed', 0))
    for repeat in range(spec['repeats']):
        blocks = list(itertools.product(selected, spec['models']))
        rng.shuffle(blocks)
        for case, model in blocks:
            arms = [arm for arm in spec['arms'] if arm in model.get('arms', spec['arms'])]
            rng.shuffle(arms)
            trials += [{'case': case.id, 'model': model['id'], 'arm': arm, 'repeat': repeat} for arm in arms]
    return trials


def digest(root):
    files = [path for path in sorted(root.rglob('*')) if path.is_file()]
    return hashlib.sha256(b''.join(str(path.relative_to(root)).encode() + b'\0' + path.read_bytes() + b'\0' for path in files)).hexdigest()


def check_spec(spec, selected):
    models = [model['id'] for model in spec['models']]
    for name in [*models, *spec['arms']]:
        if not NAME.fullmatch(name):
            raise SystemExit(f'{name!r} cannot name a model or an arm: use letters, digits, dots, underscores and single hyphens')
    if len(set(models)) != len(models):
        raise SystemExit('two models share an id')
    if any(case.skill for case in selected):
        bare = [name for name, arm in spec['arms'].items() if not arm.get('skills')]
        if bare:
            raise SystemExit(f'routing needs "skills" on every arm; missing on {", ".join(bare)}')
    for name in {name for names in spec['env'].values() for name in names}:
        if not os.environ.get(name):
            raise SystemExit(f'{name} is not set')


def freeze(spec, out):
    """Copy the runner, cases and skills into the run, so that a resumed run cannot mix versions."""
    found = docker('image', 'inspect', '--format', '{{.Id}}', spec['image'])
    if found.returncode:
        raise SystemExit(f'image {spec["image"]} not found')
    ignore = shutil.ignore_patterns('__pycache__')
    fresh = out / 'inputs.new'
    shutil.rmtree(fresh, ignore_errors=True)
    shutil.copytree(HERE, fresh / 'field', ignore=ignore)
    for name, arm in spec['arms'].items():
        (fresh / 'arms' / name).mkdir(parents=True)
        if arm.get('skills'):
            shutil.copytree(arm['skills'], fresh / 'arms' / name / 'skills', ignore=ignore)
        for index, path in enumerate(arm.get('preload', [])):
            shutil.copy(path, fresh / 'arms' / name / f'preload-{index}.md')
    record = {'image': found.stdout.strip(), 'spec': spec, 'field': digest(fresh / 'field'),
              'arms': {name: digest(fresh / 'arms' / name) for name in spec['arms']}}
    if (out / 'run.json').is_file():
        if json.loads((out / 'run.json').read_text()) != record:
            shutil.rmtree(fresh)
            raise SystemExit('the image, runner, spec, cases or skills changed since this run began; use a new output directory')
        shutil.rmtree(fresh)
    else:
        shutil.rmtree(out / 'inputs', ignore_errors=True)
        fresh.rename(out / 'inputs')
        write(out / 'run.json', json.dumps(record, indent=2) + '\n')
    frozen = {name: {**arm, **({'skills': str(out / 'inputs' / 'arms' / name / 'skills')} if arm.get('skills') else {}),
                     'preload': sorted(str(path) for path in (out / 'inputs' / 'arms' / name).glob('preload-*.md'))}
              for name, arm in spec['arms'].items()}
    return {**spec, 'image': record['image'], 'arms': frozen}


def write(path, text):
    """An interrupted write must not leave half a result behind."""
    partial = path.with_name(path.name + '.partial')
    partial.write_text(text)
    partial.replace(path)


def redact(text, names):
    for name in names:
        if len(os.environ.get(name, '')) >= 8:
            text = text.replace(os.environ[name], f'[{name}]')
    return text


def trial(spec, out, case, planned):
    directory = out / '--'.join([planned['case'].replace('/', '.'), planned['arm'], planned['model'], str(planned['repeat'])])
    if (directory / 'result.json').is_file():
        earlier = json.loads((directory / 'result.json').read_text())
        if earlier['status'] not in INVALID:
            return earlier
        attempt = 1 + len(list(out.glob(f'{directory.name}--failed-*')))
        directory.rename(directory.with_name(f'{directory.name}--failed-{attempt}'))
    directory.mkdir(parents=True, exist_ok=True)
    model = next(model for model in spec['models'] if model['id'] == planned['model'])
    arm, names, started = spec['arms'][planned['arm']], spec['env'][model['host']], time.monotonic()
    skills = skill_lines(arm['skills']) if arm.get('skills') else {}
    with Sandbox(spec['image'], case.directory, home_builder(model['host'], arm, spec.get('codex_provider', ''))) as sandbox:
        reply = sandbox.run(agent_command(model), env=names, network=True, stdin=case.prompt, timeout=spec.get('timeout_seconds', 900))
        events, errors = redact(reply.stdout, names), redact(reply.stderr, names)
        write(directory / 'events.jsonl', events)
        write(directory / 'stderr.txt', errors)
        seen = parse(model['host'], events, skills)
        timed_out = reply.returncode == 124
        result = {**planned, **seen, 'grade': None, 'passed': False}
        if not timed_out and not seen['finished']:
            result.update(status='agent_error', error=seen['error'] or seen['final'][-300:] or errors[-300:])
        elif case.skill:
            # What was opened before a timeout still counts; the task itself is not graded.
            opened = set(seen['skills']) & set(skills)
            result.update(status='routed', passed=not opened if case.skill == 'none' else case.skill in opened)
        elif timed_out:
            result['status'] = 'timeout'
        else:
            try:
                grade = sandbox.grade(seen['final'])
                result.update(status='graded', grade=grade, passed=grade['passed'])
            except (RuntimeError, ValueError) as exc:
                result.update(status='grade_error', error=redact(str(exc), names)[-600:])
        write(directory / 'work.diff', redact(sandbox.diff(), names))
    result['seconds'] = round(time.monotonic() - started, 1)
    write(directory / 'result.json', json.dumps(result, indent=2) + '\n')
    return result


def run_spec(path, out, jobs):
    spec, out = json.loads(Path(path).read_text()), Path(out)
    check_spec(spec, cases(spec['families'], spec['split']))
    out.mkdir(parents=True, exist_ok=True)
    spec = freeze(spec, out)
    selected = {case.id: case for case in cases(spec['families'], spec['split'], out / 'inputs' / 'field')}
    unscored = 0
    with ThreadPoolExecutor(jobs) as pool:
        planned = plan(spec, list(selected.values()))
        for future in as_completed([pool.submit(trial, spec, out, selected[each['case']], each) for each in planned]):
            try:
                result = future.result()
            except Exception as exc:  # One broken container must not discard the trials around it.
                unscored += 1
                print(f'harness failure: {type(exc).__name__}: {exc}', file=sys.stderr, flush=True)
                continue
            unscored += result['status'] in INVALID
            print(result['case'], result['arm'], result['model'], result['status'], 'pass' if result['passed'] else 'miss', flush=True)
    if unscored:
        raise SystemExit(f'{unscored} trials have no score; repeat the command to retry them')


# Results --------------------------------------------------------------------

def sign_flip(differences):
    """Two-sided exact permutation test on paired differences."""
    values = [Fraction(value).limit_denominator(1000) for value in differences if value]
    totals = collections.Counter({Fraction(0): 1})
    for value in values:
        flipped = collections.Counter()
        for total, ways in totals.items():
            flipped[total + value] += ways
            flipped[total - value] += ways
        totals = flipped
    return sum(ways for total, ways in totals.items() if abs(total) >= abs(sum(values))) / 2 ** len(values)


def load(directories):
    """Read every attempt, and refuse to pool runs that differ in anything but their cases."""
    runs = [json.loads((Path(directory) / 'run.json').read_text()) for directory in directories]
    if any((run['image'], run['arms'], run['spec']['models']) != (runs[0]['image'], runs[0]['arms'], runs[0]['spec']['models']) for run in runs):
        raise SystemExit('these runs used different images, skills or models; report them one at a time')
    attempts = [json.loads(path.read_text()) for directory in directories for path in sorted(Path(directory).glob('*/result.json'))]
    scored = [attempt for attempt in attempts if attempt['status'] not in INVALID]
    keys = [(trial['case'], trial['model'], trial['arm'], trial['repeat']) for trial in scored]
    if len(set(keys)) != len(keys):
        raise SystemExit('the same trial appears twice')
    return attempts, scored


def report(directories):
    attempts, scored = load(directories)
    cells = collections.defaultdict(list)
    for result in scored:
        cells[result['case'], result['model'], result['arm']].append(result)
    print(f'{"arm":16s}{"model":16s}{"passed":>9s}{"tokens":>10s}{"seconds":>9s}{"cost":>9s}  attempts')
    for arm, model in sorted({(attempt['arm'], attempt['model']) for attempt in attempts}):
        tried = [attempt for attempt in attempts if (attempt['arm'], attempt['model']) == (arm, model)]
        rows = [row for row in tried if row['status'] not in INVALID]
        costs = [attempt['cost_usd'] for attempt in tried]
        print(f'{arm:16s}{model:16s}' + f'{sum(row["passed"] for row in rows)}/{len(rows)}'.rjust(9)
              + (f'{statistics.mean(row["tokens"] for row in rows):10.0f}{statistics.mean(row["seconds"] for row in rows):9.0f}' if rows else ' ' * 19)
              + ('unknown' if None in costs else f'${sum(costs):.2f}').rjust(9) + '  '
              + ', '.join(f'{count} {status}' for status, count in sorted(collections.Counter(row['status'] for row in tried).items())))
    for left, right in itertools.combinations(sorted({arm for _, _, arm in cells}), 2):
        pairs = {(case, model): statistics.mean(row['passed'] for row in cells[case, model, right])
                 - statistics.mean(row['passed'] for row in cells[case, model, left])
                 for case, model, arm in list(cells) if arm == left and (case, model, right) in cells}
        if not pairs:
            print(f'\n{right} against {left}: no case and model in common')
            continue
        better, worse = (sum(value > 0 for value in pairs.values()), sum(value < 0 for value in pairs.values()))
        print(f'\n{right} against {left}: {len(pairs)} case and model pairs, {better} better, {worse} worse, '
              f'mean {statistics.mean(pairs.values()):+.2f}, p={sign_flip(pairs.values()):.4f}')
        for (case, model), value in sorted(pairs.items()):
            if value:
                print(f'  {value:+.2f}  {case}  {model}')


def validate(families, image):
    """A grader earns trust by passing two different solutions and failing the natural mistake."""
    expected = {'good': True, 'alt': True, 'bad': False, None: False}
    selected = [case for case in cases(families) if not case.skill]

    def check(job):
        case, solution = job
        with Sandbox(image, case.directory) as sandbox:
            if solution:
                sandbox.check(sandbox.script(solution), f'{solution}.sh')
            return sandbox.grade()

    jobs, problems = list(itertools.product(selected, expected)), 0
    with ThreadPoolExecutor(4) as pool:
        for (case, solution), future in [(job, pool.submit(check, job)) for job in jobs]:
            try:
                grade = future.result()
                ok, detail = grade['passed'] is expected[solution], json.dumps(grade)
            except (RuntimeError, ValueError, OSError) as exc:
                ok, detail = False, str(exc)
            if not ok:
                problems += 1
                print(f'{case.id} {solution or "untouched"}: {detail[:600]}')
    print(f'{len(selected)} cases, {problems} problems')
    return bool(problems)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest='action', required=True)
    check = actions.add_parser('validate')
    check.add_argument('families', nargs='*')
    check.add_argument('--image', default='hyperskills-field:local')
    run = actions.add_parser('trial')
    run.add_argument('spec')
    run.add_argument('out')
    run.add_argument('--jobs', type=int, default=4)
    show = actions.add_parser('report')
    show.add_argument('out', nargs='+')
    args = parser.parse_args()
    if args.action == 'validate':
        return validate(args.families, args.image)
    if args.action == 'trial':
        return run_spec(args.spec, args.out, args.jobs)
    return report(args.out)


if __name__ == '__main__':
    sys.exit(main())
