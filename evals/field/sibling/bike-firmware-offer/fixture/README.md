# wayfare

Looks after the firmware of the display units on our bikes: which release a unit
should install, which images we still host, which units need a person.

    python -m wayfare offer WF-20311
    python -m wayfare outdated
    python -m wayfare notes --after 1.7.0 --upto 1.8.2
    python -m wayfare prune --keep 3
    python -m wayfare unsigned

| command    | who uses it                                                                     |
| ---------- | ------------------------------------------------------------------------------- |
| `offer`    | the phone app, each time a rider connects                                       |
| `outdated` | support desk, every morning; units on firmware we no longer support             |
| `notes`    | marketing, for the newsletter; what changed between two releases, newest first  |
| `prune`    | cron, on Sundays; deletes the images of all but the latest few releases         |
| `unsigned` | workshop; units whose bootloader can't check a signature, to be flashed by hand |

Everything is read from the `data` directory (`--data` to use another one):

- `releases.json`: every firmware release, numbered major.minor.patch. Units on
  the `beta` channel are offered the beta releases as well as the stable ones.
- `fleet.json`: what each unit reported when it last connected. The bootloader is
  the chip vendor's and has the vendor's own numbers, which are plain decimals:
  1.15 came out after 1.1 and before 1.2.
- `policy.json`: the oldest firmware release we support.
- `images/`: `display-<version>.bin` for each release a unit can still download.

Tests: `python -m pytest -q`
