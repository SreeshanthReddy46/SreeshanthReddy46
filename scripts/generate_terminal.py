#!/usr/bin/env python3
"""Generate 4K-crisp dark & light animated Neofetch terminal SVGs.

Features a photorealistic HUMAN <-> ROBOT portrait morph driven by a
synchronized glowing biometric scan-line clipPath wipe, inline Lucide-style
vector icons, and crisp SMIL typewriter animations (pure SVG/CSS SMIL — zero JS,
runs natively inside GitHub READMEs on desktop and mobile).
"""

from __future__ import annotations

import base64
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
HUMAN_PORTRAIT_PATH = ASSETS_DIR / "portrait-human.jpg"
ROBOT_PORTRAIT_PATH = ASSETS_DIR / "portrait-robot.jpg"

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#11161E",
        "border": "#21262D",
        "divider": "#1D242E",
        "leader": "#2A323D",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "subtle": "#545D68",
        "accent": "#F5A623",
        "cyber": "#38BDF8",
        "status": "#3FB950",
        "frame_bg": "#0D1117",
        "frame_border": "#262E38",
        "glow_human_op": "0.18",
        "glow_robot_op": "0.20",
        "beam_core": "#FFFFFF",
        "beam_sheen_op": "0.22",
        "sheen_top": "rgba(255,255,255,0.09)",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "border": "#D0D7DE",
        "divider": "#E6EAEF",
        "leader": "#C5CDD6",
        "text": "#1F2328",
        "muted": "#57606A",
        "subtle": "#8C959F",
        "accent": "#B45309",
        "cyber": "#0284C7",
        "status": "#1A7F37",
        "frame_bg": "#0D1117",
        "frame_border": "#CBD5E1",
        "glow_human_op": "0.10",
        "glow_robot_op": "0.12",
        "beam_core": "#FFFFFF",
        "beam_sheen_op": "0.20",
        "sheen_top": "rgba(255,255,255,0.12)",
    },
}

# Clean inline Lucide-style stroke icons defined on a 24x24 viewBox (zero emojis).
ICONS: dict[str, str] = {
    # Section icons
    "terminal": (
        '<polyline points="4 17 10 11 4 5"/>'
        '<line x1="12" y1="19" x2="20" y2="19"/>'
    ),
    "award": (
        '<circle cx="12" cy="8" r="6"/>'
        '<path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>'
    ),
    "link": (
        '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>'
        '<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>'
    ),
    "graduation-cap": (
        '<path d="M22 10v6"/>'
        '<path d="M2 10l10-5 10 5-10 5z"/>'
        '<path d="M6 12v5c3 3 9 3 12 0v-5"/>'
    ),
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    # Key row icons
    "map-pin": (
        '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="3"/>'
    ),
    "briefcase": (
        '<rect x="2" y="7" width="20" height="14" rx="2" ry="2"/>'
        '<path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>'
    ),
    "compass": (
        '<circle cx="12" cy="12" r="10"/>'
        '<polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>'
    ),
    "circle-dot": (
        '<circle cx="12" cy="12" r="9"/>'
        '<circle cx="12" cy="12" r="2.2"/>'
    ),
    "code": (
        '<polyline points="16 18 22 12 16 6"/>'
        '<polyline points="8 6 2 12 8 18"/>'
    ),
    "layout": (
        '<rect x="3" y="3" width="18" height="18" rx="2"/>'
        '<line x1="3" y1="9" x2="21" y2="9"/>'
        '<line x1="9" y1="21" x2="9" y2="9"/>'
    ),
    "cpu": (
        '<rect x="5" y="5" width="14" height="14" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6" rx="1"/>'
        '<path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "wrench": (
        '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77'
        'a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91'
        'a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>'
    ),
    "shield-check": (
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "mail": (
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
        '<path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'
    ),
    "git-branch": (
        '<line x1="6" y1="3" x2="6" y2="15"/>'
        '<circle cx="18" cy="6" r="3"/>'
        '<circle cx="6" cy="18" r="3"/>'
        '<path d="M18 9a9 9 0 0 1-9 9"/>'
    ),
    "user": (
        '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/>'
        '<line x1="2" y1="12" x2="22" y2="12"/>'
    ),
    "book-open": (
        '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>'
        '<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>'
    ),
    "folder": (
        '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9'
        'L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>'
    ),
    "git-commit": (
        '<circle cx="12" cy="12" r="3"/>'
        '<line x1="3" y1="12" x2="9" y2="12"/>'
        '<line x1="15" y1="12" x2="21" y2="12"/>'
    ),
    "users": (
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
    ),
}

SECTION_ICON_MAP = {
    "system": "terminal",
    "certifications": "award",
    "contact": "link",
    "education": "graduation-cap",
    "github stats": "activity",
}

ROW_ICON_MAP = {
    "location": "map-pin",
    "role": "briefcase",
    "focus": "compass",
    "open to": "circle-dot",
    "languages": "code",
    "frontend": "layout",
    "genai & ml": "cpu",
    "genai": "cpu",
    "backend": "database",
    "tools": "wrench",
    "email": "mail",
    "github": "git-branch",
    "linkedin": "user",
    "portfolio": "globe",
    "degree": "book-open",
    "repositories": "folder",
    "contributions": "git-commit",
    "followers": "users",
}


def render_icon(name: str, x: float, y: float, size: float, color: str, stroke_width: float = 2.4) -> str:
    """Render an inline Lucide-style vector icon positioned with exact coordinates."""
    paths = ICONS.get(name, ICONS["circle-dot"])
    scale = size / 24.0
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.4f})" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round">{paths}</g>'
    )


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def encode_jpeg_data_uri(path: Path) -> str:
    """Read a JPEG portrait file and encode it as a compact base64 data URI."""
    if not path.is_file():
        raise FileNotFoundError(f"Required portrait file not found: {path}")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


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
        "CONTRIBUTIONS": "435",
        "STREAK": "1",
        "COMMITS": "375",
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


def est_mono_width(text: str, font_size: float) -> float:
    """Conservative monospace advance width across SF Mono / Menlo / Consolas / DejaVu."""
    return len(text) * font_size * 0.612


def row_icon_for(label: str, section_title: str) -> str:
    key = label.strip().lower()
    if key in ROW_ICON_MAP:
        return ROW_ICON_MAP[key]
    if section_title.strip().lower() == "certifications":
        return "shield-check"
    return "circle-dot"


def section_icon_for(title: str) -> str:
    return SECTION_ICON_MAP.get(title.strip().lower(), "terminal")


def render_svg(
    config: dict,
    stats: dict[str, str],
    theme_name: str,
    human_uri: str,
    robot_uri: str,
) -> str:
    t = THEMES[theme_name]
    accent = config.get("accent_color", t["accent"]) if theme_name == "dark" else config.get("accent_light", t["accent"])
    username = config.get("username", "SreeshanthReddy46")
    display_name = config.get("display_name", "Sreeshanth Reddy")
    prompt_label = config.get("prompt_label", f"{username}@github")
    tagline = config.get("tagline", "AI Developer & UI/UX Engineer")

    # Logical viewBox = 980 x dynamic h; physical width/height = 2x for 4K Retina sharpness
    w = 980
    divider_x = 316
    left_center = divider_x / 2  # 158
    info_x = 348
    right_x = 946

    # Right-side neofetch rows with crisp Lucide-style vector icons + dotted SVG leaders
    rows_svg: list[str] = []
    y = 78.0
    step_idx = 0

    def next_delay() -> str:
        nonlocal step_idx
        # Fast staggered reveal finishing well under ~1.0s total (0.04s -> ~0.48s + 0.30s fade)
        d = 0.04 + step_idx * 0.017
        step_idx += 1
        return f"{d:.3f}s"

    # Top prompt header line (clean hairline divider — no clunky Unicode dashes)
    prompt_fs = 13.0
    prompt_end_x = info_x + est_mono_width(prompt_label, prompt_fs) + 12
    rows_svg.append(
        f'<g class="row" style="animation-delay:{next_delay()}">'
        f'<text x="{info_x}" y="{y:.1f}" class="mono" font-size="{prompt_fs}" font-weight="700" fill="{accent}">{html.escape(prompt_label)}</text>'
        f'<line x1="{prompt_end_x:.1f}" y1="{y - 4:.1f}" x2="{right_x}" y2="{y - 4:.1f}" stroke="{t["divider"]}" stroke-width="1"/>'
        f'</g>'
    )
    y += 28.0

    item_fs = 11.2
    for s_idx, section in enumerate(config.get("sections", [])):
        if s_idx > 0:
            y += 12.0
        title = str(section.get("title", ""))
        sec_icon = section_icon_for(title)
        sec_label_x = info_x + 20.0
        sec_fs = 11.2
        # Clean uppercase tracked section title width estimate (sans)
        sec_line_x = sec_label_x + len(title) * 7.6 + 12.0
        rows_svg.append(
            f'<g class="row" style="animation-delay:{next_delay()}">'
            f'{render_icon(sec_icon, info_x, y - 10.5, 13.0, accent, stroke_width=2.55)}'
            f'<text x="{sec_label_x:.1f}" y="{y:.1f}" class="sans" font-size="{sec_fs}" font-weight="700" fill="{accent}" letter-spacing="0.35">{html.escape(title)}</text>'
            f'<line x1="{sec_line_x:.1f}" y1="{y - 3.6:.1f}" x2="{right_x}" y2="{y - 3.6:.1f}" stroke="{t["divider"]}" stroke-width="1"/>'
            f'</g>'
        )
        y += 21.0

        for label, raw_val in section.get("items", []):
            label_s = str(label)
            val = interpolate(str(raw_val), stats)
            r_icon = row_icon_for(label_s, title)
            lbl_x = info_x + 17.5

            lbl_w = est_mono_width(label_s, item_fs)
            val_w = est_mono_width(val, item_fs)
            max_val_w = (right_x - lbl_x) - lbl_w - 22.0
            if val_w > max_val_w and max_val_w > 40:
                max_chars = max(8, int(max_val_w / (item_fs * 0.612)) - 1)
                val = val[:max_chars] + "…"
                val_w = est_mono_width(val, item_fs)

            dot_x1 = lbl_x + lbl_w + 10.0
            dot_x2 = right_x - val_w - 10.0
            leader_el = ""
            if dot_x2 - dot_x1 > 14.0:
                leader_el = (
                    f'<line x1="{dot_x1:.1f}" y1="{y - 3.2:.1f}" x2="{dot_x2:.1f}" y2="{y - 3.2:.1f}" '
                    f'stroke="{t["leader"]}" stroke-width="1" stroke-dasharray="1 4" stroke-linecap="round"/>'
                )

            rows_svg.append(
                f'<g class="row" style="animation-delay:{next_delay()}">'
                f'{render_icon(r_icon, info_x + 0.5, y - 9.2, 11.0, t["subtle"], stroke_width=2.35)}'
                f'<text x="{lbl_x:.1f}" y="{y:.1f}" class="mono" font-size="{item_fs}" font-weight="500" fill="{t["muted"]}">{html.escape(label_s)}</text>'
                f'{leader_el}'
                f'<text x="{right_x}" y="{y:.1f}" text-anchor="end" class="mono" font-size="{item_fs}" fill="{t["text"]}">{html.escape(val)}</text>'
                f'</g>'
            )
            y += 17.8

    # Dynamic height sizing computed directly from final row y
    bar_y = max(540, int(round(y + 22)))
    h = bar_y + 48

    # Portrait frame geometry (exact 4:5 aspect ratio matching 480x600 JPEG)
    port_w = 240.0
    port_h = 300.0
    port_x = left_center - port_w / 2.0  # 38.0
    port_y_bottom_space = 112.0  # name + tagline + hairline + status caption
    content_h = port_h + port_y_bottom_space
    body_h = bar_y - 44.0
    # Slight optical lift (~46% top margin) for balanced editorial framing
    port_y = 44.0 + max(28.0, (body_h - content_h) * 0.44)
    port_y1 = port_y + port_h
    port_rx = 12.0

    # Identity block below portrait (clean, zero pill boxes)
    name_y = port_y1 + 38.0
    tagline_y = name_y + 22.0
    hairline_y = tagline_y + 18.0
    status_y = hairline_y + 20.0

    # Synchronized 10s HUMAN <-> ROBOT Morph Timeline (linear SMIL — zero JS)
    # 0.00-0.34: HUMAN held crisp
    # 0.34-0.50: Laser scans TOP->BOTTOM revealing ROBOT above beam
    # 0.50-0.84: ROBOT held crisp
    # 0.84-1.00: Laser scans BOTTOM->TOP restoring HUMAN beneath beam
    dur = "10s"
    kt = "0;0.34;0.50;0.84;1"

    human_clip_y_vals = f"{port_y:.1f};{port_y:.1f};{port_y1:.1f};{port_y1:.1f};{port_y:.1f}"
    human_clip_h_vals = f"{port_h:.1f};{port_h:.1f};0;0;{port_h:.1f}"
    robot_clip_h_vals = f"0;0;{port_h:.1f};{port_h:.1f};0"

    # Laser beam strictly locked to seam during both sweep phases
    beam_kt = "0;0.336;0.34;0.50;0.504;0.836;0.84;0.996;1"
    beam_y_vals = (
        f"{port_y:.1f};{port_y:.1f};{port_y:.1f};{port_y1:.1f};{port_y1:.1f};"
        f"{port_y1:.1f};{port_y1:.1f};{port_y:.1f};{port_y:.1f}"
    )
    beam_translate_vals = ";".join(f"0 {v}" for v in beam_y_vals.split(";"))
    beam_op_vals = "0;0;1;1;0;0;1;1;0"

    # Subtle ambient glow crossfade (amber <-> sky-blue)
    human_glow_op = "1;1;0;0;1"
    robot_glow_op = "0;0;1;1;0"

    # Clean hairline status caption crossfade (no pill box, zero overlapping fade!)
    human_cap_kt = "0;0.34;0.40;0.92;0.98;1"
    human_cap_op = "1;1;0;0;1;1"
    robot_cap_kt = "0;0.43;0.49;0.84;0.90;1"
    robot_cap_op = "0;0;1;1;0;0"

    # Typewriter clipPath math — tagline (centered below name)
    tag_fs = 10.8
    tag_est_w = est_mono_width(tagline, tag_fs) + 18.0
    tag_clip_x = left_center - tag_est_w / 2.0
    tag_clip_y = tagline_y - 14.0

    # Typewriter clipPath math — bottom prompt line (vector chevron + exact mono measurement)
    cmd_fs = 11.4
    cmd_x = 40.0
    cmd_text = "morph --human --robot --4k"
    cmd_w = est_mono_width(cmd_text, cmd_fs)
    cmd_clip_w = cmd_w + 6.0
    cursor_start_x = cmd_x + 2.0
    cursor_end_x = cmd_x + cmd_w + 10.0  # guaranteed clearance AFTER final glyph on all fonts
    cmd_y = bar_y + 28.0
    cmd_dur = "0.85s"
    cmd_begin = "0s"

    # Header bar clean minimalist title
    header_title = f"{prompt_label} — zsh"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(display_name)} — Animated Human/Robot Terminal Profile">
  <title>{html.escape(display_name)} — Terminal Profile</title>
  <defs>
    <!-- Ambient studio aura behind portrait frame -->
    <radialGradient id="humanGlow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t['glow_human_op']}"/>
      <stop offset="62%" stop-color="{accent}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="robotGlow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="{t['glow_robot_op']}"/>
      <stop offset="62%" stop-color="{t['cyber']}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </radialGradient>

    <!-- Biometric scan beam gradients -->
    <linearGradient id="beamGrad-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="0"/>
      <stop offset="14%" stop-color="{t['cyber']}" stop-opacity="0.92"/>
      <stop offset="50%" stop-color="{t['beam_core']}" stop-opacity="1"/>
      <stop offset="86%" stop-color="{accent}" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beamSheen-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['cyber']}" stop-opacity="0"/>
      <stop offset="46%" stop-color="{t['cyber']}" stop-opacity="{t['beam_sheen_op']}"/>
      <stop offset="50%" stop-color="{t['beam_core']}" stop-opacity="0.28"/>
      <stop offset="54%" stop-color="{accent}" stop-opacity="{t['beam_sheen_op']}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>

    <!-- Surface & hairline shimmer gradients -->
    <linearGradient id="headerBg-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['surface']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="topShimmer-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="dividerPulse-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t['cyber']}" stop-opacity="0"/>
    </linearGradient>

    <filter id="beamBlur-{theme_name}" x="-10%" y="-250%" width="120%" height="600%">
      <feGaussianBlur stdDeviation="3.4"/>
    </filter>

    <!-- Rounded outer portrait mask + synchronized morph wipe clipPaths -->
    <clipPath id="portraitFrameClip-{theme_name}">
      <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" rx="{port_rx:.1f}" ry="{port_rx:.1f}"/>
    </clipPath>
    <clipPath id="humanClip-{theme_name}">
      <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}">
        <animate attributeName="y" keyTimes="{kt}" values="{human_clip_y_vals}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
        <animate attributeName="height" keyTimes="{kt}" values="{human_clip_h_vals}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
      </rect>
    </clipPath>
    <clipPath id="robotClip-{theme_name}">
      <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="0">
        <animate attributeName="height" keyTimes="{kt}" values="{robot_clip_h_vals}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
      </rect>
    </clipPath>

    <!-- Typewriter clipPaths -->
    <clipPath id="taglineType-{theme_name}">
      <rect x="{tag_clip_x:.1f}" y="{tag_clip_y:.1f}" width="0" height="22">
        <animate attributeName="width" from="0" to="{tag_est_w:.1f}" begin="0s" dur="0.72s" calcMode="linear" fill="freeze"/>
      </rect>
    </clipPath>
    <clipPath id="promptType-{theme_name}">
      <rect x="{cmd_x:.1f}" y="{bar_y + 12:.1f}" width="0" height="24">
        <animate attributeName="width" from="0" to="{cmd_clip_w:.1f}" begin="{cmd_begin}" dur="{cmd_dur}" calcMode="linear" fill="freeze"/>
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
        animation: fadeSlide 0.30s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .cursor {{
        animation: blink 1.05s steps(2, start) infinite;
      }}
      .status-dot {{
        animation: breathe 2.8s ease-in-out infinite;
      }}
      @keyframes fadeSlide {{
        from {{ opacity: 0; transform: translateX(4px); }}
        to {{ opacity: 1; transform: translateX(0); }}
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes breathe {{
        0%, 100% {{ opacity: 0.45; }}
        50% {{ opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .row {{ opacity: 1 !important; animation: none !important; transform: none !important; }}
        .cursor, .status-dot {{ animation: none !important; }}
      }}
    </style>
  </defs>

  <!-- Outer window frame (2x physical resolution for 4K crispness) -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.15"/>

  <!-- Minimal top bar -->
  <path d="M1,14 A13,13 0 0 1 14,1 L{w - 14},1 A13,13 0 0 1 {w - 1},14 L{w - 1},44 L1,44 Z" fill="url(#headerBg-{theme_name})"/>
  <line x1="1" y1="44" x2="{w - 1}" y2="44" stroke="{t['divider']}" stroke-width="1"/>
  <rect x="0" y="43.3" width="180" height="1.3" fill="url(#topShimmer-{theme_name})">
    <animate attributeName="x" values="-200;{w + 40}" dur="6.2s" repeatCount="indefinite"/>
  </rect>

  <!-- Clean macOS traffic dots -->
  <circle cx="24" cy="22.5" r="5" fill="#FF5F57"/>
  <circle cx="42" cy="22.5" r="5" fill="#FEBC2E"/>
  <circle cx="60" cy="22.5" r="5" fill="#28C840"/>

  <!-- Minimal centered title -->
  <text x="{w / 2}" y="26.5" text-anchor="middle" class="mono" font-size="11.2" fill="{t['muted']}" letter-spacing="0.2">{html.escape(header_title)}</text>

  <!-- Subtle minimal green breathing status dot -->
  <circle class="status-dot" cx="{w - 24}" cy="22.5" r="3.1" fill="{t['status']}"/>

  <!-- Ambient studio glow behind portrait frame (amber <-> sky-blue) -->
  <ellipse cx="{left_center:.1f}" cy="{port_y + port_h * 0.5:.1f}" rx="148" ry="184" fill="url(#humanGlow-{theme_name})">
    <animate attributeName="opacity" keyTimes="{kt}" values="{human_glow_op}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="{left_center:.1f}" cy="{port_y + port_h * 0.5:.1f}" rx="148" ry="184" fill="url(#robotGlow-{theme_name})">
    <animate attributeName="opacity" keyTimes="{kt}" values="{robot_glow_op}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
  </ellipse>

  <!-- Portrait dark studio backing -->
  <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" rx="{port_rx:.1f}" fill="{t['frame_bg']}"/>

  <!-- Photorealistic HUMAN <-> ROBOT Morph Stage (clipped cleanly to rx=12 frame) -->
  <g clip-path="url(#portraitFrameClip-{theme_name})">
    <g clip-path="url(#humanClip-{theme_name})">
      <image x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" preserveAspectRatio="xMidYMid slice" xlink:href="{human_uri}"/>
    </g>
    <g clip-path="url(#robotClip-{theme_name})">
      <image x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" preserveAspectRatio="xMidYMid slice" xlink:href="{robot_uri}"/>
    </g>

    <!-- Synchronized razor-sharp horizontal biometric scan beam -->
    <g opacity="0">
      <animate attributeName="opacity" keyTimes="{beam_kt}" values="{beam_op_vals}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
      <g transform="translate(0 {port_y:.1f})">
        <animateTransform attributeName="transform" type="translate" keyTimes="{beam_kt}" values="{beam_translate_vals}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
        <rect x="{port_x:.1f}" y="-14" width="{port_w:.1f}" height="28" fill="url(#beamSheen-{theme_name})"/>
        <rect x="{port_x:.1f}" y="-3" width="{port_w:.1f}" height="6" fill="url(#beamGrad-{theme_name})" filter="url(#beamBlur-{theme_name})"/>
        <rect x="{port_x:.1f}" y="-0.9" width="{port_w:.1f}" height="1.8" fill="url(#beamGrad-{theme_name})"/>
      </g>
    </g>

    <!-- Subtle inner top highlight for editorial hardware polish -->
    <line x1="{port_x + 12:.1f}" y1="{port_y + 0.7:.1f}" x2="{port_x + port_w - 12:.1f}" y2="{port_y + 0.7:.1f}" stroke="{t['sheen_top']}" stroke-width="1"/>
  </g>

  <!-- Hairline portrait frame border gently shifting amber <-> sky-blue -->
  <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" rx="{port_rx:.1f}" fill="none" stroke="{t['frame_border']}" stroke-width="1"/>
  <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" rx="{port_rx:.1f}" fill="none" stroke="{accent}" stroke-width="1" opacity="0.28">
    <animate attributeName="opacity" keyTimes="{kt}" values="0.28;0.28;0;0;0.28" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
  </rect>
  <rect x="{port_x:.1f}" y="{port_y:.1f}" width="{port_w:.1f}" height="{port_h:.1f}" rx="{port_rx:.1f}" fill="none" stroke="{t['cyber']}" stroke-width="1" opacity="0">
    <animate attributeName="opacity" keyTimes="{kt}" values="0;0;0.34;0.34;0" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
  </rect>

  <!-- Clean Identity Caption below Portrait (zero pill boxes!) -->
  <text x="{left_center:.1f}" y="{name_y:.1f}" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{t['text']}" letter-spacing="-0.25">{html.escape(display_name)}</text>

  <!-- Typewriter reveal tagline -->
  <g clip-path="url(#taglineType-{theme_name})">
    <text x="{left_center:.1f}" y="{tagline_y:.1f}" text-anchor="middle" class="mono" font-size="{tag_fs}" fill="{t['muted']}">{html.escape(tagline)}</text>
  </g>

  <!-- Minimal hairline accent bar + crossfading status caption (no pill box) -->
  <rect x="{left_center - 18:.1f}" y="{hairline_y:.1f}" width="36" height="1.5" rx="0.75" fill="{accent}">
    <animate attributeName="fill" keyTimes="{kt}" values="{accent};{accent};{t['cyber']};{t['cyber']};{accent}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
  </rect>

  <g opacity="1">
    <animate attributeName="opacity" keyTimes="{human_cap_kt}" values="{human_cap_op}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
    <text x="{left_center:.1f}" y="{status_y:.1f}" text-anchor="middle" class="mono" font-size="10.2" fill="{accent}" letter-spacing="0.45">Human · Builder</text>
  </g>
  <g opacity="0">
    <animate attributeName="opacity" keyTimes="{robot_cap_kt}" values="{robot_cap_op}" dur="{dur}" calcMode="linear" repeatCount="indefinite"/>
    <text x="{left_center:.1f}" y="{status_y:.1f}" text-anchor="middle" class="mono" font-size="10.2" fill="{t['cyber']}" letter-spacing="0.45">Robot · AI Core</text>
  </g>

  <!-- Subtle vertical column divider + quiet traveling shimmer -->
  <line x1="{divider_x}" y1="68" x2="{divider_x}" y2="{bar_y - 24}" stroke="{t['divider']}" stroke-width="1"/>
  <rect x="{divider_x - 0.65}" y="68" width="1.3" height="72" fill="url(#dividerPulse-{theme_name})">
    <animate attributeName="y" values="68;{bar_y - 96};68" dur="7.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.9;0.9;0" dur="7.6s" repeatCount="indefinite"/>
  </rect>

  <!-- Right column neofetch rows with inline vector icons -->
  {"".join(rows_svg)}

  <!-- Minimal bottom command prompt bar (clean — no corner text noise) -->
  <line x1="1" y1="{bar_y}" x2="{w - 1}" y2="{bar_y}" stroke="{t['divider']}" stroke-width="1"/>
  <path d="M24,{cmd_y - 7.5:.1f} L28.5,{cmd_y - 3.5:.1f} L24,{cmd_y + 0.5:.1f}" fill="none" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <g clip-path="url(#promptType-{theme_name})">
    <text x="{cmd_x:.1f}" y="{cmd_y:.1f}" class="mono" font-size="{cmd_fs}" fill="{t['muted']}">morph <tspan fill="{t['text']}">--human --robot --4k</tspan></text>
  </g>
  <rect class="cursor" x="{cursor_start_x:.1f}" y="{cmd_y - 10.2:.1f}" width="6.5" height="12.5" rx="1" fill="{accent}">
    <animate attributeName="x" from="{cursor_start_x:.1f}" to="{cursor_end_x:.1f}" begin="{cmd_begin}" dur="{cmd_dur}" calcMode="linear" fill="freeze"/>
  </rect>
</svg>
'''


def main() -> None:
    config = load_config()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    human_uri = encode_jpeg_data_uri(HUMAN_PORTRAIT_PATH)
    robot_uri = encode_jpeg_data_uri(ROBOT_PORTRAIT_PATH)

    username = os.environ.get("GITHUB_USERNAME") or config.get("username", "")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    stats = fetch_github_stats(username, token)

    for theme_name in ("dark", "light"):
        svg = render_svg(config, stats, theme_name, human_uri, robot_uri)
        out = ASSETS_DIR / f"terminal-{theme_name}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
