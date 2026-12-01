#!/usr/bin/env python3
"""Local tests for the Pages workflow draft-PR lock.

Fails if the Quality gate job is renamed, if pull_request drops
ready_for_review, or if the draft-skip condition is removed or weakened.
Stdlib only (no PyYAML).
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "deploy-pages.yml"

REQUIRED_PR_TYPES = ("opened", "synchronize", "reopened", "ready_for_review")
REQUIRED_CONDITION = (
    "github.event_name != 'pull_request' || github.event.pull_request.draft == false"
)
REQUIRED_JOB_NAME = "Quality gate"


def _read() -> str:
    if not WORKFLOW.is_file():
        raise FileNotFoundError(f"workflow missing: {WORKFLOW}")
    return WORKFLOW.read_text(encoding="utf-8")


def _unquoted(value: str) -> str:
    value = value.strip()
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    return value


def _job_quality_block(text: str) -> str:
    """Return the YAML block for jobs.quality (until the next top-level job)."""
    match = re.search(r"(?m)^  quality:\n", text)
    if not match:
        raise AssertionError("job id 'quality' introuvable")
    start = match.start()
    nxt = re.search(r"(?m)^  [A-Za-z0-9_]+:\n", text[match.end():])
    end = match.end() + nxt.start() if nxt else len(text)
    return text[start:end]


class DeployPagesWorkflowLock(unittest.TestCase):
    def setUp(self):
        self.text = _read()
        self.quality = _job_quality_block(self.text)

    def test_job_name_is_quality_gate(self):
        names = re.findall(r"(?m)^    name:\s*(.+)$", self.quality)
        self.assertTrue(names, "jobs.quality.name manquant")
        self.assertEqual(_unquoted(names[0]), REQUIRED_JOB_NAME)

    def test_pull_request_types_include_ready_for_review(self):
        # Extract the pull_request: block under on:
        m = re.search(
            r"(?ms)^  pull_request:\n(?P<body>(?:    .*\n)+)",
            self.text,
        )
        self.assertIsNotNone(m, "on.pull_request introuvable")
        body = m.group("body")
        types_line = re.search(r"(?m)^    types:\s*\[([^\]]+)\]\s*$", body)
        self.assertIsNotNone(
            types_line,
            "on.pull_request.types manquant (ready_for_review n'est pas un type par défaut)",
        )
        types = [t.strip() for t in types_line.group(1).split(",")]
        for required in REQUIRED_PR_TYPES:
            self.assertIn(
                required,
                types,
                f"type pull_request manquant: {required}",
            )

    def test_draft_skip_condition_present_and_exact(self):
        ifs = re.findall(r"(?m)^    if:\s*(.+)$", self.quality)
        self.assertTrue(ifs, "condition if: du job Quality gate manquante")
        cond = _unquoted(ifs[0]).strip()
        # Allow optional ${{ }} wrapping, but the expression must be exactly the lock.
        cond = re.sub(r"^\$\{\{\s*", "", cond)
        cond = re.sub(r"\s*\}\}$", "", cond).strip()
        self.assertEqual(
            cond,
            REQUIRED_CONDITION,
            "la condition doit sauter uniquement les PR draft et tourner sur push/main et PR non draft",
        )

    def test_condition_still_runs_on_push_and_non_draft_pr(self):
        # Guard against a too-narrow condition such as "never on pull_request".
        cond = _unquoted(re.findall(r"(?m)^    if:\s*(.+)$", self.quality)[0])
        cond = re.sub(r"^\$\{\{\s*|\s*\}\}$", "", cond).strip()
        self.assertIn("github.event_name != 'pull_request'", cond)
        self.assertIn("github.event.pull_request.draft == false", cond)
        self.assertIn("||", cond)

    def test_removing_ready_for_review_would_fail(self):
        # Meta: the assertion above is the lock. Also fail if types is empty or defaulted away.
        m = re.search(r"(?m)^    types:\s*\[([^\]]+)\]\s*$", self.text)
        self.assertIsNotNone(m)
        self.assertIn("ready_for_review", [t.strip() for t in m.group(1).split(",")])


if __name__ == "__main__":
    unittest.main()


REQUIRED_STATUS_CONTEXT = "quality-verdict"
REQUIRED_ON_MISSING = "--on-missing pending"
REQUIRED_REPORT_STATUS = "--report-status quality-verdict"
REQUIRED_TARGET_SHA = "github.event.pull_request.head.sha"
REQUIRED_PERMISSIONS = ("contents: read", "pages: write", "id-token: write", "statuses: write")
DEPLOY_IF = (
    "github.ref == 'refs/heads/main' && "
    "(github.event_name == 'push' || github.event_name == 'workflow_dispatch')"
)


def _job_block(text: str, job_id: str) -> str:
    match = re.search(rf"(?m)^  {re.escape(job_id)}:\n", text)
    if not match:
        raise AssertionError(f"job id {job_id!r} introuvable")
    nxt = re.search(r"(?m)^  [A-Za-z0-9_]+:\n", text[match.end():])
    end = match.end() + nxt.start() if nxt else len(text)
    return text[match.start():end]


class DeployPagesPendingStatusLock(unittest.TestCase):
    def setUp(self):
        self.text = _read()
        self.quality = _job_quality_block(self.text)
        self.build = _job_block(self.text, "build")
        self.deploy = _job_block(self.text, "deploy")

    def test_statuses_write_permission(self):
        perms = re.search(r"(?ms)^permissions:\n(?P<body>(?:  .*\n)+)", self.text)
        self.assertIsNotNone(perms, "permissions: manquant")
        body = perms.group("body")
        for line in REQUIRED_PERMISSIONS:
            self.assertIn(line, body, f"permission manquante: {line}")

    def test_pr_path_posts_pending_status_and_does_not_fail_closed(self):
        # The PR branch of the quality step must use pending mode + status.
        self.assertIn(REQUIRED_ON_MISSING, self.quality)
        self.assertIn(REQUIRED_REPORT_STATUS, self.quality)
        self.assertIn(REQUIRED_TARGET_SHA, self.quality)
        self.assertIn("github.event_name", self.quality)
        self.assertIn("pull_request", self.quality)

    def test_push_path_stays_strict(self):
        # The else branch must call the gate without --on-missing pending.
        # Isolate the else arm of the shell script.
        else_arm = re.search(
            r"(?ms)else\n(?P<body>.*?)(?:fi\n)",
            self.quality,
        )
        self.assertIsNotNone(else_arm, "branche else (push/main) introuvable")
        body = else_arm.group("body")
        self.assertIn("python3 scripts/quality_gate.py --repo . --commit HEAD", body)
        self.assertNotIn("--on-missing", body)
        self.assertNotIn("--report-status", body)

    def test_build_and_deploy_only_on_main_push_or_dispatch(self):
        for name, block in ("build", self.build), ("deploy", self.deploy):
            ifs = re.findall(r"(?m)^    if:\s*(.+)$", block)
            self.assertTrue(ifs, f"if: manquant sur le job {name}")
            cond = _unquoted(ifs[0]).strip()
            cond = re.sub(r"^\$\{\{\s*", "", cond)
            cond = re.sub(r"\s*\}\}$", "", cond).strip()
            self.assertEqual(cond, DEPLOY_IF, f"if: du job {name} modifié")

    def test_deploy_needs_quality_and_build(self):
        self.assertRegex(
            self.build,
            r"(?m)^    needs:\s*quality\s*$",
        )
        self.assertIn("needs: [quality, build]", self.deploy)

    def test_no_skipped_or_neutral_on_missing_verdict(self):
        # Guard against a later edit that would weaken the merge gate.
        self.assertNotRegex(
            self.quality,
            r"(?i)continue-on-error:\s*true",
        )
        self.assertNotIn("conclusion: skipped", self.quality)
        self.assertNotIn("conclusion: neutral", self.quality)
