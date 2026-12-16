#!/usr/bin/env python3
"""Collect one year of a person's GitHub activity through the gh CLI.

Writes two files into --out:

  year.full.json   everything the token can see, for the agent to read while
                   finding the story. Never embed or publish this file.
  year.share.json  the same facts with private work reduced to counts and
                   aliases. The only data a shared page may carry.

Private repositories stay unnamed unless --name-private allows them. Needs
gh (authenticated) and Python 3.9+; no other dependencies. Read-only: every
request is a GraphQL query.

GitHub budgets GraphQL CPU per account, shared with everything else using the
same login, so line-count queries run one at a time and a secondary rate limit
is waited out rather than retried into. A year with thousands of pull requests
takes several minutes; --rederive reuses what was collected.

  collect.py --out wrapped/data
  collect.py --out wrapped/data --year 2026 --tz Europe/Berlin
  collect.py --out wrapped/data --rederive --name-private 'me/side-project' --name-private 'me/*'

Exit codes: 0 ok (gaps, if any, are listed in meta.gaps), 2 usage,
3 gh missing or not signed in, 4 the first query failed.
"""

from __future__ import annotations

import argparse
import base64
import fnmatch
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python < 3.9
    ZoneInfo = None  # type: ignore[assignment]

TRANSIENT = ("502", "503", "504", "timeout", "timed out", "EOF", "unexpected end of JSON", "connection reset")
SECONDARY = ("secondary rate limit", "submitted too quickly")
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
CONVENTIONAL = re.compile(r"^(\w+)(?:\(([^)]*)\))?!?:\s")
COAUTHOR = re.compile(r"^co-authored-by:\s*(.+?)\s*(?:<[^>]*>)?\s*$", re.I | re.M)

_gaps: list[tuple[str, str]] = []  # (what a shared page may say, the detail kept in the full file)
_gap_lock = threading.Lock()
_gap_events = 0  # every shortfall, repeats included; the list above keeps one of each
_requests = 0
_zone_header = "UTC"
_started = time.monotonic()


def gap(message: str, detail: str = "") -> None:
    """Record a shortfall. `message` reaches the shareable file, so it names no repository or person;
    names and raw error text go in `detail`, which stays in the full file."""
    global _gap_events
    with _gap_lock:
        _gap_events += 1
        if (message, detail) not in _gaps:
            _gaps.append((message, detail))
    say(f"  gap: {message}" + (f" ({detail})" if detail else ""))


def say(message: str) -> None:
    print(f"[{int(time.monotonic() - _started):>4}s] {message}", file=sys.stderr, flush=True)


class GhError(RuntimeError):
    pass


def gql(query: str, variables: Optional[dict] = None, attempts: int = 4) -> dict:
    """Run one GraphQL query. Returns `data`; partial data with errors is kept and logged as a gap."""
    global _requests
    body = json.dumps({"query": query, "variables": variables or {}})
    last = ""
    for attempt in range(attempts):
        _requests += 1
        try:
            proc = subprocess.run(
                ["gh", "api", "graphql", "-H", f"Time-Zone: {_zone_header}", "--input", "-"],
                input=body,
                capture_output=True,
                text=True,
                timeout=120,
            )
            out, err = proc.stdout, proc.stderr
        except subprocess.TimeoutExpired:
            out, err = "", "timed out waiting for gh"
        payload: Any = None
        try:
            payload = json.loads(out) if out.strip() else None
        except json.JSONDecodeError:
            payload = None
            err = err or "unexpected end of JSON input"
        errors = (payload or {}).get("errors") if isinstance(payload, dict) else None
        data = (payload or {}).get("data") if isinstance(payload, dict) else None
        last = (err or "").strip() or json.dumps(errors)[:400]
        if errors and any(e.get("type") == "RATE_LIMITED" for e in errors):
            raise GhError("GraphQL rate limit reached; rerun after it resets (gh api rate_limit)")
        if data and any(value is not None for value in data.values()):
            for error in errors or []:
                note = error.get("message", "unknown error")
                if "SAML" in note or "SSO" in note:
                    gap("an organization requires SSO authorization for this token; its work is missing", note[:200])
                else:
                    gap("GitHub returned a partial result", note[:200])
            return data
        if attempt + 1 < attempts:
            if any(marker in last for marker in SECONDARY):
                # The limit is per account; more requests now only extend it.
                say("  secondary rate limit: waiting 60s (other tools on this login share the budget)")
                time.sleep(60)
                continue
            if any(marker in last for marker in TRANSIENT):
                time.sleep(2 * (attempt + 1))
                continue
        break
    raise GhError(last or "gh api graphql failed")


def paged(query: str, variables: dict, pick: Callable[[dict], dict], limit: int = 10_000) -> list[dict]:
    """Follow a connection's cursor. `pick` returns the connection object from `data`."""
    nodes: list[dict] = []
    cursor = None
    while len(nodes) < limit:
        connection = pick(gql(query, {**variables, "after": cursor}))
        if not connection:
            break
        nodes.extend(n for n in connection.get("nodes") or [] if n)
        info = connection.get("pageInfo") or {}
        if not info.get("hasNextPage") or info.get("endCursor") in (None, cursor):
            break
        cursor = info.get("endCursor")
    return nodes[:limit]


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def local_zone_name() -> Optional[str]:
    if os.environ.get("TZ"):
        return os.environ["TZ"].lstrip(":")
    try:
        target = os.path.realpath("/etc/localtime")
    except OSError:
        return None
    marker = "zoneinfo/"
    return target.split(marker, 1)[1] if marker in target else None


# ---- queries ---------------------------------------------------------------

Q_PROFILE = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    id login name bio avatarUrl(size: 460) createdAt url
    followers { totalCount }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions totalPullRequestContributions
      totalPullRequestReviewContributions totalIssueContributions
      totalRepositoryContributions totalRepositoriesWithContributedCommits
      restrictedContributionsCount contributionYears
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      commitContributionsByRepository(maxRepositories: 100) {
        contributions { totalCount }
        repository {
          nameWithOwner isPrivate isFork description stargazerCount
          owner { login } primaryLanguage { name color }
        }
      }
      repositoryContributions(first: 100) {
        totalCount
        nodes {
          occurredAt
          repository {
            nameWithOwner isPrivate isFork description stargazerCount
            owner { login } primaryLanguage { name color }
          }
        }
      }
      pullRequestReviewContributions(first: 100) {
        totalCount
        nodes { occurredAt pullRequest { author { login } repository { nameWithOwner isPrivate owner { login } } } }
      }
    }
  }
}
"""

Q_SEARCH = """
query($q: String!, $after: String, $size: Int!) {
  search(type: ISSUE, query: $q, first: $size, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        __typename number title url createdAt mergedAt additions deletions changedFiles
        repository { nameWithOwner isPrivate owner { login } }
        comments { totalCount } commits { totalCount }
        latestReviews(first: 5) { nodes { author { login } } }
      }
      ... on Issue {
        __typename number title url createdAt
        repository { nameWithOwner isPrivate owner { login } }
        comments { totalCount }
      }
    }
  }
}
"""

Q_COUNT = "query($q: String!) { search(type: ISSUE, query: $q, first: 1) { issueCount } }"

Q_HISTORY = """
query($owner: String!, $name: String!, $id: ID!, $since: GitTimestamp!, $until: GitTimestamp!, $after: String, $size: Int!) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { target { ... on Commit {
      history(first: $size, after: $after, since: $since, until: $until, author: { id: $id }) {
        pageInfo { hasNextPage endCursor }
        nodes { oid authoredDate messageHeadline message parents { totalCount } }
      }
    } } }
  }
}
"""

Q_OWNED = """
query($after: String) {
  viewer {
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: { field: STARGAZERS, direction: DESC }) {
      pageInfo { hasNextPage endCursor }
      nodes { nameWithOwner stargazerCount }
    }
  }
}
"""

Q_STARS = """
query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    stargazers(first: 100, after: $after, orderBy: { field: STARRED_AT, direction: DESC }) {
      pageInfo { hasNextPage endCursor }
      edges { starredAt }
    }
  }
}
"""

RELEASE_FIELDS = """
      pageInfo { hasNextPage endCursor }
      nodes { name tagName createdAt publishedAt isPrerelease isDraft }
"""

REPO_DETAIL = (
    """
  r%d: repository(owner: %s, name: %s) {
    nameWithOwner isPrivate viewerPermission
    releases(first: 100, orderBy: { field: CREATED_AT, direction: DESC }) {"""
    + RELEASE_FIELDS
    + """    }
  }
"""
)

Q_RELEASES = (
    """
query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    releases(first: 100, after: $after, orderBy: { field: CREATED_AT, direction: DESC }) {"""
    + RELEASE_FIELDS
    + """    }
  }
}
"""
)


# ---- collection ------------------------------------------------------------


def paced(query: str, variables: dict) -> dict:
    """Run a CPU-heavy query, then rest for half its duration.

    GitHub allows an account 60 seconds of GraphQL CPU per minute across every
    tool signed in as that user. Search pages with line counts are nearly all
    server CPU, so back-to-back pages would take the whole budget.
    """
    began = time.monotonic()
    data = gql(query, variables)
    time.sleep(min(10.0, (time.monotonic() - began) * 0.5))
    return data


def search_range(base: str, field: str, start: date, end: date, kind: str) -> list[dict]:
    """Collect every search hit in [start, end], splitting ranges that exceed the 1,000-result cap.

    GraphQL search stops at 1,000 nodes without an error, so the split relies on issueCount.
    """
    query = f"{base} {field}:{start.isoformat()}..{end.isoformat()}"

    def page(after: Optional[str]) -> dict:
        try:
            return paced(Q_SEARCH, {"q": query, "after": after, "size": 50})["search"]
        except GhError:
            # A page that times out at 50 finishes at 20; cursors are valid at any size.
            return paced(Q_SEARCH, {"q": query, "after": after, "size": 20})["search"]

    first = page(None)
    if first["issueCount"] > 1000:
        if start < end:
            middle = start + (end - start) // 2
            return search_range(base, field, start, middle, kind) + search_range(
                base, field, middle + timedelta(days=1), end, kind
            )
        gap(f"{first['issueCount']} {kind} on {start}; search returns only the first 1,000")
    nodes = [n for n in first["nodes"] if n]
    info = first["pageInfo"]
    while info.get("hasNextPage"):
        following = page(info["endCursor"])
        nodes.extend(n for n in following["nodes"] if n)
        info = following["pageInfo"]
    return nodes


def by_month(start: date, end: date) -> list[tuple[date, date]]:
    spans = []
    cursor = start
    while cursor <= end:
        nxt = (cursor.replace(day=1) + timedelta(days=32)).replace(day=1)
        spans.append((cursor, min(end, nxt - timedelta(days=1))))
        cursor = nxt
    return spans


CACHE_DIR = ".wrapped-cache"


def collect_search(login: str, kind: str, start: datetime, end: datetime, cache: Path) -> list[dict]:
    """Search month by month. Complete months are kept in `cache`, so an interrupted run resumes."""
    base, field = {
        "pull requests": (f"author:{login} is:pr is:merged", "merged"),
        "issues": (f"author:{login} is:issue", "created"),
    }[kind]
    seen: dict[str, dict] = {}
    stamp = "mergedAt" if field == "merged" else "createdAt"
    today = datetime.now(timezone.utc).date()
    # Search reads a bare date in the request's time zone, so the range is a day wide of the
    # window at both ends and the exact timestamps decide what is kept.
    for span_start, span_end in by_month(start.date() - timedelta(days=1), end.date() + timedelta(days=1)):
        saved = cache / f"{login}-{kind.replace(' ', '-')}-{span_start}-{span_end}.json"
        gaps_before = _gap_events
        try:
            if saved.exists():
                nodes = json.loads(saved.read_text(encoding="utf-8"))
            else:
                nodes = search_range(base, field, span_start, span_end, kind)
                # Only a finished, complete span is cached: not one still filling up, and not one
                # that recorded a gap, or a rerun would load the short result as if it were whole.
                if span_end < today - timedelta(days=1) and _gap_events == gaps_before:
                    saved.write_text(json.dumps(nodes), encoding="utf-8")
            for node in nodes:
                moment = parse_time(node[stamp])
                if start <= moment <= end:
                    seen[node["url"]] = node
        except GhError as error:
            gap(f"{kind} for {span_start}..{span_end} not collected; rerun to retry", str(error)[:160])
        say(f"  {kind}: {len(seen)}")
    return list(seen.values())


def collect_history(
    repo: str, private: bool, viewer_id: str, start: datetime, end: datetime, budget: int
) -> list[dict]:
    owner, name = repo.split("/", 1)
    variables = {"owner": owner, "name": name, "id": viewer_id, "since": iso(start), "until": iso(end)}

    def pick(data: dict) -> dict:
        ref = (data.get("repository") or {}).get("defaultBranchRef") or {}
        return (ref.get("target") or {}).get("history") or {}

    try:
        try:
            nodes = paged(Q_HISTORY, {**variables, "size": 100}, pick, budget)
        except GhError:
            nodes = paged(Q_HISTORY, {**variables, "size": 25}, pick, budget)
    except GhError as error:
        gap("commit history for one repository not collected; rerun to retry", f"{repo}: {str(error)[:160]}")
        return []
    commits = []
    for node in nodes:
        commits.append(
            {
                "repo": repo,
                "private": private,
                "oid": node["oid"][:10],
                "at": node["authoredDate"],
                "headline": node["messageHeadline"],
                "merge": node["parents"]["totalCount"] > 1,
                "coauthors": sorted({m.strip() for m in COAUTHOR.findall(node.get("message") or "")}),
            }
        )
    return commits


def collect_releases(repos: list[str], start: datetime, end: datetime, max_pages: int = 20) -> list[dict]:
    releases = []

    def more(connection: dict) -> bool:
        """Newest first: another page matters only while this one has not reached the window start."""
        created = [parse_time(n["createdAt"]) for n in connection.get("nodes") or [] if n]
        return bool((connection.get("pageInfo") or {}).get("hasNextPage")) and bool(created) and min(created) >= start

    for offset in range(0, len(repos), 10):
        chunk = repos[offset : offset + 10]
        fields = "".join(
            REPO_DETAIL % (i, json.dumps(r.split("/", 1)[0]), json.dumps(r.split("/", 1)[1]))
            for i, r in enumerate(chunk)
        )
        try:
            data = gql("query {" + fields + "}")
        except GhError as error:
            gap(f"releases not collected for {len(chunk)} repositories", str(error)[:160])
            continue
        for entry in data.values():
            # A release belongs to the year only where the person can push; a project that took
            # one patch from them published its releases without them.
            if not entry or entry.get("viewerPermission") not in ("ADMIN", "MAINTAIN", "WRITE"):
                continue
            connection = entry.get("releases") or {}
            nodes = [n for n in connection.get("nodes") or [] if n]
            owner, name = entry["nameWithOwner"].split("/", 1)
            pages = 1
            while more(connection):
                if pages >= max_pages:
                    gap(f"releases on one repository are counted for its newest {pages * 100} only", entry["nameWithOwner"])
                    break
                try:
                    cursor = connection["pageInfo"]["endCursor"]
                    connection = gql(Q_RELEASES, {"owner": owner, "name": name, "after": cursor})["repository"]["releases"]
                except (GhError, KeyError, TypeError) as error:
                    gap("older releases for one repository not collected", f"{entry['nameWithOwner']}: {str(error)[:120]}")
                    break
                nodes.extend(n for n in connection.get("nodes") or [] if n)
                pages += 1
            for release in nodes:
                published = release.get("publishedAt")
                if not published or release.get("isDraft"):
                    continue
                if start <= parse_time(published) <= end:
                    releases.append(
                        {
                            "repo": entry["nameWithOwner"],
                            # Visibility as of this query, not as of when the repository was listed.
                            "private": entry.get("isPrivate") is not False,
                            "tag": release["tagName"],
                            "name": release.get("name") or release["tagName"],
                            "at": published,
                            "prerelease": release["isPrerelease"],
                        }
                    )
    return releases


def collect_stars(start: datetime, end: datetime, max_pages: int = 40) -> tuple[list[dict], bool]:
    """Stars gained in the window on public repositories the viewer owns."""
    try:
        owned = paged(Q_OWNED, {}, lambda d: d["viewer"]["repositories"], 300)
    except GhError as error:
        gap("stars not collected", str(error)[:160])
        return [], False
    if len(owned) == 300:
        gap("stars are counted for the 300 most-starred owned repositories only")
    truncated = False
    results = []

    def one(repo: dict) -> Optional[dict]:
        nonlocal truncated
        owner, name = repo["nameWithOwner"].split("/", 1)
        cursor, stamps, pages = None, [], 0
        while True:
            try:
                page = gql(Q_STARS, {"owner": owner, "name": name, "after": cursor})["repository"]["stargazers"]
            except GhError as error:
                gap("stars for one repository not collected", f"{repo['nameWithOwner']}: {str(error)[:120]}")
                return None
            pages += 1
            times = [parse_time(edge["starredAt"]) for edge in page["edges"]]
            stamps.extend(t for t in times if start <= t <= end)
            reached_window_start = bool(times) and min(times) < start
            if reached_window_start or not page["pageInfo"]["hasNextPage"]:
                break
            if pages >= max_pages:
                truncated = True
                gap(f"stars on one repository are counted for its newest {pages * 100} only", repo["nameWithOwner"])
                break
            cursor = page["pageInfo"]["endCursor"]
        if not stamps:
            return None
        return {
            "repo": repo["nameWithOwner"],
            "private": False,
            "total": repo["stargazerCount"],
            "at": [iso(t) for t in stamps],
        }

    starred = [repo for repo in owned if repo["stargazerCount"] > 0]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(one, starred):
            if result:
                results.append(result)
    return results, truncated


# ---- privacy ---------------------------------------------------------------

RECORD_KINDS = ("repos", "commits", "prs", "issues", "reviews", "created", "releases", "stars")
# All a hidden record keeps: flags, dates, sizes, and the language. redact() empties every other
# field, including ones this script does not know about, before any statistic is computed.
KEPT_WHEN_HIDDEN = {
    "private", "fork", "merge", "prerelease", "at", "createdAt", "mergedAt",
    "commits", "additions", "deletions", "files", "comments", "language", "color",
}  # fmt: skip
KNOWN_TYPES = {"feat", "fix", "docs", "chore", "refactor", "test", "perf", "build", "ci", "style", "revert"}


class Privacy:
    """Decides which repositories may be named and gives the rest stable aliases."""

    def __init__(self, patterns: list[str]):
        self.patterns = patterns
        # Keyed by lowercased owner/name: GitHub names are case-insensitive, so two spellings
        # are one repository and share one decision.
        self.private: dict[str, bool] = {}
        self.weight: Counter = Counter()
        self.aliases: dict[str, str] = {}
        self.spelling: dict[str, str] = {}

    @classmethod
    def of(cls, raw: dict, patterns: list[str]) -> "Privacy":
        privacy = cls(patterns)
        for kind in RECORD_KINDS:
            for record in raw[kind]:
                repo = record["repo"].lower()
                privacy.spelling.setdefault(repo, record["repo"])
                # Private wins: a repository is public only when every record of it says so.
                # A stale record or a missing flag must not unhide the rest.
                privacy.private[repo] = privacy.private.get(repo, False) or record.get("private") is not False
                privacy.weight[repo] += record.get("commits", 0) if kind == "repos" else int(kind != "commits")
        ranked = sorted((r for r in privacy.private if privacy.hidden(r)), key=lambda r: (-privacy.weight[r], r))
        privacy.aliases = {repo: f"private repo {index + 1}" for index, repo in enumerate(ranked)}
        return privacy

    def hidden(self, repo: str) -> bool:
        """True unless the repository is known to be public or the person named it."""
        repo = repo.lower()
        if self.private.get(repo, True) is False:
            return False
        return not any(fnmatch.fnmatchcase(repo, p.lower()) for p in self.patterns)

    def alias(self, repo: str) -> str:
        return self.aliases[repo.lower()]

    def named_aliases(self) -> dict[str, str]:
        """Aliases under the names GitHub spells, for the agent-only file."""
        return {self.spelling[repo]: alias for repo, alias in self.aliases.items()}

    def terms(self, raw: dict, viewer: dict) -> list[str]:
        """Strings from hidden work that must not appear in a shared page.

        The shareable data cannot contain them; this list is for copy an author types.
        """
        own = {str(viewer.get(key) or "").lower() for key in ("login", "name")}
        shown: set[str] = set()
        concealed: set[str] = set()
        public: list[str] = []
        for kind in RECORD_KINDS:
            for record in raw[kind]:
                hidden = self.hidden(record["repo"])
                bucket = concealed if hidden else shown
                for key in ("title", "headline", "description"):
                    text = record.get(key)
                    if text and not hidden:
                        public.append(text.lower())
                    if text and len(text) >= 12:  # shorter lines ("Fix tests") match ordinary copy
                        bucket.add(text)
                people = list(record.get("reviewers") or []) + list(record.get("coauthors") or [])
                bucket.update("@" + person for person in people + [record.get("author")] if person)
        owners_shown = {r.split("/")[0].lower() for r in self.private if not self.hidden(r)} | own
        names_shown = {r.split("/")[1].lower() for r in self.private if not self.hidden(r)}
        terms = set()
        for key in self.aliases:
            repo = self.spelling[key]
            owner, name = repo.split("/", 1)
            terms.add(repo)
            # A very short name ("v2", "api") matches ordinary text; it is checked as owner/name only.
            if name.lower() not in names_shown and len(name) >= 4:
                terms.add(name)
            if owner.lower() not in owners_shown:
                terms.add(owner)
        said = "\n".join(public)
        for text in concealed - shown:
            if not text.startswith("@"):
                terms.add(text)
                continue
            person = text[1:]
            # A name the public records already print as a word (an agent or a product, usually)
            # identifies nobody, and the shareable data would trip its own check on it.
            in_public = re.search(r"(?<![a-z0-9_])" + re.escape(person.lower()) + r"(?![a-z0-9_])", said)
            if person.lower() not in own and not in_public:
                terms.add(person)
        return sorted(terms, key=str.lower)


def redact(raw: dict, privacy: Optional[Privacy]) -> dict:
    """Copy the records, marking each `hidden` or not and emptying the hidden ones.

    This is the privacy boundary: derive() only ever sees the result, so a statistic cannot
    quote a private repository however it is computed. A hidden record keeps the fields in
    KEPT_WHEN_HIDDEN and nothing else. With no `privacy`, nothing is hidden.
    """
    view = {"totals": raw["totals"], "calendar": raw["calendar"]}
    for kind in RECORD_KINDS:
        rows = []
        for record in raw[kind]:
            row = dict(record)
            row["hidden"] = privacy is not None and privacy.hidden(record["repo"])
            if kind == "commits":
                match = CONVENTIONAL.match(record.get("headline") or "")
                row["type"] = match.group(1).lower() if match else None
                row["scope"] = match.group(2) if match else None
                row["conventional"] = bool(match)
                row["coauthored"] = bool(record.get("coauthors"))
            if row["hidden"]:
                for field, value in record.items():
                    if field not in KEPT_WHEN_HIDDEN:
                        row[field] = [] if isinstance(value, list) else None
                row["repo"] = privacy.alias(record["repo"])
                if kind == "commits":
                    # The type survives only as one of the standard words; an odd prefix is text.
                    row["type"] = row["type"] if row["type"] in KNOWN_TYPES else None
                    row["scope"] = None
            rows.append(row)
        view[kind] = rows
    return view


# ---- derivation ------------------------------------------------------------


def top(counter: Counter, count: int = 10, key: str = "name") -> list[dict]:
    return [{key: name, "count": value} for name, value in counter.most_common(count)]


def streaks(days: list[tuple[str, int]], today: str) -> dict:
    best = {"days": 0, "start": None, "end": None}
    quiet = {"days": 0, "start": None, "end": None}
    run_start, run, idle_start, idle = None, 0, None, 0
    for day, count in days:
        if count:
            run_start, run = (run_start or day), run + 1
            if run > best["days"]:
                best = {"days": run, "start": run_start, "end": day}
            idle_start, idle = None, 0
        else:
            idle_start, idle = (idle_start or day), idle + 1
            if idle > quiet["days"]:
                quiet = {"days": idle, "start": idle_start, "end": day}
            run_start, run = None, 0
    # A day with nothing yet does not end a streak while that day is still today.
    tail = days[:-1] if days and days[-1] == (today, 0) else days
    current = 0
    for _, count in reversed(tail):
        if not count:
            break
        current += 1
    return {"longest_streak": best, "longest_break": quiet, "current_streak": current}


def derive(view: dict, zone, today: str) -> dict:
    """Turn redacted records into the facts a story is built from. No privacy decisions happen here."""
    totals = view["totals"]
    days = [tuple(day) for day in view["calendar"]]

    def local(stamp: str) -> datetime:
        return parse_time(stamp).astimezone(zone)

    def label(record: dict, *keys: str) -> dict:
        return {"repo": record["repo"], "private": record["hidden"], **{key: record.get(key) for key in keys}}

    month_totals: Counter = Counter()
    month_days: Counter = Counter()
    weekday_totals = [0] * 7
    for day, count in days:
        month_totals[day[:7]] += count
        month_days[day[:7]] += 1
        weekday_totals[date.fromisoformat(day).weekday()] += count
    peak = max(days, key=lambda d: d[1]) if days else ("", 0)
    months = [{"month": m, "count": c, "days": month_days[m]} for m, c in sorted(month_totals.items())]
    calendar = {
        "days": [list(day) for day in days],
        "active_days": sum(1 for _, count in days if count),
        "total_days": len(days),
        "max_day": {"date": peak[0], "count": peak[1]},
        "by_month": months,
        "busiest_month": max(months, key=lambda m: m["count"]) if months else None,
        "quietest_month": min(months, key=lambda m: m["count"]) if months else None,
        "by_weekday": [{"day": WEEKDAYS[i], "count": c} for i, c in enumerate(weekday_totals)],
        "weekend_share": round(sum(weekday_totals[5:]) / max(1, sum(weekday_totals)), 4),
        **streaks(days, today),
    }

    # commits: counts come from the contribution graph, texture from sampled history
    repo_rows = [
        label(repo, "commits", "language", "color", "stars", "description", "fork")
        for repo in sorted(view["repos"], key=lambda r: -r["commits"])
    ]
    language_commits: Counter = Counter()
    language_color: dict[str, Optional[str]] = {}
    for repo in view["repos"]:
        if repo["language"]:
            language_commits[repo["language"]] += repo["commits"]
            language_color[repo["language"]] = repo["color"]
    counted = max(1, sum(language_commits.values()))
    history = [c for c in view["commits"] if not c["merge"]]
    hours = [0] * 24
    grid = [[0] * 24 for _ in range(7)]
    types: Counter = Counter()
    scopes: Counter = Counter()
    coauthors: Counter = Counter()
    coauthored = conventional = 0
    for commit in history:
        moment = local(commit["at"])
        hours[moment.hour] += 1
        grid[moment.weekday()][moment.hour] += 1
        if commit["type"]:
            types[commit["type"]] += 1
        if commit["scope"]:
            scopes[commit["scope"]] += 1
        conventional += commit["conventional"]
        coauthored += commit["coauthored"]
        coauthors.update(commit["coauthors"])
    night = [c for c in history if local(c["at"]).hour < 5]
    latest = max(night, key=lambda c: (local(c["at"]).hour, local(c["at"]).minute), default=None)
    ordered = sorted(history, key=lambda c: c["at"])

    def commit_card(commit: Optional[dict]) -> Optional[dict]:
        if not commit:
            return None
        return {**label(commit, "headline"), "at": local(commit["at"]).isoformat(timespec="minutes")}

    commits = {
        "total": totals["commits"],
        "sampled": len(history),
        "repos": len(repo_rows),
        "private_repos": sum(1 for repo in view["repos"] if repo.get("private") is not False),
        "by_repo": repo_rows,
        "by_language": [
            {"language": name, "color": language_color[name], "commits": value, "share": round(value / counted, 4)}
            for name, value in language_commits.most_common(12)
        ],
        "by_hour": hours,
        "by_weekday_hour": grid,
        "peak_hour": hours.index(max(hours)) if history else None,
        "night_share": round(len(night) / max(1, len(history)), 4),
        "latest_night": commit_card(latest),
        "first": commit_card(ordered[0] if ordered else None),
        "last": commit_card(ordered[-1] if ordered else None),
        "types": top(types, 10, "type"),
        "scopes": top(scopes, 10, "scope"),
        "conventional_share": round(conventional / max(1, len(history)), 4),
        "coauthors": top(coauthors, 10),
        "coauthored_share": round(coauthored / max(1, len(history)), 4),
    }

    # pull requests
    prs = [dict(pr) for pr in view["prs"]]
    pr_repo: Counter = Counter()
    pr_month: Counter = Counter()
    pr_day: Counter = Counter()
    pr_hours = [0] * 24
    reviewers: Counter = Counter()
    for pr in prs:
        pr_repo[(pr["repo"], pr["hidden"])] += 1
        merged = local(pr["mergedAt"])
        pr_month[merged.strftime("%Y-%m")] += 1
        pr_day[merged.date().isoformat()] += 1
        pr_hours[local(pr["createdAt"]).hour] += 1
        pr["seconds"] = (parse_time(pr["mergedAt"]) - parse_time(pr["createdAt"])).total_seconds()
        pr["hours"] = round(pr["seconds"] / 3600, 2)
        pr["merged"] = merged.date().isoformat()
        reviewers.update(pr["reviewers"])

    def pr_cards(ordered_prs: list[dict], count: int) -> list[dict]:
        keys = ("title", "url", "number", "additions", "deletions", "files", "hours", "comments", "merged")
        return [label(pr, *keys) for pr in ordered_prs[:count]]

    busiest = pr_day.most_common(1)
    private_prs = sum(1 for pr in prs if pr.get("private") is not False)
    pulls = {
        "merged": len(prs),
        "merged_public": len(prs) - private_prs,
        "merged_private": private_prs,
        "opened": totals["prs_opened"],
        "closed_unmerged": totals["prs_closed_unmerged"],
        "additions": sum(pr["additions"] for pr in prs),
        "deletions": sum(pr["deletions"] for pr in prs),
        "net": sum(pr["additions"] - pr["deletions"] for pr in prs),
        "files": sum(pr["files"] for pr in prs),
        "median_hours_to_merge": round(statistics.median(pr["seconds"] for pr in prs) / 3600, 2) if prs else None,
        "under_an_hour_share": round(sum(1 for pr in prs if pr["seconds"] < 3600) / max(1, len(prs)), 4),
        "biggest": pr_cards(sorted(prs, key=lambda p: -(p["additions"] + p["deletions"])), 5),
        "biggest_deletions": pr_cards(sorted(prs, key=lambda p: p["additions"] - p["deletions"]), 3),
        "slowest": pr_cards(sorted(prs, key=lambda p: -p["seconds"]), 3),
        "fastest": pr_cards(sorted(prs, key=lambda p: p["seconds"]), 3),
        "most_discussed": pr_cards(sorted(prs, key=lambda p: -p["comments"]), 3),
        "by_repo": [
            {"repo": repo, "private": hidden, "count": count} for (repo, hidden), count in pr_repo.most_common(15)
        ],
        "repos": len(pr_repo),
        "by_month": [{"month": m, "count": c} for m, c in sorted(pr_month.items())],
        "by_hour_opened": pr_hours,
        "busiest_day": {"date": busiest[0][0], "count": busiest[0][1]} if busiest else None,
        "reviewers": top(reviewers, 10, "login"),
    }

    reviewed = Counter(review["author"] for review in view["reviews"] if review.get("author"))
    star_days: Counter = Counter()
    for entry in view["stars"]:
        star_days.update(local(stamp).date().isoformat() for stamp in entry["at"])
    best_star_day = star_days.most_common(1)
    releases = sorted(view["releases"], key=lambda r: r["at"])
    return {
        "totals": {
            "contributions": totals["contributions"],
            "commits": totals["commits"],
            "prs_opened": totals["prs_opened"],
            "prs_merged": len(prs),
            "reviews": totals["reviews"],
            "issues": totals["issues"],
            "repos_created": totals["repos_created"],
            "repos_committed_to": totals["repos_committed_to"],
            "private_contributions": totals["private_contributions"],
            "private_share": round(totals["private_contributions"] / max(1, totals["contributions"]), 4),
        },
        "calendar": calendar,
        "commits": commits,
        "prs": pulls,
        "reviews": {"given": totals["reviews"], "authors": top(reviewed, 10, "login")},
        "issues": {
            "opened": totals["issues"],
            "most_discussed": [
                label(i, "title", "url", "comments") for i in sorted(view["issues"], key=lambda i: -i["comments"])[:3]
            ],
        },
        "repos": {
            "created": [
                {**label(r, "language", "description", "stars", "fork"), "at": local(r["at"]).date().isoformat()}
                for r in sorted(view["created"], key=lambda r: r["at"])
            ],
            "created_count": totals["repos_created"],
            # Forks are made to send a patch somewhere else; "started" is what the person began.
            "started": sum(1 for r in view["created"] if not r.get("fork")),
        },
        "releases": {
            "count": len(releases),
            "repos": len({r["repo"] for r in releases}),
            "items": [
                {**label(r, "tag", "name", "prerelease"), "at": local(r["at"]).date().isoformat()} for r in releases
            ],
        },
        "stars": {
            "gained": sum(len(s["at"]) for s in view["stars"]),
            "by_repo": [
                {**label(s, "total"), "gained": len(s["at"])}
                for s in sorted(view["stars"], key=lambda s: -len(s["at"]))[:10]
            ],
            "best_day": {"date": best_star_day[0][0], "count": best_star_day[0][1]} if best_star_day else None,
        },
    }


# ---- main ------------------------------------------------------------------


def repo_record(node: dict, commits: int = 0) -> dict:
    language = node.get("primaryLanguage") or {}
    return {
        "repo": node["nameWithOwner"],
        "private": node["isPrivate"],
        "fork": node.get("isFork", False),
        "commits": commits,
        "language": language.get("name"),
        "color": language.get("color"),
        "stars": node.get("stargazerCount"),
        "description": node.get("description"),
    }


def collect(args: argparse.Namespace, start: datetime, end: datetime) -> tuple[dict, dict]:
    """Query GitHub and return (raw records, profile)."""
    viewer = gql(Q_PROFILE, {"from": iso(start), "to": iso(end)})["viewer"]
    login = viewer["login"]
    collection = viewer["contributionsCollection"]
    say(f"@{login}: {collection['contributionCalendar']['totalContributions']} contributions")

    repos = [
        repo_record(entry["repository"], entry["contributions"]["totalCount"])
        for entry in collection["commitContributionsByRepository"]
    ]
    if len(repos) == 100:
        gap("commits are itemized for the 100 most active repositories only")
    restricted = collection["restrictedContributionsCount"]
    if restricted and not any(repo["private"] for repo in repos):
        gap(
            f"{restricted} private contributions are counted but not itemized, so every commit fact "
            "describes public work only; `gh auth refresh -s read:user` lets the token itemize them"
        )

    cache = args.out / CACHE_DIR
    cache.mkdir(parents=True, exist_ok=True)
    if args.refresh:
        for pattern in ("*-pull-requests-*.json", "*-issues-*.json"):
            for stale in cache.glob(pattern):
                stale.unlink()
    prs = []
    for node in collect_search(login, "pull requests", start, end, cache):
        reviewers = {r["author"]["login"] for r in node["latestReviews"]["nodes"] if r.get("author")}
        prs.append(
            {
                "repo": node["repository"]["nameWithOwner"],
                "private": node["repository"]["isPrivate"],
                "number": node["number"],
                "title": node["title"],
                "url": node["url"],
                "createdAt": node["createdAt"],
                "mergedAt": node["mergedAt"],
                "additions": node["additions"],
                "deletions": node["deletions"],
                "files": node["changedFiles"],
                "comments": node["comments"]["totalCount"],
                "commits": node["commits"]["totalCount"],
                "reviewers": sorted(reviewers - {login}),
            }
        )
    issues = [
        {
            "repo": node["repository"]["nameWithOwner"],
            "private": node["repository"]["isPrivate"],
            "title": node["title"],
            "url": node["url"],
            "createdAt": node["createdAt"],
            "comments": node["comments"]["totalCount"],
        }
        for node in collect_search(login, "issues", start, end, cache)
    ]

    span = f"{iso(start)}..{iso(end)}"
    counts = {}
    for key, query in {
        "opened": f"author:{login} is:pr created:{span}",
        "closed_unmerged": f"author:{login} is:pr is:unmerged is:closed closed:{span}",
    }.items():
        try:
            counts[key] = gql(Q_COUNT, {"q": query})["search"]["issueCount"]
        except GhError as error:
            counts[key] = None
            gap(f"the count of pull requests {key.replace('_', ' and ')} was not collected", str(error)[:120])

    reviews = []
    for node in collection["pullRequestReviewContributions"]["nodes"]:
        pull = node.get("pullRequest") or {}
        repository = pull.get("repository")
        if repository:
            reviews.append(
                {
                    "repo": repository["nameWithOwner"],
                    "private": repository["isPrivate"],
                    "at": node["occurredAt"],
                    "author": (pull.get("author") or {}).get("login"),
                }
            )
    if collection["pullRequestReviewContributions"]["totalCount"] > len(reviews):
        gap("review authors are sampled from the 100 most recent reviews")

    created = []
    for node in collection["repositoryContributions"]["nodes"]:
        record = repo_record(node["repository"])
        record["at"] = node["occurredAt"]
        created.append(record)
    if collection["repositoryContributions"]["totalCount"] > len(created):
        gap("repositories created are itemized for the 100 most recent only")

    commits: list[dict] = []
    if args.skip_history:
        gap("commit history was skipped: hours, commit types, and co-authors are empty, not zero")
    else:
        say(f"commit history across {len(repos)} repositories")
        remaining = args.max_commits
        short = False
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = []
            for repo in sorted(repos, key=lambda r: -r["commits"]):
                if remaining <= 0:
                    short = True
                    break
                budget = min(remaining, repo["commits"] + 100)
                short = short or budget < repo["commits"]
                remaining -= repo["commits"]
                jobs.append(
                    pool.submit(collect_history, repo["repo"], repo["private"], viewer["id"], start, end, budget)
                )
            for job in jobs:
                commits.extend(job.result())
        if short:
            gap(
                f"commit history stopped at the --max-commits budget of {args.max_commits}: "
                "hours, commit types, and co-authors describe a sample"
            )
        say(f"  commits read: {len(commits)}")

    say("releases")
    releases = collect_releases([r["repo"] for r in repos if not r["private"]], start, end)
    stars: list[dict] = []
    if args.skip_stars:
        gap("stars were skipped: stars.gained is not a count")
    else:
        say("stars")
        stars, _ = collect_stars(start, end)

    raw = {
        "totals": {
            "contributions": collection["contributionCalendar"]["totalContributions"],
            "commits": collection["totalCommitContributions"],
            "prs_opened": counts.get("opened") or collection["totalPullRequestContributions"],
            "prs_closed_unmerged": counts.get("closed_unmerged"),
            "reviews": collection["totalPullRequestReviewContributions"],
            "issues": collection["totalIssueContributions"],
            "repos_created": collection["totalRepositoryContributions"],
            "repos_committed_to": collection["totalRepositoriesWithContributedCommits"],
            "private_contributions": restricted,
        },
        "calendar": [
            (day["date"], day["contributionCount"])
            for week in collection["contributionCalendar"]["weeks"]
            for day in week["contributionDays"]
        ],
        "repos": repos,
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "reviews": reviews,
        "created": created,
        "releases": releases,
        "stars": stars,
    }
    profile = {
        "login": login,
        "name": viewer.get("name") or login,
        "bio": viewer.get("bio"),
        "avatar_url": viewer["avatarUrl"],
        "url": viewer["url"],
        "joined": viewer["createdAt"][:10],
        "followers": viewer["followers"]["totalCount"],
        "years_active": sorted(collection["contributionYears"]),
    }
    try:
        with urllib.request.urlopen(viewer["avatarUrl"], timeout=20) as response:
            kind = response.headers.get_content_type()
            profile["avatar"] = f"data:{kind};base64,{base64.b64encode(response.read()).decode('ascii')}"
    except OSError as error:
        gap("avatar not downloaded; profile.avatar is missing", str(error)[:120])
    return raw, profile


def main() -> int:
    global _zone_header
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="directory for year.full.json and year.share.json")
    parser.add_argument("--year", type=int, help="a calendar year; the default is the 365 days ending now")
    parser.add_argument("--from", dest="start", help="window start, YYYY-MM-DD (with --to; at most one year)")
    parser.add_argument("--to", dest="end", help="window end, YYYY-MM-DD")
    parser.add_argument("--tz", help="IANA zone for hours and days, such as Europe/Berlin (default: this machine's)")
    parser.add_argument(
        "--name-private",
        action="append",
        default=[],
        metavar="PATTERN",
        help="a private repository that may be named, as owner/name or a glob such as 'me/*'; repeatable",
    )
    parser.add_argument(
        "--rederive",
        action="store_true",
        help="rebuild both files from the records already in --out without calling GitHub "
        "(after changing --name-private or --tz)",
    )
    parser.add_argument("--refresh", action="store_true", help="discard cached search months and collect again")
    parser.add_argument("--max-commits", type=int, default=20_000, help="commit history budget (default 20000)")
    parser.add_argument("--skip-history", action="store_true", help="skip per-commit history (hours, messages)")
    parser.add_argument("--skip-stars", action="store_true", help="skip stars gained")
    args = parser.parse_args()
    if ZoneInfo is None:
        say("Python 3.9 or newer is required")
        return 3
    full_path, share_path = args.out / "year.full.json", args.out / "year.share.json"

    previous = None
    if args.rederive:
        if not full_path.exists():
            parser.error(f"--rederive needs {full_path}; run without it first")
        previous = json.loads(full_path.read_text(encoding="utf-8"))
    # A rederive keeps the zone the data was collected in unless a new one is asked for.
    zone_name = args.tz or (previous["meta"]["time_zone"] if previous else local_zone_name())
    try:
        zone = ZoneInfo(zone_name) if zone_name else None
    except Exception:
        parser.error(f"unknown time zone: {zone_name}")
    if zone is None:
        zone, zone_name = timezone.utc, "UTC"
        gap("no local time zone found; hours and days are in UTC, pass --tz to fix")
    _zone_header = zone_name

    if previous:
        raw, profile, meta = previous["raw"], previous["profile"], previous["meta"]
        if zone_name != meta["time_zone"]:
            gap(f"day counts were collected in {meta['time_zone']}; only hours moved to {zone_name}")
        details = meta.get("gap_details") or []
        for index, message in enumerate(meta.get("gaps") or []):
            gap(message, details[index] if index < len(details) else "")
        meta = {**meta, "time_zone": zone_name}
    else:
        if not shutil.which("gh"):
            say("gh is not installed: https://cli.github.com")
            return 3
        if subprocess.run(["gh", "auth", "status"], capture_output=True).returncode != 0:
            say("gh is not signed in: run `gh auth login`")
            return 3
        now = datetime.now(timezone.utc).replace(microsecond=0)
        # Calendar bounds are midnights in the chosen zone, so a year means that person's year.
        if args.year:
            start = datetime(args.year, 1, 1, tzinfo=zone)
            end = min(now, datetime(args.year, 12, 31, 23, 59, 59, tzinfo=zone))
            label = str(args.year)
        elif args.start or args.end:
            if not (args.start and args.end):
                parser.error("--from and --to go together")
            try:
                first, last = date.fromisoformat(args.start), date.fromisoformat(args.end)
            except ValueError:
                parser.error("--from and --to take YYYY-MM-DD")
            start = datetime(first.year, first.month, first.day, tzinfo=zone)
            end = min(now, datetime(last.year, last.month, last.day, 23, 59, 59, tzinfo=zone))
            label = f"{first.isoformat()} to {last.isoformat()}"
        else:
            start, end = now - timedelta(days=365), now
            label = f"{start.astimezone(zone).date().isoformat()} to {end.astimezone(zone).date().isoformat()}"
        if end <= start or end - start > timedelta(days=366):
            parser.error("the window must be positive and at most one year")
        say(f"window {iso(start)} .. {iso(end)}  zone {zone_name}")
        args.out.mkdir(parents=True, exist_ok=True)
        try:
            raw, profile = collect(args, start, end)
        except GhError as error:
            say(f"could not read contributions: {error}")
            return 4
        meta = {
            "generated_at": iso(now),
            "from": iso(start),
            "to": iso(end),
            "label": label,
            "time_zone": zone_name,
            "requests": _requests,
        }

    privacy = Privacy.of(raw, args.name_private)
    today = parse_time(meta["generated_at"]).astimezone(zone).date().isoformat()
    public_gaps = list(dict.fromkeys(message for message, _ in _gaps))
    meta = {
        **meta,
        "named_private": args.name_private,
        "private_repositories_hidden": len(privacy.aliases),
        "gaps": public_gaps,
    }
    meta.pop("gap_details", None)
    full = {
        "meta": {
            **meta,
            "gaps": [message for message, _ in _gaps],
            "gap_details": [detail for _, detail in _gaps],
            "audience": "agent only; never embed or publish",
        },
        "profile": profile,
        "facts": derive(redact(raw, None), zone, today),
        "aliases": privacy.named_aliases(),
        "private_terms": privacy.terms(raw, profile),
        "raw": raw,
    }
    share = {
        "meta": {**meta, "audience": "safe to embed"},
        "profile": profile,
        "facts": derive(redact(raw, privacy), zone, today),
    }
    full_path.write_text(json.dumps(full, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    share_path.write_text(json.dumps(share, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    facts = share["facts"]
    print(f"wrote {full_path} (agent only) and {share_path} (safe to embed)")
    print(
        f"@{profile['login']} {meta['label']}: {facts['totals']['contributions']} contributions, "
        f"{facts['prs']['merged']} merged pull requests, {facts['commits']['sampled']} commits read, "
        f"{facts['stars']['gained']} stars gained, {meta['requests']} requests"
    )
    print(
        f"private: {facts['totals']['private_contributions']} contributions counted without names, "
        f"{len(privacy.aliases)} private repositories aliased, {len(full['private_terms'])} terms on the leak list"
    )
    for message, detail in _gaps:
        print(f"gap: {message}" + (f" ({detail})" if detail else ""))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except GhError as error:
        say(f"stopped: {error}")
        raise SystemExit(4)
