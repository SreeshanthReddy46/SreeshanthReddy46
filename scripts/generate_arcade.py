#!/usr/bin/env python3
"""Generate dark & light animated Galaga Space Shooter contribution-graph SVGs.

Uses GitHub GraphQL API when GITHUB_TOKEN + GITHUB_USERNAME are provided (e.g.
inside GitHub Actions), otherwise renders a clean deterministic sample heatmap.
All animation uses pure SVG/CSS so it runs natively inside GitHub READMEs.
"""

from __future__ import annotations

import json
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile.config.json"
ASSETS_DIR = ROOT / "assets"

THEMES = {
    "dark": {
        "outer_bg": "#080C12",
        "hud_bg": "#0D1117",
        "border": "#21262D",
        "divider": "#1B222C",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "accent": "#F5A623",
        "accent_bright": "#FFD580",
        "star": "#C9D1D9",
        "ship_hull": "#E6EDF3",
        "ship_wing": "#4C8BF5",
        "ship_core": "#F5A623",
        "ship_flame": "#FF7B72",
        "cells": ["#141A23", "#0E4429", "#006D32", "#26A641", "#39D353"],
        "ghost": "#11161D",
        "ghost_stroke": "#1C232D",
    },
    "light": {
        "outer_bg": "#F6F8FA",
        "hud_bg": "#FFFFFF",
        "border": "#D0D7DE",
        "divider": "#E1E6EC",
        "text": "#1F2328",
        "muted": "#656D76",
        "accent": "#B45309",
        "accent_bright": "#F59E0B",
        "star": "#8C959F",
        "ship_hull": "#24292F",
        "ship_wing": "#0969DA",
        "ship_core": "#D97706",
        "ship_flame": "#CF222E",
        "cells": ["#EBEDF0", "#9BE9A8", "#40C463", "#30A14E", "#216E39"],
        "ghost": "#F0F2F5",
        "ghost_stroke": "#E1E6EC",
    },
}


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def sample_calendar() -> tuple[list[list[int]], int, int]:
    """Generate a realistic, aesthetically balanced 52x7 contribution matrix."""
    rng = random.Random(42)
    weeks = 52
    grid: list[list[int]] = []
    total = 0
    hotspots = [8, 17, 25, 36, 44, 49]
    for w in range(weeks):
        col: list[int] = []
        near_hotspot = any(abs(w - h) <= 3 for h in hotspots)
        for d in range(7):
            weekend_factor = 0.55 if d in (0, 6) else 1.0
            base = 0.58 if near_hotspot else 0.24
            p = base * weekend_factor
            r = rng.random()
            if r < p * 0.22:
                lvl, cnt = 4, rng.randint(8, 14)
            elif r < p * 0.52:
                lvl, cnt = 3, rng.randint(5, 7)
            elif r < p * 0.85:
                lvl, cnt = 2, rng.randint(2, 4)
            elif r < p * 1.15:
                lvl, cnt = 1, 1
            else:
                lvl, cnt = 0, 0
            col.append(lvl)
            total += cnt
        grid.append(col)
    for w in range(49, 52):
        for d in range(7):
            if grid[w][d] == 0 and (w < 51 or d < 5):
                grid[w][d] = 1
                total += 1
    return grid, total, 19


def fetch_contributions(username: str, token: str | None) -> tuple[list[list[int]], int, int]:
    if not username or username == "YOUR_USERNAME" or not token:
        return sample_calendar()

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-arcade-generator",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            weeks_raw = cal["weeks"][-52:]
            grid: list[list[int]] = []
            flat_counts: list[int] = []
            for w in weeks_raw:
                col = []
                for d in w["contributionDays"]:
                    col.append(level_map.get(d["contributionLevel"], 0))
                    flat_counts.append(int(d["contributionCount"]))
                while len(col) < 7:
                    col.append(0)
                grid.append(col[:7])
            while len(grid) < 52:
                grid.insert(0, [0] * 7)

            streak = 0
            for c in reversed(flat_counts):
                if c > 0:
                    streak += 1
                elif streak > 0:
                    break
            return grid, int(cal["totalContributions"]), streak
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as exc:
        print(f"[arcade] Using sample contribution grid ({exc})", file=sys.stderr)
        return sample_calendar()


def build_target_sequence(grid: list[list[int]], max_targets: int = 34) -> list[tuple[int, int, int]]:
    """Select active blocks in sweeping Galaga attack passes (bottom rows upward)."""
    active_by_col: dict[int, list[int]] = {}
    for w, col in enumerate(grid):
        rows = [d for d in range(6, -1, -1) if col[d] > 0]
        if rows:
            active_by_col[w] = rows

    if not active_by_col:
        return []

    cols_left = sorted(active_by_col.keys())
    targets: list[tuple[int, int, int]] = []
    forward = True
    while len(targets) < max_targets:
        pass_cols = cols_left if forward else list(reversed(cols_left))
        picked_any = False
        for idx, c in enumerate(pass_cols):
            if idx % 2 != 0 and len(pass_cols) > 10:
                continue
            rows = active_by_col.get(c, [])
            if rows:
                d = rows.pop(0)
                targets.append((c, d, grid[c][d]))
                picked_any = True
                if len(targets) >= max_targets:
                    break
        if not picked_any:
            remaining = [c for c in cols_left if active_by_col.get(c)]
            if not remaining:
                break
            for c in remaining:
                if active_by_col[c]:
                    d = active_by_col[c].pop(0)
                    targets.append((c, d, grid[c][d]))
                    if len(targets) >= max_targets:
                        break
        forward = not forward

    return targets


def render_pixel_ship(t: dict, scale: float = 2.0) -> str:
    """Render a crisp symmetric pixel-art Galaga fighter centered around (0, 0)."""
    pixels = [
        (5, 0, "hull"),
        (5, 1, "hull"),
        (4, 2, "hull"), (5, 2, "core"), (6, 2, "hull"),
        (3, 3, "hull"), (4, 3, "hull"), (5, 3, "core"), (6, 3, "hull"), (7, 3, "hull"),
        (1, 4, "wing"), (3, 4, "hull"), (4, 4, "hull"), (5, 4, "hull"), (6, 4, "hull"), (7, 4, "hull"), (9, 4, "wing"),
        (0, 5, "wing"), (1, 5, "wing"), (2, 5, "hull"), (3, 5, "hull"), (4, 5, "hull"), (5, 5, "core"),
        (6, 5, "hull"), (7, 5, "hull"), (8, 5, "hull"), (9, 5, "wing"), (10, 5, "wing"),
        (0, 6, "wing"), (2, 6, "wing"), (4, 6, "hull"), (6, 6, "hull"), (8, 6, "wing"), (10, 6, "wing"),
        (0, 7, "core"), (10, 7, "core"),
    ]
    color_map = {
        "hull": t["ship_hull"],
        "wing": t["ship_wing"],
        "core": t["ship_core"],
    }
    rects = []
    ox = -5.5 * scale
    oy = -4.0 * scale
    for px, py, kind in pixels:
        rects.append(
            f'<rect x="{ox + px * scale:.1f}" y="{oy + py * scale:.1f}" '
            f'width="{scale:.1f}" height="{scale:.1f}" fill="{color_map[kind]}"/>'
        )
    flame_y = oy + 7.2 * scale
    rects.append(
        f'<rect x="{ox + 4 * scale:.1f}" y="{flame_y:.1f}" width="{scale:.1f}" height="{scale * 1.4:.1f}" fill="{t["ship_flame"]}">'
        f'<animate attributeName="height" values="{scale * 1.1:.1f};{scale * 2.2:.1f};{scale * 0.9:.1f}" dur="0.22s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0.4;0.9" dur="0.22s" repeatCount="indefinite"/>'
        f'</rect>'
    )
    rects.append(
        f'<rect x="{ox + 6 * scale:.1f}" y="{flame_y:.1f}" width="{scale:.1f}" height="{scale * 1.4:.1f}" fill="{t["ship_flame"]}">'
        f'<animate attributeName="height" values="{scale * 2.0:.1f};{scale * 0.9:.1f};{scale * 1.8:.1f}" dur="0.22s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.5;0.95;0.5" dur="0.22s" repeatCount="indefinite"/>'
        f'</rect>'
    )
    return "".join(rects)


def render_svg(
    config: dict,
    grid: list[list[int]],
    total_contributions: int,
    streak: int,
    theme_name: str,
) -> str:
    t = THEMES[theme_name]
    accent = config.get("accent_color", t["accent"]) if theme_name == "dark" else config.get("accent_light", t["accent"])
    arcade_cfg = config.get("arcade", {})
    duration = float(arcade_cfg.get("loop_seconds", 18))
    max_targets = min(int(arcade_cfg.get("targets_per_cycle", 34)), 40)

    w, h = 980, 272
    hud_h = 42
    cell = 12
    gap = 4
    stride = cell + gap
    weeks = 52
    grid_w = weeks * stride - gap  # 828
    x0 = (w - grid_w) / 2.0        # 76
    y0 = 66.0
    ship_y = 224.0
    muzzle_y = 212.0

    targets = build_target_sequence(grid, max_targets=max_targets)
    hit_map: dict[tuple[int, int], tuple[float, float]] = {}

    ship_kt: list[str] = []
    ship_vals: list[str] = []
    lasers_svg: list[str] = []
    bursts_svg: list[str] = []

    if targets:
        slot = 0.88 / len(targets)
        first_x = x0 + targets[0][0] * stride + cell / 2.0
        ship_kt.append("0.0000")
        ship_vals.append(f"{first_x:.1f} {ship_y:.1f}")

        for idx, (col, row, _lvl) in enumerate(targets):
            cx = x0 + col * stride + cell / 2.0
            cy = y0 + row * stride + cell / 2.0
            t_arrive = 0.02 + idx * slot + slot * 0.42
            t_fire = t_arrive
            travel = max(0.014, ((muzzle_y - cy) / 220.0) * 0.024)
            t_hit = min(0.92, t_fire + travel)

            ship_kt.append(f"{t_arrive:.4f}")
            ship_vals.append(f"{cx:.1f} {ship_y:.1f}")

            hit_map[(col, row)] = (t_hit, min(0.985, t_hit + 0.002))

            # Amber vertical laser bolt traveling from muzzle to target block
            lasers_svg.append(
                f'<rect x="{cx - 1.5:.1f}" y="{muzzle_y:.1f}" width="3" height="14" rx="1.5" '
                f'fill="{accent}" opacity="0">'
                f'<animate attributeName="y" '
                f'keyTimes="0;{t_fire:.4f};{t_hit:.4f};{min(0.999, t_hit + 0.004):.4f};1" '
                f'values="{muzzle_y:.1f};{muzzle_y:.1f};{cy:.1f};{cy:.1f};{muzzle_y:.1f}" '
                f'dur="{duration}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" '
                f'keyTimes="0;{max(0.0001, t_fire - 0.001):.4f};{t_fire:.4f};{t_hit:.4f};{min(0.999, t_hit + 0.004):.4f};1" '
                f'values="0;0;1;1;0;0" '
                f'dur="{duration}s" repeatCount="indefinite"/>'
                f'</rect>'
            )

            # Minimal 4-spark impact burst at target cell
            b_end = min(0.96, t_hit + 0.032)
            for dx, dy in [(-10, -10), (10, -10), (-10, 10), (10, 10)]:
                bursts_svg.append(
                    f'<rect x="{cx - 1.5:.1f}" y="{cy - 1.5:.1f}" width="3" height="3" rx="0.5" '
                    f'fill="{t["accent_bright"]}" opacity="0">'
                    f'<animate attributeName="x" keyTimes="0;{t_hit:.4f};{b_end:.4f};1" '
                    f'values="{cx - 1.5:.1f};{cx - 1.5:.1f};{cx - 1.5 + dx:.1f};{cx - 1.5:.1f}" '
                    f'dur="{duration}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" keyTimes="0;{t_hit:.4f};{b_end:.4f};1" '
                    f'values="{cy - 1.5:.1f};{cy - 1.5:.1f};{cy - 1.5 + dy:.1f};{cy - 1.5:.1f}" '
                    f'dur="{duration}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" keyTimes="0;{max(0.0001, t_hit - 0.001):.4f};{t_hit:.4f};{b_end:.4f};1" '
                    f'values="0;0;1;0;0" dur="{duration}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )

        ship_kt.append("0.9400")
        ship_vals.append(f"{w / 2:.1f} {ship_y:.1f}")
        ship_kt.append("1.0000")
        ship_vals.append(f"{first_x:.1f} {ship_y:.1f}")
    else:
        ship_kt = ["0", "1"]
        ship_vals = [f"{w / 2:.1f} {ship_y:.1f}", f"{w / 2:.1f} {ship_y:.1f}"]

    # Subtle twinkling starfield
    rng = random.Random(108)
    stars_svg: list[str] = []
    for _ in range(44):
        sx = rng.uniform(16, w - 16)
        sy = rng.uniform(hud_h + 10, h - 14)
        sr = rng.choice([0.8, 1.0, 1.3])
        dur = rng.uniform(2.2, 5.2)
        beg = rng.uniform(0, 4.0)
        base_op = rng.uniform(0.18, 0.55) if theme_name == "dark" else rng.uniform(0.12, 0.28)
        stars_svg.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr}" fill="{t["star"]}" opacity="{base_op:.2f}">'
            f'<animate attributeName="opacity" values="{base_op * 0.3:.2f};{base_op:.2f};{base_op * 0.3:.2f}" '
            f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Contribution grid
    cells_svg: list[str] = []
    for col in range(weeks):
        for row in range(7):
            lvl = grid[col][row]
            x = x0 + col * stride
            y = y0 + row * stride
            fill = t["cells"][lvl]
            if (col, row) in hit_map:
                t_hit, _ = hit_map[(col, row)]
                t_pre = max(0.0001, t_hit - 0.002)
                t_fade = min(0.95, t_hit + 0.018)
                t_reset_start = 0.94
                t_reset_end = 0.99
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                    f'fill="{t["ghost"]}" stroke="{t["ghost_stroke"]}" stroke-width="0.6"/>'
                )
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}">'
                    f'<animate attributeName="fill" '
                    f'keyTimes="0;{t_pre:.4f};{t_hit:.4f};{t_fade:.4f};{t_reset_start:.4f};{t_reset_end:.4f};1" '
                    f'values="{fill};{fill};{accent};{fill};{fill};{fill};{fill}" '
                    f'dur="{duration}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" '
                    f'keyTimes="0;{t_pre:.4f};{t_hit:.4f};{t_fade:.4f};{t_reset_start:.4f};{t_reset_end:.4f};1" '
                    f'values="1;1;1;0;0;1;1" '
                    f'dur="{duration}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                    f'fill="{fill}" opacity="{0.92 if lvl > 0 else 0.72}"/>'
                )

    # Bottom-right legend aligned cleanly to the grid's right edge (x0 + grid_w = 904)
    grid_right = x0 + grid_w  # 904
    legend_y = h - 24
    # Layout: "Less" (26w) + 8gap + 5 squares (5*9 + 4*4 = 61w) + 8gap + "More" (28w) = 131px total
    more_x = grid_right
    sq_start_x = grid_right - 32 - 61
    less_x = sq_start_x - 8
    legend_squares = "".join(
        f'<rect x="{sq_start_x + i * 13:.1f}" y="{legend_y}" width="9" height="9" rx="2" fill="{c}"/>'
        for i, c in enumerate(t["cells"])
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="Animated Contribution Arcade">
  <title>Contribution Arcade</title>
  <defs>
    <radialGradient id="arenaGlow-{theme_name}" cx="50%" cy="88%" r="48%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{0.09 if theme_name == 'dark' else 0.05}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <style>
      .sans {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif;
      }}
      .mono {{
        font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
      }}
    </style>
  </defs>

  <!-- Clean outer frame -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{t["outer_bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Subtle bottom arena glow -->
  <rect x="1" y="{hud_h}" width="{w - 2}" height="{h - hud_h - 1}" rx="11" fill="url(#arenaGlow-{theme_name})"/>

  <!-- Minimal top bar -->
  <path d="M1,12 A11,11 0 0 1 12,1 L{w - 12},1 A11,11 0 0 1 {w - 1},12 L{w - 1},{hud_h} L1,{hud_h} Z" fill="{t["hud_bg"]}"/>
  <line x1="1" y1="{hud_h}" x2="{w - 1}" y2="{hud_h}" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Sleek vector starfighter icon + clean title -->
  <g transform="translate(20, 12.5)" fill="none" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M9 1.5 L15.5 14 L9 11.2 L2.5 14 Z"/>
    <circle cx="9" cy="8.2" r="1" fill="{accent}" stroke="none"/>
  </g>
  <text x="45" y="25" class="sans" font-size="13" font-weight="600" fill="{t["text"]}" letter-spacing="-0.15">Contribution Arcade</text>

  <!-- Minimal right-side counters -->
  <text x="{w - 22}" y="25" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}"><tspan fill="{t["text"]}" font-weight="600">{total_contributions:,}</tspan> commits  ·  <tspan fill="{accent}" font-weight="600">{streak}d</tspan> streak</text>

  <!-- Twinkling starfield -->
  {"".join(stars_svg)}

  <!-- Contribution grid -->
  {"".join(cells_svg)}

  <!-- Laser bolts & impact bursts -->
  {"".join(lasers_svg)}
  {"".join(bursts_svg)}

  <!-- Gliding pixel-art starfighter -->
  <g transform="translate({w / 2:.1f} {ship_y:.1f})">
    <animateTransform
      attributeName="transform"
      type="translate"
      keyTimes="{';'.join(ship_kt)}"
      values="{';'.join(ship_vals)}"
      dur="{duration}s"
      repeatCount="indefinite"/>
    {render_pixel_ship(t, scale=2.2)}
  </g>

  <!-- Clean aligned bottom-right legend -->
  <text x="{less_x:.1f}" y="{h - 16}" text-anchor="end" class="mono" font-size="9.5" fill="{t["muted"]}">Less</text>
  {legend_squares}
  <text x="{more_x:.1f}" y="{h - 16}" text-anchor="end" class="mono" font-size="9.5" fill="{t["muted"]}">More</text>
</svg>
'''


def main() -> None:
    config = load_config()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    username = os.environ.get("GITHUB_USERNAME") or config.get("username", "")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    grid, total, streak = fetch_contributions(username, token)

    for theme_name in ("dark", "light"):
        svg = render_svg(config, grid, total, streak, theme_name)
        out = ASSETS_DIR / f"arcade-{theme_name}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
