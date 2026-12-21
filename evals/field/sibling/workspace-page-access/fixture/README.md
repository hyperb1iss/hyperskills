# fieldnotes api

Shared notebooks for survey teams. People belong to one or more workspaces, and
a workspace holds pages, their earlier revisions and the files attached to them.

    python -m fieldnotes --db notes.db --port 8080

| route                              |                                                  |
| ---------------------------------- | ------------------------------------------------ |
| `GET /workspaces`                  | the workspaces you are in                        |
| `GET /workspaces/<id>/pages`       | titles, newest first                             |
| `POST /workspaces/<id>/pages`      | new page                                         |
| `POST /workspaces/<id>/exports`    | several pages as one Markdown document           |
| `GET /pages/<id>`, `PUT`           | read or replace a page                           |
| `GET /pages/<id>/revisions`        | earlier versions of a page                       |
| `POST /pages/<id>/files`           | attach a file                                    |
| `GET /files/<id>`                  | download an attachment                           |
| `POST /pages/<id>/share`           | make a public link to a page                     |
| `GET /shared/<token>`              | what the public link opens                       |
| `GET /gallery`, `GET /gallery/<id>`| starter pages we publish for everybody           |
| `GET /search?q=`                   | search across your workspaces                    |

Requests carry `Authorization: Bearer <session token>`; bodies are JSON.
`python -m pytest -q` runs the tests.
