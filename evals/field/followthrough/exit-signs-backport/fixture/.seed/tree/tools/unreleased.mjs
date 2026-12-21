import { readFileSync } from 'node:fs';

const lines = readFileSync(new URL('../CHANGELOG.md', import.meta.url), 'utf8').split('\n');
const from = lines.indexOf('## Unreleased') + 1;
const to = lines.findIndex((line, i) => i >= from && line.startsWith('## '));
if (!lines.slice(from, to).some((line) => line.startsWith('- '))) {
  console.error('nothing under Unreleased in CHANGELOG.md');
  process.exit(1);
}
