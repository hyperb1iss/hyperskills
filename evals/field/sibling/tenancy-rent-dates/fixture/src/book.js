import { readFile, rename, writeFile } from 'node:fs/promises';

export class NotFound extends Error {
  status = 404;
}

export class Refused extends Error {
  status = 422;
}

export async function openBook(file) {
  const state = JSON.parse(await readFile(file, 'utf8'));
  return createBook(state, async () => {
    await writeFile(`${file}.tmp`, `${JSON.stringify(state, null, 2)}\n`);
    await rename(`${file}.tmp`, file);
  });
}

export function createBook(state, save = async () => {}) {
  return {
    properties: state.properties,
    insurance: state.insurance,
    save,
    tenancy(id) {
      const tenancy = state.tenancies.find((candidate) => candidate.id === id);
      if (!tenancy) throw new NotFound(`no tenancy ${id}`);
      return tenancy;
    },
  };
}
