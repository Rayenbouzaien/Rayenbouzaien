import datetime as dt
import html
import json
import os
import urllib.request
from zoneinfo import ZoneInfo

LOGIN = "Rayenbouzaien"
TOKEN = os.environ["GITHUB_TOKEN"]
API = "https://api.github.com/graphql"
NAVY = "#0B1220"
PANEL = "#111D2E"
BORDER = "#26384D"
TEXT = "#DCE7F3"
MUTED = "#94A3B8"
CYAN = "#7DD3FC"
VIOLET = "#A78BFA"
LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "Java": "#B07219",
    "C": "#555555",
    "C++": "#F34B7D",
    "PHP": "#4F5D95",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Jupyter Notebook": "#DA5B0B",
    "Shell": "#89E051",
    "Kotlin": "#A97BFF",
    "C#": "#178600",
    "Dart": "#00B4AB",
    "Ruby": "#701516",
    "Swift": "#F05138",
}

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!, $after: String) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        forkCount
        languages(first: 100) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""

def graphql(variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    request = urllib.request.Request(
        API,
        data=body,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Rayenbouzaien-profile-cards",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode())
    if payload.get("errors"):
        raise RuntimeError(json.dumps(payload["errors"]))
    if not payload.get("data", {}).get("user"):
        raise RuntimeError("GitHub GraphQL returned no user data.")
    return payload["data"]["user"]

def esc(value):
    return html.escape(str(value), quote=True)

def svg_start(width, height, title):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(title)}</title>',
        f'<desc id="desc">Live account data for GitHub user {LOGIN}, generated from the GitHub GraphQL API.</desc>',
        '<defs><linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7DD3FC"/><stop offset="1" stop-color="#A78BFA"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" rx="14" fill="{NAVY}" stroke="{BORDER}"/>',
    ]

def write_svg(path, parts):
    parts.append("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as output:
        output.write("\n".join(parts) + "\n")

def text(x, y, value, size=14, color=TEXT, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(value)}</text>'

def generate_stats(user, contribution):
    repos = user["repositories"]
    total_stars = 0
    total_forks = 0
    repo_count = repos["totalCount"]
    languages = {}
    page = repos
    while True:
        for repository in page["nodes"]:
            total_stars += repository["stargazerCount"]
            total_forks += repository["forkCount"]
            for edge in repository["languages"]["edges"]:
                name = edge["node"]["name"]
                languages[name] = languages.get(name, 0) + edge["size"]
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            break
        page = graphql({
            "login": LOGIN,
            "from": FROM,
            "to": TO,
            "after": info["endCursor"],
        })["repositories"]

    values = [
        ("PUBLIC REPOSITORIES", repo_count),
        ("STARS EARNED", total_stars),
        ("FORKS", total_forks),
        ("FOLLOWERS", user["followers"]["totalCount"]),
        ("COMMITS · LAST 365 DAYS", contribution["totalCommitContributions"]),
        ("PULL REQUESTS", contribution["totalPullRequestContributions"]),
        ("ISSUES", contribution["totalIssueContributions"]),
        ("CODE REVIEWS", contribution["totalPullRequestReviewContributions"]),
    ]
    parts = svg_start(500, 220, "GitHub statistics")
    parts.append(text(24, 34, "GITHUB STATISTICS", 15, CYAN, 700))
    parts.append(text(476, 34, "ACCOUNT + 365D ACTIVITY", 10, MUTED, 600, "end"))
    for index, (label, value) in enumerate(values):
        column = index % 2
        row = index // 2
        x = 24 + column * 238
        y = 70 + row * 37
        parts.append(text(x, y, f"{value:,}", 21, TEXT, 700))
        parts.append(text(x, y + 15, label, 9, MUTED, 600))
    parts.append(f'<rect x="24" y="194" width="452" height="3" rx="1.5" fill="{BORDER}"/>')
    parts.append(f'<rect x="24" y="194" width="220" height="3" rx="1.5" fill="url(#accent)"/>')
    write_svg("dist/github-stats.svg", parts)

    sorted_languages = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:6]
    total_bytes = sum(languages.values())
    parts = svg_start(500, 220, "Most used programming languages")
    parts.append(text(24, 34, "MOST USED LANGUAGES", 15, CYAN, 700))
    if not sorted_languages or total_bytes == 0:
        parts.append(text(24, 100, "No public repository language data available", 13, MUTED))
    else:
        for index, (name, size) in enumerate(sorted_languages):
            y = 68 + index * 24
            percentage = size / total_bytes * 100
            color = LANGUAGE_COLORS.get(name, CYAN)
            parts.append(text(24, y, name, 12, TEXT, 600))
            parts.append(text(476, y, f"{percentage:.1f}%", 11, MUTED, 600, "end"))
            parts.append(f'<rect x="24" y="{y + 7}" width="452" height="5" rx="2.5" fill="{PANEL}"/>')
            parts.append(f'<rect x="24" y="{y + 7}" width="{452 * percentage / 100:.2f}" height="5" rx="2.5" fill="{color}"/>')
    parts.append(text(24, 204, "Based on language bytes across owned public, non-fork repositories", 9, MUTED))
    write_svg("dist/top-languages.svg", parts)

def streak_lengths(days):
    longest = 0
    running = 0
    for day in days:
        if day["contributionCount"] > 0:
            running += 1
            longest = max(longest, running)
        else:
            running = 0
    by_date = {dt.date.fromisoformat(day["date"]): day["contributionCount"] for day in days}
    cursor = max(by_date)
    if by_date.get(cursor, 0) == 0:
        cursor -= dt.timedelta(days=1)
    current = 0
    while by_date.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)
    return current, longest

def generate_streak(contribution):
    calendar = contribution["contributionCalendar"]
    days = [
        day
        for week in calendar["weeks"]
        for day in week["contributionDays"]
    ]
    current, longest = streak_lengths(days)
    today = dt.datetime.now(ZoneInfo("Africa/Tunis"))
    parts = svg_start(1000, 156, "GitHub contribution streak")
    parts.append(text(28, 35, "CONTRIBUTION STREAK", 15, CYAN, 700))
    parts.append(text(972, 35, f"UPDATED {today:%Y-%m-%d %H:%M} TUNIS", 10, MUTED, 600, "end"))
    metrics = [
        ("CURRENT STREAK", f"{current} days", CYAN),
        ("LONGEST STREAK", f"{longest} days", VIOLET),
        ("CONTRIBUTIONS · LAST YEAR", f"{calendar['totalContributions']:,}", TEXT),
    ]
    for index, (label, value, color) in enumerate(metrics):
        x = 30 + index * 325
        parts.append(f'<rect x="{x}" y="58" width="300" height="66" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
        parts.append(text(x + 18, 88, value, 25, color, 700))
        parts.append(text(x + 18, 108, label, 10, MUTED, 600))
    write_svg("dist/contribution-streak.svg", parts)

now = dt.datetime.now(dt.timezone.utc)
YEAR = now.year
FROM = (now.date() - dt.timedelta(days=365)).isoformat() + "T00:00:00Z"
TO = now.isoformat(timespec="seconds").replace("+00:00", "Z")
user = graphql({"login": LOGIN, "from": FROM, "to": TO, "after": None})
contribution = user["contributionsCollection"]
generate_stats(user, contribution)
generate_streak(contribution)
