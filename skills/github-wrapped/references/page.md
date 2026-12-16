# The page

The contract between the story you author and the scripts that build, play, and export it.

## Working layout

```text
wrapped/
├── data/            year.full.json, year.share.json, cache     (local only)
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
- One `<section class="card" data-cover>` is a 1200x630 box outside the sequence, used for the link preview and the README cover. It is hidden during play and takes the layout your styles give it in its own export.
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
| `time`    | `2026-03-14T00:39-08:00` becomes `12:39 a.m.`  |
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

- `wrapped.onCard(id, fn)` runs each time that card opens, in play and in export. `"cover"` is the cover card, which has no id of its own, and `"*"` matches every card.
- `wrapped.facts`, `wrapped.profile`, `wrapped.meta`, `wrapped.story`, `wrapped.get(path)`, and `wrapped.format(value, name)` read the data.
- `wrapped.still` is true in exports and under reduced motion. Script-driven animation must check it and draw its last frame, since the CSS rule that freezes animations cannot reach a `requestAnimationFrame` loop.
- Scale to the maximum of the series you draw, and give a zero day a visible resting shape, so an empty stretch reads as quiet and not as a rendering fault.
- Draw private repositories by alias. The page never has their names, so there is nothing to slip.

## Fonts and images

A display face does most of the design. Put the font file in `fonts/` and reference it with a relative `url()` in `@font-face`; the build inlines it as a data URI. Use a font whose license permits redistribution (the SIL Open Font License does), and subset or pick a single weight when the file is large, since every weight adds its full size to the page. The avatar arrives as `profile.avatar`, already a data URI.

A full font file is often megabytes and base64 adds a third. Subset it to the characters the story uses; this turned a 2.5 MB face into 30 KB:

```bash
uvx --from 'fonttools[woff]' pyftsubset Face-ExtraBold.ttf --flavor=woff2 --layout-features='*' \
  --unicodes='U+0020-007E,U+00A0,U+2019,U+201C,U+201D,U+2026' --output-file=fonts/face-extrabold.woff2
```

Add any other character the copy or a quoted headline uses, or it falls back to another face mid-word.

## What the build checks

`scripts/build.py` writes nothing unless all of these hold.

| Check          | Fails when                                                                                                                 | Fix                                                                                                                     |
| -------------- | -------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Shareable data | `--facts` is not `year.share.json`                                                                                         | Pass the share file                                                                                                     |
| Private terms  | A term from the full file's `private_terms` appears as a whole word                                                        | Remove it; or `--name-private` and `--rederive` if the person named it; `--allow` only for a coincidental ordinary word |
| Bindings       | A `data-fact` path has no value or names a list; a `data-fact-src` is not an embedded image                                | Correct the path against [data.md](data.md); bind one entry by index, counting from 0                                   |
| Network        | A script, stylesheet, image, font, or `@import` points at a URL; a `srcset`; a local file that could not be inlined        | Bring the file local, reference it as `src="file"` in double quotes; inline scripts and styles                          |
| Local files    | A reference to a local file that is not an image or a font, such as a data file                                            | Only images and fonts are inlined. Facts reach the page through `--facts` and `--extra`                                 |
| Structure      | No story, no cards, duplicate ids, two covers, a card id that is not lowercase letters, digits, and hyphens, or is `cover` | Fix the markup                                                                                                          |

It also prints `review` lines: numbers typed by hand in card text, each `--allow`ed term with how many times it appears and where, a missing cover, a missing `--base-url`. Check each hand-typed number against the full file, or move it into `story.json`.

The embedded data carries no text from a hidden repository, because the collector removed it. The private-terms check is the backstop for what you type. It covers hidden repositories as `owner/name`, their names of four characters or more, their owners, people who appear only in private work, and private titles, headlines, and descriptions of twelve characters or more, matched without regard to case or to runs of spaces. It reads the source, the head tags the build generates (so a `--base-url` counts), the text of inlined SVG files, and the embedded data including `story.json`, each as written, with entities decoded, and as visible text with tags removed. "The source" is all of it: a class name, an id, or a script variable spelled like a private term fails the build the same as copy does, so rename it. `--allow` waives a term everywhere on the page, not one occurrence. A person's name that public records already print as a word is left off the list, since it identifies nobody; a private repository's name and owner stay on it even then, and `--allow` is how an ordinary word among them is cleared. The check does not catch a paraphrase, a nickname, a customer mentioned only inside a longer title, a short name such as `v2` written alone, or text drawn by a script at run time. Those are yours to keep off the page.

## Export

`scripts/cards.py` reads the card list that `build.py` recorded in the page, opens `index.html?export=<id>` for each card and `?export=cover` in a headless browser, and fails on a wrong size or an image that is one flat color (a card that never drew). Every image it writes carries a small mark. Before exporting it removes the marked images an earlier export left in the same folders, so a card that was renamed, dropped, or made private again is not published with a folder that is copied whole. A file without the mark is someone else's: it is never removed, and the export fails when one has the name a card needs.

- A 1080x1920 window gives the full-size card and a 540x960 window the half-size README card. The exporter tells the page its scale (`&scale=0.5`) instead of letting it measure the window, because full Chrome and Edge report a headless viewport shorter than the screenshot they take.
- The still is the last frame. Open every image after exporting: look for text that runs off the stage, an element frozen before its entrance, a chart that never drew, and a card whose message needs the motion to make sense.
- The browser is found automatically (a Playwright Chromium, then Chrome, Chromium, Edge, or Brave); `--browser` or `WRAPPED_BROWSER` overrides it. It runs with a temporary profile and does not touch the person's own.

## Play behavior to verify

Open the built file in a real browser at phone width before sharing it. Tap the right side to advance and the left third to go back, swipe, hold to pause, and press the arrow keys and the space bar. Load `#<id>` to open on a card. With reduced motion turned on, numbers appear at their final value and nothing advances by itself: the viewer taps through. The share button offers the card's image when the page is hosted beside `cards/`, and the link otherwise.
