# VERDICT-QUALITY

- content_sha: 11bfbe22fc3835b7081c52f8d4b006bdd4964ebf
- ticket: VGX-15b-FINAL3
- commit: 54107bf8a9d3985ee194e4e827bedec8907124df
- verdict: PASS

Quality gate de VGX-15b FINAL3 (UX iter3 rejouée sur origin/main 97e233d) — verdict Quality, 30/11/2026 13:54–14:02 (heure de Bruxelles / Europe/Brussels).

Périmètre : branche locale `vgx15b-final3`, worktree Growth `/tmp/vgx15b-final3`, commit `54107bf8a9d3985ee194e4e827bedec8907124df` (1 commit local, non poussé), parent unique `97e233d67615ee31a3a8b60664d275f31ea9fbd8`. Brief : `xsi-hq/review/VGX-15b/READY_FOR_QA-final3.md`. Référence contenu : PASS-CONTENU de `1ca37870cfcd54eaf0a5ef7f455115738d015b06` (`VERDICT-QUALITY-CONTENU-1ca3787.md`). Audit en lecture seule : `git fetch origin` dans un clone jetable `/tmp/qa-vgx15b-final3-audit` ; aucun push, aucun commit dans les dépôts partagés, aucun run Apify, 0 €, aucun jeton affiché. Les chiffres ont été relancés ici.

**Verdict global : PASS.** Aucun défaut bloquant. Ce PASS autorise Growth à déposer uniquement ce fichier dans `.quality/` puis à ouvrir la PR, sans modifier le contenu UX.

---

## (1) Ancestry et CONTENT_SHA — PASS

Après `git fetch origin` le 30/11/2026 à 13:55 (heure de Bruxelles) : `origin/main` = `97e233d67615ee31a3a8b60664d275f31ea9fbd8`. Le parent de `54107bf` est exactement ce `origin/main` (pas STALE).

CONTENT_SHA recalculé (`scripts/quality_gate.py --print-content-sha` du dépôt et de `/workspace/xsi-hq/scripts/`) : `11bfbe22fc3835b7081c52f8d4b006bdd4964ebf`. Identique à l’annonce.

---

## (2) Contrôle de diff — PASS (UX iter3 + 3 fichiers partagés)

`git diff --name-only 97e233d 54107bf` : 42 fichiers, +2173 / −99. C’est un sous-ensemble strict des 43 fichiers de `6d2a842..1ca3787`. Le seul fichier UX de `1ca3787` absent de ce diff est `skills/google-ads-transparency/SKILL.md` (volontairement laissé identique à `origin/main`). 0 fichier hors de l’ensemble iter3.

Comparaison blob à blob avec `1ca3787` : **40/43 identiques**. Les 3 écarts sont exactement les fichiers touchés des deux côtés (`index.html`, `tools/google-ads-transparency.html`, `skills/google-ads-transparency/SKILL.md`).

Vérification indépendante de ces 3 fichiers, plus relance de `final3/final3-proof.py` (sortie Quality : `quality/final3-54107bf/final3-proof-rerun.txt`, ALL OK) :

- `index.html` : les 2 modifications du CTO (retrait de `google-ads-transparency,xsi/` de la liste `mcp.apify.com?tools=`, plus la phrase et l’URL `https://xsi--google-ads-transparency.apify.actor/mcp`) appliquées à la version `1ca3787` reproduisent `54107bf` octet pour octet. L’UX iter3 est présente (`button.menu`, `aria-controls="menu tnav"`, sous-nav, lien Pricing). Plus aucune occurrence de `tools=xsi/google-ads-transparency` sur la home.
- `tools/google-ads-transparency.html` : une substitution exacte, déjà vérifiée sur `6d2a842`→`97e233d` : `<code>https://mcp.apify.com?tools=xsi/google-ads-transparency</code>` → `<code>https://xsi--google-ads-transparency.apify.actor/mcp</code>`. La même substitution sur `1ca3787` égale `54107bf`.
- `skills/google-ads-transparency/SKILL.md` : identique octet pour octet à `97e233d`. L’unique changement VGX-15b de `6d2a842`→`1ca3787` sur ce fichier était l’horodatage `pricing-checked` / lecture API (11:17 au lieu de 09:45). Le texte MCP du CTO est conservé (serveur dédié, façade `https://xsi-mcp.xsi-ai.workers.dev/gatc/mcp`, plus dans le bundle). Réserve non bloquante : l’horodatage reste 09:45.

Aucune occurrence restante de `tools=xsi/google-ads-transparency` dans le site de `54107bf` (hors `.quality/`, `.github/`, `scripts/`), comme sur `origin/main`.

---

## (3) Préservation VGX-18c / remote — PASS

Identiques à `97e233d` : `server.json` (version **1.2.0** ; remotes : `https://xsi-mcp.xsi-ai.workers.dev/agent-tools/mcp` puis `https://mcp.apify.com?tools=xsi/ad-signals-clay,xsi/ai-visibility-tracker,xsi/agent-readiness-audit`, sans GATC), `CHANGELOG.md`, `scripts/mcp-facade/` (18 fichiers), `.github/workflows/publish-mcp.yml`. Aussi intacts : `README.md`, `llms.txt`, `llms-full.txt`, `assets/brand/icon.svg`, `.github/workflows/deploy-pages.yml`.

---

## (4) Mesures relancées en local — PASS

Serveur `review/VGX-15b/serve.py` sur `http://127.0.0.1:8851`, arbre `git archive 54107bf`. Preuves : `review/VGX-15b/quality/final3-54107bf/`.

**claim_guard** (périmètre officiel du gate : hors `.quality/`, `.github/`, `scripts/`) : **0 violation, 52 fichiers, 4 exemptions**, exit 0. Growth annonce 55 fichiers en n’excluant que `.quality/` et `.github/` ; l’écart vient des fichiers sous `scripts/`. 0 violation.

**Liens internes** (href/src HTML et XML, `tools.xsi-ai.com` réécrit en local) : 73 URL uniques, **73/73 en HTTP 200**, **0 vrai 404**. Les 37 `<loc>` du `sitemap.xml` répondent 200. `/assets/brand/icon.svg` : 200. Les GET 405 sur les endpoints MCP (`/agent-tools/mcp`, `/gatc/mcp`) cités dans des fichiers du CTO identiques à main ne sont pas des liens internes HTML cassés.

**Débordement** : `document.documentElement.scrollWidth` ≤ `clientWidth` aux largeurs **360, 390, 412 et 430**. 32 fichiers HTML + le 404 réel = 33 pages, **132 contrôles**. Sur les 128 contrôles des pages réelles : **0 échec**, égalité exacte `scrollWidth = clientWidth`. Seule exception : `googleb2a8f30365b2e5d1.html` (jeton Search Console, texte brut, rendu à 980 px), exclue, non modifiée.

**Nav fermée** : 30 pages à `header.top` × 4 largeurs = 120 contrôles : en-tête fermé **57 px partout** (seuil ≤ 60 px). Ouverture `aria-expanded=true`, refermé ≤ 60 px, 0 anomalie.

**Lighthouse** 13.6.0, Chrome 156.0.8078.47, mobile (14:01–14:02 heure de Bruxelles) :

| Page | Perf | a11y | BP | SEO | TBT (ms) | LCP (ms) | CLS |
|---|---|---|---|---|---|---|---|
| `/` | **100** | **100** | 100 | **100** | 11 | 977 | 0 |
| `tools/google-ads-transparency.html` | **100** | **100** | 100 | **100** | 54 | 768 | 0 |
| `pricing.html` (1er passage) | **90** | **100** | 100 | **100** | 402 | 876 | 0 |
| `pricing.html` (relance) | **100** | **100** | 100 | **100** | 34 | 751 | 0 |

Seuils (Perf ≥ 90, a11y et SEO ≥ 95) tenus dès le premier passage. La relance de pricing (TBT 34 ms) confirme que le 90 venait de la charge CPU de la box, pas du contenu. `lighthouse/scores.tsv`.

---

## Réserves non bloquantes

1. Horodatage `pricing-checked` du SKILL GATC conservé à 09:45 (Europe/Brussels) au lieu de 11:17 : seul écart vs `1ca3787` sur ce fichier, voulu pour ne pas écraser le texte CTO.
2. Les générateurs vgx15b ne connaissent pas encore l’URL MCP dédiée de GATC ni son retrait du bundle. Un rebuild les réintroduirait. À reporter avant tout rebuild (VGX-15c).
3. Dérive Store d’`ad-signals-clay` non reprise : ticket VGX-15c / BACKLOG, pas un échec ici.
4. 404 sans `noindex` : même réserve qu’à l’iter3.

## Défauts bloquants

Aucun.

## Livrables

- Le présent fichier : `xsi-hq/review/VGX-15b/VERDICT-QUALITY-11bfbe22fc3835b7081c52f8d4b006bdd4964ebf.md`
- Copie identique, prête à être commitée **seule** par Growth dans `.quality/` : `xsi-hq/review/VGX-15b/dot-quality/VERDICT-QUALITY-11bfbe22fc3835b7081c52f8d4b006bdd4964ebf.md`
- Mesures : `xsi-hq/review/VGX-15b/quality/final3-54107bf/`

Rien n’est commité ici. La branche intermédiaire `b193993` (`vgx15b-final3-on-bfde2f5`) ne doit pas être poussée.
