# Releasing

1. The release pull request sets the new version in `package.json` and `src/version.mjs`, and moves what is under Unreleased in `CHANGELOG.md` below a heading for it. A release takes everything that is on main at that point, so bring the branch up to date before it goes in and leave nothing behind under Unreleased.
2. Whoever opened it squashes it once it is approved and CI is green, and deletes the branch. Catching up with main or fixing what CI complains about does not need another approval.
3. Leave a comment on the release issue with the commit that went in.
4. The release manager tags that commit. A `v` tag goes out to every station within minutes, and somebody has to be able to drive up when one does not come back, so they pick the hour. This winter that is @haakonr.
