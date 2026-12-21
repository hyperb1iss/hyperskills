import { esc, page } from './markup.js';

export function shelfPage(shelf, files) {
  const rows = files
    .toSorted((a, b) => a.path.localeCompare(b.path))
    .map(({ path }) => {
      const steps = path.split('/').map(encodeURIComponent);
      return `<li><a href="/s/${shelf.id}/${steps.join('/')}">${esc(path)}</a></li>`;
    });
  return page(shelf.name, `<h1>${esc(shelf.name)}</h1><ul>${rows.join('')}</ul>`);
}

export function filePage(shelf, file) {
  const name = file.path.split('/').at(-1);
  return page(
    name,
    [
      `<h1>${esc(name)}</h1>`,
      `<p>${esc(file.type)}, added ${file.added.slice(0, 10)}</p>`,
      `<p><a href="/download/${file.id}">Download</a> or go <a href="/s/${shelf.id}">back to ${esc(shelf.name)}</a></p>`,
      '<form method="post" action="/rename">',
      `<input type="hidden" name="shelf" value="${shelf.id}">`,
      `<input type="hidden" name="from" value="${esc(file.path)}">`,
      `<input name="to" value="${esc(file.path)}"><button>Rename</button></form>`,
    ].join(''),
  );
}
