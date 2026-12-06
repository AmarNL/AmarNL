"""Regenerate assets/github-stats.svg and assets/top-langs.svg for AmarNL."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

USERNAME = "AmarNL"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"

LANG_COLORS = {
    "C++": "#5E97D1",
    "C": "#64748B",
    "Swift": "#C98A69",
    "C#": "#5FA896",
    "Python": "#7C9CBF",
    "PowerShell": "#8BB8E8",
    "Shell": "#71A89B",
    "Assembly": "#C9A769",
    "Makefile": "#8FA876",
    "HTML": "#B5836B",
    "JavaScript": "#C9B469",
}


def api_get(url: str) -> object:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql(query: str, variables: dict[str, str]) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    public_repos = int(user["public_repos"])

    commits = 0
    if TOKEN:
        gql = graphql(
            "query($login: String!) { user(login: $login) { contributionsCollection { totalCommitContributions } } }",
            {"login": USERNAME},
        )
        commits = int(gql["data"]["user"]["contributionsCollection"]["totalCommitContributions"])

    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    lang_totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("private"):
            continue
        langs = api_get(repo["languages_url"])
        for lang, num_bytes in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(num_bytes)

    stats_svg = f"""<svg width="460" height="175" viewBox="0 0 460 175" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="AmarNL GitHub Snapshot">
  <rect x="0.5" y="0.5" width="459" height="174" fill="#0F141B" stroke="#2B3748"/>
  <text x="24" y="34" fill="#8BB8E8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="16" font-weight="700">AmarNL's GitHub Snapshot</text>
  <line x1="24" y1="48" x2="436" y2="48" stroke="#2B3748" stroke-width="1"/>

  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13.5">
    <rect x="28" y="70" width="7" height="7" fill="#5E97D1"/>
    <text x="46" y="78" fill="#CBD5E1" font-weight="600">Public Repositories</text>
    <text x="436" y="78" fill="#E6EDF3" font-weight="700" text-anchor="end">{public_repos}</text>

    <rect x="28" y="96" width="7" height="7" fill="#5FA896"/>
    <text x="46" y="104" fill="#CBD5E1" font-weight="600">Commits (This Year)</text>
    <text x="436" y="104" fill="#E6EDF3" font-weight="700" text-anchor="end">{commits}</text>

    <rect x="28" y="122" width="7" height="7" fill="#C9A769"/>
    <text x="46" y="130" fill="#CBD5E1" font-weight="600">Target Platforms</text>
    <text x="436" y="130" fill="#E6EDF3" font-weight="700" text-anchor="end">Win • Mac • Linux • iOS • Android</text>

    <rect x="28" y="148" width="7" height="7" fill="#8BB8E8"/>
    <text x="46" y="156" fill="#CBD5E1" font-weight="600">IT Experience</text>
    <text x="436" y="156" fill="#E6EDF3" font-weight="700" text-anchor="end">Since 1999 (25+ yrs)</text>
  </g>
</svg>
"""
    (ASSETS / "github-stats.svg").write_text(stats_svg, encoding="utf-8")

    top6 = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:6]
    total_bytes = sum(v for _, v in top6) or 1

    bar_rects = []
    x = 24
    remaining = 412
    for idx, (lang, val) in enumerate(top6):
        w = remaining if idx == len(top6) - 1 else max(2, round(412 * (val / total_bytes)))
        remaining -= w
        color = LANG_COLORS.get(lang, "#94A3B8")
        bar_rects.append(f'    <rect x="{x}" y="50" width="{w}" height="10" fill="{color}"/>')
        x += w

    legend_items = []
    for idx, (lang, val) in enumerate(top6):
        pct = (val / total_bytes) * 100
        col = idx // 3
        row = idx % 3
        cx = 32 if col == 0 else 246
        tx = cx + 13
        vx = 208 if col == 0 else 436
        cy = 86 + row * 30
        ty = cy + 4
        color = LANG_COLORS.get(lang, "#94A3B8")
        legend_items.append(
            f'    <rect x="{cx - 4}" y="{cy - 4}" width="8" height="8" fill="{color}"/>\n'
            f'    <text x="{tx}" y="{ty}" fill="#E6EDF3" font-weight="600">{lang}</text>\n'
            f'    <text x="{vx}" y="{ty}" fill="#93A1B3" text-anchor="end">{pct:.1f}%</text>'
        )

    langs_svg = f"""<svg width="460" height="175" viewBox="0 0 460 175" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="AmarNL Top Languages">
  <rect x="0.5" y="0.5" width="459" height="174" fill="#0F141B" stroke="#2B3748"/>
  <text x="24" y="34" fill="#8BB8E8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="16" font-weight="700">Most Used Languages (Public Repos)</text>

  <g>
{chr(10).join(bar_rects)}
  </g>

  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13">
{chr(10).join(legend_items)}
  </g>
</svg>
"""
    (ASSETS / "top-langs.svg").write_text(langs_svg, encoding="utf-8")


if __name__ == "__main__":
    main()
