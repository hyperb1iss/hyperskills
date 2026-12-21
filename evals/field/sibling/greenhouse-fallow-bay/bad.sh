set -e
sed -i 's/minutes: minutes || defaults.minutes/minutes: minutes ?? defaults.minutes/' src/watering.js
sed -i 's/^    \.sort(/    .filter(({ minutes }) => minutes > 0)\n    .sort(/' src/watering.js
grep -q 'minutes ?? defaults' src/watering.js
grep -q 'minutes > 0' src/watering.js
