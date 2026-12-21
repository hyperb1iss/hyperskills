# fernhouse

Works out what a greenhouse should do from two files: the site file, which the
growers edit, and the readings, which the bus gateway rewrites every minute.

| command             | runs                                                                   |
| ------------------- | ---------------------------------------------------------------------- |
| `fernhouse water`   | cron, 04:00; the valve timer takes its programme for the day from this |
| `fernhouse mix`     | cron, 04:00; feed strength per bay, for the dosing pump                |
| `fernhouse heat`    | every minute; heating on or off per bay                                |
| `fernhouse dry`     | every hour; bays to look at now, driest first, sent to the growers     |
| `fernhouse usage`   | Mondays; litres each bay has used since the meters were last cleared   |

Output is one line per bay with tabs in between.

The files are `data/site.json` and `data/readings.json`, or whatever
`FERNHOUSE_SITE` and `FERNHOUSE_READINGS` point to. Both are described in
[docs/files.md](docs/files.md). `npm test` runs the tests.
