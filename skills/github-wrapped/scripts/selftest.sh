#!/usr/bin/env bash
# Offline proof for the github-wrapped scripts. Uses an invented year
# (scripts/fixtures/year.full.json) with one private repository, so no GitHub
# call is made. Checks that private names never reach the shareable data, that
# the build refuses a leaky, unbound, or networked page, and, when a
# Chromium-family browser is present, that cards export at the right sizes.
#
#   bash skills/github-wrapped/scripts/selftest.sh
#
# Needs python3 (3.9+). Browser cases are reported as skipped without a
# browser; WRAPPED_REQUIRE_BROWSER=1 turns that skip into a failure.
# Exit 0 when every case that ran passed.

set -u
case ${1:-} in
  -h | --help)
    sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
esac
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(cd "$HERE/.." && pwd)"
PY=${PYTHON:-python3}
pass=0
fail=0
skip=0
TMP="$(mktemp -d "${TMPDIR:-/tmp}/github-wrapped-selftest.XXXXXX")"
finish() {
  if [ "$fail" -eq 0 ]; then rm -rf "$TMP"; else printf 'work dir kept: %s\n' "$TMP"; fi
}
trap finish EXIT

ok() { pass=$((pass + 1)); }
bad() {
  fail=$((fail + 1))
  printf '  FAIL  %s\n' "$1"
}
# expect NAME WANT_EXIT COMMAND... ; output goes to $TMP/last.out
expect() {
  local name=$1 want=$2
  shift 2
  "$@" >"$TMP/last.out" 2>&1
  local got=$?
  if [ "$got" = "$want" ]; then ok; else
    bad "$name (want exit $want, got $got)"
    sed 's/^/        /' "$TMP/last.out" | head -8
  fi
}
contains() { if grep -q -- "$2" "$TMP/last.out"; then ok; else bad "$1 (output lacks $2)"; fi; }
file_has() { if grep -q -- "$3" "$2"; then ok; else bad "$1 ($(basename "$2") lacks $3)"; fi; }
file_lacks() { if grep -q -- "$3" "$2"; then bad "$1 ($(basename "$2") contains $3)"; else ok; fi; }
absent() { if [ -e "$2" ]; then bad "$1 ($2 was written)"; else ok; fi; }

printf 'github-wrapped selftest (%s)\n' "$("$PY" --version 2>&1)"
if ! command -v "$PY" >/dev/null 2>&1; then
  printf '  FAIL  python3 is required\n'
  exit 1
fi

DATA="$TMP/data"
mkdir -p "$DATA"
cp "$HERE/fixtures/year.full.json" "$DATA/"
SHARE="$DATA/year.share.json"
FULL="$DATA/year.full.json"
STORY="$SKILL/assets/story.html"

# ---- collect: derivation and redaction, no network ---------------------------
expect "rederive the fixture" 0 "$PY" "$HERE/collect.py" --rederive --out "$DATA"
contains "summary names the leak list" "terms on the leak list"
file_has "a rederive keeps the zone the data was collected in" "$SHARE" '"time_zone": "UTC"'
# Names, owners, titles, numbers, people, a co-author, an odd commit prefix, a description,
# a commit id, and the detail of a failed query: none of a private repository's text survives.
for secret in payments-core acme-corp Globex quiet-colleague '"number": 733' Priya hunderbird 'Internal ledger' e1b2c3d4e5 'timed out'; do
  file_lacks "share file hides $secret" "$SHARE" "$secret"
done
file_has "the gap is still reported, without the name" "$SHARE" "commit history for one repository not collected"
file_has "the full file keeps the gap's detail" "$FULL" "acme-corp/payments-core: timed out"
file_has "a private co-author is on the leak list" "$FULL" '"Priya Confidential"'
file_has "private commits still count as co-authored" "$SHARE" '"coauthored_share": 0.5'
file_has "a merge one second under the hour counts as under an hour" "$SHARE" '"under_an_hour_share": 0.6'
file_has "commit facts say how many private repositories they cover" "$SHARE" '"private_repos": 1'
file_has "each month says how many of its days are in the window" "$SHARE" '"days": 31'
if "$PY" - "$HERE" "$FULL" "$SHARE" <<'EOF'
import importlib.util, json, sys
from datetime import datetime, timezone
spec = importlib.util.spec_from_file_location("collect", sys.argv[1] + "/collect.py")
collect = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collect)
full, share = (json.load(open(path, encoding="utf-8")) for path in sys.argv[2:4])

# Hiding a commit's prefix must not change how many commits count as conventional.
assert full["facts"]["commits"]["conventional_share"] == share["facts"]["commits"]["conventional_share"]

# A hidden record keeps an allowlist: a field this script has never heard of is emptied too.
raw = full["raw"]
for pull in raw["prs"]:
    pull["body"] = "a field from the future"
    pull["labels"] = ["future-label"]
view = collect.redact(raw, collect.Privacy.of(raw, []))
hidden = [pull for pull in view["prs"] if pull["hidden"]]
assert hidden and all(pull["body"] is None and pull["labels"] == [] for pull in hidden), hidden
assert all(pull["body"] for pull in view["prs"] if not pull["hidden"])

# A private-only name that public records already print as a word is not a private term.
raw["commits"][-1]["coauthors"] = ["Priya Confidential", "Music"]
terms = collect.Privacy.of(raw, []).terms(raw, full["profile"])
assert "Priya Confidential" in terms and "Music" not in terms, terms

# Releases: visibility is read with the releases, a full first page is followed, not guessed at,
# and a repository the person cannot push to contributes none.
start, end = datetime(2025, 1, 1, tzinfo=timezone.utc), datetime(2025, 12, 31, tzinfo=timezone.utc)
def release(stamp, tag):
    return {"name": tag, "tagName": tag, "createdAt": stamp, "publishedAt": stamp, "isPrerelease": False, "isDraft": False}
calls = []
def fake(query, variables=None, attempts=4):
    calls.append(variables)
    if variables is None:
        return {
            "r0": {"nameWithOwner": "octo-example/busy", "isPrivate": False, "viewerPermission": "ADMIN", "releases": {
                "pageInfo": {"hasNextPage": True, "endCursor": "c1"},
                "nodes": [release("2026-02-01T00:00:00Z", f"next-{n}") for n in range(100)]}},
            "r1": {"nameWithOwner": "octo-example/turned-private", "isPrivate": True, "viewerPermission": "WRITE", "releases": {
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [release("2025-06-01T00:00:00Z", "secret-tag")]}},
            "r2": {"nameWithOwner": "upstream/patched-once", "isPrivate": False, "viewerPermission": "READ", "releases": {
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [release("2025-06-02T00:00:00Z", "someone-elses-release")]}},
        }
    return {"repository": {"releases": {
        "pageInfo": {"hasNextPage": True, "endCursor": "c2"},
        "nodes": [release("2025-05-01T00:00:00Z", "v1.0.0"), release("2024-05-01T00:00:00Z", "v0.1.0")]}}}
collect.gql = fake
before = len(collect._gaps)
found = collect.collect_releases(["octo-example/busy", "octo-example/turned-private", "upstream/patched-once"], start, end)
tags = {item["tag"]: item["private"] for item in found}
assert tags == {"v1.0.0": False, "secret-tag": True}, tags
assert len(calls) == 2, calls  # one page past the first, then the window start was reached
assert len(collect._gaps) == before, collect._gaps[before:]
EOF
then ok; else bad "redaction allowlist, conventional share, and release paging"; fi

# One stale record calling the private repository public must not unhide it.
STALE="$TMP/stale"
mkdir -p "$STALE"
"$PY" - "$HERE/fixtures/year.full.json" "$STALE/year.full.json" <<'EOF'
import json, sys
data = json.load(open(sys.argv[1]))
data["raw"]["issues"].append({"repo": "acme-corp/payments-core", "private": False, "title": "An old public issue",
                              "url": "https://github.com/acme-corp/payments-core/issues/1",
                              "createdAt": "2025-02-02T00:00:00Z", "comments": 0})
data["raw"]["issues"].append({"repo": "ACME-Corp/Payments-Core", "private": False, "title": "A shouted issue title",
                              "url": "https://github.com/ACME-Corp/Payments-Core/issues/2",
                              "createdAt": "2025-02-03T00:00:00Z", "comments": 9})
del data["raw"]["reviews"][0]["private"]
data["raw"]["reviews"][0]["repo"] = "octo-example/flagless"
# A file from a run that recorded less: no author on a review, no fork flag, no gap details.
del data["raw"]["reviews"][1]["author"]
del data["raw"]["created"][0]["fork"]
del data["meta"]["gap_details"]
json.dump(data, open(sys.argv[2], "w"))
EOF
expect "rederive with conflicting and missing flags" 0 "$PY" "$HERE/collect.py" --rederive --out "$STALE"
file_lacks "a conflicting public record does not unhide the repository" "$STALE/year.share.json" "payments-core"
file_lacks "another spelling of the name is the same repository" "$STALE/year.share.json" "Payments-Core"
file_lacks "and its title stays hidden" "$STALE/year.share.json" "shouted issue"
file_lacks "a record with no privacy flag is hidden" "$STALE/year.share.json" "flagless"
file_has "gaps survive a file with no details" "$STALE/year.share.json" "commit history for one repository not collected"
file_has "share file aliases the private repository" "$SHARE" "private repo 1"
file_has "share file keeps public names" "$SHARE" "octo-example/lanterns"
file_has "private totals survive as counts" "$SHARE" '"merged_private": 1'
file_has "full file lists the private terms" "$FULL" '"acme-corp/payments-core"'
file_has "full file keeps the raw records" "$FULL" "Rotate signing keys"

NAMED="$TMP/named"
mkdir -p "$NAMED"
cp "$HERE/fixtures/year.full.json" "$NAMED/"
expect "name a private repository on request" 0 "$PY" "$HERE/collect.py" --rederive --tz UTC --out "$NAMED" --name-private 'acme-corp/*'
file_has "a named private repository is shown" "$NAMED/year.share.json" "acme-corp/payments-core"
expect "rederive without data is a usage error" 2 "$PY" "$HERE/collect.py" --rederive --out "$TMP/empty"
expect "an unknown time zone is a usage error" 2 "$PY" "$HERE/collect.py" --rederive --tz Not/AZone --out "$DATA"

# ---- build: one file, or nothing ----------------------------------------------
DIST="$TMP/dist/index.html"
expect "build the starter story" 0 "$PY" "$HERE/build.py" "$STORY" --facts "$SHARE" --full "$FULL" --out "$DIST" \
  --base-url https://octo-example.github.io/wrapped-2025/
contains "receipt counts the private terms" "private terms checked, none found"
file_has "page embeds the facts" "$DIST" 'id="gw-facts"'
file_has "page embeds the player" "$DIST" 'id="gw-player-js"'
file_has "preview image is absolute" "$DIST" 'og:image" content="https://octo-example.github.io/wrapped-2025/cover.png"'
file_lacks "built page has no private name" "$DIST" "payments-core"
if "$PY" - "$DIST" <<'EOF'
import json, re, sys
page = open(sys.argv[1], encoding="utf-8").read()
blob = re.search(r'<script type="application/json" id="gw-facts">(.*?)</script>', page, re.S).group(1)
facts = json.loads(blob)
titles = [pr["title"] for pr in facts["facts"]["prs"]["fastest"]]
assert any("<!-- comments -->" in (title or "") for title in titles), titles
EOF
then ok; else bad "a title with <!-- and </script> survives embedding as valid JSON"; fi

sed 's|contributions</p>|contributions, mostly on payments-core</p>|' "$STORY" >"$TMP/leaky.html"
expect "a private name in copy fails the build" 1 "$PY" "$HERE/build.py" "$TMP/leaky.html" --facts "$SHARE" --full "$FULL" --out "$TMP/leak/index.html"
contains "the leak is named" 'private term "payments-core"'
absent "a failed build writes nothing" "$TMP/leak/index.html"
sed 's|contributions</p>|contributions, mostly on pay\&#109;ents-core</p>|' "$STORY" >"$TMP/entity.html"
expect "a private name spelled with an entity fails" 1 "$PY" "$HERE/build.py" "$TMP/entity.html" --facts "$SHARE" --full "$FULL" --out "$TMP/entity/index.html"
sed 's|contributions</p>|contributions, mostly on payments-<b>core</b></p>|' "$STORY" >"$TMP/split.html"
expect "a private name split across tags fails" 1 "$PY" "$HERE/build.py" "$TMP/split.html" --facts "$SHARE" --full "$FULL" --out "$TMP/split/index.html"
expect "an allowed term passes, on the record" 0 "$PY" "$HERE/build.py" "$TMP/leaky.html" --facts "$SHARE" --full "$FULL" --out "$TMP/allowed/index.html" --allow payments-core
contains "the waiver is reported" "1 allowed by hand"
contains "and where it applies is shown" 'allowed private term "payments-core" appears 1 time'

# The same name reaching the page by other roads: a generated link-preview tag, a doubled space,
# a split behind another block, and a quoted title that JSON would escape.
expect "a private name in --base-url fails" 1 "$PY" "$HERE/build.py" "$STORY" --facts "$SHARE" --full "$FULL" --out "$TMP/url/index.html" \
  --base-url https://example.org/payments-core/
sed 's|contributions</p>|contributions, with Priya  Confidential</p>|' "$STORY" >"$TMP/spaced.html"
expect "a private name with a doubled space fails" 1 "$PY" "$HERE/build.py" "$TMP/spaced.html" --facts "$SHARE" --full "$FULL" --out "$TMP/spaced/index.html"
sed 's|contributions</p>|contributions</p><p><b>pay</b>ments-core</p>|' "$STORY" >"$TMP/behind.html"
expect "a private name split behind another block fails" 1 "$PY" "$HERE/build.py" "$TMP/behind.html" --facts "$SHARE" --full "$FULL" --out "$TMP/behind/index.html"
QUOTED="$TMP/quoted"
mkdir -p "$QUOTED"
"$PY" - "$HERE/fixtures/year.full.json" "$QUOTED" <<'EOF'
import json, sys
data = json.load(open(sys.argv[1]))
data["raw"]["repos"][2]["description"] = 'The "Midnight" ledger plan'
json.dump(data, open(sys.argv[2] + "/year.full.json", "w"))
json.dump({"note": 'The "Midnight" ledger plan'}, open(sys.argv[2] + "/story.json", "w"))
EOF
expect "rederive with a quoted private description" 0 "$PY" "$HERE/collect.py" --rederive --out "$QUOTED"
expect "a quoted private line in story.json fails" 1 "$PY" "$HERE/build.py" "$STORY" --facts "$QUOTED/year.share.json" --full "$QUOTED/year.full.json" \
  --extra "$QUOTED/story.json" --out "$TMP/quoted-out/index.html"
contains "the quoted line is named" 'Midnight'

expect "the full file cannot be embedded" 1 "$PY" "$HERE/build.py" "$STORY" --facts "$FULL" --full "$FULL" --out "$TMP/full/index.html"
contains "the wrong data file is named" "not the shareable file"
absent "embedding the full file writes nothing" "$TMP/full/index.html"

sed 's|data-fact="totals.contributions"></span></p>|data-fact="totals.nope"></span></p>|' "$STORY" >"$TMP/unbound.html"
expect "an unresolved fact fails the build" 1 "$PY" "$HERE/build.py" "$TMP/unbound.html" --facts "$SHARE" --full "$FULL" --out "$TMP/unbound/index.html"
contains "the path is named" 'data-fact "totals.nope" has no value'

sed 's|data-fact="totals.contributions"></span></p>|data-fact="prs.biggest.-1.additions"></span></p>|' "$STORY" >"$TMP/negative.html"
expect "a negative list index fails the build" 1 "$PY" "$HERE/build.py" "$TMP/negative.html" --facts "$SHARE" --full "$FULL" --out "$TMP/negative/index.html"
sed 's|data-fact="totals.contributions"></span></p>|data-fact="prs.biggest.00.additions"></span></p>|' "$STORY" >"$TMP/zeros.html"
expect "an index the player would not read fails the build" 1 "$PY" "$HERE/build.py" "$TMP/zeros.html" --facts "$SHARE" --full "$FULL" --out "$TMP/zeros/index.html"
sed 's|data-fact="meta.label"></span>|data-fact="commits.first.at" data-format="time"></span>|' "$STORY" >"$TMP/clock.html"
expect "a timestamp binds as a clock time" 0 "$PY" "$HERE/build.py" "$TMP/clock.html" --facts "$SHARE" --full "$FULL" --out "$TMP/clock/index.html"
sed 's|id="hours"|id="cover"|' "$STORY" >"$TMP/reserved.html"
expect "a card named cover fails the build" 1 "$PY" "$HERE/build.py" "$TMP/reserved.html" --facts "$SHARE" --full "$FULL" --out "$TMP/reserved/index.html"
contains "the reserved id is named" 'card id "cover"'

sed 's|</body>|<script src="https://cdn.example.com/x.js"></script></body>|' "$STORY" >"$TMP/remote.html"
expect "a network script fails the build" 1 "$PY" "$HERE/build.py" "$TMP/remote.html" --facts "$SHARE" --full "$FULL" --out "$TMP/remote/index.html"
sed 's|background: #111;|background: #111 url(https://example.com/bg.png);|' "$STORY" >"$TMP/remote-css.html"
expect "a network image in CSS fails the build" 1 "$PY" "$HERE/build.py" "$TMP/remote-css.html" --facts "$SHARE" --full "$FULL" --out "$TMP/remote-css/index.html"

sed 's|</main>|<img srcset="data:image/png;base64,AAAA 1x, https://example.com/x.png 2x"></main>|' "$STORY" >"$TMP/srcset.html"
expect "a network image behind a srcset fails the build" 1 "$PY" "$HERE/build.py" "$TMP/srcset.html" --facts "$SHARE" --full "$FULL" --out "$TMP/srcset/index.html"

# Local files: images and fonts are inlined, the same one twice is fine, and nothing else gets in.
SITE="$TMP/site"
mkdir -p "$SITE/data"
cp "$FULL" "$SITE/data/year.full.json"
"$PY" - "$SITE/dot.png" <<'EOF'
import struct, sys, zlib
def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
open(sys.argv[1], "wb").write(png + chunk(b"IDAT", zlib.compress(b"\0\xff\x00\xff")) + chunk(b"IEND", b""))
EOF
sed 's|</main>|<img src="dot.png" alt=""><img src="dot.png" alt=""></main>|' "$STORY" >"$SITE/twice.html"
expect "the same local image twice builds" 0 "$PY" "$HERE/build.py" "$SITE/twice.html" --facts "$SHARE" --full "$FULL" --out "$TMP/twice/index.html"
file_lacks "and both uses are inlined" "$TMP/twice/index.html" 'src="dot.png"'
sed 's|</main>|<img src="data/year.full.json" alt=""></main>|' "$STORY" >"$SITE/smuggle.html"
expect "a data file referenced as an image fails the build" 1 "$PY" "$HERE/build.py" "$SITE/smuggle.html" --facts "$SHARE" --full "$FULL" --out "$TMP/smuggle/index.html"
contains "the file is named" "not an image or a font"
absent "and nothing is written" "$TMP/smuggle/index.html"

sed 's|<p style="--i: 2">contributions</p>|<p style="--i: 2">across 37 projects</p>|' "$STORY" >"$TMP/typed.html"
expect "a hand-typed number still builds" 0 "$PY" "$HERE/build.py" "$TMP/typed.html" --facts "$SHARE" --full "$FULL" --out "$TMP/typed/index.html"
contains "and is listed for review" 'numbers typed by hand: 37'

printf '{"per_day": 3.3, "how": {"per_day": "totals.contributions / calendar.total_days"}}\n' >"$TMP/story.json"
sed 's|data-fact="meta.label"></span>|data-fact="story.per_day" data-format="fixed1"></span>|' "$STORY" >"$TMP/extra.html"
expect "computed facts bind through --extra" 0 "$PY" "$HERE/build.py" "$TMP/extra.html" --facts "$SHARE" --full "$FULL" --extra "$TMP/story.json" --out "$TMP/extra/index.html"
expect "a missing story file is bad input" 4 "$PY" "$HERE/build.py" "$TMP/nope.html" --facts "$SHARE" --full "$FULL" --out "$TMP/x/index.html"

# ---- cards: real screenshots when a browser exists ------------------------------
# The blank-card check reads pixels: every PNG row filter, flat and not, with no browser needed.
if "$PY" - "$HERE" "$TMP" <<'EOF'
import importlib.util, struct, sys, zlib
from pathlib import Path
spec = importlib.util.spec_from_file_location("cards", sys.argv[1] + "/cards.py")
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)

def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

def encode(pixels, kind, step=3):
    """Filter rows of raw pixel bytes with one PNG filter type, the way an encoder would."""
    out, above = b"", bytes(len(pixels[0]))
    for row in pixels:
        line = bytearray(row)
        for i in range(len(row)):
            left = row[i - step] if i >= step else 0
            corner = above[i - step] if i >= step else 0
            base = left + above[i] - corner
            near = (abs(base - left), abs(base - above[i]), abs(base - corner))
            paeth = left if near[0] <= near[1] and near[0] <= near[2] else above[i] if near[1] <= near[2] else corner
            guess = (0, left, above[i], (left + above[i]) >> 1, paeth)[kind]
            line[i] = (row[i] - guess) & 255
        out += bytes([kind]) + bytes(line)
        above = row
    return out

width, height = 40, 30
flat = [bytes([18, 16, 26]) * width for _ in range(height)]
two = [bytes([18, 16, 26]) * width for _ in range(height)]
two[20] = bytes([18, 16, 26]) * 10 + bytes([225, 53, 255]) * 30
for kind in range(5):
    for name, pixels, want in (("flat", flat, True), ("two-color", two, False)):
        path = Path(sys.argv[2]) / f"filter-{kind}-{name}.png"
        body = chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        body += chunk(b"IDAT", zlib.compress(encode(pixels, kind))) + chunk(b"IEND", b"")
        path.write_bytes(b"\x89PNG\r\n\x1a\n" + body)
        assert cards.is_flat(path) is want, (kind, name)
        assert not cards.owned(path)
        cards.stamp(path)
        assert cards.owned(path) and cards.is_flat(path) is want and cards.png_size(path) == (width, height)
EOF
then ok; else bad "blank-card check across PNG filters, and the ownership mark"; fi

mkdir -p "$TMP/dist/cards" "$TMP/taken"
: >"$TMP/dist/cards/07-mine.png"
: >"$TMP/dist/cards/notes.txt"
: >"$TMP/taken/01-open.png"
"$PY" "$HERE/cards.py" "$DIST" --json >"$TMP/cards.out" 2>&1
code=$?
if [ "$code" = 3 ]; then
  if [ "${WRAPPED_REQUIRE_BROWSER:-0}" = 1 ]; then bad "no browser found and WRAPPED_REQUIRE_BROWSER=1"; else
    skip=$((skip + 1))
    printf '  skip  card export (no Chromium-family browser found)\n'
  fi
elif [ "$code" != 0 ]; then
  bad "card export (exit $code)"
  sed 's/^/        /' "$TMP/cards.out" | head -8
else
  ok
  sizes=$("$PY" - "$TMP/dist" <<'EOF'
import struct, sys
from pathlib import Path
root = Path(sys.argv[1])
want = {"cards/01-open.png": (1080, 1920), "cards/02-hours.png": (1080, 1920), "cover.png": (1200, 630)}
bad = [name for name, size in want.items()
       if not (root / name).is_file() or struct.unpack(">II", (root / name).read_bytes()[16:24]) != size]
print("ok" if not bad else "wrong: " + ", ".join(bad))
EOF
  )
  if [ "$sizes" = ok ]; then ok; else bad "card sizes ($sizes)"; fi
  # A second export: a card left by the first is swept, files it never wrote are not, and a
  # commented-out card list in the story does not replace the real one.
  cp "$TMP/dist/cards/01-open.png" "$TMP/dist/cards/09-retired.png"
  sed 's|</body>|<!-- <meta name="gw-cards" content="retired"> --></body>|' "$DIST" >"$TMP/dist/index.tmp" && mv "$TMP/dist/index.tmp" "$DIST"
  expect "a second export over the first" 0 "$PY" "$HERE/cards.py" "$DIST"
  absent "an image from an earlier export is removed" "$TMP/dist/cards/09-retired.png"
  absent "a commented card list is ignored" "$TMP/dist/cards/01-retired.png"
  if [ -e "$TMP/dist/cards/notes.txt" ] && [ -e "$TMP/dist/cards/07-mine.png" ]; then ok; else bad "a file the exporter did not write was removed"; fi
  expect "a file already in the way is not overwritten" 1 "$PY" "$HERE/cards.py" "$DIST" --out "$TMP/taken"
  contains "and the export says whose it is" "did not write it"
  if [ ! -s "$TMP/taken/01-open.png" ]; then ok; else bad "the file in the way was replaced"; fi
  printf '%s\n' '<!doctype html><html><head><title>t</title><style>.card{background:#111}</style></head><body>' \
    '<main class="story"><section class="card" id="empty"></section></main></body></html>' >"$TMP/blank.html"
  expect "build a card that draws nothing" 0 "$PY" "$HERE/build.py" "$TMP/blank.html" --facts "$SHARE" --full "$FULL" --out "$TMP/blank/index.html"
  expect "a blank card fails the export" 1 "$PY" "$HERE/cards.py" "$TMP/blank/index.html"
  contains "the blank card is named" "one flat color"
  # The cover keeps the layout the story gives it and has its own hook: this one is blank unless
  # onCard("cover") draws it, and the drawing only fills the box if the cover is still a flex row.
  printf '%s\n' '<!doctype html><html><head><title>t</title><style>.card{background:#111}' \
    '.card[data-cover]{display:flex}.card[data-cover] i{flex:1}</style></head><body><main class="story">' \
    '<section class="card" id="one"><p style="color:#fff;font-size:200px">1</p></section>' \
    '<section class="card" data-cover><i></i><i id="lit"></i></section></main>' \
    '<script>wrapped.onCard("cover", (card) => { card.querySelector("#lit").style.background = "#e135ff"; });</script>' \
    '</body></html>' >"$TMP/hook.html"
  expect "build a cover drawn by its hook" 0 "$PY" "$HERE/build.py" "$TMP/hook.html" --facts "$SHARE" --full "$FULL" --out "$TMP/hook/index.html"
  expect "the cover hook runs and the cover keeps its layout" 0 "$PY" "$HERE/cards.py" "$TMP/hook/index.html"
  # A card fills its image edge to edge at both sizes, whichever browser took the picture. Some
  # report a headless viewport shorter than the window, which once framed every card in black.
  printf '%s\n' '<!doctype html><html><head><title>t</title><style>.card{background:#e135ff}' \
    '.card b{position:absolute;left:400px;top:200px;width:280px;height:200px;background:#111}</style></head><body>' \
    '<main class="story"><section class="card" id="bleed"><b></b></section>' \
    '<section class="card" data-cover><b></b></section></main></body></html>' >"$TMP/bleed.html"
  expect "build a full-bleed card" 0 "$PY" "$HERE/build.py" "$TMP/bleed.html" --facts "$SHARE" --full "$FULL" --out "$TMP/bleed/index.html"
  expect "export it at both sizes" 0 "$PY" "$HERE/cards.py" "$TMP/bleed/index.html" --embed "$TMP/bleed-kit"
  if "$PY" - "$HERE" "$TMP" <<'EOF'
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("cards", sys.argv[1] + "/cards.py")
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)
root = Path(sys.argv[2])
for name in ("bleed/cards/01-bleed.png", "bleed/cover.png", "bleed-kit/wrapped/01-bleed.png", "bleed-kit/wrapped/cover.png"):
    rows = list(cards.pixel_rows(root / name))
    width = cards.png_size(root / name)[0]
    step = len(rows[0]) // width
    edge = bytes([0xE1, 0x35, 0xFF]) + (b"\xff" if step == 4 else b"")
    assert rows[0] == edge * width and rows[-1] == edge * width, f"{name}: top or bottom row is not the card"
    assert all(row[:step] == edge and row[-step:] == edge for row in rows), f"{name}: a side is not the card"
    assert any(row != edge * width for row in rows), f"{name}: the block inside did not draw"
EOF
  then ok; else bad "exported cards fill their images edge to edge"; fi
  expect "the README kit exports" 0 "$PY" "$HERE/cards.py" "$DIST" --embed "$TMP/embed" --url https://octo-example.github.io/wrapped-2025/
  file_has "snippet links the cover to the page" "$TMP/embed/README-snippet.md" 'href="https://octo-example.github.io/wrapped-2025/"><img src="wrapped/cover.png"'
  file_has "snippet deep-links a card" "$TMP/embed/README-snippet.md" 'wrapped-2025/#hours'
  if [ -s "$TMP/embed/wrapped/02-hours.png" ]; then ok; else bad "half-size card missing from the kit"; fi
fi
expect "a missing page is bad input" 4 "$PY" "$HERE/cards.py" "$TMP/nope/index.html"

printf '%s passed, %s failed, %s skipped\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
