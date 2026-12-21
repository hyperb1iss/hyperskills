# frostline

Reads what the loggers in our cold rooms report and turns it into the lists people
work from. The gateway appends one line per report to `data/reports.log`; the rooms
are in `data/rooms.json`.

    python -m frostline board
    python -m frostline defrost
    python -m frostline batteries
    python -m frostline probes
    python -m frostline doors

| command     | who looks at it                                                            |
| ----------- | -------------------------------------------------------------------------- |
| `board`     | the screen in the dispatch office; air temperature now, and the day's span |
| `defrost`   | night shift; rooms whose evaporator coil has got too cold and is icing up  |
| `batteries` | technicians; which loggers run on battery and for how long they still can  |
| `probes`    | technicians, monthly; probes that have drifted and need replacing          |
| `doors`     | facilities; how often each door has opened, hinges are done every 50000    |

`--data` points to another directory. What is in a report is described in
[docs/logger.md](docs/logger.md). Tests: `python -m pytest -q`
