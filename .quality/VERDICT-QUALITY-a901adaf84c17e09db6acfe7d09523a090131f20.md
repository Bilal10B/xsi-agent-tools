- content_sha: a901adaf84c17e09db6acfe7d09523a090131f20
- verdict: PASS

# Gate Quality (lecture seule, indépendant) — liens de paiement Polar, tools.xsi-ai.com

- Date : 2026-12-04, tests de 16:36 à 16:43 (Europe/Brussels, CET)
- Dépôt : /workspace/xsi-hq/site-xsi-agent-tools
- Branche : origin/dev/g1-polar-payment-links
- Commit jugé : 8fa365a205ac761582f4a8b9d3dc7a60ab0288a2 (parent unique 213205ddd799a4ea22c17f9d7442a80979a3087a = origin/main)
- Contenu recalculé (quality_gate.content_tree_sha et recalcul python indépendant, sans écriture git) : a901adaf84c17e09db6acfe7d09523a090131f20 (identique à l'annonce)
- Score : 100/100
- Ce verdict ne vaut que pour ce SHA de contenu ; toute modification l'invalide.

## Statut du verdict vis-à-vis de quality_gate.py
Ce fichier est produit dans review/ et N'EST PAS dans le commit. quality_gate.py renvoie donc toujours `status: ABSENT` pour 8fa365a (preuve : preuves/02-content-sha-et-quality-gate.txt). Un PASS de contenu n'autorise ni push sur main, ni déploiement, ni publication. La publication publique demande Quality, puis Dalton, puis Bilal.

## Grille (écrite avant les tests : GRILLE-100.md, 16:37)
| Ligne | Points | Obtenu | Preuve |
|---|---|---|---|
| F1 identité commit/parent/branche + CONTENT_SHA | 8 | 8 | preuves/01, preuves/02 |
| F2 comptages pages | 8 | 8 | preuves/06 |
| F3 deux checkouts (HTTP, test mode, indisponible, produit, prix, récurrence) | 14 | 14 | preuves/08 + html masqués |
| C1 périmètre du diff, server.json/mcp.json inchangés, diff = paquet | 8 | 8 | preuves/03 |
| C2 reste des lignes identique, phrase « Pay per result » intacte | 12 | 12 | preuves/04, preuves/05 |
| E1 pas de promesse contraire au tarif réel, 0 achat | 15 | 15 | preuves/07, preuves/08 |
| S1 href exacts, 0 javascript:, pas d'autre produit | 8 | 8 | preuves/06, preuves/08, captures/dom-liens.json |
| S2 0 token / 0 nom d'ancien compte / 0 adresse privée dans le diff | 7 | 7 | preuves/10 |
| P1 réponse checkouts mesurée, 0 coût | 10 | 10 | preuves/08 (0,84 s et 0,93 s) |
| D1 HTML <a> fermées | 5 | 5 | preuves/06 |
| D2 captures desktop + mobile | 5 | 5 | captures/ |
Points perdus : aucun.

## Résultats
### Diff
- 2 fichiers : api/index.html, pricing.html ; +1/−1 chacun (pages minifiées sur une ligne). server.json et .well-known/mcp.json : 0 ligne de diff. scripts/ et .github/ : 0 fichier.
- sha256 du git diff parent→commit = 52c305d7b2979a62bcdc56e0b6129a0ec4972929847f07c7c09093687b617c1b, `cmp` identique à site-polar-liens-paiement.diff du paquet. sha256 PAQUET.md = f32cc394d24ab70f7570c86fd9152d39b4dd20af9b6728bea38a9d8e5824911e (conforme).
- Diff par jetons (preuves/04) : seules les 4 phrases Polar changent (pricing 3, api 1). Reconstruction exacte (preuves/05) : parent, avec les 2 variantes de l'ancienne phrase remplacées par la nouvelle, est identique octet pour octet au commit (pricing : 2 + 1 variantes ; api : 1). La phrase « Pay per result: Apify tools remain billed per result by Apify; volume discount tiers require a paid Apify plan. » et « Every tool is billed by Apify per event ... at the price of your Apify plan. » et « Prices: Apify Free plan, read from the public Apify Store. » restent intactes.

### Comptages (git archive, recomptés)
| | « no payment link » | « in preparation via Polar » | buy.polar.sh | FHB5 (Audit) | dvRJ (Veille) |
|---|---|---|---|---|---|
| commit pricing.html | 0 | 0 | 6 | 3 | 3 |
| commit api/index.html | 0 | 0 | 2 | 1 | 1 |
| parent pricing.html | 3 | 3 | 0 | 0 | 0 |
| parent api/index.html | 1 | 1 | 0 | 0 | 0 |
- buy.polar.sh n'apparaît dans aucun autre fichier de l'arbre.
- Écart non bloquant avec la déclaration : sur tout l'arbre du commit il reste 2 « no payment link » et 2 « in preparation via Polar », toutes dans .quality/VERDICT-QUALITY-2cee1b839c9dd9ac216b63b1c1ebb8601af754bf.md (ancien verdict qui cite l'ancienne phrase). .quality/ est exclu du CONTENT_SHA et du site publié (deploy-pages.yml `--exclude '.quality/'`, live 404). 0 page publiable concernée.

### Checkouts Polar (curl GET, aucun formulaire, aucune carte, aucun achat)
| | Audit | Veille |
|---|---|---|
| Relu à | 2026-12-04 16:38:03 CET | 2026-12-04 16:38:04 CET |
| HTTP | 307 → 200 (polar.sh/checkout/…) | 307 → 200 |
| « test mode » / sandbox | 0 / 0 | 0 / 0 |
| « Payments are currently unavailable » | 0 | 0 |
| payment_ready / environment | true / livemode | true / livemode |
| Produit (title + json) | Audit Transparence Google | Veille Transparence Google |
| Prix | 4900 eur fixed, total €49 TTC (net 40,50, TVA incluse 8,50) | 4900 eur fixed, total €49 / mo TTC (net 40,50, TVA incluse 8,50) |
| Récurrence | is_recurring false, recurring_interval null, « This is a one-time charge » | is_recurring true, recurring_interval month, « €49 / mo » |
| Bouton | Pay now | Subscribe now |
| Essai / remise | trial null, discount 0 | trial null, discount 0 |
Le prix est présent dans le HTML rendu côté serveur (pas seulement en JS). Les libellés « €49 one-off » et « €49/month » correspondent aux checkouts.
Note : chaque GET sur buy.polar.sh ouvre côté Polar une session de checkout `open` non payée (2 sessions créées par ce gate). « Account approved » côté tableau de bord Polar : non vérifiable sans connexion, non relu ; payment_ready true + livemode observés.

### Liens et HTML
- 8 href exacts `https://buy.polar.sh/polar_cl_FHB5xYn074gihP5znxAVgUyknEuSp5vNc9O893L9xV8` (Audit) et `https://buy.polar.sh/polar_cl_dvRJj7U79mtcyLmHx1ym51onWUavPzV2P6V3v4KR1BF` (Veille), chaque libellé pointe sur son produit. 0 javascript:, 0 attribut target/rel (ouverture dans le même onglet, comme les autres liens). Seul hôte nouveau : buy.polar.sh. Redirection unique vers polar.sh/checkout du même produit.
- `<a` / `</a>` : pricing 38/38 (parent 32/32), api 48/48 (parent 46/46). Nombre de `<script` et de gestionnaires on* inchangé.

### Sécurité
- Lignes ajoutées : 0 motif token/secret/clé ; 0 adresse postale ; 0 fragment d'identité git introduit (31 fragments d'identités git testés, comptage seulement, aucun nom écrit).
- claim_guard (script du commit) sur les 2 fichiers : PASS 0 violation (commit et parent). Sur l'arbre complet : FAIL 10 violations, uniquement dans 5 anciens .quality/ et identique au parent : préexistant, hors diff.
- Tests scripts/tests : 62 lancés, 61 OK, 1 erreur d'environnement (test favicon qui appelle git diff dans la copie /tmp non versionnée). Équivalent exécuté sur le dépôt : favicons/logo/og inchangés vs origin/main. Le diff ne touche pas scripts/.

### Live (lecture seule, 16:39)
- https://tools.xsi-ai.com/pricing.html 200 : 3 « no payment link », 0 buy.polar.sh ; https://tools.xsi-ai.com/api/ 200 : 1 et 0. Les deux sont identiques octet pour octet au parent 213205d : main n'a pas bougé, le changement n'est pas en ligne.

### Visuels
Chrome headless (CDP, sans navigateur interactif) sur les fichiers extraits : desktop 1440 px et mobile 390 px @2x, pages complètes et zooms sur les liens (captures/). Tous les liens Polar sont visibles, aucun débordement horizontal (scrollWidth = clientWidth). Polices et ressources distantes possiblement absentes en file://.

## Observations non bloquantes (tickets à l'auteur, pas de points perdus)
1. Le pied de page des deux fichiers dit déjà « Every xsi tool ... charges only for results (errors are free, no start fee) ». Il voisine maintenant avec une offre à €49/mois. Ce n'est pas une contradiction littérale, car Audit et Veille sont des offres et non des tools Apify, mais la formulation peut prêter à confusion. Je propose de préciser « Every xsi Apify tool » lors d'un prochain diff.
2. Les liens du pied de page ne sont pas soulignés (blanc sur fond sombre, même style que les autres liens du footer, préexistant). Seule la couleur les distingue du texte.
3. La déclaration du CEO/paquet indiquant « 0 sur tout l'arbre » est inexacte, à cause des 2 occurrences dans un ancien .quality/ non publié (voir plus haut).
4. Les prix sont TTC (TVA incluse pour un particulier BE). Un client professionnel avec numéro de TVA peut voir un autre total ; cela ne contredit pas le libellé €49.
5. Le statut « Account approved » du compte Polar n'a pas été relu, faute de session.

## Hors périmètre (non jugé)
« No xsi subscription » sur l'accueil, server.json, .well-known/mcp.json ; « Aucun abonnement xsi » sur google-ads-transparency-mcp/fr.html ; branche 90180da ; mentions légales.

## Conformité du gate
Clone partagé non modifié (HEAD 90180da, même branche, mêmes untracked). Extraction par git archive dans /tmp/quality-polar-links-UWEN (mktemp). Rien commité, rien poussé, rien mergé, rien déployé, aucun message envoyé, aucun achat.
