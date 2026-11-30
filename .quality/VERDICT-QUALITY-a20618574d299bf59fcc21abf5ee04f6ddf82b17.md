# VERDICT-QUALITY

- content_sha: a20618574d299bf59fcc21abf5ee04f6ddf82b17
- ticket: VGX-15
- verdict: PASS

Quality re-gate de VGX-15 au format gate-lock — verdict Quality, 30/11/2026 10:47–10:57 (heure de Bruxelles / Europe/Brussels).

Périmètre : branche locale `vgx15-redesign`, HEAD `569748768c06211d41949d95a52f0b5abff11407` (rebasée sur `origin/gate-lock` `16332b3`), worktree `/tmp/vgx15` (dépôt du site `xsi-hq/xsi-agent-tools`). Audit en lecture seule : aucun push, aucun commit, aucun run d’Actor, 0 €, aucun fichier de Growth modifié. Brief : `xsi-hq/review/VGX-15/READY_FOR_QA.md`. Chiffres relancés ici ; ceux de Growth n’ont pas été repris tels quels.

**Verdict global : PASS.** Aucun défaut bloquant. Une réserve non bloquante (phrase des 5 $, confirmée aujourd’hui mais sans lien ni date).

---

## (1) CONTENT_SHA — PASS

Commande officielle, depuis le worktree, et recalcul indépendant avec les deux autres copies du script (identique) :

```
python3 /tmp/vgx15/scripts/quality_gate.py --repo /tmp/vgx15 --commit HEAD --print-content-sha
python3 /workspace/xsi-hq/scripts/quality_gate.py --repo /tmp/vgx15 --commit 5697487 --print-content-sha
python3 /workspace/apify-actors/commercial/other-stores/github-repo-gate-lock/scripts/quality_gate.py --repo /tmp/vgx15 --commit HEAD --print-content-sha
# a20618574d299bf59fcc21abf5ee04f6ddf82b17
```

Identique au CONTENT_SHA annoncé. Méthode : arbre Git du commit après `git rm --cached .quality` (`content_tree_sha`).

Tant que ce fichier n’est pas copié dans `.quality/VERDICT-QUALITY-a20618574d299bf59fcc21abf5ee04f6ddf82b17.md` et commité, `quality_gate.py --repo /tmp/vgx15 --commit HEAD` restera en `ABSENT` (exit 1), comme prévu.

---

## (2) Les 4 réserves de 0180c4c sont levées — PASS

### Title / og:title AIVT

Dans `tools/ai-visibility-tracker.html` (commit 5697487) :

- `<title>` = `AI Visibility Tracker: ChatGPT | xsi`
- `og:title` = `AI Visibility Tracker: ChatGPT | xsi`
- `twitter:title` = `AI Visibility Tracker: ChatGPT | xsi`
- H1 visible = `AI Visibility Tracker: ChatGPT`
- JSON-LD `SoftwareApplication.name` = `AI Visibility Tracker: ChatGPT`

Les trois champs title/og/twitter valent exactement « AI Visibility Tracker: ChatGPT | xsi ».

### Formule §6 sur le micro-site google-ads-transparency-mcp

Formule exacte `Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.` :

- `google-ads-transparency-mcp/index.html` L149, dans un `<p><strong>…</strong></p>` sous le titre Pricing, au-dessus du tableau.
- `google-ads-transparency-mcp/fr.html` L149 : traduction française, puis la formule anglaise exacte dans `<span lang="en">…</span>`.

### BENCHMARK.md « run SUCCEEDED »

`BENCHMARK.md` n’est pas dans l’arbre du site (ni en 0180c4c, ni en 5697487). La formulation vit dans le livrable QA `xsi-hq/review/VGX-15/BENCHMARK.md` L11 : « La preuve = un extrait réel de sortie (run SUCCEEDED) ». Aucune occurrence de « run public » dans ce fichier ni dans l’arbre 5697487.

### Chapô AIVT et skill : « ChatGPT », sans « AI models » ni moteur non vérifié

Chapô de `tools/ai-visibility-tracker.html` (et surfaces générées : `index.html`, `README.md`, `llms.txt`, `llms-full.txt`) : « sends your buyers' questions to ChatGPT through its API ». Plus de « to AI models through their APIs ».

Skill `skills/ai-visibility-tracker/SKILL.md` L3 (description) : « sent to ChatGPT ». Même changement dans `skills/README.md`, `skills/index.html`, `skills/index.json`. Aucune occurrence de « AI models » dans `skills/` ni dans la fiche AIVT. Aucune mention de Perplexity, Gemini ou Claude dans le chapô ni dans le skill. L’exemple du skill utilise le slug d’entrée `"openai"` (moteur vérifié, ChatGPT). La FAQ JSON-LD « Which AI engines does it cover? » renvoie au schéma d’entrée du Store, sans nommer de moteur non vérifié.

---

## (3) Lighthouse (mes runs) et mode sombre — PASS

Serveur local déjà en place : `python3 -m http.server 8765 --bind 127.0.0.1` dans `/tmp/vgx15` (HEAD 5697487). Outil : `/workspace/tools-lh/node_modules/.bin/lighthouse` 13.6.0, Chrome headless `/usr/bin/google-chrome` 156.0.8078.47, `--only-categories=performance,accessibility,best-practices,seo`, desktop avec `--preset=desktop`. JSON et `scores.tsv` : `review/VGX-15/quality/lighthouse-5697487/` (runs 10:52:49–10:54:58 CET).

| Page | Mobile (Perf / A11y / BP / SEO) | Desktop |
|---|---|---|
| home `/` | **97** / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| `tools/ai-visibility-tracker.html` | 99 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| `compare/website-screenshot-api-vs-screenshotone.html` | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| `guides/best-ai-visibility-trackers.html` | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| `google-ads-transparency-mcp/` | 100 / **100** / 100 / 100 | 100 / **100** / 100 / 100 |
| `google-ads-transparency-mcp/fr.html` | 100 / **100** / 100 / 100 | 100 / **100** / 100 / 100 |

Tous les axes des 12 runs sont ≥ 95. Audit `color-contrast` = 1 partout, 0 audit a11y échoué. A11y du micro-site (index et fr, mobile et desktop) = 100, comme demandé.

Le minimum mesuré est **97** (home mobile, Performance), égal au minimum de mon gate 0180c4c. Growth annonce ≥ 98 (leur `lighthouse/final-5697487/scores.tsv` a home mobile à 98). Écart de 1 point, dans la variance déjà signalée (±2). Le critère du ticket (≥ 95) est tenu ; ce n’est pas un défaut.

### Mode sombre du micro-site

`meta name="color-scheme" content="light dark"` et `@media (prefers-color-scheme:dark)` présents, CSS identique sur index et fr. Accent clair `#0a50d8` (plus `#0b5fff`). Contrastes recalculés (WCAG 2, luminance relative) et confirmés par styles computed Playwright (emulate `color_scheme`) :

- Mode clair, minimum **5,64:1** (`#0a50d8` sur fond de `<code>` `#efece4`). Liens sur fond de page 6,06:1, sur blanc 6,66:1, texte courant 15,70:1.
- Mode sombre, minimum **6,97:1** (`#8ab4ff` sur fond de `<code>` `#2a2925`). Texte courant 15,33:1, muted 9,00:1, pre 17,91:1.

Tous les couples mesurés passent AA (4,5:1). 0 échec de contraste computed. Rendu visuel contrôlé (captures ci-dessous) : fond `#141412`, texte clair, liens bleus lisibles, pas de débordement de page.

---

## (4) claim_guard (version actuelle de main, 332eb528) — PASS

Script : `/workspace/xsi-hq/scripts/claim_guard.py`, `sha256 332eb52852054001df15b2dc7990c1dda07703180e36a322e94761702c9c7f0a` (préfixe `332eb528`, distinct de la copie shippée dans le worktree). Périmètre du gate : arbre de 5697487 hors `.quality/`, `.github/` et `scripts/` (47 fichiers extraits, même règle que `quality_gate.py`).

```
PASS: 0 violation dans 47 fichier(s) (4 exemption(s))
# exit 0
```

Journal : `review/VGX-15/quality/final-a2061857/claim_guard-gate-scope.txt`.

Les 4 exemptions sont les mêmes qu’en 0180c4c, toutes dans `research/google-ads-ai-saas-2026-11.html` aux lignes 127, 128 et 144 (×2), à l’intérieur des marqueurs `claim_guard:data` (L121–L158). Valeurs d’une étude Ads Transparency, pas une claim de couverture AIVT : légitimes.

---

## (5) Liens 404 et diff 0180c4c → 5697487 — PASS

Scan de 241 URL uniques (arbre hors `.quality/.github/scripts`), fetch HTTP. Journal : `review/VGX-15/quality/final-a2061857/linkscan.json`.

- 0 vrai 404 dans l’arbre servi en local. Aucun lien interne en 404.
- Artefacts du scanner (ponctuation / backtick de markdown), déjà vus en 0180c4c : URL d’API se terminant par `` ` ``, `](url):` dans `llms.txt`. Une fois le caractère parasite retiré, ces cibles répondent 200 (ou 401 pour MCP/API, normal sans jeton). `https://api.apify.com/v2/acts/xsi~` (préfixe dans `llms-full.txt`) répond 400, comme avant.
- 401 des endpoints MCP / API Apify : attendus, notés à part.
- `https://tools.xsi-ai.com/assets/og/xsi-agent-tools-1200x630.png` répond 404 **en production** (Pages n’a pas encore ce commit). Le fichier est dans l’arbre 0180c4c et 5697487 ; en local `http://127.0.0.1:8765/assets/og/xsi-agent-tools-1200x630.png` répond **200**. Ce n’est pas une régression et pas un 404 du livrable.

### Diff 0180c4c → 5697487

21 fichiers, +1585 / −16. Aucun changement de contenu non annoncé.

- Ajouts dus au rebase sur `gate-lock` (annoncé) : `.github/workflows/deploy-pages.yml`, `.quality/README.md`, `.quality/VERDICT-QUALITY-9a6982c8….md` (verdict d’un autre CONTENT_SHA, ignoré par le parseur pour `a2061857`), `scripts/*`.
- Fichiers de contenu modifiés, tous couverts par les commits `75dbde3` et `5697487` : `tools/ai-visibility-tracker.html` (title/og/twitter + chapô), `index.html`, `README.md`, `llms.txt`, `llms-full.txt` (chapô ChatGPT), `google-ads-transparency-mcp/index.html` et `fr.html` (formule §6, accent `#0a50d8`, thème sombre), `skills/README.md`, `skills/ai-visibility-tracker/SKILL.md`, `skills/index.html`, `skills/index.json` (« AI models » → « ChatGPT »).

Pas d’autre modification de guides, compare, research, assets ou robots.

---

## (6) Captures — PASS

Playwright/Chromium headless, serveur `http://127.0.0.1:8765`, formats identiques au gate 0180c4c : desktop 1440×900, iPhone 390×844 (UA iPhone), Android 412×915 (UA Pixel), clair et sombre (`color_scheme`). Pages modifiées : home, fiche AIVT, micro-site index et fr. Dossier : `review/VGX-15/quality/captures-5697487/`.

24 captures viewport + 4 pleines pages desktop du micro-site (`*-full.png`). Toutes HTTP 200. H1 AIVT = « AI Visibility Tracker: ChatGPT ». 0 overflow horizontal de page (`overflowX=false`). Faux positifs écartés : lien « Skip to content » hors écran, `<pre overflow:auto>` plus large que le viewport, table de comparaison AIVT à 396 px sur un viewport 390 (déjà présente en 0180c4c, le `scrollWidth` reste à 390). Rendu sombre du micro-site contrôlé visuellement (index desktop, fr iPhone, etc.).

---

## (7) Phrase « A free Apify account includes $5 of monthly credit » — réserve non bloquante

Vérification officielle le 30/11/2026 (heure de Bruxelles), par WebFetch de [https://apify.com/pricing](https://apify.com/pricing) : le plan **Free** est à 0 $ et inclut « $5 to spend in Apify Store or on your own Actors ». Confirmé aussi par la doc / l’aide Apify (plan Free, 5 $ de crédit d’usage mensuel, pas de report, blocage jusqu’au cycle suivant). La phrase est **vraie aujourd’hui**.

Elle doit donc porter un lien vers cette source et une date. Or elle apparaît **sans lien et sans date** aux endroits suivants (fichier et ligne, arbre 5697487) :

- `google-ads-transparency-mcp/index.html` L73 — phrase anglaise exacte.
- `google-ads-transparency-mcp/how-to-track-any-competitor-google-ads-api-mcp.md` L31 — phrase anglaise exacte.
- `google-ads-transparency-mcp/fr.html` L73 — équivalent français : « Un compte Apify gratuit inclut 5 $ de crédit par mois, largement assez pour répéter ce type de contrôle. »
- `google-ads-transparency-mcp/comment-suivre-les-google-ads-dun-concurrent-api-mcp.md` L31 — même équivalent français.

Ces quatre occurrences préexistaient à 0180c4c (absentes du diff 0180c4c→5697487). Growth l’avait signalé et n’y a pas touché.

Conséquence selon la règle du ticket : **confirmée mais sans lien → réserve, pas un défaut bloquant**.

Variante proche, hors de la phrase demandée, déjà sourcée : `compare/website-screenshot-api-vs-screenshotone.html` (« The Apify Free plan includes $5 of monthly usage … ») avec un lien `https://apify.com/pricing`, sans date dans la cellule. Inchangée dans ce diff. `index.html` L131 et `README.md` L25 parlent de « monthly credit » sans le montant de 5 $.

---

## Réserves non bloquantes

1. Phrase des 5 $ (et son équivalent FR) sur le micro-site et les deux markdown how-to : factuelle au 30/11/2026 d’après `apify.com/pricing`, mais sans lien vers la source ni date. À lier (et dater) ou, si la source change, à retirer.
2. Observation, pas une réserve de fond : Performance Lighthouse home mobile mesurée à 97, alors que Growth annonce ≥ 98 (leur run à 98). Critère ≥ 95 respecté.

## Défauts bloquants

Aucun.

## Livrables

- Le présent fichier : `xsi-hq/review/VGX-15/VERDICT-QUALITY-a20618574d299bf59fcc21abf5ee04f6ddf82b17.md`
- Copie identique pour dépôt dans `.quality/` par Growth (rien n’est commité ici) : `xsi-hq/review/VGX-15/dot-quality/VERDICT-QUALITY-a20618574d299bf59fcc21abf5ee04f6ddf82b17.md`
