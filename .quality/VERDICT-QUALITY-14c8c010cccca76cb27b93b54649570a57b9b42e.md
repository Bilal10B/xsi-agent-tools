# VERDICT-QUALITY — R-1 /api/ mobile menu (PRE-DEPLOY)

content_sha: 14c8c010cccca76cb27b93b54649570a57b9b42e
base_commit: 704afbeb045c994d5ffd6cb5443fad5d13936c50 (base content_sha d65946fb6d8ecf28be5b76a72540823263f3f299)
verdict: PASS (pre-deploy). The final verdict will be given at the PR SHA after the GitHub thaw.
date: 2026-12-01, 11:15–11:25 CET (Europe/Brussels)
scope: read-only. No GitHub calls at all (no gh, no fetch, no push). Local git only. No commit or ref change in wt-r1.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Worktree diff vs 704afbe touches only `api/index.html`: 1 line changed, identical to `fix.patch` apart from the index line. Blob is dcc2eee. Content SHA was recomputed with `scripts/quality_gate.py --print-content-sha` on a throwaway local clone in /tmp (704afbe + patch + local commit; clone since deleted): **14c8c010…** (base gives d65946fb). Both match. | PASS | worktree-diff-vs-704afbe.patch |
| 2 | Root cause: `api/index.html` L239 IIFE ends `…b.focus()}})()` and is missing `})`; the fix gives `…b.focus()}})})()`. On the extracted snippets, `node --check` reports "SyntaxError: Unexpected end of input" for the broken one and OK for the fixed one. The typo has been present since 9005010 (2026-12-01 08:33:15 +0100), which created the file. The live page https://tools.xsi-ai.com/api/ returns 200, 35078 B, byte-identical to 704afbe. In Playwright, the live page throws `SyntaxError: Unexpected end of input` at **L239 C405** on iPhone 13, Pixel 7 and desktop, and the mobile menu never opens. | PASS (bug reproduced) | snippet-*.js, snippet-node-check.txt, live-api.*, live-before/ |
| 3 | Worktree served locally over HTTPS (self-signed cert, 127.0.0.1, random port; server stopped afterwards). iPhone 13 (390×664, DPR 3, iOS UA, touch) and Pixel 7 (412×839, DPR 2.625, Android UA, touch): tapping opens the menu (`open`, aria-expanded=true, panel block) and tapping again closes it. With focus on a panel link, Esc closes the menu and focus returns to `.menu`. Enter on the focused button opens it, Esc closes it. 0 console errors and 0 pageerror. No horizontal scroll, with the menu closed or open. Desktop 1440×900: menu button hidden by design, inline nav, 0 errors, no horizontal scroll. | PASS | local-after/ (menu-test.json, screenshots), local-after-summary.txt |
| 4a | Every inline script on every page (25 pages, 103 scripts; JS via vm.Script, JSON-LD via JSON.parse): 0 errors in the worktree. Control run on 704afbe: exactly 1 error, api/index.html L239. | PASS | inline-scripts-*.txt, parse-inline-scripts.cjs |
| 4b | scripts/tests: 12/12 OK (unittest). | PASS | tests.txt |
| 4c | ARA local over HTTPS (FX-39 harness, 0 Apify runs): /api/ **100** (18/18, 2 n/a); home page 100. | PASS | ara/r1-local.json, run-ara-local-https.mjs |
| 4d | claim_guard: 0 violations in 25 files (4 existing exemptions). | PASS | claim_guard.txt |
| 4e | Logo, favicons and brand icons: all identical to 704afbe (git blob compare). The diff contains no assets. | PASS | assets-diff.txt |
| 5 | `fix.patch` has no author metadata (plain git diff, no From/Author/Signed-off). No "compte personnel (retiré)" in review/R-1-API-MENU/ or in the patch. The only "compte personnel (retiré)" in wt-r1 is in `glama.json` and the old `.quality/VERDICT-QUALITY-c65b32b0….md`. Both are unchanged versus 704afbe, so they predate 11:04 and are out of scope for R-1. Worktree git identity is `xsi bot`; HEAD is 704afbe with no new commit. | PASS | this file |

## Notes
- Pre-deploy only. Re-check at the PR SHA: the content_sha must stay 14c8c010…. After deploy, re-check live /api/ for 0 console errors.
- Pre-existing, non-blocking, out of R-1 scope: `glama.json` still lists maintainer "compte personnel (retiré)".


Annotation Quality, 05/12/2026 (Europe/Brussels). Empreinte d'origine du fichier (sha256) : `f3ac8742bfd3fbdff48aa27043fe02a53e2f0d50ff11ece6e719eb58e9ca9f3e`. Motif : décision Opérations 05/12, compte personnel retiré. Jugement inchangé.
