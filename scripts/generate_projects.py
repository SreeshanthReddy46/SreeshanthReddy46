#!/usr/bin/env python3
"""Generate 4 borderless, minimalistic, calmly animated SVG project banners (dark & light)."""

from __future__ import annotations

import base64
import html
import io
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

THEMES = {
    "dark": {
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "link": "#58A6FF",
        "line": "#21262D",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "icon": "#C9D1D9",
    },
    "light": {
        "text": "#1F2328",
        "muted": "#656D76",
        "link": "#0969DA",
        "line": "#D0D7DE",
        "accent": "#B45309",
        "cyber": "#0284C7",
        "icon": "#424A53",
    },
}

ICONS = {
    "shield": (
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "terminal": (
        '<polyline points="4 17 10 11 4 5"/>'
        '<line x1="12" x2="20" y1="19" y2="19"/>'
    ),
    "map-pin": (
        '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/>'
        '<circle cx="12" cy="10" r="3"/>'
    ),
    "eye": (
        '<path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/>'
        '<circle cx="12" cy="12" r="3"/>'
    ),
}

PROJECTS = [
    {
        "slug": "risklens",
        "title": "RiskLens",
        "title_w": 84,
        "icon": "shield",
        "image": "project-spotlight.png",
        "line1": "Real-time UPI fraud detection & decisioning in under 50ms p95",
        "line2": "with TreeSHAP explanations and LLM narratives.",
        "stack": "Python  ·  FastAPI  ·  TreeSHAP  ·  Docker",
        "divider": True,
    },
    {
        "slug": "wren",
        "title": "Wren",
        "title_w": 49,
        "icon": "terminal",
        "image": "project-1.png",
        "line1": "Published npm security CLI (wren-security) & GitHub Action",
        "line2": "scanning AI-generated code for secrets and missing auth.",
        "stack": "TypeScript  ·  Claude API  ·  npm",
        "divider": True,
    },
    {
        "slug": "swastha",
        "title": "Swastha Setu",
        "title_w": 128,
        "icon": "map-pin",
        "image": "project-2.png",
        "line1": "Voice-first multilingual health triage & verified hospital",
        "line2": "and blood-bank locator built for rural India.",
        "stack": "TypeScript  ·  Gemini  ·  Sarvam AI",
        "divider": True,
    },
    {
        "slug": "lucida",
        "title": "Lucida",
        "title_w": 64,
        "icon": "eye",
        "image": "project-3.png",
        "line1": "Drop-in LLM observability & evaluation harness with async",
        "line2": "rubric judging and live SSE streaming.",
        "stack": "Python  ·  Next.js  ·  SSE",
        "divider": False,
    },
]


def encode_thumb_jpeg(image_path: Path, size: tuple[int, int] = (480, 270)) -> str:
    img = Image.open(image_path).convert("RGB")
    img.thumbnail(size, Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=82, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def render_banner(proj: dict, idx: int, theme_name: str, b64_img: str) -> str:
    t = THEMES[theme_name]
    w, h = 980, 152
    uid = f"{proj['slug']}-{theme_name}"
    icon_color = t["accent"] if proj["icon"] == "shield" else (t["cyber"] if proj["icon"] == "eye" else t["icon"])

    # Subtle staggered calm entrance on load (one-shot fade-in + typewriter title, zero pulsing/glow)
    base_delay = round(idx * 0.22, 2)
    title_start = round(base_delay + 0.12, 2)
    title_dur = round(0.55 + len(proj["title"]) * 0.04, 2)
    desc_delay = round(base_delay + 0.30, 2)
    link_delay = round(base_delay + 0.45, 2)

    img_y, img_w, img_h = 12, 226, 127
    is_right = (idx % 2 == 1)
    title_w = proj["title_w"] + 28
    # Calm 16s cycle: reveals smoothly in ~0.9s, holds crystal-sharp ~14s, gentle reset
    loop_dur = 16.0
    t_open = round(0.02 + idx * 0.015, 3)
    t_done = round(t_open + 0.065, 3)

    if not is_right:
        img_x = 4
        tx = 264
        icon_x = tx
        title_x = tx + 26
        title_anchor = "start"
        text_anchor = "start"
        link_x = w - 8
        link_anchor = "end"
        link_text = "View repository →"
        tw_rect = (
            f'<rect x="{title_x}" y="14" width="{title_w}" height="34">'
            f'<animate attributeName="width" keyTimes="0;{t_open};{t_done};0.95;1" '
            f'values="0;0;{title_w};{title_w};0" dur="{loop_dur}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    else:
        img_x = w - 4 - img_w  # 750
        tx = img_x - 34        # 716 (exact symmetric 34px gap)
        icon_x = tx - 19       # 697..716
        title_x = tx - 26      # 690
        title_anchor = "end"
        text_anchor = "end"
        link_x = 8
        link_anchor = "start"
        link_text = "← View repository"
        # Wipe smoothly outward from the icon (right-to-left) for right-aligned text
        tw_left = title_x - title_w
        tw_rect = (
            f'<rect x="{tw_left}" y="14" width="{title_w}" height="34">'
            f'<animate attributeName="x" keyTimes="0;{t_open};{t_done};0.95;1" '
            f'values="{title_x};{title_x};{tw_left};{tw_left};{title_x}" dur="{loop_dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="width" keyTimes="0;{t_open};{t_done};0.95;1" '
            f'values="0;0;{title_w};{title_w};0" dur="{loop_dur}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    divider_svg = (
        f'<line x1="4" y1="{h - 1}" x2="{w - 4}" y2="{h - 1}" stroke="{t["line"]}" stroke-width="1"/>'
        if proj["divider"]
        else ""
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(proj['title'])}">
  <defs>
    <clipPath id="img-{uid}">
      <rect x="{img_x}" y="{img_y}" width="{img_w}" height="{img_h}" rx="10"/>
    </clipPath>
    <clipPath id="tw-{uid}">
      {tw_rect}
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
      .fade-img {{ opacity: 0; animation: fadeIn 0.55s ease-out {base_delay}s forwards; }}
      .fade-desc {{ opacity: 0; animation: fadeUp 0.45s ease-out {desc_delay}s forwards; }}
      .fade-link {{ opacity: 0; animation: fadeUp 0.45s ease-out {link_delay}s forwards; }}
      @keyframes fadeIn {{
        from {{ opacity: 0; }}
        to {{ opacity: 1; }}
      }}
      @keyframes fadeUp {{
        from {{ opacity: 0; transform: translateY(4px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .fade-img, .fade-desc, .fade-link {{ opacity: 1 !important; animation: none !important; transform: none !important; }}
      }}
    </style>
  </defs>

  <!-- Borderless thumbnail with smooth fade-in -->
  <g class="fade-img" clip-path="url(#img-{uid})">
    <image x="{img_x}" y="{img_y}" width="{img_w}" height="{img_h}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64_img}"/>
  </g>

  <!-- Calm Lucide vector icon -->
  <g class="fade-img" transform="translate({icon_x}, 22) scale(0.79)" fill="none" stroke="{icon_color}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">
    {ICONS[proj["icon"]]}
  </g>

  <!-- Typewriter project title reveal -->
  <g clip-path="url(#tw-{uid})">
    <text x="{title_x}" y="38" text-anchor="{title_anchor}" class="sans" font-size="19.5" font-weight="600" fill="{t['text']}" letter-spacing="-0.25">{html.escape(proj["title"])}</text>
  </g>

  <!-- Minimalistic 2-line description -->
  <g class="fade-desc">
    <text x="{tx}" y="68" text-anchor="{text_anchor}" class="sans" font-size="13.5" fill="{t['muted']}">{html.escape(proj["line1"])}</text>
    <text x="{tx}" y="88" text-anchor="{text_anchor}" class="sans" font-size="13.5" fill="{t['muted']}">{html.escape(proj["line2"])}</text>
  </g>

  <!-- Clean plain stack text + subtle link cue (zero pill badges) -->
  <g class="fade-link">
    <text x="{tx}" y="122" text-anchor="{text_anchor}" class="mono" font-size="11.5" fill="{t['muted']}" opacity="0.85">{html.escape(proj["stack"])}</text>
    <text x="{link_x}" y="122" text-anchor="{link_anchor}" class="sans" font-size="12.5" font-weight="500" fill="{t['link']}">{link_text}</text>
  </g>

  {divider_svg}
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for idx, proj in enumerate(PROJECTS):
        b64 = encode_thumb_jpeg(ASSETS_DIR / proj["image"])
        for theme in ("dark", "light"):
            svg = render_banner(proj, idx, theme, b64)
            out = ASSETS_DIR / f"project-{proj['slug']}-{theme}.svg"
            out.write_text(svg, encoding="utf-8")
            print(f"Generated {out.name} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
