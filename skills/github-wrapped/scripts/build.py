#!/usr/bin/env python3
"""Build a GitHub Wrapped story into one self-contained page, and refuse to build a leaky one.

Takes the story you authored (cards, look, copy), embeds the shareable facts and
the player, inlines local images and fonts, and writes a single HTML file. The
build fails when:

  - a private name from year.full.json appears anywhere in the page
  - a data-fact path does not resolve to a value
  - the page loads anything from the network
  - the embedded data is not the shareable file

It also lists every number typed by hand in card text, so each can be checked
against the data. Python 3.9+, no dependencies, no network.

  build.py story.html --facts data/year.share.json --full data/year.full.json --out dist/index.html
  build.py story.html --facts ... --full ... --out dist/index.html --base-url https://me.github.io/wrapped-2026/
  build.py story.html --facts ... --full ... --out dist/index.html --extra story.json --allow 'api'

Exit codes: 0 built, 1 a check failed (nothing is written), 2 usage, 4 bad input.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Optional

ASSETS = Path(__file__).resolve().parent.parent / "assets"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
REMOTE = re.compile(r"^(?:https?:)?//", re.I)
SKIP_URL = re.compile(r"^(?:data:|#|mailto:|javascript:|about:)", re.I)
CSS_URL = re.compile(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)")
BASE64 = re.compile(r"data:[\w.+/-]+;base64,[A-Za-z0-9+/=]+")
NUMBER = re.compile(r"\d[\d,.]*\d|\d")
FORMATS = {"int", "compact", "percent", "fixed1", "hour", "date", "month", "text"}


class Story(HTMLParser):
    """Reads the authored page: cards, bindings, loaded resources, and hand-typed text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict] = []
        self.cards: list[dict] = []
        self.bindings: list[tuple[str, str, Optional[str]]] = []  # (card, path, format)
        self.sources: list[tuple[str, str]] = []  # (card, path) for data-fact-src
        self.loads: list[tuple[str, str, str]] = []  # (tag, attribute, url)
        self.styles: list[str] = []
        self.ids: list[str] = []
        self.has_story = False
        self.title = ""
        self.description = ""

    def _card(self) -> Optional[dict]:
        for frame in reversed(self.stack):
            if frame.get("card") is not None:
                return frame["card"]
        return None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        self._open(tag, dict(attrs), tag not in VOID)

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        self._open(tag, dict(attrs), False)

    def _open(self, tag: str, attr: dict, push: bool) -> None:
        classes = (attr.get("class") or "").split()
        frame: dict[str, Any] = {"tag": tag, "card": None, "quiet": tag in ("script", "style", "title")}
        if tag == "main" and "story" in classes:
            self.has_story = True
        if attr.get("id"):
            self.ids.append(attr["id"])
        if tag == "section" and "card" in classes:
            card = {"id": attr.get("id") or "", "cover": "data-cover" in attr, "text": []}
            self.cards.append(card)
            frame["card"] = card
        current = frame["card"] or self._card()
        where = current["id"] or ("cover" if current and current["cover"] else "") if current else ""
        if "data-fact" in attr:
            self.bindings.append((where, attr["data-fact"] or "", attr.get("data-format")))
            frame["quiet"] = True
        if "data-fact-src" in attr:
            self.sources.append((where, attr["data-fact-src"] or ""))
        if tag == "meta" and attr.get("name") == "description":
            self.description = attr.get("content") or ""
        for name in ("src", "href", "poster", "data"):
            if attr.get(name) and not (tag == "a" and name == "href"):
                self.loads.append((tag, name, attr[name]))
        if attr.get("srcset"):
            self.loads.append((tag, "srcset", attr["srcset"]))
        if attr.get("style"):
            self.styles.append(attr["style"])
        if push:
            self.stack.append(frame)

    def handle_endtag(self, tag: str) -> None:
        for position in range(len(self.stack) - 1, -1, -1):
            if self.stack[position]["tag"] == tag:
                del self.stack[position:]
                return

    def handle_data(self, data: str) -> None:
        if not self.stack:
            return
        top = self.stack[-1]
        if top["tag"] == "style":
            self.styles.append(data)
        if top["tag"] == "title":
            self.title += data
        if any(frame["quiet"] for frame in self.stack):
            return
        card = self._card()
        if card is not None and data.strip():
            card["text"].append(data.strip())


def resolve(space: dict, path: str) -> Any:
    value: Any = space
    for key in path.split("."):
        if isinstance(value, list):
            # Digits only: Python would accept -1, the player's JavaScript would not.
            if not key.isdigit() or int(key) >= len(value):
                return None
            value = value[int(key)]
        elif isinstance(value, dict):
            value = value.get(key)
        else:
            return None
    return value


def data_uri(path: Path) -> str:
    kind = mimetypes.guess_type(path.name)[0] or {".woff2": "font/woff2", ".woff": "font/woff"}.get(
        path.suffix.lower(), "application/octet-stream"
    )
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def find_leaks(views: list[str], terms: list[str], allowed: set[str]) -> tuple[list, list]:
    """Find private terms as whole words in any view of the page.

    Returns (leaks, waived): each a list of (term, context). Inlined images and fonts are
    skipped: base64 is not readable text, and a short term would match inside it by chance.
    """
    texts = [(BASE64.sub("data:", view), BASE64.sub("data:", view).lower()) for view in views]
    leaks, waived = [], []
    for term in terms:
        needle = " ".join(term.lower().split())
        if not needle:
            continue
        pattern = None
        for text, lowered in texts:
            if needle not in lowered:
                continue
            pattern = pattern or re.compile(r"(?<![a-z0-9_])" + re.escape(needle) + r"(?![a-z0-9_])")
            hits = list(pattern.finditer(lowered))
            if not hits:
                continue
            bucket = waived if needle in allowed else leaks
            for hit in hits[: 5 if needle in allowed else 1]:
                start, end = max(0, hit.start() - 40), min(len(text), hit.end() + 40)
                bucket.append((term, " ".join(text[start:end].split())))
            break
    return leaks, waived


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("story", type=Path, help="the authored story page")
    parser.add_argument("--facts", type=Path, required=True, help="year.share.json from collect.py")
    parser.add_argument("--full", type=Path, required=True, help="year.full.json; supplies the private terms to scan for")
    parser.add_argument("--out", type=Path, required=True, help="the single HTML file to write")
    parser.add_argument("--extra", type=Path, help="JSON of story-specific facts, bound as story.<key>")
    parser.add_argument("--base-url", help="where the page will be hosted; enables absolute link-preview tags")
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="TERM",
        help="a private term that is confirmed harmless in this page (for example a common word); repeatable",
    )
    parser.add_argument("--json", action="store_true", help="print the receipt as JSON")
    args = parser.parse_args()

    try:
        source = args.story.read_text(encoding="utf-8")
        share = json.loads(args.facts.read_text(encoding="utf-8"))
        full = json.loads(args.full.read_text(encoding="utf-8"))
        extra = json.loads(args.extra.read_text(encoding="utf-8")) if args.extra else {}
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"cannot read input: {error}", file=sys.stderr)
        return 4
    if not isinstance(extra, dict):
        print("--extra must be a JSON object", file=sys.stderr)
        return 4

    errors: list[str] = []
    review: list[str] = []
    if (share.get("meta") or {}).get("audience") != "safe to embed":
        errors.append(f"{args.facts} is not the shareable file; pass year.share.json as --facts")
    if "private_terms" not in full:
        errors.append(f"{args.full} has no private_terms; pass year.full.json as --full")

    story = Story()
    story.feed(source)
    cards = [card for card in story.cards if not card["cover"]]
    covers = [card for card in story.cards if card["cover"]]
    if not story.has_story:
        errors.append('no <main class="story"> found')
    if not cards:
        errors.append('no <section class="card"> found')
    for card in cards:
        if not card["id"]:
            errors.append('every card needs an id (it names the card image and the deep link)')
            break
        # The id becomes a file name, a URL fragment, and an export target; "cover" is the cover's.
        if not re.fullmatch(r"[a-z][a-z0-9-]*", card["id"]) or card["id"] == "cover":
            errors.append(f'card id "{card["id"]}" must be lowercase letters, digits, and hyphens, and not "cover"')
    duplicates = sorted({name for name in story.ids if story.ids.count(name) > 1})
    if duplicates:
        errors.append(f"duplicate ids: {', '.join(duplicates)}")
    if len(covers) > 1:
        errors.append("more than one data-cover card")
    if not covers:
        review.append("no data-cover card: link previews and the profile README have no cover image")

    space = {**share.get("facts", {}), "profile": share.get("profile", {}), "meta": share.get("meta", {}), "story": extra}
    for card, path, name in story.bindings:
        value = resolve(space, path)
        where = f'card "{card}"' if card else "outside a card"
        if value is None:
            errors.append(f"{where}: data-fact \"{path}\" has no value")
        elif isinstance(value, (dict, list)):
            errors.append(f"{where}: data-fact \"{path}\" is not a single value")
        if name and name not in FORMATS:
            errors.append(f"{where}: unknown data-format \"{name}\"")
    for where, path in story.sources:
        value = resolve(space, path)
        if not isinstance(value, str) or not value.startswith("data:"):
            errors.append(f'data-fact-src "{path}" must resolve to an embedded data: image, such as profile.avatar')

    # Resources: remote ones fail the build, local images and fonts are inlined.
    base = args.story.resolve().parent
    page = source

    def inline(url: str, context: str) -> Optional[str]:
        if SKIP_URL.match(url):
            return None
        if REMOTE.match(url):
            errors.append(f"{context} loads {url} from the network; ship it as a local file or inline it")
            return None
        target = (base / url.split("#", 1)[0].split("?", 1)[0]).resolve()
        if not target.is_relative_to(base):
            errors.append(f"{context} reaches outside the story directory: {url}")
            return None
        if not target.is_file():
            errors.append(f"{context} points at a missing file: {url}")
            return None
        return data_uri(target)

    for tag, name, url in story.loads:
        if SKIP_URL.match(url):
            continue
        if tag in ("script", "iframe", "object", "embed") or (tag == "link" and not url.lower().endswith((".png", ".svg", ".ico"))):
            errors.append(f"<{tag} {name}=\"{url}\"> is a separate resource; inline scripts and styles in the page")
            continue
        if name == "srcset":
            errors.append(f"<{tag} srcset> cannot be inlined; give the image one src")
            continue
        replacement = inline(url, f"<{tag} {name}>")
        if replacement:
            written = f'{name}="{url}"'
            if written not in page:
                errors.append(f"<{tag} {name}> could not be inlined: write it as {name}=\"{url}\" in double quotes")
            page = page.replace(written, f'{name}="{replacement}"')
    for sheet in story.styles:
        for match in CSS_URL.finditer(sheet):
            url = match.group(2).strip()
            replacement = inline(url, "a CSS url()")
            if replacement:
                page = page.replace(match.group(0), f'url("{replacement}")')
        if re.search(r"@import", sheet):
            errors.append("@import loads a separate stylesheet; inline it")

    # Numbers typed by hand cannot be checked against the data by a script; list them for review.
    years = {str(share.get("meta", {}).get(key, ""))[:4] for key in ("from", "to")}
    for card in story.cards:
        found = [n for n in NUMBER.findall(" ".join(card["text"])) if n not in years]
        if found:
            name = card["id"] or "cover"
            review.append(f'card "{name}" has numbers typed by hand: {", ".join(dict.fromkeys(found))}')

    title = " ".join(story.title.split()) or "GitHub Wrapped"
    description = story.description or f"{share.get('profile', {}).get('name', '')}'s year on GitHub".strip()
    head = [
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f'<meta property="og:title" content="{html.escape(title, quote=True)}">',
        f'<meta property="og:description" content="{html.escape(description, quote=True)}">',
        '<meta property="og:type" content="website">',
    ]
    if args.base_url:
        home = args.base_url.rstrip("/") + "/"
        if not re.match(r"^https://", home):
            errors.append("--base-url must be an https:// address")
        head += [
            f'<meta property="og:url" content="{html.escape(home, quote=True)}">',
            f'<meta property="og:image" content="{html.escape(home, quote=True)}cover.png">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            '<meta name="twitter:card" content="summary_large_image">',
        ]
    else:
        review.append("no --base-url: the page works, but links to it unfurl without an image")
    if not story.description:
        head.append(f'<meta name="description" content="{html.escape(description, quote=True)}">')
    embedded = {"meta": share.get("meta", {}), "profile": share.get("profile", {}), "facts": share.get("facts", {}), "story": extra}
    plain = json.dumps(embedded, ensure_ascii=False, separators=(",", ":"))
    # Inside a <script>, "<" could close the element or open a comment; a JSON unicode escape cannot.
    blob = plain.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    head.append(f'<meta name="gw-cards" content="{",".join(card["id"] for card in cards)}">')
    head.append(f'<meta name="gw-cover" content="{"yes" if covers else "no"}">')
    player_css = (ASSETS / "player.css").read_text(encoding="utf-8")
    player_js = (ASSETS / "player.js").read_text(encoding="utf-8")
    opening = re.search(r"<head[^>]*>", page, re.I)
    closing = re.search(r"</head>", page, re.I)
    if not opening or not closing:
        errors.append("the story needs a <head>")
    else:
        top = "\n" + "\n".join(head) + f"\n<style id=\"gw-player\">\n{player_css}</style>\n"
        tail = f'<script type="application/json" id="gw-facts">{blob}</script>\n<script id="gw-player-js">\n{player_js}</script>\n'
        page = page[: opening.end()] + top + page[opening.end() : closing.start()] + tail + page[closing.start() :]

    # Scan what was authored and what is embedded, as written, with entities decoded, and as the
    # visible text with tags removed, so a term is found however the markup spells it.
    allowed = {" ".join(term.lower().split()) for term in args.allow}
    authored = source + "\n" + plain
    visible = html.unescape(re.sub(r"<[^>]*>", "", source))
    leaks, waived = find_leaks([authored, html.unescape(authored), visible], full.get("private_terms", []), allowed)
    for term, context in leaks:
        errors.append(f'private term "{term}" appears in the page: …{context}…')
    for term, context in waived:
        review.append(f'allowed private term "{term}" appears here: …{context}…')

    receipt = {
        "ok": not errors,
        "out": str(args.out),
        "cards": [card["id"] for card in cards],
        "cover": bool(covers),
        "bindings": len(story.bindings),
        "private_terms_checked": len(full.get("private_terms", [])),
        "allowed": sorted(allowed),
        "bytes": len(page.encode("utf-8")),
        "errors": errors,
        "review": review,
    }
    if not errors:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(page, encoding="utf-8")
    if args.json:
        print(json.dumps(receipt, indent=2))
    else:
        for message in errors:
            print(f"FAIL  {message}")
        for message in review:
            print(f"review  {message}")
        if errors:
            print(f"not built: {len(errors)} problem(s)")
        else:
            print(
                f"built {args.out}: {len(cards)} cards, {len(story.bindings)} bound facts, "
                f"{receipt['bytes'] // 1024} KB, {receipt['private_terms_checked']} private terms checked, none found"
                + (f", {len(allowed)} allowed by hand" if allowed else "")
            )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
