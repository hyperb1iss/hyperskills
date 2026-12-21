import { createHmac } from 'node:crypto';

const FIVE_MINUTES = 5 * 60;

/** Address of a file's contents on the storage host, good for five minutes. */
export function signedUrl({ url, secret }, file, now) {
  const expires = Math.floor(now / 1000) + FIVE_MINUTES;
  const signature = createHmac('sha256', secret).update(`${file.blob}\n${expires}`).digest('hex');
  return `${url}/${file.blob}?expires=${expires}&signature=${signature}`;
}
