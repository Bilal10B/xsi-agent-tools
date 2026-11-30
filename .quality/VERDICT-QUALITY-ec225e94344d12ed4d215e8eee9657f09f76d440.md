# VERDICT QUALITY — QX9-DRAFT-LOCK (re-verdict après rebase)

content_sha: ec225e94344d12ed4d215e8eee9657f09f76d440
verdict: PASS

- Commit : 158ea59f604104a58fd24066afc05326441b39c3 (branche locale draft-pr-lock, parent origin/main ab6a3dc2569806ee1a3a6a70e1c8059ca06ef1c3), worktree /tmp/draft-pr-lock.
- Auditeur : Head of Quality & Release, 30/11/2026 11:57 (Europe/Brussels). Lecture seule, 0 run, 0 push. Aucun verdict ajouté au commit.

## Contrôles exécutés
1. CONTENT_SHA recalculé via scripts/quality_gate.py content_tree_sha(HEAD) et --print-content-sha : ec225e94344d12ed4d215e8eee9657f09f76d440, identique à l'annonce du CTO.
2. Diff vs ab6a3dc : 2 fichiers seulement (.github/workflows/deploy-pages.yml +5, scripts/tests/test_deploy_pages_workflow.py +110), +115 lignes. Identique au fichier CTO qx9-draft-pr-lock-after-rebase.diff (sha256 8241d533405c9eacf27d82e15e53f851f59105114d3ec432a4a88d47810c09d4).
3. Ce sont les 2 mêmes fichiers que la version déjà approuvée (CONTENT_SHA 4dedb79b, commit d7174b5aa181837b3b5d424ce2a78bd9df480aee). Les blobs sont identiques (deploy-pages.yml d22288fd, test 34741a7d) : rebase propre, pas de changement de contenu.
4. Workflow : pull_request.types = [opened, synchronize, reopened, ready_for_review] ; job quality : if: event != pull_request || draft == false.
5. Les jobs build et deploy gardent needs: quality. Une PR, draft ou non, ne peut donc jamais déployer.
6. Tests : python3 -m unittest discover -s /tmp/draft-pr-lock/scripts/tests -p 'test_deploy_pages_workflow.py' → 5/5 OK.
7. claim_guard sur le périmètre hors .quality/ : PASS, 0 violation, 52 fichiers, 4 exemptions (marqueur research). Sur le worktree brut : 5 « violations », toutes dans .quality/ (citations de verdicts historiques), dossier exclu du CONTENT_SHA et du périmètre du gate.

## Réserves non bloquantes
- R1 : quand un job requis est sauté, GitHub le compte comme un succès. Sur une PR en draft, le sha de tête porte donc un « Quality gate » vert. Un draft ne peut pas être mergé, et ready_for_review relance le job. Il reste une courte fenêtre de course entre le passage en Ready et l'apparition du check pending (risque signalé par le CTO).
  Mitigation recommandée : pas de merge manuel avant que le check pending soit visible ; auto-merge interdit. Prochain ticket possible : ajouter une étape qui échoue si github.event.pull_request.draft == true, au lieu d'un if au niveau du job.
- R2 : workflow_dispatch reste ouvert à toutes les refs pour le job quality. Le deploy est limité à main, donc pas d'impact.
