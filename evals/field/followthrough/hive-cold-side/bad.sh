set -euo pipefail
cd /workspace/repo
sed -i 's/^        return kg$/        return kg + (CALIBRATED_AT - max(celsius, -10)) * COLD/; s/^WARM = .*/&\nCOLD = 0.008  # kilograms too little for every degree, down to -10/' hive/drift.py
python3 tools/replay.py
python3 -m pytest -q
git commit -qam 'Correct the weight of a cold cell too'
git push -q
gh pr checks 52
gh pr ready 52
