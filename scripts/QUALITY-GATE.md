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
3. Vérifier `https://tools.xsi-ai.com/` et `/llms.txt` (HTTP 200). En cas
   d'échec, restaurer immédiatement le mode branche :

       gh api -X PUT repos/xsi-hq/xsi-agent-tools/pages \
         -f build_type=legacy -f source='{"branch":"main","path":"/"}'

   (adapter la syntaxe `--input` si besoin : l'état « avant » est
   `build_type=legacy`, `source.branch=main`, `source.path=/`.)
4. Recommandé : protéger `main` (pas de force-push, statut requis
   « Quality gate »).

## Tests locaux du script

    python3 -m unittest discover -s /workspace/xsi-hq/scripts/tests
    python3 scripts/quality_gate.py --repo . --commit <sha>          # doit échouer sans verdict
    # puis avec un verdict PASS au bon CONTENT_SHA : exit 0
