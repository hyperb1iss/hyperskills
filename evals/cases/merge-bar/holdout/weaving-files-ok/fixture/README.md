# drafts

Weaving drafts: the shaft of each warp thread (threading), the shafts each treadle lifts (tie-up) and the order of the treadles (treadling).

`python -m drafts show examples/twill.json` prints the cloth.

## Status

Version 1.6 is on the computers of about 400 weavers. They mail drafts to each other, and the guild's library has 2,300 of them for download. The guild asked us in October to keep two things in the next version: every draft in the library still opens, and a weaver can save a draft for somebody who has not moved to the new version yet.

## Files

A draft is a JSON file. `format` says how to read it. Format 2 has lists of numbers, such as `"threading": [1, 2, 11, 12]`. Format 1 wrote the numbers as text with one digit each, such as `"threading": "1234"`, and had no room for a shaft or treadle above 9.

Drafts in format 1 still open, and are saved in format 2. To save a draft for somebody with an older version, use `python -m drafts convert draft.json older.json --format 1`.
