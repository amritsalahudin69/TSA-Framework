from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.tsa_contract_check import MODES, check_skill_package, health, select_mode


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

    def test_mode_scenarios_cover_all_runtime_modes(self) -> None:
        for number in MODES:
            report = select_mode(number)
            self.assertTrue(report["ok"])

    def test_project_standards_and_blueprint_sources_are_present(self) -> None:
        root = Path(__file__).resolve().parents[1]
        for prefix in (
            "# Sprint 2 ",
            "# Sprint 3 ",
        ):
            self.assertTrue(any(root.glob(f"{prefix}*.md")), prefix)
        for name in (
            "docs/ARCHITECTURE.md",
            "docs/DECISION_LOG.md",
            "docs/ROADMAP.md",
            "docs/TIMELINE.md",
        ):
            self.assertTrue((root / name).is_file(), name)

    def test_decision_governance_sources_are_traceable(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / "docs/DECISION_LOG.md").read_text(encoding="utf-8")
        self.assertIn("DEC-001", text)
        self.assertIn("Sprint 9", (root / "GITHUB_DOCUMENTATION.md").read_text(encoding="utf-8"))

    def test_debug_loop_has_maximum_iterations_and_stop_rule(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / "runtime/DEBUG_LOOP.md").read_text(encoding="utf-8")
        self.assertIn("MAX_DEBUG_LOOP = 5", text)
        self.assertIn("Stop Condition", text)

    def test_knowledge_update_preserves_source_provenance(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / "runtime/KNOWLEDGE_UPDATE.md").read_text(encoding="utf-8")
        self.assertIn("Single Source Rule", text)
        self.assertIn("Current state", text)
        self.assertIn("Decision", text)

    def test_existing_python_automation_is_reusable(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertTrue((root / "tools/tsa_contract_check.py").is_file())
        self.assertTrue((root / "tests/test_tsa_contract_check.py").is_file())
        self.assertTrue(select_mode(3)["ok"])

    def test_skill_package_is_discoverable_and_complete(self) -> None:
        root = Path(__file__).resolve().parents[1]
        if root.name != "tsaframework":
            root = root / "skills" / "tsaframework"
        self.assertTrue((root / "SKILL.md").is_file())
        self.assertTrue((root / "SOURCE_CAPABILITY_MAP.md").is_file())
        self.assertEqual(check_skill_package(root), [])
        self.assertTrue(health(root)["ok"], health(root))

    def test_skill_contract_preserves_50_agreements_and_general_scope(self) -> None:
        root = Path(__file__).resolve().parents[1]
        if root.name != "tsaframework":
            root = root / "skills" / "tsaframework"
        contract = (root / "last! AI CONTRACT.md").read_text(encoding="utf-8")
        agreements = sum(1 for line in contract.splitlines() if line.startswith("# AGREEMENT "))
        self.assertEqual(agreements, 50)
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        for project_specific_term in ("Number" + "blocks", "N" + "B1", "E" + "P30"):
            self.assertNotIn(project_specific_term, skill)


if __name__ == "__main__":
    unittest.main()
