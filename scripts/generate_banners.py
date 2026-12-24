#!/usr/bin/env python3
"""Generate 4K-crisp animated SVG section headers and telemetry footer."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

THEMES = {
    "dark": {
        "text": "#E6EDF3",
        "muted": "#7D8590",
        "line": "#21262D",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "emerald": "#3FB950",
    },
    "light": {
        "text": "#1F2328",
        "muted": "#656D76",
        "line": "#D0D7DE",
        "accent": "#B45309",
        "cyber": "#0284C7",
        "emerald": "#1A7F37",
    },
}


def render_section_header(
    title: str,
    subtitle: str,
    theme_name: str,
    icon_kind: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 980, 56
    uid = f"{icon_kind}-{theme_name}"

    if icon_kind == "projects":
        # Sleek rotating orbital diamond emblem
        icon = f'''
        <g transform="translate(18, 25)">
          <rect x="-8" y="-8" width="16" height="16" rx="3" fill="none" stroke="{t['accent']}" stroke-width="1.5" opacity="0.9">
            <animateTransform attributeName="transform" type="rotate" values="0;90;180;270;360" dur="10s" repeatCount="indefinite"/>
          </rect>
          <circle cx="0" cy="0" r="3" fill="{t['cyber']}">
            <animate attributeName="r" values="2.2;3.6;2.2" dur="2.2s" repeatCount="indefinite"/>
          </circle>
        </g>'''
        grad_a, grad_b = t["accent"], t["cyber"]
    else:
        # Animated pixel invader pulsing gently
        icon = f'''
        <g transform="translate(8, 16)">
          <g fill="{t['cyber']}">
            <rect x="4" y="0" width="2" height="2"/><rect x="14" y="0" width="2" height="2"/>
            <rect x="6" y="2" width="2" height="2"/><rect x="12" y="2" width="2" height="2"/>
            <rect x="4" y="4" width="12" height="2"/>
            <rect x="2" y="6" width="4" height="2"/><rect x="8" y="6" width="4" height="2"/><rect x="14" y="6" width="4" height="2"/>
            <rect x="0" y="8" width="20" height="4"/>
            <rect x="2" y="12" width="2" height="2"/><rect x="6" y="12" width="8" height="2"/><rect x="16" y="12" width="2" height="2"/>
            <animateTransform attributeName="transform" type="translate" values="0 -1.5;0 1.5;0 -1.5" dur="1.8s" repeatCount="indefinite"/>
          </g>
          <rect x="6" y="8" width="2" height="2" fill="{t['accent']}"/>
          <rect x="12" y="8" width="2" height="2" fill="{t['accent']}"/>
        </g>'''
        grad_a, grad_b = t["cyber"], t["emerald"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="shimmer-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{grad_a}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{grad_a}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{grad_b}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
    </style>
  </defs>

  {icon}
  <text x="42" y="31" class="sans" font-size="19" font-weight="700" fill="{t['text']}" letter-spacing="-0.2">{title}</text>
  <text x="{w - 2}" y="29" text-anchor="end" class="mono" font-size="10.5" fill="{t['muted']}" letter-spacing="0.8">{subtitle}</text>

  <!-- Crisp divider with traveling light beam -->
  <line x1="0" y1="47" x2="{w}" y2="47" stroke="{t['line']}" stroke-width="1"/>
  <rect x="0" y="46" width="220" height="2" rx="1" fill="url(#shimmer-{uid})">
    <animate attributeName="x" values="-220;{w + 20}" dur="4.6s" repeatCount="indefinite"/>
  </rect>
</svg>
'''


def render_footer(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 980, 68
    uid = f"foot-{theme_name}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="Status Footer Waveform">
  <defs>
    <linearGradient id="waveGrad-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{t['accent']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t['cyber']}" stop-opacity="0.95"/>
      <stop offset="75%" stop-color="{t['emerald']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
    </style>
  </defs>

  <!-- Hairline animated signal pulse waveform -->
  <line x1="0" y1="22" x2="{w}" y2="22" stroke="{t['line']}" stroke-width="1"/>
  <path d="M0,22 L280,22 L310,22 L322,12 L334,32 L346,6 L358,36 L370,22 L410,22 L560,22 L578,16 L592,28 L606,10 L620,30 L634,22 L980,22"
        fill="none" stroke="url(#waveGrad-{uid})" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"
        stroke-dasharray="240 760" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="1000;0" dur="4.2s" repeatCount="indefinite"/>
  </path>

  <!-- Status line -->
  <circle cx="288" cy="48" r="3" fill="{t['emerald']}">
    <animate attributeName="opacity" values="0.45;1;0.45" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="{w / 2 + 8}" y="52" text-anchor="middle" class="mono" font-size="10.5" fill="{t['muted']}" letter-spacing="0.9">OPEN TO SDE · AI/ML · FDE ROLES  //  AUTO-SYNCED EVERY 12H</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (ASSETS_DIR / f"header-projects-{theme}.svg").write_text(
            render_section_header("Featured Projects", "01 / SELECTED BUILDS", theme, "projects"),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"header-arcade-{theme}.svg").write_text(
            render_section_header("Contribution Arcade", "02 / 52-WEEK LIVE FEED", theme, "arcade"),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"footer-{theme}.svg").write_text(
            render_footer(theme),
            encoding="utf-8",
        )
    print("Generated animated section headers and telemetry footers (dark & light)")


if __name__ == "__main__":
    main()
