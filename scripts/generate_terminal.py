#!/usr/bin/env python3
"""Generate dark & light animated Neofetch terminal SVGs for a GitHub profile README.

Reads profile.config.json from the repository root, optionally fetches live GitHub
stats when GITHUB_TOKEN / GITHUB_USERNAME are available, and optionally converts
assets/avatar.png into shaded ASCII art.
"""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile.config.json"
ASSETS_DIR = ROOT / "assets"

ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

# Built-in minimalist geometric bust / developer emblem portrait (26 lines x 28 chars).
DEFAULT_ASCII_ART = [
    "          .::---::.         ",
    "        .:==+*##*+=:.       ",
    "      .-+*#%@@@@@@%#*-.     ",
    "     .=*%@@@@@@@@@@@@%+.    ",
    "     :*%@@@@@@%%@@@@@@*:    ",
    "     :*@@@@%+::::+%@@@*:    ",
    "     :*@@@%=.    .=%@@*:    ",
    "     .+@@@+.  ::  .+@@+.    ",
    "      :+@@*: .==. :*@+:     ",
    "      .-#@%+:----:+%#-.     ",
    "       .-*%@%#**#%@%-.      ",
    "        ..-+%@@@@%+-..      ",
    "          .:=*##*=:.        ",
    "         ..::::::::..       ",
    "      ..-=+*######*+=-..    ",
    "    .-+*#%@@@@@@@@@@%#*-.   ",
    "   :+*%@@@@@@@**@@@@@@@%*+  ",
    "  :+%@@@@@@@%#==#%@@@@@@@%: ",
    "  =%@@@@@@@%+:--:+%@@@@@@@= ",
    " .#%@@@@@@%=.:==:.=%@@@@@@#.",
    " .#@@@@@@@+. .==. .+@@@@@@#.",
    " .#@@@@@@#:  .==.  :#@@@@@#.",
    " .#@@@@@@*:  .==.  :*@@@@@#.",
    "  +*#%@@@*:  .::.  :*@@@%#+ ",
    "   .:-=++:.        .:++=-:. ",
]

# Crisp minimal pixel-art wave/orbital alternative rendered with subtle dots.
THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#11161D",
        "border": "#21262D",
        "divider": "#1F2630",
        "text": "#E6EDF3",
        "muted": "#7D8590",
        "subtle": "#484F58",
        "dots": "#30363D",
        "accent": "#F5A623",
        "accent_soft": "#F5A623",
        "ascii_hi": "#F5A623",
        "ascii_mid": "#C9D1D9",
        "ascii_lo": "#484F58",
        "status": "#3FB950",
        "shadow": "rgba(0,0,0,0.45)",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "border": "#D0D7DE",
        "divider": "#E1E6EC",
        "text": "#1F2328",
        "muted": "#656D76",
        "subtle": "#8C959F",
        "dots": "#D0D7DE",
        "accent": "#B45309",
        "accent_soft": "#D97706",
        "ascii_hi": "#B45309",
        "ascii_mid": "#24292F",
        "ascii_lo": "#8C959F",
        "status": "#1A7F37",
        "shadow": "rgba(31,35,40,0.08)",
    },
}


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def fmt_num(value: int) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}k"
    return str(value)


def fetch_github_stats(username: str, token: str | None) -> dict[str, str]:
    """Fetch live public stats via GitHub REST + GraphQL APIs with clean fallback."""
    defaults = {
        "REPOS": "24",
        "STARS": "148",
        "FOLLOWERS": "86",
        "CONTRIBUTIONS": "642",
        "STREAK": "19",
        "COMMITS": "518",
    }
    if not username or username == "YOUR_USERNAME":
        return defaults

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-svg-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        req = urllib.request.Request(f"https://api.github.com/users/{username}", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            user = json.loads(resp.read().decode("utf-8"))
            defaults["REPOS"] = str(user.get("public_repos", defaults["REPOS"]))
            defaults["FOLLOWERS"] = fmt_num(int(user.get("followers", 0)))

        # Sum stars across first 100 public repos
        req_repos = urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
            headers=headers,
        )
        with urllib.request.urlopen(req_repos, timeout=15) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
            if isinstance(repos, list):
                total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
                defaults["STARS"] = fmt_num(total_stars)

        if token:
            query = """
            query($login: String!) {
              user(login: $login) {
                contributionsCollection {
                  totalCommitContributions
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
              }
            }
            """
            payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
            gql_req = urllib.request.Request(
                "https://api.github.com/graphql",
                data=payload,
                headers={**headers, "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(gql_req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                cc = data["data"]["user"]["contributionsCollection"]
                cal = cc["contributionCalendar"]
                defaults["CONTRIBUTIONS"] = fmt_num(int(cal["totalContributions"]))
                defaults["COMMITS"] = fmt_num(int(cc["totalCommitContributions"]))

                days = [d for w in cal["weeks"] for d in w["contributionDays"]]
                streak = 0
                for d in reversed(days):
                    if d["contributionCount"] > 0:
                        streak += 1
                    elif streak > 0:
                        break
                defaults["STREAK"] = str(streak)
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as exc:
        print(f"[terminal] Using fallback stats ({exc})", file=sys.stderr)

    return defaults


def image_to_ascii(image_path: Path, width: int = 28, height: int = 25) -> list[str] | None:
    """Convert an avatar image into shaded ASCII art if Pillow is installed."""
    if not image_path.exists():
        return None
    try:
        from PIL import Image, ImageEnhance
    except ImportError:
        return None

    img = Image.open(image_path).convert("L")
    img = ImageEnhance.Contrast(img).enhance(1.35)
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    pixels = list(img.getdata())

    # Subtle radial fade toward corners so portraits sit cleanly in dark/light cards
    lines: list[str] = []
    for y in range(height):
        row = []
        for x in range(width):
            nx = (x - (width - 1) / 2) / (width / 2)
            ny = (y - (height - 1) / 2) / (height / 2)
            dist = (nx * nx + ny * ny) ** 0.5
            raw = pixels[y * width + x]
            fade = max(0.0, 1.0 - max(0.0, dist - 0.72) * 2.4)
            val = raw * fade
            idx = int((val / 255.0) * (len(ASCII_CHARS) - 1))
            row.append(ASCII_CHARS[max(0, min(len(ASCII_CHARS) - 1, idx))])
        lines.append("".join(row))
    return lines


def interpolate(text: str, stats: dict[str, str]) -> str:
    out = text
    for k, v in stats.items():
        out = out.replace(f"{{{{{k}}}}}", v)
    return out


def format_leader_line(label: str, value: str, width: int = 72) -> tuple[str, str, str]:
    """Return (label_with_colon, dots, value) aligned to a crisp right edge."""
    left = f"{label}:"
    space_for_dots = width - len(left) - len(value) - 2
    if space_for_dots < 2:
        max_val = max(8, width - len(left) - 4)
        value = value[: max_val - 1] + "…"
        space_for_dots = max(2, width - len(left) - len(value) - 2)
    return left, "." * space_for_dots, value


def render_svg(config: dict, stats: dict[str, str], theme_name: str, ascii_lines: list[str]) -> str:
    t = THEMES[theme_name]
    accent = config.get("accent_color", t["accent"]) if theme_name == "dark" else config.get("accent_light", t["accent"])
    username = config.get("username", "YOUR_USERNAME")
    display_name = config.get("display_name", "Your Name")
    prompt_label = config.get("prompt_label", f"{username}@github")
    tagline = config.get("tagline", "Software Engineer")

    w, h = 980, 616
    left_center = 152
    divider_x = 304
    info_x = 336
    line_chars = 72

    # Build right-side neofetch rows with staggered animation delays
    rows_svg: list[str] = []
    y = 82
    step_idx = 0

    def next_delay() -> str:
        nonlocal step_idx
        d = 0.04 + step_idx * 0.018
        step_idx += 1
        return f"{d:.2f}s"

    # Header identity row — align horizontal rule to exact section column width
    header_rule = "─" * max(8, line_chars - len(prompt_label) - 1)
    rows_svg.append(
        f'<g class="row" style="animation-delay:{next_delay()}">'
        f'<text x="{info_x}" y="{y}" class="mono" font-size="11.5" xml:space="preserve">'
        f'<tspan fill="{accent}" font-size="13" font-weight="700">{html.escape(prompt_label)}</tspan>'
        f'<tspan fill="{t["divider"]}">  {header_rule}</tspan>'
        f'</text>'
        f'</g>'
    )
    y += 25

    for s_idx, section in enumerate(config.get("sections", [])):
        if s_idx > 0:
            y += 10
        title = section.get("title", "")
        title_rule = "─" * max(4, line_chars - len(title) - 3)
        rows_svg.append(
            f'<g class="row" style="animation-delay:{next_delay()}">'
            f'<text x="{info_x}" y="{y}" class="mono" font-size="11.5" font-weight="700" fill="{accent}" letter-spacing="0.4">'
            f'· {html.escape(title)} <tspan fill="{t["divider"]}" font-weight="400">{title_rule}</tspan>'
            f'</text>'
            f'</g>'
        )
        y += 18.5

        for label, raw_val in section.get("items", []):
            val = interpolate(str(raw_val), stats)
            left, dots, right = format_leader_line(str(label), val, width=line_chars)
            rows_svg.append(
                f'<g class="row" style="animation-delay:{next_delay()}">'
                f'<text x="{info_x}" y="{y:.1f}" class="mono" font-size="11.5" xml:space="preserve">'
                f'<tspan fill="{t["muted"]}" font-weight="600">{html.escape(left)}</tspan>'
                f'<tspan fill="{t["dots"]}"> {dots} </tspan>'
                f'<tspan fill="{t["text"]}">{html.escape(right)}</tspan>'
                f'</text>'
                f'</g>'
            )
            y += 15.8

    # Dynamic height with generous balanced bottom padding before prompt bar
    bar_y = max(560, int(y + 22))
    h = bar_y + 56

    # Build ASCII portrait lines centered vertically inside body (45..bar_y)
    ascii_svg: list[str] = []
    ascii_step = 13.6
    ascii_total_h = len(ascii_lines) * ascii_step
    body_center_y = (45 + bar_y - 68) / 2.0
    ascii_start_y = max(84.0, body_center_y - ascii_total_h / 2.0 + 14.0)
    mid_row = len(ascii_lines) / 2.0
    for i, line in enumerate(ascii_lines):
        # Soft vertical tint so core portrait reads crisp amber/ivory while edges fade
        dist = abs(i - mid_row) / max(1.0, mid_row)
        if i in (5, 6, 7, 8, 16, 17, 18):
            fill = t["ascii_hi"]
            opacity = "0.95"
        elif dist < 0.55:
            fill = t["ascii_mid"]
            opacity = "0.88"
        else:
            fill = t["ascii_lo"]
            opacity = "0.75"

        delay = 0.04 + i * 0.015
        ascii_svg.append(
            f'<text x="{left_center}" y="{ascii_start_y + i * ascii_step:.1f}" '
            f'text-anchor="middle" class="mono ascii" font-size="11" fill="{fill}" '
            f'opacity="{opacity}" xml:space="preserve" style="animation-delay:{delay:.2f}s">'
            f'{html.escape(line)}</text>'
        )

    # Bottom caption under ASCII portrait
    caption_y = int(bar_y - 76)
    cmd_text = f"neofetch --user {username}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(display_name)} — Developer Terminal Profile">
  <title>{html.escape(display_name)} — Terminal Profile</title>
  <defs>
    <radialGradient id="amberGlow-{theme_name}" cx="20%" cy="42%" r="48%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="headerBg-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["surface"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}"/>
    </linearGradient>
    <style>
      .mono {{
        font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
      }}
      .sans {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
      }}
      .row {{
        opacity: 0;
        animation: fadeSlide 0.35s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .ascii {{
        opacity: 0;
        animation: asciiFade 0.4s ease-out forwards;
      }}
      .cursor {{
        animation: blink 1.05s steps(2, start) infinite;
      }}
      .pulse {{
        animation: pulseGlow 2.4s ease-in-out infinite;
      }}
      @keyframes fadeSlide {{
        from {{ opacity: 0; transform: translateX(5px); }}
        to {{ opacity: 1; transform: translateX(0); }}
      }}
      @keyframes asciiFade {{
        from {{ opacity: 0; }}
        to {{ opacity: 0.92; }}
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes pulseGlow {{
        0%, 100% {{ opacity: 0.45; transform: scale(0.95); }}
        50% {{ opacity: 1; transform: scale(1.15); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .row, .ascii {{ opacity: 1 !important; animation: none !important; transform: none !important; }}
        .cursor, .pulse {{ animation: none !important; }}
      }}
    </style>
  </defs>

  <!-- Outer window -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Subtle top surface bar -->
  <path d="M1,14 A13,13 0 0 1 14,1 L{w - 14},1 A13,13 0 0 1 {w - 1},14 L{w - 1},44 L1,44 Z" fill="url(#headerBg-{theme_name})"/>
  <line x1="1" y1="44" x2="{w - 1}" y2="44" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Ambient warm spotlight behind ASCII column -->
  <rect x="1" y="45" width="{divider_x}" height="{bar_y - 45}" fill="url(#amberGlow-{theme_name})"/>

  <!-- macOS traffic lights -->
  <circle cx="24" cy="22" r="5.5" fill="#FF5F57"/>
  <circle cx="43" cy="22" r="5.5" fill="#FEBC2E"/>
  <circle cx="62" cy="22" r="5.5" fill="#28C840"/>

  <!-- Centered terminal title -->
  <text x="{w / 2}" y="26.5" text-anchor="middle" class="mono" font-size="11.5" fill="{t["muted"]}">{html.escape(prompt_label)} — zsh — {html.escape(cmd_text)}</text>

  <!-- Live status indicator -->
  <circle class="pulse" cx="{w - 64}" cy="22" r="3.5" fill="{t["status"]}" style="transform-origin:{w - 64}px 22px"/>
  <text x="{w - 54}" y="26" class="mono" font-size="10.5" font-weight="600" fill="{t["subtle"]}" letter-spacing="0.8">LIVE</text>

  <!-- Left column ASCII portrait -->
  {"".join(ascii_svg)}

  <!-- Identity caption below ASCII -->
  <text x="{left_center}" y="{caption_y}" text-anchor="middle" class="sans" font-size="17" font-weight="700" fill="{t["text"]}" letter-spacing="-0.2">{html.escape(display_name)}</text>
  <text x="{left_center}" y="{caption_y + 22}" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">{html.escape(tagline)}</text>
  <rect x="{left_center - 20}" y="{caption_y + 34}" width="40" height="2" rx="1" fill="{accent}"/>

  <!-- Hairline vertical column divider -->
  <line x1="{divider_x}" y1="68" x2="{divider_x}" y2="{bar_y - 24}" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Right column neofetch data -->
  {"".join(rows_svg)}

  <!-- Bottom command prompt bar -->
  <line x1="1" y1="{bar_y}" x2="{w - 1}" y2="{bar_y}" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="24" y="{bar_y + 32}" class="mono" font-size="11.5" xml:space="preserve"><tspan fill="{accent}" font-weight="700">❯</tspan><tspan fill="{t["muted"]}"> open </tspan><tspan fill="{t["text"]}">--featured --arcade</tspan><tspan fill="{t["subtle"]}">  // ready to collaborate</tspan></text>
  <rect class="cursor" x="394" y="{bar_y + 21}" width="7" height="13" rx="1" fill="{accent}"/>

  <!-- Bottom right corner badge -->
  <text x="{w - 24}" y="{bar_y + 32}" text-anchor="end" class="mono" font-size="10.5" fill="{t["subtle"]}" letter-spacing="0.5">UTF-8 · LF · {theme_name.upper()}</text>
</svg>
'''


def main() -> None:
    config = load_config()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    username = os.environ.get("GITHUB_USERNAME") or config.get("username", "")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    stats = fetch_github_stats(username, token)

    avatar_cfg = config.get("avatar_path", "")
    ascii_lines = None
    if avatar_cfg:
        ascii_lines = image_to_ascii(ROOT / avatar_cfg)
    if not ascii_lines:
        ascii_lines = DEFAULT_ASCII_ART

    for theme_name in ("dark", "light"):
        svg = render_svg(config, stats, theme_name, ascii_lines)
        out = ASSETS_DIR / f"terminal-{theme_name}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
