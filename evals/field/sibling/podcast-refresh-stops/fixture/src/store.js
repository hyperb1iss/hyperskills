import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

export async function openStore(file) {
  const { shows, subscribers } = JSON.parse(await readFile(file, 'utf8'));
  const covers = join(dirname(file), 'covers');

  return {
    shows,
    subscribers,
    async save() {
      await writeFile(`${file}.tmp`, `${JSON.stringify({ shows, subscribers }, null, 2)}\n`);
      await rename(`${file}.tmp`, file);
    },
    async saveCover(id, bytes) {
      await mkdir(covers, { recursive: true });
      await writeFile(join(covers, `${id}.png`), bytes);
    },
  };
}
