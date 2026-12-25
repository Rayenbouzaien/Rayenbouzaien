import datetime as dt
import html
import json
import os
import re
import urllib.request
from zoneinfo import ZoneInfo

LOGIN = "Rayenbouzaien"
TOKEN = os.environ["GITHUB_TOKEN"]
API = "https://api.github.com/graphql"
NAVY = "#080F1D"
PANEL = "#101B2D"
BORDER = "#263A54"
TEXT = "#F4F7FC"
MUTED = "#93A4BA"
CYAN = "#70D6FF"
VIOLET = "#B9A4FF"
GREEN = "#7DE2B8"
AMBER = "#FFC978"
LANGUAGE_COLORS = {
    "Python": "#3776AB", "JavaScript": "#F7DF1E", "TypeScript": "#3178C6",
    "Java": "#ED8B00", "C": "#A8B9CC", "C++": "#00599C", "PHP": "#777BB4",
    "HTML": "#E34F26", "CSS": "#663399", "Go": "#00ADD8", "Rust": "#DEA584",
    "Jupyter Notebook": "#F37626", "Shell": "#89E051", "Kotlin": "#7F52FF",
    "C#": "#512BD4", "Dart": "#0175C2", "Ruby": "#CC342D", "Swift": "#F05138",
    "Vue": "#4FC08D", "Svelte": "#FF3E00", "Lua": "#000080", "R": "#276DC3",
    "Makefile": "#427819", "Dockerfile": "#2496ED", "SCSS": "#C6538C",
    "Blade": "#F7523F", "PowerShell": "#5391FE",
}
LANGUAGE_SLUGS = {
    "Python": "python", "JavaScript": "javascript", "TypeScript": "typescript",
    "Java": "java", "C": "c", "C++": "cplusplus", "PHP": "php",
    "HTML": "html5", "CSS": "css3", "Go": "go", "Rust": "rust",
    "Jupyter Notebook": "jupyter", "Shell": "gnubash", "Kotlin": "kotlin",
    "C#": "csharp", "Dart": "dart", "Ruby": "ruby", "Swift": "swift",
    "Vue": "vuedotjs", "Svelte": "svelte", "Lua": "lua", "R": "r",
    "Dockerfile": "docker", "SCSS": "sass", "PowerShell": "powershell",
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
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        forkCount
        languages(first: 100) { edges { size node { name } } }
      }
    }
  }
}
"""

def graphql(variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    request = urllib.request.Request(API, data=body, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Rayenbouzaien-profile-cards",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode())
    if payload.get("errors"):
        raise RuntimeError(json.dumps(payload["errors"]))
    user = payload.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GitHub GraphQL returned no user data.")
    return user

def esc(value):
    return html.escape(str(value), quote=True)

def text(x, y, value, size=14, color=TEXT, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="0.15">{esc(value)}</text>'

def svg_start(width, height, title):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(title)}</title>',
        f'<desc id="desc">Live GitHub account data for {LOGIN}. Values are fetched from the GitHub GraphQL API and rendered as vector graphics.</desc>',
        '<defs><linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#70D6FF"/><stop offset="0.55" stop-color="#B9A4FF"/><stop offset="1" stop-color="#7DE2B8"/></linearGradient><linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14233A"/><stop offset="1" stop-color="#0E192A"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" rx="22" fill="{NAVY}" stroke="{BORDER}"/>',
    ]

def write_svg(path, parts):
    parts.append("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as output:
        output.write("\n".join(parts) + "\n")

def fetch_logo(slug, color):
    url = f"https://cdn.jsdelivr.net/npm/simple-icons@16.41.0/icons/{slug}.svg"
    request = urllib.request.Request(url, headers={"User-Agent": "Rayenbouzaien-profile-cards"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            source = response.read().decode("utf-8")
    except Exception as error:
        raise RuntimeError(f"Unable to retrieve Simple Icon '{slug}' from {url}: {error}") from error
    match = re.search(r'<path[^>]*d="([^"]+)"', source)
    if not match:
        raise RuntimeError(f"Simple Icons returned an unexpected SVG for {slug} from {url}.")
    return match.group(1)

def logo_svg(x, y, size, path, color):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"><path fill="{color}" d="{path}"/></svg>'

def github_mark(x, y, size, color=TEXT):
    path = "M12 .9a11.1 11.1 0 0 0-3.51 21.63c.56.1.76-.24.76-.54v-2.1c-3.1.67-3.76-1.32-3.76-1.32-.5-1.29-1.23-1.63-1.23-1.63-1.01-.69.08-.68.08-.68 1.12.08 1.71 1.15 1.71 1.15 1 .1.76 2.09 3.2 1.49.1-.72.39-1.21.7-1.49-2.48-.28-5.09-1.24-5.09-5.53 0-1.22.44-2.22 1.15-3-.12-.28-.5-1.42.11-2.96 0 0 .94-.3 3.05 1.15a10.6 10.6 0 0 1 5.55 0c2.11-1.45 3.05-1.15 3.05-1.15.61 1.54.23 2.68.11 2.96.72.78 1.15 1.78 1.15 3 0 4.3-2.62 5.25-5.11 5.52.4.35.75 1.03.75 2.08v3.1c0 .3.2.65.77.54A11.1 11.1 0 0 0 12 .9Z"
    return logo_svg(x, y, size, path, color)

def generate_stats(user, contribution):
    repos = user["repositories"]
    total_stars = 0
    total_forks = 0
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
        page = graphql({"login": LOGIN, "from": FROM, "to": TO, "after": info["endCursor"]})["repositories"]

    metrics = [
        ("PUBLIC REPOSITORIES", repos["totalCount"], CYAN, "01"),
        ("STARS RECEIVED", total_stars, AMBER, "02"),
        ("FORKS", total_forks, VIOLET, "03"),
        ("FOLLOWERS", user["followers"]["totalCount"], GREEN, "04"),
        ("COMMITS · 1 YEAR", contribution["totalCommitContributions"], CYAN, "05"),
        ("PULL REQUESTS", contribution["totalPullRequestContributions"], VIOLET, "06"),
        ("ISSUES", contribution["totalIssueContributions"], GREEN, "07"),
        ("CODE REVIEWS", contribution["totalPullRequestReviewContributions"], AMBER, "08"),
    ]
    parts = svg_start(1000, 340, "GitHub statistics")
    parts.append(github_mark(34, 25, 29))
    parts.append(text(76, 47, "GITHUB / OVERVIEW", 19, TEXT, 750))
    parts.append(text(966, 45, f"@{LOGIN}", 12, MUTED, 600, "end"))
    parts.append('<rect x="34" y="65" width="932" height="2" rx="1" fill="url(#line)"/>')
    for index, (label, value, color, number) in enumerate(metrics):
        col = index % 4
        row = index // 4
        x = 34 + col * 235
        y = 88 + row * 116
        parts.append(f'<rect x="{x}" y="{y}" width="219" height="98" rx="15" fill="url(#panel)" stroke="{BORDER}"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="3" height="98" rx="1.5" fill="{color}"/>')
        parts.append(text(x + 17, y + 25, number, 10, color, 750))
        parts.append(text(x + 17, y + 66, f"{value:,}", 29, TEXT, 750))
        parts.append(text(x + 17, y + 85, label, 9, MUTED, 700))
    parts.append(text(34, 322, "SOURCE: GITHUB GRAPHQL  ·  OWNED PUBLIC REPOSITORIES  ·  ROLLING 365 DAYS", 9, MUTED, 600))
    write_svg("dist/github-stats.svg", parts)

def generate_languages(languages):
    ranked = sorted(languages.items(), key=lambda item: item[1], reverse=True)[:6]
    total = sum(languages.values())
    parts = svg_start(1000, 350, "Most used programming languages")
    parts.append(text(34, 45, "LANGUAGE DISTRIBUTION", 19, TEXT, 750))
    parts.append(text(966, 44, "BY SOURCE-CODE SIZE", 11, MUTED, 600, "end"))
    parts.append('<rect x="34" y="65" width="932" height="2" rx="1" fill="url(#line)"/>')
    if not ranked or not total:
        parts.append(text(34, 130, "No public repository language data available", 15, MUTED))
    else:
        for index, (name, size) in enumerate(ranked):
            y = 111 + index * 37
            percent = size / total * 100
            color = LANGUAGE_COLORS.get(name, CYAN)
            slug = LANGUAGE_SLUGS.get(name)
            if not slug:
                raise RuntimeError(f"No official Simple Icons mapping configured for top language: {name}")
            path = fetch_logo(slug, color)
            parts.append(f'<rect x="34" y="{y - 22}" width="932" height="31" rx="9" fill="#0D1727"/>')
            parts.append(logo_svg(48, y - 15, 18, path, color))
            parts.append(text(79, y, name, 13, TEXT, 650))
            parts.append(text(949, y, f"{percent:.1f}%", 12, TEXT, 700, "end"))
            parts.append(f'<rect x="250" y="{y - 10}" width="590" height="5" rx="2.5" fill="#1D2B40"/>')
            parts.append(f'<rect x="250" y="{y - 10}" width="{590 * percent / 100:.2f}" height="5" rx="2.5" fill="{color}"/>')
    parts.append(text(34, 328, "REAL LANGUAGE LOGOS · OWNED PUBLIC, NON-FORK REPOSITORIES · LIVE BYTE TOTALS", 9, MUTED, 600))
    write_svg("dist/top-languages.svg", parts)

def streak_lengths(days, local_today):
    counts = {dt.date.fromisoformat(day["date"]): day["contributionCount"] for day in days}
    longest = 0
    run = 0
    for day in sorted(counts):
        if counts[day] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    cursor = local_today if counts.get(local_today, 0) > 0 else local_today - dt.timedelta(days=1)
    current = 0
    while counts.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)
    return current, longest

def generate_streak(contribution):
    calendar = contribution["contributionCalendar"]
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    local_now = dt.datetime.now(ZoneInfo("Africa/Tunis"))
    current, longest = streak_lengths(days, local_now.date())
    parts = svg_start(1000, 250, "GitHub contribution streak")
    parts.append(github_mark(34, 24, 27))
    parts.append(text(74, 45, "CONTRIBUTION STREAK", 19, TEXT, 750))
    parts.append(text(966, 44, f"UPDATED {local_now:%d %b %Y  ·  %H:%M} TUNIS", 10, MUTED, 600, "end"))
    parts.append('<rect x="34" y="63" width="932" height="2" rx="1" fill="url(#line)"/>')
    items = [
        ("CURRENT STREAK", current, "DAYS", CYAN),
        ("LONGEST STREAK · 1 YEAR", longest, "DAYS", VIOLET),
        ("CONTRIBUTIONS · 1 YEAR", calendar["totalContributions"], "TOTAL", GREEN),
    ]
    for index, (label, value, unit, color) in enumerate(items):
        x = 34 + index * 315
        parts.append(f'<rect x="{x}" y="88" width="296" height="119" rx="16" fill="url(#panel)" stroke="{BORDER}"/>')
        parts.append(f'<rect x="{x + 18}" y="107" width="3" height="78" rx="1.5" fill="{color}"/>')
        parts.append(text(x + 37, 124, label, 10, MUTED, 700))
        parts.append(text(x + 37, 169, f"{value:,}", 38, color, 800))
        parts.append(text(x + 276, 183, unit, 9, MUTED, 700, "end"))
    parts.append(text(34, 232, "CALCULATED FROM YOUR GITHUB CONTRIBUTION CALENDAR  ·  LOCAL DATE: AFRICA/TUNIS", 9, MUTED, 600))
    write_svg("dist/contribution-streak.svg", parts)

local_now = dt.datetime.now(ZoneInfo("Africa/Tunis"))
FROM = (local_now.date() - dt.timedelta(days=365)).isoformat() + "T00:00:00+01:00"
TO = local_now.isoformat(timespec="seconds")
user = graphql({"login": LOGIN, "from": FROM, "to": TO, "after": None})
contribution = user["contributionsCollection"]
languages = {}
page = user["repositories"]
while True:
    for repository in page["nodes"]:
        for edge in repository["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] = languages.get(name, 0) + edge["size"]
    info = page["pageInfo"]
    if not info["hasNextPage"]:
        break
    page = graphql({"login": LOGIN, "from": FROM, "to": TO, "after": info["endCursor"]})["repositories"]
generate_stats(user, contribution)
generate_languages(languages)
generate_streak(contribution)
