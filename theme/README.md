# Theme system

This folder contains a small, swappable palette system for the Hyprland-based setup.

- Palettes live in `palettes/*.toml`.
- `themegen.py` applies a palette to multiple apps by rewriting the relevant dotfiles:
  - Hyprland (`dotfiles/hypr/themes/colors.conf`)
  - foot (`dotfiles/foot/foot.ini` color section)
  - anyrun (`dotfiles/anyrun/style.css` root variables)
  - mpv (`dotfiles/mpv/mpv.conf` OSD/sub colors)
  - qt6ct (`dotfiles/qt6ct/*`)
  - Zen Browser imports (`dotfiles/zen-theme/*`)

Palette generation uses OKLCH (perceptual color space) for the accent colors and chooses readable
foreground colors using WCAG contrast checks.

## Usage

- List palettes: `theme-apply --list`
- Apply a palette: `theme-apply mocha-pink`

## Zen Browser

After generating `zen-userChrome.css`/`zen-userContent.css`, run `dotfiles/zen-theme/install.sh` once
to add the `@import` lines into your Zen profile(s).
