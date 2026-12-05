---
content_sha: a2b189ecfe62d3eabd08b7545637b6b62b1a327e
commit: eff6fedf2e57d096f3cf060ddcec2b70a4d236e0
repo: xsi-hq/xsi-agent-tools
pr: 18
verdict: PASS
---
# VERDICT QUALITY — FX-43 migration GitHub compte personnel (retiré) → Bxsi-ai (01/12/2026 11:45 CET, Europe/Brussels)

Méthode : lectures HTTPS publiques **non authentifiées** uniquement (api.github.com x-ratelimit-limit 60 = anonyme ; github.com, raw, codeload), fichiers locaux. 0 gh, 0 git réseau authentifié, 0 commentaire/review/merge, aucun jeton affiché. Preuves : qa/.

## 1. PR
| PR | Tête | Diff | Auteur PR / commit / committer | Checks | Verdict |
|---|---|---|---|---|---|
| xsi-hq/xsi-agent-tools#18 (open, non mergée, base main 704afbe) | eff6fedf2e57d096f3cf060ddcec2b70a4d236e0 ✔ | glama.json seul : maintainers compte personnel (retiré) → Bxsi-ai + ajout du saut de ligne final (cosmétique) | Bxsi-ai / xsi <bilal@xsi-ai.com> (login Bxsi-ai) / idem ; 0 compte personnel (retiré) ; non signé | Quality gate **failure** (attendu : verdict absent du commit), Build/Deploy skipped ; run 46628205246 acteur Bxsi-ai | **PASS** |
| xsi-hq/google-ads-transparency-mcp#2 (open, non mergée, base 41eccd4) | ac46344f8213eb7a1a0a97b719a62b13dac57148 ✔ | glama.json seul, 1 ligne maintainers | Bxsi-ai / xsi <bilal@xsi-ai.com> / idem ; 0 compte personnel (retiré) | aucun check (dépôt sans CI) ; mergeable clean | **PASS** |
Commentaires/reviews : 0 sur les deux.

## 2. CONTENT_SHA
Commit eff6fedf présent dans le checkout local site-xsi-agent-tools ; tree c8d15471… = tree renvoyé par l'API publique. `quality_gate.py --print-content-sha --commit eff6fedf…` = **a2b189ecfe62d3eabd08b7545637b6b62b1a327e**. `git diff 704afbe eff6fedf` : glama.json uniquement (site inchangé). claim_guard sur l'arbre : PASS 0 violation (50 fichiers, 4 exemptions data). glama.json JSON valide. Pour merger : committer ce fichier dans .quality/ du PR #18 (le gate lira ce content_sha).

## 3. Balayage « aucune trace » depuis 11:04 CET (10:04 UTC)
- Événements publics compte personnel (retiré) (users/compte personnel (retiré)/events/public, orgs/xsi-hq/events) : **1 action après 11:04** — PullRequestEvent opened **xsi-agent-tools#17 « FX-41 … » à 11:04:24 CET** (24 s après l'ordre), PR toujours ouverte sous compte personnel (retiré). Aucune autre action compte personnel (retiré) après 11:04:24. Actions Bxsi-ai : ouverture #18 (11:36:01) et #2 (11:36:04).
- hosts.yml (rédigé) : compte actif **Bxsi-ai** ; entrée **compte personnel (retiré) avec jeton encore sur disque** (inactif).
- git config global : xsi <bilal@xsi-ai.com>, helper gh. **Clones locaux encore à identité/remote compte personnel (retiré)** : /tmp/vgx18/{mcphq,tb,xsi-agent-tools,google-ads-transparency-mcp} (user.name compte personnel (retiré)), /tmp/compte personnel (retiré)-github-io, /tmp/xsi-hq-dot-github (user.name compte personnel (retiré)), /tmp/gh-audit/* (remote compte personnel (retiré)/…) — l'affirmation « clones compte personnel (retiré) supprimés » est incomplète (seuls ceux listés dans EXECUTION §5 l'ont été). Risque : un commit depuis ces clones serait signé compte personnel (retiré).
- Org : compte personnel (retiré) toujours **admin** actif de xsi-hq (proofs/membership_compte personnel (retiré).json ; non retiré par décision CEO).

## 4. Traces live
| Trace | Statut | Classement |
|---|---|---|
| tools.xsi-ai.com/glama.json « compte personnel (retiré) » | live | corrigée par #18 au merge (en scope) |
| google-ads-transparency-mcp main glama.json | live (raw) | corrigée par #2 au merge (en scope) |
| GATC .github/RELEASE-v2.1.14.md, workflows/REPO-COPY-PLAN.md | dans le tree ac46344 | historique, accepté (liste CTO) |
| Site live (32 URL, sitemap complet, llms*, server.json, mcp.json, api-catalog, openapi.json) | 0 occurrence hors glama.json | OK |
| Apify Store, 4 Actors publics (API publique) | 0 occurrence | OK |
| Registre MCP io.github.compte personnel (retiré)/google-ads-transparency 1.0.0, 1.1.0, 2.1.0 | deprecated | accepté (liste CTO) ; entrées xsi-hq 0 occurrence |
| Glama page auteur @compte personnel (retiré) | 200 | accepté (liste CTO) |
| compte personnel (retiré).github.io | 200, noindex + redirection vers tools.xsi-ai.com | accepté (liste CTO) |
| **xsi-agent-tools#17 (compte personnel (retiré), 11:04:24)** | ouverte | **absente de la liste CTO** — à fermer et rouvrir depuis Bxsi-ai (décision Dalton) |
| **Issues TensorBlock/awesome-mcp-servers #7547, #7549** (compte personnel (retiré), 11:01) ; PR TensorBlock #7416 et mcpHQ #1140 (30/11) | publiques | **absentes de la liste** (citées seulement dans EXECUTION) — accepter ou reprendre |
| **Forks compte personnel (retiré)/awesome-mcp-servers, mcphq-awesome-mcp-servers, tensorblock-awesome-mcp-servers** | publics | **absents de la liste** |
| compte personnel (retiré) admin de l'org xsi-hq ; jeton compte personnel (retiré) dans hosts.yml | — | **absents de la liste** (connus dans EXECUTION) — logout + retrait à décider par Bilal |
| Historique git (committer compte personnel (retiré), ex. 704afbe/ee2a01e 11:00:22) | public | accepté (CEO) |

## 5. Patch Growth (apify-actors/commercial/)
- proofs/commercial-public-bxsi-ai.patch : 15 fichiers ; 13 présents et patchés (0 « compte personnel (retiré) »), 2 supprimés avec le clone obsolète (github-repo/glama.json, server.json). commercial/ n'est pas un dépôt git → rien poussé ; publication externe des brouillons non vérifiée.
- claim_guard sur les 13 fichiers : **FAIL 48 violations** (moteurs non prouvés Perplexity/Gemini/Claude dans 5 fichiers) ; **0 violation sur les lignes ajoutées par le patch** → préexistantes, non introduites par FX-43, mais ces 5 fichiers ne sont pas publiables en l'état.
- Réserve : geo/directories-drafts.md réécrit des constats datés (fork « Bxsi-ai/awesome-mcp-servers » : github.com/Bxsi-ai/awesome-mcp-servers = 404). Ne pas réécrire un constat historique ; corriger ou dater.

## 6. Note
Le CEO a annoncé le compte « xsi-hq-bot » ; le compte réel est **Bxsi-ai** (id 363481377, créé 01/12/2026 10:09:31 UTC = 11:09:31 CET).

## Décision
PR #18 **PASS** (content_sha a2b189ec…) et PR #2 **PASS** : changement exact, 0 compte personnel (retiré). Migration **non terminée** : PR #17 ouverte par compte personnel (retiré) 24 s après l'ordre (à signaler à Dalton), liste des traces du CTO incomplète (ci-dessus), jeton et clones compte personnel (retiré) encore sur la box.
- Note (01/12 11:48) : le compte GitHub xsi est Bxsi-ai (xsi-ai déjà pris). « xsi-hq-bot » n était qu une hypothèse du CEO, correction confirmée par Dalton.


Annotation Quality, 05/12/2026 (Europe/Brussels). Empreinte d'origine du fichier (sha256) : `5d2785e1d1dabd59e97412fb0b16e7e1956a8cc3f7ff0338b6c6cb0f7c4d1d40`. Motif : décision Opérations 05/12, compte personnel retiré. Jugement inchangé.
