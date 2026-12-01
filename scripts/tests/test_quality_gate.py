#!/usr/bin/env python3
"""Unit tests for quality_gate.py."""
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


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=check,
        capture_output=True,
        text=True,
    )


def init_repo(td: Path) -> Path:
    _git = subprocess.run
    _git(["git", "init", "-b", "main", str(td)], check=True, capture_output=True, text=True)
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


def verdict_body(content_sha: str, verdict: str = "PASS", extra: str = "") -> str:
    return (
        "# VERDICT-QUALITY\n\n"
        f"- content_sha: {content_sha}\n"
        f"- verdict: {verdict}\n"
        + (f"\n{extra}\n" if extra else "")
    )


def seed_site(repo: Path) -> str:
    write(repo, "index.html", "<html><body>hello</body></html>\n")
    write(repo, "llms.txt", "Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.\n")
    write(repo, "CNAME", "tools.xsi-ai.com\n")
    return commit_all(repo, "site content")


class QualityGateShaRule(unittest.TestCase):
    def test_content_sha_equals_tree_when_no_quality_dir(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            tree = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD^{tree}"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(qg.content_tree_sha(repo, head), tree)

    def test_adding_quality_verdict_does_not_change_content_sha(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            sha_before = qg.content_tree_sha(repo, head)
            write(
                repo,
                f".quality/VERDICT-QUALITY-{sha_before}.md",
                verdict_body(sha_before, "PASS"),
            )
            after = commit_all(repo, "add verdict")
            self.assertNotEqual(after, head)
            self.assertEqual(qg.content_tree_sha(repo, after), sha_before)
            self.assertEqual(qg.content_tree_sha(repo, head), sha_before)


class QualityGateVerdictCases(unittest.TestCase):
    def _repo_with_content(self):
        td = tempfile.TemporaryDirectory()
        repo = init_repo(Path(td.name))
        head = seed_site(repo)
        sha = qg.content_tree_sha(repo, head)
        return td, repo, head, sha

    def test_verdict_absent(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            result = qg.evaluate(repo, head, skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "ABSENT")
            self.assertEqual(result.content_sha, sha)
            self.assertTrue(any("absent" in r for r in result.reasons))
            code_cli = qg.main(["--repo", str(repo), "--commit", head, "--skip-claim-guard"])
            self.assertEqual(code_cli, 1)

    def test_verdict_fail(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "FAIL"))
            commit_all(repo, "quality fail")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "FAIL")
            self.assertIn(sha, result.verdict_file)

    def test_pass_for_another_sha_is_not_accepted(self):
        td, repo, head, sha = self._repo_with_content()
        other = "0123456789abcdef0123456789abcdef01234567"
        with td:
            write(repo, f".quality/VERDICT-QUALITY-{other}.md", verdict_body(other, "PASS"))
            commit_all(repo, "verdict for a different sha")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "ABSENT")
            self.assertTrue(any("absent" in r for r in result.reasons))

    def test_pass_filename_right_but_body_sha_wrong_is_mismatch(self):
        td, repo, head, sha = self._repo_with_content()
        other = "0123456789abcdef0123456789abcdef01234567"
        with td:
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(other, "PASS"))
            commit_all(repo, "mismatched content_sha field")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "MISMATCH")

    def test_pass_for_the_correct_sha(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            new = commit_all(repo, "quality pass")
            result = qg.evaluate(repo, new, skip_claim_guard=True)
            self.assertEqual(result.code, 0)
            self.assertEqual(result.status, "PASS")
            self.assertEqual(result.content_sha, sha)
            self.assertEqual(result.commit, new)
            code_cli = qg.main(["--repo", str(repo), "--commit", "HEAD", "--skip-claim-guard"])
            self.assertEqual(code_cli, 0)

    def test_malformed_empty_file(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", "\n")
            commit_all(repo, "empty verdict")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "MALFORMED")

    def test_malformed_missing_verdict_line(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            write(
                repo,
                f".quality/VERDICT-QUALITY-{sha}.md",
                f"# notes\n\n- content_sha: {sha}\n\nLooks good but no verdict line.\n",
            )
            commit_all(repo, "no verdict line")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "MALFORMED")
            self.assertTrue(any("mal formé" in r or "verdict" in r for r in result.reasons))

    def test_malformed_missing_content_sha_line(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            write(
                repo,
                f".quality/VERDICT-QUALITY-{sha}.md",
                f"# VERDICT\n\n- verdict: PASS\n\nsha mentioned in prose only: {sha}\n",
            )
            commit_all(repo, "no content_sha field")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "MALFORMED")

    def test_fail_wins_over_pass_in_same_file(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            body = verdict_body(sha, "PASS") + "\n- verdict: FAIL\n"
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", body)
            commit_all(repo, "conflicting verdicts")
            result = qg.evaluate(repo, "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "FAIL")

    def test_external_review_dir_pass_is_not_enough(self):
        td, repo, head, sha = self._repo_with_content()
        with td:
            review = repo / "outside-review"
            write(repo, f"outside-review/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            result = qg.evaluate(
                repo, head, review_dirs=[review], skip_claim_guard=True
            )
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "ABSENT")
            self.assertTrue(any("hors du commit" in r for r in result.reasons))


class QualityGateCliAndErrors(unittest.TestCase):
    def test_print_content_sha(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            sha = qg.content_tree_sha(repo, head)
            result = qg.run(["--repo", str(repo), "--commit", head, "--print-content-sha"])
            self.assertEqual(result.code, 0)
            self.assertEqual(result.content_sha, sha)
            self.assertEqual(result.status, "PRINT")

    def test_unknown_commit_is_exit_2(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            seed_site(repo)
            result = qg.evaluate(repo, "deadbeefdeadbeefdeadbeefdeadbeefdeadbeef", skip_claim_guard=True)
            self.assertEqual(result.code, 2)
            self.assertEqual(result.status, "ERROR")

    def test_not_a_repo_is_exit_2(self):
        with tempfile.TemporaryDirectory() as td:
            result = qg.evaluate(Path(td), "HEAD", skip_claim_guard=True)
            self.assertEqual(result.code, 2)
            self.assertEqual(result.status, "ERROR")

    def test_json_output_absent(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "quality_gate.py"),
                    "--repo",
                    str(repo),
                    "--commit",
                    head,
                    "--skip-claim-guard",
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "ABSENT")
            self.assertEqual(payload["exit"], 1)
            self.assertTrue(payload["content_sha"])


class QualityGateClaimGuard(unittest.TestCase):
    def test_claim_guard_violation_fails_gate(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            write(repo, "index.html", "<p>We track Perplexity and Gemini.</p>\n")
            head = commit_all(repo, "bad claims")
            sha = qg.content_tree_sha(repo, head)
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            commit_all(repo, "quality pass (claims still bad)")
            result = qg.evaluate(
                repo,
                "HEAD",
                skip_claim_guard=False,
                require_claim_guard=True,
                claim_guard_path=str(SCRIPTS / "claim_guard.py"),
                self_path=SCRIPTS / "quality_gate.py",
            )
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "FAIL")
            self.assertIsNotNone(result.claim_guard)
            self.assertNotEqual(result.claim_guard["code"], 0)

    def test_claim_guard_clean_with_pass_succeeds(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            write(repo, "index.html", "<p>Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.</p>\n")
            write(
                repo,
                "llms.txt",
                "ChatGPT is listed. Perplexity, Gemini and Claude are not tracked yet.\n",
            )
            head = commit_all(repo, "clean site")
            sha = qg.content_tree_sha(repo, head)
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            commit_all(repo, "quality pass")
            result = qg.evaluate(
                repo,
                "HEAD",
                skip_claim_guard=False,
                require_claim_guard=True,
                claim_guard_path=str(SCRIPTS / "claim_guard.py"),
                self_path=SCRIPTS / "quality_gate.py",
            )
            self.assertEqual(result.code, 0, result.reasons)
            self.assertEqual(result.status, "PASS")
            self.assertEqual(result.claim_guard["code"], 0)

    def test_binary_assets_do_not_crash_claim_guard(self):
        """A PNG (or other binary) in the tree must not break the gate."""
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            write(repo, "index.html", "<p>ok</p>\n")
            png = Path(td) / "assets" / "pixel.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\xff" * 20)
            head = commit_all(repo, "site with png")
            sha = qg.content_tree_sha(repo, head)
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            commit_all(repo, "quality pass")
            result = qg.evaluate(
                repo,
                "HEAD",
                skip_claim_guard=False,
                require_claim_guard=True,
                claim_guard_path=str(SCRIPTS / "claim_guard.py"),
                self_path=SCRIPTS / "quality_gate.py",
            )
            self.assertEqual(result.code, 0, result.reasons)
            self.assertEqual(result.status, "PASS")

    def test_claim_guard_missing_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            head = seed_site(repo)
            sha = qg.content_tree_sha(repo, head)
            write(repo, f".quality/VERDICT-QUALITY-{sha}.md", verdict_body(sha, "PASS"))
            commit_all(repo, "quality pass")
            result = qg.evaluate(
                repo,
                "HEAD",
                skip_claim_guard=False,
                require_claim_guard=True,
                claim_guard_path=str(repo / "no-such-claim-guard.py"),
                self_path=repo / "missing-quality-gate.py",
            )
            self.assertEqual(result.code, 1)
            self.assertEqual(result.status, "FAIL")
            self.assertTrue(any("claim_guard.py introuvable" in r for r in result.reasons))


class QualityGateParseHelpers(unittest.TestCase):
    def test_parse_accepts_bold_french_verdict_global(self):
        sha = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        body = (
            f"# VERDICT Quality\n\n"
            f"- content_sha: {sha}\n\n"
            f"**Verdict global : PASS**\n"
        )
        status, reasons = qg.parse_verdict(body, sha)
        self.assertEqual(status, "PASS", reasons)

    def test_parse_rejects_empty(self):
        status, _ = qg.parse_verdict("  \n", "a" * 40)
        self.assertEqual(status, "MALFORMED")

    def test_parse_sha40_pass(self):
        sha = "a" * 40
        status, reasons = qg.parse_verdict(verdict_body(sha, "PASS"), sha)
        self.assertEqual(status, "PASS", reasons)

    def test_parse_sha64_pass(self):
        sha = "b" * 64
        status, reasons = qg.parse_verdict(verdict_body(sha, "PASS"), sha)
        self.assertEqual(status, "PASS", reasons)

    def test_parse_sha64_different_is_mismatch(self):
        expected = "b" * 64
        other = "c" * 64
        status, reasons = qg.parse_verdict(verdict_body(other, "PASS"), expected)
        self.assertEqual(status, "MISMATCH", reasons)

    def test_parse_rejects_length_39(self):
        status, _ = qg.parse_verdict(verdict_body("a" * 39, "PASS"), "a" * 40)
        self.assertEqual(status, "MALFORMED")

    def test_parse_rejects_length_41(self):
        status, _ = qg.parse_verdict(verdict_body("a" * 41, "PASS"), "a" * 40)
        self.assertEqual(status, "MALFORMED")

    def test_parse_rejects_length_63(self):
        status, _ = qg.parse_verdict(verdict_body("b" * 63, "PASS"), "b" * 64)
        self.assertEqual(status, "MALFORMED")

    def test_parse_rejects_length_65(self):
        status, _ = qg.parse_verdict(verdict_body("b" * 65, "PASS"), "b" * 64)
        self.assertEqual(status, "MALFORMED")

    def test_parse_rejects_non_hex(self):
        sha40 = "a" * 39 + "g"
        status, _ = qg.parse_verdict(verdict_body(sha40, "PASS"), "a" * 40)
        self.assertEqual(status, "MALFORMED")
        sha64 = "b" * 63 + "g"
        status, _ = qg.parse_verdict(verdict_body(sha64, "PASS"), "b" * 64)
        self.assertEqual(status, "MALFORMED")

    def test_parse_accepts_uppercase(self):
        sha40 = "A" * 40
        status, reasons = qg.parse_verdict(verdict_body(sha40, "PASS"), sha40.lower())
        self.assertEqual(status, "PASS", reasons)
        status, reasons = qg.parse_verdict(verdict_body(sha40.lower(), "PASS"), sha40)
        self.assertEqual(status, "PASS", reasons)
        sha64 = "ABCDEF" + "b" * 58
        status, reasons = qg.parse_verdict(verdict_body(sha64, "PASS"), sha64.lower())
        self.assertEqual(status, "PASS", reasons)
        status, reasons = qg.parse_verdict(verdict_body(sha64.lower(), "PASS"), sha64)
        self.assertEqual(status, "PASS", reasons)


if __name__ == "__main__":
    unittest.main()
