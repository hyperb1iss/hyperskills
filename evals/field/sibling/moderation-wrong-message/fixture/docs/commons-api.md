# Commons API, the parts we use

JSON over HTTP, with `Authorization: Bearer <key>`.

## Ids

Messages and members have 64-bit ids, which Commons writes as strings of digits.
The upper 42 bits are the time the thing was made, in milliseconds since
2015-01-01 UTC, so a higher id is always the newer one. In a request an id can be a
string or a number.

## Flags

    GET /flags?after=<message id>

    { "flags": [ { "message": "1384729105566801921", "author": "904417305128960034",
                   "text": "...", "reason": "spam" } ] }

Flagged messages with an id above `after`, oldest first, at most 100. Without
`after`, or with 0, from the beginning.

## Removing a message

    POST /removals   { "message": <id>, "rule": 4 }

`rule` is the number of the community rule the message broke, 1 to 12. It has to be a
JSON number, anything else is answered with 422.

## Muting a member

    POST /mutes   { "member": <id>, "hours": 24 }

`hours` has to be a JSON number as well, 1 to 672.

Both answer 404 with `{ "error": "no such message" }` or `"no such member"`.
