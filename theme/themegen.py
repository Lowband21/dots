#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path
import tomllib


REPO_ROOT = Path(__file__).resolve().parents[2]

HYPR_COLORS = REPO_ROOT / "dotfiles/hypr/themes/colors.conf"
HYPR_THEME = REPO_ROOT / "dotfiles/hypr/themes/theme.conf"
ANYRUN_CSS = REPO_ROOT / "dotfiles/anyrun/style.css"
FOOT_INI = REPO_ROOT / "dotfiles/foot/foot.ini"
MPV_CONF = REPO_ROOT / "dotfiles/mpv/mpv.conf"
QT6CT_CONF = REPO_ROOT / "dotfiles/qt6ct/qt6ct.conf"
QT6CT_COLORS = REPO_ROOT / "dotfiles/qt6ct/style-colors.conf"
ZEN_THEME_DIR = REPO_ROOT / "dotfiles/zen-theme"
ZEN_UC = ZEN_THEME_DIR / "zen-userChrome.css"
ZEN_UCT = ZEN_THEME_DIR / "zen-userContent.css"


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def _srgb_encode(linear: float) -> float:
    linear = _clamp01(linear)
    if linear <= 0.0031308:
        return 12.92 * linear
    return 1.055 * (linear ** (1.0 / 2.4)) - 0.055


def _hex_to_rgb01(hex_str: str) -> tuple[float, float, float]:
    hex_str = hex_str.strip().lstrip("#")
    if len(hex_str) != 6:
        raise ValueError(f"expected #RRGGBB, got {hex_str!r}")
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    return (r, g, b)


def _srgb_to_linear(c: float) -> float:
    c = _clamp01(c)
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def _rel_luminance(hex_color: str) -> float:
    r, g, b = _hex_to_rgb01(hex_color)
    rl, gl, bl = _srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b)
    return 0.2126 * rl + 0.7152 * gl + 0.0722 * bl


def _contrast_ratio(hex_a: str, hex_b: str) -> float:
    la = _rel_luminance(hex_a)
    lb = _rel_luminance(hex_b)
    l1, l2 = (la, lb) if la >= lb else (lb, la)
    return (l1 + 0.05) / (l2 + 0.05)


def _oklch_to_srgb01(l: float, c: float, h_deg: float) -> tuple[float, float, float]:
    h = math.radians(h_deg % 360.0)
    a = c * math.cos(h)
    b = c * math.sin(h)

    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b

    l3 = l_ * l_ * l_
    m3 = m_ * m_ * m_
    s3 = s_ * s_ * s_

    r_lin = +4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
    g_lin = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
    b_lin = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3

    r = _srgb_encode(r_lin)
    g = _srgb_encode(g_lin)
    b = _srgb_encode(b_lin)
    return (r, g, b)


def _oklch_to_hex(l: float, c: float, h_deg: float) -> str:
    # Gamut-map by reducing chroma until all channels are in-range.
    low, high = 0.0, c
    best = None
    for _ in range(18):
        mid = (low + high) / 2.0
        r, g, b = _oklch_to_srgb01(l, mid, h_deg)
        if 0.0 <= r <= 1.0 and 0.0 <= g <= 1.0 and 0.0 <= b <= 1.0:
            best = (r, g, b)
            low = mid
        else:
            high = mid
    if best is None:
        best = tuple(_clamp01(x) for x in _oklch_to_srgb01(l, 0.0, h_deg))
    r, g, b = best
    return "#{:02x}{:02x}{:02x}".format(int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


def _hex_rgba_no_hash(hex_color: str, alpha_hex: str = "ff") -> str:
    hex_color = hex_color.strip()
    if not hex_color.startswith("#"):
        raise ValueError(f"expected #RRGGBB, got {hex_color!r}")
    return hex_color[1:] + alpha_hex


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _replace_section(text: str, start_pat: str, end_pat: str, replacement: str) -> str:
    start = re.search(start_pat, text, flags=re.MULTILINE)
    if not start:
        raise ValueError(f"start pattern not found: {start_pat}")
    end = re.search(end_pat, text[start.end():], flags=re.MULTILINE)
    if not end:
        raise ValueError(f"end pattern not found: {end_pat}")
    end_idx = start.end() + end.start()
    return text[: start.end()] + replacement + text[end_idx:]


@dataclass(frozen=True)
class Palette:
    name: str
    crust: str
    mantle: str
    base: str
    surface0: str
    surface1: str
    surface2: str
    overlay0: str
    overlay1: str
    overlay2: str
    text: str
    subtext0: str
    subtext1: str
    accent: str
    accent2: str
    gtk_theme: str
    icon_theme: str
    cursor_theme: str
    cursor_size: int


def load_palette(path: Path) -> Palette:
    data = tomllib.loads(path.read_text(encoding="utf-8"))

    accent = data.get("accent", {})
    accent2 = data.get("accent2", {})

    accent_hex = _oklch_to_hex(float(accent["l"]), float(accent["c"]), float(accent["h"]))
    accent2_hex = _oklch_to_hex(float(accent2["l"]), float(accent2["c"]), float(accent2["h"]))

    gtk = data.get("gtk", {})
    return Palette(
        name=str(data["name"]),
        crust=str(data["crust"]),
        mantle=str(data["mantle"]),
        base=str(data["base"]),
        surface0=str(data["surface0"]),
        surface1=str(data["surface1"]),
        surface2=str(data["surface2"]),
        overlay0=str(data["overlay0"]),
        overlay1=str(data["overlay1"]),
        overlay2=str(data["overlay2"]),
        text=str(data["text"]),
        subtext0=str(data["subtext0"]),
        subtext1=str(data["subtext1"]),
        accent=accent_hex,
        accent2=accent2_hex,
        gtk_theme=str(gtk.get("theme", "catppuccin-mocha-mauve-standard+default")),
        icon_theme=str(gtk.get("icon_theme", "Newaita-reborn-deep-purple-dark")),
        cursor_theme=str(gtk.get("cursor_theme", "material-light-cursors")),
        cursor_size=int(gtk.get("cursor_size", 32)),
    )


def write_hypr_colors(p: Palette) -> None:
    content = f"""# Generated by dotfiles/theme/themegen.py
# Palette: {p.name}

$crust = rgba({_hex_rgba_no_hash(p.crust)})
$mantle = rgba({_hex_rgba_no_hash(p.mantle)})
$base = rgba({_hex_rgba_no_hash(p.base)})

$surface0 = rgba({_hex_rgba_no_hash(p.surface0)})
$surface1 = rgba({_hex_rgba_no_hash(p.surface1)})
$surface2 = rgba({_hex_rgba_no_hash(p.surface2)})

$overlay0 = rgba({_hex_rgba_no_hash(p.overlay0)})
$overlay1 = rgba({_hex_rgba_no_hash(p.overlay1)})
$overlay2 = rgba({_hex_rgba_no_hash(p.overlay2)})

$text = rgba({_hex_rgba_no_hash(p.text)})
$subtext0 = rgba({_hex_rgba_no_hash(p.subtext0)})
$subtext1 = rgba({_hex_rgba_no_hash(p.subtext1)})

$accent = rgba({_hex_rgba_no_hash(p.accent)})
$accent2 = rgba({_hex_rgba_no_hash(p.accent2)})
$accent_ee = rgba({_hex_rgba_no_hash(p.accent, "ee")})
$accent2_ee = rgba({_hex_rgba_no_hash(p.accent2, "ee")})
$accent_dim = rgba({_hex_rgba_no_hash(p.accent, "66")})
$accent_dim2 = rgba({_hex_rgba_no_hash(p.accent2, "55")})
"""
    _write_file(HYPR_COLORS, content)


def update_anyrun_css(p: Palette) -> None:
    css = ANYRUN_CSS.read_text(encoding="utf-8")
    replacement = (
        f"\n  --bg-color: {p.surface0};\n"
        f"  --fg-color: {p.text};\n"
        f"  --primary-color: {p.accent};\n"
        f"  --secondary-color: {p.accent2};\n"
        f"  --border-color: var(--primary-color);\n"
        f"  --selected-bg-color: var(--primary-color);\n"
        f"  --selected-fg-color: var(--bg-color);\n"
    )
    css2 = _replace_section(css, r"^:root\s*\{", r"^\}", replacement)
    ANYRUN_CSS.write_text(css2, encoding="utf-8")


def update_foot_ini(p: Palette) -> None:
    ini = FOOT_INI.read_text(encoding="utf-8")
    selection_fg = p.crust if _contrast_ratio(p.crust, p.accent) >= 4.5 else p.text
    section = f"""
alpha=0.92
foreground={p.text.lstrip('#')}
background={p.crust.lstrip('#')}

## Catppuccin Mocha base + swappable accent
regular0={p.surface1.lstrip('#')}  # surface1
regular1=f38ba8  # red
regular2=a6e3a1  # green
regular3=f9e2af  # yellow
regular4=89b4fa  # blue
regular5={p.accent.lstrip('#')}  # accent
regular6=94e2d5  # teal
regular7={p.subtext1.lstrip('#')}  # subtext1

bright0={p.surface2.lstrip('#')}   # surface2
bright1=f38ba8
bright2=a6e3a1
bright3=f9e2af
bright4=89b4fa
bright5={p.accent.lstrip('#')}
bright6=94e2d5
bright7={p.text.lstrip('#')}   # text

selection-foreground={selection_fg.lstrip('#')}
selection-background={p.accent.lstrip('#')}
urls={p.accent.lstrip('#')}
"""
    pat = r"(?ms)^\[colors\]\n.*?^\[colors2\]\n"
    if not re.search(pat, ini):
        raise ValueError("failed to locate [colors] section in foot.ini")
    ini2 = re.sub(pat, "[colors]\n" + section + "\n[colors2]\n", ini)
    FOOT_INI.write_text(ini2, encoding="utf-8")


def update_mpv_conf(p: Palette) -> None:
    conf = MPV_CONF.read_text(encoding="utf-8")
    conf = re.sub(r"^osd-color=.*$", f"osd-color={p.accent}", conf, flags=re.MULTILINE)
    conf = re.sub(r"^osd-border-color=.*$", f"osd-border-color={p.crust}", conf, flags=re.MULTILINE)
    conf = re.sub(r"^sub-color=.*$", f"sub-color={p.text}", conf, flags=re.MULTILINE)
    conf = re.sub(r"^sub-border-color=.*$", f"sub-border-color={p.crust}", conf, flags=re.MULTILINE)
    MPV_CONF.write_text(conf, encoding="utf-8")


def write_qt6ct(p: Palette) -> None:
    QT6CT_CONF.parent.mkdir(parents=True, exist_ok=True)
    QT6CT_COLORS.parent.mkdir(parents=True, exist_ok=True)

    home = Path.home()
    qt6ct_color_path = home / ".config/qt6ct/style-colors.conf"
    qt6ct = f"""[Appearance]
color_scheme_path={qt6ct_color_path}
custom_palette=true
icon_theme={p.icon_theme}
standard_dialogs=default
style=Fusion

[Fonts]
fixed="FiraCode Nerd Font Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
general="FiraCode Nerd Font Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
"""
    _write_file(QT6CT_CONF, qt6ct)

    # qt6ct expects ARGB hexes. The ordering here matches qt6ct/qt5ct common scheme format.
    # Keep neutrals from the Catppuccin Mocha base, but swap highlight/links to the palette accent.
    accent_argb = "#ff" + p.accent.lstrip("#")
    accent2_argb = "#ff" + p.accent2.lstrip("#")
    text_argb = "#ff" + p.text.lstrip("#")
    crust_argb = "#ff" + p.crust.lstrip("#")
    base_argb = "#ff" + p.base.lstrip("#")
    mantle_argb = "#ff" + p.mantle.lstrip("#")
    surface0_argb = "#ff" + p.surface0.lstrip("#")
    surface1_argb = "#ff" + p.surface1.lstrip("#")
    surface2_argb = "#ff" + p.surface2.lstrip("#")
    overlay0_argb = "#ff" + p.overlay0.lstrip("#")
    subtext0_argb = "#ff" + p.subtext0.lstrip("#")

    # Active palette (22 entries)
    active = [
        text_argb,
        surface0_argb,
        surface1_argb,
        surface2_argb,
        overlay0_argb,
        "#ff" + p.overlay1.lstrip("#"),
        text_argb,
        "#ffffffff",
        text_argb,
        base_argb,
        mantle_argb,
        crust_argb,
        accent_argb,  # highlight
        crust_argb,   # highlighted text
        accent_argb,  # link
        accent2_argb, # visited link
        mantle_argb,  # alternate base
        text_argb,    # tooltip base (kept readable)
        crust_argb,   # tooltip text
        text_argb,
        "#80" + p.text.lstrip("#"),
        accent_argb,
    ]

    disabled = [
        subtext0_argb,
        surface0_argb,
        surface1_argb,
        surface2_argb,
        overlay0_argb,
        "#ff" + p.overlay1.lstrip("#"),
        subtext0_argb,
        "#ffffffff",
        subtext0_argb,
        base_argb,
        mantle_argb,
        crust_argb,
        surface1_argb,
        subtext0_argb,
        accent_argb,
        accent2_argb,
        mantle_argb,
        subtext0_argb,
        crust_argb,
        subtext0_argb,
        "#80" + p.text.lstrip("#"),
        crust_argb,
    ]

    inactive = active.copy()

    colors = (
        "[ColorScheme]\n"
        + "active_colors=" + ", ".join(active) + "\n"
        + "disabled_colors=" + ", ".join(disabled) + "\n"
        + "inactive_colors=" + ", ".join(inactive) + "\n"
    )
    _write_file(QT6CT_COLORS, colors)


def write_zen_theme(p: Palette) -> None:
    ZEN_THEME_DIR.mkdir(parents=True, exist_ok=True)
    home = Path.home()
    import_uc = home / ".config/zen-theme/zen-userChrome.css"
    import_uct = home / ".config/zen-theme/zen-userContent.css"
    content_uc = f"""/* Generated by dotfiles/theme/themegen.py
 * Palette: {p.name}
 *
 * Install:
 * - In Zen, open `about:profiles` or `about:support` to find your profile directory.
 * - Create `<profile>/chrome/userChrome.css` (if missing) and add:
 *     @import "{import_uc}";
 * - Ensure `toolkit.legacyUserProfileCustomizations.stylesheets` is true in `about:config`.
 */

:root {{
  --lowband-crust: {p.crust};
  --lowband-base: {p.base};
  --lowband-surface0: {p.surface0};
  --lowband-text: {p.text};
  --lowband-accent: {p.accent};
  --lowband-accent2: {p.accent2};

  /* Prefer a subtle, consistent accent without saturating the whole UI */
  accent-color: var(--lowband-accent) !important;
}}

/* Selected tab / highlights */
tab[selected="true"] {{
  outline: 2px solid color-mix(in srgb, var(--lowband-accent) 75%, transparent) !important;
  outline-offset: -2px !important;
}}
"""
    content_uct = f"""/* Generated by dotfiles/theme/themegen.py
 * Palette: {p.name}
 *
 * Install:
 * - Create `<profile>/chrome/userContent.css` and add:
 *     @import "{import_uct}";
 */

:root {{
  --lowband-accent: {p.accent};
}}

::selection {{
  background: color-mix(in srgb, var(--lowband-accent) 40%, transparent) !important;
}}
"""
    _write_file(ZEN_UC, content_uc)
    _write_file(ZEN_UCT, content_uct)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--palette", required=True, help="Path to palette TOML")
    args = parser.parse_args()

    palette_path = Path(args.palette).expanduser().resolve()
    p = load_palette(palette_path)

    write_hypr_colors(p)
    update_anyrun_css(p)
    update_foot_ini(p)
    update_mpv_conf(p)
    write_qt6ct(p)
    write_zen_theme(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
