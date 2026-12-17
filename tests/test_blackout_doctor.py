#!/usr/bin/env python3
"""Automated unit tests for Corpoelec Shield (blackout_doctor.py + manifests)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCTOR = REPO_ROOT / "skills" / "corpoelec-shield" / "scripts" / "blackout_doctor.py"


def run_git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


class TestCorpoelecShield(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="corpoelec_shield_test_"))
        run_git(self.tmp, "init", "-q")
        run_git(self.tmp, "config", "user.email", "test@example.com")
        run_git(self.tmp, "config", "user.name", "Test User")
        (self.tmp / "package.json").write_text(json.dumps({"name": "demo", "version": "1.0.0"}), encoding="utf-8")
        (self.tmp / "index.ts").write_text("export const ok = true;\n", encoding="utf-8")
        run_git(self.tmp, "add", ".")
        run_git(self.tmp, "commit", "-q", "-m", "initial commit")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_doctor(self, *extra_args: str) -> tuple[int, dict]:
        res = subprocess.run(
            [sys.executable, str(DOCTOR), str(self.tmp), "--json", *extra_args],
            capture_output=True,
            text=True,
        )
        # When write flags print a message before JSON, parse from first '{'
        stdout = res.stdout
        idx = stdout.find("{")
        payload = json.loads(stdout[idx:]) if idx != -1 else {}
        return res.returncode, payload

    def test_healthy_repo_returns_zero(self) -> None:
        rc, report = self.run_doctor()
        self.assertEqual(rc, 0)
        self.assertEqual(report["summary"], {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0})

    def test_init_state_excludes_blackout_and_creates_checkpoint(self) -> None:
        rc, report = self.run_doctor("--init-state")
        # Newly created checkpoint has status IN_PROGRESS -> MEDIUM warning (rc=1)
        self.assertEqual(rc, 1)
        state_file = self.tmp / ".blackout" / "SESSION_STATE.md"
        self.assertTrue(state_file.exists())
        exclude_text = (self.tmp / ".git" / "info" / "exclude").read_text(encoding="utf-8")
        self.assertIn(".blackout/", exclude_text)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("SESSION_INTERRUPTED_STATE", codes)
        self.assertNotIn("BLACKOUT_DIR_NOT_EXCLUDED", codes)

    def test_detects_and_safely_cleans_stale_git_lock(self) -> None:
        lock_file = self.tmp / ".git" / "index.lock"
        lock_file.write_text("", encoding="utf-8")
        rc, report = self.run_doctor()
        self.assertEqual(rc, 2)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("GIT_STALE_LOCK", codes)

        rc_clean, report_clean = self.run_doctor("--clean-stale-locks")
        self.assertEqual(rc_clean, 0)
        self.assertFalse(lock_file.exists())
        self.assertEqual(report_clean["summary"]["CRITICAL"], 0)

    def test_detects_zero_byte_modified_file_and_corrupt_json(self) -> None:
        (self.tmp / "package.json").write_text("", encoding="utf-8")
        (self.tmp / "tsconfig.json").write_text("{ invalid json", encoding="utf-8")
        rc, report = self.run_doctor()
        self.assertEqual(rc, 2)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("WORKTREE_ZERO_BYTE_FILE", codes)
        self.assertIn("JSON_EMPTY_TRUNCATED", codes)
        self.assertIn("JSON_CORRUPT_SYNTAX", codes)

    def test_detects_zero_byte_git_object_and_npm_staging(self) -> None:
        bad_obj_dir = self.tmp / ".git" / "objects" / "ab"
        bad_obj_dir.mkdir(parents=True, exist_ok=True)
        (bad_obj_dir / "cdef1234567890abcdef1234567890abcdef12").write_bytes(b"")
        (self.tmp / "node_modules" / ".staging").mkdir(parents=True, exist_ok=True)

        rc, report = self.run_doctor()
        self.assertEqual(rc, 2)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("GIT_ZERO_BYTE_OBJECT", codes)
        self.assertIn("NPM_INTERRUPTED_STAGING", codes)

    def test_manifests_and_budgets_are_valid(self) -> None:
        agy_manifest = json.loads((REPO_ROOT / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(agy_manifest["name"], "corpoelec-shield")
        self.assertLessEqual(len(agy_manifest["suggestedPrompts"]), 3)
        self.assertTrue((REPO_ROOT / agy_manifest["logo"]).exists())

        claude_manifest = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude_manifest["name"], "corpoelec-shield")

        rule_text = (REPO_ROOT / "rules" / "corpoelec-shield-protocol.md").read_text(encoding="utf-8")
        self.assertIn("trigger: always_on", rule_text)
        self.assertLess(len(rule_text.encode("utf-8")), 2400)

        skill_text = (REPO_ROOT / "skills" / "corpoelec-shield" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: corpoelec-shield", skill_text)
        self.assertLess(len(skill_text.encode("utf-8")), 24000)

        agent_text = (REPO_ROOT / "agents" / "corpoelec-guardian.md").read_text(encoding="utf-8")
        self.assertIn("name: corpoelec-guardian", agent_text)
        self.assertIn("mainAgent: true", agent_text)
        self.assertIn("subagent: true", agent_text)


if __name__ == "__main__":
    unittest.main()
