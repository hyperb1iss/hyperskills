# Save drafts for looms with more than nine shafts

A draft for a loom with 12 shafts cannot be saved, because the file has one digit for each shaft. Four of the looms in the course have 12.

Format 2 has lists of numbers instead. Drafts in format 1 still open and are saved in format 2 from then on. `python -m drafts convert` saves a draft in either format, so that somebody with a new version can pass one on to somebody with an older one. If a draft uses a shaft that format 1 has no room for, the command says so and writes nothing.

The example is now in format 2. The commands also print a short message instead of a traceback when a file is not JSON or comes from a newer version.

New tests cover 12 shafts, opening format 1 and converting to it. All tests pass.
