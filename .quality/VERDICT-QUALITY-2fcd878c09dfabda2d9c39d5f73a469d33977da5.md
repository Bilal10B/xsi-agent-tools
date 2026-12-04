# Verdict Quality — finitions du site, round 2 (xsi-hq/xsi-agent-tools)

- content_sha: 2fcd878c09dfabda2d9c39d5f73a469d33977da5
- ticket: finitions site (correction de D1 du verdict d32ae965…)
- verdict: PASS

Revue : Quality, 04/12/2026 vers 23:35 (Europe/Brussels). Preuves brutes : preuves-r2/ (01 à 08, SHA256SUMS.txt).

## Objet
- Branche dev/site-finitions, tip d0be4912e6da91e8e1a99015f77c389c946fcb11 (conforme), parent aa01f22, base 0188f60 = origin/main actuel.
- Diff contre origin/main : exactement 3 fichiers, M CHANGELOG.md, M guides/website-screenshot-api-cheap.html, M sitemap.xml ; rien supprimé.
- CONTENT_SHA recalculé : 2fcd878c09dfabda2d9c39d5f73a469d33977da5 (conforme).

## Contrôles
1. pytest XSI_LIVE=1 test_vitrines.py : 27 passed sur le worktree par défaut (HEAD d0be491) et sur un clone jetable /tmp au même commit (06, 07). OK
2. Mutation : lastmod de pricing.html remis à 2026-12-01 dans la copie /tmp, le test échoue (test_sitemap_lastmod_for_changed_pages : ('pricing.html', '2026-12-01') ; test_site_generated_up_to_date échoue aussi) (07). Le test mord. OK
3. gen_vitrines.py --site-repo sur une copie du commit : identique à l'octet (08). OK
4. claim_guard sur le site hors .quality/ : 0 violation dans 57 fichiers (4 exemptions de données dans research/) (05). OK
5. D1 : fichiers servis modifiés par b029ac5..0188f60 et b029ac5..d0be491, hors .quality, scripts et .github : 25 (02). Ils correspondent à 15 URL du sitemap, toutes en 2026-12-04 : /, tools/google-ads-transparency.html, tools/ad-signals-clay.html, tools/ai-visibility-tracker.html, tools/agent-readiness-audit.html, les 4 skills/*/SKILL.md, pricing.html, llms.txt, llms-full.txt, guides/clay-ad-signals-http-api.html, guides/clay-google-ads-transparency-http-api.html, actors.html. Les 10 autres URL ne sont pas modifiées et restent en 2026-11-30 ou 2026-12-01 : 0 lastmod mensonger (03). Compte réel 15 = annoncé. Fermé.
6. Registre /workspace/xsi-hq/vitrines-generees/site-lastmod.json (hors dépôt site) : 25 fichiers = exactement la liste git, 0 écart de date avec le sitemap (04). OK
7. CHANGELOG : titre de l'entrée en anglais ; la ligne « lastmod 2026-12-04 for the regenerated pages » est maintenant exacte ; aucune ligne historique modifiée (01). OK
8. sitemap.xml : XML valide, 25 URL, 0 doublon, aucune URL screenshot (03). OK

## Observations (non bloquantes, vérifiées)
- Le registre site-lastmod.json est hors du dépôt site (/workspace/xsi-hq/vitrines-generees/), donc non versionné avec le site ; la reproductibilité de sitemap.xml dépend de ce fichier local.
- Le test lastmod exige checked >= 14 alors que le compte réel est 15 ; un seuil exact serait plus strict.
- Le test lit le dépôt XSI_SITE_REPO (par défaut /workspace/xsi-hq/wt-site-finitions) et non le commit lui-même ; vérifié ici au bon HEAD.

## Portée du verdict
PASS de contenu seulement, valable pour ce CONTENT_SHA. Ce verdict n'autorise ni merge ni publication ; il doit être commité à l'identique dans `.quality/` pour que le gate passe. Toute modification invalide ce PASS.
