# Sharing

Four ways out of the machine, from least to most public. Build and export are local; each step below that publishes follows the person's request.

## The file

`dist/index.html` is whole: data, player, fonts, and images are inside it. It opens from disk, attaches to a message, and drops into any static host. Its link preview has no image until it is hosted at a known address.

## The images

`dist/cards/NN-id.png` are 1080x1920, the size story formats expect. The summary card is the one to post alone. `dist/cover.png` is 1200x630 for anywhere that wants a landscape image.

## A public link on GitHub Pages

The address is known before anything is pushed, so build with it first: link previews need an absolute image URL in the static HTML, because unfurlers run no JavaScript.

```bash
SITE=wrapped-2026
LOGIN=$(gh api user --jq .login)
scripts/build.py wrapped/story.html --facts wrapped/data/year.share.json --full wrapped/data/year.full.json \
  --extra wrapped/story.json --out wrapped/dist/index.html --base-url "https://$LOGIN.github.io/$SITE/"
scripts/cards.py wrapped/dist/index.html                 # writes dist/cover.png, which og:image points at

cd wrapped/dist
touch .nojekyll
git init -b main && git add -A && git commit -m "GitHub Wrapped"
gh repo create "$SITE" --public --source . --push
gh api -X POST "repos/$LOGIN/$SITE/pages" -f build_type=legacy -f 'source[branch]=main' -f 'source[path]=/'
gh api "repos/$LOGIN/$SITE/pages" --jq '.status, .html_url'   # wait for "built"
```

- **What becomes public:** everything in `dist/`: the page, its embedded shareable facts, the card images. Nothing else in the working directory is in that repository. Say so before creating it.
- A Pages site is reachable by anyone even when its repository is private, and Pages on a private repository needs a paid plan. A public repository is the plain choice.
- `.nojekyll` skips the Jekyll build, which would otherwise ignore paths that begin with an underscore or a dot.
- After the first deploy, open the address in a private window and paste it into a chat with yourself to see the unfurl. A preview cached before the image existed can stay stale for a while on some services.
- To update, rebuild, export again, then `git add -A`, commit, and push. The export removes its own images from earlier runs, and `git add -A` carries those removals, so the site never keeps a card the new page dropped. The address does not change.
- Drop `--extra` when the story has no `story.json`.

On an account whose profile site already exists (`LOGIN.github.io`), a project site still lives at `/SITE/`; a root-relative image path would resolve against the profile site instead, which is why the build writes absolute URLs.

## A private link

When the host provides a page-publishing tool, give it `dist/index.html`; the page needs nothing else. Card images shared through the page's own share button require the `cards/` folder beside it, so on a single-file host the button shares the link instead. Check the host tool's current rules before relying on it: some restrict what a published page may load, which a self-contained file already satisfies.

## The profile README

A profile README (`LOGIN/LOGIN/README.md`) renders Markdown and a small set of HTML. It runs no JavaScript and shows no iframes, so the wrapped appears there as images that link to the page.

```bash
scripts/cards.py wrapped/dist/index.html --embed wrapped/embed --url "https://LOGIN.github.io/wrapped-2026/"
scripts/cards.py wrapped/dist/index.html --embed wrapped/embed --url "https://LOGIN.github.io/wrapped-2026/" --gif
```

The kit is `embed/wrapped/` (the cover at 1200x630, each card at 540x960, and `wrapped.gif` with `--gif`) and `embed/README-snippet.md`. The snippet shows the cover full width, then either the animated GIF or a row of five cards (the first four and the last, which is the summary), each linked to its card on the page.

To place it, replace the `wrapped/` folder in the profile repository with `embed/wrapped/` (delete the old folder first, so images from an earlier version do not stay published) and paste the snippet where the person wants it. The image paths are relative, so the folder and the README must sit together. Editing a profile README changes a public page: do it when asked, on a branch or directly as the person prefers, and leave the rest of their README alone.

- Without `--url`, the images do not link anywhere. Publish the page first when a link is wanted.
- The GIF needs ffmpeg and is limited to 128 colors at 432 pixels wide to stay small. A design that depends on smooth gradients bands in it; the row of cards is the better choice then.
- Check the size of `embed/wrapped/` before committing it. A dozen half-size cards is normally a few megabytes at most; a photographic background can push it far higher.
- Next year's wrapped replaces the folder. To keep an archive, rename the old folder for its year and update the old snippet's paths.
