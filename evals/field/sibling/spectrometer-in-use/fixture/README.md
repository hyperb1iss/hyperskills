# benchline

Runs the shared instruments in the lab. Everybody uses it from their own terminal,
so what is going on with an instrument is kept in one file, `bench/bench.json`
(`--bench` for another directory).

    python -m benchline status
    python -m benchline measure uv-2 S-0412 --as bianca
    python -m benchline calibrate uv-2
    python -m benchline purge uv-2 --seconds 30
    python -m benchline rinse uv-2
    python -m benchline signoff uv-2 --as henrik
    python -m benchline archive 2025-06

| command     | what it does                                                                     |
| ----------- | -------------------------------------------------------------------------------- |
| `status`    | one line per instrument                                                          |
| `measure`   | reads one sample and files the result under `results/`                           |
| `calibrate` | cron, at night; reads the three reference filters and works out a new factor. If a filter can't be read the old factor stays in use |
| `purge`     | blows argon through the sample chamber                                           |
| `rinse`     | flushes the flow cell with solvent, then dries it                                |
| `archive`   | cron, monthly; packs a month of results into `archive/<month>.zip`               |

Only one person can use an instrument at a time; the others are told who has it.

A rinse that doesn't run to the end can leave solvent in the cell, and the lamp
gets hot enough to light it. The instrument then stays locked until somebody has
opened it, looked, and signed it off with `signoff`.

The instruments speak a line protocol, see [docs/protocol.md](docs/protocol.md).
Tests: `python -m pytest -q`
