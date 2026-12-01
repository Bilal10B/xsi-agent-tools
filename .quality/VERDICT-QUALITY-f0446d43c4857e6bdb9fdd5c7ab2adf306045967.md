# VERDICT-QUALITY

- content_sha: f0446d43c4857e6bdb9fdd5c7ab2adf306045967
- verdict: PASS

# FX-37 — PR #15 xsi-agent-tools @ 7fbb7de965f119f40fed334b0329fb6235d6a56a: remove the 6 Actors going private

- Auditor: Head of Quality & Release, 01/12/2026, 09:56–10:05 (Europe/Brussels).
- Method: read-only, disposable worktree `/tmp/wt37`. No merge, no push, no Apify run, no Actor change. Only public reads of the Apify API. No token printed.
- Scope of PASS: the PR content (CONTENT_SHA above). It does **not** cover the xsi surfaces outside this repo (§6). One inbound link set there must be removed **before** the 6 Actors go private.
- Evidence: `xsi-hq/review/FX-37/`.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | CONTENT_SHA | PASS | `quality_gate.py --print-content-sha` at 7fbb7de gives f0446d43c4857e6bdb9fdd5c7ab2adf306045967. PR head is 7fbb7de; base is main d6d53a9 (merge-base), with 1 commit. |
| 2 | Diff limited to the removal | PASS | `diff-stat.txt`, `diff-name-status.txt`, `diff-full.patch`, `modified-files-token-diff.txt`. 25 files, +30/−2255. The 14 deleted files are the 6 tool pages, 6 SKILL.md and 2 guides (sitemap, PDF). Edits to the other 11 files are token-level removals only, plus: counts 7→4 tools and 10→4 skills; MCP bundle URL without the 3 slugs; "Updated" dates; the CHANGELOG entry; and the README curl example switched from tech-stack-detector to ad-signals-clay. That example is related: it replaces a removed Actor, and its input `domains` (array) + `region` (string, default "anywhere") matches `ad-signals-clay/.actor/input_schema.json`. No unrelated change. |
| 3 | 0 live link to the 6 in the repo | PASS | `rg-slugs.txt`: whole repo, hidden files included, slugs and titles searched. 3 hits, none linked. `CHANGELOG.md:7` is plain text (allowed). `.quality/VERDICT-QUALITY-9bfc0578….md:55,135` is an old verdict; `.quality/` is excluded from the Pages build. 0 `apify.com/xsi/<slug>`. |
| 4 | No broken internal link; sitemap / llms / counts | PASS | `links-internal.txt`: built site (deploy-pages rsync) has 874 internal links, 0 broken (2 hits are a regex artefact on backticks in CHANGELOG.md). `sitemap.xml` is well-formed XML; all 24 URLs resolve to files. `links-external.txt`: 62 external links, all HTTP 200. `llms.txt` structure is intact (H1, summary, sections, 4 tools). `llms-full.txt` has 4 H2 sections, one per tool. `skills/index.json` is valid with 4 entries. Stated counts are consistent: README "4 tools", skills/README "4 skills", llms.txt "4" (`counts.txt`). index, pricing, skills and guides list exactly the 4 tools; no orphan rows. |
| 5 | 4 showcase Actors still linked and unchanged | PASS | `tools/{google-ads-transparency,ad-signals-clay,ai-visibility-tracker,agent-readiness-audit}.html` and their SKILL.md are not in the diff. They are linked from index, pricing, skills, guides and llms.txt, plus `apify.com/xsi/<slug>` ×2 each on index. |
| 6 | Other xsi surfaces | See below | `org-repos.txt`, `live-crawl.txt`, `apify-readmes.txt`, `mcp-facade-tools-list.txt`. |
| 7 | Tests / build | PASS | `tests-build.txt`: `unittest discover scripts/tests` ran 5 tests, OK. The build (rsync as in deploy-pages.yml) succeeds. claim_guard on the deployable tree: 0 violations in 39 files. Gate simulation in a throwaway clone (never pushed) with this verdict: STATUS PASS. |

## 6. Remaining inbound links outside this PR (would 404 once the 6 are private)
- **Must be fixed before privatisation**: `xsi-hq/.github` (PUBLIC; GitHub org profile) at `profile/README.md:21-26`. It links all 6 (`https://apify.com/xsi/sitemap-url-extractor`, `tech-stack-detector`, `website-brand-kit`, `domain-rdap-checker`, `rss-feed-reader`, `pdf-to-markdown`).
- **Live tools.xsi-ai.com, xsi-ai.com and www.xsi-ai.com** serve the current main d6d53a9. That is expected before the merge: /, pricing, sitemap, llms(.txt, -full), skills, guides index and the 6 tool, guide and skill pages still list the 6. All of these are removed once PR #15 is deployed. Re-crawl after the deploy.
- **Apify READMEs** of the 4 showcase Actors and of the 6 themselves contain 0 cross-links to the 6. The Store still lists 10 xsi Actors, all public (read 10:00).
- **MCP façade** `xsi-mcp.xsi-ai.workers.dev`: `agent-tools/mcp` tools/list exposes only ad-signals-clay, agent-readiness-audit and ai-visibility-tracker; `gatc/mcp` exposes only the GATC tools. 0 of the 6.
- `xsi-hq/google-ads-transparency-mcp` (public) and `xsi-hq/xsi-api` (private): 0 hits.
- `gh search code` returned 0 for all 6 slugs, including the known `.github` hits, so the GitHub code index is incomplete. The rg over the cloned repos is the evidence used here.

## Non-blocking notes
- Pre-existing and outside PR scope: `tools/website-screenshot-api.html`, `guides/website-screenshot-api-cheap.html`, `compare/website-screenshot-api-vs-screenshotone.html` and `skills/website-screenshot-api/` are still in the repo and live (HTTP 200). They are not in the sitemap or the nav, and `website-screenshot-api` is not in the xsi Store list. They contain no `apify.com/xsi/…` link, but they are orphan pages for a non-listed Actor; consider removing them in a follow-up.
- `llms.txt` has a double blank line before "## Optional". This is cosmetic.

## Self-critique
- The live checks reflect the pre-merge state. The post-deploy state is inferred from the PR tree, not observed.
- The search of external surfaces covers the org repos, the 3 xsi hostnames, the Apify READMEs and the MCP façade. Third-party sites, the Apify publisher page (auto-generated) and search-engine indexes are not covered.
