#!/usr/bin/env python3
"""Export a built GitHub Wrapped page as share images, and as a kit for a profile README.

Screenshots each card through the page's own export mode with a headless
Chromium-family browser, then checks every image's size. Python 3.9+; needs
Chrome, Chromium, Edge, Brave, or a Playwright Chromium. ffmpeg is optional
and only used for --gif.

  cards.py dist/index.html                      # dist/cards/NN-id.png at 1080x1920, dist/cover.png at 1200x630
  cards.py dist/index.html --embed embed --url https://me.github.io/wrapped-2026/
                                                # embed/wrapped/*.png at half size, embed/README-snippet.md
  cards.py dist/index.html --embed embed --gif  # also embed/wrapped/wrapped.gif

Exit codes: 0 ok, 1 an image came out wrong, 2 usage, 3 no browser found, 4 bad input.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from typing import Iterator, Optional

MAC_APPS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
]
ON_PATH = [
    "chrome-headless-shell",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
    "brave-browser",
]
MANIFEST = re.compile(r'<meta name="gw-(cards|cover)" content="([^"]*)">')
# Written into every image this script makes, so a later run can tell its own files from
# anything else in the folder.
MARK = b"github-wrapped export"


def find_browser(explicit: Optional[str]) -> Optional[str]:
    for candidate in [explicit, os.environ.get("WRAPPED_BROWSER")]:
        if candidate:
            return candidate if Path(candidate).exists() or shutil.which(candidate) else None
    caches = [Path.home() / "Library/Caches/ms-playwright", Path.home() / ".cache/ms-playwright"]
    for cache in caches:
        shells = sorted(cache.glob("chromium_headless_shell-*/*/*headless*shell*"), reverse=True)
        for shell in shells:
            if shell.is_file() and os.access(shell, os.X_OK):
                return str(shell)
    for name in ON_PATH:
        found = shutil.which(name)
        if found:
            return found
    for app in MAC_APPS:
        if Path(app).exists():
            return app
    return None


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", header[16:24])


def unfilter(kind: int, line: bytes, above: bytes, step: int) -> bytes:
    """Undo one PNG scanline filter. `above` is the decoded previous row, `step` the bytes per pixel."""
    out = bytearray(line)
    for i in range(len(out)):
        left = out[i - step] if i >= step else 0
        if kind == 1:
            guess = left
        elif kind == 2:
            guess = above[i]
        elif kind == 3:
            guess = (left + above[i]) >> 1
        else:
            corner = above[i - step] if i >= step else 0
            base = left + above[i] - corner
            near = (abs(base - left), abs(base - above[i]), abs(base - corner))
            guess = left if near[0] <= near[1] and near[0] <= near[2] else above[i] if near[1] <= near[2] else corner
        out[i] = (out[i] + guess) & 255
    return bytes(out)


def pixel_rows(path: Path) -> Iterator[bytes]:
    """Decode a PNG row by row. Yields nothing for a layout a browser screenshot never uses."""
    data = path.read_bytes()
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
    step = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if depth != 8 or step is None or interlace:
        return
    packed, offset = b"", 8
    while offset < len(data):
        length, kind = struct.unpack(">I4s", data[offset : offset + 8])
        if kind == b"IDAT":
            packed += data[offset + 8 : offset + 8 + length]
        offset += 12 + length
    rows = zlib.decompress(packed)
    stride = width * step
    still = bytes(stride - step)
    above = bytes(stride)
    for row in range(height):
        start = row * (stride + 1)
        kind, line = rows[start], rows[start + 1 : start + 1 + stride]
        if kind == 0:
            current = line
        elif kind == 2 and not line.strip(b"\0"):
            current = above
        elif kind in (1, 4) and line[step:] == still and above == above[:step] * width:
            # No change from the pixel to the left, under a row that is itself one color:
            # the row repeats its first pixel, whichever of these two filters wrote it.
            lead = line[:step] if kind == 1 else bytes((line[i] + above[i]) & 255 for i in range(step))
            current = lead * width
        else:
            current = unfilter(kind, line, above, step)
        yield current
        above = current


def is_flat(path: Path) -> bool:
    """True when every pixel is one color, which is what a card that never drew looks like.

    Stops at the first row that differs from the first pixel, so a drawn card answers quickly.
    An image that cannot be decoded is reported as not flat rather than guessed at.
    """
    width = png_size(path)[0]
    wanted = None
    for current in pixel_rows(path):
        wanted = wanted or current[: len(current) // width] * width
        if current != wanted:
            return False
    return wanted is not None


def stamp(path: Path) -> None:
    """Mark an exported image as this script's own."""
    data = path.read_bytes()
    if path.suffix == ".png":
        body = b"tEXt" + b"Software\0" + MARK
        chunk = struct.pack(">I", len(body) - 4) + body + struct.pack(">I", zlib.crc32(body))
        path.write_bytes(data[:33] + chunk + data[33:])  # straight after the 33-byte header
    elif data.endswith(b";"):
        path.write_bytes(data[:-1] + b"\x21\xfe" + bytes([len(MARK)]) + MARK + b"\0;")  # a GIF comment block


def owned(path: Path) -> bool:
    if path.suffix not in (".png", ".gif") or not path.is_file():
        return False
    data = path.read_bytes()
    return MARK in data[:256] or MARK in data[-64:]


def sweep(directory: Path) -> None:
    """Remove images an earlier export left here, so a card that was renamed, dropped, or
    made private again cannot ride along in a folder that gets published whole. Only files
    carrying this script's mark go; anything else in the folder is someone else's."""
    if directory.is_dir():
        for stale in directory.iterdir():
            if owned(stale):
                stale.unlink()


def shoot(browser: str, page: Path, target: str, size: tuple[int, int], out: Path, profile: str) -> Optional[str]:
    """Screenshot one export view. Returns an error message, or None when the image is right."""
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not owned(out):
        return f"{out.name}: a file of that name is already there and this script did not write it; move it first"
    if out.exists():
        out.unlink()
    command = [
        browser,
        "--headless",
        f"--screenshot={out}",
        f"--window-size={size[0]},{size[1]}",
        "--force-device-scale-factor=1",
        "--hide-scrollbars",
        "--virtual-time-budget=5000",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        f"--user-data-dir={profile}",
        # The page is told its scale: a browser's headless viewport is not always the window asked for.
        f"{page.resolve().as_uri()}?export={target}&scale={size[0] / (1200 if target == 'cover' else 1080):g}",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return f"{out.name}: the browser did not finish within 90s"
    if result.returncode != 0 or not out.exists():
        return f"{out.name}: the browser exited {result.returncode} ({(result.stderr or '').strip()[-200:]})"
    try:
        got = png_size(out)
    except (OSError, ValueError) as error:
        return f"{out.name}: {error}"
    if got != size:
        return f"{out.name}: expected {size[0]}x{size[1]}, got {got[0]}x{got[1]}"
    try:
        if is_flat(out):
            return f"{out.name}: the image is one flat color; the card did not draw"
    except (zlib.error, struct.error, IndexError) as error:
        return f"{out.name}: unreadable PNG ({error})"
    stamp(out)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", type=Path, help="the built page (dist/index.html)")
    parser.add_argument("--out", type=Path, help="directory for full-size cards (default: cards/ next to the page)")
    parser.add_argument("--embed", type=Path, metavar="DIR", help="also write a profile README kit into DIR")
    parser.add_argument("--url", help="where the page is hosted; the README images link to it")
    parser.add_argument("--gif", action="store_true", help="with --embed: an animated GIF of the cards (needs ffmpeg)")
    parser.add_argument("--seconds", type=float, default=2.5, help="seconds per card in the GIF (default 2.5)")
    parser.add_argument("--browser", help="browser binary (or set WRAPPED_BROWSER)")
    parser.add_argument("--json", action="store_true", help="print the receipt as JSON")
    args = parser.parse_args()

    if not args.page.is_file():
        print(f"no such page: {args.page}", file=sys.stderr)
        return 4
    text = args.page.read_text(encoding="utf-8")
    # build.py records the cards it parsed, so this script never has to re-read the markup.
    # Its tags open the <head>, so the first of each is the real one whatever the story holds.
    manifest: dict[str, str] = {}
    for key, value in MANIFEST.findall(text):
        manifest.setdefault(key, value)
    ids = [name for name in manifest.get("cards", "").split(",") if name]
    cover = manifest.get("cover") == "yes"
    if not ids:
        print("no card list found in the page; build it with build.py first", file=sys.stderr)
        return 4
    browser = find_browser(args.browser)
    if not browser:
        print(
            "no Chromium-family browser found. Install Chrome, or run `npx playwright install chromium`, "
            "or pass --browser PATH",
            file=sys.stderr,
        )
        return 3
    if args.gif and not args.embed:
        parser.error("--gif goes with --embed")
    if args.gif and not shutil.which("ffmpeg"):
        print("--gif needs ffmpeg on PATH", file=sys.stderr)
        return 3

    out = args.out or args.page.parent / "cards"
    names = [f"{index + 1:02d}-{name}.png" for index, name in enumerate(ids)]
    problems: list[str] = []
    written: list[str] = []
    sweep(out)
    stale_cover = args.page.parent / "cover.png"
    if owned(stale_cover):
        stale_cover.unlink()
    if args.embed:
        sweep(args.embed / "wrapped")
    with tempfile.TemporaryDirectory(prefix="wrapped-browser-") as profile:
        jobs = [(name, (1080, 1920), out / file) for name, file in zip(ids, names)]
        if cover:
            jobs.append(("cover", (1200, 630), args.page.parent / "cover.png"))
        if args.embed:
            kit = args.embed / "wrapped"
            jobs += [(name, (540, 960), kit / file) for name, file in zip(ids, names)]
            if cover:
                jobs.append(("cover", (1200, 630), kit / "cover.png"))
        for target, size, path in jobs:
            error = shoot(browser, args.page, target, size, path, profile)
            if error:
                problems.append(error)
            else:
                written.append(str(path))

    snippet = None
    if args.embed and not problems:
        kit = args.embed / "wrapped"
        link = (args.url.rstrip("/") + "/") if args.url else None
        if args.gif and (kit / "wrapped.gif").exists():
            # The sweep took any earlier export, so a GIF still here is someone else's.
            problems.append("wrapped.gif: a file of that name is already there and this script did not write it")
        elif args.gif:
            listing = kit / "frames.txt"
            lines = []
            for file in names:
                lines += [f"file '{file}'", f"duration {args.seconds}"]
            lines.append(f"file '{names[-1]}'")
            listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
            gif = kit / "wrapped.gif"
            run = subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-vf", "scale=432:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    "-loop", "0", str(gif),
                ],
                capture_output=True,
                text=True,
            )
            listing.unlink()
            if run.returncode != 0 or not gif.exists():
                problems.append(f"wrapped.gif: ffmpeg failed ({run.stderr.strip()[-200:]})")
            else:
                stamp(gif)
                written.append(str(gif))
        alt = re.search(r"<title>(.*?)</title>", text, re.S | re.I)
        label = " ".join(alt.group(1).split()) if alt else "GitHub Wrapped"

        def anchor(inner: str, fragment: str = "") -> str:
            return f'<a href="{link}{fragment}">{inner}</a>' if link else inner

        parts = ["<!-- GitHub Wrapped: copy the wrapped/ folder next to this README -->"]
        if cover:
            parts.append(anchor(f'<img src="wrapped/cover.png" alt="{label}" width="100%">'))
        if args.gif and not problems:
            moving = f'<img src="wrapped/wrapped.gif" alt="{label}, card by card" width="320">'
            parts.append(f'<p align="center">{anchor(moving)}</p>')
        else:
            width = max(10, min(24, 96 // min(len(ids), 5)))
            # Five fit a README row: the opening four and the last card, which is the summary.
            row = list(zip(ids, names))
            row = row if len(row) <= 5 else row[:4] + row[-1:]
            thumbs = [
                anchor(f'<img src="wrapped/{file}" alt="{label}: {name}" width="{width}%">', f"#{name}")
                for name, file in row
            ]
            parts.append('<p align="center">\n  ' + "\n  ".join(thumbs) + "\n</p>")
        snippet = args.embed / "README-snippet.md"
        snippet.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
        written.append(str(snippet))

    receipt = {"ok": not problems, "browser": browser, "cards": len(ids), "cover": cover, "written": written, "problems": problems}
    if args.json:
        print(json.dumps(receipt, indent=2))
    else:
        for problem in problems:
            print(f"FAIL  {problem}")
        print(f"{len(written)} files written with {Path(browser).name}: {len(ids)} cards" + (", cover" if cover else ", no cover card"))
        if snippet:
            print(f"profile README kit: copy {args.embed / 'wrapped'}/ into the profile repository and paste {snippet}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
