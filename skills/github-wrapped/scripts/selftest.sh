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
expect "rederive the fixture" 0 "$PY" "$HERE/collect.py" --rederive --tz UTC --out "$DATA"
contains "summary names the leak list" "terms on the leak list"
for secret in payments-core acme-corp Globex quiet-colleague '"number": 733'; do
  file_lacks "share file hides $secret" "$SHARE" "$secret"
done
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

sed 's|contributions</p>|contributions, mostly on payments-core</p>|' "$STORY" >"$TMP/leaky.html"
expect "a private name in copy fails the build" 1 "$PY" "$HERE/build.py" "$TMP/leaky.html" --facts "$SHARE" --full "$FULL" --out "$TMP/leak/index.html"
contains "the leak is named" 'private term "payments-core"'
absent "a failed build writes nothing" "$TMP/leak/index.html"
expect "an allowed term passes, on the record" 0 "$PY" "$HERE/build.py" "$TMP/leaky.html" --facts "$SHARE" --full "$FULL" --out "$TMP/allowed/index.html" --allow payments-core
contains "the waiver is reported" "1 allowed by hand"

expect "the full file cannot be embedded" 1 "$PY" "$HERE/build.py" "$STORY" --facts "$FULL" --full "$FULL" --out "$TMP/full/index.html"
contains "the wrong data file is named" "not the shareable file"
absent "embedding the full file writes nothing" "$TMP/full/index.html"

sed 's|data-fact="totals.contributions"></span></p>|data-fact="totals.nope"></span></p>|' "$STORY" >"$TMP/unbound.html"
expect "an unresolved fact fails the build" 1 "$PY" "$HERE/build.py" "$TMP/unbound.html" --facts "$SHARE" --full "$FULL" --out "$TMP/unbound/index.html"
contains "the path is named" 'data-fact "totals.nope" has no value'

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
  expect "the README kit exports" 0 "$PY" "$HERE/cards.py" "$DIST" --embed "$TMP/embed" --url https://octo-example.github.io/wrapped-2025/
  file_has "snippet links the cover to the page" "$TMP/embed/README-snippet.md" 'href="https://octo-example.github.io/wrapped-2025/"><img src="wrapped/cover.png"'
  file_has "snippet deep-links a card" "$TMP/embed/README-snippet.md" 'wrapped-2025/#hours'
  if [ -s "$TMP/embed/wrapped/02-hours.png" ]; then ok; else bad "half-size card missing from the kit"; fi
fi
expect "a missing page is bad input" 4 "$PY" "$HERE/cards.py" "$TMP/nope/index.html"

printf '%s passed, %s failed, %s skipped\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
