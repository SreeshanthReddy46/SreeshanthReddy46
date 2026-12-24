# Quick Setup Guide

This repository drives Sreeshanth Reddy's GitHub profile README (`Featured Projects`, `Contribution Arcade`, animated section headers, and telemetry footer).

## Structure

- `profile.config.json` — Profile configuration (projects, arcade settings, theme accent).
- `README.md` — Layout for `Featured Projects`, `Contribution Arcade`, and minimal icon links.
- `scripts/generate_banners.py` — Generates animated section headers, icons, and cycling typewriter footer (`dark` & `light`).
- `scripts/generate_arcade.py` — Generates the 52-week Galaga contribution graph SVG (`dark` & `light`).
- `.github/workflows/profile.yml` — Auto-refreshes all SVGs every 12 hours.

## Local Preview

```bash
python3 scripts/generate_banners.py
python3 scripts/generate_arcade.py
```

Open `assets/arcade-dark.svg` or `assets/arcade-light.svg` in any browser to verify.

## Optional: Classic Snake Graph

To switch from the Galaga shooter to the classic contribution snake (`Platane/snk`), uncomment the `schedule` block in [`.github/workflows/snake.yml`](./.github/workflows/snake.yml).
