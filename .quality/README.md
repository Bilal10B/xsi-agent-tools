# Verdicts Quality pour tools.xsi-ai.com

Ce dossier est lu par `scripts/quality_gate.py` (CI Actions et hook pre-push).
GitHub CI ne voit pas `/workspace/xsi-hq`. La source de vérité Quality reste
`xsi-hq/review/<ticket>/VERDICT-QUALITY-<CONTENT_SHA>.md` : une copie identique
doit être commitée ici pour ouvrir un push sur `main`.

## Règle du SHA (arbre de contenu)

Le SHA contrôlé n'est **pas** le SHA du commit Git (ajouter ce verdict
créerait un nouveau commit et invaliderait le nom du fichier). C'est le SHA
de l'arbre Git du commit **hors** `.quality/` :

    python3 scripts/quality_gate.py --repo . --commit HEAD --print-content-sha

Propriété : un commit qui ne touche que `.quality/` a le même `CONTENT_SHA`
que son parent.

## Format obligatoire

Fichier : `.quality/VERDICT-QUALITY-<CONTENT_SHA>.md` (40 caractères hex,
minuscules).

```markdown
# VERDICT-QUALITY

- content_sha: <CONTENT_SHA>
- ticket: <ticket>
- verdict: PASS

<justification Quality>
```

`verdict: FAIL` est toujours bloquant. Un fichier au nom d'un autre SHA, ou
sans les deux lignes `content_sha` / `verdict`, est rejeté (fail-closed).

Un PASS présent seulement dans `xsi-hq/review/` ne suffit pas.
