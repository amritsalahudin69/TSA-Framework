from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.tsa_contract_check import MODES, health, select_mode


class TsaContractCheckTests(unittest.TestCase):
    def test_repository_health_passes(self) -> None:
        root = Path(__file__).resolve().parents[1]
        report = health(root)
        self.assertTrue(report["ok"], report)

    def test_missing_sprint_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = health(root)
            self.assertFalse(report["ok"])
            self.assertTrue(
                any("missing required Sprint document" in error for error in report["errors"])
            )

    def test_mode_resolution_covers_all_templates(self) -> None:
        for number in MODES:
            report = select_mode(number)
            self.assertTrue(report["ok"])
            self.assertEqual(report["mode"], number)

    def test_invalid_mode_is_rejected(self) -> None:
        self.assertFalse(select_mode(5)["ok"])


if __name__ == "__main__":
    unittest.main()
