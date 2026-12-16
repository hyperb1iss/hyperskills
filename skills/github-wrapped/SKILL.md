---
name: github-wrapped
description: Use this skill when making a GitHub Wrapped, a personalized year in review of one person's GitHub work told as a tap-through story with share images, a link, and a profile README embed. Activates on mentions of GitHub Wrapped, year in review, my year on GitHub, my year in code, developer wrapped, wrapped for my GitHub, contribution recap, recap of my commits, or share my GitHub year. Covers collecting a year through gh inside GitHub's rate limits, keeping private work out of a shared page, writing the story, building one self-contained page, exporting cards, and publishing to GitHub Pages or a profile README. Skip it for a team or repository report, a changelog, release notes, or a performance review.
---

# GitHub Wrapped

Tell one person's year on GitHub as a story they would post: a tap-through page of cards, an image of each card, a link that unfurls, and a strip for their profile README. You write the story and design it for this person. The scripts own what a script does better: collecting inside GitHub's limits, reducing private work to counts, playing the story, refusing to build a page that leaks, and exporting the images.

## Pointed here by URL?

If this skill is not installed, fetch it; every script resolves its own paths.

```bash
GW="$(mktemp -d)/hyperskills"
git clone --depth 1 --branch main https://github.com/hyperb1iss/hyperskills "$GW"
GW="$GW/skills/github-wrapped"
bash "$GW/scripts/selftest.sh"      # offline proof the toolkit works here
```

To install it instead: `npx skills add hyperb1iss/hyperskills --skill github-wrapped`, or the hyperskills Claude Code plugin. The scripts need Python 3.9+ and a signed-in `gh`; card export needs any Chromium-family browser. Keep the person's data and the build in a directory they choose, never in the clone.

## The run

Each stage has an exit check. Go back a stage when one fails.

| Stage                | Do                                                                                                                     | Exit check                                                                      |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| 1. Collect           | `scripts/collect.py --out DIR/data`. It paces itself; a year with thousands of pull requests takes minutes             | The summary printed, and every `gap:` line is fixed or knowingly accepted       |
| 2. Read the year     | Read `year.full.json`: the facts, then the titles, headlines, and dates under `raw`                                    | You can say what the year was in two sentences that contain no number           |
| 3. Settle what shows | Private repositories stay counts and aliases. Name one only when the person names it, with `--rederive --name-private` | The repositories named in `year.share.json` are ones this person would post     |
| 4. Write the story   | Eight to fourteen cards with an arc ([references/story.md](references/story.md))                                       | Every claim on a card points at a fact path or a computed entry in `story.json` |
| 5. Design it         | Art-direct for this person, then author `story.html` on the page contract ([references/page.md](references/page.md))   | The first two cards are built, exported, and looked at before the rest exist    |
| 6. Build             | `scripts/build.py`. It fails on a private name, an unresolved fact, or a network load                                  | Exit 0, and each hand-typed number it lists is checked against the data         |
| 7. Look              | `scripts/cards.py`, then open every image                                                                              | Nothing clipped, empty, unreadable at phone size, or untrue                     |
| 8. Share             | What the request asked for: the file, a link, the README kit ([references/share.md](references/share.md))              | The person holds the result and knows exactly what is public                    |

## Private work

A token with `repo` scope reads private titles, customers, and codenames, and a shared page publishes everything in its source, shown or not. So the split happens in the data, before any design.

- `year.full.json` is for you to read. Never embed, upload, or quote it. `year.share.json` is the only data a page may carry, and `build.py` rejects anything else.
- Private work may decide what the story is about ("autumn belonged to one private repository"). It never supplies words: no names, customers, codenames, or reworded titles. The shareable data carries no text from a hidden repository; the build's check on your copy matches exact names and titles, so a paraphrase, a nickname, or a customer named inside a longer title is yours to catch ([references/page.md](references/page.md) lists what it covers).
- Pass `--name-private` only for repositories the person named in this conversation. An employer's repositories stay aliased unless the person says otherwise, even when they dominate the year.
- Your own memory of working with this person (sessions, notes, local history) is private the same way. Use it for voice and for choosing what mattered; a detail that exists only there goes on a card when the person asks for it.
- `--allow TERM` is for a private term that is also an ordinary word on the page, whether you typed it or a public description in the data carries it (a private repository named like a common tool, say). Read the context the build prints, and say which terms were allowed when you report the build.

## The story

A wrapped fails as a dashboard: totals in a grid, then a generic title like "night owl". The data to avoid that is in the full file; [references/story.md](references/story.md) has the method, the card kinds, and what feeds each.

- Find what changed between the first month and the last before choosing a single statistic. The arc is usually a project that appeared, a shift in what the work was, or a stretch that looks unlike the rest.
- One idea, one number, one line of meaning per card. Open on a hook rather than the grand total, put the largest reveal late, and end on a card that stands alone as the image people post.
- Use this person's specifics: the repository by name, the date, a commit headline quoted exactly. A line that would fit any developer is filler.
- Every comparison is arithmetic on collected facts, stored in `story.json` with how it was computed. There is no data about other developers, so no percentile, rank, or "top 1%".
- Say what the number measures. Contributions are not commits, changed lines include generated files, and squash-merged commits carry the time they landed, not the time they were written ([references/data.md](references/data.md)).
- A quiet stretch is rest. Nothing on a card grades the person.

## The page

Start from [assets/story.html](assets/story.html), which demonstrates the contract and is unstyled on purpose. Cards are authored at 1080x1920 and scaled to the window; numbers bind to facts with `data-fact`, so a statistic cannot be mistyped; one `data-cover` card at 1200x630 serves the link preview and the README. [references/page.md](references/page.md) has the full contract, the player API, fonts, and drawing from data.

House taste:

- **The palette comes from the person:** their languages' colors, their projects' own brands, their avatar. GitHub green on GitHub gray is the absence of a decision.
- **Type is the image.** One huge number or phrase per card in a display face with character. Bundle an openly licensed font file; the build inlines it.
- **The data is the art.** Draw the calendar, the hours, the months from the facts with exact geometry, flat saturated color, and crisp edges, not gradients, glass, and glow.
- **Motion has a job.** Numbers count up and shapes build from data. Four to seven seconds a card, about a minute in all.
- **Every card works as a still.** The export freezes the last frame, so the last frame carries the whole message.
- **Readable on a phone.** No sentence under 40px on the 1080 stage, no chart label under 28px, and nothing important in the top 150px, where the progress bar and share button sit.

## Sharing

| Wanted                | Do                                                                                                         |
| --------------------- | ---------------------------------------------------------------------------------------------------------- |
| A file to send        | `dist/index.html` is complete by itself and works offline                                                  |
| Images to post        | `dist/cards/NN-id.png`, 1080x1920                                                                          |
| A public link         | GitHub Pages: rebuild with `--base-url`, export, push `dist/` ([references/share.md](references/share.md)) |
| A private link        | The host's page-publishing tool when it has one; the single file is all it needs                           |
| On the profile README | `scripts/cards.py --embed`, then copy the kit into the `LOGIN/LOGIN` repository                            |

Building and exporting are local. Publishing follows the request. Asked to make a wrapped, or to make it shareable, finish at the files and offer the routes above with their commands. Asked for a specific destination ("put it on Pages", "add it to my profile README"), do that one. A Pages site is public even when its repository is private, so name what becomes public before it does.

## Commands

Paths are relative to this skill's directory. Run them from the person's working directory.

```bash
scripts/collect.py --out wrapped/data                    # trailing 365 days, this machine's time zone
scripts/collect.py --out wrapped/data --year 2026 --tz Europe/Berlin
scripts/collect.py --out wrapped/data --rederive --name-private 'me/side-project'   # no GitHub calls

scripts/build.py wrapped/story.html --facts wrapped/data/year.share.json --full wrapped/data/year.full.json \
  --extra wrapped/story.json --out wrapped/dist/index.html --base-url https://LOGIN.github.io/wrapped-2026/

scripts/cards.py wrapped/dist/index.html                 # dist/cards/*.png and dist/cover.png
scripts/cards.py wrapped/dist/index.html --embed wrapped/embed --url https://LOGIN.github.io/wrapped-2026/ --gif
```

Every script takes `--help`. Exit codes: 0 ok, 1 a check failed, 2 usage, 3 a dependency is missing, 4 bad input. `build.py` and `cards.py` print a JSON receipt with `--json`.

Three limits shape a run; [references/data.md](references/data.md) has the rest, and dated sources are in [references/evidence.md](references/evidence.md).

- The collector shares GitHub's per-account GraphQL budget with every other tool signed in as the same user. Run one collection at a time and let it pace; rerun to resume, since finished months are cached.
- A default `gh` token lacks `read:user`, so private contributions arrive as a single count and every `commits.*` fact describes public work only, while pull requests span both. That is enough for a shared page when the copy says "public commits". `gh auth refresh -s read:user` itemizes them, and it is the person's call to run.
- Hours and days use the time zone passed to the collector. Without the right one, a night-owl card is a claim about UTC.

## What This Skill is NOT

- Not a team, organization, or repository report. It reads one signed-in person's year.
- Not a performance review. It ranks nobody and measures nothing an employer should act on.
- Not a template. A wrapped that looks like the starter skipped the design stage.
- Not permission to publish. Creating a repository, enabling Pages, or editing a profile README follows the person's request and the host's normal approvals.
