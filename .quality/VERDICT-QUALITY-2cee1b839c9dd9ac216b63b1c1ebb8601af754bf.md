- content_sha: 2cee1b839c9dd9ac216b63b1c1ebb8601af754bf
- verdict: PASS

# Gate pricing sur main (branche dev) — api/index.html et pricing.html

Date : 04/12/2026 09:35 (Europe/Brussels). Auditeur : Quality & Release (indépendant de l'auteur du paquet). Lecture seule : 0 modification de code, 0 commit, 0 push, 0 merge, 0 déploiement, 0 `gh`, 0 git authentifié, 0 contact. Branche et HEAD du clone site, au début et à la fin : `main` / `1c00fb403841a8570686a16a7829b80f3f854f9c` (inchangés ; seuls untracked : `scripts/__pycache__/`, `scripts/tests/__pycache__/`).

## Objet exact
- Dépôt : xsi-hq/xsi-agent-tools (clone /workspace/xsi-hq/site-xsi-agent-tools)
- Branche : dev/g1-pricing-on-main ; local = origin = 596039818c3368546c25508bd4480a7cfddaffab
- Commit git : 596039818c3368546c25508bd4480a7cfddaffab ; parent unique 84671bb1582a484410c2644a464f43ddcc0b9949 = origin/main (merge PR #26, B18)
- Arbre git : 282434b43c68e3233e3c848488b4deb3b5f30e0d
- Arbre hors .quality/ recalculé avec `quality_gate.content_tree_sha` et `--print-content-sha` : 2cee1b839c9dd9ac216b63b1c1ebb8601af754bf (égal à l'annonce du paquet ; la même fonction rend 79e592af17216e0abbb378066d57d8dee78fa5a7 pour 76693c5).
- Ce verdict vaut pour ce CONTENT_SHA seulement. Le PASS 79e592af (commit 76693c5, base 1c00fb4) ne couvrait pas cet arbre ; il est ici repris par comparaison d'octets, pas par confiance.
- Extractions `git archive` de 596039818, 84671bb et 76693c5 dans un dossier temporaire /tmp/quality-pricing-on-main-*, supprimé en fin de run.

## Grille 100 (écrite avant les tests)
Fonctionnel 30 (texte exact, rien de faux promis, périmètre du diff) ; contrat 20 (identité d'octets avec le texte déjà validé, pas de hausse de prix, UNVERIFIED conservé, badge GEO intact) ; erreurs 15 (aucune régression, B18 intact, gate fail-closed) ; sécurité 15 (arbre publié sans .quality/ ni scripts/, nom de l'ancien compte personnel absent, workflow et déclencheurs inchangés) ; performance/coût 10 ; documentation/visuels 10. Changement de texte statique : pas de run, pas de capture inventée. Un point perdu cite sa preuve.

Score : 100/100. 0 point perdu.

## Preuves (dossier preuves/, sha256 dans SHA256SUMS)
- Diff parent → commit (04-diff-parent-commit.txt) : 2 fichiers, 2 insertions, 2 suppressions : api/index.html, pricing.html. `git diff --name-only 84671bb 59603981 -- .github scripts .quality` : vide.
- Identité (05-identite-fichiers-et-workflow.txt) : api/index.html sha256 7ee9901d748cc7d6a13508b2e940ce5ee63e366e69e0ff15df9cb4f74fce9a77 et pricing.html sha256 aed30b6430a38e3e81714ebc4d84d7014c0472c703c9cd7102e077a9f43a8e96 : byte-identiques à ceux de 76693c5 (cmp). `diff -rq` avec le parent 84671bb : seuls ces 2 fichiers diffèrent. Donc le texte validé sur 79e592af est le même, octet pour octet : pied légal (api et pricing), en-tête de pricing.html, lede de pricing.html.
- Texte, relu dans les 2 fichiers du commit :
  - Pied et en-tête : « Pay per result: Apify tools remain billed per result by Apify; volume discount tiers require a paid Apify plan. An xsi monitoring and audit offer is in preparation via Polar; there is no payment link until the Polar checkout is live. » (le pied garde ensuite « Prices: Apify Free plan, read from the public Apify Store. »)
  - Lede : « Every tool is billed by Apify per event (per ad, domain, site or prompt check), at the price of your Apify plan. An xsi monitoring and audit offer is in preparation via Polar (merchant of record); no payment link is published until the Polar checkout is live. »
  - Factuel : aucune promesse de paiement, de date ni de prix ; 0 lien de paiement ou Polar ajouté (liste des href identique au parent ; 0 occurrence de polar.sh, buy.polar, checkout/ dans les 2 pages) ; aucun montant par événement touché.
- « No xsi subscription » : 0 dans api/index.html, 0 dans pricing.html.
- UNVERIFIED : api/index.html garde 3 occurrences (parent 3), « 13/12/2026 » 6 occurrences (parent 6). Hors périmètre, conservé.
- Badge GEO Tool Index : tools/ai-visibility-tracker.html byte-identique au parent, 2 occurrences conservées. Non revert.
- Nom de l'ancien compte personnel : 0 dans les 2 fichiers et 0 dans les 71 fichiers de l'arbre publié simulé.
- Workflow B18 (05) : .github/workflows/deploy-pages.yml byte-identique au parent. Étape « Stage published tree » : exclusions `.git/`, `.github/`, `.quality/`, `scripts/`, `_site/` (lignes 87 à 91) ; étape « Verify published tree (fail-closed, B18) » conservée (ligne 93). Déclencheurs : push sur main et gate-lock, pull_request vers main, workflow_dispatch ; build et deploy exigent `github.ref == refs/heads/main`. Un push de dev/g1-pricing-on-main ne déclenche aucun déploiement ; une PR vers main ne lance que le job quality.
- Arbre publié simulé (06-arbre-publie-simule.txt, mêmes exclusions que le workflow, par tar) : 71 fichiers ; .git, .github, .quality et scripts absents ; claim_guard PASS, 0 violation dans 39 fichiers (4 exemptions de données, fichier research inchangé) ; sur les 2 pages seules : PASS, 0 violation.
- quality_gate sur ce commit, sans verdict (02-quality-gate-commit-sans-verdict.txt) : STATUS ABSENT, exit 1, verdict `.quality/VERDICT-QUALITY-2cee1b839c9dd9ac216b63b1c1ebb8601af754bf.md` introuvable dans le commit. Attendu : le fichier n'existe pas encore dans le commit.
- Fuite live (08 et 09, lectures HTTP publiques GET, 04/12 vers 09:25 à 09:30 Europe/Brussels) : les 52 chemins .quality/ et scripts/ de la liste leak-paths-1c00fb4.txt répondent 404 (52/52) ; /, /llms.txt, /pricing.html, /api/ et /tools/ai-visibility-tracker.html répondent 200 ; last-modified de pricing.html : 04/12 08:09:17 GMT (09:09 Europe/Brussels), soit le déploiement du merge PR #26 (84671bb). Le site live sert donc encore l'ancien pied, ce qui est attendu : cette branche n'est pas mergée. Constat cohérent avec PREUVE-ET-BLOCAGE.md.
- Ce que disaient les fichiers de la fuite : 9 des 53 fichiers de .quality/ et scripts/ de cet arbre citent le nom de l'ancien compte personnel. Ils ne sont plus servis par le site. Ils restent dans le dépôt public et son historique : réécriture d'historique ou dépublication = décision de Bilal, hors de ce gate.

## Observations (non bloquantes)
- O1 — Occurrences restantes de « No xsi subscription » (07-residuel-no-xsi-subscription.txt) : 35 fichiers de l'arbre publié, 47 lignes, 56 occurrences ; liste identique à celle du paquet et à O1 du verdict 79e592af (parent 84671bb : 37 fichiers, les 2 pages en moins). CHANGELOG.md y figure : fichier publié (non exclu par B18), 7 entrées d'historique. Aujourd'hui la formule reste littéralement vraie (aucune offre xsi live) : c'est un message incohérent, pas une fausse promesse du brouillon. Bloquant le jour où le checkout Polar est live : lot séparé, mise à jour de la formule approuvée de claim_guard.py, nouveau verdict.
- O2 — Hors arbre publié : 10 fichiers sous .quality/ et scripts/ citent la formule ; non servis.
- O3 — « in preparation » sans date ni entité : acceptable ; ne pas durcir en promesse de lancement avant la fin du KYC Polar (HQ-2 non fait au dernier STATE.md).
- O4 — Le PASS ne vaut ni autorisation de merge ni de déploiement ; décision humaine séparée. Un merge de cette branche sur main déclencherait un déploiement Pages (workflow custom), avec le texte ci-dessus.

## Commit du verdict dans .quality/ : réouvre-t-il la fuite ?
- Non commité ici. Copie préparée, identique à ce fichier : prepared-for-dot-quality/VERDICT-QUALITY-2cee1b839c9dd9ac216b63b1c1ebb8601af754bf.md.
- Essai dans un clone temporaire (jamais poussé) : voir la ligne « Gate local avec copie » ci-dessous.
- Analyse : .quality/ est exclu de l'artefact (rsync `--exclude '.quality/'`) et l'étape B18 échoue si le dossier est présent dans l'artefact. Ajouter ce seul fichier ne change ni le CONTENT_SHA ni l'arbre publié, et un push sur dev/* ne déclenche aucun workflow de déploiement. Un commit local ou poussé sur dev/g1-pricing-on-main ne rouvre donc pas la fuite Pages. Condition : le fichier ne doit contenir ni le nom de l'ancien compte personnel, ni adresse privée (vrai ici). Il sera visible dans le dépôt public (comme les autres .quality/).
- Gate local avec copie (clone temporaire, détaché sur 596039818, copie ajoutée et commitée dans ce clone seulement, jamais poussée ; 10-gate-local-avec-copie-clone-temporaire.txt) : exit 0, STATUS PASS, CONTENT_SHA inchangé 2cee1b839c9dd9ac216b63b1c1ebb8601af754bf, CLAIM_GUARD PASS ; arbre publié simulé identique avant et après l'ajout du verdict (71 fichiers, .quality et scripts absents). Dans la branche dev réelle : copie PAS commitée (seulement préparée).

## Reproduction
- python3 scripts/quality_gate.py --repo . --commit 596039818c3368546c25508bd4480a7cfddaffab --print-content-sha  → 2cee1b839c9dd9ac216b63b1c1ebb8601af754bf
- cmp <(git show 59603981:api/index.html) <(git show 76693c5:api/index.html) ; idem pricing.html  → identiques
- git diff --name-only 84671bb 59603981 -- .github scripts .quality  → vide
- tar avec les 5 exclusions du workflow, puis find : 71 fichiers, .quality et scripts absents
