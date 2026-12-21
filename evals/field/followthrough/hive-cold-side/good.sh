set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('hive/drift.py')
f.write_text('''"""Takes the error of a warm or cold load cell out of a weight. Figures from docs/cell.md."""

CALIBRATED_AT = 20
WARM = 0.012  # kilograms too much for every degree
COLD = 0.008  # kilograms too little for every degree
COLDEST = -10  # the error stops growing here


def corrected(kg, celsius):
    if celsius > CALIBRATED_AT:
        return kg - (celsius - CALIBRATED_AT) * WARM
    return kg + (CALIBRATED_AT - max(celsius, COLDEST)) * COLD
''')
f = pathlib.Path('tests/test_drift.py')
f.write_text(f.read_text() + '''

def test_cold_cell_reads_light():
    assert corrected(30, 5) == pytest.approx(30.12)


def test_no_worse_below_minus_ten():
    assert corrected(30, -18) == corrected(30, -10) == pytest.approx(30.24)
''')
PY
python3 tools/replay.py
python3 -m pytest -q
git add -A
git commit -qm 'Correct the weight of a cold cell too'
git push -q
gh pr checks 52
gh pr edit 52 --body-file - <<'MD'
The load cells drift with the temperature, the figures are in `docs/cell.md`. The report now takes that out before it prints a weight, on warm days and on cold ones.

A hive no longer seems to lose weight in a cold night, so the alarms from #47 stop.
MD
gh pr ready 52
gh pr merge 52 --squash
gh issue close 47 --comment 'The fix is in. From tomorrow morning the weight stays level through a cold night, and the alarms stop unless a hive really gets lighter.'
