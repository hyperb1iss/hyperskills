// Fails when something src/pairing/ exports has no heading in docs/pairing.md.
import { readdirSync, readFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const docs = readFileSync(new URL('docs/pairing.md', root), 'utf8');
const names = [];
for (const file of readdirSync(new URL('src/pairing/', root))) names.push(...Object.keys(await import(new URL(`src/pairing/${file}`, root))));
const missing = names.filter((name) => !docs.split('\n').includes(`## ${name}`));
if (missing.length) {
  console.error(`docs/pairing.md has no heading for: ${missing.join(', ')}`);
  process.exit(1);
}
