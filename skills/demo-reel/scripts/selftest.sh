#!/usr/bin/env bash
# Offline end-to-end proof for the demo-reel scripts. Synthesizes clips with
# ffmpeg's testsrc2, checks that verify-mp4 passes a good clip and fails bad
# ones, builds contact sheets, exercises the agent-take sandbox without an
# agent, and, when Playwright resolves, proves two web captures are identical.
#
#   bash skills/demo-reel/scripts/selftest.sh
#   /bin/bash skills/demo-reel/scripts/selftest.sh   # also proves bash 3.2
#
# Every script runs under the interpreter running this file. Needs ffmpeg.
# Browser cases need node and Playwright (from the current directory or
# DEMO_REEL_PLAYWRIGHT); without them they are reported as skipped, and
# DEMO_REEL_REQUIRE_BROWSER=1 turns that skip into a failure.
# Exit 0 when every case that ran passed.

set -u
case ${1:-} in
  -h | --help)
    sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
esac
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(cd "$HERE/.." && pwd)"
SH=${BASH:-bash}
pass=0
fail=0
skip=0
TMP="$(mktemp -d "${TMPDIR:-/tmp}/demo-reel-selftest.XXXXXX")"
TMP="$(cd "$TMP" && pwd -P)"
# Keep the work dir when something failed, so the frames can be inspected.
finish() {
  if [ "$fail" -eq 0 ]; then rm -rf "$TMP"; else printf 'work dir kept: %s\n' "$TMP"; fi
}
trap finish EXIT

ok() { pass=$((pass + 1)); }
bad() { fail=$((fail + 1)); printf '  FAIL  %s\n' "$1"; }

# expect NAME WANT_EXIT COMMAND... ; output goes to $TMP/last.out
expect() {
  local name=$1 want=$2
  shift 2
  "$@" >"$TMP/last.out" 2>&1
  local got=$?
  if [ "$got" = "$want" ]; then ok; else bad "$name (want exit $want, got $got)"; sed 's/^/        /' "$TMP/last.out" | head -8; fi
}
contains() {
  if grep -q -- "$2" "$TMP/last.out"; then ok; else bad "$1 (output lacks $2)"; fi
}
lacks() {
  if grep -q -- "$2" "$TMP/last.out"; then bad "$1 (output contains $2)"; else ok; fi
}
valid_json() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import json, sys; json.load(open(sys.argv[1]))' "$TMP/last.out" 2>/dev/null && ok || bad "$1 (not JSON)"
  elif command -v node >/dev/null 2>&1; then
    node -e 'JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"))' "$TMP/last.out" 2>/dev/null && ok || bad "$1 (not JSON)"
  else
    skip=$((skip + 1))
  fi
}
size_of() {
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$1" 2>/dev/null
}

printf 'demo-reel selftest (%s)\n' "$("$SH" -c 'echo "bash $BASH_VERSION"')"

if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  printf '  FAIL  ffmpeg and ffprobe are required; run scripts/doctor.sh for the install command\n'
  exit 1
fi

# ---- doctor -----------------------------------------------------------------
expect "doctor runs without a browser" 0 "$SH" "$HERE/doctor.sh" --no-browser --min-free-gb 0 --json --out "$TMP"
valid_json "doctor prints JSON"
expect "doctor rejects a bad option" 2 "$SH" "$HERE/doctor.sh" --bogus

# ---- clips ------------------------------------------------------------------
tags='setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'
mk() { ffmpeg -nostdin -v error -y "$@"; }
mk -f lavfi -i "testsrc2=s=1280x720:r=30:d=3" \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,$tags" \
  -c:v libx264 -preset veryfast -crf 20 -movflags +faststart "$TMP/good.mp4"
mk -f lavfi -i "testsrc2=s=1280x720:r=30:d=3" -vf format=yuv420p \
  -c:v libx264 -preset veryfast -crf 20 "$TMP/untagged.mp4"
mk -f lavfi -i "color=c=black:s=1280x720:r=30:d=1.5" -f lavfi -i "testsrc2=s=1280x720:r=30:d=1.5" \
  -filter_complex "[0][1]concat=n=2:v=1,format=yuv420p,$tags" \
  -c:v libx264 -preset veryfast -crf 20 "$TMP/blackstart.mp4"
mk -f lavfi -i "testsrc2=s=1280x720:r=30:d=1" \
  -vf "tpad=stop_mode=clone:stop_duration=2,format=yuv420p,$tags" \
  -c:v libx264 -preset veryfast -crf 20 "$TMP/frozen.mp4"
mk -f lavfi -i "testsrc2=s=160x96:r=24:d=1" \
  -f lavfi -i "anullsrc=r=16000:cl=mono:d=2" \
  -vf "tpad=start_mode=clone:start=5:stop_mode=clone:stop=6,setpts=PTS+0.5/TB,format=yuv420p,$tags" \
  -fps_mode passthrough -c:v libx264 -threads 1 -crf 0 -c:a aac "$TMP/holds.mp4"
shifted_tail() {
  mk -f lavfi -i "testsrc2=s=160x96:r=$1" -f lavfi -i "anullsrc=r=16000:cl=mono:d=1" \
    -vf "trim=end_frame=$2,tpad=stop_mode=clone:stop=5,setpts=PTS+$3,$tags" \
    -fps_mode passthrough -c:v libx264 -threads 1 -crf 0 -c:a aac "$TMP/tail$1.mp4"
}
shifted_tail 30 2 1
shifted_tail 24 3 2
mk -f lavfi -i "testsrc2=s=320x180:r=60:d=1" \
  -vf "drawbox=c=black:t=fill:enable='eq(n,29)',format=yuv420p,$tags" \
  -c:v libx264 -preset veryfast -crf 20 "$TMP/flash.mp4"
for clip in good untagged blackstart frozen holds tail30 tail24 flash; do
  [ -s "$TMP/$clip.mp4" ] && ok || bad "synthesize $clip.mp4"
done

# ---- verify-mp4 -------------------------------------------------------------
V="$HERE/verify-mp4.sh"
expect "good clip passes every expectation" 0 "$SH" "$V" --expect-size 1280x720 --expect-fps 30 \
  --expect-codec h264 --expect-pix-fmt yuv420p --expect-duration 3 --expect-audio no \
  --max-freeze 1 --min-unique 0.95 "$TMP/good.mp4"
expect "good clip JSON report" 0 "$SH" "$V" --json --expect-fps 30 "$TMP/good.mp4"
valid_json "verify prints JSON"
contains "JSON says ok" '"ok": true'
expect "missing color tags fail" 1 "$SH" "$V" "$TMP/untagged.mp4"
contains "the failing check is named" 'FAIL color_tags'
expect "black first frame fails" 1 "$SH" "$V" "$TMP/blackstart.mp4"
contains "first frame is the reason" 'FAIL first_frame'
contains "black stretch is the other reason" 'FAIL black'
expect "black start passes when allowed" 0 "$SH" "$V" --allow-black-start --max-black none "$TMP/blackstart.mp4"
expect "one black frame at 60fps breaks a 10ms limit" 1 "$SH" "$V" --max-black 0.01 "$TMP/flash.mp4"
contains "the black flash is named" 'FAIL black'
expect "the same frame fits a 17ms limit without rounding" 0 "$SH" "$V" --max-black 0.017 "$TMP/flash.mp4"
expect "wrong frame rate fails" 1 "$SH" "$V" --expect-fps 60 "$TMP/good.mp4"
expect "wrong size fails" 1 "$SH" "$V" --expect-size 3840x2160 "$TMP/good.mp4"
expect "duration out of tolerance fails" 1 "$SH" "$V" --expect-duration 4 "$TMP/good.mp4"
expect "a frozen tail fails --max-freeze" 1 "$SH" "$V" --max-freeze 1.5 "$TMP/frozen.mp4"
expect "a hold exactly at the limit fails" 1 "$SH" "$V" --allow-black-start --max-black none \
  --max-freeze 1.5 "$TMP/blackstart.mp4"
expect "short holds are reported without enforcing a limit" 0 "$SH" "$V" --json "$TMP/holds.mp4"
valid_json "short hold report"
contains "six frozen frames at the start" '"duration": 0.25'
contains "seven frozen frames end before the audio" '"duration": 0.29166'
expect "a short hold breaks a 200ms limit" 1 "$SH" "$V" --max-freeze 0.20 "$TMP/holds.mp4"
contains "the freeze check fails" 'FAIL freeze'
expect "seven frames at 24fps fit a 292ms limit" 0 "$SH" "$V" --max-freeze 0.292 "$TMP/holds.mp4"
expect "six shifted frames at 30fps reach 200ms" 1 "$SH" "$V" --max-freeze 0.2 "$TMP/tail30.mp4"
expect "six shifted frames at 30fps fit 200001us" 0 "$SH" "$V" --max-freeze 0.200001 "$TMP/tail30.mp4"
expect "six shifted frames at 24fps reach 250ms" 1 "$SH" "$V" --max-freeze 0.25 "$TMP/tail24.mp4"
expect "six shifted frames at 24fps fit 250001us" 0 "$SH" "$V" --max-freeze 0.250001 "$TMP/tail24.mp4"
expect "normal motion passes a sub-frame limit" 0 "$SH" "$V" --max-freeze 0.01 "$TMP/good.mp4"
expect "repeated frames fail --min-unique" 1 "$SH" "$V" --min-unique 0.8 "$TMP/frozen.mp4"
contains "unique ratio is reported" 'unique_frames'
expect "usage error" 2 "$SH" "$V" --expect-size huge "$TMP/good.mp4"
expect "unreadable input" 4 "$SH" "$V" "$TMP/nope.mp4"
printf 'not a video\n' >"$TMP/text.mp4"
expect "non-video JSON keeps its exit code" 4 "$SH" "$V" --json "$TMP/text.mp4"
sed -i.bak '/^verify-mp4:/d' "$TMP/last.out"
valid_json "non-video input still prints one JSON document"
contains "the failed check is named" '"name": "video_stream"'

# ---- contact-sheet ----------------------------------------------------------
C="$HERE/contact-sheet.sh"
expect "sheet every second" 0 "$SH" "$C" --every 1 --cols 3 --tile-width 320 "$TMP/good.mp4" "$TMP/sheet.png"
[ "$(size_of "$TMP/sheet.png")" = "992x196" ] && ok || bad "sheet is 3 tiles of 320 plus margins (got $(size_of "$TMP/sheet.png"))"
[ -s "$TMP/sheet.json" ] && ok || bad "sheet writes its tile map"
expect "times past the end are clamped" 0 "$SH" "$C" --at 0,1.5,0:09 --json "$TMP/good.mp4" "$TMP/clamp.png"
valid_json "sheet prints JSON"
contains "the clamp is reported" '"clamped": true'
expect "default sheet has nine tiles" 0 "$SH" "$C" "$TMP/good.mp4" "$TMP/nine.png"
contains "nine tiles in a 3x3 grid" '3x3 tiles'
expect "bad time is a usage error" 2 "$SH" "$C" --at soon "$TMP/good.mp4" "$TMP/x.png"

# ---- agent-take -------------------------------------------------------------
# Every fixture is fake: a stand-in product called acme, fixture HOMEs, and
# stand-in agents. Nothing here reads a real HOME, login, or credential.
A="$HERE/agent-take.sh"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL
mkdir -p "$TMP/home" "$TMP/prod" "$TMP/skill/acme/docs" "$TMP/outside" "$TMP/login"
printf 'not a real secret\n' >"$TMP/outside/gitconfig"
printf -- '---\nname: acme\ndescription: Inspect the demo world with acme.\n---\nRun acme.\n' \
  >"$TMP/skill/acme/SKILL.md"
printf 'notes\n' >"$TMP/skill/acme/docs/notes.md"
ln -s docs/notes.md "$TMP/skill/acme/notes.md"
cat >"$TMP/prod/acme" <<'EOF'
#!/bin/sh
# Stand-in product: demo data under ACME_DEMO=1. Otherwise it looks for real
# config, migrates a legacy dotfile into XDG config the way some CLIs do, and
# prints colored output.
if [ "${ACME_DEMO:-}" = 1 ]; then echo "demo world: Example Studio"; exit 0; fi
if [ "${1:-}" = check ]; then
  login=${CLAUDE_CONFIG_DIR:-${CODEX_HOME:-}}
  if [ -d "$login" ] && [ ! -e "$login/from-take" ] &&
    [ -z "${ANTHROPIC_API_KEY+x}${ANTHROPIC_AUTH_TOKEN+x}${ANTHROPIC_BASE_URL+x}${OPENAI_API_KEY+x}${OPENAI_BASE_URL+x}${PASSTHROUGH+x}" ]; then
    echo 'clean'
  fi
  echo 'probe-output-canary' >&2
  exit 0
fi
if [ -f "$HOME/.acmerc" ]; then
  /bin/mkdir -p "$XDG_CONFIG_HOME/acme" && /bin/cp "$HOME/.acmerc" "$XDG_CONFIG_HOME/acme/config"
  echo "migrated legacy config"; exit 0
fi
printf '\033[31mno config\033[0m\001\n'; exit 3
EOF
cat >"$TMP/agent" <<'EOF'
#!/usr/bin/env bash
# Stand-in agent: an npm-style #!/usr/bin/env script. Records what it saw.
[ -f .claude/settings.json ] && settings=yes || settings=no
printf 'PATH=%s\nHOME=%s\nCONFIG=%s\nSETTINGS=%s\nARGS=%s\n' "$PATH" "$HOME" \
  "${CLAUDE_CONFIG_DIR:-}" "$settings" "$*" >"$AGENT_REPORT"
[ "${ANTHROPIC_API_KEY:-}" = take-canary ] && echo 'take auth present' >>"$AGENT_REPORT"
exit 0
EOF
cat >"$TMP/codex-check" <<'EOF'
#!/usr/bin/env bash
[ "$1" = sandbox ] && [ -d "$CODEX_HOME" ] && [ ! -e "$CODEX_HOME/from-take" ] &&
  [ -z "${OPENAI_API_KEY+x}${OPENAI_BASE_URL+x}${PASSTHROUGH+x}${ACME_DEMO+x}" ]
EOF
cat >"$TMP/codex-no-sandbox" <<'EOF'
#!/usr/bin/env bash
# Stand-in Codex whose sandbox cannot start, as on a host without user namespaces.
if [ "$1" = sandbox ]; then echo "preflight-secret-canary" >&2; exit 1; fi
echo started >"$AGENT_REPORT"
EOF
chmod +x "$TMP/prod/acme" "$TMP/agent" "$TMP/codex-no-sandbox" "$TMP/codex-check"
take() {
  "$SH" "$A" --agent-bin "$TMP/agent" --agent-config "$TMP/login" --allow "$TMP/prod/acme" \
    --env ACME_DEMO=1 "$@"
}
export DEMO_REEL_CANARY_OUTER=should-not-leak
expect "dry run prints the command" 0 take --tool 'Bash(acme:*)' --tool 'Skill(acme)' \
  --skill "$TMP/skill/acme" --dry-run
contains "starts from an empty environment" 'env -i'
contains "a script agent runs through its interpreter" 'runs through'
contains "dontAsk permission mode" 'dontAsk'
contains "settings are passed" '--settings'
contains "setting sources" 'project\\,local'
contains "strict MCP config" 'strict-mcp-config'
contains "a throwaway HOME" 'HOME=.*temp.*dir.*/home'
contains "a dedicated login dir" "CLAUDE_CONFIG_DIR=$TMP/login"
contains "the demo variable reaches the take" 'ACME_DEMO=1'
contains "reads outside the studio are blocked" '"blockReadsOutsideWorkingDirectories": true'
contains "bypass mode is disabled" '"disableBypassPermissionsMode": "disable"'
contains "auto mode is disabled" '"disableAutoMode": "disable"'
contains "web tools are denied" '"deny": \["WebFetch", "WebSearch"\]'
lacks "a parent variable does not" 'DEMO_REEL_CANARY_OUTER'
lacks "never auto mode" 'permission-mode auto'
lacks "never bypass" 'dangerously'
ANTHROPIC_API_KEY=sk-selftest-secret ANTHROPIC_BASE_URL=endpoint-canary PASSTHROUGH=private-canary \
  expect "dry run JSON" 0 take --pass PASSTHROUGH --tool 'Bash(acme:*)' --dry-run --json
valid_json "dry run JSON parses"
lacks "auth secrets are masked" 'sk-selftest-secret'
lacks "provider URLs and pass-through values are masked" 'canary'
expect "codex dry run" 0 take --agent codex --dry-run
contains "codex read-only sandbox" 'read-only'
contains "codex never asks" 'never'
contains "codex signs in from its own dir" "CODEX_HOME=$TMP/login"

# A take with the stand-in agent: it must run through its interpreter with
# none on PATH, see the throwaway HOME, and leave no studio behind.
studio="$TMP/Example Studio"
AGENT_REPORT="$TMP/agent-report.txt" ANTHROPIC_API_KEY=take-canary expect "a script agent launches" 0 take --tool 'Bash(acme:*)' \
  --skill "$TMP/skill/acme" --dir "$studio" --pass AGENT_REPORT
grep -q '^PATH=.*/bin$' "$TMP/agent-report.txt" 2>/dev/null && ok || bad "the agent saw only the sandbox PATH"
grep -q '^HOME=.*studio-sandbox.*/home$' "$TMP/agent-report.txt" 2>/dev/null && ok || bad "the agent saw a throwaway HOME"
grep -q "^CONFIG=$TMP/login$" "$TMP/agent-report.txt" 2>/dev/null && ok || bad "the agent saw its dedicated login dir"
grep -q '^take auth present$' "$TMP/agent-report.txt" 2>/dev/null && ok || bad "the take retained its provider key"
grep -q '^SETTINGS=yes$' "$TMP/agent-report.txt" 2>/dev/null && ok || bad "the studio holds .claude/settings.json"
sandbox_dir=$(sed -n 's|^PATH=\(.*\)/bin$|\1|p' "$TMP/agent-report.txt")
[ -n "$sandbox_dir" ] && [ ! -e "$sandbox_dir" ] && ok || bad "the sandbox is deleted on exit"
[ ! -e "$studio" ] && ok || bad "the studio is deleted on exit"
expect "a missing login dir stops the take" 3 take --tool 'Bash(acme:*)' --agent-config "$TMP/never-logged-in"
mkdir -p "$TMP/fakehome/.claude"
take_in_fakehome() { HOME="$TMP/fakehome" take "$@"; }
expect "the operator's HOME is refused as a login dir" 2 take_in_fakehome --tool 'Bash(acme:*)' \
  --agent-config "$TMP/fakehome/" --dry-run
expect "the operator's ~/.claude is refused as a login dir" 2 take_in_fakehome --tool 'Bash(acme:*)' \
  --agent-config "$TMP/fakehome/.claude" --dry-run

touch "$TMP/login/from-take"
printf '{}\n' >"$TMP/login/.claude.json"
ANTHROPIC_API_KEY=key-canary ANTHROPIC_AUTH_TOKEN=token-canary ANTHROPIC_BASE_URL=endpoint-canary PASSTHROUGH=pass-canary \
  expect "Claude probes have empty login and no credentials" 0 take --tool 'Bash(acme:*)' --pass PASSTHROUGH \
  --prove --probe 'acme check command-canary' --probe-expect '^clean$'
lacks "proof text omits sensitive command and output" 'canary'
[ "$(cat "$TMP/login/.claude.json")" = '{}' ] && ok || bad "proof changed the take's trust settings"
OPENAI_API_KEY=key-canary OPENAI_BASE_URL=endpoint-canary PASSTHROUGH=pass-canary \
  expect "Codex preflight and probe keep credentials out" 0 take --agent codex --agent-bin "$TMP/codex-check" \
  --pass PASSTHROUGH --prove --json --probe 'acme check command-canary' --probe-expect '^clean$'
valid_json "redacted proof parses"
lacks "proof JSON omits sensitive command and output" 'canary'
expect "a probe without an expectation needs review" 1 take --tool 'Bash(acme:*)' \
  --prove --json --probe 'acme check'
contains "unasserted probes invalidate the proof" '"ok": false'
contains "the unresolved probe is named" '"status": "review"'
expect "a missing probe cannot satisfy an expectation" 2 take --tool 'Bash(acme:*)' --prove --probe-expect 'no config'
expect "a probe cannot write to its scratch login" 1 take --tool 'Bash(acme:*)' \
  --prove --probe 'echo marker > "$CLAUDE_CONFIG_DIR/saved"; echo clean' --probe-expect clean
contains "an unexpected login write fails the proof" 'FAIL writes'
expect "prove holds" 0 take --tool 'Bash(acme:*)' --skill "$TMP/skill/acme" --keep \
  --prove --probe acme --probe-expect 'no config'
contains "the probe matched despite a nonzero CLI exit" 'ok   probe.*exit 3'
contains "no symlinks in the studio" 'ok   links'
kept=$(sed -n 's/^agent-take: kept studio \(.*\) and sandbox .*/\1/p' "$TMP/last.out")
kept_sandbox=$(sed -n 's/^agent-take: kept studio .* and sandbox \(.*\)$/\1/p' "$TMP/last.out")
[ -f "$kept/.claude/skills/acme/SKILL.md" ] && ok || bad "the skill is copied into the studio"
[ -f "$kept/.claude/skills/acme/notes.md" ] && [ ! -L "$kept/.claude/skills/acme/notes.md" ] && ok ||
  bad "an internal link is copied as a file"
rm -rf "$kept" "$kept_sandbox"
expect "prove JSON with colored, control-character output" 0 take --tool 'Bash(acme:*)' \
  --prove --json --probe acme --probe-expect 'no config'
valid_json "prove JSON stays valid"
ln -s "$TMP/outside/gitconfig" "$TMP/skill/acme/.gitconfig"
expect "a skill link leaving the skill is refused" 2 take --tool 'Bash(x)' --skill "$TMP/skill/acme" --dry-run
rm -f "$TMP/skill/acme/.gitconfig"
printf 'not a real secret\n' >"$TMP/home/.acmerc"
expect "a proof refuses a real HOME" 2 env HOME="$TMP/home" "$SH" "$A" \
  --real-home --agent-bin "$TMP/agent" --allow "$TMP/prod/acme" --tool 'Bash(acme:*)' --prove --probe acme
expect "a probe that migrates config into XDG fails the proof" 1 take --tool 'Bash(acme:*)' \
  --prove --probe 'echo "not a real secret" > "$HOME/.acmerc"; acme' --probe-expect 'migrated legacy config'
contains "the write is named" 'xdg/config/acme/config'
lacks "the written contents are not printed" 'not a real secret'
expect "the throwaway HOME hides the dotfile" 0 env HOME="$TMP/home" "$SH" "$A" \
  --agent-bin "$TMP/agent" --agent-config "$TMP/login" --allow "$TMP/prod/acme" --tool 'Bash(acme:*)' \
  --prove --probe acme --probe-expect 'no config'
rm -f "$TMP/home/.acmerc"
expect "codex prove reports a sandbox that cannot start" 1 take --agent codex \
  --agent-bin "$TMP/codex-no-sandbox" --prove
contains "the sandbox failure is named" 'FAIL codex'
lacks "preflight diagnostics cannot expose credentials" 'preflight-secret-canary'
AGENT_REPORT="$TMP/codex-report.txt" expect "codex take refuses to start without its sandbox" 3 \
  take --agent codex --agent-bin "$TMP/codex-no-sandbox" --pass AGENT_REPORT
[ ! -e "$TMP/codex-report.txt" ] && ok || bad "codex did not start without a sandbox"
expect "Claude takes need a tool rule" 2 take
expect "Codex takes refuse tool rules" 2 take --agent codex --tool 'Bash(x)'
expect "the launcher owns PATH" 2 take --tool 'Bash(x)' --env PATH=/usr/bin
expect "the launcher owns the login dir" 2 take --tool 'Bash(x)' --env CLAUDE_CONFIG_DIR=/tmp
mkdir -p "$TMP/used" && : >"$TMP/used/notes.txt"
expect "a used studio dir is refused" 4 take --tool 'Bash(x)' --dir "$TMP/used"
expect "a missing agent binary" 3 "$SH" "$A" --agent-bin "$TMP/no-such-agent" --tool 'Bash(x)' --dry-run
printf '#!/usr/bin/env no-such-interpreter\n' >"$TMP/stranded-agent"
chmod +x "$TMP/stranded-agent"
expect "an agent whose interpreter is missing" 3 "$SH" "$A" --agent-bin "$TMP/stranded-agent" \
  --tool 'Bash(x)' --dry-run

# ---- capture-web (browser) --------------------------------------------------
W="$HERE/capture-web.mjs"
if command -v node >/dev/null 2>&1; then
  expect "a missing page is a usage error, before any Playwright lookup" 2 \
    env DEMO_REEL_PLAYWRIGHT= node "$W" --url "$TMP/no-such-page.html" --out "$TMP/never.mp4"
fi
browser=0
if command -v node >/dev/null 2>&1; then
  case $(node "$W" --probe 2>/dev/null) in *'"launch":"ok"'*) browser=1 ;; esac
fi
if [ "$browser" -eq 1 ]; then
  cat >"$TMP/anim.html" <<'EOF'
<!doctype html><html><head><meta charset="utf-8"><style>
body { margin: 0; background: #0a0812; color: #fff; font: 700 48px sans-serif }
.box { position: absolute; top: 120px; left: 80px; width: 160px; height: 160px; background: #e135ff;
       animation: slide 2s ease-in-out infinite alternate }
@keyframes slide { to { transform: translateX(1200px) rotate(180deg) } }
.late { position: absolute; top: 420px; left: 80px; width: 120px; height: 120px; background: #80ffea;
        opacity: 0; transition: opacity 600ms linear, transform 600ms ease-out }
.late.on { opacity: 1; transform: translateX(600px) }
canvas { position: absolute; top: 620px; left: 80px }
</style></head><body><div id="t"></div><div class="box"></div><div class="late"></div>
<canvas id="c" width="1600" height="360"></canvas><script>
const dots = Array.from({ length: 40 }, () => [Math.random() * 1600, Math.random() * 360, Math.random() * 360])
const t0 = performance.now(), c = document.getElementById('c').getContext('2d')
setTimeout(() => document.querySelector('.late').classList.add('on'), 500)
function tick(ts) {
  const t = performance.now() - t0
  document.getElementById('t').textContent = (t / 1000).toFixed(2) + 's'
  c.clearRect(0, 0, 1600, 360)
  for (const [x, y, h] of dots) { c.fillStyle = `hsl(${(h + ts / 10) % 360} 90% 60%)`; c.fillRect((x + t / 5) % 1600, y, 18, 18) }
  requestAnimationFrame(tick)
}
requestAnimationFrame(tick)
</script></body></html>
EOF
  digest() { sed -n 's/.*"digest":"\([0-9a-f]*\)".*/\1/p' "$TMP/last.out"; }
  expect "first web capture" 0 node "$W" --url "$TMP/anim.html" --frames "$TMP/run-a" \
    --seconds 1 --fps 30 --scale 1 --json
  first=$(digest)
  expect "second web capture" 0 node "$W" --url "$TMP/anim.html" --frames "$TMP/run-b" \
    --seconds 1 --fps 30 --scale 1 --json
  second=$(digest)
  [ -n "$first" ] && [ "$first" = "$second" ] && ok || bad "two captures give identical frames ($first vs $second)"
  # A determinism check that passes on a page that never moved proves nothing.
  if cmp -s "$TMP/run-a/00000.png" "$TMP/run-a/00029.png"; then bad "the captured page moved"; else ok; fi
  # A slow GPU process start once left a canvas blank for its first frames.
  # Delay the GPU launch on purpose: the frames must still match.
  printf '#!/bin/sh\nsleep 2\nexec "$@"\n' >"$TMP/slow-gpu.sh"
  chmod +x "$TMP/slow-gpu.sh"
  if node "$W" --url "$TMP/anim.html" --frames "$TMP/run-slow" --seconds 1 --fps 30 --scale 1 --json \
    --browser-arg="--gpu-launcher=$TMP/slow-gpu.sh" >"$TMP/last.out" 2>&1; then
    slow=$(digest)
    [ "$slow" = "$first" ] && ok || bad "a slow GPU start changes the frames ($slow vs $first)"
  else
    skip=$((skip + 1))
    printf '  skip  slow GPU case: Chromium would not launch with a GPU launcher here\n'
  fi
  expect "capture to MP4" 0 node "$W" --url "$TMP/anim.html" --out "$TMP/web.mp4" --seconds 1 --fps 30 --scale 1
  expect "captured MP4 meets its contract" 0 "$SH" "$V" --expect-size 1920x1080 --expect-fps 30 \
    --expect-duration 1 --min-unique 0.9 "$TMP/web.mp4"
  expect "title card still" 0 node "$W" --still "$TMP/card.png" --at 900 --scale 1 \
    --url "$SKILL/assets/card.html#kicker=selftest&title=Every%20shot%20is%20a%20test."
  [ "$(size_of "$TMP/card.png")" = "1920x1080" ] && ok || bad "card renders at 1920x1080"
  # An interrupted capture must leave nothing at the target path, not a short
  # but valid MP4, and no partial beside it.
  mkdir -p "$TMP/cut"
  node "$W" --url "$TMP/anim.html" --out "$TMP/cut/take.mp4" --seconds 2.5 --fps 30 --scale 1 \
    >"$TMP/last.out" 2>&1 &
  capture=$!
  sleep 1.5
  kill -TERM "$capture" 2>/dev/null
  wait "$capture"
  [ $? -eq 143 ] && ok || bad "an interrupted capture exits 143"
  [ -z "$(ls -A "$TMP/cut")" ] && ok || bad "an interrupted capture leaves no file ($(ls -A "$TMP/cut"))"
  expect "timer overlay frames" 0 node "$W" --transparent --fps 10 --seconds 1 --scale 0.5 \
    --url "$SKILL/assets/timer.html#map=0:0,1:20" --frames "$TMP/timer"
  [ -s "$TMP/timer/00009.png" ] && ok || bad "timer writes one PNG per frame"
  expect "transparent MP4 is refused" 2 node "$W" --url "$TMP/anim.html" --out "$TMP/x.mp4" --transparent
else
  if [ "${DEMO_REEL_REQUIRE_BROWSER:-0}" = 1 ]; then
    bad "browser cases required but Playwright or Chromium is unavailable"
  else
    skip=$((skip + 1))
    printf '  skip  browser cases: Playwright with a launchable Chromium not found (see doctor.sh)\n'
  fi
fi

printf '\n%d passed, %d failed, %d skipped\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
