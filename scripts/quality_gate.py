#!/usr/bin/env python3
"""Refuse a site deploy or a push to main without a Quality PASS for the exact content SHA.

SHA rule (content tree, unambiguous):
  CONTENT_SHA is the Git tree object of the given commit after removing the
  `.quality/` directory. Adding or changing only files under `.quality/` does
  not change CONTENT_SHA, so Quality can commit the verdict without invalidating
  the identifier it signs.

Verdict file (full 40-char lowercase hex):
  <repo>/.quality/VERDICT-QUALITY-<CONTENT_SHA>.md   (required in the commit;
      this is what GitHub Actions and the pre-push hook can see)
  Optional copy (source of truth for Quality, not visible to GitHub CI):
      xsi-hq/review/<ticket>/VERDICT-QUALITY-<CONTENT_SHA>.md

Required body (fail-closed if missing or malformed):

    # VERDICT-QUALITY

    - content_sha: <CONTENT_SHA>
    - verdict: PASS

  `verdict: FAIL` always wins over PASS. The content_sha field must equal the
  computed CONTENT_SHA. A file named for a different SHA does not count.

This script does not depend on /workspace at runtime. A copy ships in the
site repository (`scripts/quality_gate.py`) together with `claim_guard.py`.
claim_guard is run on the commit tree excluding `.quality/`, `.github/` and
`scripts/`.

Exit codes:
  0 = PASS (verdict PASS for this CONTENT_SHA, and claim_guard is clean)
  1 = gate failure (ABSENT, FAIL, MISMATCH, MALFORMED, or claim_guard)
  2 = invalid input (not a git repo, unknown commit, bad CLI)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


VERDICT_NAME = "VERDICT-QUALITY-{sha}.md"
QUALITY_DIR = ".quality"
EXCLUDED_FROM_CLAIMS = (".quality", ".github", "scripts", ".git")

CONTENT_SHA_LINE = re.compile(
    r"(?im)^\s*(?:[-*]|\d+\.)?\s*\*?\*?content[_\s-]?sha\*?\*?\s*[:：]\s*`?([0-9a-f]{40})`?"
)
# Structured verdict / status / résultat (global) line. FAIL and PASS captured.
VERDICT_LINE = re.compile(
    r"(?im)^\s*(?:[-*]|\d+\.)?\s*\*?\*?(?:verdict(?:\s+global)?|status|"
    r"r[ée]sultat(?:\s+global)?)\*?\*?\s*[:：]\s*\*?\*?(PASS|FAIL)\b"
)
SHA40 = re.compile(r"^[0-9a-f]{40}$")


@dataclass
class GateResult:
    code: int
    status: str
    commit: str = ""
    content_sha: str = ""
    verdict_file: str = ""
    reasons: list[str] = field(default_factory=list)
    claim_guard: dict[str, Any] | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "exit": self.code,
            "commit": self.commit,
            "content_sha": self.content_sha,
            "verdict_file": self.verdict_file,
            "reasons": list(self.reasons),
            "claim_guard": self.claim_guard,
        }


def _git(
    repo: Path,
    *args: str,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env=env,
        check=check,
        capture_output=True,
        text=True,
    )


def resolve_commit(repo: Path, commit: str) -> str:
    try:
        out = _git(repo, "rev-parse", "--verify", f"{commit}^{{commit}}")
    except subprocess.CalledProcessError as exc:
        raise ValueError(
            f"commit introuvable: {commit} ({(exc.stderr or exc.stdout or '').strip()})"
        ) from exc
    sha = out.stdout.strip()
    if not SHA40.match(sha):
        raise ValueError(f"rev-parse n'a pas renvoyé un sha 40 caractères: {sha!r}")
    return sha


def content_tree_sha(repo: Path, commit: str) -> str:
    """Git tree SHA of `commit` with `.quality/` removed."""
    full = resolve_commit(repo, commit)
    git_dir = _git(repo, "rev-parse", "--absolute-git-dir").stdout.strip()
    with tempfile.TemporaryDirectory(prefix="qg-index-") as td:
        env = os.environ.copy()
        env["GIT_INDEX_FILE"] = os.path.join(td, "index")
        env["GIT_DIR"] = git_dir
        # Isolate from the worktree so read-tree/write-tree only use the index.
        env["GIT_WORK_TREE"] = td
        subprocess.run(
            ["git", "read-tree", full],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            [
                "git",
                "rm",
                "-r",
                "--cached",
                "--ignore-unmatch",
                "-f",
                "-q",
                QUALITY_DIR,
            ],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        written = subprocess.run(
            ["git", "write-tree"],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        sha = written.stdout.strip()
    if not SHA40.match(sha):
        raise ValueError(f"write-tree n'a pas renvoyé un sha 40 caractères: {sha!r}")
    return sha


def git_show_bytes(repo: Path, commit: str, path: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "-C", str(repo), "show", f"{commit}:{path}"],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def git_show(repo: Path, commit: str, path: str) -> str | None:
    raw = git_show_bytes(repo, commit, path)
    if raw is None:
        return None
    return raw.decode("utf-8", errors="replace")


def should_extract_for_claims(rel: str) -> bool:
    """Match claim_guard's scan set without importing it (CI-safe)."""
    path = Path(rel)
    if path.suffix.lower() in {".md", ".html", ".htm", ".txt"}:
        return True
    return path.name.lower() in {
        "readme",
        "index.html",
        "readme.md",
        "llms.txt",
        "about.html",
        "llms-full.txt",
    }


def parse_verdict(body: str, expected_sha: str) -> tuple[str, list[str]]:
    """Return (PASS|FAIL|MALFORMED|MISMATCH, reasons)."""
    if body is None or not body.strip():
        return "MALFORMED", ["fichier de verdict vide"]

    sha_hits = [m.group(1).lower() for m in CONTENT_SHA_LINE.finditer(body)]
    verdicts = [m.group(1).upper() for m in VERDICT_LINE.finditer(body)]

    if not sha_hits:
        return "MALFORMED", [
            "fichier mal formé: ligne 'content_sha: <40 hex>' obligatoire"
        ]
    if not verdicts:
        return "MALFORMED", [
            "fichier mal formé: ligne 'verdict: PASS' ou 'verdict: FAIL' obligatoire"
        ]

    expected = expected_sha.lower()
    if any(s != expected for s in sha_hits):
        wrong = [s for s in sha_hits if s != expected]
        return "MISMATCH", [
            "content_sha du fichier (%s) ≠ CONTENT_SHA attendu (%s)"
            % (wrong[0], expected)
        ]

    if "FAIL" in verdicts:
        return "FAIL", ["verdict: FAIL pour ce CONTENT_SHA"]
    return "PASS", []


def verdict_filename(content_sha: str) -> str:
    return VERDICT_NAME.format(sha=content_sha.lower())


def find_verdict_in_commit(repo: Path, commit: str, content_sha: str) -> tuple[str | None, str | None]:
    rel = f"{QUALITY_DIR}/{verdict_filename(content_sha)}"
    body = git_show(repo, commit, rel)
    if body is None:
        return None, None
    return rel, body


def find_verdict_on_disk(directories: list[Path], content_sha: str) -> tuple[str | None, str | None]:
    name = verdict_filename(content_sha)
    for directory in directories:
        if not directory or not directory.is_dir():
            continue
        direct = directory / name
        candidates = [direct] if direct.is_file() else []
        if not candidates:
            candidates = sorted(directory.rglob(name))
        for path in candidates:
            if path.is_file():
                try:
                    return str(path), path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
    return None, None


def list_claim_paths(repo: Path, commit: str) -> list[str]:
    proc = _git(repo, "ls-tree", "-r", "--name-only", commit)
    paths = []
    for line in proc.stdout.splitlines():
        rel = line.strip()
        if not rel:
            continue
        parts = Path(rel).parts
        if parts and parts[0] in EXCLUDED_FROM_CLAIMS:
            continue
        paths.append(rel)
    return paths


def run_claim_guard_on_commit(
    repo: Path,
    commit: str,
    claim_guard: Path,
) -> dict[str, Any]:
    """Materialize included paths and run claim_guard.py. Never depends on /workspace layout."""
    rels = list_claim_paths(repo, commit)
    with tempfile.TemporaryDirectory(prefix="qg-claims-") as td:
        root = Path(td)
        written = 0
        for rel in rels:
            if not should_extract_for_claims(rel):
                continue
            raw = git_show_bytes(repo, commit, rel)
            if raw is None:
                continue
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            written += 1
        if written == 0:
            return {
                "code": 0,
                "summary": "PASS: 0 fichier à scanner (arbre hors exclusions vide)",
                "output": "",
            }
        proc = subprocess.run(
            [sys.executable, str(claim_guard), str(root)],
            capture_output=True,
            text=True,
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        summary = ""
        for line in reversed(output.splitlines()):
            if line.strip():
                summary = line.strip()
                break
        return {
            "code": int(proc.returncode),
            "summary": summary or f"claim_guard exit {proc.returncode}",
            "output": output,
        }


def resolve_claim_guard(explicit: str | None, repo: Path, self_path: Path) -> Path | None:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    # Prefer the copy next to this script (site repo or xsi-hq/scripts).
    candidates.append(self_path.parent / "claim_guard.py")
    candidates.append(repo / "scripts" / "claim_guard.py")
    seen: set[Path] = set()
    for path in candidates:
        try:
            resolved = path.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if resolved.is_file():
            return resolved
    return None


def evaluate(
    repo: Path,
    commit: str = "HEAD",
    *,
    review_dirs: list[Path] | None = None,
    skip_claim_guard: bool = False,
    require_claim_guard: bool = True,
    claim_guard_path: str | None = None,
    self_path: Path | None = None,
) -> GateResult:
    repo = Path(repo)
    if not repo.is_dir():
        return GateResult(2, "ERROR", reasons=[f"dépôt introuvable: {repo}"])
    git_check = _git(repo, "rev-parse", "--is-inside-work-tree", check=False)
    if git_check.returncode != 0:
        return GateResult(2, "ERROR", reasons=[f"pas un dépôt git: {repo}"])

    try:
        full = resolve_commit(repo, commit)
        content_sha = content_tree_sha(repo, full)
    except ValueError as exc:
        return GateResult(2, "ERROR", reasons=[str(exc)])

    result = GateResult(1, "ABSENT", commit=full, content_sha=content_sha)

    rel, body = find_verdict_in_commit(repo, full, content_sha)
    source = "commit"
    if body is None:
        disk_path, disk_body = find_verdict_on_disk(review_dirs or [], content_sha)
        if disk_body is not None:
            # A PASS only on disk (xsi-hq/review) is not enough to open main:
            # CI and Pages never see that directory. Report it, still fail.
            parsed, parse_reasons = parse_verdict(disk_body, content_sha)
            result.verdict_file = disk_path or ""
            result.status = "ABSENT"
            result.reasons = [
                "verdict présent hors du commit "
                f"({disk_path}, statut lu: {parsed}) mais absent de "
                f"{QUALITY_DIR}/{verdict_filename(content_sha)} dans le commit. "
                "Copier le fichier dans .quality/ (même CONTENT_SHA) avant de pousser main."
            ] + parse_reasons
            return result
        result.reasons = [
            f"verdict absent: {QUALITY_DIR}/{verdict_filename(content_sha)} "
            f"introuvable dans le commit {full}"
        ]
        return result

    result.verdict_file = rel or ""
    parsed, parse_reasons = parse_verdict(body, content_sha)
    result.status = parsed
    result.reasons = parse_reasons
    if parsed != "PASS":
        result.code = 1
        if not result.reasons:
            result.reasons = [f"verdict {parsed}"]
        return result

    # Verdict PASS for this CONTENT_SHA. Optionally run claim_guard.
    if skip_claim_guard:
        result.code = 0
        result.status = "PASS"
        return result

    script = resolve_claim_guard(
        claim_guard_path, repo, self_path or Path(__file__).resolve()
    )
    if script is None:
        if require_claim_guard:
            result.code = 1
            result.status = "FAIL"
            result.reasons = [
                "claim_guard.py introuvable (attendu à côté de quality_gate.py "
                "ou dans scripts/). Le gate échoue (fail-closed)."
            ]
            return result
        result.code = 0
        result.status = "PASS"
        result.reasons = ["claim_guard ignoré (script introuvable, require=0)"]
        return result

    cg = run_claim_guard_on_commit(repo, full, script)
    result.claim_guard = {k: cg[k] for k in ("code", "summary")}
    if cg["code"] != 0:
        result.code = 1
        result.status = "FAIL"
        result.reasons = [
            f"claim_guard a échoué (exit {cg['code']}): {cg['summary']}"
        ]
        return result

    result.code = 0
    result.status = "PASS"
    return result


def format_text(result: GateResult) -> str:
    lines = [
        f"COMMIT: {result.commit or '-'}",
        f"CONTENT_SHA: {result.content_sha or '-'}",
        f"VERDICT_FILE: {result.verdict_file or '-'}",
        f"STATUS: {result.status}",
    ]
    for reason in result.reasons:
        lines.append(f"REASON: {reason}")
    if result.claim_guard:
        lines.append(f"CLAIM_GUARD: {result.claim_guard.get('summary', '')}")
    lines.append(f"EXIT: {result.code}")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="quality_gate.py", add_help=True)
    parser.add_argument("--repo", default=".", help="Chemin du dépôt git du site")
    parser.add_argument("--commit", default="HEAD", help="Commit à contrôler (défaut: HEAD)")
    parser.add_argument(
        "--review-dir",
        action="append",
        default=[],
        help="Dossier supplémentaire à sonder (ex. xsi-hq/review). Un PASS "
        "trouvé seulement ici ne suffit pas : le fichier doit être dans "
        ".quality/ du commit. Répétable.",
    )
    parser.add_argument(
        "--skip-claim-guard",
        action="store_true",
        help="Ne pas lancer claim_guard (tests du verdict uniquement)",
    )
    parser.add_argument(
        "--claim-guard",
        default=None,
        help="Chemin vers claim_guard.py (défaut: à côté de ce script)",
    )
    parser.add_argument(
        "--print-content-sha",
        action="store_true",
        help="Afficher uniquement le CONTENT_SHA et quitter 0",
    )
    parser.add_argument("--json", action="store_true", help="Sortie JSON")
    return parser


def run(argv: list[str] | None = None) -> GateResult:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if code in (0, "0"):
            raise
        return GateResult(2, "ERROR", reasons=["entrée invalide: arguments CLI non reconnus"])

    repo = Path(args.repo).expanduser()
    if args.print_content_sha:
        try:
            sha = content_tree_sha(repo, args.commit)
        except (ValueError, subprocess.CalledProcessError, OSError) as exc:
            return GateResult(2, "ERROR", reasons=[str(exc)])
        # Special: caller prints the sha; use status PRINT with sha in content_sha.
        return GateResult(0, "PRINT", content_sha=sha, commit="")

    review_dirs = [Path(p).expanduser() for p in (args.review_dir or [])]
    return evaluate(
        repo,
        args.commit,
        review_dirs=review_dirs,
        skip_claim_guard=args.skip_claim_guard,
        require_claim_guard=not args.skip_claim_guard,
        claim_guard_path=args.claim_guard,
        self_path=Path(__file__).resolve(),
    )


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    # Detect --help before run() swallows SystemExit(0).
    if any(a in ("-h", "--help") for a in argv):
        build_parser().parse_args(argv)
        return 0
    result = run(argv)
    if result.status == "PRINT":
        sys.stdout.write(result.content_sha + "\n")
        return 0
    if "--json" in argv or (argv and argv[-1:] == []):
        # Honor --json wherever it appeared.
        pass
    if any(a == "--json" for a in argv):
        sys.stdout.write(json.dumps(result.as_dict(), ensure_ascii=False, indent=2) + "\n")
    else:
        sys.stdout.write(format_text(result))
    return result.code


if __name__ == "__main__":
    sys.exit(main())
