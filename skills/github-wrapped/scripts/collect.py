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

_gaps: list[str] = []
_gap_lock = threading.Lock()
_requests = 0
_zone_header = "UTC"
_started = time.monotonic()


def gap(message: str) -> None:
    with _gap_lock:
        if message not in _gaps:
            _gaps.append(message)
    say(f"  gap: {message}")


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
        proc = subprocess.run(
            ["gh", "api", "graphql", "-H", f"Time-Zone: {_zone_header}", "--input", "-"],
            input=body,
            capture_output=True,
            text=True,
        )
        payload: Any = None
        try:
            payload = json.loads(proc.stdout) if proc.stdout.strip() else None
        except json.JSONDecodeError:
            payload = None
        errors = (payload or {}).get("errors") if isinstance(payload, dict) else None
        data = (payload or {}).get("data") if isinstance(payload, dict) else None
        last = (proc.stderr or "").strip() or json.dumps(errors)[:400]
        if errors and any(e.get("type") == "RATE_LIMITED" for e in errors):
            raise GhError("GraphQL rate limit reached; rerun after it resets (gh api rate_limit)")
        if data and any(value is not None for value in data.values()):
            for error in errors or []:
                note = error.get("message", "unknown error")
                if "SAML" in note or "SSO" in note:
                    note = f"an organization requires SSO authorization for this token: {note}"
                gap(f"partial result: {note[:200]}")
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
        if not info.get("hasNextPage"):
            break
        cursor = info.get("endCursor")
    return nodes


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

REPO_DETAIL = """
  r%d: repository(owner: %s, name: %s) {
    nameWithOwner
    releases(first: 40, orderBy: { field: CREATED_AT, direction: DESC }) {
      nodes { name tagName publishedAt isPrerelease isDraft }
    }
  }
"""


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


def collect_search(login: str, kind: str, start: datetime, end: datetime, cache: Path) -> list[dict]:
    """Search month by month. Finished months are kept in `cache`, so an interrupted run resumes."""
    base, field = {
        "pull requests": (f"author:{login} is:pr is:merged", "merged"),
        "issues": (f"author:{login} is:issue", "created"),
    }[kind]
    seen: dict[str, dict] = {}
    stamp = "mergedAt" if field == "merged" else "createdAt"
    today = datetime.now(timezone.utc).date()
    for span_start, span_end in by_month(start.date(), end.date()):
        saved = cache / f"{login}-{kind.replace(' ', '-')}-{span_start}-{span_end}.json"
        try:
            if saved.exists():
                nodes = json.loads(saved.read_text(encoding="utf-8"))
            else:
                nodes = search_range(base, field, span_start, span_end, kind)
                if span_end < today:  # a span that includes today is still filling up
                    saved.write_text(json.dumps(nodes), encoding="utf-8")
            for node in nodes:
                moment = parse_time(node[stamp])
                if start <= moment <= end:
                    seen[node["url"]] = node
        except GhError as error:
            gap(f"{kind} for {span_start}..{span_end} not collected: {str(error)[:160]}")
        say(f"  {kind}: {len(seen)}")
    return list(seen.values())


def collect_history(repo: str, viewer_id: str, start: datetime, end: datetime, budget: int) -> list[dict]:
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
        gap(f"commit history for {repo} not collected: {str(error)[:160]}")
        return []
    commits = []
    for node in nodes:
        commits.append(
            {
                "repo": repo,
                "oid": node["oid"][:10],
                "at": node["authoredDate"],
                "headline": node["messageHeadline"],
                "merge": node["parents"]["totalCount"] > 1,
                "coauthors": sorted({m.strip() for m in COAUTHOR.findall(node.get("message") or "")}),
            }
        )
    return commits


def collect_releases(repos: list[str], start: datetime, end: datetime) -> list[dict]:
    releases = []
    for offset in range(0, len(repos), 10):
        chunk = repos[offset : offset + 10]
        fields = "".join(
            REPO_DETAIL % (i, json.dumps(r.split("/", 1)[0]), json.dumps(r.split("/", 1)[1]))
            for i, r in enumerate(chunk)
        )
        try:
            data = gql("query {" + fields + "}")
        except GhError as error:
            gap(f"releases not collected for {len(chunk)} repositories: {str(error)[:160]}")
            continue
        for entry in data.values():
            for release in ((entry or {}).get("releases") or {}).get("nodes") or []:
                published = release.get("publishedAt")
                if not published or release.get("isDraft"):
                    continue
                if start <= parse_time(published) <= end:
                    releases.append(
                        {
                            "repo": entry["nameWithOwner"],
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
        gap(f"stars not collected: {str(error)[:160]}")
        return [], False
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
                gap(f"stars for {repo['nameWithOwner']} not collected: {str(error)[:120]}")
                return None
            pages += 1
            times = [parse_time(edge["starredAt"]) for edge in page["edges"]]
            stamps.extend(t for t in times if start <= t <= end)
            reached_window_start = bool(times) and min(times) < start
            if reached_window_start or not page["pageInfo"]["hasNextPage"]:
                break
            if pages >= max_pages:
                truncated = True
                gap(f"stars for {repo['nameWithOwner']} counted only for its newest {pages * 100}")
                break
            cursor = page["pageInfo"]["endCursor"]
        if not stamps:
            return None
        return {"repo": repo["nameWithOwner"], "total": repo["stargazerCount"], "at": [iso(t) for t in stamps]}

    starred = [repo for repo in owned if repo["stargazerCount"] > 0]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(one, starred):
            if result:
                results.append(result)
    return results, truncated


# ---- privacy ---------------------------------------------------------------


class Privacy:
    """Decides which repositories may be named and gives the rest stable aliases."""

    def __init__(self, patterns: list[str]):
        self.patterns = patterns
        self.private: dict[str, bool] = {}
        self.weight: Counter = Counter()
        self.aliases: dict[str, str] = {}

    @classmethod
    def of(cls, raw: dict, patterns: list[str]) -> "Privacy":
        privacy = cls(patterns)
        for kind in ("repos", "prs", "issues", "reviews", "created"):
            for record in raw[kind]:
                privacy.private[record["repo"]] = record["private"]
                privacy.weight[record["repo"]] += record.get("commits", 0) if kind == "repos" else 1
        ranked = sorted((r for r in privacy.private if privacy.hidden(r)), key=lambda r: (-privacy.weight[r], r))
        privacy.aliases = {repo: f"private repo {index + 1}" for index, repo in enumerate(ranked)}
        return privacy

    def hidden(self, repo: Optional[str]) -> bool:
        if not repo or not self.private.get(repo, False):
            return False
        return not any(fnmatch.fnmatchcase(repo.lower(), p.lower()) for p in self.patterns)

    def alias(self, repo: str) -> str:
        return self.aliases.get(repo, repo)

    def terms(self, raw: dict, viewer: str) -> list[str]:
        """Strings that must not appear in a shared page."""
        shown_text = set()
        hidden_terms = set()

        def lines(record: dict, hidden: bool) -> None:
            bucket = hidden_terms if hidden else shown_text
            for key in ("title", "headline"):
                if record.get(key):
                    bucket.add(record[key])
            for person in record.get("reviewers", []) + ([record["author"]] if record.get("author") else []):
                bucket.add("@" + person)

        for kind in ("prs", "issues", "commits", "reviews"):
            for record in raw[kind]:
                lines(record, self.hidden(record["repo"]))
        owners_shown = {r.split("/")[0].lower() for r in self.private if not self.hidden(r)} | {viewer.lower()}
        names_shown = {r.split("/")[1].lower() for r in self.private if not self.hidden(r)}
        terms = set()
        for repo in self.aliases:
            owner, name = repo.split("/", 1)
            terms.add(repo)
            # A very short name ("v2", "api") matches ordinary text; it is checked as owner/name only.
            if name.lower() not in names_shown and len(name) >= 4:
                terms.add(name)
            if owner.lower() not in owners_shown:
                terms.add(owner)
        for text in hidden_terms - shown_text:
            if text.startswith("@"):
                if text[1:].lower() != viewer.lower():
                    terms.add(text[1:])
            elif len(text) >= 12:
                terms.add(text)
        return sorted(terms, key=str.lower)


# ---- derivation ------------------------------------------------------------


def top(counter: Counter, count: int = 10, key: str = "name") -> list[dict]:
    return [{key: name, "count": value} for name, value in counter.most_common(count)]


def streaks(days: list[tuple[str, int]]) -> dict:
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
    current = 0
    tail = days[:-1] if days and days[-1][1] == 0 else days  # an empty final day may simply be today
    for _, count in reversed(tail):
        if not count:
            break
        current += 1
    return {"longest_streak": best, "longest_break": quiet, "current_streak": current}


def derive(raw: dict, zone, name_of: Callable[[str], str], hidden: Callable[[Optional[str]], bool]) -> dict:
    """Turn collected records into the facts a story is built from.

    `hidden(repo)` marks records whose names must not appear; `name_of` gives their alias.
    """
    totals, days = raw["totals"], raw["calendar"]

    def local(stamp: str) -> datetime:
        return parse_time(stamp).astimezone(zone)

    def label(record: dict, *keys: str) -> dict:
        concealed = hidden(record["repo"])
        out = {"repo": name_of(record["repo"]), "private": concealed}
        for key in keys:
            out[key] = None if concealed and key in ("title", "headline", "url", "number") else record.get(key)
        return out

    month_totals: Counter = Counter()
    weekday_totals = [0] * 7
    for day, count in days:
        month_totals[day[:7]] += count
        weekday_totals[date.fromisoformat(day).weekday()] += count
    active = [d for d in days if d[1]]
    peak = max(days, key=lambda d: d[1]) if days else ("", 0)
    months = [{"month": m, "count": c} for m, c in sorted(month_totals.items())]
    calendar = {
        "days": days,
        "active_days": len(active),
        "total_days": len(days),
        "max_day": {"date": peak[0], "count": peak[1]},
        "by_month": months,
        "busiest_month": max(months, key=lambda m: m["count"]) if months else None,
        "quietest_month": min(months, key=lambda m: m["count"]) if months else None,
        "by_weekday": [{"day": WEEKDAYS[i], "count": c} for i, c in enumerate(weekday_totals)],
        "weekend_share": round(sum(weekday_totals[5:]) / max(1, sum(weekday_totals)), 4),
        **streaks(days),
    }

    # commits: counts come from the contribution graph, texture from sampled history
    repo_rows = []
    language_commits: Counter = Counter()
    language_color: dict[str, Optional[str]] = {}
    for repo in raw["repos"]:
        concealed = hidden(repo["repo"])
        repo_rows.append(
            {
                "repo": name_of(repo["repo"]),
                "private": concealed,
                "commits": repo["commits"],
                "language": repo["language"],
                "color": repo["color"],
                "stars": None if concealed else repo["stars"],
                "description": None if concealed else repo["description"],
                "fork": repo["fork"],
            }
        )
        if repo["language"]:
            language_commits[repo["language"]] += repo["commits"]
            language_color[repo["language"]] = repo["color"]
    counted = max(1, sum(language_commits.values()))
    history = [c for c in raw["commits"] if not c["merge"]]
    hours = [0] * 24
    grid = [[0] * 24 for _ in range(7)]
    types: Counter = Counter()
    scopes: Counter = Counter()
    coauthors: Counter = Counter()
    coauthored = 0
    for commit in history:
        moment = local(commit["at"])
        hours[moment.hour] += 1
        grid[moment.weekday()][moment.hour] += 1
        match = CONVENTIONAL.match(commit["headline"])
        if match:
            types[match.group(1).lower()] += 1
            if match.group(2) and not hidden(commit["repo"]):
                scopes[match.group(2)] += 1
        if commit["coauthors"]:
            coauthored += 1
            coauthors.update(commit["coauthors"])
    night = [c for c in history if local(c["at"]).hour < 5]
    latest = max(night, key=lambda c: (local(c["at"]).hour, local(c["at"]).minute), default=None)
    ordered = sorted(history, key=lambda c: c["at"])

    def commit_card(commit: Optional[dict]) -> Optional[dict]:
        if not commit:
            return None
        card = label(commit, "headline")
        card["at"] = local(commit["at"]).isoformat(timespec="minutes")
        return card

    commits = {
        "total": totals["commits"],
        "sampled": len(history),
        "repos": len(repo_rows),
        "by_repo": sorted(repo_rows, key=lambda r: -r["commits"]),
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
        "conventional_share": round(sum(types.values()) / max(1, len(history)), 4),
        "coauthors": top(coauthors, 10),
        "coauthored_share": round(coauthored / max(1, len(history)), 4),
    }

    # pull requests
    prs = raw["prs"]
    pr_repo: Counter = Counter()
    pr_month: Counter = Counter()
    pr_day: Counter = Counter()
    pr_hours = [0] * 24
    reviewers: Counter = Counter()
    durations = []
    for pr in prs:
        pr_repo[pr["repo"]] += 1
        merged = local(pr["mergedAt"])
        pr_month[merged.strftime("%Y-%m")] += 1
        pr_day[merged.date().isoformat()] += 1
        pr_hours[local(pr["createdAt"]).hour] += 1
        pr["hours"] = round((parse_time(pr["mergedAt"]) - parse_time(pr["createdAt"])).total_seconds() / 3600, 2)
        durations.append(pr["hours"])
        if not hidden(pr["repo"]):
            reviewers.update(pr["reviewers"])

    def pr_card(pr: Optional[dict]) -> Optional[dict]:
        if not pr:
            return None
        card = label(pr, "title", "url", "number", "additions", "deletions", "files", "hours", "comments")
        card["merged"] = local(pr["mergedAt"]).date().isoformat()
        return card

    busiest = pr_day.most_common(1)
    private_prs = [pr for pr in prs if pr["private"]]
    pulls = {
        "merged": len(prs),
        "merged_public": len(prs) - len(private_prs),
        "merged_private": len(private_prs),
        "opened": totals["prs_opened"],
        "closed_unmerged": totals["prs_closed_unmerged"],
        "additions": sum(pr["additions"] for pr in prs),
        "deletions": sum(pr["deletions"] for pr in prs),
        "net": sum(pr["additions"] - pr["deletions"] for pr in prs),
        "files": sum(pr["files"] for pr in prs),
        "median_hours_to_merge": round(statistics.median(durations), 2) if durations else None,
        "under_an_hour_share": round(sum(1 for d in durations if d < 1) / max(1, len(durations)), 4),
        "biggest": [pr_card(p) for p in sorted(prs, key=lambda p: -(p["additions"] + p["deletions"]))[:5]],
        "biggest_deletions": [pr_card(p) for p in sorted(prs, key=lambda p: p["additions"] - p["deletions"])[:3]],
        "slowest": [pr_card(p) for p in sorted(prs, key=lambda p: -p["hours"])[:3]],
        "fastest": [pr_card(p) for p in sorted(prs, key=lambda p: p["hours"])[:3]],
        "most_discussed": [pr_card(p) for p in sorted(prs, key=lambda p: -p["comments"])[:3]],
        "by_repo": [
            {"repo": name_of(repo), "private": hidden(repo), "count": count} for repo, count in pr_repo.most_common(15)
        ],
        "repos": len(pr_repo),
        "by_month": [{"month": m, "count": c} for m, c in sorted(pr_month.items())],
        "by_hour_opened": pr_hours,
        "busiest_day": {"date": busiest[0][0], "count": busiest[0][1]} if busiest else None,
        "reviewers": top(reviewers, 10, "login"),
    }

    reviewed: Counter = Counter()
    for review in raw["reviews"]:
        if review.get("author") and not hidden(review["repo"]):
            reviewed[review["author"]] += 1
    created = [r for r in raw["created"]]
    stars_by_repo = sorted(raw["stars"], key=lambda s: -len(s["at"]))
    star_days: Counter = Counter()
    for entry in raw["stars"]:
        star_days.update(local(stamp).date().isoformat() for stamp in entry["at"])
    best_star_day = star_days.most_common(1)
    releases = sorted(raw["releases"], key=lambda r: r["at"])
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
                label(i, "title", "url", "comments") for i in sorted(raw["issues"], key=lambda i: -i["comments"])[:3]
            ],
        },
        "repos": {
            "created": [
                {
                    "repo": name_of(r["repo"]),
                    "private": hidden(r["repo"]),
                    "at": local(r["at"]).date().isoformat(),
                    "language": r["language"],
                    "description": None if hidden(r["repo"]) else r["description"],
                    "stars": None if hidden(r["repo"]) else r["stars"],
                }
                for r in sorted(created, key=lambda r: r["at"])
            ],
            "created_count": totals["repos_created"],
        },
        "releases": {
            "count": len(releases),
            "repos": len({r["repo"] for r in releases}),
            "items": [{**r, "at": local(r["at"]).date().isoformat()} for r in releases],
        },
        "stars": {
            "gained": sum(len(s["at"]) for s in raw["stars"]),
            "by_repo": [{"repo": s["repo"], "gained": len(s["at"]), "total": s["total"]} for s in stars_by_repo[:10]],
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
            f"{restricted} private contributions are counted but not itemized; "
            "`gh auth refresh -s read:user` lets the token itemize them"
        )

    cache = args.out / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    if args.refresh:
        for stale in cache.glob("*.json"):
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

    span = f"{start.date().isoformat()}..{end.date().isoformat()}"
    counts = {}
    for key, query in {
        "opened": f"author:{login} is:pr created:{span}",
        "closed_unmerged": f"author:{login} is:pr is:unmerged is:closed closed:{span}",
    }.items():
        try:
            counts[key] = gql(Q_COUNT, {"q": query})["search"]["issueCount"]
        except GhError as error:
            counts[key] = None
            gap(f"pull request {key} count not collected: {str(error)[:120]}")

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

    commits: list[dict] = []
    if not args.skip_history:
        say(f"commit history across {len(repos)} repositories")
        remaining = args.max_commits
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = []
            for repo in sorted(repos, key=lambda r: -r["commits"]):
                if remaining <= 0:
                    gap(f"commit history stopped at the --max-commits budget of {args.max_commits}")
                    break
                budget = min(remaining, repo["commits"] + 100)
                remaining -= repo["commits"]
                jobs.append(pool.submit(collect_history, repo["repo"], viewer["id"], start, end, budget))
            for job in jobs:
                commits.extend(job.result())
        say(f"  commits read: {len(commits)}")

    say("releases")
    releases = collect_releases([r["repo"] for r in repos if not r["private"]], start, end)
    stars: list[dict] = []
    if not args.skip_stars:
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
        gap(f"avatar not downloaded: {str(error)[:120]}")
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

    zone_name = args.tz or local_zone_name()
    try:
        zone = ZoneInfo(zone_name) if zone_name else None
    except Exception:
        parser.error(f"unknown time zone: {zone_name}")
    if zone is None:
        zone, zone_name = timezone.utc, "UTC"
        gap("no local time zone found; hours and days are in UTC, pass --tz to fix")
    _zone_header = zone_name
    full_path, share_path = args.out / "year.full.json", args.out / "year.share.json"

    if args.rederive:
        if not full_path.exists():
            parser.error(f"--rederive needs {full_path}; run without it first")
        previous = json.loads(full_path.read_text(encoding="utf-8"))
        raw, profile, meta = previous["raw"], previous["profile"], previous["meta"]
        raw["calendar"] = [tuple(day) for day in raw["calendar"]]
        if args.tz and args.tz != meta["time_zone"]:
            gap(f"day counts were collected in {meta['time_zone']}; only hours moved to {args.tz}")
        for message in meta["gaps"]:
            gap(message)
        meta = {**meta, "time_zone": zone_name}
    else:
        if not shutil.which("gh"):
            say("gh is not installed: https://cli.github.com")
            return 3
        if subprocess.run(["gh", "auth", "status"], capture_output=True).returncode != 0:
            say("gh is not signed in: run `gh auth login`")
            return 3
        now = datetime.now(timezone.utc).replace(microsecond=0)
        if args.year:
            start = datetime(args.year, 1, 1, tzinfo=timezone.utc)
            end = min(now, datetime(args.year, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        elif args.start or args.end:
            if not (args.start and args.end):
                parser.error("--from and --to go together")
            start = datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc)
            end = datetime.fromisoformat(args.end).replace(tzinfo=timezone.utc) + timedelta(
                hours=23, minutes=59, seconds=59
            )
        else:
            start, end = now - timedelta(days=365), now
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
            "label": str(args.year) if args.year else f"{start.date().isoformat()} to {end.date().isoformat()}",
            "time_zone": zone_name,
            "requests": _requests,
        }

    login = profile["login"]
    privacy = Privacy.of(raw, args.name_private)
    meta = {
        **meta,
        "named_private": args.name_private,
        "private_repositories_hidden": len(privacy.aliases),
        "gaps": list(_gaps),
    }
    full = {
        "meta": {**meta, "audience": "agent only; never embed or publish"},
        "profile": profile,
        "facts": derive(raw, zone, lambda repo: repo, lambda repo: False),
        "aliases": privacy.aliases,
        "private_terms": privacy.terms(raw, login),
        "raw": raw,
    }
    share = {
        "meta": {**meta, "audience": "safe to embed"},
        "profile": profile,
        "facts": derive(raw, zone, privacy.alias, privacy.hidden),
    }
    full_path.write_text(json.dumps(full, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    share_path.write_text(json.dumps(share, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    facts = share["facts"]
    print(f"wrote {full_path} (agent only) and {share_path} (safe to embed)")
    print(
        f"@{login} {meta['label']}: {facts['totals']['contributions']} contributions, "
        f"{facts['prs']['merged']} merged pull requests, {facts['commits']['sampled']} commits read, "
        f"{facts['stars']['gained']} stars gained, {meta['requests']} requests"
    )
    print(
        f"private: {facts['totals']['private_contributions']} contributions counted without names, "
        f"{len(privacy.aliases)} private repositories aliased, {len(full['private_terms'])} terms on the leak list"
    )
    for message in meta["gaps"]:
        print(f"gap: {message}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except GhError as error:
        say(f"stopped: {error}")
        raise SystemExit(4)
