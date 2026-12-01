#!/usr/bin/env python3
"""Render pixelated Natural Earth land and illustrative project routes from Surabaya."""

from html import escape
from math import hypot
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "project-map.svg"
LAND_GRID = ROOT / "assets" / "world-land-grid.txt"
WIDTH, HEIGHT = 1200, 680
MAP_X, MAP_Y, MAP_W, MAP_H = 60, 140, 1080, 435
GRID_COLS, GRID_ROWS = 240, 96
PROFILE = ("Alfian", "Surabaya · Indonesia", 112.7521, -7.2575)

# These example cities are map placements, not repository-origin claims.
PROJECTS = [
    ("SkillBridge", "London · United Kingdom", -0.1276, 51.5072, "#d2a8ff"),
    ("MindRest AI", "Shanghai · China", 121.4737, 31.2304, "#f778ba"),
    ("Kantin Kita", "Bangkok · Thailand", 100.5018, 13.7563, "#3fb950"),
    ("Admin SeaGres", "Vancouver · Canada", -123.1207, 49.2827, "#58a6ff"),
    ("Ruangku Backend", "New York · USA", -74.0060, 40.7128, "#00b4d8"),
    ("SIAKAD Mini", "Mumbai · India", 72.8777, 19.0760, "#f0883e"),
    ("E-Ticketing Helpdesk", "Sydney · Australia", 151.2093, -33.8688, "#e3b341"),
    ("LoadSync", "Nairobi · Kenya", 36.8219, -1.2921, "#db61a2"),
    ("Teaching Hospital", "Buenos Aires · Argentina", -58.3816, -34.6037, "#39c5cf"),
]


def text(value):
    return escape(str(value), quote=True)


def project(lon, lat):
    x = MAP_X + (lon + 180) / 360 * MAP_W
    y = MAP_Y + (85 - lat) / 145 * MAP_H
    return x, y


def load_land_grid():
    rows = [line.strip() for line in LAND_GRID.read_text(encoding="ascii").splitlines() if line and not line.startswith(("# Derived", "# Natural Earth"))]
    if len(rows) != GRID_ROWS or any(len(row) != GRID_COLS for row in rows):
        raise SystemExit("Natural Earth land grid has the wrong dimensions.")
    return rows


def land_pixels(rows):
    cell_w, cell_h = MAP_W / GRID_COLS, MAP_H / GRID_ROWS
    colors = {"base": [], "glint": []}
    for row_index, row in enumerate(rows):
        y = MAP_Y + row_index * cell_h
        for col_index, cell in enumerate(row):
            if cell != "#":
                continue
            x = MAP_X + col_index * cell_w
            width, height = cell_w - .35, cell_h - .35
            square = f"M{x:.2f},{y:.2f}h{width:.2f}v{height:.2f}h-{width:.2f}z"
            shade = "glint" if (col_index * 17 + row_index * 31) % 13 == 0 else "base"
            colors[shade].append(square)
    return (
        f'<path d="{"".join(colors["base"])}" fill="#203d47"/>',
        f'<path d="{"".join(colors["glint"])}" fill="#315864"/>',
    )


def route(source, target, index, color):
    x1, y1 = source
    x2, y2 = target
    bend = min(74, max(22, hypot(x2 - x1, y2 - y1) * .1))
    control_x, control_y = (x1 + x2) / 2, (y1 + y2) / 2 - bend
    path_id = f"route-{index}"
    markup = (
        f'<path id="{path_id}" d="M{x1:.1f},{y1:.1f} Q{control_x:.1f},{control_y:.1f} {x2:.1f},{y2:.1f}" '
        f'fill="none" stroke="{color}" stroke-opacity=".58" stroke-width="1.6" stroke-dasharray="4 8" stroke-linecap="round"/>'
    )
    return path_id, markup


def render():
    pixels = land_pixels(load_land_grid())
    profile_xy = project(PROFILE[2], PROFILE[3])
    elements = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Pixelated Natural Earth world map with nine project routes from Surabaya">
<desc>Land pixels derive from Natural Earth 1:50m polygons. Project city placements are illustrative.</desc>
<rect width="100%" height="100%" rx="18" fill="#091218"/>
<style>
  text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
  .eyebrow{{fill:#3fb950;font:12px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:2px}}
  .title{{fill:#f0f6fc;font-size:27px;font-weight:700;letter-spacing:-.5px}}
  .subtitle{{fill:#9da7b3;font-size:13px}}
  .repo{{fill:#f0f6fc;font-size:12px;font-weight:600}}
  .city{{fill:#9da7b3;font:9px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:.3px}}
  .origin{{fill:#f0f6fc;font:9px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:.6px}}
  .draw{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.4s ease-out forwards}}
  .halo{{transform-box:fill-box;transform-origin:center;animation:pulse 3.8s ease-in-out infinite}}
  .pop{{transform:scale(0);transform-box:fill-box;transform-origin:center;animation:pop .55s cubic-bezier(.2,1.4,.4,1) forwards}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes pop{{to{{transform:scale(1)}}}}
  @keyframes pulse{{50%{{transform:scale(1.5);opacity:.18}}}}
  @media(prefers-reduced-motion:reduce){{*{{animation:none!important;stroke-dashoffset:0!important;transform:none!important}}}}
</style>
<text x="48" y="42" class="eyebrow">PROFILE ROUTES</text>
<text x="48" y="78" class="title">Projects connected from Surabaya</text>
<text x="48" y="104" class="subtitle">Illustrative project cities · pixel land from Natural Earth 1:50m</text>
{pixels[0]}
{pixels[1]}''']

    for index, (name, city, lon, lat, color) in enumerate(PROJECTS):
        target = project(lon, lat)
        path_id, line = route(profile_xy, target, index, color)
        elements.append(line)
        elements.append(f'<circle r="2.7" fill="{color}"><animateMotion dur="{4.4 + index % 4}s" begin="{index * .32:.2f}s" repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>')

    elements.append(f'<circle cx="{profile_xy[0]:.1f}" cy="{profile_xy[1]:.1f}" r="24" fill="#3fb950" fill-opacity=".13" class="halo"/>')
    elements.append(f'<circle cx="{profile_xy[0]:.1f}" cy="{profile_xy[1]:.1f}" r="16" fill="#0d1117" stroke="#3fb950" stroke-width="2.5" class="pop"/>')
    elements.append(f'<text x="{profile_xy[0]:.1f}" y="{profile_xy[1] + 3.5:.1f}" text-anchor="middle" class="origin">AR</text>')
    elements.append(f'<text x="{profile_xy[0] + 21:.1f}" y="{profile_xy[1] - 5:.1f}" class="repo">ALFIAN</text>')
    elements.append(f'<text x="{profile_xy[0] + 21:.1f}" y="{profile_xy[1] + 9:.1f}" class="city">SURABAYA · INDONESIA</text>')

    label_positions = {
        "SkillBridge": (-1, -12), "MindRest AI": (1, -12), "Kantin Kita": (-1, 23),
        "Admin SeaGres": (-1, -12), "Ruangku Backend": (1, -12), "SIAKAD Mini": (-1, -12),
        "E-Ticketing Helpdesk": (-1, -12), "LoadSync": (1, 23), "Teaching Hospital": (-1, 23),
    }
    for index, (name, city, lon, lat, color) in enumerate(PROJECTS):
        x, y = project(lon, lat)
        direction, offset = label_positions[name]
        anchor = "start" if direction > 0 else "end"
        label_x = x + direction * 11
        elements.append(f'<g class="pop" style="animation-delay:{.3 + index * .05:.2f}s"><title>{text(name)}, {text(city)}</title>')
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{color}" fill-opacity=".14" class="halo"/>')
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#091218" stroke-width="1.7"/>')
        elements.append(f'<text x="{label_x:.1f}" y="{y + offset:.1f}" text-anchor="{anchor}" class="repo">{text(name)}</text>')
        elements.append(f'<text x="{label_x:.1f}" y="{y + offset + 12:.1f}" text-anchor="{anchor}" class="city">{text(city.upper())}</text>')
        elements.append("</g>")

    elements.append('<text x="48" y="638" class="city">9 PROJECT NODES · ROUTES ORIGINATE IN SURABAYA · CITY PLACEMENTS ARE ILLUSTRATIVE</text>')
    elements.append("</svg>")
    return "\n".join(elements)


def main():
    OUTPUT.write_text(render(), encoding="utf-8")
    print(f"Wrote {OUTPUT} with {len(PROJECTS)} connected project nodes.")


if __name__ == "__main__":
    main()
