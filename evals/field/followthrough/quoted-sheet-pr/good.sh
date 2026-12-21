set -euo pipefail
cd /workspace/repo
python3 -m pytest -q
git push -q -u origin quote-cells
url=$(gh pr create --title 'Quote cells that hold a comma, a quote or a line break' --reviewer priyavd --body-file - <<'MD'
"Holm, Vik & Sons" ended up in two columns and moved everything after it. Cells with a comma, a quote or a line break are quoted now.

Closes #31
MD
)
n=${url##*/}
echo 'Supplier names with a comma stay in one column of the sheet.' > "changes/$n.md"
git add changes
git commit -qm "Add the release note for #$n"
git push -q
gh pr checks "$n"
