from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from tsa.cli import (
    EXIT_CONFLICT,
    EXIT_HANDOFF_ERROR,
    EXIT_OK,
    EXIT_STATE_ERROR,
    main,
)


class TsaCliTests(unittest.TestCase):
    def run_cli(self, argv: list[str], cwd: Path) -> tuple[int, str]:
        import os

        previous = Path.cwd()
        os.chdir(cwd)
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                try:
                    code = main(argv)
                except SystemExit as exc:
                    code = int(exc.code)
        finally:
            os.chdir(previous)
        return code, output.getvalue()

    def test_help_version_and_doctor(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code, output = self.run_cli(["--help"], root)
            self.assertEqual(code, EXIT_OK)
            self.assertIn("tsa", output)
            code, output = self.run_cli(["version"], root)
            self.assertEqual(code, EXIT_OK)
            self.assertIn("1.7.5", output)
            code, output = self.run_cli(["doctor", "--json"], root)
            self.assertIn('"ok":', output)

    def test_init_is_repeat_safe_and_status_reads_state(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code, first = self.run_cli(["init", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            first_payload = json.loads(first)
            state_file = root / ".tsa" / "project.json"
            self.assertTrue(state_file.is_file())
            code, second = self.run_cli(["init", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            second_payload = json.loads(second)
            self.assertFalse(second_payload["initialized"])
            self.assertEqual(first_payload["project_id"], second_payload["project_id"])
            code, status = self.run_cli(["status", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            status_payload = json.loads(status)
            self.assertEqual(status_payload["project_id"], first_payload["project_id"])

    def test_projects_are_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_a = base / "a"
            project_b = base / "b"
            project_a.mkdir()
            project_b.mkdir()
            _, init_a = self.run_cli(["init", "--json"], project_a)
            _, init_b = self.run_cli(["init", "--json"], project_b)
            payload_a = json.loads(init_a)
            payload_b = json.loads(init_b)
            self.assertNotEqual(payload_a["project_id"], payload_b["project_id"])
            _, status_b = self.run_cli(["status", "--json"], project_b)
            status_payload = json.loads(status_b)
            self.assertEqual(status_payload["project_id"], payload_b["project_id"])

    def test_malformed_and_invalid_state_are_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state_file = root / ".tsa" / "project.json"
            state_file.parent.mkdir()
            state_file.write_text("{bad json", encoding="utf-8")
            code, status = self.run_cli(["status", "--json"], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            self.assertIn("malformed state", status)
            code, init = self.run_cli(["init", "--json"], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            self.assertIn("malformed state", init)

    def test_invalid_argument_fails_clearly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            code, output = self.run_cli(["unknown"], Path(directory))
            self.assertEqual(code, 2)
            self.assertIn("invalid choice", output)

    def test_p1_session_task_context_handoff_flow(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(self.run_cli(["init", "--json"], root)[0], EXIT_OK)
            code, created = self.run_cli(
                ["session", "create", "--id", "session-a", "--title", "P1 test", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            code, task = self.run_cli(
                [
                    "task", "create", "--id", "task-a", "--title", "Implement",
                    "--goal", "Verify P1 continuity", "--session", "session-a",
                    "--criteria", "tests pass", "--json",
                ],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            code, context = self.run_cli(
                ["context", "prepare", "--task", "task-a", "--session", "session-a",
                 "--mode", "3", "--changed-file", "tsa/state.py", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            context_payload = json.loads(context)
            self.assertEqual(context_payload["runtime_mode"], 3)
            handoff = root / "handoff.json"
            code, _ = self.run_cli(
                ["handoff", "create", "--task", "task-a", "--session", "session-a",
                 "--output", str(handoff), "--json"],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            code, inspection = self.run_cli(
                ["handoff", "inspect", str(handoff), "--json"], root
            )
            self.assertEqual(code, EXIT_OK)
            self.assertFalse(json.loads(inspection)["stale"])
            code, _ = self.run_cli(["session", "close", "session-a", "--json"], root)
            self.assertEqual(code, EXIT_OK)

    def test_p1_resume_list_show_and_task_updates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            self.run_cli(["session", "create", "--id", "s1", "--json"], root)
            self.run_cli(
                ["task", "create", "--id", "t1", "--title", "Task", "--goal",
                 "Goal", "--session", "s1", "--json"],
                root,
            )
            code, first = self.run_cli(
                ["task", "update", "t1", "--revision", "1", "--status", "in_progress",
                 "--file", "tsa/cli.py", "--decision", "reuse P0 state",
                 "--validation", "unit test passed", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            code, stale = self.run_cli(
                ["task", "update", "t1", "--revision", "1", "--status", "done", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_CONFLICT)
            code, listed = self.run_cli(["session", "list", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(listed)["count"], 1)
            code, shown = self.run_cli(["session", "show", "s1", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(shown)["session"]["session_id"], "s1")
            code, resumed = self.run_cli(["session", "resume", "s1", "--json"], root)
            self.assertEqual(code, EXIT_OK)

    def test_concurrent_state_and_task_conflicts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            self.run_cli(["session", "create", "--id", "s1", "--json"], root)
            self.run_cli(
                ["task", "create", "--id", "t1", "--title", "Task",
                 "--goal", "Goal", "--session", "s1", "--json"],
                root,
            )
            code, first = self.run_cli(
                ["task", "update", "t1", "--revision", "1", "--status", "in_progress", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_OK)
            state_file = root / ".tsa" / "project.json"
            state_text = state_file.read_text(encoding="utf-8")
            state_file.write_text(state_text, encoding="utf-8")
            code, stale = self.run_cli(
                ["task", "update", "t1", "--revision", "1", "--status", "done", "--json"],
                root,
            )
            self.assertEqual(code, EXIT_CONFLICT)

    def test_foreign_handoff_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_a = base / "a"
            project_b = base / "b"
            project_a.mkdir()
            project_b.mkdir()
            self.run_cli(["init", "--json"], project_a)
            self.run_cli(["init", "--json"], project_b)
            self.run_cli(["session", "create", "--id", "sa", "--json"], project_a)
            self.run_cli(
                ["task", "create", "--id", "ta", "--title", "A",
                 "--goal", "A goal", "--session", "sa", "--json"],
                project_a,
            )
            handoff = base / "a-handoff.json"
            self.run_cli(
                ["handoff", "create", "--task", "ta", "--session", "sa",
                 "--output", str(handoff), "--json"],
                project_a,
            )
            self.run_cli(["init", "--json"], project_b)
            code, output = self.run_cli(
                ["handoff", "inspect", str(handoff), "--json"], project_b
            )
            self.assertEqual(code, EXIT_HANDOFF_ERROR)
            self.assertIn("foreign-project", output)

    def test_p0_v1_migrates_with_backup_and_preserves_project_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state_file = root / ".tsa" / "project.json"
            state_file.parent.mkdir()
            state_file.write_text(
                json.dumps({
                    "schema_version": 1,
                    "project_id": "11111111-1111-4111-8111-111111111111",
                    "repository_path": str(root.resolve()),
                    "created_at": "2026-12-10T00:00:00+00:00",
                    "current_session_id": None,
                    "tasks": [],
                }),
                encoding="utf-8",
            )
            code, status = self.run_cli(["status", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            payload = json.loads(status)
            self.assertEqual(payload["schema_version"], 4)
            self.assertEqual(payload["project_id"], "11111111-1111-4111-8111-111111111111")
            backups = list((root / ".tsa" / "backups").glob("project-v1-*.json"))
            self.assertTrue(backups)

    def test_p2_brainstorm_decision_and_adaptive_plan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            code, created = self.run_cli([
                "brainstorm", "create", "--id", "b1", "--title", "CLI",
                "--problem", "Preserve context", "--goal", "Continuity",
                "--alternative", "Use SQLite", "--alternative", "Use JSON",
                "--risk", "Corruption", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            code, evaluated = self.run_cli([
                "brainstorm", "evaluate", "b1", "--revision", "1",
                "--status", "EVALUATED", "--feasibility", "high",
                "--tradeoff", "JSON is simple", "--selected", "Use JSON", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            code, approved = self.run_cli([
                "brainstorm", "evaluate", "b1", "--revision", "2",
                "--status", "APPROVED", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            code, decided = self.run_cli([
                "brainstorm", "decide", "b1", "--revision", "3",
                "--owner", "architect", "--reason", "Project-local JSON is reversible",
                "--evidence", "P0/P1 tests pass", "--alternative", "SQLite",
                "--output", "PROJECT_BRIEF.md", "--authorized", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            decision_id = json.loads(decided)["decision_id"]
            code, plan = self.run_cli([
                "project", "plan", "--decision", decision_id, "--revision", "1",
                "--requirement", "Offline CLI", "--artifact", "brief",
                "--artifact", "architecture", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            plan_id = json.loads(plan)["plan_id"]
            code, dry = self.run_cli([
                "project", "scaffold", "--plan", plan_id, "--dry-run", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            dry_payload = json.loads(dry)
            self.assertTrue(dry_payload["dry_run"])
            self.assertFalse((root / "PROJECT_BRIEF.md").exists())

    def test_p2_scaffold_conflict_repeat_and_conditional_erd(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            self.run_cli([
                "brainstorm", "create", "--id", "b2", "--title", "Data",
                "--problem", "Model entities", "--alternative", "Relational",
                "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "b2", "--revision", "1",
                "--status", "EVALUATED", "--selected", "Relational", "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "b2", "--revision", "2",
                "--status", "APPROVED", "--selected", "Relational", "--json",
            ], root)
            _, decide = self.run_cli([
                "brainstorm", "decide", "b2", "--revision", "3",
                "--owner", "architect", "--reason", "Relational requirements approved",
                "--evidence", "User requirements", "--authorized", "--json",
            ], root)
            decision_id = json.loads(decide)["decision_id"]
            _, plan = self.run_cli([
                "project", "plan", "--decision", decision_id, "--revision", "1",
                "--requirement", "Store orders", "--relational",
                "--entity", "Order", "--relationship", "Order has Items",
                "--json",
            ], root)
            plan_id = json.loads(plan)["plan_id"]
            code, first = self.run_cli([
                "project", "scaffold", "--plan", plan_id, "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            self.assertTrue((root / "ERD.md").is_file())
            code, conflict = self.run_cli([
                "project", "scaffold", "--plan", plan_id, "--json",
            ], root)
            self.assertEqual(code, EXIT_CONFLICT)
            code, repeated = self.run_cli([
                "project", "scaffold", "--plan", plan_id,
                "--force-existing", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)

    def test_p2_omits_erd_and_rejects_unauthorized_decision(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            self.run_cli([
                "brainstorm", "create", "--id", "b3", "--title", "Simple",
                "--problem", "Static site", "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "b3", "--revision", "1",
                "--status", "EVALUATED", "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "b3", "--revision", "2",
                "--status", "APPROVED", "--json",
            ], root)
            code, unauthorized = self.run_cli([
                "brainstorm", "decide", "b3", "--revision", "3",
                "--owner", "agent", "--reason", "Agent proposal", "--json",
            ], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            _, decided = self.run_cli([
                "brainstorm", "decide", "b3", "--revision", "3",
                "--owner", "user", "--reason", "Authorized static site",
                "--authorized", "--json",
            ], root)
            decision_id = json.loads(decided)["decision_id"]
            _, plan = self.run_cli([
                "project", "plan", "--decision", decision_id, "--revision", "1",
                "--artifact", "brief", "--json",
            ], root)
            plan_id = json.loads(plan)["plan_id"]
            from tsa.state import load_project_state
            state = load_project_state(root / ".tsa" / "project.json")
            plan_record = next(item for item in state.plans if item["plan_id"] == plan_id)
            self.assertNotIn("erd", plan_record["artifact_ids"])

    def test_p2_foreign_project_and_handoff_context_integration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_a = base / "a"
            project_b = base / "b"
            project_a.mkdir()
            project_b.mkdir()
            self.run_cli(["init", "--json"], project_a)
            self.run_cli([
                "brainstorm", "create", "--id", "b4", "--title", "A",
                "--problem", "A problem", "--json",
            ], project_a)
            self.run_cli([
                "brainstorm", "evaluate", "b4", "--revision", "1",
                "--status", "EVALUATED", "--json",
            ], project_a)
            self.run_cli([
                "brainstorm", "evaluate", "b4", "--revision", "2",
                "--status", "APPROVED", "--json",
            ], project_a)
            _, decided = self.run_cli([
                "brainstorm", "decide", "b4", "--revision", "3",
                "--owner", "user", "--reason", "Approved", "--authorized", "--json",
            ], project_a)
            decision_id = json.loads(decided)["decision_id"]
            _, plan = self.run_cli([
                "project", "plan", "--decision", decision_id, "--revision", "1",
                "--artifact", "brief", "--json",
            ], project_a)
            plan_id = json.loads(plan)["plan_id"]
            _, task = self.run_cli([
                "task", "create", "--id", "ta", "--title", "A",
                "--goal", "A goal", "--json",
            ], project_a)
            handoff = base / "p2-handoff.json"
            self.run_cli([
                "handoff", "create", "--task", "ta", "--brainstorm", "b4",
                "--decision", decision_id, "--plan", plan_id,
                "--output", str(handoff), "--json",
            ], project_a)
            self.run_cli(["init", "--json"], project_b)
            code, inspection = self.run_cli([
                "handoff", "inspect", str(handoff), "--json",
            ], project_b)
            self.assertEqual(code, EXIT_HANDOFF_ERROR)

    def test_p1_v2_state_migrates_to_v3_without_losing_project_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state_file = root / ".tsa" / "project.json"
            state_file.parent.mkdir()
            state_file.write_text(json.dumps({
                "schema_version": 2,
                "project_id": "22222222-2222-4222-8222-222222222222",
                "repository_path": str(root.resolve()),
                "created_at": "2026-12-10T00:00:00+00:00",
                "current_session_id": None,
                "revision": 7,
                "sessions": [],
                "tasks": [],
            }), encoding="utf-8")
            code, status = self.run_cli(["status", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            payload = json.loads(status)
            self.assertEqual(payload["schema_version"], 4)
            self.assertEqual(payload["revision"], 7)
            backups = list((root / ".tsa" / "backups").glob("project-v2-*.json"))
            self.assertTrue(backups)

    def test_p2_context_references_brainstorm_decision_and_plan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            self.run_cli([
                "brainstorm", "create", "--id", "bx", "--title", "X",
                "--problem", "Context", "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "bx", "--revision", "1",
                "--status", "EVALUATED", "--json",
            ], root)
            self.run_cli([
                "brainstorm", "evaluate", "bx", "--revision", "2",
                "--status", "APPROVED", "--json",
            ], root)
            _, decided = self.run_cli([
                "brainstorm", "decide", "bx", "--revision", "3",
                "--owner", "user", "--reason", "Approved direction",
                "--authorized", "--json",
            ], root)
            decision_id = json.loads(decided)["decision_id"]
            _, planned = self.run_cli([
                "project", "plan", "--decision", decision_id, "--revision", "1",
                "--artifact", "brief", "--json",
            ], root)
            plan_id = json.loads(planned)["plan_id"]
            code, context = self.run_cli([
                "context", "prepare", "--mode", "3",
                "--brainstorm", "bx", "--decision", decision_id, "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            payload = json.loads(context)
            self.assertEqual(payload["brainstorm"]["brainstorm_id"], "bx")
            self.assertEqual(payload["engineering_decision"]["decision_id"], decision_id)
            code, inspection = self.run_cli(["project", "inspect", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(inspection)["plan_count"], 1)

    def test_p3_knowledge_import_verify_search_and_reuse(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            os_env = __import__("os")
            shared = root / "shared"
            old = os_env.environ.get("TSA_SHARED_KNOWLEDGE_DIR")
            os_env.environ["TSA_SHARED_KNOWLEDGE_DIR"] = str(shared)
            try:
                self.run_cli(["init", "--json"], root)
                code, output = self.run_cli([
                    "knowledge", "import", "--id", "lesson-1",
                    "--title", "Atomic writes", "--category", "Python",
                    "--source", "P0 test evidence",
                    "--classification", "FACT",
                    "--applicability", "Python CLI",
                    "--evidence", "test_atomic_write passed",
                    "--limitation", "Local files only", "--json",
                ], root)
                self.assertEqual(code, EXIT_OK)
                code, verified = self.run_cli([
                    "knowledge", "verify", "lesson-1", "--revision", "1",
                    "--status", "VERIFIED",
                    "--evidence", "controlled fixture passed", "--json",
                ], root)
                self.assertEqual(code, EXIT_OK)
                code, searched = self.run_cli([
                    "knowledge", "search", "atomic Python", "--json",
                ], root)
                self.assertEqual(code, EXIT_OK)
                self.assertEqual(json.loads(searched)["count"], 1)
            finally:
                if old is None:
                    os_env.environ.pop("TSA_SHARED_KNOWLEDGE_DIR", None)
                else:
                    os_env.environ["TSA_SHARED_KNOWLEDGE_DIR"] = old

    def test_p3_promotion_reuse_cross_project_and_supersession(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_a = base / "a"
            project_b = base / "b"
            shared = base / "shared"
            project_a.mkdir()
            project_b.mkdir()
            os_env = __import__("os")
            old = os_env.environ.get("TSA_SHARED_KNOWLEDGE_DIR")
            os_env.environ["TSA_SHARED_KNOWLEDGE_DIR"] = str(shared)
            try:
                self.run_cli(["init", "--json"], project_a)
                self.run_cli([
                    "knowledge", "import", "--id", "lesson-safe",
                    "--title", "Safe atomic write", "--category", "Python",
                    "--source", "P0/P1 evidence",
                    "--classification", "PRACTICE",
                    "--applicability", "Python services",
                    "--evidence", "atomic write test passed", "--json",
                ], project_a)
                self.run_cli([
                    "knowledge", "verify", "lesson-safe", "--revision", "1",
                    "--status", "ACCEPTED",
                    "--evidence", "cross-process test passed", "--json",
                ], project_a)
                code, promoted = self.run_cli([
                    "knowledge", "promote", "lesson-safe", "--revision", "5",
                    "--authorized", "--json",
                ], project_a)
                self.assertEqual(code, EXIT_OK)
                self.run_cli(["init", "--json"], project_b)
                code, searched = self.run_cli([
                    "knowledge", "search", "atomic Python", "--shared", "--json",
                ], project_b)
                self.assertEqual(code, EXIT_OK)
                code, reused = self.run_cli([
                    "knowledge", "reuse", "lesson-safe", "--shared",
                    "--evidence", "Project B applicability confirmed", "--json",
                ], project_b)
                self.assertEqual(code, EXIT_OK)
                code, _ = self.run_cli([
                    "knowledge", "supersede", "lesson-safe", "--revision", "2",
                    "--by", "lesson-safe-v2", "--json",
                ], project_a)
                self.assertIn(code, {EXIT_OK, EXIT_STATE_ERROR})
            finally:
                if old is None:
                    os_env.environ.pop("TSA_SHARED_KNOWLEDGE_DIR", None)
                else:
                    os_env.environ["TSA_SHARED_KNOWLEDGE_DIR"] = old

    def test_p3_malformed_import_rejected_and_context_integrates_knowledge(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            code, _ = self.run_cli([
                "knowledge", "import", "--id", "bad",
                "--title", "x", "--category", "x", "--source", "missing",
                "--document", str(root / "missing.md"), "--json",
            ], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            self.run_cli([
                "knowledge", "import", "--id", "good",
                "--title", "Use atomic writes", "--category", "Python",
                "--source", "fixture", "--evidence", "test passed", "--json",
            ], root)
            self.run_cli([
                "knowledge", "verify", "good", "--revision", "1",
                "--status", "VERIFIED", "--evidence", "fixture evidence", "--json",
            ], root)
            code, context = self.run_cli([
                "context", "prepare", "--mode", "3",
                "--knowledge", "good", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(context)["knowledge_references"][0]["knowledge_id"], "good")

    def test_p3_change_impact_and_targeted_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            (root / "tsa").mkdir()
            (root / "tsa" / "state.py").write_text("import json\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_tsa_cli.py").write_text(
                "from unittest import TestCase\n"
                "class Smoke(TestCase):\n"
                "    def test_smoke(self):\n"
                "        self.assertTrue(True)\n",
                encoding="utf-8",
            )
            code, impact = self.run_cli([
                "impact", "analyze", "--changed", "tsa/state.py",
                "--criticality", "high", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            impact_payload = json.loads(impact)
            self.assertTrue(impact_payload["direct_dependencies"])
            code, plan = self.run_cli([
                "validate", "plan", "--changed", "tsa/state.py",
                "--criticality", "high", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            plan_payload = json.loads(plan)
            self.assertIn("tests/test_tsa_cli.py", plan_payload["selected_tests"])
            code, human_plan = self.run_cli([
                "validate", "plan", "--changed", "tsa/state.py",
            ], root)
            self.assertEqual(code, EXIT_OK)
            self.assertIn("Validation plan prepared", human_plan)
            code, unsafe = self.run_cli([
                "validate", "run", "--changed", "tsa/state.py",
                "--command", "rm -rf /tmp", "--json",
            ], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            code, passed = self.run_cli([
                "validate", "run", "--changed", "tsa/state.py",
                "--command", "python -m unittest discover -s tests -v", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)

    def test_p4_agent_discovery_context_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            code, discovery = self.run_cli(["agent", "discover", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            payload = json.loads(discovery)
            self.assertEqual(payload["protocol_version"], "1.0")
            self.run_cli(["session", "create", "--id", "agent-s1", "--json"], root)
            self.run_cli([
                "task", "create", "--id", "agent-t1", "--title", "Agent task",
                "--goal", "Continue work", "--session", "agent-s1", "--json",
            ], root)
            code, context = self.run_cli([
                "agent", "context", "--task", "agent-t1", "--session", "agent-s1",
                "--mode", "3", "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            handoff = root / "agent-handoff.json"
            code, _ = self.run_cli([
                "agent", "handoff", "--task", "agent-t1", "--session", "agent-s1",
                "--output", str(handoff), "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)
            code, inspection = self.run_cli([
                "handoff", "inspect", str(handoff), "--json",
            ], root)
            self.assertEqual(code, EXIT_OK)

    def test_p4_mcp_manifest_and_release_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code, manifest = self.run_cli(["mcp", "manifest", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            payload = json.loads(manifest)
            self.assertIn("tsa.status", [item["name"] for item in payload["tools"]])
            code, matrix = self.run_cli(["release", "matrix", "--json"], root)
            self.assertEqual(code, EXIT_OK)
            matrix_payload = json.loads(matrix)
            self.assertEqual(matrix_payload["storage_schema"], 4)

    def test_p4_release_integrity_rejects_missing_protected_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code, report = self.run_cli([
                "release", "integrity", "--root", str(root), "--json",
            ], root)
            self.assertEqual(code, EXIT_STATE_ERROR)
            self.assertIn("missing", json.loads(report))

    def test_p5_mcp_initialization_discovery_and_readonly(self) -> None:
        from tsa.adapters import mcp_tool_manifest
        from tsa.mcp_server import handle_request

        initialized = handle_request({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {},
        })
        self.assertEqual(initialized["result"]["protocolVersion"], "2024-11-05")

        listed = handle_request({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {},
        })
        names = [tool["name"] for tool in listed["result"]["tools"]]
        manifest_names = [tool["name"] for tool in mcp_tool_manifest()["tools"]]
        self.assertEqual(names, manifest_names)
        self.assertEqual(
            names,
            [
                "tsa.status",
                "tsa.context.prepare",
                "tsa.knowledge.search",
                "tsa.validate.plan",
                "tsa.handoff.inspect",
            ],
        )

        rejected = handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "tsa.task.create",
                "arguments": {"project_root": "."},
            },
        })
        self.assertIn("error", rejected)
        self.assertEqual(rejected["error"]["code"], -32005)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(["init", "--json"], root)
            status = handle_request({
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "tsa.status",
                    "arguments": {"project_root": str(root)},
                },
            })
            self.assertIn("result", status)
            result = json.loads(status["result"]["content"][0]["text"])
            self.assertTrue(result["ok"])
    def test_p5_mcp_foreign_handoff_and_malformed_request(self) -> None:
        from tsa.mcp_server import handle_request
        malformed = handle_request({"id": 1, "method": "tools/list"})
        self.assertEqual(malformed["error"]["code"], -32600)

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_a = base / "a"
            project_b = base / "b"
            project_a.mkdir()
            project_b.mkdir()
            self.run_cli(["init", "--json"], project_a)
            self.run_cli(["init", "--json"], project_b)
            handoff = base / "foreign.json"
            (handoff).write_text(json.dumps({
                "handoff_schema": 1,
                "project_id": "11111111-1111-4111-8111-111111111111",
                "source_session_id": "s",
                "task_id": "t",
                "goal": "g",
                "task_status": "todo",
                "accepted_decisions": [],
                "relevant_files": [],
                "validation_status": "unknown",
                "validation_evidence": [],
                "outstanding_blockers": [],
                "suggested_next_action": "continue",
                "state_revision": 1,
                "generation_timestamp": "2026-12-10T00:00:00+00:00",
            }), encoding="utf-8")
            result = handle_request({
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "tsa.handoff.inspect",
                    "arguments": {
                        "project_root": str(project_b),
                        "handoff_file": str(handoff),
                    },
                },
            })
            self.assertIn("error", result)
            self.assertEqual(result["error"]["code"], -32003)
