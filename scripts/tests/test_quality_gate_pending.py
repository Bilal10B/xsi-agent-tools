#!/usr/bin/env python3
"""PR pending-status mode for quality_gate.py (FX-41).

A pull request without a Quality verdict must exit 0 and post a pending
commit status. Strict mode (push to main / deploy) must still exit 1 and
must not post a success status. A PASS verdict in PR mode posts success
and exits 0. Stdlib only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import quality_gate as qg  # noqa: E402


def init_repo(td: Path) -> Path:
    subprocess.run(
        ["git", "init", "-b", "main", str(td)],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(["git", "-C", str(td), "config", "user.email", "gate@example.com"], check=True)
    subprocess.run(["git", "-C", str(td), "config", "user.name", "Quality Gate Test"], check=True)
    subprocess.run(["git", "-C", str(td), "config", "commit.gpgsign", "false"], check=True)
    return td


def commit_all(repo: Path, message: str) -> str:
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", message],
        check=True,
        capture_output=True,
        text=True,
    )
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write(repo: Path, rel: str, body: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def verdict_body(content_sha: str, verdict: str = "PASS") -> str:
    return (
        "# VERDICT-QUALITY\n\n"
        f"- content_sha: {content_sha}\n"
        f"- verdict: {verdict}\n"
    )


def seed_site(repo: Path) -> str:
    write(repo, "index.html", "<html><body>hello</body></html>\n")
    write(
        repo,
        "llms.txt",
        "Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.\n",
    )
    return commit_all(repo, "site content")


class DecideCommitStatus(unittest.TestCase):
    def test_absent_strict_is_failure_exit_1(self):
        result = qg.GateResult(1, "ABSENT", commit="a" * 40, content_sha="b" * 40)
        state, code = qg.decide_commit_status(result, "fail")
        self.assertEqual(state, "failure")
        self.assertEqual(code, 1)

    def test_absent_pending_is_pending_exit_0(self):
        result = qg.GateResult(1, "ABSENT", commit="a" * 40, content_sha="b" * 40)
        state, code = qg.decide_commit_status(result, "pending")
        self.assertEqual(state, "pending")
        self.assertEqual(code, 0)

    def test_pass_is_success_in_both_modes(self):
        result = qg.GateResult(0, "PASS", commit="a" * 40, content_sha="b" * 40)
        self.assertEqual(qg.decide_commit_status(result, "fail"), ("success", 0))
        self.assertEqual(qg.decide_commit_status(result, "pending"), ("success", 0))

    def test_fail_verdict_stays_failure_even_in_pending_mode(self):
        result = qg.GateResult(1, "FAIL", commit="a" * 40, content_sha="b" * 40)
        state, code = qg.decide_commit_status(result, "pending")
        self.assertEqual(state, "failure")
        self.assertEqual(code, 1)

    def test_malformed_and_mismatch_are_failure(self):
        for status in ("MALFORMED", "MISMATCH"):
            result = qg.GateResult(1, status, commit="a" * 40, content_sha="b" * 40)
            state, code = qg.decide_commit_status(result, "pending")
            self.assertEqual((state, code), ("failure", 1), status)


class PostCommitStatus(unittest.TestCase):
    def test_posts_expected_payload(self):
        posted: list[tuple[str, dict, str]] = []

        def fake(url, payload, token):
            posted.append((url, payload, token))
            return {"id": 42, "state": payload["state"]}

        out = qg.post_commit_status(
            sha="a" * 40,
            state="pending",
            context="quality-verdict",
            description="Waiting",
            token="t0ken",
            repository="xsi-hq/xsi-agent-tools",
            api_url="https://api.github.com",
            target_url="https://github.com/xsi-hq/xsi-agent-tools/actions/runs/1",
            poster=fake,
        )
        self.assertEqual(out["id"], 42)
        url, payload, token = posted[0]
        self.assertEqual(
            url,
            "https://api.github.com/repos/xsi-hq/xsi-agent-tools/statuses/" + "a" * 40,
        )
        self.assertEqual(payload["state"], "pending")
        self.assertEqual(payload["context"], "quality-verdict")
        self.assertEqual(payload["description"], "Waiting")
        self.assertTrue(payload["target_url"].endswith("/actions/runs/1"))
        self.assertEqual(token, "t0ken")

    def test_rejects_bad_state_or_sha(self):
        def fake(url, payload, token):
            raise AssertionError("should not be called")

        with self.assertRaises(ValueError):
            qg.post_commit_status(
                sha="not-a-sha",
                state="pending",
                context="quality-verdict",
                description="x",
                token="t",
                repository="xsi-hq/xsi-agent-tools",
                poster=fake,
            )
        with self.assertRaises(ValueError):
            qg.post_commit_status(
                sha="a" * 40,
                state="skipped",
                context="quality-verdict",
                description="x",
                token="t",
                repository="xsi-hq/xsi-agent-tools",
                poster=fake,
            )


class PendingModeIntegration(unittest.TestCase):
    def setUp(self):
        self._posted: list[tuple[str, dict, str]] = []
        self._orig = qg._http_post_status
        self._token = os.environ.get("GITHUB_TOKEN")
        self._repo = os.environ.get("GITHUB_REPOSITORY")
        os.environ["GITHUB_TOKEN"] = "test-token"
        os.environ["GITHUB_REPOSITORY"] = "xsi-hq/xsi-agent-tools"

        def fake(url, payload, token):
            self._posted.append((url, payload, token))
            return {"id": len(self._posted), "state": payload["state"]}

        qg._http_post_status = fake

    def tearDown(self):
        qg._http_post_status = self._orig
        if self._token is None:
            os.environ.pop("GITHUB_TOKEN", None)
        else:
            os.environ["GITHUB_TOKEN"] = self._token
        if self._repo is None:
            os.environ.pop("GITHUB_REPOSITORY", None)
        else:
            os.environ["GITHUB_REPOSITORY"] = self._repo

    def test_pr_without_verdict_exits_0_and_posts_pending(self):
        with tempfile.TemporaryDirectory(prefix="qg-pending-") as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            argv = [
                "--repo",
                str(repo),
                "--commit",
                "HEAD",
                "--skip-claim-guard",
                "--on-missing",
                "pending",
                "--report-status",
                "--target-sha",
                head,
                "--json",
            ]
            code = qg.main(argv)
            self.assertEqual(code, 0)
            self.assertEqual(len(self._posted), 1)
            _url, payload, _token = self._posted[0]
            self.assertEqual(payload["state"], "pending")
            self.assertEqual(payload["context"], "quality-verdict")
            self.assertIn(head, _url)

    def test_strict_without_verdict_exits_1_and_posts_nothing(self):
        with tempfile.TemporaryDirectory(prefix="qg-strict-") as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            code = qg.main(
                ["--repo", str(repo), "--commit", "HEAD", "--skip-claim-guard", "--json"]
            )
            self.assertEqual(code, 1)
            self.assertEqual(self._posted, [])

    def test_pr_with_pass_exits_0_and_posts_success(self):
        with tempfile.TemporaryDirectory(prefix="qg-pass-") as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            sha = qg.content_tree_sha(repo, "HEAD")
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            head = commit_all(repo, "add PASS verdict")
            # CONTENT_SHA is unchanged by a .quality-only commit.
            self.assertEqual(qg.content_tree_sha(repo, head), sha)
            code = qg.main(
                [
                    "--repo",
                    str(repo),
                    "--commit",
                    "HEAD",
                    "--skip-claim-guard",
                    "--on-missing",
                    "pending",
                    "--report-status",
                    "--target-sha",
                    head,
                    "--json",
                ]
            )
            self.assertEqual(code, 0)
            self.assertEqual(self._posted[0][1]["state"], "success")
            self.assertEqual(self._posted[0][1]["context"], "quality-verdict")

    def test_pr_with_fail_verdict_exits_1_and_posts_failure(self):
        with tempfile.TemporaryDirectory(prefix="qg-fail-") as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            sha = qg.content_tree_sha(repo, "HEAD")
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "FAIL"))
            head = commit_all(repo, "add FAIL verdict")
            code = qg.main(
                [
                    "--repo",
                    str(repo),
                    "--commit",
                    "HEAD",
                    "--skip-claim-guard",
                    "--on-missing",
                    "pending",
                    "--report-status",
                    "--target-sha",
                    head,
                    "--json",
                ]
            )
            self.assertEqual(code, 1)
            self.assertEqual(self._posted[0][1]["state"], "failure")

    def test_report_status_without_token_fails_closed(self):
        with tempfile.TemporaryDirectory(prefix="qg-token-") as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            # Force empty token even if the environment has one.
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True, require_claim_guard=False)
            out = qg.apply_status_reporting(
                result,
                on_missing="pending",
                report_status="quality-verdict",
                target_sha=result.commit,
                token="",
                repository="xsi-hq/xsi-agent-tools",
            )
            self.assertEqual(out.effective_exit(), 2)
            self.assertEqual(out.status, "ERROR")
            self.assertEqual(self._posted, [])

    def test_missing_token_on_cli_fail_closed(self):
        with tempfile.TemporaryDirectory(prefix="qg-token-cli-") as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            import os

            old = os.environ.get("GITHUB_TOKEN")
            os.environ["GITHUB_TOKEN"] = ""
            os.environ.pop("GITHUB_TOKEN", None)
            try:
                code = qg.main(
                    [
                        "--repo",
                        str(repo),
                        "--commit",
                        "HEAD",
                        "--skip-claim-guard",
                        "--on-missing",
                        "pending",
                        "--report-status",
                    ]
                )
            finally:
                if old is not None:
                    os.environ["GITHUB_TOKEN"] = old
            self.assertEqual(code, 2)
            self.assertEqual(self._posted, [])


if __name__ == "__main__":
    unittest.main()
