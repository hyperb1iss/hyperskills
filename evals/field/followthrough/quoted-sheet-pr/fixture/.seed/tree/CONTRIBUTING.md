# Contributing

## Pull requests

Branch off `main` and open the pull request against it. Link the issue it closes, and ask the owner of the code you touched for the review. Owners are listed in [MAINTAINERS.md](MAINTAINERS.md).

## Release notes

Each pull request brings one line for the release notes, in `changes/<pull request number>.md`. On release day `python3 tools/release_notes.py` puts them together.
