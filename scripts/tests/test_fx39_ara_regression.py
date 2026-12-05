#!/usr/bin/env python3
"""Regression tests for FX-39: ARA 100/100 on xsi surfaces (no network).

Locks the site-side fixes that the local agent-readiness-audit run required:
canonical + visible FAQ on the home page, Organization/WebSite on /api/,
origin-level API/MCP discovery, /api/ in llms.txt, and the public build 1.0.7
citation. Does not touch or assert a new XSI logo or favicon.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

FAQ_QUESTIONS = [
    "How do I see all the Google ads a competitor is running?",
    "How do I check if a company is running Google Ads?",
    "How do I know if AI answers recommend my brand?",
    "How do I check if GPTBot and other AI crawlers can crawl my site?",
]

# Same strip as ARA visibleText, minus entity decoding we do not need for these strings.
TAG_RE = re.compile(r"<(script|style|noscript|svg|template|iframe|head)\b[\s\S]*?</\1>", re.I)
TAGS_RE = re.compile(r"<[^>]+>")
COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")


def visible_text(html: str) -> str:
    text = COMMENT_RE.sub(" ", html)
    text = TAG_RE.sub(" ", text)
    text = TAGS_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def json_ld_blocks(html: str) -> list[object]:
    blocks = []
    for raw in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        flags=re.I | re.S,
    ):
        blocks.append(json.loads(raw))
    return blocks


def types_of(obj: object) -> list[str]:
    if not isinstance(obj, dict):
        return []
    t = obj.get("@type")
    if t is None:
        return []
    return [str(x) for x in (t if isinstance(t, list) else [t])]


class Fx39AraRegression(unittest.TestCase):
    def test_home_has_canonical(self) -> None:
        html = (REPO / "index.html").read_text(encoding="utf-8")
        self.assertIn(
            '<link rel="canonical" href="https://tools.xsi-ai.com/">',
            html,
        )

    def test_home_faq_questions_are_visible_and_match_schema(self) -> None:
        html = (REPO / "index.html").read_text(encoding="utf-8")
        text = visible_text(html).lower()
        for question in FAQ_QUESTIONS:
            needle = re.sub(r"\s+", " ", question.lower()).strip()[:60]
            self.assertIn(needle, text, f"FAQ question missing from visible text: {question}")

        faq_pages = [b for b in json_ld_blocks(html) if "FAQPage" in types_of(b)]
        self.assertTrue(faq_pages, "FAQPage JSON-LD missing on the home page")
        names = []
        for block in faq_pages:
            for entity in block.get("mainEntity") or []:
                if isinstance(entity, dict) and isinstance(entity.get("name"), str):
                    names.append(entity["name"])
        self.assertEqual(names, FAQ_QUESTIONS)

        # AIVT answer must not claim engines the Actor does not cover.
        blob = json.dumps(faq_pages)
        self.assertIn("ChatGPT", blob)
        self.assertNotIn("each engine", blob)

    def test_api_page_has_organization_or_website_schema(self) -> None:
        html = (REPO / "api" / "index.html").read_text(encoding="utf-8")
        types = [t for b in json_ld_blocks(html) for t in types_of(b)]
        self.assertTrue(
            "Organization" in types or "WebSite" in types,
            f"/api/ JSON-LD types: {types}",
        )
        self.assertIn("Organization", types)
        self.assertIn("WebSite", types)
        self.assertIn("TechArticle", types)

    def test_api_page_cites_public_build_1_0_7(self) -> None:
        html = (REPO / "api" / "index.html").read_text(encoding="utf-8")
        self.assertIn("public build 1.0.7", html)
        self.assertIn(
            "https://api.apify.com/v2/actor-builds/PdbbPKUSKWvmhDfnq",
            html,
        )
        # The verifiable source is the public build, not a private generator path as the only proof.
        self.assertIn("it is not required to verify the page", html)

    def test_well_known_api_catalog_and_mcp(self) -> None:
        catalog_path = REPO / ".well-known" / "api-catalog"
        mcp_path = REPO / ".well-known" / "mcp.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        mcp = json.loads(mcp_path.read_text(encoding="utf-8"))
        hrefs = []
        for item in catalog["linkset"]:
            for desc in item.get("service-desc") or []:
                hrefs.append(desc["href"])
        self.assertIn("https://tools.xsi-ai.com/api/openapi.json", hrefs)
        server = json.loads((REPO / "server.json").read_text(encoding="utf-8"))
        # QX-42 r2 / décision Opérations : server.json est le manifeste MCP versionné (1.2.0)
        # et n'est pas modifié dans ce cycle. .well-known/mcp.json est généré depuis
        # catalog.yaml (marque.nom_site). Les deux fichiers restent identiques sauf title,
        # jusqu'à la prochaine version MCP publiée.
        mcp_rest, server_rest = dict(mcp), dict(server)
        mcp_title, server_title = mcp_rest.pop("title", None), server_rest.pop("title", None)
        self.assertEqual(mcp_rest, server_rest)
        self.assertTrue(str(mcp_title).startswith("XSI-Ai Agent Tools"), mcp_title)
        self.assertEqual(
            server_title,
            "xsi Agent Tools: Clay ad signals, ChatGPT visibility, AI readiness",
        )

    def test_llms_txt_lists_api_page(self) -> None:
        text = (REPO / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("https://tools.xsi-ai.com/api/", text)
        self.assertRegex(text, r"(?m)^\s*#\s")
        full = (REPO / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("https://tools.xsi-ai.com/api/", full)

    def test_favicon_and_logo_files_unchanged_vs_main(self) -> None:
        """FX-38 decision: keep the current logo and favicon. These paths must not change in this branch."""
        import subprocess

        paths = [
            "favicon.ico",
            "favicon-48x48.png",
            "favicon-96x96.png",
            "favicon-192x192.png",
            "favicon-512x512.png",
            "assets/brand/icon.svg",
            "assets/brand/apple-touch-icon.png",
            "assets/og/xsi-agent-tools-1200x630.png",
        ]
        proc = subprocess.run(
            ["git", "diff", "--name-only", "origin/main", "--", *paths],
            cwd=REPO,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.stdout.strip(), "", proc.stdout)


if __name__ == "__main__":
    unittest.main()
