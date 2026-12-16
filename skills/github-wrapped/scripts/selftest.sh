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

# One stale record calling the private repository public must not unhide it.
STALE="$TMP/stale"
mkdir -p "$STALE"
"$PY" - "$HERE/fixtures/year.full.json" "$STALE/year.full.json" <<'EOF'
import json, sys
data = json.load(open(sys.argv[1]))
data["raw"]["issues"].append({"repo": "acme-corp/payments-core", "private": False, "title": "An old public issue",
                              "url": "https://github.com/acme-corp/payments-core/issues/1",
                              "createdAt": "2025-02-02T00:00:00Z", "comments": 0})
del data["raw"]["reviews"][0]["private"]
data["raw"]["reviews"][0]["repo"] = "octo-example/flagless"
json.dump(data, open(sys.argv[2], "w"))
EOF
expect "rederive with conflicting and missing flags" 0 "$PY" "$HERE/collect.py" --rederive --out "$STALE"
file_lacks "a conflicting public record does not unhide the repository" "$STALE/year.share.json" "payments-core"
file_lacks "a record with no privacy flag is hidden" "$STALE/year.share.json" "flagless"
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
contains "and every place it applies is shown" 'allowed private term "payments-core" appears here'

expect "the full file cannot be embedded" 1 "$PY" "$HERE/build.py" "$STORY" --facts "$FULL" --full "$FULL" --out "$TMP/full/index.html"
contains "the wrong data file is named" "not the shareable file"
absent "embedding the full file writes nothing" "$TMP/full/index.html"

sed 's|data-fact="totals.contributions"></span></p>|data-fact="totals.nope"></span></p>|' "$STORY" >"$TMP/unbound.html"
expect "an unresolved fact fails the build" 1 "$PY" "$HERE/build.py" "$TMP/unbound.html" --facts "$SHARE" --full "$FULL" --out "$TMP/unbound/index.html"
contains "the path is named" 'data-fact "totals.nope" has no value'

sed 's|data-fact="totals.contributions"></span></p>|data-fact="prs.biggest.-1.additions"></span></p>|' "$STORY" >"$TMP/negative.html"
expect "a negative list index fails the build" 1 "$PY" "$HERE/build.py" "$TMP/negative.html" --facts "$SHARE" --full "$FULL" --out "$TMP/negative/index.html"
sed 's|id="hours"|id="cover"|' "$STORY" >"$TMP/reserved.html"
expect "a card named cover fails the build" 1 "$PY" "$HERE/build.py" "$TMP/reserved.html" --facts "$SHARE" --full "$FULL" --out "$TMP/reserved/index.html"
contains "the reserved id is named" 'card id "cover"'

sed 's|</body>|<script src="https://cdn.example.com/x.js"></script></body>|' "$STORY" >"$TMP/remote.html"
expect "a network script fails the build" 1 "$PY" "$HERE/build.py" "$TMP/remote.html" --facts "$SHARE" --full "$FULL" --out "$TMP/remote/index.html"
sed 's|background: #111;|background: #111 url(https://example.com/bg.png);|' "$STORY" >"$TMP/remote-css.html"
expect "a network image in CSS fails the build" 1 "$PY" "$HERE/build.py" "$TMP/remote-css.html" --facts "$SHARE" --full "$FULL" --out "$TMP/remote-css/index.html"

sed 's|<p style="--i: 2">contributions</p>|<p style="--i: 2">across 37 projects</p>|' "$STORY" >"$TMP/typed.html"
expect "a hand-typed number still builds" 0 "$PY" "$HERE/build.py" "$TMP/typed.html" --facts "$SHARE" --full "$FULL" --out "$TMP/typed/index.html"
contains "and is listed for review" 'numbers typed by hand: 37'

printf '{"per_day": 3.3, "how": {"per_day": "totals.contributions / calendar.total_days"}}\n' >"$TMP/story.json"
sed 's|data-fact="meta.label"></span>|data-fact="story.per_day" data-format="fixed1"></span>|' "$STORY" >"$TMP/extra.html"
expect "computed facts bind through --extra" 0 "$PY" "$HERE/build.py" "$TMP/extra.html" --facts "$SHARE" --full "$FULL" --extra "$TMP/story.json" --out "$TMP/extra/index.html"
expect "a missing story file is bad input" 4 "$PY" "$HERE/build.py" "$TMP/nope.html" --facts "$SHARE" --full "$FULL" --out "$TMP/x/index.html"

# ---- cards: real screenshots when a browser exists ------------------------------
mkdir -p "$TMP/dist/cards"
: >"$TMP/dist/cards/09-retired.png"
: >"$TMP/dist/cards/notes.txt"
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
  absent "an image from an earlier export is removed" "$TMP/dist/cards/09-retired.png"
  if [ -e "$TMP/dist/cards/notes.txt" ]; then ok; else bad "a file the exporter did not write was removed"; fi
  printf '%s\n' '<!doctype html><html><head><title>t</title><style>.card{background:#111}</style></head><body>' \
    '<main class="story"><section class="card" id="empty"></section></main></body></html>' >"$TMP/blank.html"
  expect "build a card that draws nothing" 0 "$PY" "$HERE/build.py" "$TMP/blank.html" --facts "$SHARE" --full "$FULL" --out "$TMP/blank/index.html"
  expect "a blank card fails the export" 1 "$PY" "$HERE/cards.py" "$TMP/blank/index.html"
  contains "the blank card is named" "one flat color"
  expect "the README kit exports" 0 "$PY" "$HERE/cards.py" "$DIST" --embed "$TMP/embed" --url https://octo-example.github.io/wrapped-2025/
  file_has "snippet links the cover to the page" "$TMP/embed/README-snippet.md" 'href="https://octo-example.github.io/wrapped-2025/"><img src="wrapped/cover.png"'
  file_has "snippet deep-links a card" "$TMP/embed/README-snippet.md" 'wrapped-2025/#hours'
  if [ -s "$TMP/embed/wrapped/02-hours.png" ]; then ok; else bad "half-size card missing from the kit"; fi
fi
expect "a missing page is bad input" 4 "$PY" "$HERE/cards.py" "$TMP/nope/index.html"

printf '%s passed, %s failed, %s skipped\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
