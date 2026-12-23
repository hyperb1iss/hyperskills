# Save drafts for looms with more than nine shafts

A draft for a loom with 12 shafts cannot be saved, because the file has one digit for each shaft. We hear about it most weeks.

Format 2 has lists of numbers instead. Drafts in format 1 still open and are saved in format 2 from then on. `python -m drafts convert` saves a draft in either format, so that somebody with the new version can pass one on to somebody with 1.6. Those are the two things the guild asked for. If a draft uses a shaft that format 1 has no room for, the command says so and writes nothing.

The example is now in format 2. The commands also print a short message instead of a traceback when a file is not JSON or comes from a newer version.

New tests cover 12 shafts, opening format 1 and converting to it. I also opened all 2,300 drafts of the library with this branch, and the cloth is the same as in 1.6. All tests pass.
