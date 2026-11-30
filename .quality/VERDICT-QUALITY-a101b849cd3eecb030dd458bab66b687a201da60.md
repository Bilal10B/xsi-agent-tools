# VERDICT-QUALITY

- content_sha: a101b849cd3eecb030dd458bab66b687a201da60
- ticket: CLAY-GUIDES-SITE
- verdict: PASS

Quality gate final de CLAY-GUIDES-SITE après rebase sur `origin/main` `8b8df1c` (VGX-17b) et correctif du FAIL-CONTENU 98a36ca — verdict Quality, 30/11/2026 12:21–12:26 (heure de Bruxelles / Europe/Brussels).

Périmètre : branche locale `clay-guides`, HEAD `da32bb6947a58c9a52c238416a8bfdc694ca4c2d` (parent = `f7749461cd04a507eae9334239eb69dc09c4d19f`, lui-même fils de `8b8df1c8af105624e97f2ab163d7df84cb43d58d`), worktree `/tmp/clayguides`. Audit en lecture seule : aucun push, aucun commit, aucune PR, aucun run d’Actor, 0 €. GET API uniquement (config curl temporaire mode 0600, détruite ensuite, aucun jeton affiché). Brief : `xsi-hq/review/CLAY-GUIDES/site/READY_FOR_QA.md` (section « Réponse FAIL 1/2 ») ; le SHA et le commit audités sont ceux annoncés pour ce tour (`da32bb6` / `a101b849…`), pas les identifiants intermédiaires `07a9677` / `a8ab38fa…` encore cités dans cette section (rebase VGX-17b intervenu ensuite).

Les chiffres ont été relancés ici. Ce verdict remplace `review/CLAY-GUIDES/site/VERDICT-QUALITY-CONTENU-98a36ca.md` (FAIL-CONTENU sur `42f66acd…`, base `ab6a3dc`), devenu caduc.

**Verdict global : PASS.** Le bloquant v1 (débordement horizontal du tableau Prix GATC) est levé. Aucun nouveau défaut bloquant. Voir les réserves non bloquantes en fin de fichier.

---

## (1) Ancestry, CONTENT_SHA, périmètre du diff — PASS

`origin/main` après `git fetch` : `8b8df1c8af105624e97f2ab163d7df84cb43d58d` (VGX-17b, verdict `2e95b5ca`). `git merge-base --is-ancestor 8b8df1c da32bb6` : oui. Histoire linéaire : `8b8df1c` ← `f774946` (livraison initiale rebasée) ← `da32bb6` (correctif overflow + wording + champs).

```
python3 /tmp/clayguides/scripts/quality_gate.py --repo /tmp/clayguides --commit da32bb6 --print-content-sha
# a101b849cd3eecb030dd458bab66b687a201da60
```

Identique au CONTENT_SHA annoncé. Méthode : arbre Git du commit hors `.quality/` (`content_tree_sha`). `quality_gate.py` sur da32bb6 reste en `STATUS ABSENT` tant que ce fichier n’est pas commité seul dans `.quality/VERDICT-QUALITY-a101b849cd3eecb030dd458bab66b687a201da60.md`.

`git diff --name-status 8b8df1c..da32bb6` : **12 fichiers**, +648 / −3, uniquement :

Ajoutés : `guides/clay-ad-signals-http-api.html`, `guides/clay-google-ads-transparency-http-api.html`, `guides/ad-signals-clay.http-api.json`, `guides/google-ads-transparency.http-api.json`, `guides/examples/ad-signals-clay.body.json`, `guides/examples/google-ads-transparency.body.json`, `guides/examples/google-ads-transparency.body.official-example.json`.

Modifiés (liens seulement, contrôlé au niveau des balises) : `guides/index.html` (2 `<li>` en tête), `llms.txt` (2 entrées), `sitemap.xml` (2 `<url>`, `lastmod` 2026-11-30), `tools/ad-signals-clay.html` (carte + phrase FAQ), `tools/google-ads-transparency.html` (carte + question Clay).

VGX-17b, QX9 et VGX-18 intacts : blobs identiques à 8b8df1c pour `index.html`, `about.html`, `server.json`, `glama.json`, les 4 stubs WSA, AIVT, Agent Readiness, `publish-mcp.yml`, `scripts/quality_gate.py`, `scripts/claim_guard.py`, et les 7 fichiers `.quality/VERDICT-QUALITY-*.md` déjà sur main (dont `2e95b5ca`, `ec225e94`, `98f02a96`).

Le générateur corrigé (`review/CLAY-GUIDES/site/build_pages.py`, hors dépôt) n’écrit et ne patche que ces 12 chemins (guides, annexes, 2 pages outil, index, sitemap, `llms.txt`). Il s’arrête (`STOP`) si le CSS VGX-15 de `guides/index.html` diverge ou si une aiguille de patch est absente. `build_geo_site.py` n’a pas été lancé. Aucune autre page dans le diff.

---

## (2) Débordement v1 levé — PASS (32/32)

Playwright/Chromium headless, serveur local `http://127.0.0.1:8877` (worktree `/tmp/clayguides`). Pages : les 2 guides et les 2 pages outil. Formats : 360×800, 390×844, 412×915, 430×932, clair et sombre. Critère : `document.documentElement.scrollWidth ≤ clientWidth` (et idem pour `body`).

**32/32 PASS**, 0 fail. Journal : `review/CLAY-GUIDES/site/quality-r2/overflow-r2.json`. Captures Quality : `review/CLAY-GUIDES/site/quality-r2/` (pleines pages des guides + viewports Prix GATC 360/390).

Les 4 tableaux de chaque guide ont `class="stack"`. Le tableau Prix GATC (L133) a désormais `class="stack"`, première cellule en `<th scope="row">`, cellules de prix avec `data-label` exact (`FREE`, `BRONZE`, `SILVER`, `GOLD, PLATINUM, DIAMOND`). En capture viewport, les paliers (y compris GOLD, PLATINUM, DIAMOND) sont visibles, plus de coupe à droite — contrairement au FAIL 98a36ca.

**Réserve non bloquante :** sur les pages outil (thème VGX-15 déjà en ligne, diff limité à une carte et une phrase), certains tableaux de comparaison dépassent encore le viewport *à l’intérieur* d’un `.tbl { overflow-x: auto }` (p.ex. `right` ≈ 421 px à 360). Le `scrollWidth` du document reste égal au `clientWidth`. Ce n’est pas le bloquant v1 et ce n’est pas introduit par ce ticket.

---

## (3) Wording, champs ajoutés, formule §6, PPE, liens — PASS

### Versions

0 occurrence de `2.1.21`, `2.1.22`, `1.0.13` ou `buildNumber` dans les 2 pages et les 2 annexes. Chip hero : « Current Store build ». Incipit et libellés de tableaux : « the current Store build » / « official dataset schema of the current Store build ». Annexes : `actor.latestBuild.tag` = `"latest"`, plus de `buildNumber`.

La mention « Actor name, latest build, input schema, dataset fields and prices » en bas des pages (sources) désigne ce que le GET API renvoie, sans numéro de build — héritée du wording v2, pas un pin.

### Champs ajoutés vs schéma live (GET `/v2/acts/…/builds/default`, 30/11/2026 12:22 heure de Bruxelles)

Build ASC latest : **1.0.13** (`RTaGdOn1bRIv7dN2m`). Build GATC latest : **2.1.22** (`s690qavArR7z5q4Ti`). Descriptions comparées caractère pour caractère à `actorDefinition.storages.dataset.fields.properties`.

| Page | Vue overview live | Ajouts annoncés | Total table | Inventées | Descriptions exactes |
|---|---:|---:|---:|---:|---|
| ASC | 14 (toutes présentes) | 14 (`input_domain`, `region`, `ads_reported_min`, `ads_scanned`, `text_ads`, `image_ads`, `video_ads`, `advertisers_count`, `last_seen`, `oldest_ad_days`, `newest_ad_first_seen`, `is_new_launch`, `checked_at`, `check_duration_ms`) | 28 | 0 | **28/28** |
| GATC | 19, même ordre que le début de la table | 13 (`advertiserId`, `advertiserName`, `domain`, `displayUrl`, `landingUrlSource`, `isActive`, `regionImpressionsMin`, `regionImpressionsMax`, `euImpressionsMin`, `euImpressionsMax`, `textFromImage`, `adsCount`, `error`) | 32 | 0 | **32/32** |

`th scope="row"` et `data-label` présents sur chaque ligne de données des tableaux de champs.

### Formule §6, « $5 », PPE live

Formule exacte, caractère pour caractère : `Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.` — 2 fois par page guide (`.pricebox` + pied `.legal`) et dans `pricing.publicPricingFormula` des 2 annexes. 0 « $5 » dans les 12 fichiers du commit.

PPE relus sur `pricingInfos` live (GET, aucun run), identiques aux tableaux :

- ASC `domain-checked` : FREE 0.003 / BRONZE 0.0027 / SILVER 0.0023 / GOLD+ 0.002 ; plancher 0.01, marge 0.2 ; `startedAt` 26/11/2026 16:13 heure de Bruxelles (`2026-11-26T15:13:01.768Z`) — conforme au texte.
- GATC, 8 événements, barème identique (dont `ad` 0.001 / 0.0009 / 0.0008 / 0.0007 et `ad-detail` 0.0015 / 0.0013 / 0.0012 / 0.001). Entrée courante : `startedAt` 26/11/2026 13:45 heure de Bruxelles (`2026-11-26T12:45:33.000Z`), `endedAt` vide — conforme au texte.

### claim_guard, liens, canonical

- 12 fichiers du commit, scripts site (`3acb7c2e…`) et xsi-hq (`332eb528…`) : `PASS: 0 violation dans 12 fichier(s)`, exit 0.
- Périmètre gate (`run_claim_guard_on_commit`, arbre hors `.quality/` / `.github/` / `scripts/`) : `PASS: 0 violation dans 49 fichier(s) (4 exemption(s))`, exit 0, les deux scripts. Les 4 exemptions sont les marqueurs `claim_guard:data` déjà connus dans `research/google-ads-ai-saas-2026-11.html` L127, L128 et L144 (×2). 45 (base ab6a3dc) + 4 stubs VGX-17b = 49.

Liens (GET uniquement, aucun POST `run-sync`) : 208 cibles locales OK, 26 ancres OK, 23 URL externes uniques toutes en HTTP 200, **0 lien cassé, 0 ancre cassée**. Canonical / `og:url` : `https://tools.xsi-ai.com/guides/clay-ad-signals-http-api.html` et `…/clay-google-ads-transparency-http-api.html`. Liens réciproques (index, pages outil, sitemap, `llms.txt`, annexes JSON) présents.

**Réserve non bloquante :** l’annexe GATC `guides/google-ads-transparency.http-api.json` garde `actor.latestBuild.finishedAt` = `2026-11-30T09:03:19.775Z` (10:03:19 heure de Bruxelles), horodatage du build **2.1.21** (`OKCnzJyHgJzUWpdc9`, tags `readme-update` / `rollback-2-1-21`). Le latest live est 2.1.22, `finishedAt` `2026-11-30T10:47:50.782Z` (11:47:50 heure de Bruxelles). Le `tag` est bien `"latest"` et le `buildNumber` a été retiré. L’annexe ASC (`2026-11-29T16:49:26.579Z`) correspond au latest 1.0.13. Ce n’est pas une contradiction PPE ni un numéro de version affiché ; à rafraîchir quand l’annexe sera régénérée.

---

## (4) Lighthouse — PASS

Relancé ce tour contre `http://127.0.0.1:8877`, Lighthouse 12.8.2, Chrome headless. JSON : `review/CLAY-GUIDES/site/quality-r2/lighthouse/`. Barre site (Dalton, 30/11) : ≥ 95 sur les 4 axes.

| Page | Format | Perf | A11y | BP | SEO |
|---|---|---:|---:|---:|---:|
| clay-ad-signals-http-api | mobile | 98 | 100 | 100 | 100 |
| clay-ad-signals-http-api | desktop | 97 | 100 | 100 | 100 |
| clay-google-ads-transparency-http-api | mobile | 99 | 100 | 100 | 100 |
| clay-google-ads-transparency-http-api | desktop | 96 | 100 | 100 | 100 |

A11y **100** sur les 4 mesures. Les quatre scores de performance restent ≥ 95 (TBT contre `python3 -m http.server`, sans gzip).

---

## Synthèse

| Critère | Verdict |
|---|---|
| (1) `origin/main` = 8b8df1c, da32bb6 descendant, CONTENT_SHA `a101b849…`, 12 fichiers, VGX-17b/QX9/VGX-18 intacts, générateur limité au périmètre | **PASS** |
| (2) `scrollWidth ≤ clientWidth` 360/390/412/430, clair/sombre, 2 guides + 2 pages outil ; `scope=row` / `data-label` | **PASS** (32/32) |
| (3) Wording « current Store build », 0 buildNumber, +14 / +13 clés au schéma live (descriptions exactes), formule §6, 0 « $5 », PPE live, claim_guard 0, 0 lien/ancre cassé | **PASS** |
| (4) Lighthouse ≥ 95, a11y 100 | **PASS** |

**Bloquants : aucun.** Prochaine étape (Growth, pas Quality) : copier ce fichier dans `.quality/VERDICT-QUALITY-a101b849cd3eecb030dd458bab66b687a201da60.md`, le commiter **seul**, vérifier `python3 scripts/quality_gate.py --repo . --commit HEAD` exit 0, ouvrir une **nouvelle** PR (pas une PR déjà fermée), merge en fast-forward, puis preuve live (Pages 200) et prévenir le CTO pour QX12 (patches README). Pas de push tant que le verdict n’est pas commité.
