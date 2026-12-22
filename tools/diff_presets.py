"""Compare two Clearframe presets side-by-side (token diffs + WCAG/APCA/CVD metrics)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parent
for _cand in (str(_HERE), str(_REPO_ROOT / "src")):
    if _cand not in sys.path:
        sys.path.insert(0, _cand)

from clearframe_core.contrast_lib import audit_preset  # noqa: E402

KEY_METRICS: tuple[tuple[str, str], ...] = (
    ("sidebarBgRatio", "Sidebar WCAG Ratio"),
    ("sidebarBgApca", "Sidebar APCA Lc"),
    ("aiCardBgRatio", "AI Card WCAG Ratio"),
    ("aiCardBgApca", "AI Card APCA Lc"),
    ("bgRatio", "Chat Bubble WCAG Ratio"),
    ("bgApca", "Chat Bubble APCA Lc"),
    ("cardSelectedDelta", "Selected Card Delta"),
    ("bubbleAiSeparation", "Bubble/AI Separation"),
    ("deutanBubbleAiSeparation", "Deutan CVD Separation"),
)


def _load_presets(themes_path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(themes_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("presets"), dict):
        return data["presets"]
    if isinstance(data, dict):
        return data
    raise ValueError(f"Unsupported themes JSON structure in {themes_path}")


def _resolve_preset_name(presets: dict[str, dict[str, Any]], query: str) -> str | None:
    if query in presets:
        return query
    lowered = query.strip().lower()
    for name in presets:
        if name.lower() == lowered:
            return name
    return None


def compare_presets(
    name_a: str,
    body_a: dict[str, Any],
    name_b: str,
    body_b: dict[str, Any],
) -> dict[str, Any]:
    """Compute token differences and readability metric deltas between two presets."""
    audit_a = audit_preset(name_a, body_a)
    audit_b = audit_preset(name_b, body_b)

    all_keys = sorted(set(body_a.keys()) | set(body_b.keys()))
    token_diffs: list[dict[str, Any]] = []
    for key in all_keys:
        val_a = body_a.get(key)
        val_b = body_b.get(key)
        if val_a != val_b:
            token_diffs.append({"key": key, "a": val_a, "b": val_b})

    metrics_a = audit_a.get("metrics", {})
    metrics_b = audit_b.get("metrics", {})
    metric_rows: list[dict[str, Any]] = []
    for metric_key, label in KEY_METRICS:
        va = metrics_a.get(metric_key)
        vb = metrics_b.get(metric_key)
        delta: float | None = None
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            delta = round(float(vb) - float(va), 2)
        metric_rows.append(
            {
                "key": metric_key,
                "label": label,
                "a": va,
                "b": vb,
                "delta": delta,
            }
        )

    return {
        "presetA": name_a,
        "presetB": name_b,
        "passedA": bool(audit_a.get("passed")),
        "passedB": bool(audit_b.get("passed")),
        "changedTokenCount": len(token_diffs),
        "tokenDiffs": token_diffs,
        "metrics": metric_rows,
    }


def _format_markdown(report: dict[str, Any]) -> str:
    a = report["presetA"]
    b = report["presetB"]
    lines = [
        f"## Clearframe Preset Diff: `{a}` vs `{b}`",
        "",
        f"- **{a}**: {'PASS' if report['passedA'] else 'FAIL'}",
        f"- **{b}**: {'PASS' if report['passedB'] else 'FAIL'}",
        f"- **Changed tokens**: {report['changedTokenCount']}",
        "",
        "### Readability Metrics",
        "",
        f"| Metric | {a} | {b} | Delta |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for row in report["metrics"]:
        delta = f"{row['delta']:+.2f}" if isinstance(row["delta"], (int, float)) else "-"
        lines.append(f"| {row['label']} | {row['a']} | {row['b']} | {delta} |")
    if report["tokenDiffs"]:
        lines.extend(
            [
                "",
                "### Changed Tokens",
                "",
                f"| Token | {a} | {b} |",
                "| :--- | :--- | :--- |",
            ]
        )
        for diff in report["tokenDiffs"]:
            lines.append(f"| `{diff['key']}` | `{diff['a']}` | `{diff['b']}` |")
    return "\n".join(lines)


def _format_text(report: dict[str, Any]) -> str:
    a = report["presetA"]
    b = report["presetB"]
    lines = [
        f"Clearframe Preset Diff: {a} ({'PASS' if report['passedA'] else 'FAIL'}) "
        f"vs {b} ({'PASS' if report['passedB'] else 'FAIL'})",
        f"Changed tokens: {report['changedTokenCount']}",
        "",
        "Readability Metrics:",
    ]
    for row in report["metrics"]:
        delta = f" ({row['delta']:+.2f})" if isinstance(row["delta"], (int, float)) else ""
        lines.append(f"  - {row['label']:<26} {str(row['a']):>8} -> {str(row['b']):>8}{delta}")
    if report["tokenDiffs"]:
        lines.append("")
        lines.append("Changed Tokens:")
        for diff in report["tokenDiffs"]:
            lines.append(f"  - {diff['key']}: {diff['a']!r} -> {diff['b']!r}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare two Clearframe presets side-by-side (tokens + WCAG/APCA/CVD metrics)."
    )
    parser.add_argument("preset_a", help="First preset name (e.g. 'Deep Ink')")
    parser.add_argument("preset_b", help="Second preset name (e.g. 'Violet Dusk')")
    parser.add_argument(
        "--themes",
        type=Path,
        default=_REPO_ROOT / "themes" / "themes.json",
        help="Path to themes.json",
    )
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--markdown", action="store_true", help="Output Markdown comparison table")
    args = parser.parse_args(argv)

    if not args.themes.is_file():
        print(f"Error: themes file not found: {args.themes}", file=sys.stderr)
        return 1

    presets = _load_presets(args.themes)
    resolved_a = _resolve_preset_name(presets, args.preset_a)
    resolved_b = _resolve_preset_name(presets, args.preset_b)
    if resolved_a is None or resolved_b is None:
        missing = args.preset_a if resolved_a is None else args.preset_b
        available = ", ".join(presets.keys())
        print(f"Error: unknown preset {missing!r}. Available: {available}", file=sys.stderr)
        return 1

    report = compare_presets(resolved_a, presets[resolved_a], resolved_b, presets[resolved_b])
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif args.markdown:
        print(_format_markdown(report))
    else:
        print(_format_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
