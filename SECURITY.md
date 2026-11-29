# Security Policy

## Architectural Boundaries

**Clearframe (`agy-readglass`)** is built on a **Zero-Daemon, Local-Only** security model:

1. **Loopback-Only CDP (`127.0.0.1`):**
   - `tools/live_apply.py` validates both HTTP `/json` discovery and WebSocket target URLs and refuses any non-loopback host (only `127.0.0.1`, `localhost`, or `::1` are permitted).
   - Connections use direct loopback sockets (`http.client` + stdlib `socket`) so system HTTP proxy variables cannot hijack or forward local DevTools traffic.
2. **Never Bypass CSP or Patch Binaries:**
   - Clearframe never calls `Page.setBypassCSP`, never injects remote `<script>` tags, and never modifies, unpacks, or re-packs Antigravity `app.asar` or desktop shortcuts.
   - `tools/live_apply.py` injects a single reversible `<style id="clearframe-live-style">` node (`--clear` removes it immediately).
3. **Zero Telemetry & Offline First:**
   - All Python tools under `src/clearframe_core/` and `tools/` use only Python 3.10+ standard libraries and perform zero outbound network requests.
   - The Web Studio (`docs/index.html`) processes uploaded images and JSON files purely in browser memory using HTML5 `<canvas>` / `FileReader`; no image or theme file is ever uploaded to any server.
4. **Non-Destructive Disk Writes & Asset Containment:**
   - Scripts modifying user theme packs or VS Code/Antigravity settings (`tools/install_pack.py`, `tools/audit_repair.py`, `tools/shift_preset.py`, `tools/set_wallpaper.py`, `tools/export_ide_sync.py --apply`) create a `.bak` backup before overwriting and reject JSON files containing JSONC comments instead of stripping user comments.
   - All preset `wallpaper` and `sticker` paths must stay relative to the pack directory; personal home paths (`C:\Users\...`, `/Users/...`, `/home/...`) are rejected from repository commits.
5. **Wallpaper Asset Licensing:**
   - Built-in wallpapers (`themes/assets/wallpapers/*.svg`) are original procedural SVGs under the MIT License. Never commit third-party copyrighted artwork into the repository.

## Supported Versions

| Version | Supported |
| --- | --- |
| `2.x` | Yes |
| `1.x` | Security fixes only |

## Reporting a Vulnerability

If you discover a path traversal, unsafe file overwrite, XSS issue in Web Studio (`docs/index.html`), or non-loopback connection bug in `tools/live_apply.py`:

1. **Do not** open a public issue with exploit details against live user setups.
2. Report privately via [GitHub Security Advisories](https://github.com/vuloc080611/agy-readglass/security/advisories/new) for `vuloc080611/agy-readglass`.
3. Include affected file paths, reproduction steps, and expected vs. actual behavior.
