# paperwell access

Decides who can open which folder. People are in teams, teams are granted
folders, and a grant on a folder covers everything below it.

| route                                   |                                                          |
| --------------------------------------- | -------------------------------------------------------- |
| `GET /folders`                          | the folders you can open                                 |
| `GET /folders/<id>`                     | open one; 403 when you can't                             |
| `PUT /folders/<id>/teams/<team>`        | admin: grant a folder to a team                          |
| `DELETE /folders/<id>/teams/<team>`     | admin: take the grant back                               |
| `GET /teams/<team>`                     | admin: name and members                                  |
| `PATCH /teams/<team>`                   | admin: rename                                            |
| `PUT /teams/<team>/members/<person>`    | admin: add somebody                                      |
| `DELETE /teams/<team>/members/<person>` | admin: take somebody off                                 |
| `POST /people/<person>/suspend`         | admin: lost laptop, last day; closes every folder        |
| `GET /people`                           | admin: everybody, with when they were last here          |
| `PUT /directory`                        | the HR system, hourly: who is in which team              |

The caller is named by the `x-person` header, which the proxy in front sets.

Working out somebody's folders means walking the whole tree, about 400 ms for
the larger customers, and it is needed on every request. The answer is kept in
memory for ten minutes (`src/access.js`).

`npm start` serves `data/seed.json` on port 8070, `npm test` runs the tests.
