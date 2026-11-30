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
