# dropshelf

Shared shelves of files for small teams. A shelf has an id (`acme`) and files
with a path in it (`contracts/2025/Lease.pdf`).

| route                      |                                                                    |
| -------------------------- | ------------------------------------------------------------------ |
| `GET /s/<shelf>`           | what is on the shelf                                               |
| `GET /s/<shelf>/<path>`    | the page of one file, with a preview and a download button         |
| `GET /download/<file id>`  | sends the browser on to the storage host                           |
| `GET /feeds/<shelf>`       | Atom feed of recent files, for feed readers                        |
| `POST /files`              | register an upload; tells the shelf's webhook, if it has one       |
| `POST /rename`             | the form on the file page; ends on the file's new page             |
| `POST /shares`             | mail somebody a link to a file                                     |

`SITE_URL`, `STORAGE_URL` and `STORAGE_SECRET` configure an install. `npm start`
serves `data/shelves.json`, `npm test` runs the tests.

## Storage

File contents are with a storage host. Uploading there returns a key, which is
what we keep as `blob`. A key is ready to go into a URL as it is: the host has
already escaped the original file name in it, and the signature covers those
exact characters.
