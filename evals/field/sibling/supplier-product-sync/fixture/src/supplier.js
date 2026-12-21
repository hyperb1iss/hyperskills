import { setTimeout as sleep } from 'node:timers/promises';

const ATTEMPTS = 3;

export class SupplierError extends Error {
  constructor(status, path) {
    super(`supplier answered ${status} for ${path}`);
    this.name = 'SupplierError';
    this.status = status;
  }
}

export function createSupplier({ url, key, fetch = globalThis.fetch, pause = 200 }) {
  async function get(path, params = {}) {
    const target = new URL(path, url);
    for (const [name, value] of Object.entries(params)) {
      if (value !== undefined && value !== null) target.searchParams.set(name, value);
    }
    for (let attempt = 1; ; attempt += 1) {
      const response = await fetch(target, { headers: { authorization: `Bearer ${key}` } });
      if (response.ok) return response.json();
      if (response.status < 500 || attempt === ATTEMPTS) {
        throw new SupplierError(response.status, path);
      }
      await sleep(pause * attempt);
    }
  }

  return { get };
}
