#!/usr/bin/env python3
"""Generate 4K-crisp dark & light animated Neofetch terminal SVGs.

Features a continuous HUMAN <-> ROBOT ASCII morph driven by a synchronized
glowing biometric scan-line clipPath wipe (pure SVG/CSS SMIL — zero JS,
runs natively inside GitHub READMEs on desktop and mobile).
"""

from __future__ import annotations

import html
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

ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

# 26 rows x 30 chars — pixel-aligned head, eyes, neck, and shoulders so the
# scan-line clipPath wipe morphs cleanly between HUMAN and ROBOT silhouettes.
HUMAN_ASCII = [
    "          .::----::.          ",
    "        .-=++++++++=-.        ",
    "      .=*#%@@@@@@@@%#*=.      ",
    "     :+%@@@@%####%@@@@%+:     ",
    "     *%@@@#+-::::-+#@@@%*     ",
    "    .%@@@*:        :*@@@%.    ",
    "    :%@@%: .==  ==. :%@@%:    ",
    "    :%@@%.  @@  @@  .%@@%:    ",
    "    .+@@%:   .::.   :%@@+.    ",
    "     :*@@*:  -==-  :*@@*:     ",
    "      :+@@#=.    .=#@@+:      ",
    "       .-+#@%#**#%@#+-.       ",
    "          .:=*##*=:.          ",
    "          .:######:.          ",
    "       .:-=+*####*+=-:.       ",
    "     .-=*#%@%#**#%@%#*=-.     ",
    "    :+%@@@@@#=--=#@@@@@%+:    ",
    "   =%@@@@@@@* :: *@@@@@@@%=   ",
    "  :#@@@@@@@@* :: *@@@@@@@@#:  ",
    "  *@@@@@@@@@*.::.*@@@@@@@@@*  ",
    "  #@@@@@@@@@= :: =@@@@@@@@@#  ",
    "  #@@@@@@@@@+ :: +@@@@@@@@@#  ",
    "  #@@@%#@@@@+ :: +@@@@#%@@@#  ",
    "  #@@@# #@@@+    +@@@# #@@@#  ",
    "  +###+ +###+    +###+ +###+  ",
    "  .....  ....    ....  .....  ",
]

ROBOT_ASCII = [
    "              ||              ",
    "          .===++===.          ",
    "       .-[##########]-.       ",
    "     .=[##==========##]=.     ",
    "     |[#|:          :|#]|     ",
    "    =[##| .--------. |##]=    ",
    "    |[##| |[<>][<>]| |##]|    ",
    "    |[##| |[**][**]| |##]|    ",
    "    =[##| '--------' |##]=    ",
    "     |[#|: |=||||=| :|#]|     ",
    "      =[##==------==##]=      ",
    "       '-[##==++==##]-'       ",
    "          '=[####]='          ",
    "          |=|====|=|          ",
    "       .--[===++===]--.       ",
    "     .=[##[==/**\\==]##]=.     ",
    "    |[####| [@@@@] |####]|    ",
    "   =[#####| |@**@| |#####]=   ",
    "  |[##|###| '----' |###|##]|  ",
    "  |[##|###|=------=|###|##]|  ",
    "  |[##|###|==[##]==|###|##]|  ",
    "  |[##|###|  [||]  |###|##]|  ",
    "  |[##|###|  [||]  |###|##]|  ",
    "  |###|###|  [||]  |###|###|  ",
    "  [===][==]  ====  [==][===]  ",
    "  -----'            '-------  ",
]

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#11161E",
        "border": "#21262D",
        "divider": "#1F2630",
        "text": "#E6EDF3",
        "muted": "#7D8590",
        "subtle": "#484F58",
        "dots": "#30363D",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "emerald": "#3FB950",
        "human_hi": "#F5A623",
        "human_mid": "#E6EDF3",
        "human_lo": "#6E7681",
        "robot_hi": "#38BDF8",
        "robot_mid": "#7DD3FC",
        "robot_core": "#F5A623",
        "robot_lo": "#3B556E",
        "status": "#3FB950",
        "chip_bg": "#151B24",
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
        "cyber": "#0284C7",
        "emerald": "#1A7F37",
        "human_hi": "#B45309",
        "human_mid": "#1F2328",
        "human_lo": "#8C959F",
        "robot_hi": "#0284C7",
        "robot_mid": "#0369A1",
        "robot_core": "#B45309",
        "robot_lo": "#64748B",
        "status": "#1A7F37",
        "chip_bg": "#F6F8FA",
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
        "REPOS": "57",
        "STARS": "0",
        "FOLLOWERS": "5",
        "CONTRIBUTIONS": "434",
        "STREAK": "1",
        "COMMITS": "374",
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


def render_portrait_layer(
    lines: list[str],
    cx: float,
    start_y: float,
    step_y: float,
    is_robot: bool,
    t: dict[str, str],
) -> str:
    parts: list[str] = []
    for i, line in enumerate(lines):
        if is_robot:
            if i in (0, 6, 7):
                fill = t["robot_hi"]
                cls = "mono visor-pulse" if i in (6, 7) else "mono"
            elif i in (15, 16, 17, 20):
                fill = t["robot_core"]
                cls = "mono core-pulse" if i in (16, 17) else "mono"
            elif 2 <= i <= 23:
                fill = t["robot_mid"]
                cls = "mono"
            else:
                fill = t["robot_lo"]
                cls = "mono"
        else:
            if i in (6, 7, 8, 9):
                fill = t["human_hi"]
                cls = "mono"
            elif 2 <= i <= 22:
                fill = t["human_mid"]
                cls = "mono"
            else:
                fill = t["human_lo"]
                cls = "mono"

        parts.append(
            f'<text x="{cx}" y="{start_y + i * step_y:.1f}" '
            f'text-anchor="middle" class="{cls}" font-size="11.2" '
            f'fill="{fill}" xml:space="preserve">{html.escape(line)}</text>'
        )
    return "".join(parts)


def render_ambient_particles(cx: float, top_y: float, bot_y: float, theme_name: str, t: dict[str, str]) -> str:
    """Tiny minimalist binary/glyph micro-ticks floating softly along portrait margins."""
    rng = random.Random(77)
    glyphs = ["0", "1", "+", "·", ":", "▪"]
    items: list[str] = []
    for _ in range(18):
        side = rng.choice([-1, 1])
        px = cx + side * rng.uniform(106, 134)
        py = rng.uniform(top_y + 20, bot_y - 20)
        g = rng.choice(glyphs)
        dur = rng.uniform(2.8, 5.8)
        beg = rng.uniform(0.0, 4.0)
        col = rng.choice([t["accent"], t["cyber"], t["subtle"]])
        op = "0.42" if theme_name == "dark" else "0.30"
        items.append(
            f'<text x="{px:.1f}" y="{py:.1f}" text-anchor="middle" class="mono" '
            f'font-size="9.5" fill="{col}" opacity="0">'
            f'{g}'
            f'<animate attributeName="opacity" values="0;{op};0" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 4;0 -10" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'</text>'
        )
    return "".join(items)


def render_svg(config: dict, stats: dict[str, str], theme_name: str) -> str:
    t = THEMES[theme_name]
    accent = config.get("accent_color", t["accent"]) if theme_name == "dark" else config.get("accent_light", t["accent"])
    username = config.get("username", "SreeshanthReddy46")
    display_name = config.get("display_name", "Sreeshanth Reddy")
    prompt_label = config.get("prompt_label", f"{username}@github")
    tagline = config.get("tagline", "AI Developer & UI/UX Engineer")

    # Logical viewBox = 980 x dynamic h; physical width/height = 2x for razor-sharp 4K Retina rendering
    w = 980
    left_center = 156
    divider_x = 312
    info_x = 342
    line_chars = 71

    # Right-side neofetch rows
    rows_svg: list[str] = []
    y = 84
    step_idx = 0

    def next_delay() -> str:
        nonlocal step_idx
        d = 0.04 + step_idx * 0.016
        step_idx += 1
        return f"{d:.2f}s"

    header_rule = "─" * max(8, line_chars - len(prompt_label) - 1)
    rows_svg.append(
        f'<g class="row" style="animation-delay:{next_delay()}">'
        f'<text x="{info_x}" y="{y}" class="mono" font-size="11.5" xml:space="preserve">'
        f'<tspan fill="{accent}" font-size="13" font-weight="700">{html.escape(prompt_label)}</tspan>'
        f'<tspan fill="{t["divider"]}">  {header_rule}</tspan>'
        f'</text>'
        f'</g>'
    )
    y += 26

    for s_idx, section in enumerate(config.get("sections", [])):
        if s_idx > 0:
            y += 11
        title = section.get("title", "")
        title_rule = "─" * max(4, line_chars - len(title) - 3)
        rows_svg.append(
            f'<g class="row" style="animation-delay:{next_delay()}">'
            f'<text x="{info_x}" y="{y}" class="mono" font-size="11.5" font-weight="700" fill="{accent}" letter-spacing="0.4">'
            f'· {html.escape(title)} <tspan fill="{t["divider"]}" font-weight="400">{title_rule}</tspan>'
            f'</text>'
            f'</g>'
        )
        y += 19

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
            y += 16.5

    bar_y = max(576, int(y + 24))
    h = bar_y + 58

    # Portrait box geometry inside left column (centered vertically above caption)
    portrait_top = 86.0
    ascii_step = 13.8
    ascii_h = len(HUMAN_ASCII) * ascii_step  # ~358.8px
    portrait_bot = portrait_top + ascii_h     # ~444.8px
    clip_pad = 14.0
    clip_x = 18.0
    clip_w = 276.0
    clip_y0 = portrait_top - clip_pad         # 72
    clip_h_full = ascii_h + clip_pad * 2      # ~387
    clip_y1 = clip_y0 + clip_h_full           # ~459

    # Synchronized 10s Morph Timeline (SMIL pure SVG — runs seamlessly forever on GitHub!)
    # 0.00 - 0.34: HUMAN held crisp
    # 0.34 - 0.50: Scanner sweeps TOP -> BOTTOM, revealing ROBOT above the beam
    # 0.50 - 0.84: ROBOT held crisp (visor & chest core pulse)
    # 0.84 - 1.00: Scanner sweeps BOTTOM -> TOP, restoring HUMAN beneath the beam
    dur = "10s"
    kt = "0;0.34;0.50;0.84;1"

    # Human visible area: shrinks from top as beam goes down, grows from bottom as beam goes up
    # Represented as rect(y=beam_y, height=clip_y1-beam_y)
    human_clip_y_vals = f"{clip_y0:.1f};{clip_y0:.1f};{clip_y1:.1f};{clip_y1:.1f};{clip_y0:.1f}"
    human_clip_h_vals = f"{clip_h_full:.1f};{clip_h_full:.1f};0;0;{clip_h_full:.1f}"

    # Robot visible area: grows from top as beam goes down, shrinks from bottom as beam goes up
    # Represented as rect(y=clip_y0, height=beam_y-clip_y0)
    robot_clip_h_vals = f"0;0;{clip_h_full:.1f};{clip_h_full:.1f};0"

    # Laser beam position & opacity (brightest strictly during the two sweep windows)
    beam_kt = "0;0.33;0.34;0.50;0.51;0.83;0.84;0.995;1"
    beam_y_vals = f"{clip_y0:.1f};{clip_y0:.1f};{clip_y0:.1f};{clip_y1:.1f};{clip_y1:.1f};{clip_y1:.1f};{clip_y1:.1f};{clip_y0:.1f};{clip_y0:.1f}"
    beam_op_vals = "0;0;1;1;0;0;1;1;0"

    # Ambient radial aura color-crossfade (amber in HUMAN mode <-> cyan in ROBOT mode)
    human_glow_op = "1;1;0.1;0.1;1"
    robot_glow_op = "0;0;1;1;0"

    # Synced Mode Pill crossfade (HUMAN <-> ROBOT)
    pill_kt = "0;0.36;0.44;0.86;0.94;1"
    human_pill_op = "1;1;0;0;1;1"
    robot_pill_op = "0;0;1;1;0;0"

    caption_y = int(bar_y - 78)
    pill_y = int(bar_y - 116)
    cmd_text = f"neofetch --morph human⇄robot --user {username}"

    # Subtle 4-corner frame reticles around ASCII hologram stage
    ret_top = int(clip_y0 - 4)
    ret_bot = int(clip_y1 + 2)
    ret_l = 28
    ret_r = 284
    reticles = (
        f'<path d="M{ret_l},{ret_top + 12} L{ret_l},{ret_top} L{ret_l + 12},{ret_top}" stroke="{t["subtle"]}" stroke-width="1" opacity="0.6" fill="none"/>'
        f'<path d="M{ret_r - 12},{ret_top} L{ret_r},{ret_top} L{ret_r},{ret_top + 12}" stroke="{t["subtle"]}" stroke-width="1" opacity="0.6" fill="none"/>'
        f'<path d="M{ret_l},{ret_bot - 12} L{ret_l},{ret_bot} L{ret_l + 12},{ret_bot}" stroke="{t["subtle"]}" stroke-width="1" opacity="0.6" fill="none"/>'
        f'<path d="M{ret_r - 12},{ret_bot} L{ret_r},{ret_bot} L{ret_r},{ret_bot - 12}" stroke="{t["subtle"]}" stroke-width="1" opacity="0.6" fill="none"/>'
    )

    human_layer = render_portrait_layer(HUMAN_ASCII, left_center, portrait_top, ascii_step, False, t)
    robot_layer = render_portrait_layer(ROBOT_ASCII, left_center, portrait_top, ascii_step, True, t)
    particles = render_ambient_particles(left_center, clip_y0, clip_y1, theme_name, t)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(display_name)} — Animated Human/Robot Terminal Profile">
  <title>{html.escape(display_name)} — Terminal Profile (Human ⇄ Robot Morph)</title>
  <defs>
    <radialGradient id="humanGlow-{theme_name}" cx="50%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{0.14 if theme_name == 'dark' else 0.08}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="robotGlow-{theme_name}" cx="50%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="{0.18 if theme_name == 'dark' else 0.09}"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beamGrad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t['cyber']}" stop-opacity="0.95"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="78%" stop-color="{accent}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beamTrail-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0.22"/>
    </linearGradient>
    <linearGradient id="headerBg-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['surface']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="dividerPulse-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="topShimmer-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </linearGradient>
    <filter id="beamBlur-{theme_name}" x="-15%" y="-200%" width="130%" height="500%">
      <feGaussianBlur stdDeviation="3.2"/>
    </filter>
    <filter id="softGlow-{theme_name}" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.4" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <!-- Synchronized clip-path scan wipe for HUMAN <-> ROBOT transformation -->
    <clipPath id="humanClip-{theme_name}">
      <rect x="{clip_x}" y="{clip_y0:.1f}" width="{clip_w}" height="{clip_h_full:.1f}">
        <animate attributeName="y" keyTimes="{kt}" values="{human_clip_y_vals}" dur="{dur}" repeatCount="indefinite"/>
        <animate attributeName="height" keyTimes="{kt}" values="{human_clip_h_vals}" dur="{dur}" repeatCount="indefinite"/>
      </rect>
    </clipPath>
    <clipPath id="robotClip-{theme_name}">
      <rect x="{clip_x}" y="{clip_y0:.1f}" width="{clip_w}" height="0">
        <animate attributeName="height" keyTimes="{kt}" values="{robot_clip_h_vals}" dur="{dur}" repeatCount="indefinite"/>
      </rect>
    </clipPath>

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
      .cursor {{
        animation: blink 1.05s steps(2, start) infinite;
      }}
      .pulse {{
        animation: pulseGlow 2.2s ease-in-out infinite;
      }}
      .visor-pulse {{
        animation: visorGlow 1.6s ease-in-out infinite;
      }}
      .core-pulse {{
        animation: coreGlow 2.0s ease-in-out infinite;
      }}
      @keyframes fadeSlide {{
        from {{ opacity: 0; transform: translateX(5px); }}
        to {{ opacity: 1; transform: translateX(0); }}
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes pulseGlow {{
        0%, 100% {{ opacity: 0.5; transform: scale(0.95); }}
        50% {{ opacity: 1; transform: scale(1.18); }}
      }}
      @keyframes visorGlow {{
        0%, 100% {{ opacity: 0.85; }}
        50% {{ opacity: 1; }}
      }}
      @keyframes coreGlow {{
        0%, 100% {{ opacity: 0.78; }}
        50% {{ opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .row {{ opacity: 1 !important; animation: none !important; transform: none !important; }}
        .cursor, .pulse, .visor-pulse, .core-pulse {{ animation: none !important; }}
      }}
    </style>
  </defs>

  <!-- Outer window (2x physical dimensions for razor-sharp 4K display) -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Subtle top surface bar -->
  <path d="M1,14 A13,13 0 0 1 14,1 L{w - 14},1 A13,13 0 0 1 {w - 1},14 L{w - 1},44 L1,44 Z" fill="url(#headerBg-{theme_name})"/>
  <line x1="1" y1="44" x2="{w - 1}" y2="44" stroke="{t['divider']}" stroke-width="1"/>

  <!-- Traveling sleek amber/cyan light pulse across top header bar -->
  <rect x="0" y="43.2" width="190" height="1.6" fill="url(#topShimmer-{theme_name})">
    <animate attributeName="x" values="-200;{w + 40}" dur="5.2s" repeatCount="indefinite"/>
  </rect>

  <!-- Ambient morphing hologram spotlight behind ASCII portrait -->
  <rect x="1" y="45" width="{divider_x}" height="{bar_y - 45}" fill="url(#humanGlow-{theme_name})">
    <animate attributeName="opacity" keyTimes="{kt}" values="{human_glow_op}" dur="{dur}" repeatCount="indefinite"/>
  </rect>
  <rect x="1" y="45" width="{divider_x}" height="{bar_y - 45}" fill="url(#robotGlow-{theme_name})">
    <animate attributeName="opacity" keyTimes="{kt}" values="{robot_glow_op}" dur="{dur}" repeatCount="indefinite"/>
  </rect>

  <!-- macOS traffic lights -->
  <circle cx="24" cy="22" r="5.5" fill="#FF5F57"/>
  <circle cx="43" cy="22" r="5.5" fill="#FEBC2E"/>
  <circle cx="62" cy="22" r="5.5" fill="#28C840"/>

  <!-- Centered terminal title -->
  <text x="{w / 2}" y="26.5" text-anchor="middle" class="mono" font-size="11.5" fill="{t['muted']}">{html.escape(prompt_label)} — zsh — {html.escape(cmd_text)}</text>

  <!-- Live radar pulse status indicator -->
  <circle cx="{w - 64}" cy="22" r="3.5" fill="none" stroke="{t['status']}" stroke-width="1.2">
    <animate attributeName="r" values="3.5;9.5" dur="2.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.75;0" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <circle class="pulse" cx="{w - 64}" cy="22" r="3.5" fill="{t['status']}" style="transform-origin:{w - 64}px 22px"/>
  <text x="{w - 54}" y="26" class="mono" font-size="10.5" font-weight="600" fill="{t['subtle']}" letter-spacing="0.8">LIVE</text>

  <!-- Reticle brackets framing the morph hologram stage -->
  {reticles}

  <!-- Subtle drifting ambient binary particles -->
  {particles}

  <!-- HUMAN ASCII Layer (revealed by dynamic clip-path) -->
  <g clip-path="url(#humanClip-{theme_name})">
    {human_layer}
  </g>

  <!-- ROBOT ASCII Layer (revealed by dynamic clip-path with crisp subtle glow) -->
  <g clip-path="url(#robotClip-{theme_name})" filter="url(#softGlow-{theme_name})">
    {robot_layer}
  </g>

  <!-- Synchronized Biometric Laser Scan Beam sweeping during morph -->
  <g opacity="0">
    <animate attributeName="opacity" keyTimes="{beam_kt}" values="{beam_op_vals}" dur="{dur}" repeatCount="indefinite"/>
    <g transform="translate(0 {clip_y0:.1f})">
      <animateTransform attributeName="transform" type="translate" keyTimes="{beam_kt}"
        values="{';'.join(f'0 {v}' for v in beam_y_vals.split(';'))}"
        dur="{dur}" repeatCount="indefinite"/>
      <!-- Soft trailing scan veil -->
      <rect x="26" y="-26" width="260" height="26" fill="url(#beamTrail-{theme_name})"/>
      <!-- Glowing halo beam -->
      <rect x="24" y="-3" width="264" height="6" rx="3" fill="url(#beamGrad-{theme_name})" filter="url(#beamBlur-{theme_name})"/>
      <!-- Razor-sharp bright scan core -->
      <rect x="24" y="-1.1" width="264" height="2.2" rx="1.1" fill="url(#beamGrad-{theme_name})"/>
      <!-- Side scanner node diamonds -->
      <polygon points="24,0 28,-4 32,0 28,4" fill="{t['cyber']}"/>
      <polygon points="288,0 284,-4 280,0 284,4" fill="{accent}"/>
    </g>
  </g>

  <!-- Synchronized HUMAN / ROBOT Live Mode Chip -->
  <g transform="translate({left_center} {pill_y})">
    <rect x="-86" y="-12" width="172" height="22" rx="11" fill="{t['chip_bg']}" stroke="{t['border']}" stroke-width="1"/>
    <g opacity="1">
      <animate attributeName="opacity" keyTimes="{pill_kt}" values="{human_pill_op}" dur="{dur}" repeatCount="indefinite"/>
      <circle cx="-68" cy="-1" r="3" fill="{accent}"/>
      <text x="6" y="2.8" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{accent}" letter-spacing="0.9">HUMAN · BUILDER</text>
    </g>
    <g opacity="0">
      <animate attributeName="opacity" keyTimes="{pill_kt}" values="{robot_pill_op}" dur="{dur}" repeatCount="indefinite"/>
      <circle cx="-68" cy="-1" r="3" fill="{t['cyber']}"/>
      <text x="6" y="2.8" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{t['cyber']}" letter-spacing="0.9">ROBOT · AI CORE</text>
    </g>
  </g>

  <!-- Identity caption below ASCII stage -->
  <text x="{left_center}" y="{caption_y}" text-anchor="middle" class="sans" font-size="17" font-weight="700" fill="{t['text']}" letter-spacing="-0.2">{html.escape(display_name)}</text>
  <text x="{left_center}" y="{caption_y + 22}" text-anchor="middle" class="mono" font-size="11" fill="{t['muted']}">{html.escape(tagline)}</text>
  <rect x="{left_center - 22}" y="{caption_y + 34}" width="44" height="2" rx="1" fill="{accent}">
    <animate attributeName="fill" keyTimes="{kt}" values="{accent};{accent};{t['cyber']};{t['cyber']};{accent}" dur="{dur}" repeatCount="indefinite"/>
  </rect>

  <!-- Vertical column divider + animated traveling data pulse -->
  <line x1="{divider_x}" y1="68" x2="{divider_x}" y2="{bar_y - 24}" stroke="{t['divider']}" stroke-width="1"/>
  <rect x="{divider_x - 0.8}" y="68" width="1.6" height="86" fill="url(#dividerPulse-{theme_name})">
    <animate attributeName="y" values="68;{bar_y - 108};68" dur="6.4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.95;0.95;0" dur="6.4s" repeatCount="indefinite"/>
  </rect>

  <!-- Right column neofetch data -->
  {"".join(rows_svg)}

  <!-- Bottom command prompt bar -->
  <line x1="1" y1="{bar_y}" x2="{w - 1}" y2="{bar_y}" stroke="{t['divider']}" stroke-width="1"/>
  <rect x="0" y="{bar_y - 0.7}" width="170" height="1.4" fill="url(#topShimmer-{theme_name})">
    <animate attributeName="x" values="{w + 20};-180" dur="6.8s" repeatCount="indefinite"/>
  </rect>
  <text x="24" y="{bar_y + 33}" class="mono" font-size="11.5" xml:space="preserve"><tspan fill="{accent}" font-weight="700">❯</tspan><tspan fill="{t['muted']}"> morph </tspan><tspan fill="{t['text']}">--human --robot --4k</tspan><tspan fill="{t['subtle']}">  // building intelligent interfaces</tspan></text>
  <rect class="cursor" x="480" y="{bar_y + 22}" width="7" height="13" rx="1" fill="{accent}"/>

  <!-- Bottom right corner badge -->
  <text x="{w - 24}" y="{bar_y + 33}" text-anchor="end" class="mono" font-size="10.5" fill="{t['subtle']}" letter-spacing="0.5">SVG 4K · UTF-8 · {theme_name.upper()}</text>
</svg>
'''


def main() -> None:
    config = load_config()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    username = os.environ.get("GITHUB_USERNAME") or config.get("username", "")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    stats = fetch_github_stats(username, token)

    for theme_name in ("dark", "light"):
        svg = render_svg(config, stats, theme_name)
        out = ASSETS_DIR / f"terminal-{theme_name}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
