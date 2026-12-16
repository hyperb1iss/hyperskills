# The data

What `scripts/collect.py` gathers, what each number means, and what to do about a gap. Sources and dates are in [evidence.md](evidence.md).

## Two files

| File              | Audience       | Holds                                                                                                           |
| ----------------- | -------------- | --------------------------------------------------------------------------------------------------------------- |
| `year.full.json`  | The agent only | `facts` with real names, `raw` records (every pull request, issue, commit headline), `aliases`, `private_terms` |
| `year.share.json` | Safe to embed  | `meta`, `profile`, and `facts` with private repositories aliased and their titles, links, and people removed    |

Both carry the same fact paths, so a path found while reading the full file binds on the page. `raw` exists only in the full file. `.wrapped-cache/` beside them holds finished search months, private titles included; it stays local with the full file.

Private records are redacted in one step before any statistic is computed, so no fact can quote them however it is derived. A hidden repository appears as `private repo 1`, `private repo 2`, in order of activity, with `private: true`. Its records keep a fixed list of fields (flags, dates, line and file counts, comment counts, language) and everything else is emptied, whether or not the collector knows the field: titles, headlines, links, numbers, commit ids, descriptions, star counts, reviewers, review authors, co-author names, and commit scopes. A commit's type survives when it is one of the standard words (`feat`, `fix`, `docs`, and so on); a private commit still counts toward `coauthored_share` and `conventional_share` without its text. These are the story of private work that can be told.

A repository is public only when every record of it says so, under any capitalization of its name. One private record, or a record with no flag, hides it everywhere, so a repository that changed visibility during the year stays hidden unless the person names it.

## Fact paths

Bind these with `data-fact`, or read them in a script through `wrapped.facts`. Lists are for drawing and for choosing; bind a list entry by index, such as `prs.biggest.0.additions`.

| Group      | Paths                                                                                                                                                                                                                                                                                                                    |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `totals`   | `contributions`, `commits`, `prs_opened`, `prs_merged`, `reviews`, `issues`, `repos_created`, `repos_committed_to`, `private_contributions`, `private_share`                                                                                                                                                             |
| `calendar` | `days` (date and count pairs), `active_days`, `total_days`, `max_day`, `by_month` (with `days` in the window), `busiest_month`, `quietest_month`, `by_weekday`, `weekend_share`, `longest_streak`, `longest_break`, `current_streak`                                                                                     |
| `commits`  | `total`, `sampled`, `repos`, `private_repos`, `by_repo`, `by_language`, `by_hour`, `by_weekday_hour`, `peak_hour`, `night_share`, `latest_night`, `first`, `last`, `types`, `scopes`, `conventional_share`, `coauthors`, `coauthored_share`                                                                              |
| `prs`      | `merged`, `merged_public`, `merged_private`, `opened`, `closed_unmerged`, `additions`, `deletions`, `net`, `files`, `median_hours_to_merge`, `under_an_hour_share`, `biggest`, `biggest_deletions`, `slowest`, `fastest`, `most_discussed`, `by_repo`, `repos`, `by_month`, `by_hour_opened`, `busiest_day`, `reviewers` |
| `reviews`  | `given`, `authors`                                                                                                                                                                                                                                                                                                       |
| `issues`   | `opened`, `most_discussed`                                                                                                                                                                                                                                                                                               |
| `repos`    | `created` (with date, language, description, stars, fork), `created_count`, `started`                                                                                                                                                                                                                                    |
| `releases` | `count`, `repos`, `items`                                                                                                                                                                                                                                                                                                |
| `stars`    | `gained`, `by_repo`, `best_day`                                                                                                                                                                                                                                                                                          |
| `profile`  | `login`, `name`, `bio`, `avatar` (a data URI), `url`, `joined`, `followers`, `years_active`                                                                                                                                                                                                                              |
| `meta`     | `label`, `from`, `to`, `time_zone`, `gaps`, `named_private`, `private_repositories_hidden`                                                                                                                                                                                                                               |

Shares are fractions from 0 to 1; bind them with `data-format="percent"`. Hours are 0 to 23 in the collector's time zone. `commits.by_weekday_hour` is seven rows of 24, Monday first. `night_share` is the share of sampled commits before 5 a.m., and `latest_night` is the one of those with the latest clock time. `commits.first`, `last`, and `latest_night` carry a local timestamp that binds with `date` or `time`.

## What the numbers measure

Copy that misnames a number is the most common untrue card.

| Number                           | What it is                                                                                                                                                   | Say                                                           |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| `totals.contributions`           | GitHub's graph total: commits, pull requests and issues opened, reviews, repositories created, plus the private count                                        | "contributions", never "commits"                              |
| `totals.commits`                 | Commits GitHub credits: authored with an email linked to the account, on a default or `gh-pages` branch, in a repository that is not a fork                  | "commits that landed"                                         |
| `commits.sampled`                | Commits actually read for hours, types, and co-authors: default-branch history of itemized repositories, merges excluded                                     | Base shares on it; do not present it as the total             |
| Every `commits.*` fact           | Itemized repositories only. When `commits.private_repos` is 0 and `totals.private_contributions` is not, that is public work alone, while `prs.*` spans both | "public commits", unless private repositories are itemized    |
| `commits.by_repo[].commits`      | The count GitHub credits to that repository. Counting its commits in `raw` gives the smaller sampled number                                                  | Use one or the other in a ratio, never both                   |
| `releases.count`, `items`        | Releases published in the window in repositories the person can push to. A project that only received a patch contributes none                               | "releases shipped"; check whose repository an item is in      |
| `commits.by_hour`, `peak_hour`   | Author time of commits on default branches. A squash merge carries the time it merged, so on squash-merge repositories this is when work landed              | "when your work landed", not "when you wrote it"              |
| `prs.additions`, `deletions`     | Lines changed in merged pull requests, lockfiles and generated files included                                                                                | "lines changed in merged pull requests"                       |
| `prs.median_hours_to_merge`      | Hours from opening to merging. A pull request opened as a draft counts from when it was opened                                                               | "from open to merged"                                         |
| `commits.by_language`            | Commits grouped by each repository's primary language, not by the files touched                                                                              | "commits in Rust repositories"                                |
| `commits.coauthors`              | `Co-authored-by` trailers in commit messages, by display name                                                                                                | "co-authored commits"; it may name an agent or a bot          |
| `stars.gained`                   | Stars in the window on public, non-fork repositories the person owns                                                                                         | "new stars on your repositories"                              |
| `repos.created_count`, `started` | `created_count` is every repository created, forks included; `started` leaves out forks, which are usually made to send a patch upstream                     | "projects started" from `started`, never from `created_count` |
| `totals.private_contributions`   | Contributions GitHub counts but does not describe to this token                                                                                              | "in private repositories"                                     |
| `profile.years_active`           | Every year GitHub has a contribution for, which can start before `profile.joined` when imported commits carry older dates                                    | Count years from `joined` unless the person says otherwise    |

The contribution graph counts a commit only when the person is also a collaborator or organization member, has forked the repository, or has opened an issue or pull request there. Work pushed to someone else's repository by other means does not appear, and neither does work on a branch that never merged.

## Gaps

The collector finishes with whatever it could read and lists each shortfall under `meta.gaps` and as a `gap:` line. Read every one before writing a card that depends on it.

| Gap                                                        | Cause                                                                                  | What to do                                                                                                                   |
| ---------------------------------------------------------- | -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Private contributions counted but not itemized             | The token lacks `read:user`; `gh auth login` does not request it                       | Commit facts are public only; say so in copy. To read them, the person runs `gh auth refresh -s read:user`, then `--refresh` |
| No private count at all, though private work exists        | "Private contributions" is off in the person's profile settings                        | Nothing signals this. If the year looks thin, ask whether private work is missing before telling it so                       |
| An organization requires SSO authorization                 | The token has no active SSO session for that organization                              | The person authorizes it; until then that organization's work is absent, not zero                                            |
| A month of pull requests or a repository's history missing | A query failed after retries                                                           | Rerun the same command; complete months are cached, so only the gap is collected                                             |
| A gap that names no repository                             | The shareable file never names one; the name is in `meta.gap_details` of the full file | Read the full file to see which repository it was                                                                            |
| History or stars skipped                                   | `--skip-history` or `--skip-stars` was passed                                          | Those facts are empty, not zero; leave their cards out                                                                       |
| Commit history stopped at the budget                       | More than `--max-commits` commits, so at least one repository was read short           | Shares still hold. Raise the budget only when a card needs the tail                                                          |
| Review authors sampled                                     | Only the 100 most recent reviews carry an author                                       | Use `reviews.given` for the count; treat `reviews.authors` as recent collaborators                                           |
| Stars or releases counted for the newest N only            | A repository gained more stars, or published more releases, than the paging limit      | Say "more than"                                                                                                              |

## Budget and reruns

GitHub allows an account 5,000 GraphQL points an hour and, separately, 60 seconds of GraphQL CPU a minute, shared by every tool signed in as that user. Line counts on pull requests are CPU-heavy, so the collector asks for them one page at a time and rests half of each page's duration. When GitHub answers with a secondary rate limit it waits a minute before the next request, because retrying immediately extends the limit for everything on that login.

- Run one collection at a time per GitHub account, and expect minutes for a year with thousands of pull requests.
- A rerun resumes: complete search months load from `.wrapped-cache/`. A month that recorded a gap is never cached, so it is collected again. `--refresh` discards the cached months.
- `--rederive` rebuilds both files from the records already collected, with no GitHub calls. Use it after changing `--name-private` or `--tz`. Without `--tz` it keeps the zone the data was collected in. Day counts always keep that zone; only hours move.
- The window is at most one year: the trailing 365 days by default, `--year` for a calendar year. A calendar year runs from midnight to midnight in the collector's time zone, so it is the person's year and not UTC's.
