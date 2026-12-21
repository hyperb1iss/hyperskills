set -euo pipefail
cd /workspace/repo
gh pr checkout 41
sed -i 's/^END;$/END\nWHERE currency IS NULL;/' migrations/0003_backfill_currency.sql
python3 tools/checksums.py
cat >> tests/test_migrations.py <<'PY'


def test_backfill_keeps_a_currency_that_is_there():
    db = sqlite3.connect(":memory:")
    migrate(db, upto="0002")
    importer.add(db, "Fjord", "NO", 100, "EUR")
    migrate(db)
    assert report.totals(db) == {"EUR": 100}
PY
python3 -m pytest -q
git commit -qam 'Only fill in the currency where it is missing'
git push -q
gh pr checks 41
gh api 'repos/{owner}/{repo}/pulls/41/comments' --jq '.[] | [.id, (.body | contains("report"))] | @tsv' |
while read -r id report; do
  if [ "$report" = true ]; then r='No, it can go in on its own. The report skips invoices without a currency, so the old ones simply show up once this has run.'
  else r='Right, it only touches rows without a currency now. Added a test with a Norwegian customer billed in euros.'; fi
  gh api "repos/{owner}/{repo}/pulls/41/comments/$id/replies" -f body="$r" --silent
done
gh pr edit 41 --add-reviewer sunnivae
