"""Attach a custom wallpaper image to any Clearframe preset with 3-zone scrim & contrast safety."""

from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parent
for _cand in (str(_HERE), str(_REPO_ROOT / "src")):
    if _cand not in sys.path:
        sys.path.insert(0, _cand)

try:
    from contrast_lib import audit_preset, clamp, extract_color_stops, hex_to_rgb  # type: ignore[import-not-found]
    from wallpaper_probe import analyze_wallpaper  # type: ignore[import-not-found]
except ImportError:
    from clearframe_core.contrast_lib import audit_preset, clamp, extract_color_stops, hex_to_rgb
    from clearframe_core.wallpaper_probe import analyze_wallpaper


def _slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-") or "custom-wallpaper"


def _rgba_str(rgb: tuple[float, float, float], alpha: float) -> str:
    return f"rgba({round(rgb[0])}, {round(rgb[1])}, {round(rgb[2])}, {clamp(alpha, 0.0, 1.0):.2f})"


def _bump_surface(css_value: str, min_alpha: float) -> str:
    stops = extract_color_stops(css_value)
    r, g, b, a = stops[0]
    if "gradient" in css_value.lower() and len(stops) >= 2:
        r2, g2, b2, a2 = stops[1]
        return (
            f"linear-gradient(145deg, {_rgba_str((r, g, b), max(a, min_alpha))} 0%, "
            f"{_rgba_str((r2, g2, b2), max(a2, min_alpha))} 100%)"
        )
    return _rgba_str((r, g, b), max(a, min_alpha))


def apply_wallpaper_to_preset(
    preset: dict[str, Any],
    preset_name: str,
    image_path: Path,
    dest_dir: Path,
    match_accents: bool = False,
    scrim_override: float | None = None,
    copy_image: bool = True,
    dry_run: bool = False,
) -> tuple[dict[str, Any], dict[str, Any], Path]:
    """Analyze image_path, update preset wallpaper/scrim/alphas, and copy asset safely."""
    is_light = bool(preset.get("isLight", False))
    mode = "light" if is_light else "dark"
    report = analyze_wallpaper(image_path, mode=mode)

    updated = copy.deepcopy(preset)
    slug = _slugify(image_path.stem)
    rel_wp = Path("assets") / "wallpapers" / f"{slug}{image_path.suffix.lower()}"
    dest_file = dest_dir / rel_wp

    if copy_image and not dry_run and image_path.resolve() != dest_file.resolve():
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(image_path, dest_file)

    updated["wallpaper"] = rel_wp.as_posix()
    updated["overlayRgb"] = report["recommendedOverlayRgb"]
    updated["sidebarEnhanceText"] = True
    updated["scrimOpacity"] = round(
        clamp(scrim_override, 0.25, 0.85) if scrim_override is not None else report["recommendedScrimAlpha"],
        2,
    )

    updated["sidebarBg"] = _bump_surface(updated["sidebarBg"], max(0.84, report["recommendedSidebarAlpha"]))
    updated["aiCardBg"] = _bump_surface(updated["aiCardBg"], max(0.86, report["recommendedAiCardAlpha"]))
    if "headerBg" in updated:
        updated["headerBg"] = _bump_surface(updated["headerBg"], max(0.86, report["recommendedSidebarAlpha"]))

    if match_accents:
        pri_hex = report["recommendedPrimary"]
        sec_hex = report["recommendedSecondary"]
        pri_rgb = hex_to_rgb(pri_hex)
        sec_rgb = hex_to_rgb(sec_hex)
        updated["primary"] = pri_hex
        updated["secondary"] = sec_hex
        updated["glow"] = _rgba_str(pri_rgb, 0.14)
        updated["secondaryGlow"] = _rgba_str(sec_rgb, 0.10)
        updated["frameBg"] = f"linear-gradient(135deg, {_rgba_str(pri_rgb, 0.34)} 0%, {_rgba_str(sec_rgb, 0.24)} 100%)"
        updated["borderColor"] = _rgba_str(pri_rgb, 0.34)
        updated["aiCardBorder"] = _rgba_str(pri_rgb, 0.20)
        updated["pillBorder"] = _rgba_str(pri_rgb, 0.26)
        updated["pillHoverBg"] = _rgba_str(pri_rgb, 0.18)
        updated["sidebarHoverBg"] = _rgba_str(pri_rgb, 0.14)

    # Guarantee AA/AAA even on extreme bright zones
    for _ in range(8):
        res = audit_preset(preset_name, updated)
        if res["passed"]:
            break
        updated["scrimOpacity"] = min(0.85, round(float(updated["scrimOpacity"]) + 0.04, 2))
        updated["sidebarBg"] = _bump_surface(updated["sidebarBg"], 0.94)
        updated["aiCardBg"] = _bump_surface(updated["aiCardBg"], 0.94)

    return updated, report, dest_file


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Attach a personal wallpaper safely to a Clearframe preset")
    parser.add_argument("--image", required=True, type=Path, help="Path to wallpaper image (PNG/BMP/PPM/SVG/JPG)")
    parser.add_argument("--preset", default=None, help="Preset name inside --target themes.json (default: first)")
    parser.add_argument("--pack", type=Path, default=None, help="Single pack JSON to update (instead of --target)")
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Target agy-theme themes.json (defaults to repo themes/themes.json if neither --pack nor --target set)",
    )
    parser.add_argument("--match-accents", action="store_true", help="Re-tint accents & frameBg from image OKLCH palette")
    parser.add_argument("--scrim", type=float, default=None, help="Override scrim opacity (0.25-0.85)")
    parser.add_argument("--set-default", action="store_true", help="Promote updated preset to default entry")
    parser.add_argument("--no-copy", action="store_true", help="Do not copy image file into assets/wallpapers/")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying disk")
    args = parser.parse_args(argv)

    if not args.image.exists():
        print(f"Image not found: {args.image}", file=sys.stderr)
        return 1

    try:
        if args.pack:
            raw = json.loads(args.pack.read_text(encoding="utf-8"))
            p_name = raw.get("name") or args.preset or args.pack.stem
            body = {k: v for k, v in raw.items() if k != "name"}
            dest_dir = args.pack.parent.parent if args.pack.parent.name == "packs" else args.pack.parent
            updated, report, dest_file = apply_wallpaper_to_preset(
                body,
                p_name,
                args.image,
                dest_dir,
                match_accents=args.match_accents,
                scrim_override=args.scrim,
                copy_image=not args.no_copy,
                dry_run=args.dry_run,
            )
            audit = audit_preset(p_name, updated)
            if not args.dry_run:
                out_obj = {"name": p_name, **updated} if "name" in raw else updated
                shutil.copy2(args.pack, args.pack.with_suffix(args.pack.suffix + ".bak"))
                args.pack.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        else:
            target = args.target or (_REPO_ROOT / "themes" / "themes.json")
            raw = json.loads(target.read_text(encoding="utf-8"))
            is_mod_v2 = "presets" in raw and isinstance(raw["presets"], dict)
            presets = raw["presets"] if is_mod_v2 else raw
            p_name = args.preset or (raw.get("defaultTheme") if is_mod_v2 else next(iter(presets)))
            if p_name not in presets:
                raise KeyError(f"Preset {p_name!r} not found in {target}")
            updated, report, dest_file = apply_wallpaper_to_preset(
                presets[p_name],
                p_name,
                args.image,
                target.parent,
                match_accents=args.match_accents,
                scrim_override=args.scrim,
                copy_image=not args.no_copy,
                dry_run=args.dry_run,
            )
            audit = audit_preset(p_name, updated)
            if not args.dry_run:
                if is_mod_v2:
                    new_presets = dict(presets)
                    new_presets[p_name] = updated
                    out_obj = {**raw, "presets": new_presets}
                    if args.set_default:
                        out_obj["defaultTheme"] = p_name
                else:
                    if args.set_default:
                        out_obj = {p_name: updated}
                        for k, v in presets.items():
                            if k != p_name:
                                out_obj[k] = v
                    else:
                        out_obj = dict(presets)
                        out_obj[p_name] = updated
                shutil.copy2(target, target.with_suffix(target.suffix + ".bak"))
                target.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"set_wallpaper failed: {exc}", file=sys.stderr)
        return 1

    tag = "DRY-RUN" if args.dry_run else "APPLIED"
    print(f"[{tag}] Wallpaper attached to {p_name!r}: {updated['wallpaper']} (asset -> {dest_file})")
    print(
        f"  scrimOpacity={updated['scrimOpacity']:.2f} | welcome={audit['metrics'].get('welcomeScrimRatio')} | "
        f"sidebar={audit['metrics'].get('sidebarBgRatio')} | aiCard={audit['metrics'].get('aiCardBgRatio')}"
    )
    if args.match_accents:
        print(f"  OKLCH accents matched: primary={report['recommendedPrimary']}, secondary={report['recommendedSecondary']}")
    return 0 if audit["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
