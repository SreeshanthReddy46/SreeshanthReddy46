#!/usr/bin/env python3
"""Generate hero ASCII banner (gap-free), floating animated platform logos SVG,
and animated Portfolio/Email social icons in both dark and light themes.
"""

from __future__ import annotations

import base64
import html
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
LOGOS_DIR = ASSETS_DIR / "logos"
ICONS_DIR = ASSETS_DIR / "icons"

# Exact verbatim "HELLO, NICE TO MEET YOU" ASCII block from Anmol-Baranwal/Cool-GIFs-For-GitHub
HELLO_ASCII = [
    "████████████████████████████████████████████████████████████  ██╗  ██╗███████╗██╗     ██╗      ██████╗",
    "████████████████████████████████████████████████████████████  ██║  ██║██╔════╝██║     ██║     ██╔═══██╗",
    "███████████████████████████████████`.        ╙██████████████  ███████║█████╗  ██║     ██║     ██║   ██║",
    "████████████████████████████████▀  ¿▓▓▓▓▓▓▓▓▄/ \"████████████  ██╔══██║██╔══╝  ██║     ██║     ██║   ██║",
    "██████████████████████████████▀.  ▓▓▓▓▓▓▓▓▓▓▓▓   ▐██████████  ██║  ██║███████╗███████╗███████╗╚██████╔╝▄█╗",
    "██████████████████████████████ `  ▓▓▓▓▓▓▓▓▓▓▓▓  ` ██████████  ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝",
    "██████████████████████████████ `  ▓▓▓▓▓▓▓▓▓▓▓▓   ▄██████████",
    "▀██████████████████████████████▌  ▀▀▓▓▓▓▓▓▓▌╓╖. ████████████  ███╗   ██╗██╗ ██████╗███████╗  ████████╗ ██████╗",
    "█▄▀██████████████████████████████▄ ╩╦╙▀▀▀▀▀ ╣`,█████████████  ████╗  ██║██║██╔════╝██╔════╝  ╚══██╔══╝██╔═══██╗",
    "▄▀█▄╙█████████████████████▀▀▀▀█████▄▄ .... ,▄███████▀███████  ██╔██╗ ██║██║██║     █████╗       ██║   ██║   ██║",
    "██▄▀█▄╙█████████████████▀  ╪╢%╦══~╓,└ ╚▒▒▒ ╙▀|,╓╓═╤H   ▀████  ██║╚██╗██║██║██║     ██╔══╝       ██║   ██║   ██║",
    "█▀▀▀-▀█▌▄▀█████████████   ║▒▒▒▒▒▒▒▒▒▒╢╦ ╘ -╣▒▒▒▒▒▒▒▒▒╢╕   ▀█  ██║ ╚████║██║╚██████╗███████╗     ██║   ╚██████╔╝",
    "██▄▀██└║▄▄▄████████████▄          ═╕╕╕╕╕═╕═══════       ▄▄▄▄  ╚═╝  ╚═══╝╚═╝ ╚═════╝╚══════╝     ╚═╝    ╚═════╝",
    "████▄▀█▌║███  ████████▌         ╕   ╩▒▒▒▒▒▒▒▒▒Ñ          ███",
    "██████▌Ö▓▌   ▀██████████`╔▒▒╣ █ ▒▒m   ╚▒╢▒▒▒╩ -╣▒ ▌ ▒▒▒ ████  ███╗   ███╗███████╗███████╗████████╗  ██╗   ██╗ ██████╗ ██╗   ██╗",
    "████ -\"\" ∞╙,▀.╙▀███████╜ ▒▒▒ ▄█ Ñ   -   S.  ═▒▒▒▒ █ ║▒▒╕└███  ████╗ ████║██╔════╝██╔════╝╚══██╔══╝  ╚██╗ ██╔╝██╔═══██╗██║   ██║",
    "████████▄ -«   ∞▄.▀\",╓═     ╒██   ═╣▒▒ `Ñ╛        █▌ ▒▒▒ ███  ██╔████╔██║█████╗  █████╗     ██║      ╚████╔╝ ██║   ██║██║   ██║",
    "█████████▌ º     ╤╣▒╣╩^\",▄▄███▀  ▒▒╣\"     ''''''' ▀▀     `██  ██║╚██╔╝██║██╔══╝  ██╔══╝     ██║       ╚██╔╝  ██║   ██║██║   ██║",
    "█████████  ▌       ▄▄████████─         ---------    L'▒▒▒ ██  ██║ ╚═╝ ██║███████╗███████╗   ██║        ██║   ╚██████╔╝╚██████╔╝",
    "▀▀▀▀▀▀▀▀▀▀▀▀▀-     ▀▀▀▀▀▀▀▀▀▀       '╧╧╧╧╧╧╧╧╧`     ╚ ╧╧╧- ▀  ╚═╝     ╚═╝╚══════╝╚══════╝   ╚═╝        ╚═╝    ╚═════╝  ╚═════╝",
]

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#131922",
        "border": "#21262D",
        "text": "#E6EDF3",
        "muted": "#7D8590",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "emerald": "#3FB950",
        "tile_bg": "#161B22",
        "tile_border": "#2B333E",
        "dot": "#30363D",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "border": "#D0D7DE",
        "text": "#1F2328",
        "muted": "#656D76",
        "accent": "#B45309",
        "cyber": "#0284C7",
        "emerald": "#1A7F37",
        "tile_bg": "#FFFFFF",
        "tile_border": "#D0D7DE",
        "dot": "#D0D7DE",
    },
}

LOGO_ORDER = [
    ("python", "Python"),
    ("js", "JavaScript"),
    ("react", "React"),
    ("node", "Node.js"),
    ("html5", "HTML5"),
    ("css3", "CSS3"),
    ("git", "Git"),
    ("github", "GitHub"),
    ("vscode", "VS Code"),
    ("c", "C"),
]


def render_hello_ascii(theme_name: str) -> str:
    """Render gap-free HELLO, NICE TO MEET YOU ASCII art as a 4K crisp SVG."""
    t = THEMES[theme_name]
    w, h = 980, 250
    font_size = 11.4
    # Exact slight overlap so full-block '█' glyphs weld with ZERO horizontal hairlines
    row_step = 10.2
    start_y = 33.0
    text_rows = []
    for i, line in enumerate(HELLO_ASCII):
        # Soft visual split: developer silhouette on left, subtle accent tint on greeting rows
        y = start_y + i * row_step
        left = line[:61]
        right = line[61:]
        right_color = t["text"]
        if i <= 5:
            right_color = t["accent"]
        elif 7 <= i <= 12:
            right_color = t["text"]
        elif i >= 14:
            right_color = t["cyber"]

        text_rows.append(
            f'<text x="38" y="{y:.1f}" class="ascii" font-size="{font_size}" xml:space="preserve">'
            f'<tspan fill="{t["text"]}" opacity="0.92">{html.escape(left)}</tspan>'
            f'<tspan fill="{right_color}" opacity="0.98">{html.escape(right)}</tspan>'
            f'</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="Hello, Nice to Meet You">
  <defs>
    <linearGradient id="asciiSheen-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{t['accent']}" stop-opacity="0.10"/>
      <stop offset="55%" stop-color="{t['cyber']}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="asciiCard-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/>
    </clipPath>
    <style>
      .ascii {{
        font-family: "DejaVu Sans Mono", "Liberation Mono", "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
        letter-spacing: 0px;
      }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>

  <g clip-path="url(#asciiCard-{theme_name})">
    {"".join(text_rows)}
    <!-- Subtle sweeping ambient sheen -->
    <rect x="-240" y="0" width="220" height="{h}" fill="url(#asciiSheen-{theme_name})">
      <animate attributeName="x" values="-240;{w + 60}" dur="7.5s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
'''


def render_floating_platforms(theme_name: str) -> str:
    """Render 10 real tech logos drifting smoothly along randomized looping paths."""
    t = THEMES[theme_name]
    w, h = 980, 210
    rng = random.Random(2026)

    # Pre-encode all 10 PNGs cleanly
    b64_map: dict[str, str] = {}
    for slug, _label in LOGO_ORDER:
        p = LOGOS_DIR / f"{slug}.png"
        b64_map[slug] = base64.b64encode(p.read_bytes()).decode("ascii")

    # Ambient micro-nodes softly drifting in background for depth
    dots = []
    for _ in range(28):
        dx = rng.uniform(24, w - 24)
        dy = rng.uniform(22, h - 22)
        dr = rng.choice([1.0, 1.3, 1.7])
        col = rng.choice([t["accent"], t["cyber"], t["dot"]])
        op = "0.28" if theme_name == "dark" else "0.22"
        dur = rng.uniform(3.2, 6.8)
        beg = rng.uniform(0, 4.0)
        dots.append(
            f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{dr}" fill="{col}" opacity="{op}">'
            f'<animate attributeName="opacity" values="0.06;{op};0.06" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Each logo roams smoothly around its zone with distinct prime-ish durations so
    # relative positions shift continuously and look organically random without leaving the frame
    durations = [13.0, 17.0, 14.5, 19.0, 15.5, 21.0, 16.0, 23.0, 18.0, 20.0]
    tile_sz = 52
    img_sz = 34
    logos_svg = []

    cols = 5
    cell_w = (w - 110) / cols
    for idx, (slug, label) in enumerate(LOGO_ORDER):
        row = idx // cols
        col = idx % cols
        base_x = 92 + col * cell_w + cell_w * 0.35 + rng.uniform(-20, 20)
        base_y = 60 + row * 86 + rng.uniform(-14, 14)

        # Build smooth closed 5-waypoint roaming loop inside safe canvas bounds
        pts = [(base_x, base_y)]
        for _ in range(4):
            wx = max(48.0, min(w - 48.0, base_x + rng.uniform(-85, 85)))
            wy = max(42.0, min(h - 42.0, base_y + rng.uniform(-34, 34)))
            pts.append((wx, wy))
        pts.append((base_x, base_y))

        dur = durations[idx]
        beg = -rng.uniform(0, dur)
        rot_amp = rng.choice([-7, -5, 5, 7])
        scale_a = rng.uniform(0.95, 1.00)
        scale_b = rng.uniform(1.03, 1.09)
        path_vals = ";".join(f"{x:.1f} {y:.1f}" for x, y in pts)

        # Give dark GitHub logo a brighter subtle ring on dark mode so it pops cleanly
        stroke = t["accent"] if slug in ("python", "js", "html5") else (t["cyber"] if slug in ("react", "css3", "vscode") else t["tile_border"])
        stroke_op = "0.42" if slug not in ("github", "c", "node", "git") else "0.65"

        # Subtle floating tile backing (keeps dark GitHub logo legible on dark theme)
        logo_filter = ' filter="url(#ghInvert)"' if (slug == "github" and theme_name == "dark") else ""

        logos_svg.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{path_vals}" dur="{dur:.1f}s" begin="{beg:.1f}s" '
            f'calcMode="spline" keySplines="{";".join(["0.42 0 0.58 1"] * 5)}" '
            f'repeatCount="indefinite"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="{-rot_amp};{rot_amp};{-rot_amp}" dur="{dur * 0.65:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<rect x="{-tile_sz/2:.1f}" y="{-tile_sz/2:.1f}" width="{tile_sz}" height="{tile_sz}" rx="12" '
            f'fill="{t["tile_bg"]}" stroke="{stroke}" stroke-opacity="{stroke_op}" stroke-width="1"/>'
            f'<image x="{-img_sz/2:.1f}" y="{-img_sz/2:.1f}" width="{img_sz}" height="{img_sz}" '
            f'href="data:image/png;base64,{b64_map[slug]}" preserveAspectRatio="xMidYMid meet"{logo_filter}>'
            f'<animateTransform attributeName="transform" type="scale" values="{scale_a:.2f};{scale_b:.2f};{scale_a:.2f}" dur="{dur * 0.45:.1f}s" repeatCount="indefinite"/>'
            f'</image>'
            f'<title>{html.escape(label)}</title>'
            f'</g>'
            f'</g>'
        )

    # Subtle ambient wave line behind roaming logos
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="Floating Tech Stack Logos">
  <defs>
    <radialGradient id="stageGlowA-{theme_name}" cx="24%" cy="50%" r="42%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{0.08 if theme_name == 'dark' else 0.04}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="stageGlowB-{theme_name}" cx="78%" cy="50%" r="42%">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="{0.09 if theme_name == 'dark' else 0.04}"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </radialGradient>
    <filter id="ghInvert">
      <feColorMatrix type="matrix" values="-1 0 0 0 0.92  0 -1 0 0 0.94  0 0 -1 0 0.96  0 0 0 1 0"/>
    </filter>
    <clipPath id="stageClip-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/>
    </clipPath>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>

  <g clip-path="url(#stageClip-{theme_name})">
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#stageGlowA-{theme_name})"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#stageGlowB-{theme_name})"/>
    <path d="M0,{h/2:.0f} Q245,{h/2 - 42:.0f} 490,{h/2:.0f} T980,{h/2:.0f}" fill="none" stroke="{t['dot']}" stroke-width="0.9" opacity="0.45" stroke-dasharray="4 6"/>
    {"".join(dots)}
    {"".join(logos_svg)}
  </g>
</svg>
'''


def render_animated_social_portfolio(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="52" height="52" viewBox="0 0 26 26" role="img" aria-label="Portfolio">
  <circle cx="13" cy="13" r="10" fill="none" stroke="{t['accent']}" stroke-width="1.7"/>
  <line x1="3" y1="13" x2="23" y2="13" stroke="{t['accent']}" stroke-width="1.4" opacity="0.85"/>
  <ellipse cx="13" cy="13" rx="4.5" ry="10" fill="none" stroke="{t['cyber']}" stroke-width="1.5">
    <animate attributeName="rx" values="1.5;9;1.5" dur="3.4s" repeatCount="indefinite"/>
  </ellipse>
  <circle cx="13" cy="3" r="1.8" fill="{t['cyber']}">
    <animateTransform attributeName="transform" type="rotate" values="0 13 13;360 13 13" dur="5.2s" repeatCount="indefinite"/>
  </circle>
</svg>
'''


def render_animated_social_email(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="52" height="52" viewBox="0 0 26 26" role="img" aria-label="Email">
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -1.3;0 0" dur="2.6s" repeatCount="indefinite"/>
    <rect x="2.5" y="5.5" width="21" height="15" rx="2.8" fill="none" stroke="{t['accent']}" stroke-width="1.7"/>
    <path d="M3.2,6.8 L13,14.2 L22.8,6.8" fill="none" stroke="{t['cyber']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <circle cx="21.5" cy="5.5" r="2.2" fill="{t['emerald']}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="1.8s" repeatCount="indefinite"/>
    <animate attributeName="r" values="1.8;2.6;1.8" dur="1.8s" repeatCount="indefinite"/>
  </circle>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)

    for theme in ("dark", "light"):
        h_out = ASSETS_DIR / f"hello-ascii-{theme}.svg"
        h_out.write_text(render_hello_ascii(theme), encoding="utf-8")
        print(f"Generated {h_out.name} ({h_out.stat().st_size:,} bytes)")

        f_out = ASSETS_DIR / f"floating-platforms-{theme}.svg"
        f_out.write_text(render_floating_platforms(theme), encoding="utf-8")
        print(f"Generated {f_out.name} ({f_out.stat().st_size:,} bytes)")

        p_out = ICONS_DIR / f"social-portfolio-{theme}.svg"
        p_out.write_text(render_animated_social_portfolio(theme), encoding="utf-8")
        e_out = ICONS_DIR / f"social-email-{theme}.svg"
        e_out.write_text(render_animated_social_email(theme), encoding="utf-8")
        print(f"Generated animated social icons ({theme})")


if __name__ == "__main__":
    main()
