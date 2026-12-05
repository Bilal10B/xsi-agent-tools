# Verdict Quality — QX-43 libellé About du site (xsi-hq/xsi-agent-tools)

- content_sha: 2e2d6ce572852bbc2115fcd0dc5264e2939fb9ec
- ticket: QX-43 (H1, nav, pied, fil d'Ariane et BreadcrumbList ListItem « About XSI-Ai »)
- verdict: PASS
- score: 88/90 (performance et coût hors champ)

Revue : Quality, 05/12/2026 vers 08:56 (Europe/Brussels). Preuves brutes : preuves-quality/ (00 à 21, SHA256SUMS.txt). Worktree détaché neuf : /workspace/xsi-hq/wt/site-about-marque-qx. Les checkouts existants n'ont pas été déplacés (`site-xsi-agent-tools` = `dbec441` ; `wt-site-about-marque` était déjà sur `69f10f5` à mon arrivée, non modifié). 0 $ Apify. Ce PASS n'autorise ni merge ni publication.

## Objet
- Branche `dev/site-about-marque`, tip `69f10f5cb18afdb54ca464c466549b3c556e5268` (ls-remote conforme, 00).
- Parent `8143008320c8ef6f7cc2853078b7cf6bb30f989d` = `origin/main` (merge de la PR #33, QX-42).
- Auteur : `xsi <bilal@xsi-ai.com>` (conforme), 05/12/2026 08:52:46 +0100.
- CONTENT_SHA recalculé : `2e2d6ce572852bbc2115fcd0dc5264e2939fb9ec` (conforme, 01).
- quality_gate local : `STATUS ABSENT` (attendu, 02).
- Calcul du CONTENT_SHA : arbre Git après suppression de `.quality/`. Un commit de verdict seul ne change pas ce SHA.

## Contrôles
1. Identité (ls-remote, parent = origin/main après PR #33, auteur, CONTENT_SHA, gate ABSENT) : conforme (00, 01, 02). OK
2. Diff `8143008..69f10f5` : exactement 21 fichiers, +29/−22 (04, 05, 06). `server.json` inchangé (blob `c95cb0d1…`, 07). OK
3. CHANGELOG : une seule entrée ajoutée en tête, « 2026-12-05 — QX-43 » ; historique depuis l'entrée QX-42 r2 identique à `8143008` (08, 10). OK
4. Génération depuis `catalog.yaml` (`marque.libelle_a_propos` = « About XSI-Ai »), pas de retouche à la main :
   - Régénération sur une copie de HEAD, `XSI_LEDGER_WRITE=0` : identique à l'octet (12). OK
   - Régénération depuis `8143008` : identique au HEAD commité, seul `CHANGELOG.md` diffère (13). Les 20 HTML du diff sont la sortie du générateur. OK
5. Inventaire (fichiers cachés et 404 inclus) : 0 « About xsi » en H1, libellé de lien `</a>`, fil d'Ariane `</li>` ou `BreadcrumbList` `ListItem.name` (11). Toutes les pages avec pied de site ont le lien « About XSI-Ai » (href inchangés, 42 ancres, 0 href ajouté ou retiré, 14). Les pages sans ce lien (redirections, landing MCP, fichier de vérif. Google) n'avaient pas non plus « About xsi » et n'ont pas le chrome du site. Graphie exacte « XSI-Ai », 0 variante (14). OK
   Occurrences restantes de « About xsi », classées :
   - `about.html` meta/og/twitter description « About xsi, the publisher… » : hors périmètre déclaré.
   - `CHANGELOG.md` : mentions descriptives des correctifs : hors titres/libellés.
   - `Organization.name` = « xsi » (16 pages) : hors périmètre déclaré, inchangé.
   - Libellé court de nav « About » (sans « xsi ») : ce n'est pas le libellé « About xsi » visé ; inchangé, non bloquant.
6. Titres du QX-42 r3 (`<title>`, og:title, og:site_name, twitter:title) : inchangés sur 26/26 pages HTML (14). OK
7. JSON-LD : 55/55 blocs valides (14). OK
8. `git ls-tree -r` : 0 `.pyc`, 0 `__pycache__`, 0 `.pytest_cache`, pas d'autres artefacts du type `.DS_Store` / `node_modules` / `.env` / `*.log` (09). OK
9. `test_site_about_label_from_catalog` rouge sur une copie de `8143008` (16). `XSI_LIVE=1 pytest test_vitrines.py` sur `69f10f5` : 31 passed (17). Tests du dépôt : 62 passed (18). `claim_guard` : 0 violation / 42 fichiers, 4 exemptions (19). OK
10. Preuves `preuves/SHA256SUMS.txt` d'Opérations : sha256 `e1127b89f7899830a2ba2cad76d3cef4abbc650255cb8c15099b8814a6e3e79b` (conforme). `sha256sum -c` : 6/6 OK (03).
11. Après les tests, des `.pyc` et un `.pytest_cache` ont été recréés sur le disque ; `git status` reste propre, ignorés par `.gitignore` (20). OK

## Limites déjà classées (hors périmètre, non cassées)
- Écart de `title` entre `server.json` et `.well-known/mcp.json` : limite déclarée au QX-42, `server.json` non modifié ici.
- Descriptions « About xsi, the publisher… », « xsi tools » dans le corps, titres « Connect xsi/… ».

## Portée du verdict
PASS, 88/90, valable uniquement pour ce CONTENT_SHA. Ce verdict n'autorise ni merge ni publication ; il doit être commité à l'identique dans `.quality/` pour que le gate passe. Toute modification hors `.quality/` invalide ce PASS.
