"""Pure-Python Chrome DevTools Protocol (CDP) live preview injector for Antigravity.

Connects ONLY to local loopback 127.0.0.1 (--remote-debugging-port). Does not modify
app.asar, does not bypass CSP, and does not run any background daemon.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import json
import mimetypes
import os
import socket
import struct
import sys
import urllib.parse
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parent
for _cand in (str(_HERE), str(_REPO_ROOT / "src")):
    if _cand not in sys.path:
        sys.path.insert(0, _cand)

try:
    from contrast_lib import clamp, parse_overlay_rgb  # type: ignore[import-not-found]
    from env_paths import detect_antigravity_paths  # type: ignore[import-not-found]
except ImportError:
    from clearframe_core.contrast_lib import clamp, parse_overlay_rgb
    from clearframe_core.env_paths import detect_antigravity_paths

_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
_MAX_INLINE_BYTES = 2_500_000


def _discover_port_from_devtools_file() -> int | None:
    paths = detect_antigravity_paths()
    app_dir = Path(str(paths["ideAppDir"]["path"]))
    for candidate in (app_dir / "DevToolsActivePort", Path.home() / ".antigravity" / "DevToolsActivePort"):
        if candidate.exists():
            lines = candidate.read_text(encoding="utf-8", errors="ignore").splitlines()
            if lines and lines[0].strip().isdigit():
                return int(lines[0].strip())
    return None


def _encode_image_data_uri(image_path: Path) -> str:
    raw = image_path.read_bytes()
    if len(raw) > _MAX_INLINE_BYTES:
        print(
            f"[WARN] {image_path.name} is {len(raw) / 1_000_000:.1f} MB; "
            "for 4K/heavy assets, agy-theme local HTTP server is recommended.",
            file=sys.stderr,
        )
    mime, _ = mimetypes.guess_type(str(image_path))
    if image_path.suffix.lower() == ".svg":
        mime = "image/svg+xml"
    elif not mime:
        mime = "image/png"
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_live_css(
    preset: dict[str, Any],
    wallpaper_path: Path | None = None,
    scrim_override: float | None = None,
) -> str:
    """Build non-invasive CSS rules (no backdrop-filter) for Antigravity Electron DOM."""
    is_light = bool(preset.get("isLight", False))
    ov = parse_overlay_rgb(preset.get("overlayRgb", "10, 12, 16"))
    ov_str = f"{round(ov[0])}, {round(ov[1])}, {round(ov[2])}"
    scrim_a = (
        clamp(scrim_override, 0.0, 0.90)
        if scrim_override is not None
        else float(preset.get("scrimOpacity", 0.52))
    )
    scrim_rgb = "244, 241, 234" if is_light else "10, 12, 16"

    wp_css = ""
    if wallpaper_path is not None:
        data_uri = _encode_image_data_uri(wallpaper_path)
        wp_css = (
            f"background-image: url('{data_uri}');\n"
            "  background-size: cover;\n"
            "  background-position: center;\n"
            "  background-repeat: no-repeat;"
        )
    elif preset.get("pureBg"):
        wp_css = f"background: {preset['pureBg']};"
    else:
        wp_css = f"background-color: rgb({ov_str});"

    return f"""
:root {{
  --cf-primary: {preset.get('primary', '#e0a45a')};
  --cf-secondary: {preset.get('secondary', '#93a0b0')};
  --cf-text: {preset.get('textColor', '#ebe7df')};
  --cf-ui-text: {preset.get('uiTextColor', '#ebe7df')};
  --cf-ui-muted: {preset.get('uiMutedColor', '#b7c0cc')};
  --cf-sidebar-bg: {preset.get('sidebarBg', 'rgba(12, 14, 18, 0.84)')};
  --cf-ai-card-bg: {preset.get('aiCardBg', 'rgba(14, 16, 20, 0.92)')};
  --cf-bg: {preset.get('bg', 'rgba(20, 24, 30, 0.94)')};
  --cf-frame-bg: {preset.get('frameBg', 'rgba(224, 164, 90, 0.35)')};
  --cf-input-card-bg: {preset.get('inputCardBg', preset.get('bg', 'rgba(20, 24, 30, 0.94)'))};
  --cf-pill-bg: {preset.get('pillBg', 'rgba(20, 24, 30, 0.90)')};
  --cf-pill-ink: {preset.get('pillTextColor', preset.get('uiTextColor', '#ebe7df'))};
}}

body::before {{
  content: "";
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  {wp_css}
}}

body::after {{
  content: "";
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background: radial-gradient(circle at 52% 62%, rgba({scrim_rgb}, {scrim_a:.2f}) 0%, rgba({scrim_rgb}, {min(0.88, scrim_a + 0.14):.2f}) 100%);
}}
""".strip()


def _ws_send_text(sock: socket.socket, text: str) -> None:
    payload = text.encode("utf-8")
    mask_key = os.urandom(4)
    header = bytearray([0x81])
    n = len(payload)
    if n < 126:
        header.append(0x80 | n)
    elif n <= 0xFFFF:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", n))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", n))
    header.extend(mask_key)
    masked = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
    sock.sendall(bytes(header) + masked)


def _recv_exact(sock: socket.socket, count: int) -> bytes:
    buf = bytearray()
    while len(buf) < count:
        chunk = sock.recv(count - len(buf))
        if not chunk:
            raise ConnectionError("WebSocket connection closed unexpectedly")
        buf.extend(chunk)
    return bytes(buf)


def _ws_recv_text(sock: socket.socket) -> str:
    while True:
        b1, b2 = _recv_exact(sock, 2)
        opcode = b1 & 0x0F
        masked = (b2 & 0x80) != 0
        length = b2 & 0x7F
        if length == 126:
            length = struct.unpack("!H", _recv_exact(sock, 2))[0]
        elif length == 127:
            length = struct.unpack("!Q", _recv_exact(sock, 8))[0]
        mask_key = _recv_exact(sock, 4) if masked else b""
        data = _recv_exact(sock, length)
        if masked:
            data = bytes(b ^ mask_key[i % 4] for i, b in enumerate(data))
        if opcode == 0x8:
            raise ConnectionError("WebSocket closed by target")
        if opcode == 0x9:
            # Respond to ping with pong
            sock.sendall(b"\x8A\x80" + os.urandom(4))
            continue
        return data.decode("utf-8", errors="replace")


def cdp_evaluate(ws_url: str, expression: str, timeout: float = 6.0) -> dict[str, Any]:
    """Connect to local CDP WebSocket URL and run Runtime.evaluate."""
    parsed = urllib.parse.urlparse(ws_url)
    host = parsed.hostname or "127.0.0.1"
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError(f"Refusing non-loopback CDP host: {host}")
    port = parsed.port or 80
    path = parsed.path or "/"
    if parsed.query:
        path += f"?{parsed.query}"

    ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
    expected_accept = base64.b64encode(hashlib.sha1((ws_key + _WS_GUID).encode("ascii")).digest()).decode("ascii")

    req = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}:{port}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {ws_key}\r\n"
        "Sec-WebSocket-Version: 13\r\n\r\n"
    )
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(req.encode("ascii"))
        resp_buf = bytearray()
        while b"\r\n\r\n" not in resp_buf:
            chunk = sock.recv(4096)
            if not chunk:
                raise ConnectionError("CDP handshake failed before headers completed")
            resp_buf.extend(chunk)
        head = resp_buf.split(b"\r\n\r\n", 1)[0].decode("latin1")
        if "101" not in head.splitlines()[0] or expected_accept not in head:
            raise ConnectionError(f"Invalid WebSocket handshake response: {head.splitlines()[0]}")

        msg = json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression}})
        _ws_send_text(sock, msg)
        while True:
            reply = json.loads(_ws_recv_text(sock))
            if reply.get("id") == 1:
                return reply


def fetch_page_ws_url(port: int, host: str = "127.0.0.1") -> str:
    """Fetch first page/webview webSocketDebuggerUrl from local CDP /json endpoint."""
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError(f"Refusing non-loopback CDP host: {host}")
    url = f"http://{host}:{port}/json"
    conn = http.client.HTTPConnection(host, port, timeout=3.0)
    try:
        conn.request("GET", "/json")
        resp = conn.getresponse()
        if resp.status != 200:
            raise RuntimeError(f"CDP target list failed with HTTP {resp.status} at {url}")
        targets = json.loads(resp.read().decode("utf-8"))
    finally:
        conn.close()
    for kind in ("page", "webview"):
        for tgt in targets:
            if tgt.get("type") == kind and tgt.get("webSocketDebuggerUrl"):
                return str(tgt["webSocketDebuggerUrl"])
    for tgt in targets:
        if tgt.get("webSocketDebuggerUrl"):
            return str(tgt["webSocketDebuggerUrl"])
    raise RuntimeError(f"No attachable CDP targets found at {url}")


def build_injection_js(css_text: str) -> str:
    return (
        "(() => {\n"
        "  const id = 'clearframe-live-style';\n"
        "  let el = document.getElementById(id);\n"
        "  if (!el) { el = document.createElement('style'); el.id = id; document.head.appendChild(el); }\n"
        f"  el.textContent = {json.dumps(css_text)};\n"
        "  return 'clearframe-applied';\n"
        "})()"
    )


def build_clear_js() -> str:
    return (
        "(() => {\n"
        "  const el = document.getElementById('clearframe-live-style');\n"
        "  if (el) el.remove();\n"
        "  return 'clearframe-cleared';\n"
        "})()"
    )


def _resolve_preset_and_wallpaper(
    preset_name: str | None,
    pack_path: Path | None,
    themes_path: Path,
    wallpaper_override: Path | None,
) -> tuple[str, dict[str, Any], Path | None]:
    if pack_path:
        raw = json.loads(pack_path.read_text(encoding="utf-8"))
        name = raw.get("name") or pack_path.stem
        body = {k: v for k, v in raw.items() if k != "name"}
        base_dir = pack_path.parent.parent if pack_path.parent.name == "packs" else pack_path.parent
    else:
        raw = json.loads(themes_path.read_text(encoding="utf-8"))
        presets = raw["presets"] if ("presets" in raw and isinstance(raw["presets"], dict)) else raw
        name = preset_name or (raw.get("defaultTheme") if "presets" in raw else next(iter(presets)))
        body = presets[name]
        base_dir = themes_path.parent

    wp_path: Path | None = wallpaper_override
    if wp_path is None and body.get("wallpaper"):
        cand = base_dir / str(body["wallpaper"])
        if cand.exists():
            wp_path = cand
    return name, body, wp_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply or clear a Clearframe theme + wallpaper via local CDP")
    parser.add_argument("--preset", default=None, help="Preset name in themes/themes.json")
    parser.add_argument("--pack", type=Path, default=None, help="Single pack JSON path")
    parser.add_argument("--themes", type=Path, default=_REPO_ROOT / "themes" / "themes.json")
    parser.add_argument("--wallpaper", type=Path, default=None, help="Override wallpaper image path")
    parser.add_argument("--scrim", type=float, default=None, help="Override scrim opacity (0.0-0.9)")
    parser.add_argument("--port", type=int, default=None, help="Local CDP debugging port (127.0.0.1)")
    parser.add_argument("--clear", action="store_true", help="Remove Clearframe live style from running app")
    parser.add_argument("--dry-run", action="store_true", help="Print CSS payload without connecting to CDP")
    args = parser.parse_args(argv)

    if args.clear:
        js = build_clear_js()
        label = "clear"
    else:
        name, body, wp_path = _resolve_preset_and_wallpaper(args.preset, args.pack, args.themes, args.wallpaper)
        css = build_live_css(body, wallpaper_path=wp_path, scrim_override=args.scrim)
        if args.dry_run:
            print(f"/* Clearframe live_apply dry-run: {name} (wallpaper={wp_path}) */")
            print(css)
            return 0
        js = build_injection_js(css)
        label = f"apply {name!r}"

    port = args.port or _discover_port_from_devtools_file()
    if port is None:
        print(
            "No Antigravity CDP port detected (DevToolsActivePort missing and --port not given).\n"
            "Quit Antigravity completely, then relaunch with `--remote-debugging-port=9222` (or `=0`) "
            "and re-run with `--port <PORT>`.",
            file=sys.stderr,
        )
        return 1

    try:
        ws_url = fetch_page_ws_url(port)
        reply = cdp_evaluate(ws_url, js)
    except (OSError, http.client.HTTPException, RuntimeError, ConnectionError, ValueError) as exc:
        print(f"CDP {label} failed on 127.0.0.1:{port}: {exc}", file=sys.stderr)
        return 1

    if "exceptionDetails" in reply.get("result", {}):
        print(f"Target blocked or threw exception during {label}: {reply}", file=sys.stderr)
        return 1

    print(f"OK: {label} via 127.0.0.1:{port} -> {reply.get('result', {}).get('result', {}).get('value')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
