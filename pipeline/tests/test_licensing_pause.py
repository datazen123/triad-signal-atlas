"""Paused sources (licensing) must never reach the page or the repo."""
import re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import collectors  # noqa: E402
import build  # noqa: E402


class LicensingPause(unittest.TestCase):
    def test_paused_not_run(self):
        names = {m.NAME for m in collectors.ALL}
        for key in collectors.PAUSED:
            self.assertNotIn(key, names)

    def test_paused_not_embedded(self):
        live = build.load_live() if hasattr(build, "load_live") else None
        page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        for key in collectors.PAUSED:
            # the health entry (status "paused") may appear; a data payload must not
            self.assertIsNone(re.search(rf'"{key}":\s*\{{"title":[^{{}}]*"collected_at"', page))
            self.assertNotIn('"reporter"', page)
            if live is not None:
                self.assertNotIn(key, live)

    def test_paused_file_ignored(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("data/live/comtrade.json", ignore)


if __name__ == "__main__":
    unittest.main()
