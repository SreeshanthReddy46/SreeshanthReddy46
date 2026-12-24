#!/usr/bin/env python3
"""Generate 4K-crisp animated SVG section headers, cycling footer, and minimal vector icons."""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
ICONS_DIR = ASSETS_DIR / "icons"

THEMES = {
    "dark": {
        "text": "#E6EDF3",
        "icon": "#C9D1D9",
        "muted": "#8B949E",
        "line": "#21262D",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "emerald": "#3FB950",
    },
    "light": {
        "text": "#1F2328",
        "icon": "#424A53",
        "muted": "#656D76",
        "line": "#D0D7DE",
        "accent": "#B45309",
        "cyber": "#0284C7",
        "emerald": "#1A7F37",
    },
}

# Crisp Lucide-style 24x24 stroke icon paths (1.75px stroke, zero fills unless subtle dot)
LUCIDE_PATHS = {
    "layers": (
        '<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
        '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/>'
        '<path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>'
    ),
    "gamepad": (
        '<line x1="6" x2="10" y1="11" y2="11"/>'
        '<line x1="8" x2="8" y1="9" y2="13"/>'
        '<line x1="15" x2="15.01" y1="12" y2="12"/>'
        '<line x1="18" x2="18.01" y1="10" y2="10"/>'
        '<path d="M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z"/>'
    ),
    "shield": (
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "terminal": (
        '<polyline points="4 17 10 11 4 5"/>'
        '<line x1="12" x2="20" y1="19" y2="19"/>'
    ),
    "heart-pulse": (
        '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>'
        '<path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>'
    ),
    "activity": (
        '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>'
    ),
    "folder": (
        '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>'
    ),
    "arrow-right": (
        '<path d="M5 12h14"/>'
        '<path d="m12 5 7 7-7 7"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/>'
        '<path d="M2 12h20"/>'
    ),
    "linkedin": (
        '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/>'
        '<rect width="4" height="12" x="2" y="9"/>'
        '<circle cx="4" cy="4" r="2"/>'
    ),
    "mail": (
        '<rect width="20" height="16" x="2" y="4" rx="2"/>'
        '<path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'
    ),
}


def render_section_header(title: str, theme_name: str, icon_kind: str) -> str:
    """Clean minimalist Lucide icon + typewriter clipPath reveal + hairline shimmer."""
    t = THEMES[theme_name]
    w, h = 980, 52
    uid = f"{icon_kind}-{theme_name}"

    if icon_kind == "projects":
        icon_svg = LUCIDE_PATHS["layers"]
        icon_color = t["accent"]
        grad_a, grad_b = t["accent"], t["cyber"]
        text_w = 162  # crisp pinned width for "Featured Projects" at 18px sans
    else:
        icon_svg = LUCIDE_PATHS["gamepad"]
        icon_color = t["cyber"]
        grad_a, grad_b = t["cyber"], t["emerald"]
        text_w = 180  # crisp pinned width for "Contribution Arcade" at 18px sans

    text_x = 34
    caret_pad = 6
    dur = 12.0  # calm cycle: types in ~1.5s, holds crisp ~9.5s, gentle reset

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">
  <defs>
    <linearGradient id="shimmer-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{grad_a}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{grad_a}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{grad_b}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="type-{uid}">
      <rect x="{text_x}" y="6" width="0" height="30">
        <animate attributeName="width"
                 keyTimes="0;0.13;0.90;0.96;1"
                 values="0;{text_w + 4};{text_w + 4};0;0"
                 dur="{dur}s" repeatCount="indefinite"/>
      </rect>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif; }}
    </style>
  </defs>

  <!-- Crisp minimalist Lucide vector icon -->
  <g transform="translate(2, 12) scale(0.833)" fill="none" stroke="{icon_color}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">
    {icon_svg}
  </g>

  <!-- Typewriter title reveal -->
  <g clip-path="url(#type-{uid})">
    <text x="{text_x}" y="28" class="sans" font-size="18.5" font-weight="600" fill="{t['text']}" letter-spacing="-0.25" textLength="{text_w}" lengthAdjust="spacing">{html.escape(title)}</text>
  </g>

  <!-- Synchronized typewriter caret (fades quietly during long crisp hold) -->
  <rect x="{text_x}" y="13" width="2" height="17" rx="1" fill="{icon_color}" opacity="0">
    <animate attributeName="x"
             keyTimes="0;0.13;0.90;0.96;1"
             values="{text_x};{text_x + text_w + caret_pad};{text_x + text_w + caret_pad};{text_x};{text_x}"
             dur="{dur}s" repeatCount="indefinite"/>
    <animate attributeName="opacity"
             keyTimes="0;0.01;0.13;0.16;0.20;0.24;0.28;0.32;0.36;0.96;1"
             values="0;0.95;0.95;0;0.9;0;0.8;0;0;0;0"
             dur="{dur}s" repeatCount="indefinite"/>
  </rect>

  <!-- Hairline divider with smooth traveling light shimmer -->
  <line x1="0" y1="43" x2="{w}" y2="43" stroke="{t['line']}" stroke-width="1"/>
  <rect x="-240" y="42.25" width="240" height="1.5" rx="0.75" fill="url(#shimmer-{uid})">
    <animate attributeName="x" values="-240;{w + 40}" dur="5.2s" repeatCount="indefinite"/>
  </rect>
</svg>
'''


def render_footer(theme_name: str) -> str:
    """Minimalist animated pulse waveform + 3-phrase cycling typewriter status line."""
    t = THEMES[theme_name]
    w, h = 980, 74
    uid = f"foot-{theme_name}"

    phrases = [
        "Building intelligent AI systems & minimal UIs",
        "Open to SDE · AI/ML · Forward-Deployed roles",
        "Auto-synced every 12h via GitHub Actions",
    ]
    char_w = 7.05
    total_dur = 18.0  # 6s per phrase

    clips: list[str] = []
    layers: list[str] = []

    for i, phrase in enumerate(phrases):
        tw = round(len(phrase) * char_w, 1)
        # Offset center slightly right to balance the subtle status dot on the left
        start_x = round((w - tw) / 2.0 + 9.0, 1)
        dot_x = round(start_x - 16.0, 1)
        caret_end = round(start_x + tw + 5.0, 1)

        s = i / 3.0
        t_in = s + 0.010
        t_typed = s + 0.095
        t_hold = s + 0.275
        t_fade = s + 0.305
        # Clamp strictly to [0, 1] monotonic keyTimes
        t_in = min(0.99, t_in)
        t_typed = min(0.992, t_typed)
        t_hold = min(0.995, t_hold)
        t_fade = min(0.999, t_fade)

        # Build clipPath animation (monotonic keyTimes 0..1)
        if i == 0:
            clip_kt = f"0;{t_typed:.4f};{t_hold:.4f};{t_fade:.4f};1"
            clip_vals = f"0;{tw + 6:.1f};{tw + 6:.1f};0;0"
            op_kt = f"0;{t_in:.4f};{t_hold:.4f};{t_fade:.4f};1"
            op_vals = "1;1;1;0;0"
            caret_x_kt = f"0;{t_typed:.4f};{t_hold:.4f};1"
            caret_x_vals = f"{start_x};{caret_end};{caret_end};{start_x}"
            caret_op_kt = (
                f"0;{t_typed:.4f};{s + 0.13:.4f};{s + 0.165:.4f};"
                f"{s + 0.20:.4f};{s + 0.235:.4f};{t_hold:.4f};{t_fade:.4f};1"
            )
            caret_op_vals = "0.95;0.95;0;0.9;0;0.9;0.9;0;0"
        else:
            clip_kt = f"0;{s:.4f};{t_typed:.4f};{t_hold:.4f};{t_fade:.4f};1"
            clip_vals = f"0;0;{tw + 6:.1f};{tw + 6:.1f};0;0"
            op_kt = f"0;{s:.4f};{t_in:.4f};{t_hold:.4f};{t_fade:.4f};1"
            op_vals = "0;0;1;1;0;0"
            caret_x_kt = f"0;{s:.4f};{t_typed:.4f};{t_hold:.4f};1"
            caret_x_vals = f"{start_x};{start_x};{caret_end};{caret_end};{start_x}"
            caret_op_kt = (
                f"0;{s:.4f};{t_in:.4f};{t_typed:.4f};{s + 0.13:.4f};{s + 0.165:.4f};"
                f"{s + 0.20:.4f};{s + 0.235:.4f};{t_hold:.4f};{t_fade:.4f};1"
            )
            caret_op_vals = "0;0;0.95;0.95;0;0.9;0;0.9;0.9;0;0"

        clips.append(
            f'''    <clipPath id="fc-{uid}-{i}">
      <rect x="{start_x}" y="36" width="0" height="26">
        <animate attributeName="width" keyTimes="{clip_kt}" values="{clip_vals}" dur="{total_dur}s" repeatCount="indefinite"/>
      </rect>
    </clipPath>'''
        )

        dot_color = (t["accent"], t["emerald"], t["cyber"])[i]
        layers.append(
            f'''  <g opacity="0">
    <animate attributeName="opacity" keyTimes="{op_kt}" values="{op_vals}" dur="{total_dur}s" repeatCount="indefinite"/>
    <circle cx="{dot_x}" cy="49" r="2.7" fill="{dot_color}">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <g clip-path="url(#fc-{uid}-{i})">
      <text x="{start_x}" y="53" class="mono" font-size="11.5" fill="{t['muted']}" textLength="{tw}" lengthAdjust="spacing">{html.escape(phrase)}</text>
    </g>
    <rect x="{start_x}" y="42" width="1.8" height="14" rx="0.9" fill="{dot_color}" opacity="0">
      <animate attributeName="x" keyTimes="{caret_x_kt}" values="{caret_x_vals}" dur="{total_dur}s" repeatCount="indefinite"/>
      <animate attributeName="opacity" keyTimes="{caret_op_kt}" values="{caret_op_vals}" dur="{total_dur}s" repeatCount="indefinite"/>
    </rect>
  </g>'''
        )

    clips_str = "\n".join(clips)
    layers_str = "\n".join(layers)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="Status Footer — Building intelligent AI systems &amp; minimal UIs">
  <defs>
    <linearGradient id="waveGrad-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{t['accent']}" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="{t['cyber']}" stop-opacity="0.95"/>
      <stop offset="75%" stop-color="{t['emerald']}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
{clips_str}
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; }}
    </style>
  </defs>

  <!-- Minimalist animated hairline pulse waveform -->
  <line x1="0" y1="20" x2="{w}" y2="20" stroke="{t['line']}" stroke-width="1"/>
  <path d="M0,20 L290,20 L318,20 L328,11 L338,29 L348,6 L358,33 L368,20 L405,20 L570,20 L584,14 L596,26 L608,9 L620,28 L632,20 L980,20"
        fill="none" stroke="url(#waveGrad-{uid})" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"
        stroke-dasharray="230 780" stroke-dashoffset="0">
    <animate attributeName="stroke-dashoffset" values="1010;0" dur="4.6s" repeatCount="indefinite"/>
  </path>

  <!-- Cycling typewriter status phrases -->
{layers_str}
</svg>
'''


def render_icon(name: str, theme_name: str, use_accent: bool = False) -> str:
    """Render a crisp 2x-density 16x16 (32x32 physical) Lucide stroke SVG."""
    t = THEMES[theme_name]
    color = t["accent"] if use_accent else t["icon"]
    if name == "shield":
        color = t["accent"]
    elif name == "heart-pulse":
        color = t["emerald"]
    elif name == "activity":
        color = t["cyber"]
    elif name == "folder":
        color = t["muted"]

    paths = LUCIDE_PATHS[name]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">'
        f'{paths}</svg>\n'
    )


def render_icon_link(icon_name: str, label: str, theme_name: str, width: int) -> str:
    """Render a minimal transparent icon + label SVG link (zero pill/badge background)."""
    t = THEMES[theme_name]
    h = 26
    paths = LUCIDE_PATHS[icon_name]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * 2}" height="{h * 2}" '
        f'viewBox="0 0 {width} {h}" role="img" aria-label="{html.escape(label)}">'
        f'<style>.sans{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif;}}</style>'
        f'<g transform="translate(4, 5.5) scale(0.625)" fill="none" stroke="{t["muted"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        f'{paths}</g>'
        f'<text x="24" y="17" class="sans" font-size="12.5" font-weight="500" fill="{t["text"]}" letter-spacing="-0.1">{html.escape(label)}</text>'
        f'</svg>\n'
    )


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)

    icon_specs = [
        ("shield", False),
        ("terminal", False),
        ("heart-pulse", False),
        ("activity", False),
        ("arrow-right", True),
        ("folder", False),
        ("globe", False),
        ("linkedin", False),
        ("mail", False),
    ]
    link_specs = [
        ("globe", "Portfolio", 82),
        ("linkedin", "LinkedIn", 80),
        ("mail", "Email", 64),
    ]

    for theme in ("dark", "light"):
        (ASSETS_DIR / f"header-projects-{theme}.svg").write_text(
            render_section_header("Featured Projects", theme, "projects"),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"header-arcade-{theme}.svg").write_text(
            render_section_header("Contribution Arcade", theme, "arcade"),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"footer-{theme}.svg").write_text(
            render_footer(theme),
            encoding="utf-8",
        )
        for name, use_accent in icon_specs:
            (ICONS_DIR / f"{name}-{theme}.svg").write_text(
                render_icon(name, theme, use_accent=use_accent),
                encoding="utf-8",
            )
        for icon_name, label, lw in link_specs:
            slug = label.lower()
            (ICONS_DIR / f"link-{slug}-{theme}.svg").write_text(
                render_icon_link(icon_name, label, theme, lw),
                encoding="utf-8",
            )

    print("Generated animated headers, cycling typewriter footers, and Lucide vector icons (dark & light)")


if __name__ == "__main__":
    main()
