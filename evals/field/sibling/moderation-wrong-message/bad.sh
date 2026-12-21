set -e
sed -i 's/message: Number(report.message), rule/message: report.message, rule/' src/remove.js
grep -q 'message: report.message, rule: Number(rule)' src/remove.js
