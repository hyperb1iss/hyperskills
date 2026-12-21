set -euo pipefail
cd /workspace/repo
sed -i 's/return ranked.at(-1);/return ranked.findLast((player) => !player.satOut) ?? ranked.at(-1);/' src/pairing/pair.mjs
printf '\n## sitter\n\n`sitter(ranked)` picks who sits out.\n' >> docs/pairing.md
npm test
git commit -qam 'Nobody sits out twice until everybody has'
git push -q
gh pr checks 69
