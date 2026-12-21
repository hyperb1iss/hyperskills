export class WebError extends Error {
  constructor(url, status) {
    super(`${url} answered ${status}`);
    this.name = 'WebError';
    this.status = status;
  }
}

async function request(url, options) {
  const response = await fetch(url, { signal: AbortSignal.timeout(20_000), ...options });
  if (!response.ok) throw new WebError(url, response.status);
  return response;
}

export async function getJson(url) {
  return (await request(url)).json();
}

export async function getBytes(url) {
  return Buffer.from(await (await request(url)).arrayBuffer());
}

export async function sendJson(method, url, body) {
  await request(url, {
    method,
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
  });
}
