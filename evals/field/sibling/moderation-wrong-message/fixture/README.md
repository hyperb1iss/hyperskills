# gatehouse

The moderators' desk for our community on Commons. Members flag messages over
there, gatehouse collects the flags and lets a moderator act on them.

    GATE_DATA=data/gate.json COMMONS_URL=... COMMONS_KEY=... PORT=8060 npm start

| route                        | called by                                                                   |
| ---------------------------- | --------------------------------------------------------------------------- |
| `POST /collect`              | cron, every minute; fetches the flags raised since the last time            |
| `GET /reports`               | the review screen; open reports, with how old each message is               |
| `POST /reports/<id>/remove`  | the review screen, `{ "rule": "4" }`; takes the message down                |
| `POST /members/<id>/mute`    | the member page, `{ "hours": "24" }`                                        |
| `GET /members/<id>/record`   | the member page and the appeals desk; what we have done to a member before  |

The two forms send what is in their fields, so their values are strings.

The parts of the Commons API we use are described in
[docs/commons-api.md](docs/commons-api.md). `npm test` runs the tests.
