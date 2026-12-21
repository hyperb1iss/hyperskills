# earshot

A directory of small independent podcasts. The shows are hosted all over the place;
earshot fetches what they publish, puts it on one site and mails subscribers what's
new.

| command             | cron             | what it does                                                       |
| ------------------- | ---------------- | ------------------------------------------------------------------ |
| `earshot refresh`   | nightly          | looks for new episodes in every show's feed                        |
| `earshot covers`    | nightly          | fetches every show's cover art into `data/covers`                  |
| `earshot plays`     | hourly           | asks every show's host how often it has been played                |
| `earshot digest`    | Fridays          | mails each subscriber the episodes of the last seven days          |
| `earshot publish`   | after `refresh`  | puts the directory on the site                                     |

Other people's servers are down, slow or gone on any given night, and there is
always somebody whose mailbox has been closed. The commands print one line per
problem to the cron log, which Noemi reads in the morning.

`publish` sends the directory to the site letter by letter and then switches the site
over to it. The letters link to each other, so the site only ever switches to a
complete set. When that doesn't work out, yesterday's directory stays up.

Settings: `EARSHOT_DATA` (default `data/earshot.json`), `MAIL_URL` and `SITE_URL`.
`npm test` runs the tests.
