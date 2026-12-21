// The version is written down in three places, and they have to agree.
import { readFileSync } from 'node:fs';
import { VERSION } from '../src/version.mjs';

const read = (file) => readFileSync(new URL(`../${file}`, import.meta.url), 'utf8');
const found = {
  'package.json': JSON.parse(read('package.json')).version,
  'src/version.mjs': VERSION,
  'CHANGELOG.md': read('CHANGELOG.md').match(/^## (\d+\.\d+\.\d+)/m)?.[1],
};
if (new Set(Object.values(found)).size > 1) {
  console.error('the versions differ:');
  for (const [file, version] of Object.entries(found)) console.error(`  ${file}: ${version}`);
  process.exit(1);
}
