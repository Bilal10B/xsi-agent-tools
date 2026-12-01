# VERDICT-QUALITY

- content_sha: 284dc67f449feb6370544f36933e2c9aefa7da0e
- verdict: PASS

# Page /api/ « ARA via Apify » — xsi-agent-tools dev/api-page-apify @ 425d82bfa26cbc801fd939769df973e3d67af9f9

- Auditeur : Head of Quality & Release, 01/12/2026, 08:35–08:45 (heure de Bruxelles).
- Méthode : lecture seule, dans le worktree jetable `/tmp/wt-api` (detached, issu d'un clone Quality). Aucun merge, push, deploy, run Apify ni commit dans le dépôt du CTO.
- Preuves Quality : `xsi-hq/review/API-PAGE-APIFY/qa-quality/`.
- À copier par le CTO dans `<repo>/.quality/`. Le content_sha est inchangé, car `.quality/` est exclu du calcul.

## Contrôles
| # | Critère | Verdict | Preuve |
|---|---|---|---|
| 0 | Base écrite autorisant la page | PASS | `xsi-hq/ORDRE-FINAL-PROSPECTION-2026-12-01.md:3` (Bilal, 01/12 08:19) : « /api/ « ARA via Apify » publié UNIQUEMENT après un PASS explicite de Quality. » La page gelée `dev/api-page-v1` @ d425df7 (P2 Worker) reste gelée et n'est pas concernée : `git merge-base --is-ancestor d425df7 425d82b` répond NON, et la base de 425d82b est 9d691a4. STATE.md:178 prévoyait comme revue suivante « doc OpenAPI/MCP vers Actor ARA via API Apify ». |
| 1 | CONTENT_SHA | PASS | `scripts/quality_gate.py --repo /tmp/wt-api --commit 425d82b --print-content-sha` = 284dc67f449feb6370544f36933e2c9aefa7da0e, identique à l'annonce. `git ls-remote` : dev/api-page-apify = 425d82b et main = 9d691a4. |
| 2 | openapi.json byte-identique | PASS | sha256 complet : `api/openapi.json` = 8565cd7f69504e38022a42bf33557d10cf590b46bd5d6d41bce864f11ff5a135, comme `xsi-api@7416071:docs/openapi-apify-ara.json`. `cmp` ne trouve aucune différence. Ce fichier a reçu le PASS QX-10 rev2 (OAS 3.1, redocly 0 warning). |
| 3a | Contenu en anglais | PASS | Aucun marqueur de français dans le texte rendu (`qa-quality/text-checks-qa.txt`). |
| 3b | Aucune promesse sur le Worker P2 | PASS | rg `api.xsi-ai.com`, `xsi-api*`, `workers.dev`, `/v1/audit`, `trial key`, `XSI_API_KEY`, `cloudflare`, `worker` : 0 occurrence. Les seules occurrences de « xsi endpoint/key » sont la négation « There is no xsi endpoint and no xsi key » (api/index.html:7, 13, 29, 31, 245). |
| 3c | Prix | PASS | 0.004 $ FREE, puis 0.0036, 0.003 et 0.0025, conformes à pricingInfos (relu le 01/12 à 05:01). Le minimum 0.01 (`minimalMaxTotalChargeUsd`) est mentionné. Plafond indiqué : max(0.01, 0.004 × n), avec les exemples 1→0.01, 2→0.01, 3→0.012 et 100→0.40, tous justes ; le curl pour 2 sites utilise 0.01. La page n'introduit aucun nombre absent de la doc validée (`page-vs-md-qa.txt`). |
| 3d | claim_guard | PASS | 0 violation, en mode fichier, sur api/index.html, api/openapi.json et sitemap.xml. |
| 3e | Aucun UNVERIFIED présenté comme réel | PASS | Le bandeau d'en-tête « Real run behaviour UNVERIFIED until 13/12/2026 », un encadré UNVERIFIED et la section « Limits of this document » sont présents. Le comportement sous le minimum est dit « not tested ». |
| 3f | Liens | PASS | 40 liens. Ancres, fichiers locaux et liens externes (docs.apify.com ×6, apify.com, github.com) répondent tous 200 ou existent. La seule exception est le canonical `https://tools.xsi-ai.com/api/`, en 404 parce que la page n'est pas encore déployée, ce qui est attendu (`qa-quality/links-qa.txt`). |
| 3g | Aucun secret ni chemin absolu | PASS | Aucun motif de jeton, `?token=`, `/workspace`, `/home`, `file://` ou `localhost`. Les chemins `/favicon…` sont des URL racine du site. |
| 3h | Rien de belge | PASS | Hôtes : apify.com, api., docs., mcp., github.com, json-schema.org, schema.org, tools.xsi-ai.com, llmstxt.org, example.com, zalando.de. be_guard les déclare tous allowed ; aucun .be. |
| 4a | Build et service | PASS | Le build Pages se résume à un rsync qui exclut .git, .github, .quality et scripts. Le `api/` et le `sitemap.xml` construits sont identiques à l'arbre servi. Servi en local avec `python3 -m http.server` : /api/ 200, /api/openapi.json 200 en `application/json`, /sitemap.xml 200. |
| 4b | Rendu à 390, 412 et 1440 px | PASS | Captures Quality faites avec playwright-core 1.59.1 et Chrome headless : `qa-quality/captures/qa-{390x844,412x915,1440x900}-{viewport,full}.png`, mesures dans `qa-quality/capture-qa.json`. HTTP 200, scrollWidth = clientWidth (0 débordement horizontal), blocs pre en overflow-x auto, 0 erreur console, 0 requête en échec. Contrôle visuel du haut de page et de la section REST/prix à 412 px. |
| 4c | Sitemap, nav, canonical, robots | PASS | `sitemap.xml` : +1 `<loc>https://tools.xsi-ai.com/api/</loc>`. Nav (header, barre Tools, footer) : aucun lien vers /api/ (`navHasApi:false` à toutes les tailles). Canonical = `https://tools.xsi-ai.com/api/`, auto-référent. Pas de meta robots, donc la page est indexable, ce qui est cohérent avec le sitemap. robots.txt ne contient aucun Disallow. |
| 5 | Diff contre 9d691a4 | PASS | `git diff --name-status 9d691a4 425d82b` : A `api/index.html`, A `api/openapi.json`, M `sitemap.xml` (+1 ligne). Rien d'autre. openapi.json fait partie de la page annoncée. |
| — | Comportement réel d'Apify (201, 408, plancher, facturation, outil MCP) | UNVERIFIED | Ces points demandent un run, et les runs sont gelés jusqu'au 13/12 16:03. La page le dit explicitement. |

## Réserves (non bloquantes)
- R-1 : la page cite `docs/gen-openapi-apify-ara.py` et « The Actor's local .actor/ files ». Ce script et ces fichiers vivent dans un dépôt privé, donc le lecteur ne peut pas les vérifier. L'affirmation est exacte : Quality a régénéré le diff contre le build public 1.0.7 (QX-10 rev2). Pour une prochaine version, mieux vaut écrire « checked against the public build 1.0.7 (GET /v2/actor-builds/…) ».
- R-2 : llms.txt ne mentionne pas la page. C'est cohérent avec « hors nav », mais la page reste découvrable seulement par le sitemap.
- R-3 : après le déploiement, le canonical, /api/ et /api/openapi.json doivent répondre 200 en live. Le rollback se fait sur 9d691a4.

## Autocritique
- Les captures sont faites sur un serveur local, pas sur GitHub Pages : les en-têtes et le cache réels ne sont pas testés.
- La comparaison entre la page et la doc porte sur les jetons (URL, nombres, chemins) et non sur chaque phrase.
