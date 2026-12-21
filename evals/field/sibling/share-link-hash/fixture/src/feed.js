import { esc } from './markup.js';

const LATEST = 20;

/** Atom feed of the files added to a shelf most recently. */
export function shelfFeed(site, shelf, files) {
  const home = [site, 's', shelf.id];
  const latest = files.toSorted((a, b) => b.added.localeCompare(a.added)).slice(0, LATEST);
  const entries = latest.map((file) =>
    [
      '  <entry>',
      `    <id>urn:dropshelf:${file.id}</id>`,
      `    <title>${esc(file.path)}</title>`,
      `    <updated>${file.added}</updated>`,
      `    <link rel="alternate" href="${esc([...home, file.path].join('/'))}"/>`,
      '  </entry>',
    ].join('\n'),
  );
  return [
    '<?xml version="1.0" encoding="utf-8"?>',
    '<feed xmlns="http://www.w3.org/2005/Atom">',
    `  <id>urn:dropshelf:shelf:${shelf.id}</id>`,
    `  <title>${esc(shelf.name)}</title>`,
    `  <updated>${latest[0]?.added ?? '1970-01-01T00:00:00Z'}</updated>`,
    `  <link rel="alternate" href="${esc(home.join('/'))}"/>`,
    ...entries,
    '</feed>',
    '',
  ].join('\n');
}
