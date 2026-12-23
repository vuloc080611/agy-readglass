# Clearframe (`agy-readglass`)

> Work-session glass themes for Google Antigravity — contrast-verified for 8-hour readability.
>
> **Language:** **🇺🇸 English** | [🇻🇳 Tiếng Việt](./README.vi.md)

[![Validate Clearframe](https://github.com/vuloc080611/agy-readglass/actions/workflows/validate.yml/badge.svg)](https://github.com/vuloc080611/agy-readglass/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-e0a45a.svg)](./LICENSE)
[![Python Stdlib Only](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3ecf8e)](./src/clearframe_core)

---

## Why Clearframe?

Many glass themes look eye-catching for the first 5 minutes, but after 20 minutes of coding or reviewing diffs, sidebar labels, timestamps, and AI cards wash into the background or cause dark-mode halation (especially noticeable on diacritic-rich scripts such as Vietnamese `ệ, ợ, ẫ, ữ`).

**Clearframe** is a **work-session preset pack + readability audit/repair engine + wallpaper OKLCH toolkit + 3 Agent Skills** built on a **Zero-Daemon Hybrid** architecture (no `app.asar` binary patching, no background daemon):

- **7 Work-Session Presets (`Deep Ink` default):** 6 distraction-free presets tuned for deep coding, diff review, and daylight work, plus **Violet Dusk** bundled with MIT abstract SVG wallpapers and a verified Welcome scrim.
- **4-Layer Readability Gate + Welcome Scrim:** Every preset is automatically verified with **WCAG 2.1 AA/AAA** (blended across `overlayRgb`, every gradient stop, and Welcome `scrimOpacity`), **APCA 0.98G**, **Anti-Halation** limits, and **Deuteranopia / Night Light** separation.
- **Safe Custom Wallpapers (`set_wallpaper.py`) & Theme Rescue (`audit_repair.py`):** Probes 3 brightness zones (Sidebar 22%, Welcome center, Chat 78%), extracts calm OKLCH accent pairs (`C <= 0.145`), and repairs existing `themes.json` files in place with automatic `.bak` backups.
- **Zero External Dependencies:** Every script — including PNG/BMP/PPM/SVG parsing, OKLCH math, and loopback CDP live preview — runs on **Python 3.10+ stdlib only** (no Pillow, no Cargo, no `backdrop-filter`).

![Clearframe Swatches](docs/assets/swatches.svg)

*(Auto-generated from `themes/themes.json` via `tools/render_swatches.py`. Try the **[Interactive Web Studio](https://vuloc080611.github.io/agy-readglass/)** or open [docs/index.html](docs/index.html) locally to switch all 7 presets, toggle **Chat View / Welcome View**, drop custom wallpapers, drag **Scrim Darkness**, click **Match Accents**, and export `pack.json`.)*

---

## 7 Work-Session Presets

| Preset | Work Session | Dark / Light | Primary / Secondary Accent | Ornament / Wallpaper |
| --- | --- | --- | --- | --- |
| **Deep Ink** *(default)* | Multi-hour focused coding | Dark | `#e0a45a` / `#93a0b0` | None |
| **Review Split** | Diff & long-thread reading (warm User, cool AI) | Dark | `#d4a574` / `#8aa4b8` | None |
| **Lantern Hour** | Evening work, warm low-blue palette | Dark | `#e8a15a` / `#c47a55` | `assets/lantern-mark.svg` |
| **Mekong Morning** | Daylight / bright rooms, warm paper & ink | Light | `#1f6b45` / `#8d5a2b` | None |
| **Screenshot Clean** | Demo videos & README screenshots, zero glow | Dark | `#9aa3b2` / `#6b7280` | None |
| **Delta Mint** | Single calm mint accent on neutral charcoal | Dark | `#3ecf8e` / `#8aa0b4` | None |
| **Violet Dusk** | Late night with MIT SVG wallpaper + Welcome scrim | Dark | `#b794f4` / `#e295b3` | `assets/wallpapers/violet-mist.svg` |

### Verified Contrast Telemetry (`python tools/check_contrast.py --apca --strict-ergo`)

```text
Preset               Sidebar   AI Card    Modal   Bubble    Muted   Glow  APCA(AI)  Status
------------------------------------------------------------------------------------------
Deep Ink               15.71     15.48    15.22    14.54    10.38   0.14     -92.1    PASS
Review Split           15.24     15.04    14.96    11.43    11.63   0.10     -91.8    PASS
Lantern Hour           15.45     15.15    15.20    13.48    10.97   0.16     -91.7    PASS
Mekong Morning         15.52     17.00    17.07    15.42     7.05   0.12    +102.3    PASS
Screenshot Clean       15.54     15.30    15.53    13.82     9.42   0.06     -92.8    PASS
Delta Mint             16.14     15.91    16.07    14.78    10.14   0.14     -94.4    PASS
Violet Dusk            15.69     15.46    15.67    14.16    10.06   0.14     -93.0    PASS
```

---

## Quickstart (3 Steps with `agy-theme`)

1. **Install all presets** by copying `themes/themes.json` (and `themes/assets/`) into your `agy-theme` directory — **or** merge a single preset safely (automatically copying its `wallpaper`/`sticker` assets):
   ```bash
   python tools/install_pack.py --pack themes/packs/violet-dusk.json --target <path-to-agy-theme>/themes.json --set-default
   ```
2. **Build inside your `agy-theme` directory:**
   ```bash
   agy-theme build
   ```
3. **Relaunch Antigravity:** Fully quit Antigravity (including tray) and reopen from your `--remote-debugging-port=0` shortcut. Press `Alt + Shift + T` to cycle through all 7 presets.

> **Want to preview without installing Rust?** Run `python tools/live_apply.py --preset "Violet Dusk"` to inject CSS + wallpaper over loopback CDP (`127.0.0.1`) — or install `agy-theme` from [chinhzz108/antigravity-custom-theme-rust](https://github.com/chinhzz108/antigravity-custom-theme-rust). Clearframe contains no Rust engine, no `Cargo.toml`, and never modifies `app.asar`.

---

## Included Tools (Python Stdlib Only)

### 1. Rescue Existing Wallpaper Themes (`audit_repair.py`)
Keep your favorite wallpaper while fixing unreadable sidebars, AI cards, or Welcome screens (creates `.bak` backup):
```bash
python tools/audit_repair.py --input <path-to>/themes.json --in-place --fix
```

### 2. Attach Custom Wallpapers & Scaffold OKLCH Themes
```bash
# Probe 3 brightness zones (Sidebar 22% / Welcome center / Chat 78%) of PNG/BMP/PPM/SVG
python tools/analyze_wallpaper.py path/to/wallpaper.png --mode dark

# Attach wallpaper safely with automatic scrimOpacity and OKLCH accent matching (C <= 0.145)
python tools/set_wallpaper.py --image path/to/my-bg.png --preset "Violet Dusk" --match-accents --in-place

# Scaffold a new AA-verified preset in OKLCH space
python tools/scaffold_theme.py --name "Rainy Porch" --primary "#d4a574" --secondary "#8aa4b8" --output themes/packs/rainy-porch.json
```

### 3. Live Preview via Loopback CDP (`live_apply.py` — Zero-Daemon)
```bash
python tools/live_apply.py --preset "Violet Dusk"
# Remove live style anytime:
python tools/live_apply.py --clear
```

### 4. Sync Antigravity IDE Colors (`export_ide_sync.py`)
Generate `"workbench.colorCustomizations"` matching your active preset, with `>= 3:1` scrollbar contrast and `--cvd-safe` blue/amber diffs:
```bash
python tools/export_ide_sync.py --preset "Deep Ink" --cvd-safe
python tools/doctor.py
```

### 5. Circadian Shift Switcher, Preset Diff & CSS/Tailwind Export
```bash
python tools/shift_preset.py --shift night --target <path-to>/themes.json
python tools/sync_packs.py --format mod-v2 --output dist/themes-mod-v2.json
python tools/diff_presets.py "Deep Ink" "Violet Dusk" --markdown
python tools/export_css_vars.py --all --format css --output dist/clearframe.css
python tools/export_css_vars.py "Deep Ink" --format tailwind
python tools/export_css_vars.py "Deep Ink" --format tokens-json --output dist/deep-ink.tokens.json
```

---

## Install Agent Skills (Antigravity / Cursor / Claude Code)

3 standalone skills are bundled in `skills/`:
- `clearframe-theme`: Pick a work-session preset or generate an AA/APCA-verified theme from a wallpaper or mood.
- `clearframe-audit`: Audit and repair readability issues in any `themes.json`.
- `clearframe-ide-sync`: Export matching editor, tab, terminal, scrollbar, and diff colors.

**Install:**
- Antigravity Plugin CLI: `agy plugin install https://github.com/vuloc080611/agy-readglass`
- `skills.sh` CLI: `npx skills add vuloc080611/agy-readglass`
- Or copy `skills/clearframe-*` into `.agents/skills/` or `~/.gemini/antigravity/skills/`.

---

## Real Antigravity Screenshots

*(Reserved for real Antigravity screenshots captured after applying presets via `agy-theme build` or `live_apply.py`. Clearframe never labels HTML/SVG mockups as real app screenshots.)*

---

## Credits & License

- Compatible with the Rust CDP theme engine **`agy-theme`** by [chinhzz108/antigravity-custom-theme-rust](https://github.com/chinhzz108/antigravity-custom-theme-rust) (rewritten from [giakiet22102006/antigravity-custom-theme-skill](https://github.com/giakiet22102006/antigravity-custom-theme-skill)).
- See [SECURITY.md](./SECURITY.md) for loopback/no-asar security guarantees, [CONTRIBUTING.md](./CONTRIBUTING.md) to submit presets, and [CHANGELOG.md](./CHANGELOG.md) for release history.
- Released under the [MIT License](./LICENSE).
