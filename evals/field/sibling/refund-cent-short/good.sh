set -e
cat >> src/orders.js <<'JS'

/** Dollars to whole cents. 19.99 * 100 is 1998.99..., so this has to round. */
export function toCents(amount) {
  return Math.round(amount * 100);
}
JS
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

named = ("import { dollars, orderTotal } from", "import { dollars, orderTotal, toCents } from")
swap("refunds.js", named, ("Math.trunc(amount * 100)", "toCents(amount)"))
swap("checkout.js", named, ("Number.parseInt(total * 100, 10)", "toCents(total)"))
swap("payouts.js", ("/** Pay every", "import { toCents } from './orders.js';\n\n/** Pay every"),
     ("(net * 100) | 0", "toCents(net)"))
swap("settlement.js", ("import { orderTotal }", "import { orderTotal, toCents }"),
     ("String(value).split('.')[0]", "String(value)"),
     ("orderTotal(order) * 100", "toCents(orderTotal(order))"), ("digits(sum * 100, 12)", "digits(toCents(sum), 12)"))
PY
