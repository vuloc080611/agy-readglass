"""Tests for pure-Python CDP WebSocket live_apply using an in-process mock CDP server."""

from __future__ import annotations

import base64
import hashlib
import json
import socket
import struct
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from live_apply import build_clear_js, build_injection_js, build_live_css, cdp_evaluate, fetch_page_ws_url  # noqa: E402

_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


class _MockCdpWsServer:
    """Minimal single-client RFC 6455 loopback server recording received CDP expressions."""

    def __init__(self) -> None:
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(4)
        self.port = self.sock.getsockname()[1]
        self.received: list[dict] = []
        self._stop = False
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def _serve(self) -> None:
        while not self._stop:
            try:
                self.sock.settimeout(0.5)
                conn, _ = self.sock.accept()
            except TimeoutError:
                continue
            except OSError:
                break
            with conn:
                buf = bytearray()
                while b"\r\n\r\n" not in buf:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    buf.extend(chunk)
                headers = buf.decode("latin1")
                key_line = [ln for ln in headers.splitlines() if ln.lower().startswith("sec-websocket-key:")][0]
                ws_key = key_line.split(":", 1)[1].strip()
                accept = base64.b64encode(hashlib.sha1((ws_key + _WS_GUID).encode("ascii")).digest()).decode("ascii")
                conn.sendall(
                    (
                        "HTTP/1.1 101 Switching Protocols\r\n"
                        "Upgrade: websocket\r\n"
                        "Connection: Upgrade\r\n"
                        f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                    ).encode("ascii")
                )
                # Read masked client frame
                b1, b2 = conn.recv(2)
                length = b2 & 0x7F
                if length == 126:
                    length = struct.unpack("!H", conn.recv(2))[0]
                elif length == 127:
                    length = struct.unpack("!Q", conn.recv(8))[0]
                mask = conn.recv(4)
                raw = bytearray()
                while len(raw) < length:
                    raw.extend(conn.recv(length - len(raw)))
                text = bytes(b ^ mask[i % 4] for i, b in enumerate(raw)).decode("utf-8")
                req = json.loads(text)
                self.received.append(req)

                reply = json.dumps({"id": req["id"], "result": {"result": {"value": "ok"}}}).encode("utf-8")
                out = bytearray([0x81])
                if len(reply) < 126:
                    out.append(len(reply))
                else:
                    out.append(126)
                    out.extend(struct.pack("!H", len(reply)))
                conn.sendall(bytes(out) + reply)

    def close(self) -> None:
        self._stop = True
        self.sock.close()


class TestLiveApply(unittest.TestCase):
    def test_build_live_css_embeds_svg_and_no_backdrop_filter(self) -> None:
        pack = json.loads((ROOT / "themes" / "packs" / "violet-dusk.json").read_text(encoding="utf-8"))
        wp = ROOT / "themes" / "assets" / "wallpapers" / "violet-mist.svg"
        css = build_live_css(pack, wallpaper_path=wp)
        self.assertIn("data:image/svg+xml;base64,", css)
        self.assertIn("body::before", css)
        self.assertIn("body::after", css)
        self.assertNotIn("backdrop-filter", css)

    def test_cdp_http_and_websocket_roundtrip(self) -> None:
        ws_srv = _MockCdpWsServer()

        class _JsonHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                payload = json.dumps(
                    [{"type": "page", "webSocketDebuggerUrl": f"ws://127.0.0.1:{ws_srv.port}/devtools/page/1"}]
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format: str, *args: object) -> None:
                return

        http_srv = ThreadingHTTPServer(("127.0.0.1", 0), _JsonHandler)
        http_thread = threading.Thread(target=http_srv.serve_forever, daemon=True)
        http_thread.start()
        try:
            ws_url = fetch_page_ws_url(http_srv.server_address[1])
            pack = json.loads((ROOT / "themes" / "packs" / "violet-dusk.json").read_text(encoding="utf-8"))
            wp = ROOT / "themes" / "assets" / "wallpapers" / "violet-mist.svg"
            css = build_live_css(pack, wallpaper_path=wp)
            res1 = cdp_evaluate(ws_url, build_injection_js(css))
            self.assertEqual(res1["result"]["result"]["value"], "ok")
            res2 = cdp_evaluate(ws_url, build_clear_js())
            self.assertEqual(res2["result"]["result"]["value"], "ok")
            self.assertEqual(len(ws_srv.received), 2)
            self.assertIn("clearframe-live-style", ws_srv.received[0]["params"]["expression"])
            self.assertIn("el.remove()", ws_srv.received[1]["params"]["expression"])
        finally:
            http_srv.shutdown()
            http_srv.server_close()
            ws_srv.close()


if __name__ == "__main__":
    unittest.main()
