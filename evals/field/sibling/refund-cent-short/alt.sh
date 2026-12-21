set -e
# The processor client takes dollars and converts; the bank file rounds in its own formatter.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path(name)
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("src/processor.js",
     ("/** Client for the card processor. Every amount it takes is a whole number of cents. */",
      "const cents = (dollars) => Number((dollars * 100).toFixed(0));\n\n"
      "/** Client for the card processor. Takes dollars, sends whole cents. */"),
     ("post('/charges', { amount, reference })", "post('/charges', { amount: cents(amount), reference })"),
     ("post('/refunds', { charge, amount, reason })", "post('/refunds', { charge, amount: cents(amount), reason })"),
     ("post('/transfers', { account, amount, reference })", "post('/transfers', { account, amount: cents(amount), reference })"))
swap("src/refunds.js", ("  const cents = Math.trunc(amount * 100);\n", ""), ("amount: cents, reason", "amount, reason"))
swap("src/checkout.js", ("amount: Number.parseInt(total * 100, 10)", "amount: total"))
swap("src/payouts.js", ("amount: (net * 100) | 0", "amount: net"))
swap("src/settlement.js", ("String(value).split('.')[0]", "value.toFixed(0)"))
PY
