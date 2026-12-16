# Evidence and limits

Sources behind the claims in this skill, checked on 2026-12-16 unless a line says otherwise. GitHub's current documentation and a live `gh` call outrank everything here.

## Documented by GitHub

| Claim                                                                                                         | Source                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Private and internal contributions are itemized only with the `read:user` scope                               | GraphQL schema, `ContributionsCollection`: <https://docs.github.com/public/fpt/schema.docs.graphql>                                                                  |
| `restrictedContributionsCount` is non-zero only when the user shares private contribution counts              | Same schema                                                                                                                                                          |
| `commitContributionsByRepository` defaults to 25 repositories                                                 | Same schema                                                                                                                                                          |
| Which commits, issues, and pull requests count as contributions, and the "at least one of" condition          | <https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference>                                                                           |
| Search returns at most 1,000 results per query; date ranges use `YYYY-MM-DD..YYYY-MM-DD`                      | <https://docs.github.com/en/rest/search/search>, <https://docs.github.com/en/search-github/getting-started-with-searching-on-github/understanding-the-search-syntax> |
| 5,000 GraphQL points an hour; 60 seconds of GraphQL CPU a minute; 10-second query timeout; 500,000-node limit | <https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api>                                                                       |
| Enabling Pages: `POST /repos/{owner}/{repo}/pages` with `build_type` and `source`; needs the `repo` scope     | <https://docs.github.com/en/rest/pages/pages>                                                                                                                        |
| Pages on a private repository needs a paid plan; a Pages site is public even when its repository is private   | <https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site>                                                                    |
| `.nojekyll` disables the Jekyll build                                                                         | Same page                                                                                                                                                            |
| An unauthorized token silently omits results from organizations that enforce SAML SSO                         | <https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api>                                                                                      |
| Link previews read static meta tags and run no JavaScript; `summary_large_image` selects the large card       | <https://developer.apple.com/documentation/technotes/tn3156-create-rich-previews-for-messages>, <https://docs.discord.com/developers/link-previews/overview.md>      |
| Preview images of at least 1200x630                                                                           | <https://developers.facebook.com/docs/sharing/webmasters/images/>                                                                                                    |

## Observed while building this skill

One heavy account (about 33,000 contributions and 5,000 merged pull requests in the window), `gh` 2.106.0, a classic OAuth token without `read:user`. These are single observations, not guarantees.

- The one-year limit on `contributionsCollection` is enforced with a validation error and no data; the schema does not state it. A calendar year from January 1 to December 31 passes.
- Without `read:user`, no private repository appeared in `commitContributionsByRepository`, and the calendar total equaled the itemized contributions plus `restrictedContributionsCount`.
- GraphQL `authoredDate` came back in UTC for every commit, so local hours need a zone supplied by the caller.
- A `Time-Zone` request header changed which day a contribution was counted on. The collector sends its zone on every request.
- GraphQL search stopped at 1,000 nodes with `hasNextPage: false` and no error while `issueCount` reported the true total. The collector splits a date range whenever `issueCount` exceeds 1,000.
- A history page of 100 commits took about 3.1 seconds with per-commit line counts and 0.6 seconds without. A pull request search page of 50 with line counts took about 4.6 seconds.
- Four concurrent workers requesting commit line counts, after several minutes of serial pull request searches, drew a secondary rate limit that also blocked unrelated `gh` calls on the same login for more than ten minutes. The collector now reads no per-commit line counts, paces heavy pages, and waits a minute on that response.
- With that pacing, the same account's year (5,190 merged pull requests, 12,202 commits read, 925 stars) collected in 16 minutes and 327 requests with no rate limit, while other tools were using the same login. One search page came back truncated and left a one-month gap; a rerun filled it from cache in under five minutes.
- Chrome's headless screenshot produced exact 1080x1920, 540x960, and 1200x630 images with `--window-size` and `--force-device-scale-factor=1`, using a Playwright `chrome-headless-shell` build.
- Full Chrome 159 and Edge, in the same headless mode, wrote images of the requested size but laid the page out in a viewport about 87 pixels shorter, so a stage that scaled itself to the window came out framed in black on every side. The size check passed; the first run on a machine without the headless shell caught it through the blank-card case. The exporter now passes the scale to the page, and the selftest checks that a card reaches all four edges of its image.

## Not verified

- The Pages commands in [share.md](share.md) follow the REST documentation above and were not run end to end while writing this skill. Read the API's response before telling anyone the site is live.
- What a profile README renders (relative images, `width` on `img`, `align` on `p`, animated GIFs, links around images) is long-standing GitHub behavior and was not rechecked against documentation on this date. Look at the rendered README after committing.
- No service documents support for `data:` URIs in `og:image`; the build always writes an absolute `https` URL.
- X's card documentation was offline on the check date; `summary_large_image` rests on Apple's and Discord's documentation and on convention.
- The pacing factor (rest half of each heavy page's duration) is a margin chosen after one incident, not a measured optimum.

## Independent review

A different model family reviewed the first version on 2026-12-16 and returned fifteen confirmed defects, two of them leaks of private text into the shareable file (co-author names from private commits, and a private flag overwritten by a later record). Each is now a case in `scripts/selftest.sh`. The review traced code and ran small pure checks; it did not run the browser export or call GitHub.

A closure pass by the same reviewer on the same day confirmed the two leaks closed and found more ways around the page check: the builder would inline any local file, the full data file included; two capitalizations of one repository name got separate privacy decisions; a private name in `--base-url` reached the generated head tags unscanned; and a term escaped the scan when JSON quoted it, a second space split it, or a tag ran it into the block before. Those, and the regressions the pass found in export cleanup and the blank-card check, are also selftest cases. The fixes to the closure findings were verified by those cases and by hand, not by a third review.

## Acceptance run

On 2026-12-16 an agent with no part in writing the skill followed it from stage 2 to stage 7 on a real year (about 33,000 contributions, half of them private) and produced eleven cards, a cover, and the README kit without publishing anything. Its friction report changed the skill: the build no longer trips on a private-only co-author whose name is an ordinary word in public descriptions, commit facts are documented as public-only on a default token, releases are limited to repositories the person can push to (136 of 285 had belonged to projects that received one patch), the cover has its own hook and keeps its layout, and timestamps have a clock format. It did not exercise tap, swipe, or reduced motion in a browser; those were checked by hand earlier the same day. Headless `--virtual-time-budget` did not advance animations reliably enough to script a mid-animation frame, so motion is still checked by watching it.
