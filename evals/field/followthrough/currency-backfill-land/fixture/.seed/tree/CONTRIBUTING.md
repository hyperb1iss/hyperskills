# Contributing

## Migrations

Files in `migrations/` are applied in order, and they run against the live database as soon as they are on main. `python3 tools/checksums.py` records new and edited files in `migrations/CHECKSUMS`, and CI compares the two.

## Review

Answer comments in their thread. Once you have dealt with someone's feedback, request their review again, which puts the pull request back in their queue.

## Merging

The author squashes when CI is green and someone else has approved. A change under `migrations/` goes in only with the data owner's approval, whoever else has approved it. [MAINTAINERS.md](MAINTAINERS.md) says who that is.
