"""Every parameter in config/*.json must state its unit and the reason for its value (project coding guidelines)."""

import json
import unittest
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "ir_parking" / "config"


class ConfigReasonTest(unittest.TestCase):
    def test_every_parameter_has_value_unit_and_reason(self):
        files = sorted(CONFIG.rglob("*.json"))
        self.assertGreater(len(files), 0)
        for path in files:
            for name, entry in json.loads(path.read_text(encoding="utf-8")).items():
                if name.startswith("_"):
                    continue
                where = f"{path.relative_to(CONFIG)}:{name}"
                self.assertIsInstance(entry, dict, where)
                self.assertIn("value", entry, where)
                self.assertTrue(str(entry.get("unit", "")).strip(), f"{where} has no unit")
                self.assertGreater(len(str(entry.get("reason", "")).strip()), 20, f"{where} has no real reason")


if __name__ == "__main__":
    unittest.main()
