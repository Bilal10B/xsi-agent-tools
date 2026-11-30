#!/usr/bin/env python3
"""Guard against unproven claims in README, site HTML and llms.txt files.

Fails if:
  1. the phrase « no subscription » (case-insensitive, optional word in
     between, e.g. « no xsi subscription ») appears outside the exact
     approved formula;
  2. an unproven AI engine is named (default: Perplexity, Gemini, Claude).
     ChatGPT is treated as proven for AIVT and is not flagged by default.

The approved formula, matched exactly, is:
  Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

Whitelist (engines only):
  (i)   an MCP client name (Claude Desktop, Claude Code, Cursor, …) in MCP
        installation or configuration instructions;
  (ii)  a User-agent line in a robots.txt file;
  (iii) an explicit statement that the engine is not covered (not tracked,
        not supported, not covered, and close variants).

Data allowlist (never removes real data from a file; only affects the verdict):
  (1) HTML/Markdown markers around a block or table:
        <!-- claim_guard:data -->
        … table or dataset values such as perplexity.ai …
        <!-- /claim_guard:data -->
  (2) /workspace/xsi-hq/scripts/claim_guard_allowlist.json entries
        { "file": "…", "line": N or "pattern": "…", "reason": "…" }
        with a mandatory non-empty reason.

A coverage sentence (« tracks Perplexity », « measures visibility on Gemini »)
is always a violation, even inside a data marker or an allowlist match.
An unclosed marker, or an allowlist entry without a reason, is an error
(fail-closed). Applied exemptions are listed in the report.

Output: one « file:line: reason » line per finding, plus a one-line summary.
Exit codes:
  0 = no violation
  1 = at least one violation
  2 = invalid input (no readable file)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ALLOWED_CLAIM = (
    "Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan."
)

# « no subscription » or « no xsi subscription » (and similar), case-insensitive.
NO_SUB_RE = re.compile(r"\bno\s+(?:[^\s\n]{1,20}\s+)?subscription\b", re.I)

DEFAULT_UNPROVEN = ("Perplexity", "Gemini", "Claude")

SCAN_SUFFIXES = {".md", ".html", ".htm", ".txt"}
SCAN_NAMES = {
    "readme",
    "readme.md",
    "llms.txt",
    "llms-full.txt",
    "index.html",
    "about.html",
}
SKIP_DIR_NAMES = {".git", ".hg", "node_modules", "__pycache__", ".venv", "venv"}

DEFAULT_ALLOWLIST = Path(__file__).resolve().with_name("claim_guard_allowlist.json")

# Data-zone markers (HTML / Markdown comments). Whitespace inside the comment
# is tolerated; the tag name itself is exact and case-sensitive.
DATA_OPEN_RE = re.compile(r"<!--\s*claim_guard:data\s*-->")
DATA_CLOSE_RE = re.compile(r"<!--\s*/claim_guard:data\s*-->")
DATA_TAG_RE = re.compile(r"<!--\s*(/?)claim_guard:data\s*-->")

# (i) MCP install / config context.
MCP_MARKER_RE = re.compile(
    r"\b(?:MCP|mcpServers|mcp\.apify\.com|MCP\s+client|MCP\s+server|MCP\s+endpoint|"
    r"remote\s+MCP)\b",
    re.I,
)
MCP_SETUP_RE = re.compile(
    r"\b(?:mcpServers|MCP\s+client|MCP\s+server|MCP\s+endpoint|remote\s+MCP|"
    r"add(?:\s+the)?\s+Apify\s+MCP|mcp\.apify\.com|"
    r"config(?:ure|uration|uring)?|install(?:ing)?|"
    r"Authorization:\s*Bearer|connectors?)\b",
    re.I,
)

# (ii) robots.txt User-agent lines.
USER_AGENT_LINE_RE = re.compile(r"^\s*User-agent\s*:", re.I)

# (iii) explicit "not covered / not tracked / not supported".
# Applied to a window around the engine mention; the negation must be
# about coverage of that engine, not a mere "not only".
NOT_COVERED_RE = re.compile(
    r"""
    (?:
        \b(?:is|are|isn'?t|aren'?t)\s+not\s+(?:yet\s+)?
            (?:tracked|supported|covered|available|included|tested|proven)\b
      | \b(?:does|do|did)\s+not\s+(?:yet\s+)?
            (?:track|support|cover|include|query|measure)\b
      | \bnot\s+(?:yet\s+)?
            (?:tracked|supported|covered|available|included|tested|proven)\b
      | \bnot\s+supported\b
      | \bnot\s+covered\b
      | \bnot\s+tracked(?:\s+yet)?\b
      | \bno(?:t)?\s+support(?:ed)?\s+for\b
      | \b(?:unsupported|uncovered)\b
    )
    """,
    re.I | re.X,
)
# "not only … but also track Claude" must not pass as (iii).
NOT_ONLY_RE = re.compile(r"\bnot\s+only\b", re.I)

# Tracking / measurement claim: always a violation (unless (iii) applies).
TRACK_CLAIM_RE = re.compile(
    r"""
    (?:
        \b(?:track(?:s|ed|ing)?|measure[sd]?|measuring|
            quer(?:y|ies|ied|ying)|ask(?:s|ed|ing)?|
            scrape[sd]?|crawls?|crawled|crawling|
            follow(?:s|ed|ing)?)\b
        .{0,80}?
        \b(?:Perplexity|Gemini|Claude)\b
      |
        \b(?:Perplexity|Gemini|Claude)\b
        .{0,80}?
        \b(?:track(?:s|ed|ing)?|measure[sd]?|measuring|
            visibility|quer(?:y|ies|ied|ying)|asks?|
            scrape[sd]?)\b
      |
        \bvisibility\s+(?:on|in|across|for|of|tracker)\b
        .{0,80}?
        \b(?:Perplexity|Gemini|Claude)\b
      |
        \b(?:AI\s+)?Visibility\s+Tracker\b
        .{0,80}?
        \b(?:Perplexity|Gemini|Claude)\b
      |
        \b(?:Perplexity|Gemini|Claude)\b
        .{0,40}?
        \bvision\b
    )
    """,
    re.I | re.S | re.X,
)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    kind: str
    excerpt: str

    def format(self) -> str:
        return f"{self.path}:{self.line}: {self.kind}: {self.excerpt}"


@dataclass(frozen=True)
class Exemption:
    path: str
    line: int
    kind: str
    source: str
    excerpt: str

    def format(self) -> str:
        return (
            f"EXEMPT: {self.path}:{self.line}: {self.kind} "
            f"({self.source}): {self.excerpt}"
        )


@dataclass
class AllowlistEntry:
    index: int
    file: str
    reason: str
    line: int | None = None
    pattern: re.Pattern[str] | None = None


def engine_pattern(names: Iterable[str]) -> re.Pattern[str]:
    parts = [re.escape(str(n).strip()) for n in names if n and str(n).strip()]
    if not parts:
        return re.compile(r"(?!)")
    return re.compile(r"\b(?:%s)\b" % "|".join(parts), re.I)


def canonical_engine(matched: str, names: Iterable[str] | None = None) -> str:
    names = list(names) if names is not None else list(DEFAULT_UNPROVEN)
    for name in names:
        if name.lower() == matched.lower():
            return name
    return matched


def mask_allowed_claims(text: str) -> str:
    """Replace each exact allowed formula with same-length spaces (newlines kept)."""
    if ALLOWED_CLAIM not in text:
        return text
    return text.replace(ALLOWED_CLAIM, " " * len(ALLOWED_CLAIM))


def line_number_at(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def line_at(text: str, index: int) -> str:
    line_start = text.rfind("\n", 0, index) + 1
    line_end = text.find("\n", index)
    if line_end < 0:
        line_end = len(text)
    return text[line_start:line_end]


def excerpt_at(text: str, start: int, end: int, width: int = 120) -> str:
    line_start = text.rfind("\n", 0, start) + 1
    line_end = text.find("\n", end)
    if line_end < 0:
        line_end = len(text)
    snippet = text[line_start:line_end].strip()
    if len(snippet) > width:
        snippet = snippet[: width - 1] + "…"
    return snippet


def surrounding_window(text: str, start: int, end: int, radius: int = 280) -> str:
    """Plain-text window around a match (HTML tags collapsed to spaces)."""
    chunk = text[max(0, start - radius) : min(len(text), end + radius)]
    return re.sub(r"<[^>]+>", " ", chunk)


def paragraph_window(text: str, start: int, end: int) -> str:
    """Blank-line-delimited paragraph, plus a fallback character window."""
    para_start = text.rfind("\n\n", 0, start)
    para_start = 0 if para_start < 0 else para_start + 2
    para_end = text.find("\n\n", end)
    if para_end < 0:
        para_end = len(text)
    para = text[para_start:para_end]
    if len(para) > 2000:
        return surrounding_window(text, start, end, radius=400)
    return re.sub(r"<[^>]+>", " ", para)


def is_not_covered(window: str, engine: str) -> bool:
    """True when the window explicitly says this engine is not covered."""
    if NOT_ONLY_RE.search(window):
        return False
    if not NOT_COVERED_RE.search(window):
        return False
    # The engine and the negation must sit in the same short span so that
    # "ChatGPT is tracked; Claude is not" still allows Claude, while
    # "Claude is tracked; ChatGPT is not" does not allow Claude.
    engine_re = re.compile(r"\b" + re.escape(engine) + r"\b", re.I)
    for m in engine_re.finditer(window):
        span = window[max(0, m.start() - 120) : m.end() + 120]
        if NOT_ONLY_RE.search(span):
            continue
        if NOT_COVERED_RE.search(span):
            return True
    return False


def is_tracking_claim(window: str) -> bool:
    return bool(TRACK_CLAIM_RE.search(window))


def is_robots_user_agent_line(path: str, line: str) -> bool:
    if Path(path).name.lower() != "robots.txt":
        return False
    return bool(USER_AGENT_LINE_RE.search(line))


def is_mcp_client_instruction(window: str) -> bool:
    """MCP install/config instructions that name a client, not a tracked engine."""
    if not MCP_MARKER_RE.search(window):
        return False
    if not MCP_SETUP_RE.search(window):
        # FAQ heading "Can … Claude … use this tool?" with MCP in the answer
        # is accepted when the paragraph already has an MCP marker and is
        # about using the tool as a client.
        if not re.search(
            r"\b(?:use this tool|use it from|MCP client|any MCP)\b", window, re.I
        ):
            return False
    return True



def data_zones(text: str, path: str) -> tuple[list[tuple[int, int]], list[str]]:
    """Return (ranges of data-zone interiors, fail-closed errors).

    An unclosed open tag, a close without an open, or nesting, is an error.
    A broken zone is never treated as a data zone.
    """
    ranges: list[tuple[int, int]] = []
    errors: list[str] = []
    open_at: int | None = None
    for m in DATA_TAG_RE.finditer(text):
        lineno = line_number_at(text, m.start())
        closing = bool(m.group(1))
        if not closing:
            if open_at is not None:
                errors.append(
                    f"{path}:{lineno}: marqueur claim_guard:data non fermé "
                    f"(ouverture précédente encore ouverte, fail-closed)"
                )
                open_at = None
            open_at = m.end()
            continue
        if open_at is None:
            errors.append(
                f"{path}:{lineno}: marqueur de fermeture claim_guard:data "
                f"sans ouverture (fail-closed)"
            )
            continue
        ranges.append((open_at, m.start()))
        open_at = None
    if open_at is not None:
        errors.append(
            f"{path}:{line_number_at(text, open_at)}: marqueur claim_guard:data "
            f"non fermé (fail-closed)"
        )
    return ranges, errors


def in_data_zone(start: int, ranges: list[tuple[int, int]]) -> bool:
    return any(a <= start < b for a, b in ranges)


def load_allowlist(path: Path | None) -> tuple[list[AllowlistEntry], list[str]]:
    """Load allowlist JSON. Missing file → empty list, no error.

    Accepts a bare list of entries or an object with an "entries" array.
    An entry without a non-empty reason, without file, without line or
    pattern, or with an invalid regex, is a fail-closed error and is
    not applied.
    """
    if path is None or not path.is_file():
        return [], []
    errors: list[str] = []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [], [f"{path}: JSON illisible ({type(exc).__name__}, fail-closed)"]
    if isinstance(raw, dict):
        items = raw.get("entries")
        if items is None:
            return [], [f"{path}: objet JSON sans tableau 'entries' (fail-closed)"]
    elif isinstance(raw, list):
        items = raw
    else:
        return [], [f"{path}: JSON ni liste ni objet (fail-closed)"]
    if not isinstance(items, list):
        return [], [f"{path}: 'entries' n'est pas une liste (fail-closed)"]

    entries: list[AllowlistEntry] = []
    for i, item in enumerate(items, start=1):
        loc = f"{path}: entrée #{i}"
        if not isinstance(item, dict):
            errors.append(f"{loc}: n'est pas un objet (fail-closed)")
            continue
        file_name = item.get("file")
        reason = item.get("reason")
        line_val = item.get("line")
        pattern_val = item.get("pattern")
        if reason is None or not str(reason).strip():
            errors.append(f"{loc}: reason obligatoire manquante (fail-closed)")
            continue
        if not file_name or not str(file_name).strip():
            errors.append(f"{loc}: file obligatoire manquant (fail-closed)")
            continue
        if line_val is None and (pattern_val is None or str(pattern_val) == ""):
            errors.append(f"{loc}: line ou pattern obligatoire (fail-closed)")
            continue
        line_n: int | None = None
        if line_val is not None:
            try:
                line_n = int(line_val)
            except (TypeError, ValueError):
                errors.append(f"{loc}: line non entière (fail-closed)")
                continue
        compiled: re.Pattern[str] | None = None
        if pattern_val is not None and str(pattern_val) != "":
            try:
                compiled = re.compile(str(pattern_val))
            except re.error as exc:
                errors.append(f"{loc}: pattern regex invalide ({exc}, fail-closed)")
                continue
        entries.append(
            AllowlistEntry(
                index=i,
                file=str(file_name).strip(),
                reason=str(reason).strip(),
                line=line_n,
                pattern=compiled,
            )
        )
    return entries, errors


def file_matches_allowlist(entry_file: str, path: str) -> bool:
    p = Path(path).as_posix()
    f = entry_file.replace("\\", "/").strip()
    return p == f or p.endswith("/" + f)


def allowlist_hit(
    entries: list[AllowlistEntry],
    path: str,
    line: int,
    line_text: str,
) -> AllowlistEntry | None:
    for entry in entries:
        if not file_matches_allowlist(entry.file, path):
            continue
        if entry.line is not None and entry.line != line:
            continue
        if entry.pattern is not None and not entry.pattern.search(line_text):
            continue
        return entry
    return None


def is_whitelisted(path: str, text: str, start: int, end: int, engine: str) -> bool:
    """Return True when an unproven-engine mention is in the limited whitelist."""
    line = line_at(text, start)
    window = paragraph_window(text, start, end)
    local = surrounding_window(text, start, end, radius=200)

    # (iii) first: an explicit "not covered" beats a tracking verb in the
    # same sentence ("Perplexity, Gemini and Claude are not tracked yet").
    if is_not_covered(local, engine) or is_not_covered(window, engine):
        return True

    # Tracking / measurement claims are never whitelisted.
    if is_tracking_claim(local) or is_tracking_claim(window):
        return False

    # (ii) robots.txt User-agent lines.
    if is_robots_user_agent_line(path, line):
        return True

    # (i) MCP client names in installation / configuration instructions.
    if is_mcp_client_instruction(window) or is_mcp_client_instruction(local):
        return True

    return False


def scan_text(
    text: str,
    path: str,
    unproven: re.Pattern[str],
    allowlist: list[AllowlistEntry] | None = None,
    unproven_names: Iterable[str] = DEFAULT_UNPROVEN,
) -> tuple[list[Finding], list[Exemption], list[str]]:
    masked = mask_allowed_claims(text)
    findings: list[Finding] = []
    exemptions: list[Exemption] = []
    zones, errors = data_zones(text, path)
    allowlist = allowlist or []
    for m in NO_SUB_RE.finditer(masked):
        findings.append(
            Finding(
                path=path,
                line=line_number_at(text, m.start()),
                kind="no subscription hors formule exacte",
                excerpt=excerpt_at(text, m.start(), m.end()),
            )
        )
    for m in unproven.finditer(masked):
        if is_whitelisted(path, text, m.start(), m.end(), m.group(0)):
            continue
        line_no = line_number_at(text, m.start())
        line_text = line_at(text, m.start())
        excerpt = excerpt_at(text, m.start(), m.end())
        kind = f"moteur non prouvé « {canonical_engine(m.group(0), unproven_names)} »"
        window = paragraph_window(text, m.start(), m.end())
        local = surrounding_window(text, m.start(), m.end(), radius=200)
        tracking = is_tracking_claim(local) or is_tracking_claim(window)

        # Data-zone or allowlist can exempt a domain / dataset value only.
        # Coverage sentences stay violations even inside a marker.
        if not tracking and in_data_zone(m.start(), zones):
            exemptions.append(
                Exemption(
                    path=path,
                    line=line_no,
                    kind=kind,
                    source="marqueur claim_guard:data",
                    excerpt=excerpt,
                )
            )
            continue
        hit = allowlist_hit(allowlist, path, line_no, line_text)
        if hit is not None and not tracking:
            exemptions.append(
                Exemption(
                    path=path,
                    line=line_no,
                    kind=kind,
                    source=f"allowlist: {hit.reason}",
                    excerpt=excerpt,
                )
            )
            continue
        findings.append(
            Finding(
                path=path,
                line=line_no,
                kind=kind,
                excerpt=excerpt,
            )
        )
    return findings, exemptions, errors


def should_scan(path: Path) -> bool:
    name = path.name.lower()
    if name in SCAN_NAMES:
        return True
    if path.suffix.lower() in SCAN_SUFFIXES:
        return True
    return False


def iter_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        path = raw.expanduser()
        if not path.exists():
            continue
        if path.is_file():
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(path)
            continue
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if any(part in child.parts for part in SKIP_DIR_NAMES):
                    continue
                if child.is_file() and should_scan(child):
                    resolved = child.resolve()
                    if resolved not in seen:
                        seen.add(resolved)
                        files.append(child)
    return files


def parse_unproven(value: str | None) -> tuple[str, ...]:
    if value is None:
        return DEFAULT_UNPROVEN
    parts = [p.strip() for p in value.split(",") if p.strip()]
    return tuple(parts)


def scan_files(
    paths: list[Path],
    unproven_names: Iterable[str] = DEFAULT_UNPROVEN,
    allowlist: list[AllowlistEntry] | None = None,
) -> tuple[list[Finding], list[Exemption], list[str]]:
    pattern = engine_pattern(unproven_names)
    findings: list[Finding] = []
    exemptions: list[Exemption] = []
    errors: list[str] = []
    for path in paths:
        try:
            body = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        f, e, err = scan_text(body, str(path), pattern, allowlist, unproven_names)
        findings.extend(f)
        exemptions.extend(e)
        errors.extend(err)
    return findings, exemptions, errors


def run(argv: list[str] | None = None) -> "RunResult":
    parser = argparse.ArgumentParser(prog="claim_guard.py", add_help=True)
    parser.add_argument("paths", nargs="*", help="Files or directories to scan")
    parser.add_argument(
        "--unproven",
        default=None,
        help="Comma-separated unproven engine names (default: Perplexity,Gemini,Claude)",
    )
    parser.add_argument(
        "--allowlist",
        default=None,
        help="Path to claim_guard_allowlist.json (default: sidecar file next to this script)",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if code in (0, "0"):
            raise
        return RunResult(2, [], "entrée invalide: arguments CLI non reconnus", [], [])

    if not args.paths:
        return RunResult(2, [], "entrée invalide: aucun fichier à scanner", [], [])

    given = [Path(p) for p in args.paths]
    missing = [str(p) for p in given if not p.exists()]
    files = iter_files(given)
    if not files:
        detail = "aucun fichier lisible"
        if missing:
            detail += " (introuvable: %s)" % ", ".join(missing)
        return RunResult(2, [], f"entrée invalide: {detail}", [], [])

    allowlist_path = Path(args.allowlist) if args.allowlist else DEFAULT_ALLOWLIST
    entries, al_errors = load_allowlist(allowlist_path)
    findings, exemptions, scan_errors = scan_files(
        files, parse_unproven(args.unproven), entries
    )
    errors = al_errors + scan_errors

    extra = []
    if exemptions:
        extra.append(f"{len(exemptions)} exemption(s)")
    if errors:
        extra.append(f"{len(errors)} erreur(s)")
    extra_s = f" ({', '.join(extra)})" if extra else ""

    if findings or errors:
        if findings:
            summary = (
                f"FAIL: {len(findings)} violation(s) dans "
                f"{len({f.path for f in findings})} fichier(s){extra_s}"
            )
        else:
            summary = f"FAIL: 0 violation dans {len(files)} fichier(s){extra_s}"
        return RunResult(1, findings, summary, exemptions, errors)
    summary = f"PASS: 0 violation dans {len(files)} fichier(s){extra_s}"
    return RunResult(0, findings, summary, exemptions, errors)


@dataclass
class RunResult:
    code: int
    findings: list[Finding]
    summary: str
    exemptions: list[Exemption]
    errors: list[str]

    def __iter__(self):
        yield self.code
        yield self.findings
        yield self.summary


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    try:
        result = run(argv)
    except SystemExit as exc:
        return int(exc.code) if exc.code not in (None,) else 0
    for err in result.errors:
        sys.stdout.write(f"ERROR: {err}\n")
    for exemption in result.exemptions:
        sys.stdout.write(exemption.format() + "\n")
    for finding in result.findings:
        sys.stdout.write(finding.format() + "\n")
    sys.stdout.write(result.summary + "\n")
    return result.code



if __name__ == "__main__":
    sys.exit(main())
