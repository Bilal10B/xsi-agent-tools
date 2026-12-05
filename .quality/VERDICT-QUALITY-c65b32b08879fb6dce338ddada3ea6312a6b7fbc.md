# VERDICT-QUALITY

- content_sha: c65b32b08879fb6dce338ddada3ea6312a6b7fbc
- ticket: VGX-18c-LISTING
- verdict: PASS

Quality gate contenu de VGX-18c-LISTING (correctifs mcptry gratuits) — verdict Quality, 30/11/2026 12:50–12:53 (heure de Bruxelles / Europe/Brussels).

Périmètre : (1) branche locale `vgx18c` de `xsi-hq/xsi-agent-tools`, HEAD `358a439f7f169d966f228cbedb1da843313a8843` (parent unique = `2bbd2981628e18913c2ac20ac1479db142439247` = `origin/main` après `git fetch`), worktree `xsi-hq/review/VGX-18c/repos/xsi-agent-tools` ; (2) branche locale `vgx18c` de `xsi-hq/google-ads-transparency-mcp`, HEAD `4c53b1b80c50aa37e3f36d47c7d251551584e01b` (parent unique = `3c1bef11d7d5720fd954f7c76927682ad8cd8acd` = `origin/main`). Brief : `xsi-hq/review/VGX-18c/READY_FOR_QA.md`. Audit en lecture seule : aucun push, aucun commit, aucune PR, aucun run d’Actor, 0 €. Aucun jeton affiché.

**Verdict global : PASS** (PASS-CONTENU). Aucun défaut bloquant sur le contenu. F: UNVERIFIED avant déploiement, contrôle post-deploy obligatoire. Si le score mcptry mesuré après publication ne monte pas, ce PASS-CONTENU ne vaut plus et le correctif doit être retiré (rollback). Ce PASS de correctif ne vaut pas DONE (écart restant vers ≥ 95/100 et le rang n°1, noté en réserve).

---

## (1) Site xsi-agent-tools — ancestry, CONTENT_SHA, périmètre — PASS

Après `git fetch origin` (30/11/2026 12:50 Europe/Brussels) :

```
origin/main = 2bbd2981628e18913c2ac20ac1479db142439247
# sujet : CLAY-GUIDES: add Quality PASS verdict for CONTENT_SHA a101b849
358a439^    = 2bbd2981628e18913c2ac20ac1479db142439247
```

`origin/main` est un ancêtre de `358a439`, et `358a439` en est un **descendant direct** (parent unique identique, ahead 1 / behind 0). Fast-forward possible sans force, une fois le verdict commité sur cette branche.

```
python3 scripts/quality_gate.py --repo . --commit 358a439 --print-content-sha
python3 /workspace/xsi-hq/scripts/quality_gate.py --repo . --commit 358a439f7f169d966f228cbedb1da843313a8843 --print-content-sha
# c65b32b08879fb6dce338ddada3ea6312a6b7fbc
```

Identique au CONTENT_SHA annoncé. Méthode : arbre Git du commit hors `.quality/` (`content_tree_sha`). `quality_gate.py` sur `358a439` reste en `STATUS ABSENT` (exit 1) tant que ce fichier n’est pas copié dans `.quality/VERDICT-QUALITY-c65b32b08879fb6dce338ddada3ea6312a6b7fbc.md` et commité seul (sans retoucher le contenu).

`git diff --name-status 2bbd298..358a439` : **3 fichiers**, +44 / −4, uniquement :

- M `.github/workflows/publish-mcp.yml`
- A `CHANGELOG.md`
- M `server.json` (version 1.1.0 → 1.1.1 et tableau `icons[]` ; pas de fichier d’icône ajouté dans le dépôt — l’icône est l’URL publique déjà servie)

Le diff fourni `review/VGX-18c/xsi-agent-tools-vgx18c.diff` est **identique octet pour octet** à `git diff origin/main..HEAD` (SHA-256 `2dffee9ba5d70e5ea9d84fb2b3f133d5320af723bad378a6cf7f5fe90da77b64`).

QX9, VGX-17b et Clay intacts (blobs identiques à `2bbd298`) : `index.html`, `about.html`, `llms.txt`, `sitemap.xml`, les 4 stubs WSA, les 2 guides Clay + 2 annexes + `guides/index.html`, les 2 pages outil Clay, `.github/workflows/deploy-pages.yml`, `scripts/quality_gate.py`, `scripts/claim_guard.py`, `glama.json`. `git diff 2bbd298..358a439 -- .quality guides tools compare skills index.html about.html llms.txt sitemap.xml` : vide.

---

## (2) server.json 1.1.1, schéma officiel, icône — PASS

`$schema` L2 : `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json` (GET Quality 200). Validation `jsonschema` (validator officiel du métaschémas) : **0 erreur** sur `origin/main` (1.1.0) et sur HEAD (1.1.1).

Version : 1.1.0 (live registre + `origin/main`) → **1.1.1** (`server.json` L6). Formule de prix inchangée dans la description d’Authorization (L28) : `Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.`

Icône (`server.json` L12–20) :

- `src` : `https://tools.xsi-ai.com/assets/brand/icon.svg` (HTTPS, même domaine que `websiteUrl`)
- GET Quality 30/11/2026 12:50 Europe/Brussels : **HTTP 200**, `Content-Type: image/svg+xml`, 257 octets, 0 redirection, SVG bien formé (`<svg xmlns="…" viewBox="0 0 64 64">`), 0 `<script>`
- `mimeType` : `image/svg+xml` (énumération officielle, identique au type servi)
- `sizes` : `["any"]` (forme prévue par le schéma pour un format vectoriel)

Registre live au moment de l’audit (`GET /v0.1/servers/io.github.xsi-hq%2Fxsi-agent-tools/versions/latest`) : version **1.1.0**, `icons` absent. Titre, description 98 caractères (≥ 40), `repository` et `websiteUrl` déjà présents. Barème public mcptry (Icon 4 + titre 2 + description 3 + dépôt 3 + site 3 = 15) : le trou mesuré 11/15 correspond uniquement à l’icône. La hausse projetée Complete listing 11 → 15, donc 66 → 70, est justifiée point par point ; elle n’est pas encore mesurée.

`CHANGELOG.md` (nouveau) documente 1.1.1 et l’historique 1.1.0, avec la formule §6 (L10).

---

## (3) publish-mcp.yml — job gate séparé, main uniquement — PASS

`.github/workflows/publish-mcp.yml` :

- Job `quality_gate` séparé (L14–25), `if: github.ref == 'refs/heads/main'` (L15), `permissions.contents: read`, étape unique `python3 scripts/quality_gate.py --repo . --commit HEAD`
- Job `publish` (L27+) : `needs: [quality_gate]` (L29) et le même `if: github.ref == 'refs/heads/main'` (L28), y compris pour `workflow_dispatch` (L11)
- `on.push` déjà limité à `branches: [main]` et `paths: [server.json]` (L8–10)
- Pas de `continue-on-error`, pas de `if: always()` sur `publish` : un gate en échec ou sauté bloque la publication. Sur une branche autre que `main` (dispatch), les deux jobs sont sautés ensemble — le job requis n’est pas « skippable à tort » pour laisser `publish` courir
- Authentification : `mcp-publisher login github-oidc` (OIDC, `id-token: write`). Aucun secret en clair (0 jeton stocké, 0 valeur `*: <token>` dans le fichier)

---

## (4) claim_guard et quality_gate (périmètre ticket) — PASS

Script Quality : `/workspace/xsi-hq/scripts/claim_guard.py`, sha256 `332eb52852054001df15b2dc7990c1dda07703180e36a322e94761702c9c7f0a` (copie du dépôt inchangée, hors diff ; les deux binaires sortent le même résultat sur les fichiers du ticket).

```
python3 /workspace/xsi-hq/scripts/claim_guard.py CHANGELOG.md server.json
# PASS: 0 violation dans 2 fichier(s)
```

`quality_gate.py` des deux arbres est identique (sha256 `c2650b6016d52cf9885a8109e2aa7c1b838c5d545db28c73d407f9bf850a69be`). Un scan brut du worktree incluant `.quality/` remonte des mentions historiques dans d’anciens verdicts (déjà noté sur les tickets précédents) ; le gate exclut `.quality`, `.github` et `scripts`, et n’est pas en échec pour cette raison.

---

## (5) GATC MCP 4c53b1b — digest, badges, CHANGELOG, PPE — PASS

`origin/main` = `3c1bef1` ; `4c53b1b` en est le descendant direct (ahead 1). Diff : 3 fichiers, +23 / −2 (`CHANGELOG.md` ajouté, `Dockerfile`, `README.md`). Identique octet pour octet au fichier fourni `google-ads-transparency-mcp-vgx18c.diff` (SHA-256 `37f2173be7789e633bdb3b1f66a791014800017a5658f5b97a7f32259e458aea`). `server.json` **non modifié**, version registre **2.1.14** (contrôle live + schéma 2025-12-11 : 0 erreur, `icons` déjà présents).

Dockerfile L8 : `FROM node:22-alpine@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a`. Vérification Quality 12:50 Europe/Brussels, API publique Docker Hub et registre :

- `GET https://hub.docker.com/v2/repositories/library/node/tags/22-alpine` : `digest` = `sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a`, `last_updated` 2026-11-12T02:38:14Z (conforme au commentaire L6)
- Manifeste du tag `22-alpine` : en-tête `docker-content-digest` identique
- `GET` du manifeste par ce digest : HTTP 200 (index multi-arch réel, pas un digest inventé)

README L3 : badges Glama pointés vers les fiches **xsi-hq** existantes (seule ligne modifiée du README) :

- `https://glama.ai/mcp/servers/xsi-hq/google-ads-transparency-mcp` et `/badge` : HTTP 200 (`image/png` pour le badge)
- `https://glama.ai/mcp/connectors/io.github.xsi-hq/google-ads-transparency` et `/badges/score.svg` : HTTP 200 ; le SVG se titre « Glama score badge for io.github.xsi-hq/google-ads-transparency » — pas un badge d’un autre serveur
- L’ancien badge serveur `compte personnel (retiré)/google-ads-transparency-mcp` redirige déjà 301 vers la fiche xsi-hq (contrôlé). Le connecteur `io.github.compte personnel (retiré)/google-ads-transparency` reste en 200 sans redirection : ce n’est pas le badge du README, réserve non bloquante

Formule §6 présente (README L15 et L189, CHANGELOG L10). Aucune nouvelle promesse contraire au PPE dans le diff (le `$5` du plan Free Apify, README L13, est préexistant, sourcé, hors de ce diff). `server.json` 2.1.14 inchangé : pas de nouvelle version registre, conformément au CHANGELOG 2.1.15 « documentation only ».

```
python3 /workspace/xsi-hq/scripts/claim_guard.py CHANGELOG.md README.md Dockerfile
# PASS: 0 violation dans 3 fichier(s)
python3 /workspace/xsi-hq/scripts/claim_guard.py .
# PASS: 0 violation dans 19 fichier(s)
```

Ces changements GATC ne font pas monter le score mcptry à eux seuls (listing déjà 15/15, claim déjà 5/5) — c’est écrit dans le dossier et confirmé.

---

## (6) Critères F et G — PASS-CONTENU, F UNVERIFIED

F: UNVERIFIED avant déploiement, contrôle post-deploy obligatoire.

Benchmark (`BENCHMARK.md`, `evidence/before-scores.json`, `evidence/METHOD.md`, `evidence/before-2026-11-30_12-39-16/`) :

| | n°1 réel | xsi GATC | xsi Agent Tools |
|---|---|---|---|
| Nom | Mula MCP Server (`ai.makemula/mula-mcp`) | `io.github.xsi-hq/google-ads-transparency` | `io.github.xsi-hq/xsi-agent-tools` |
| URL | https://mcptry.com/servers/ai.makemula/mula-mcp | https://mcptry.com/servers/io.github.xsi-hq/google-ads-transparency | https://mcptry.com/servers/io.github.xsi-hq/xsi-agent-tools |
| Score avant (12:37 Europe/Brussels) | **100/100** | **70/100** (30+10+0+15+5+5+0+5) | **66/100** (30+10+0+**11**+5+5+0+5) |
| Date / catégorie | 30/11/2026 12:37, 1re carte de https://mcptry.com/category/marketing | même méthode, même heure | même méthode, même heure |

Auto-critique écrite présente : `BENCHMARK.md` (« Ce qu’ils font et que nous ne faisons pas ») et le tableau d’écart ; `SCORES.md` justifie 11 → 15 (icône seule, +4) et le plafond 70 sans la façade CTO. Pas de fichier séparé `AUTO-CRITIQUE.md` ; le contenu exigé par le critère G y est.

Re-mesure Quality en lecture publique (GET curl, même URL, 30/11/2026 12:50 Europe/Brussels), protocole `METHOD.md` :

- xsi-agent-tools : **66/100**, Complete listing 11/15, Needs sign-in, Maintained by @compte personnel (retiré), last check 11:30 UTC auth required — identique à la baseline
- GATC : **70/100**, Complete listing 15/15, Needs sign-in, Maintained by @compte personnel (retiré) — score et barème identiques (last check avancé à 11:45 UTC, sans effet sur le score)
- Mula : **100/100**, 1re carte de `/category/marketing` (suivie d’Attribloom) — toujours le n°1 réel. Last check 11:45 UTC, Response from Germany **139 ms** (194 ms à 12:37). Score inchangé

L’« après » n’est pas mesurable : rien n’est en ligne (`evidence/after/` vide). Une hausse seulement projetée ne compte pas. Condition de clôture F : après merge + publication registre 1.1.1 + recopie mcptry, rejouer `evidence/METHOD.md` dans `evidence/after-…/`. Le score xsi-agent-tools doit monter (attendue : 66 → 70, Complete listing 11 → 15). **Si le score mesuré ne monte pas, ou si la mesure est absente ou inaccessible : ce correctif est refusé et doit être retiré (rollback).** GATC peut rester à 70 (pas de levier listing dans ce ticket). L’objectif KPI ≥ 95 et rang n°1 n’est pas atteint à 70 ; il exige la façade CTO (`CTO-SPEC.md`) puis une nouvelle mesure. Aucun des deux outils n’est déclaré DONE.

Critère E (runs live) : hors périmètre de ce ticket (aucun run, gel). Non évalué ici.

---

## Réserves non bloquantes

- F reste UNVERIFIED jusqu’au contrôle post-deploy ; un PASS-CONTENU n’est pas un PASS F.
- Rang numérique des fiches xsi dans la catégorie : UNVERIFIED (hors page 1), déjà déclaré dans le dossier.
- Captures Chrome headless de la fiche GATC et de la tête de catégorie : timeout côté Growth ; scores et ordre pris sur le HTML curl 12:37 (source de vérité, recoupée ici). Les PNG live de Mula 100/100 et de xsi-agent-tools 66/100 sont présents.
- Connecteur Glama `io.github.compte personnel (retiré)/google-ads-transparency` : toujours 200, sans redirection vers xsi-hq. Hors README.
- Rebaser `vgx18c` (xsi-agent-tools) si `origin/main` avance (ex. VGX-15b) avant la PR : un nouveau CONTENT_SHA et un nouveau verdict seront alors requis.
- `quality_gate.py` sur `358a439` restera `ABSENT` jusqu’au commit du verdict seul dans `.quality/`.

---

## Suite pour Growth

Copier ce fichier, à l’octet près, vers `.quality/VERDICT-QUALITY-c65b32b08879fb6dce338ddada3ea6312a6b7fbc.md` dans `xsi-agent-tools`, le commiter seul sur `vgx18c` (sans retoucher le contenu ni le CONTENT_SHA), vérifier `python3 scripts/quality_gate.py --repo . --commit HEAD` exit 0, ouvrir la PR, fast-forward sans force. Même discipline de publication pour `google-ads-transparency-mcp` `4c53b1b` (pas de `quality_gate.py` dans ce dépôt). Après mise en ligne de `server.json` 1.1.1 et recopie mcptry : déposer `evidence/after/` selon `METHOD.md` et demander le verdict F. Si 66 ne monte pas : rollback.


Annotation Quality, 05/12/2026 (Europe/Brussels). Empreinte d'origine du fichier (sha256) : `ac62b2b65958ce8968a5b59b6938f87c1532622c9947c91be1887dc783b73561`. Motif : décision Opérations 05/12, compte personnel retiré. Jugement inchangé.
