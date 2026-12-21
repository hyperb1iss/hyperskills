import { readFile, rename, writeFile } from 'node:fs/promises';

export class NotFound extends Error {
  status = 404;
}

export async function openDesk(file) {
  const state = JSON.parse(await readFile(file, 'utf8'));
  return createDesk(state, async () => {
    await writeFile(`${file}.tmp`, `${JSON.stringify(state, null, 2)}\n`);
    await rename(`${file}.tmp`, file);
  });
}

export function createDesk(state, save = async () => {}) {
  return {
    state,
    save,
    report(id) {
      const report = state.reports.find((candidate) => candidate.id === id);
      if (!report) throw new NotFound(`no report ${id}`);
      return report;
    },
  };
}
