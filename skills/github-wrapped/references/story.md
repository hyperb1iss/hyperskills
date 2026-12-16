# The story

How to turn a year of records into something the person recognizes as theirs. The numbers are in `year.full.json`; this is the method for reading them.

## Read before you count

Read in this order, and write nothing until the last step.

1. **The shape of the year.** `calendar.by_month` and `prs.by_month` side by side. Where does volume change by a factor of two or more? Mark those months. A trailing year has thirteen month buckets, and its first and last are partial (`days` says how much of each is in the window), so a drop there is the calendar and not the person.
2. **Where the work lived.** `commits.by_repo` and `prs.by_repo`. Which repository took the largest share, and was it there in the first month? `repos.created` dates the arrivals.
3. **What the work was.** Read the pull request titles and commit headlines under `raw`, in date order, for the top three repositories. Titles say what the months were about: a rewrite, a launch, a migration, a long bug.
4. **The turning points.** For each marked month, find what happened in the records: a repository created, a first release, a burst of deletions, a language that appears.
5. **The texture.** `commits.by_weekday_hour`, `calendar.longest_streak`, `longest_break`, `commits.types`, `commits.coauthors`, `prs.under_an_hour_share`. These describe how the person works, which is what makes a card feel personal.
6. **The oddities.** The slowest pull request, the largest deletion, a commit headline that is funny or weary, a release name. One or two of these carry more character than any total.

Then state the year in two sentences without numbers: what it was about, and how it changed. If you cannot, read more titles. Those two sentences are the spine; every card either advances them or is cut.

## Arcs that recur

| Arc               | The data shows                                                         | The story                                         |
| ----------------- | ---------------------------------------------------------------------- | ------------------------------------------------- |
| A project arrives | A repository created mid-year that ends as the largest share           | Before it, the arrival, what it became            |
| A change of trade | The language or commit-type mix shifts between halves of the year      | What the person made at the start against the end |
| Acceleration      | Monthly volume climbs severalfold, often with co-authored share rising | How the way of working changed, not only how much |
| Many small things | No dominant repository; many created; short merge times                | Range: the count of things started and shipped    |
| The long haul     | One repository all year, steady volume, long-lived pull requests       | Persistence: the same problem, month after month  |
| Mostly unseen     | `totals.private_share` above a half                                    | The visible part, and an honest sense of the rest |

Pick one. Two arcs told at once read as a list.

## Cards

Eight to fourteen. Each has one job.

| Kind      | Job                                                  | Fed by                                                                   | Watch for                                                              |
| --------- | ---------------------------------------------------- | ------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| Hook      | Make them tap. A question, a date, a quoted headline | `commits.first`, a headline from `raw`, the first marked month           | Opening on the grand total spends the best number first                |
| Scale     | Establish size once                                  | `totals.contributions`, `calendar.active_days`                           | Two scale cards in a row                                               |
| Place     | Where the year was spent                             | `commits.by_repo`, `prs.by_repo`, `by_language`                          | A top-five list is a table; show the one that mattered and its share   |
| Turn      | The moment the arc bends                             | A marked month, `repos.created`, `releases.items`                        | Needs a real date and a real name                                      |
| Rhythm    | How the person works                                 | `by_weekday_hour`, `peak_hour`, `longest_streak`, `weekend_share`        | "Landed", not "wrote", on squash-merge repositories                    |
| Craft     | What the work was like                               | `commits.types`, `prs.net`, `biggest_deletions`, `median_hours_to_merge` | Lines added as a boast; deletions are the better story                 |
| People    | Who was there                                        | `prs.reviewers`, `reviews.authors`, `commits.coauthors`                  | Only people from public or named repositories; an agent is a co-author |
| Reception | What others did with it                              | `stars.gained`, `stars.best_day`, `issues.most_discussed`                | Skip it when the numbers are small; it is not required                 |
| Oddity    | One strange true thing                               | `prs.slowest`, `commits.latest_night`, a headline                        | Quote exactly                                                          |
| Private   | The part that cannot be named                        | `totals.private_share`, `prs.merged_private`                             | Plain and proud, never coy; no hints at what it was                    |
| Identity  | Name the year in a phrase                            | The two-sentence spine                                                   | A phrase only this year earns, built from its own facts                |
| Summary   | The image people post                                | Four to six of the numbers already shown, the name, the year             | Must read alone, with no card before it                                |

The cover (`data-cover`, 1200x630) is the summary recomposed for a landscape link preview: name, year, the identity phrase, one or two numbers.

## Order

Hook, scale, place, then alternate reveal and texture, so two cards with the same kind of drawing never sit together. The turn belongs in the middle third. The largest reveal sits two or three cards from the end, then identity, then summary. Give a reveal seven seconds and a transition four.

## Copy

- Second person, present or past, short. One line above the number that sets it up, one below that says what it means.
- The meaning line is specific arithmetic or a specific fact: "one merged every 41 minutes of a working day", "it replaced the renderer you started in March". A line like "that's impressive" says nothing.
- Quote headlines, titles, and release names exactly, in their own casing, with quotation marks.
- A joke is welcome when the data makes it: a 3 a.m. headline, a pull request open for four months. A joke the data does not support is a claim.
- No comparison to other developers, no grade, no advice for next year.

## Computed facts: story.json

A comparison or a phrase's number is arithmetic on collected facts. Put it in `story.json`, bind it as `story.<key>`, and keep how it was made beside it, so the build's list of hand-typed numbers stays short and every figure can be rechecked.

```json
{
  "merge_every_minutes": 41,
  "lanterns_share": 0.61,
  "how": {
    "merge_every_minutes": "8 working hours x calendar.active_days x 60 / prs.merged",
    "lanterns_share": "commits.by_repo[0].commits / totals.commits"
  }
}
```

Compute these with a script or a calculator, not in your head; then confirm each against the full file. A number written directly into card text is listed by `build.py` for exactly this check.

The same file is where a value picked out of a long list belongs. An index into `releases.items` or `repos.created` points at a different entry after the next collection, so copy the release name or the date into `story.json` under a key, chosen by repository in a script. Indexes are for the short ranked lists, such as `prs.biggest.0`. A series the collector does not derive, such as one repository's commits by month, is computed from `raw` the same way; it may only draw on public or named repositories.

## Private sources

Titles from hidden repositories, and anything you remember from working with the person, may steer which arc you choose and how much weight the private card gets. They contribute no words. When the year is mostly private, the story is the visible part told well plus one honest card about proportion; do not pad it with guesses about the rest, and suggest `--name-private` for the person's own private projects if naming them would complete the story.
