# VERDICT-QUALITY

- content_sha: 0ac576bb9652077f0e578e2a7f7c16b7b6fae62a
- ticket: QX8-FAVICON-PR13 (PR #13, branche favicon-google-search)
- commit: 58359cae717756672a3be67eb5e9c9f01ad42999
- verdict: PASS

Verdict Quality du 30/11/2026, 19:10–19:25 (heure de Bruxelles / Europe/Brussels). Audit dans un clone jetable `/tmp/qx8/xsi-agent-tools`, checkout au commit exact. 0 run Apify, 0 €, aucun jeton affiché. Preuves : `xsi-hq/review/QX8-FAVICON-PR13/`.

## (1) CONTENT_SHA et claim_guard : PASS
- `python3 scripts/quality_gate.py --print-content-sha` = `0ac576bb9652077f0e578e2a7f7c16b7b6fae62a`, identique à l'annonce.
- Ancestry : `origin/main` 44c1f84 est ancêtre direct de 58359ca (fast-forward possible).
- claim_guard sur l'arbre hors `.quality/` et `.git` : 0 violation, 67 fichiers, 4 exemptions `claim_guard:data` déjà connues.

## (2) Fichiers : PASS
| Fichier | Format réel | Taille | Octets |
|---|---|---|---|
| favicon-48x48.png | PNG RGB 48×48 | carré | 1 395 |
| favicon-96x96.png | PNG RGB 96×96 | carré | 3 216 |
| favicon-192x192.png | PNG RGB 192×192 | carré | 7 536 |
| favicon-512x512.png | PNG RGB 512×512 | carré | 32 343 |
| favicon.ico | ICO, 3 entrées PNG 32 bpp : 16, 32, 48 | carré | 3 185 |
| assets/brand/apple-touch-icon.png | PNG RGB 180×180 | carré | 7 013 |
| site.webmanifest | JSON valide, 2 icônes 192/512 image/png, chemins existants, sizes exactes | — | 384 |

Exigences Google favicon : carré, multiple de 48 px (48/96/192/512), `<link rel="icon" href="/favicon-48x48.png" sizes="48x48">` en tête du `<head>` de la home, URL stable à la racine, robots.txt `Allow: /`.

## (3) Lisibilité : PASS
- Images : `legibility-light.png` (#ffffff) et `legibility-dark.png` (#202124), au format 48 px, cercle, ×4, 16 px et puce SERP. Apify (`apify.com/favicon.ico`) est placé à côté pour comparaison.
- Le wordmark « xsi » est identique au logo officiel `assets/brand/xsi-signature-logo-v2.png` et reste reconnaissable à 48 px.
- Contraste du texte blanc sur la tuile #0b0b0f : 19,5:1.
- Recadrage circulaire : le contenu tient dans un rayon de 209 px sur 256 (512 px). Aucun pixel de contenu hors du cercle, rien n'est coupé.

## (4) Non-régression : PASS
- 39 fichiers modifiés : 5 ajouts (4 PNG et le manifest) et 34 modifications (31 HTML, favicon.ico, apple-touch-icon.png, icon.svg).
- Les 31 HTML servis gardent un contenu identique une fois les balises icon/apple-touch-icon/manifest retirées.
- Les 7 balises attendues sont présentes, avec des chemins absolus. Le parse HTML compte 0 erreur avant comme après.
- `googleb2a8f30365b2e5d1.html` est inchangé : sha256 `43511f8873f74bb7d8e98d32b65c524b95d1f68a761631dea31851e9b491b159` sur main et sur la PR.

## Auto-critique (critère G)
- **Benchmark contre Apify :** le logo d'Apify est un pictogramme coloré, lisible jusqu'à 16 px. Le logo xsi est un wordmark de 3 lettres : net à 48 px, mais à 16 px la barre lumineuse du « i » s'estompe. Il reste reconnaissable sans être optimal. Une piste pour plus tard, hors PR : un monogramme simplifié pour la taille 16.
- **Fond #202124 :** la tuile #0b0b0f contraste peu avec le fond (1,22:1). Le bord carré se perd, mais le wordmark blanc reste très lisible.
- **icon.svg :** le fichier embarque un PNG en base64 (43 Ko) au lieu d'un vrai vecteur. Ce n'est pas bloquant.
- **Score avant/après :** l'affichage dans la SERP Google n'est pas mesurable avant le recrawl. Il reste UNVERIFIED jusqu'à l'observation dans Google, qui prend plusieurs jours.
