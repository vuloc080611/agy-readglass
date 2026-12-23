"""Export Clearframe theme presets to CSS Custom Properties or Tailwind v4 @theme tokens."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parent

CSS_TOKEN_MAP: tuple[tuple[str, str], ...] = (
    ("primary", "--cf-primary"),
    ("secondary", "--cf-secondary"),
    ("textColor", "--cf-text"),
    ("uiTextColor", "--cf-ui-text"),
    ("uiMutedColor", "--cf-ui-muted"),
    ("bg", "--cf-bubble-bg"),
    ("frameBg", "--cf-frame-bg"),
    ("borderColor", "--cf-border"),
    ("innerBorder", "--cf-inner-border"),
    ("sidebarBg", "--cf-sidebar-bg"),
    ("sidebarHoverBg", "--cf-sidebar-hover-bg"),
    ("aiCardBg", "--cf-ai-card-bg"),
    ("aiCardBorder", "--cf-ai-card-border"),
    ("headerBg", "--cf-header-bg"),
    ("headerBorder", "--cf-header-border"),
    ("btnBg", "--cf-btn-bg"),
    ("inputGlassBg", "--cf-input-bg"),
    ("cardBg", "--cf-card-bg"),
    ("cardSelectedBg", "--cf-card-selected-bg"),
    ("modalBg", "--cf-modal-bg"),
    ("pillBg", "--cf-pill-bg"),
    ("pillTextColor", "--cf-pill-text"),
    ("pillBorder", "--cf-pill-border"),
    ("pureBg", "--cf-canvas-bg"),
    ("glow", "--cf-glow"),
)

TAILWIND_COLOR_MAP: tuple[tuple[str, str], ...] = (
    ("primary", "--color-cf-primary"),
    ("secondary", "--color-cf-secondary"),
    ("textColor", "--color-cf-text"),
    ("uiTextColor", "--color-cf-ui-text"),
    ("uiMutedColor", "--color-cf-ui-muted"),
    ("borderColor", "--color-cf-border"),
    ("sidebarBg", "--color-cf-sidebar"),
    ("aiCardBg", "--color-cf-ai-card"),
    ("cardBg", "--color-cf-card"),
    ("cardSelectedBg", "--color-cf-card-selected"),
    ("modalBg", "--color-cf-modal"),
    ("pillBg", "--color-cf-pill"),
    ("pillTextColor", "--color-cf-pill-text"),
)


def slugify_preset(name: str) -> str:
    """Convert a preset display name (e.g. 'Deep Ink') to a CSS-safe slug ('deep-ink')."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "theme"


def render_css_preset(name: str, body: dict[str, Any], *, is_default: bool = False) -> str:
    """Render a single preset as a CSS Custom Properties block."""
    slug = slugify_preset(name)
    selector = (
        f':root,\n:root[data-clearframe-theme="{slug}"]'
        if is_default
        else f':root[data-clearframe-theme="{slug}"]'
    )
    scheme = "light" if body.get("isLight") else "dark"
    lines = [
        f"/* Clearframe preset: {name} */",
        f"{selector} {{",
        f"  color-scheme: {scheme};",
    ]
    for src_key, css_var in CSS_TOKEN_MAP:
        val = body.get(src_key)
        if isinstance(val, str) and val.strip():
            lines.append(f"  {css_var}: {val};")
    overlay = body.get("overlayRgb")
    if isinstance(overlay, str) and overlay.strip():
        lines.append(f"  --cf-overlay-rgb: {overlay};")
    lines.append("}")
    return "\n".join(lines)


def render_tailwind_preset(name: str, body: dict[str, Any]) -> str:
    """Render a single preset as a Tailwind CSS v4 @theme block."""
    lines = [
        f"/* Clearframe preset: {name} (Tailwind CSS v4 @theme) */",
        "@theme {",
    ]
    for src_key, tw_var in TAILWIND_COLOR_MAP:
        val = body.get(src_key)
        if isinstance(val, str) and val.strip():
            lines.append(f"  {tw_var}: {val};")
    lines.append("}")
    return "\n".join(lines)


def build_w3c_design_tokens(name: str, body: dict[str, Any]) -> dict[str, Any]:
    """Build a W3C Design Tokens Community Group (DTCG) JSON object for a preset."""
    color_tokens: dict[str, dict[str, Any]] = {}
    for src_key, css_var in CSS_TOKEN_MAP:
        val = body.get(src_key)
        if isinstance(val, str) and val.strip():
            token_name = css_var.removeprefix("--cf-")
            token_type = "color" if not val.startswith("linear-gradient") and not val.startswith("radial-gradient") and not val.startswith("1px ") else "string"
            color_tokens[token_name] = {
                "$value": val,
                "$type": token_type,
            }
    return {
        "$description": body.get("concept", f"Clearframe preset: {name}"),
        "mode": {"$value": "light" if body.get("isLight") else "dark", "$type": "string"},
        "tokens": color_tokens,
    }


def _load_presets(themes_path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(themes_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("presets"), dict):
        return data["presets"]
    if isinstance(data, dict):
        return data
    raise ValueError(f"Unsupported themes JSON structure in {themes_path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export Clearframe presets as CSS Custom Properties or Tailwind v4 @theme tokens."
    )
    parser.add_argument(
        "preset",
        nargs="?",
        default=None,
        help="Preset name to export (e.g. 'Deep Ink'). Omit when using --all.",
    )
    parser.add_argument("--all", action="store_true", help="Export all presets in themes.json")
    parser.add_argument(
        "--format",
        choices=("css", "tailwind", "tokens-json"),
        default="css",
        help="Output format: css (default), tailwind, or tokens-json (W3C Design Tokens)",
    )
    parser.add_argument(
        "--themes",
        type=Path,
        default=_REPO_ROOT / "themes" / "themes.json",
        help="Path to themes.json",
    )
    parser.add_argument("--output", "-o", type=Path, default=None, help="Optional file path to write output")
    args = parser.parse_args(argv)

    if not args.themes.is_file():
        print(f"Error: themes file not found: {args.themes}", file=sys.stderr)
        return 1

    presets = _load_presets(args.themes)
    if args.all:
        selected = list(presets.items())
    else:
        target = args.preset or next(iter(presets), None)
        if target is None:
            print("Error: no presets found.", file=sys.stderr)
            return 1
        resolved = next((k for k in presets if k.lower() == target.strip().lower()), None)
        if resolved is None:
            available = ", ".join(presets.keys())
            print(f"Error: unknown preset {target!r}. Available: {available}", file=sys.stderr)
            return 1
        selected = [(resolved, presets[resolved])]

    if args.format == "tokens-json":
        payload: dict[str, Any] = {
            slugify_preset(name): build_w3c_design_tokens(name, body)
            for name, body in selected
        }
        rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    else:
        blocks: list[str] = []
        for idx, (name, body) in enumerate(selected):
            if args.format == "tailwind":
                blocks.append(render_tailwind_preset(name, body))
            else:
                blocks.append(render_css_preset(name, body, is_default=(idx == 0)))
        rendered = "\n\n".join(blocks) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(f"Wrote {len(selected)} preset(s) ({args.format}) -> {args.output}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
