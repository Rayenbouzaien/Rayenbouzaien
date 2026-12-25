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
PANEL_ALT = "#142238"
BORDER = "#2B4059"
TEXT = "#F1F5F9"
MUTED = "#A9B8CA"
CYAN = "#7DD3FC"
VIOLET = "#B9A3FF"
GREEN = "#86EFAC"
LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "Java": "#B07219",
    "C": "#A8B9CC",
    "C++": "#F34B7D",
    "PHP": "#8993BE",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Jupyter Notebook": "#DA5B0B",
    "Shell": "#89E051",
    "Kotlin": "#A97BFF",
    "C#": "#178600",
    "Dart": "#00B4AB",
    "Ruby": "#CC342D",
    "Swift": "#F05138",
}
LANGUAGE_MARKS = {
    "Python": "Py",
    "JavaScript": "JS",
    "TypeScript": "TS",
    "Java": "J",
    "C": "C",
    "C++": "C++",
    "PHP": "php",
    "HTML": "5",
    "CSS": "3",
    "Go": "Go",
    "Rust": "Rs",
    "Jupyter Notebook": "Jp",
    "Shell": "$",
    "Kotlin": "K",
    "C#": "C#",
    "Dart": "D",
    "Ruby": "Rb",
    "Swift": "S",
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
        '<defs><linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7DD3FC"/><stop offset="1" stop-color="#B9A3FF"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" rx="18" fill="{NAVY}" stroke="{BORDER}"/>',
    ]

def write_svg(path, parts):
    parts.append("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as output:
        output.write("\n".join(parts) + "\n")

def text(x, y, value, size=14, color=TEXT, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="0.1">{esc(value)}</text>'

def icon_badge(x, y, mark, color=CYAN, size=28):
    return [
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="9" fill="{color}" fill-opacity="0.14" stroke="{color}" stroke-opacity="0.45"/>',
        text(x + size / 2, y + size / 2 + 4, mark, 11, color, 800, "middle"),
    ]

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
        ("REPOSITORIES", repo_count, "R", CYAN),
        ("STARS EARNED", total_stars, "★", "#FBBF24"),
        ("FORKS", total_forks, "⑂", VIOLET),
        ("FOLLOWERS", user["followers"]["totalCount"], "◎", GREEN),
        ("COMMITS · 365 DAYS", contribution["totalCommitContributions"], "C", CYAN),
        ("PULL REQUESTS", contribution["totalPullRequestContributions"], "PR", VIOLET),
        ("ISSUES", contribution["totalIssueContributions"], "#", GREEN),
        ("CODE REVIEWS", contribution["totalPullRequestReviewContributions"], "✓", "#FBBF24"),
    ]
    parts = svg_start(620, 286, "GitHub statistics")
    parts.append(text(28, 38, "GITHUB STATISTICS", 17, TEXT, 750))
    parts.append(text(592, 37, "ACCOUNT OVERVIEW", 10, MUTED, 650, "end"))
    parts.append('<rect x="28" y="52" width="564" height="2" rx="1" fill="url(#accent)"/>')
    for index, (label, value, mark, color) in enumerate(values):
        column = index % 2
        row = index // 2
        x = 28 + column * 286
        y = 68 + row * 49
        parts.append(f'<rect x="{x}" y="{y}" width="270" height="41" rx="10" fill="{PANEL}" stroke="{BORDER}"/>')
        parts.extend(icon_badge(x + 9, y + 7, mark, color, 27))
        parts.append(text(x + 48, y + 26, f"{value:,}", 20, TEXT, 750))
        parts.append(text(x + 254, y + 24, label, 9, MUTED, 700, "end"))
    parts.append(text(28, 273, "Live data · owned public repositories · rolling 365-day activity", 10, MUTED, 500))
    write_svg("dist/github-stats.svg", parts)

    sorted_languages = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:6]
    total_bytes = sum(languages.values())
    parts = svg_start(620, 286, "Most used programming languages")
    parts.append(text(28, 38, "MOST USED LANGUAGES", 17, TEXT, 750))
    parts.append(text(592, 37, "TOP 6 BY CODE SIZE", 10, MUTED, 650, "end"))
    parts.append('<rect x="28" y="52" width="564" height="2" rx="1" fill="url(#accent)"/>')
    if not sorted_languages or total_bytes == 0:
        parts.append(text(28, 120, "No public repository language data available", 14, MUTED))
    else:
        for index, (name, size) in enumerate(sorted_languages):
            y = 82 + index * 29
            percentage = size / total_bytes * 100
            color = LANGUAGE_COLORS.get(name, CYAN)
            mark = LANGUAGE_MARKS.get(name, name[:2])
            parts.extend(icon_badge(29, y - 17, mark, color, 22))
            parts.append(text(62, y, name, 12, TEXT, 650))
            parts.append(text(590, y, f"{percentage:.1f}%", 12, TEXT, 700, "end"))
            parts.append(f'<rect x="62" y="{y + 6}" width="528" height="5" rx="2.5" fill="{PANEL_ALT}"/>')
            parts.append(f'<rect x="62" y="{y + 6}" width="{528 * percentage / 100:.2f}" height="5" rx="2.5" fill="{color}"/>')
    parts.append(text(28, 268, "Language byte totals · owned public, non-fork repositories", 10, MUTED, 500))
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
    parts = svg_start(1000, 190, "GitHub contribution streak")
    parts.append(text(30, 39, "CONTRIBUTION STREAK", 18, TEXT, 750))
    parts.append(text(970, 38, f"UPDATED {today:%Y-%m-%d %H:%M} TUNIS", 10, MUTED, 600, "end"))
    parts.append('<rect x="30" y="54" width="940" height="2" rx="1" fill="url(#accent)"/>')
    metrics = [
        ("CURRENT STREAK", f"{current}", "DAYS", CYAN, "↗"),
        ("LONGEST STREAK", f"{longest}", "DAYS", VIOLET, "◆"),
        ("CONTRIBUTIONS · LAST YEAR", f"{calendar['totalContributions']:,}", "TOTAL", GREEN, "✦"),
    ]
    for index, (label, value, unit, color, mark) in enumerate(metrics):
        x = 30 + index * 320
        parts.append(f'<rect x="{x}" y="72" width="300" height="88" rx="13" fill="{PANEL}" stroke="{BORDER}"/>')
        parts.extend(icon_badge(x + 16, 88, mark, color, 34))
        parts.append(text(x + 64, 119, value, 31, color, 800))
        parts.append(text(x + 64, 140, unit, 9, MUTED, 700))
        parts.append(text(x + 282, 112, label, 10, MUTED, 700, "end"))
    parts.append(text(30, 180, "Daily streaks are calculated from the GitHub contribution calendar", 10, MUTED, 500))
    write_svg("dist/contribution-streak.svg", parts)

now = dt.datetime.now(dt.timezone.utc)
YEAR = now.year
FROM = (now.date() - dt.timedelta(days=365)).isoformat() + "T00:00:00Z"
TO = now.isoformat(timespec="seconds").replace("+00:00", "Z")
user = graphql({"login": LOGIN, "from": FROM, "to": TO, "after": None})
contribution = user["contributionsCollection"]
generate_stats(user, contribution)
generate_streak(contribution)
