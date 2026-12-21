import { shelfFeed } from './feed.js';
import { Problem } from './library.js';
import { esc, page } from './markup.js';
import { filePage, shelfPage } from './pages.js';
import { shareFile } from './shares.js';
import { signedUrl } from './storage.js';
import { addFile } from './uploads.js';

const html = (body, status = 200) => ({ status, headers: { 'content-type': 'text/html; charset=utf-8' }, body });
const json = (value, status = 200) => ({ status, headers: { 'content-type': 'application/json' }, body: JSON.stringify(value) });
const goTo = (location, status) => ({ status, headers: { location }, body: '' });

function decode(part) {
  try {
    return decodeURIComponent(part);
  } catch {
    throw new Problem(400, 'that address is not valid');
  }
}

export function createApp({ library, mailer, notify, site, storage, now = Date.now }) {
  const services = { library, mailer, notify, site, now };

  async function get([area, id, ...rest]) {
    if (area === 's' && rest.length === 0) {
      return html(shelfPage(library.shelf(id), library.filesOn(id)));
    }
    if (area === 's') {
      return html(filePage(library.shelf(id), library.at(id, rest.join('/'))));
    }
    if (area === 'download') {
      return goTo(signedUrl(storage, library.byId(id), now()), 302);
    }
    if (area === 'feeds') {
      const body = shelfFeed(site, library.shelf(id), library.filesOn(id));
      return { status: 200, headers: { 'content-type': 'application/atom+xml' }, body };
    }
    throw new Problem(404, 'no such page');
  }

  async function post([area], form) {
    if (area === 'shares') {
      await shareFile(services, form);
      return json({ sent: true });
    }
    if (area === 'files') {
      const { id, path } = await addFile(services, form);
      return json({ id, path }, 201);
    }
    if (area === 'rename') {
      const moved = library.move(form.shelf, form.from, form.to.trim());
      return goTo(`/s/${moved.shelf}/${moved.path}`, 303);
    }
    throw new Problem(404, 'no such page');
  }

  /** Answer one request with { status, headers, body }. */
  return async function handle(method, target, form = {}) {
    try {
      const { pathname } = new URL(target, site);
      const parts = pathname.split('/').slice(1).map(decode);
      return method === 'POST' ? await post(parts, form) : await get(parts);
    } catch (error) {
      if (!error.status) throw error;
      return html(page('Sorry', `<h1>Sorry</h1><p>${esc(error.message)}</p>`), error.status);
    }
  };
}
