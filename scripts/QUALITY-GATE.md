# Verrou Quality pour tools.xsi-ai.com

## Pourquoi un workflow Actions

Un check CI seul n'empêche pas GitHub Pages de publier en mode branche
(`build_type: legacy`, source `main /`). Le vrai verrou est un déploiement
Pages **par ce workflow**, dont les jobs `build` et `deploy` ont
`needs: quality`. Tant que le dépôt est en mode branche, un `git push`
sur `main` publie encore tout de suite : ne pas merger cette branche ni
basculer Pages avant le PASS Quality du `CONTENT_SHA` de `gate-lock`.

## Procédure Quality

1. Growth (ou le CTO) calcule le SHA à signer, sans pousser `main` :

       python3 scripts/quality_gate.py --repo . --commit HEAD --print-content-sha

2. Quality audite l'arbre correspondant (pas le SHA du commit de verdict)
   et écrit le fichier au format de `.quality/README.md` :
   - `xsi-hq/review/<ticket>/VERDICT-QUALITY-<CONTENT_SHA>.md`
   - copie identique dans le dépôt : `.quality/VERDICT-QUALITY-<CONTENT_SHA>.md`
3. Ce second fichier est commité (idéalement seul, sur la branche à fusionner).
   Le `CONTENT_SHA` ne change pas.
4. Relancer le gate en local : exit 0 attendu.

       python3 scripts/quality_gate.py --repo . --commit HEAD

## Procédure Growth

- Ne jamais pousser `main` sans le fichier `.quality/` ci-dessus.
- Installer le hook dans chaque clone : `scripts/install-hooks.sh`
  (bloque uniquement les push vers `refs/heads/main`).
- Les branches de travail (`gate-lock`, etc.) peuvent être poussées sans
  verdict ; elles ne sont pas publiées.
- `claim_guard` tourne dans le même gate, sur l'arbre hors `.quality/`,
  `.github/` et `scripts/`.

## Après le premier PASS de cette branche

1. Fusionner `gate-lock` dans `main` (fast-forward possible tant que
   `origin/main` n'a pas bougé) — seulement avec le verdict dans le commit.
2. Basculer Pages : Settings → Pages → Source = GitHub Actions
   (`gh api -X PUT repos/xsi-hq/xsi-agent-tools/pages -f build_type=workflow`).
3. Vérifier `https://tools.xsi-ai.com/` et `/llms.txt` (HTTP 200).
   **Ne jamais repasser Pages en mode branche** (`build_type=legacy`),
   même quelques secondes : ce mode lance le workflow dynamique
   `pages-build-deployment`, qui publie tout le dépôt sauf `.git` et
   `.github`, donc `.quality/` et `scripts/` (incident B18 du 03/12 :
   run 47075899764, commit 1c00fb40). En cas d'échec, corriger par une
   PR sur `main` (revert si besoin) avec verdict Quality PASS, puis
   laisser ce workflow redéployer. L'artefact déployé reste servi tant
   qu'aucun nouveau déploiement ne le remplace.
4. Recommandé : protéger `main` (pas de force-push, statut requis
   « Quality gate »).

## Tests locaux du script

    python3 -m unittest discover -s /workspace/xsi-hq/scripts/tests
    python3 scripts/quality_gate.py --repo . --commit <sha>          # doit échouer sans verdict
    # puis avec un verdict PASS au bon CONTENT_SHA : exit 0

## Comportement PR (FX-41) : pending, pas d'échec de workflow

Sur `pull_request`, une absence de verdict ne doit plus faire échouer le
workflow. Un run Actions en `failure` envoie un mail « PR run failed » à
l'utilisateur qui l'a déclenché (souvent Bilal10B) :

- https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs
- https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-github-actions-notifications

Le job `Quality gate` sort alors en succès et publie un *commit status*
`quality-verdict` à l'état `pending` (API Statuses, SHA de tête de la PR).
Un statut `pending` ne génère pas ce mail. On n'utilise **pas**
`skipped` ni `neutral` : ces conclusions comptent comme un succès pour
un check requis et laisseraient merger sans PASS :

- https://docs.github.com/en/pull-requests/reference/status-checks
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches

Sur `push` vers `main` et au déploiement, le gate reste strict : pas de
verdict ⇒ exit 1, les jobs `build` et `deploy` ne tournent pas.

Pour que le merge reste bloqué tant que le verdict n'est pas là, le
check requis `quality-verdict` (commit status, n'importe quelle source)
doit être ajouté aux règles de protection de `main`, **en plus** du
check Actions `Quality gate`. Ce changement de protection n'est pas
fait dans ce dépôt : le signaler avant de fusionner, sinon le job
Actions `Quality gate` vert sans verdict affaiblirait le verrou.

Alternative (réglage personnel, pas d'API) : dans le compte Bilal10B,
Notifications → Actions → « Don't notify » ou ne garder que les
échecs. Ne pas le modifier à la place de l'utilisateur.

    python3 scripts/quality_gate.py --repo . --commit HEAD \
      --on-missing pending --report-status --target-sha <pr-head-sha>

