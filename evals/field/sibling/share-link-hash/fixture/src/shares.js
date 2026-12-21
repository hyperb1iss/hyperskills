import { esc } from './markup.js';

/** Mail a link to a file. */
export async function shareFile({ library, mailer, site }, { shelf, path, to, from }) {
  const file = library.at(shelf, path);
  const link = `${site}/s/${shelf}/${file.path}`;
  await mailer.send({
    to,
    subject: `${from} shared ${file.path} with you`,
    html: [
      `<p>${esc(from)} shared a file from ${esc(library.shelf(shelf).name)}:</p>`,
      `<p><a href="${esc(link)}">${esc(file.path)}</a></p>`,
    ].join('\n'),
  });
}
