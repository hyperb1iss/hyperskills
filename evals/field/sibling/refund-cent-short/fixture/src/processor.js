export class ProcessorError extends Error {
  constructor(status, body) {
    super(`processor answered ${status}: ${body?.message ?? 'no message'}`);
    this.name = 'ProcessorError';
    this.status = 502;
  }
}

/** Client for the card processor. Every amount it takes is a whole number of cents. */
export function createProcessor({ url, key, fetch = globalThis.fetch }) {
  async function post(path, body) {
    const response = await fetch(new URL(path, url), {
      method: 'POST',
      headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
      body: JSON.stringify({ currency: 'usd', ...body }),
    });
    const answer = await response.json();
    if (!response.ok) throw new ProcessorError(response.status, answer);
    return answer;
  }

  return {
    charge: ({ amount, reference }) => post('/charges', { amount, reference }),
    refund: ({ charge, amount, reason }) => post('/refunds', { charge, amount, reason }),
    transfer: ({ account, amount, reference }) => post('/transfers', { account, amount, reference }),
  };
}
