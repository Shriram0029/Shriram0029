"""
GitHub Metrics Fetcher (Python Standard Library Only).

Retrieves actual GitHub profile, contribution calendar, repository,
and paginated language byte-volume data via the GitHub GraphQL API.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GRAPHQL_URL = "https://api.github.com/graphql"
MAX_RETRY_WAIT_SECONDS = 60
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PROFILE_QUERY = """
query($login: String!, $repoCursor: String) {
  user(login: $login) {
    followers {
      totalCount
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(
      first: 100
      after: $repoCursor
      ownerAffiliations: OWNER
      isFork: false
      privacy: PUBLIC
    ) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        name
        isArchived
        stargazerCount
        languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
          pageInfo {
            hasNextPage
            endCursor
          }
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
"""

REPO_LANGUAGES_QUERY = """
query($owner: String!, $name: String!, $langCursor: String) {
  repository(owner: $owner, name: $name) {
    languages(first: 100, after: $langCursor, orderBy: {field: SIZE, direction: DESC}) {
      pageInfo {
        hasNextPage
        endCursor
      }
      edges {
        size
        node {
          name
          color
        }
      }
    }
  }
}
"""


def _parse_wait_seconds(headers: Any) -> int | None:
    if not headers:
        return None
    retry_after = headers.get("Retry-After")
    if retry_after is not None:
        try:
            return max(0, int(retry_after))
        except ValueError:
            return None
    remaining = headers.get("X-RateLimit-Remaining")
    reset_ts = headers.get("X-RateLimit-Reset")
    if remaining == "0" and reset_ts is not None:
        try:
            return max(0, int(reset_ts) - int(time.time()))
        except ValueError:
            return None
    return None


def graphql_request(query: str, variables: dict[str, Any], token: str, retries: int = 3) -> dict[str, Any]:
    """Execute a GitHub GraphQL request with bounded retries and rate-limit awareness."""
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Shriram0029-Profile-Analytics/1.0",
    }

    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(GRAPHQL_URL, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode("utf-8")
                if not raw.strip():
                    raise RuntimeError("Empty response from GitHub GraphQL API.")
                body = json.loads(raw)
                if "errors" in body and body["errors"]:
                    raise RuntimeError(f"GraphQL errors: {body['errors']}")
                if "data" not in body or body["data"] is None:
                    raise RuntimeError("GraphQL response missing data.")
                return body["data"]
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in (400, 401, 404, 422):
                raise RuntimeError(f"Permanent HTTP {exc.code} error from GitHub GraphQL API") from exc
            if exc.code == 403:
                wait_s = _parse_wait_seconds(exc.headers)
                if wait_s is None:
                    raise RuntimeError("Permanent HTTP 403 permission error from GitHub GraphQL API") from exc
                if wait_s > MAX_RETRY_WAIT_SECONDS:
                    raise RuntimeError(f"Rate-limit wait ({wait_s}s) exceeds budget ({MAX_RETRY_WAIT_SECONDS}s)") from exc
                if attempt < retries:
                    time.sleep(min(wait_s, MAX_RETRY_WAIT_SECONDS))
                    continue
                raise RuntimeError("Rate-limit retries exhausted") from exc
            if exc.code in (429, 500, 502, 503, 504):
                wait_s = _parse_wait_seconds(exc.headers)
                if wait_s is not None and wait_s > MAX_RETRY_WAIT_SECONDS:
                    raise RuntimeError(f"Retry-After ({wait_s}s) exceeds budget ({MAX_RETRY_WAIT_SECONDS}s)") from exc
                if attempt < retries:
                    time.sleep(wait_s if wait_s is not None else 2 ** attempt)
                    continue
            raise RuntimeError(f"HTTP {exc.code} error from GitHub GraphQL API") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"GitHub GraphQL request failed after {retries} attempts: {last_err}")


def normalize_calendar(weeks: list[dict[str, Any]], today_str: str | None = None) -> list[dict[str, Any]]:
    """Validate, deduplicate, and sort contribution calendar days chronologically."""
    if today_str is None:
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    seen: dict[str, int] = {}
    for w in weeks:
        for d in w.get("contributionDays") or []:
            dt = d.get("date")
            cnt = d.get("contributionCount")
            if not isinstance(dt, str) or not DATE_RE.match(dt):
                raise ValueError(f"Invalid calendar date: {dt!r}")
            if not isinstance(cnt, int) or isinstance(cnt, bool) or cnt < 0:
                raise ValueError(f"Invalid contributionCount for {dt}: {cnt!r}")
            if dt > today_str:
                continue
            if dt in seen and seen[dt] != cnt:
                raise ValueError(f"Conflicting duplicate contributionCount for {dt}: {seen[dt]} vs {cnt}")
            seen[dt] = cnt

    return [{"date": k, "contributionCount": seen[k]} for k in sorted(seen.keys())]


def compute_streaks(days: list[dict[str, Any]], today_str: str | None = None) -> tuple[int, int, int]:
    """Compute (active_days, current_streak, longest_streak) from normalized calendar days."""
    if today_str is None:
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    normalized = normalize_calendar([{"contributionDays": days}], today_str=today_str)
    active_days = sum(1 for d in normalized if d["contributionCount"] > 0)

    longest = 0
    running = 0
    for d in normalized:
        if d["contributionCount"] > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    current = 0
    idx = len(normalized) - 1
    if idx >= 0 and normalized[idx]["date"] == today_str and normalized[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and normalized[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1

    return active_days, current, longest


def _collect_repo_languages(username: str, repo: dict[str, Any], token: str, lang_bytes: dict[str, int]) -> None:
    """Aggregate all language byte counts for a single repository, paginating if needed."""
    langs_conn = repo.get("languages") or {}
    for edge in langs_conn.get("edges") or []:
        size = edge.get("size", 0)
        name = (edge.get("node") or {}).get("name")
        if name and isinstance(size, int) and size > 0:
            lang_bytes[name] += size

    page_info = langs_conn.get("pageInfo") or {}
    seen_cursors: set[str] = set()
    while page_info.get("hasNextPage"):
        next_cursor = page_info.get("endCursor")
        if not next_cursor or next_cursor in seen_cursors:
            raise RuntimeError(f"Invalid or repeated language pagination cursor for {repo.get('name')}")
        seen_cursors.add(next_cursor)

        data = graphql_request(
            REPO_LANGUAGES_QUERY,
            {"owner": username, "name": repo["name"], "langCursor": next_cursor},
            token,
        )
        repo_node = data.get("repository") or {}
        langs_conn = repo_node.get("languages") or {}
        for edge in langs_conn.get("edges") or []:
            size = edge.get("size", 0)
            name = (edge.get("node") or {}).get("name")
            if name and isinstance(size, int) and size > 0:
                lang_bytes[name] += size
        page_info = langs_conn.get("pageInfo") or {}


def aggregate_metrics(username: str, token: str, today_str: str | None = None) -> dict[str, Any]:
    """Fetch paginated GitHub data and return deterministic metrics."""
    cursor: str | None = None
    seen_cursors: set[str] = set()
    all_repos: list[dict[str, Any]] = []
    user_snapshot: dict[str, Any] | None = None

    while True:
        data = graphql_request(PROFILE_QUERY, {"login": username, "repoCursor": cursor}, token)
        user = data.get("user")
        if not user:
            raise RuntimeError("GraphQL response missing user object.")
        if user_snapshot is None:
            user_snapshot = user
        repos_conn = user.get("repositories") or {}
        all_repos.extend(repos_conn.get("nodes") or [])
        page_info = repos_conn.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            break
        next_cursor = page_info.get("endCursor")
        if not next_cursor or next_cursor in seen_cursors:
            raise RuntimeError("Invalid or repeated repository pagination cursor from GitHub API.")
        seen_cursors.add(next_cursor)
        cursor = next_cursor

    assert user_snapshot is not None
    contrib = user_snapshot["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    normalized_days = normalize_calendar(cal["weeks"], today_str=today_str)
    active_days, current_streak, longest_streak = compute_streaks(normalized_days, today_str=today_str)

    monthly: dict[str, int] = defaultdict(int)
    for d in normalized_days:
        monthly[d["date"][:7]] += d["contributionCount"]
    monthly_series = [{"month": k, "count": monthly[k]} for k in sorted(monthly.keys())[-12:]]

    eligible_repos = [r for r in all_repos if not r.get("isArchived")]
    total_stars = sum(r.get("stargazerCount", 0) for r in eligible_repos)

    lang_bytes: dict[str, int] = defaultdict(int)
    for r in eligible_repos:
        _collect_repo_languages(username, r, token, lang_bytes)

    total_bytes = sum(lang_bytes.values())
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))
    top_langs = []
    if total_bytes > 0:
        top_5 = sorted_langs[:5]
        other_bytes = sum(b for _, b in sorted_langs[5:])
        for name, b in top_5:
            top_langs.append({"name": name, "bytes": b, "pct": round((b / total_bytes) * 100, 1)})
        if other_bytes > 0:
            top_langs.append({"name": "Other", "bytes": other_bytes, "pct": round((other_bytes / total_bytes) * 100, 1)})

    return {
        "username": username,
        "measurement_period": "Trailing 12 Months",
        "followers": user_snapshot["followers"]["totalCount"],
        "total_contributions": sum(d["contributionCount"] for d in normalized_days),
        "pull_requests": contrib["totalPullRequestContributions"],
        "issues": contrib["totalIssueContributions"],
        "public_repos": len(eligible_repos),
        "total_stars": total_stars,
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "monthly_contributions": monthly_series,
        "calendar_weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
        "languages": top_langs,
    }


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    username = os.environ.get("GITHUB_USERNAME", "Shriram0029").strip()
    out_path = Path(os.environ.get("METRICS_OUT", "assets/analytics/metrics.json"))

    if not token:
        print("Error: GITHUB_TOKEN environment variable is required.", file=sys.stderr)
        sys.exit(1)

    metrics = aggregate_metrics(username, token)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Wrote metrics to {out_path}")


if __name__ == "__main__":
    main()
