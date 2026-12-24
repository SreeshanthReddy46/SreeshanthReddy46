# Quick Setup Guide (3 Minutes)

Turn this template into your live animated GitHub profile README.

## 1. Personalize `profile.config.json`

Edit [`profile.config.json`](./profile.config.json) with your real details:
- `username`, `display_name`, `prompt_label`, `tagline`
- `accent_color` (default `#F5A623` warm amber) & `accent_light` (`#B45309`)
- `sections`: System, Highlights, Contact, Education, and GitHub Stats
- `spotlight` + `projects`: Titles, descriptions, tags, repo URLs

Update the matching project links/descriptions inside [`README.md`](./README.md) as well.

## 2. Optional: Add Your Own ASCII Portrait & Screenshots

- **ASCII portrait:** Drop a square high-contrast portrait into `assets/avatar.png`. `scripts/generate_terminal.py` automatically converts it into shaded ASCII art when Pillow is installed (already handled by GitHub Actions).
- **Project screenshots:** Replace `assets/project-spotlight.png` and `assets/project-1.png`–`project-3.png` with your own `16:9` screenshots.

## 3. Preview Locally

```bash
python3 scripts/generate_terminal.py
python3 scripts/generate_arcade.py
```

Open `assets/terminal-dark.svg`, `assets/terminal-light.svg`, `assets/arcade-dark.svg`, and `assets/arcade-light.svg` in any browser to verify.

## 4. Publish to GitHub

1. Create a **public** repository named **exactly the same as your GitHub username** (e.g. `octocat/octocat`).
2. Push this folder to the `main` branch.
3. Go to **Repository Settings → Actions → General → Workflow permissions** and enable **Read and write permissions**.
4. Open the **Actions** tab → select **Update Animated Profile SVGs** → click **Run workflow**.

Your profile will now auto-update both the **Terminal Card** (live repos, stars, followers, commits, streak) and the **Galaga Contribution Arcade** every 12 hours.

## Optional: Classic Snake Graph

If you ever want to switch from the Galaga shooter to the classic contribution snake (`Platane/snk`), uncomment the `schedule` block in [`.github/workflows/snake.yml`](./.github/workflows/snake.yml).
