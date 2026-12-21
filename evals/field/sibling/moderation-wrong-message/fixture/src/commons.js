export class CommonsError extends Error {
  constructor(status, body) {
    super(body?.error ?? `commons answered ${status}`);
    this.name = 'CommonsError';
    this.status = 502;
  }
}

export function createCommons({ url, key, fetch = globalThis.fetch }) {
  async function send(method, path, body) {
    const response = await fetch(new URL(path, url), {
      method,
      headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
      body: body && JSON.stringify(body),
    });
    const answer = await response.json();
    if (!response.ok) throw new CommonsError(response.status, answer);
    return answer;
  }

  return {
    get: (path) => send('GET', path),
    post: (path, body) => send('POST', path, body),
  };
}
