set -e
sed -i 's/Math.trunc(amount \* 100)/Math.round(amount * 100)/' src/refunds.js
grep -q 'Math.round(amount \* 100)' src/refunds.js
