# Changelog

All notable changes to **Clearframe (`agy-readglass`)** are documented here.

## [2.2.0] - 2026-12-23

### Added
- **Side-by-Side Preset Diff (`tools/diff_presets.py`):** Compare any two Clearframe presets with token diffs and WCAG 2.1, APCA Lc, and CVD separation metric deltas in plain text, `--markdown`, or `--json`.
- **CSS Custom Properties, Tailwind v4 & W3C Design Tokens Exporter (`tools/export_css_vars.py`):** Export any single preset or `--all` presets as `:root[data-clearframe-theme="..."]` CSS variables (`--format css`), Tailwind CSS v4 `@theme` tokens (`--format tailwind`), or W3C Design Tokens JSON (`--format tokens-json`).
- **Tests (`tests/test_diff_and_export.py`):** Unit tests covering preset comparison outputs, error handling, CSS/Tailwind/W3C Design Tokens exports, and file output generation.

## [2.1.0] - 2026-12-11

### Added
- **Bilingual Documentation (`README.md` + `README.vi.md`):** Promoted English as the primary `README.md` with a dedicated Vietnamese `README.vi.md` and top-level language switcher.
- **Cross-Platform CI Matrix (`.github/workflows/validate.yml`):** Expanded validation workflow to run unit tests, pack/skill/swatch sync checks, and the WCAG/APCA contrast gate on both `ubuntu-latest` and `windows-latest` with Node 24 actions runtime enabled.

## [2.0.0] - 2026-11-29

### Added
- **Preset #7 (`Violet Dusk`) + 3 MIT abstract SVG wallpapers:** bundled `themes/assets/wallpapers/violet-mist.svg`, `amber-horizon.svg`, and `paper-sage.svg` alongside `themes/packs/violet-dusk.json` (`Deep Ink` remains default #1).
- **3-Zone Wallpaper Probe & OKLCH Accent Extractor (`src/clearframe_core/wallpaper_probe.py`):** pure-Python PNG/BMP/PPM/SVG pixel & gradient parser measuring Sidebar (left 22%), Welcome (center), and Chat (right 78%) zones, computing `recommendedScrimAlpha` and top 2 OKLCH-clamped accents (`C <= 0.145`).
- **Welcome Scrim Contrast Gate (`src/clearframe_core/contrast_lib.py` & `tools/audit_repair.py`):** validates `uiTextColor` over `scrimOpacity` + `overlayRgb` (`>= 4.5:1`) and checks `frameBg` composer stops when `wallpaper` is set.
- **`tools/set_wallpaper.py`:** single-command wallpaper attachment with asset copy containment, `--match-accents`, `--scrim`, `--set-default`, `.bak` backup, and AA/AAA enforcement (`install_pack.py` also copies referenced `wallpaper`/`sticker` assets into `assets/`).
- **`tools/live_apply.py`:** pure-Python RFC 6455 loopback-only (`127.0.0.1`) CDP live injector/previewer (Data URI SVG/PNG embedding, radial Welcome scrim, `--clear` cleanup, zero `backdrop-filter`, zero `app.asar` changes, zero daemon).
- **Web Studio v2 (`docs/index.html`):** `Chat View | Welcome View` switcher, 3 built-in SVG wallpapers, `Scrim Darkness` slider, `Match Accents` OKLCH button, and live `Welcome Scrim` telemetry.
- **`SECURITY.md`:** explicit documentation of loopback-only CDP rules, CSP/asar boundaries, and `.bak`/JSONC safety guarantees.

## [1.1.0] - 2026-11-27

### Added
- `tools/shift_preset.py`: circadian and named work-shift preset switcher (`morning`, `deep`, `review`, `night`, `screenshot`, `mint`) with `--dry-run`, `--time`, and `.bak` backup.
- `src/clearframe_core/env_paths.py`: non-destructive Antigravity IDE/CLI/skills path detection integrated into `tools/doctor.py` and `tools/export_ide_sync.py --detect-settings`.
- Interactive Web Studio (`docs/index.html`) upgrades: mobile-first preview ordering (`<= 980px`), VI/EN language toggle, in-browser OKLCH + Dark/Light harmony lab, 2-zone P90 wallpaper analysis with 1-click alpha auto-fix, Paste & Rescue `themes.json` fixer, full 25+ key IDE sync + CVD diff preview, and `mod-v2` JSON export.
- `docs/assets/social-preview.png` (`1280x640`) + Open Graph / Twitter Card metadata in `docs/index.html`.
- `CONTRIBUTING.md`, `CHANGELOG.md`, and live GitHub Actions CI badge in `README.md`.

## [1.0.0] - 2026-11-26

### Added
- Initial release with 6 work-session presets (`Deep Ink` #1, `Review Split`, `Lantern Hour`, `Mekong Morning`, `Screenshot Clean`, `Delta Mint`) and minimal geometric `themes/assets/lantern-mark.svg`.
- 4-layer readability engine (`WCAG 2.1`, `APCA 0.98G`, anti-halation guardrail, Machado 2009 CVD separation) and pure-Python OKLCH scaffolder + wallpaper zone probe.
- 3 standalone Agent Skills (`clearframe-theme`, `clearframe-audit`, `clearframe-ide-sync`) + `plugin.json` + GitHub Actions validation workflow.
