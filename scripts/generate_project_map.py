#!/usr/bin/env python3
"""Generate a self-contained animated SVG map from public GitHub repositories."""

from collections import Counter
from html import escape
from math import cos, pi, sin, sqrt
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
from pathlib import Path


USERNAME = "ar-elfahmi"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "project-map.svg"
LIMIT = 18
WIDTH, HEIGHT = 1200, 720
CENTER_X, CENTER_Y = 600, 382
RADIUS_X, RADIUS_Y = 420, 238

COLORS = {
    "Blade": "#f7523f",
    "Go": "#00add8",
    "HTML": "#e34c26",
    "PHP": "#777bb4",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572a5",
    "Dart": "#00b4ab",
    "CSS": "#563d7c",
    "C++": "#f34b7d",
    "Kotlin": "#a97bff",
}
FALLBACK = "#8b949e"


def fetch_repositories():
    request = Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-project-map"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            repos = json.load(response)
    except (HTTPError, URLError, TimeoutError) as error:
        raise SystemExit(f"Could not load public GitHub repositories: {error}") from error

    repos = [
        repo for repo in repos
        if not repo["fork"] and not repo["archived"] and repo["name"] != USERNAME
    ]
    return repos[:LIMIT]


def text(value):
    return escape(str(value), quote=True)


def render(repos):
    if not repos:
        raise SystemExit("No public repositories found for the project map.")

    groups = Counter(repo.get("language") or "Other" for repo in repos)
    ordered_languages = sorted(groups, key=lambda language: (-groups[language], language.lower()))
    repos.sort(key=lambda repo: (ordered_languages.index(repo.get("language") or "Other"), repo["name"].lower()))
    points = []
    for index, repo in enumerate(repos):
        angle = -pi / 2 + 2 * pi * index / len(repos)
        points.append((CENTER_X + RADIUS_X * cos(angle), CENTER_Y + RADIUS_Y * sin(angle)))

    elements = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Animated map of {len(repos)} public repositories by Alfian Rasyid El Fahmi">
<rect width="100%" height="100%" rx="18" fill="#0d1117"/>
<style>
  text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
  .eyebrow{{fill:#3fb950;font:12px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:2px}}
  .title{{fill:#f0f6fc;font-size:27px;font-weight:700;letter-spacing:-.5px}}
  .subtitle{{fill:#9198a1;font-size:14px}}
  .repo{{fill:#c9d1d9;font-size:12px}}
  .count{{fill:#8b949e;font:10px ui-monospace,SFMono-Regular,Consolas,monospace}}
  .legend{{fill:#9da7b3;font:12px ui-monospace,SFMono-Regular,Consolas,monospace}}
  .draw{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.2s ease-out forwards}}
  .pop{{transform:scale(0);transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.2,1.4,.4,1) forwards}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes pop{{to{{transform:scale(1)}}}}
  @media(prefers-reduced-motion:reduce){{*{{animation:none!important;stroke-dashoffset:0!important;transform:none!important}}}}
</style>
<text x="48" y="42" class="eyebrow">PROJECT MAP</text>
<text x="48" y="78" class="title">Everything I build, and how it connects</text>
<text x="48" y="104" class="subtitle">{len(repos)} recent public repositories · lines connect projects that share a language</text>''']

    for index, ((x, y), repo) in enumerate(zip(points, repos)):
        language = repo.get("language") or "Other"
        color = COLORS.get(language, FALLBACK)
        path_id = f"repo-{index}"
        elements.append(
            f'<path id="{path_id}" d="M{CENTER_X},{CENTER_Y} Q{(CENTER_X + x) / 2 + 18:.1f},{(CENTER_Y + y) / 2:.1f} {x:.1f},{y:.1f}" '
            f'fill="none" stroke="{color}" stroke-opacity=".22" stroke-width="1.1" class="draw" pathLength="1" style="animation-delay:{index * .035:.2f}s"/>'
        )
        elements.append(
            f'<circle r="2.4" fill="{color}"><animateMotion dur="{4 + index % 4}s" begin="{index * .18:.2f}s" repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>'
        )

    start = 0
    for language in ordered_languages:
        count = groups[language]
        if count > 1:
            end = start + count
            for index in range(start, end - 1):
                x1, y1 = points[index]
                x2, y2 = points[index + 1]
                color = COLORS.get(language, FALLBACK)
                path_id = f"shared-{index}"
                elements.append(
                    f'<path id="{path_id}" d="M{x1:.1f},{y1:.1f} Q{(x1 + x2) / 2:.1f},{(y1 + y2) / 2 - 16:.1f} {x2:.1f},{y2:.1f}" '
                    f'fill="none" stroke="{color}" stroke-opacity=".55" stroke-width="1.7" class="draw" pathLength="1" style="animation-delay:{(index + len(repos)) * .035:.2f}s"/>'
                )
                elements.append(
                    f'<circle r="2.8" fill="{color}"><animateMotion dur="{4.5 + index % 3}s" begin="{1.2 + index * .12:.2f}s" repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>'
                )
        start += count

    elements.append(f'<circle cx="{CENTER_X}" cy="{CENTER_Y}" r="25" fill="#161b22" stroke="#c9d1d9" stroke-opacity=".8" stroke-width="1.5" class="pop"/>')
    elements.append(f'<circle cx="{CENTER_X}" cy="{CENTER_Y}" r="6" fill="#f0f6fc"/>')
    elements.append(f'<text x="{CENTER_X}" y="{CENTER_Y + 46}" text-anchor="middle" class="repo">{USERNAME}</text>')

    for index, ((x, y), repo) in enumerate(zip(points, repos)):
        language = repo.get("language") or "Other"
        color = COLORS.get(language, FALLBACK)
        radius = 7 + min(sqrt(repo.get("stargazers_count", 0)) * 1.2, 8)
        angle = -pi / 2 + 2 * pi * index / len(repos)
        cosine, sine = cos(angle), sin(angle)
        anchor = "start" if cosine > .25 else "end" if cosine < -.25 else "middle"
        label_x = x + (12 if anchor == "start" else -12 if anchor == "end" else 0)
        label_y = y + (20 if sine > .45 else -14 if sine < -.45 else 4)
        name = repo["name"]
        short_name = name if len(name) <= 18 else f"{name[:16]}…"
        title = text(f"{name} · {language} · {repo.get('stargazers_count', 0)} stars")
        elements.append(f'<g class="pop" style="animation-delay:{.2 + index * .04:.2f}s"><title>{title}</title>')
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" fill="{color}" fill-opacity=".9"/>')
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius + 8:.1f}" fill="{color}" fill-opacity=".09"/>')
        elements.append(f'<text x="{label_x:.1f}" y="{label_y:.1f}" text-anchor="{anchor}" class="repo">{text(short_name)}</text>')
        elements.append(f'<text x="{label_x:.1f}" y="{label_y + 15:.1f}" text-anchor="{anchor}" class="count">★ {repo.get("stargazers_count", 0)}</text>')
        elements.append("</g>")

    shown_languages = ordered_languages[:8]
    legend_width = (WIDTH - 96) / len(shown_languages)
    for index, language in enumerate(shown_languages):
        x = 48 + index * legend_width
        color = COLORS.get(language, FALLBACK)
        elements.append(f'<circle cx="{x + 6:.1f}" cy="680" r="6" fill="{color}"/><text x="{x + 19:.1f}" y="684" class="legend">{text(language)} · {groups[language]}</text>')

    elements.append("</svg>")
    return "\n".join(elements)


def main():
    repos = fetch_repositories()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render(repos), encoding="utf-8")
    print(f"Wrote {OUTPUT} with {len(repos)} repositories.")


if __name__ == "__main__":
    main()
