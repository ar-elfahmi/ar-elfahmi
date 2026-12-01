#!/usr/bin/env python3
"""Generate an animated, world-map-style route view of selected GitHub repositories."""

from collections import defaultdict
from html import escape
from math import hypot
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
import re
from pathlib import Path


USERNAME = "ar-elfahmi"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "project-map.svg"
LIMIT = 18
WIDTH, HEIGHT = 1200, 640

# Repos selected for Projects stay on the map even when their history is short.
FEATURED = {
    "SkillBridge",
    "MindRest_AI",
    "kantin-kita",
    "RecDit-RecommendationCredit",
    "e-ticketing-helpdesk",
}

# Commit-history audit: omit practice repos and repositories with at most seven commits.
LOW_SIGNAL = {
    "project-uas-kwu",
    "antrian-realtime",
    "nfc-absensi",
    "enerva-iot",
    "to_do_list",
    "go-belajar",
    "434241047_Alfian-Rasyid-El-Fahmi_B1_UTS",
    "kasir-warkop-kos",
    "Chatbot-AVPN",
    "studi-kasus-javascript-axios-dan-JQuery",
    "fix_pbd",
    "Aplikasi-Mobile",
    "JavaScript-Full-Course",
    "TugasTemplate",
    "Laravel-Rumah-Skakit-Pendidikan",
    "rshp",
}
PRACTICE_NAME = re.compile(r"latihan|belajar|workshop|studi[-_ ]kasus|full[-_ ]course|\buts\b|^tugas", re.I)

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

# Illustrative route positions over the map silhouette; they are not repo locations.
ROUTE_POINTS = [
    (190, 248), (258, 215), (303, 278), (356, 245), (386, 347), (430, 425),
    (475, 310), (516, 247), (552, 366), (594, 278), (625, 431), (665, 325),
    (701, 240), (746, 286), (790, 364), (838, 260), (891, 319), (950, 416),
]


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
        if not repo["fork"]
        and not repo["archived"]
        and repo["name"] != USERNAME
        and (repo["name"] in FEATURED or (
            repo["name"] not in LOW_SIGNAL and not PRACTICE_NAME.search(repo["name"])
        ))
    ]
    featured = [repo for repo in repos if repo["name"] in FEATURED]
    others = [repo for repo in repos if repo["name"] not in FEATURED]
    return (featured + others)[:LIMIT]


def text(value):
    return escape(str(value), quote=True)


def render(repos):
    if not repos:
        raise SystemExit("No suitable public repositories found for the project map.")

    if len(repos) == 1:
        positions = [ROUTE_POINTS[len(ROUTE_POINTS) // 2]]
    else:
        positions = [
            ROUTE_POINTS[round(index * (len(ROUTE_POINTS) - 1) / (len(repos) - 1))]
            for index in range(len(repos))
        ]
    by_language = defaultdict(list)
    for index, repo in enumerate(repos):
        by_language[repo.get("language") or "Other"].append(index)

    elements = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Animated route map of {len(repos)} selected public repositories by Alfian Rasyid El Fahmi">
<rect width="100%" height="100%" rx="18" fill="#0d1117"/>
<style>
  text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
  .eyebrow{{fill:#3fb950;font:12px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:2px}}
  .title{{fill:#f0f6fc;font-size:27px;font-weight:700;letter-spacing:-.5px}}
  .subtitle{{fill:#9198a1;font-size:14px}}
  .repo{{fill:#d0d7de;font-size:12px}}
  .legend{{fill:#9da7b3;font:12px ui-monospace,SFMono-Regular,Consolas,monospace}}
  .draw{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.2s ease-out forwards}}
  .pop{{transform:scale(0);transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.2,1.4,.4,1) forwards}}
  .halo{{transform-box:fill-box;transform-origin:center;animation:pulse 3.6s ease-in-out infinite}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes pop{{to{{transform:scale(1)}}}}
  @keyframes pulse{{50%{{transform:scale(1.5);opacity:.18}}}}
  @media(prefers-reduced-motion:reduce){{*{{animation:none!important;stroke-dashoffset:0!important;transform:none!important}}}}
</style>
<text x="48" y="42" class="eyebrow">PROJECT ROUTES</text>
<text x="48" y="78" class="title">How my projects connect</text>
<text x="48" y="104" class="subtitle">Shared-language routes across a world-map motif · layout is illustrative</text>
<g fill="#111c25" stroke="#283744" stroke-width="1.2" opacity=".9">
  <path d="M143 218l25-25 34-11 22 8 21-9 29 8 20 18 24 8 18 19-10 15-24 5-15 21-17 8-11 24-18 14-12 31-16-6-12-23-19-8-11-26-19-5-12-22-20-9-1-22-18-14 11-21z"/>
  <path d="M321 320l19 6 14 19 9 26-5 25 13 27-9 24-12 28-14-9-9-31-12-20-4-29-13-22 9-23z"/>
  <path d="M476 219l17-10 20 5 13-9 25 5 15-10 21 7 15-9 24 9 18-7 25 12 22-5 20 12 23-7 24 11 25-6 20 10 29-6 22 13 29-5 23 16 20 3 18 18-10 13-23-4-20 12-23-7-21 18-20-5-17 18-22-2-15-17-20 7-18-14-21 8-18-14-23 8-16-18-21 7-17-14-23 5-13-15-20 4-12-15-18 2-13-15-18 4-13-13-20 4-13-13-18 5-16-14z"/>
  <path d="M548 286l22-10 22 6 14 20 2 22-12 23-7 25-16 21-13-7-12-26-10-20 5-22-10-21z"/>
  <path d="M856 399l19-8 22 5 17 17-8 17-19 8-22-7-14-14z"/>
  <path d="M932 258l14-5 11 8-8 10-14-3zM398 193l12-8 14 4 5 12-10 8-15-5zM912 433l8 3 3 7-7 5-7-6z"/>
</g>''']

    route_index = 0
    for language, indices in by_language.items():
        if len(indices) < 2:
            continue
        pairs = list(zip(indices, indices[1:]))
        if len(indices) > 2:
            pairs.append((indices[-1], indices[0]))
        for source, target in pairs:
            x1, y1 = positions[source]
            x2, y2 = positions[target]
            dx, dy = x2 - x1, y2 - y1
            length = max(hypot(dx, dy), 1)
            bend = 34 if route_index % 2 == 0 else -34
            control_x = (x1 + x2) / 2 - dy / length * bend
            control_y = (y1 + y2) / 2 + dx / length * bend
            color = COLORS.get(language, FALLBACK)
            path_id = f"route-{route_index}"
            elements.append(
                f'<path id="{path_id}" d="M{x1},{y1} Q{control_x:.1f},{control_y:.1f} {x2},{y2}" '
                f'fill="none" stroke="{color}" stroke-opacity=".72" stroke-width="2.1" class="draw" pathLength="1" style="animation-delay:{route_index * .12:.2f}s"/>'
            )
            elements.append(
                f'<circle r="3.2" fill="{color}"><animateMotion dur="{4 + route_index % 4}s" begin="{route_index * .45:.2f}s" repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>'
            )
            route_index += 1

    for index, (repo, (x, y)) in enumerate(zip(repos, positions)):
        language = repo.get("language") or "Other"
        color = COLORS.get(language, FALLBACK)
        label_x = x + (13 if x < 600 else -13)
        anchor = "start" if x < 600 else "end"
        label_y = y - 12 if index % 2 == 0 else y + 22
        name = repo["name"]
        short_name = name if len(name) <= 18 else f"{name[:16]}…"
        elements.append(f'<g class="pop" style="animation-delay:{index * .05:.2f}s"><title>{text(name)} · {text(language)}</title>')
        elements.append(f'<circle cx="{x}" cy="{y}" r="14" fill="{color}" fill-opacity=".1" class="halo"/>')
        elements.append(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{color}" stroke="#0d1117" stroke-width="2"/>')
        elements.append(f'<text x="{label_x}" y="{label_y}" text-anchor="{anchor}" class="repo">{text(short_name)}</text>')
        elements.append("</g>")

    shown_languages = sorted(by_language, key=lambda language: (-len(by_language[language]), language.lower()))[:8]
    legend_width = (WIDTH - 96) / len(shown_languages)
    for index, language in enumerate(shown_languages):
        x = 48 + index * legend_width
        color = COLORS.get(language, FALLBACK)
        elements.append(f'<circle cx="{x + 6:.1f}" cy="600" r="6" fill="{color}"/><text x="{x + 19:.1f}" y="604" class="legend">{text(language)} · {len(by_language[language])}</text>')

    elements.append("</svg>")
    return "\n".join(elements)


def main():
    repos = fetch_repositories()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render(repos), encoding="utf-8")
    print(f"Wrote {OUTPUT} with {len(repos)} repositories.")


if __name__ == "__main__":
    main()
