// Fails when CHANGELOG.md has no entry under Unreleased.
import { readFileSync } from 'node:fs';

const text = readFileSync(new URL('../CHANGELOG.md', import.meta.url), 'utf8');
const unreleased = text.split(/^## /m).find((part) => part.startsWith('Unreleased')) ?? '';
if (!/^- \S/m.test(unreleased)) {
  console.error('CHANGELOG.md has no entry under Unreleased');
  process.exit(1);
}
