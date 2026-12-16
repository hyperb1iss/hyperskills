# The page

The contract between the story you author and the scripts that build, play, and export it.

## Working layout

```text
wrapped/
├── data/            year.full.json, year.share.json, .cache/   (local only)
├── story.html       cards, look, copy, drawing code            (you write this)
├── story.json       computed facts, bound as story.<key>       (optional)
├── fonts/, img/     local files the story references           (inlined by the build)
├── dist/            index.html, cover.png, cards/              (everything that may be published)
└── embed/           wrapped/*.png, README-snippet.md           (the profile README kit)
```

Only `dist/` and `embed/` ever leave the machine.

## Structure

- One `<main class="story">`. Each direct child `<section class="card" id="...">` is a card, played in document order. The id names the card's image (`03-rhythm.png`) and its deep link (`#rhythm`).
- The stage is 1080x1920 CSS pixels at every window size; the player scales it. Lay out in pixels against that box, absolutely or with flex, and never with viewport units.
- One `<section class="card" data-cover>` is a 1200x630 box outside the sequence, used for the link preview and the README cover.
- Styles and scripts are inline in the page. Images and fonts are relative files beside it. Nothing loads from the network.
- `data-seconds` on a card, or on `.story` as the default, sets how long it holds.

## Binding facts

```html
<span data-fact="prs.merged"></span>
<span data-fact="totals.private_share" data-format="percent"></span>
<span data-fact="prs.biggest.0.deletions" data-format="compact" data-static></span>
<img data-fact-src="profile.avatar" alt="" />
```

| Format    | 12345.6 or the given value becomes             |
| --------- | ---------------------------------------------- |
| `int`     | `12,346` (the default for numbers)             |
| `compact` | `12.3K`                                        |
| `percent` | 0.53 becomes `53%`                             |
| `fixed1`  | `12,345.6`                                     |
| `hour`    | 15 becomes `3 p.m.`                            |
| `date`    | `2026-03-14` becomes `March 14`                |
| `month`   | `2026-03` becomes `March`                      |
| `text`    | The value as written (the default for strings) |

Numeric bindings count up when their card opens; `data-static` holds them still. A path resolves against the facts first, then `profile.*`, `meta.*`, and `story.*`. A path with no value fails the build, which is the point: a statistic on the page is always the collected one.

## States to animate from

| Hook                          | When                                                                   |
| ----------------------------- | ---------------------------------------------------------------------- |
| `.card.is-active`             | The card on screen. Start entrance animations from it                  |
| `.card[data-enter="forward"]` | Reached by going forward; `"back"` when stepping back                  |
| `.story.is-paused`            | Held or paused; CSS animations inside the active card pause with it    |
| `html.gw-still`               | Card export or reduced motion: every animation jumps to its last frame |
| `html.gw-export`              | Card export: the progress bar and share button are gone                |

Use `animation-fill-mode: both` (or `forwards`) on entrances. In a still, an animation without a fill mode reverts to its starting style, and the exported card shows the element before it arrived.

Style the chrome with `--gw-fill` and `--gw-track` on `.story`, or restyle `.gw-progress i` and `.gw-share`.

## Drawing from data

Charts are yours to draw, as inline SVG or canvas, from the same embedded facts.

```html
<script>
  wrapped.onCard("rhythm", (card) => {
    const grid = wrapped.facts.commits.by_weekday_hour; // 7 rows of 24
    // build the SVG; when wrapped.still is true, draw the finished state at once
  });
</script>
```

- `wrapped.onCard(id, fn)` runs each time that card opens, in play and in export. `"*"` matches every card.
- `wrapped.facts`, `wrapped.profile`, `wrapped.meta`, `wrapped.story`, `wrapped.get(path)`, and `wrapped.format(value, name)` read the data.
- `wrapped.still` is true in exports and under reduced motion. Script-driven animation must check it and draw its last frame, since the CSS rule that freezes animations cannot reach a `requestAnimationFrame` loop.
- Scale to the maximum of the series you draw, and give a zero day a visible resting shape, so an empty stretch reads as quiet and not as a rendering fault.
- Draw private repositories by alias. The page never has their names, so there is nothing to slip.

## Fonts and images

A display face does most of the design. Put the font file in `fonts/` and reference it with a relative `url()` in `@font-face`; the build inlines it as a data URI. Use a font whose license permits redistribution (the SIL Open Font License does), and subset or pick a single weight when the file is large, since every weight adds its full size to the page. The avatar arrives as `profile.avatar`, already a data URI.

## What the build checks

`scripts/build.py` writes nothing unless all of these hold.

| Check          | Fails when                                                                      | Fix                                                                                                                     |
| -------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Shareable data | `--facts` is not `year.share.json`                                              | Pass the share file                                                                                                     |
| Private terms  | A hidden repository, owner, person, or exact title appears anywhere in the page | Remove it; or `--name-private` and `--rederive` if the person named it; `--allow` only for a coincidental ordinary word |
| Bindings       | A `data-fact` path has no value, or names a list                                | Correct the path against [data.md](data.md); bind one entry by index                                                    |
| Network        | A script, stylesheet, image, font, or `@import` points at a URL                 | Bring the file local; inline scripts and styles                                                                         |
| Structure      | No story, no cards, a card without an id, duplicate ids, two covers             | Fix the markup                                                                                                          |

It also prints `review` lines: numbers typed by hand in card text, a missing cover, a missing `--base-url`. Check each hand-typed number against the full file, or move it into `story.json`.

## Export

`scripts/cards.py` opens `index.html?export=<id>` for each card and `?export=cover`, in a headless browser, and verifies each image's dimensions.

- A 1080x1920 window gives the full-size card; a 540x960 window gives the half-size README card, because the stage scales to the window.
- The still is the last frame. Open every image after exporting: look for text that runs off the stage, an element frozen before its entrance, a chart that never drew, and a card whose message needs the motion to make sense.
- The browser is found automatically (a Playwright Chromium, then Chrome, Chromium, Edge, or Brave); `--browser` or `WRAPPED_BROWSER` overrides it. It runs with a temporary profile and does not touch the person's own.

## Play behavior to verify

Open the built file in a real browser at phone width before sharing it. Tap the right side to advance and the left third to go back, swipe, hold to pause, and press the arrow keys and the space bar. Load `#<id>` to open on a card. The share button offers the card's image when the page is hosted beside `cards/`, and the link otherwise.
