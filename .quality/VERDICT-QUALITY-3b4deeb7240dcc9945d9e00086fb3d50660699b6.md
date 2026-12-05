# VERDICT-QUALITY

- content_sha: 3b4deeb7240dcc9945d9e00086fb3d50660699b6
- verdict: PASS

FX-41 (re-verdict après merge de main), xsi-hq/xsi-agent-tools#20 @ 5cf9a3921b22a3974c56ee61d1bbe5ad5ed66031.
- Quality, 01/12/2026 ~12:05 CET (Europe/Brussels).
- Méthode : clone public HTTPS sans identifiants et API GitHub sans jeton. 0 gh, 0 jeton, 0 commentaire, 0 merge, jamais en tant que compte personnel (retiré).
- Preuves : `qa-3b4deeb7/`.
- Verdict précédent : `VERDICT-QUALITY-b4d20f0c….md` (07d7bf6). Ses contrôles 3 (rejets, fork fail-closed, pas de pull_request_target) restent valables : les 5 fichiers sont inchangés.

## 1. Identités
- Tête 5cf9a39. Parents : 07d7bf6 (ancienne tête #20) et 90b5f546 (main actuel).
- 2 commits (07d7bf6, 5cf9a39) : auteur et committer xsi <bilal@xsi-ai.com>, logins Bxsi-ai/Bxsi-ai. **0 compte personnel (retiré).**
- PR ouverte par Bxsi-ai, non draft, 0 review, 0 commentaire.
- main 90b5f546 = 0f8f837 + 90b5f54 (FX-43), auteur et committer xsi.

## 2. Contenu
- **Diff vs main :** patch-id `12d63bdf5f5651f875073569c86eade219287be1` pour `90b5f546..5cf9a39` comme pour `704afbe..07d7bf6`. Texte du diff identique à l'octet (`cmp`). 5 fichiers, +707/−7.
- **Ce que le merge apporte** (`07d7bf6..5cf9a39`) :
  - `glama.json` (+2/−2) ;
  - `.quality/VERDICT-QUALITY-a2b189ec….md` (verdict FX-43 déjà sur main, +55). Il n'est pas mentionné dans l'annonce (« only glama.json ») ; sans effet.
- **Merge propre :** `git merge-tree --write-tree 07d7bf6 90b5f546` = `beb05b0d…` = tree de 5cf9a39. Aucune résolution manuelle.
- **CONTENT_SHA recalculé** avec le script de la PR et celui de main : 5cf9a39 → `3b4deeb7240dcc9945d9e00086fb3d50660699b6`. Contre-épreuve 07d7bf6 → `b4d20f0c…`.
- **Tests :** 31/31 OK sur 5cf9a39 (`unittest discover -s scripts/tests`).
- **CI run 46631340410** (pull_request, acteur Bxsi-ai) : success.
  - Check-runs : « Quality gate » success (github-actions, app 15368), Build et Deploy skipped.
  - Statut `quality-verdict` : pending, créé par `github-actions[bot]` (id 41898282) à 11:55:13 CET, « Waiting for Quality PASS (.quality/VERDICT-QUALITY-3b4deeb7….md) ».

## 3. Protection prévue : analyse
- **Noms exacts.**
  - Le check-run porte le nom du job : `name: Quality gate`.
  - Le statut est posté avec `--report-status quality-verdict` (`STATUS_CONTEXT_DEFAULT = "quality-verdict"`), sur `pull_request.head.sha`, via `POST /repos/{repo}/statuses/{sha}` avec `GITHUB_TOKEN` (`permissions: statuses: write`).
  - Les contextes à exiger sont donc exactement `Quality gate` et `quality-verdict`.
- **app_id 15368 pour un commit status.**
  - `GET /apps/github-actions` renvoie id 15368.
  - GITHUB_TOKEN est le jeton d'installation de cette app. Le statut existant est créé par `github-actions[bot]`.
  - La doc GitHub (*About protected branches*) dit : « you can select an app that has recently set this check as the expected source… If the status is set by any other person or integration, merging won't be allowed ». Cela vaut pour les statuts comme pour les check-runs.
  - Condition remplie : l'app 15368 a déjà posé `quality-verdict` sur 07d7bf6 et sur 5cf9a39.
  - L'API accepte donc `{"context":"quality-verdict","app_id":15368}`. Un statut posé à la main avec le jeton Bxsi-ai sera refusé (R-B fermé).
- **Lecture publique actuelle de `branches/main`.**
  - `required_status_checks`, `enforcement_level: everyone`, `checks: [{"context":"Quality gate","app_id":15368}]`.
  - `quality-verdict` n'est **pas encore requis**.
  - `strict` et `enforce_admins` ne sont pas lisibles sans jeton. Après application, Quality relira `branches/main` (public) pour constater `quality-verdict` / 15368.
- **Deadlock : aucun** dans l'ordre prévu.
  - #20 reçoit le statut à chaque synchronize.
  - Draft : « Quality gate » est skipped (compte comme succès), mais `quality-verdict` n'est jamais posté, donc la PR est bloquée. C'est fail-closed, et ready_for_review relance.
  - Les branches basées sur un ancien main (R-1) attendent indéfiniment le statut jusqu'à ce qu'elles mergent main, puisque leur workflow ne le poste pas. C'est un blocage temporaire, pas un deadlock.
  - Avec `strict`, chaque avancée de main impose une mise à jour de la PR, donc un nouveau CONTENT_SHA et un nouveau verdict. C'est le cas présent ; coût opérationnel attendu.
- **Bypass.**
  - Fork : jeton en lecture seule, échec du POST, exit 2 (fail-closed).
  - Push direct sur main : bloqué par les checks requis + enforce_admins (à confirmer après application).
  - Pas de `pull_request_target`.
  - `publish-mcp.yml` déclare des permissions par job sans `statuses`.

## Réserves sur la protection (non bloquantes pour le contenu)
- **P1 (= R-A, élargi).** L'épinglage à 15368 n'empêche pas un workflow écrit par un compte en écriture de poster `quality-verdict=success` avec son GITHUB_TOKEN : c'est la même app. Deux cas :
  - une PR qui modifie `.github/` ou `scripts/` ;
  - **une branche quelconque poussée avec un nouveau workflow** (sur `push`, le workflow de la branche s'exécute et peut viser le SHA d'une autre PR).

  Seuls remèdes :
  - Quality relit tout diff touchant `.github/` ou `scripts/` ;
  - sur un statut success, vérifier que `target_url` pointe vers un run de `deploy-pages.yml` ;
  - à terme, CODEOWNERS + second relecteur, ou un ruleset limitant les workflows.
- **P2.** Appliquer `checks` avec `app_id: 15368` explicite pour les deux contextes. Ne pas omettre `app_id` et ne pas utiliser `contexts` seul. Garder `strict: true` et `enforce_admins: true`.
- **P3.** Ordre de mise en service :
  1. commit de ce verdict dans `.quality/` de #20 ;
  2. vérifier `quality-verdict` success sur la nouvelle tête ;
  3. ajouter `quality-verdict` (15368) aux checks requis ;
  4. merger.

  Merger avant l'étape 3 rouvre la faille du verdict précédent : « Quality gate » passe au vert sans verdict.

## Décision
Contenu FX-41 @ 3b4deeb7… validé : identique au PASS b4d20f0c, merge de main propre. Protection prévue cohérente (noms exacts, app 15368 applicable aux statuts GITHUB_TOKEN, pas de deadlock). Le merge reste conditionné à P2/P3 ; P1 est un risque résiduel documenté.


Annotation Quality, 05/12/2026 (Europe/Brussels). Empreinte d'origine du fichier (sha256) : `030ec079ee82d51150e680ff82b385093df2e2abf3cda2f6b4f46b529975b634`. Motif : décision Opérations 05/12, compte personnel retiré. Jugement inchangé.
