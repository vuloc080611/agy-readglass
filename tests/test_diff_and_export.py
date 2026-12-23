"""Unit tests for tools/diff_presets.py and tools/export_css_vars.py."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "tools"))

import diff_presets  # noqa: E402
import export_css_vars  # noqa: E402


class TestDiffPresetsAndExportCss(unittest.TestCase):
    def test_diff_presets_json_and_markdown(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = diff_presets.main(["deep ink", "violet dusk", "--json"])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["presetA"], "Deep Ink")
        self.assertEqual(payload["presetB"], "Violet Dusk")
        self.assertTrue(payload["passedA"])
        self.assertTrue(payload["passedB"])
        self.assertGreater(payload["changedTokenCount"], 0)
        self.assertTrue(any(m["key"] == "sidebarBgRatio" for m in payload["metrics"]))

        md_buf = io.StringIO()
        with redirect_stdout(md_buf):
            rc_md = diff_presets.main(["Deep Ink", "Review Split", "--markdown"])
        self.assertEqual(rc_md, 0)
        md_out = md_buf.getvalue()
        self.assertIn("## Clearframe Preset Diff:", md_out)
        self.assertIn("| Metric | Deep Ink | Review Split | Delta |", md_out)

    def test_diff_presets_unknown_returns_nonzero(self) -> None:
        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            rc = diff_presets.main(["Deep Ink", "Nonexistent Preset"])
        self.assertEqual(rc, 1)
        self.assertIn("unknown preset", err_buf.getvalue().lower())

    def test_export_css_vars_single_all_and_tailwind(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = export_css_vars.main(["Deep Ink", "--format", "css"])
        self.assertEqual(rc, 0)
        css_out = buf.getvalue()
        self.assertIn(':root[data-clearframe-theme="deep-ink"]', css_out)
        self.assertIn("--cf-primary: #e0a45a;", css_out)
        self.assertIn("color-scheme: dark;", css_out)

        tw_buf = io.StringIO()
        with redirect_stdout(tw_buf):
            rc_tw = export_css_vars.main(["Mekong Morning", "--format", "tailwind"])
        self.assertEqual(rc_tw, 0)
        tw_out = tw_buf.getvalue()
        self.assertIn("@theme {", tw_out)
        self.assertIn("--color-cf-primary:", tw_out)

        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "clearframe-all.css"
            all_buf = io.StringIO()
            with redirect_stdout(all_buf):
                rc_all = export_css_vars.main(["--all", "--output", str(out_file)])
            self.assertEqual(rc_all, 0)
            content = out_file.read_text(encoding="utf-8")
            self.assertIn('data-clearframe-theme="deep-ink"', content)
            self.assertIn('data-clearframe-theme="violet-dusk"', content)
            self.assertIn("color-scheme: light;", content)

        tok_buf = io.StringIO()
        with redirect_stdout(tok_buf):
            rc_tok = export_css_vars.main(["Deep Ink", "--format", "tokens-json"])
        self.assertEqual(rc_tok, 0)
        tok_data = json.loads(tok_buf.getvalue())
        self.assertIn("deep-ink", tok_data)
        self.assertEqual(tok_data["deep-ink"]["mode"]["$value"], "dark")
        self.assertEqual(tok_data["deep-ink"]["tokens"]["primary"]["$value"], "#e0a45a")
        self.assertEqual(tok_data["deep-ink"]["tokens"]["primary"]["$type"], "color")


if __name__ == "__main__":
    unittest.main()
