# VERDICT-QUALITY — FX-45 cycle 2/2, site (xsi-hq/xsi-agent-tools#22)

- content_sha: c6e9d8419b7619f7b6570e0071dfad6b4c3f625b
- verdict: PASS

## Contexte
- PR #22 @ 022f48e49871f4998e28dba934a2f82420afc3c2. Remplace le PASS avec réserves @8af003bb.
- Quality, 01/12/2026 ~13:05 CET (Europe/Brussels).
- Méthode :
  - clone HTTPS public sans identifiants, API GitHub/Apify/registre sans jeton ;
  - 0 gh, 0 jeton, 0 run Apify, jamais en tant que compte personnel (retiré) ;
  - fichiers temporaires dans `/tmp/quality-fx45c2-cCJf` uniquement, supprimé à la fin.
- Preuves : `qa-c2/`.
- Le repo GATC #3 est jugé dans un fichier séparé : `VERDICT-QUALITY-GATC-PR3-e7ae20252b1531d19da61adaa8f840877d5c906d.md`.

| # | Contrôle | Résultat |
|---|---|---|
| 1 | **Identité.** HEAD 022f48e, parent 82107bf, puis 3c3ae50 (= main). Les 2 commits sont de xsi <bilal@xsi-ai.com>, logins Bxsi-ai. 0 compte personnel (retiré). Pas de force-push : 82107bf est ancêtre de HEAD. | PASS |
| 2 | **CONTENT_SHA** recalculé : **c6e9d841…**. 15 fichiers vs main (+59/−85). **0 changement sous `.github/` et `scripts/`.** Tests 31/31. claim_guard (méthode du gate) : **0 violation / 39 fichiers** (4 exemptions). | PASS |
| 3 | **Ligne de prix « MCP tool call ».** 0 occurrence de `mcp-tool-call`, « MCP tool call » ou « appel d'outil MCP » dans les pages publiées. Seule exception : `CHANGELOG.md` L8, qui documente le retrait. Les `$0.003` restants sont `domain-checked` (Clay) et le palier SILVER de `domain-audited` (ARA), pas GATC. `guides/google-ads-transparency.http-api.json` est un JSON valide. | PASS |
| 4 | **`call-actor` et `?tools=`.** Partout où `?tools=xsi/google-ads-transparency` apparaît (llms.txt, llms-full.txt, README, index.html, page outil, guides EN/FR HTML et .md, skill), `call-actor` est soit absent, soit explicitement « not loaded / n'est pas chargé ». Le skill décrit l'appel de l'outil `xsi--google-ads-transparency`, puis `get-dataset-items`. Le serveur par défaut est présenté comme une autre configuration. C'est conforme à la doc Apify (README apify-mcp-server, « Choose which tools load » : « the defaults are dropped… plus the ⚡ run and storage tools ») et au code (`actorNameToToolName` : `xsi--google-ads-transparency` ; Standby off ⇒ outil en mode RUN). docs.apify.com/mcp répond 200. | PASS |
| 5 | **CHANGELOG.** Toutes les lignes qui citent `apify.actor/mcp` ou « own MCP server » (L7, L10, L40, L50) portent « retirée le 01/12/2026 ». **Hors de ces lignes : 0 `apify.actor/mcp`** dans l'arbre publié. Restent `scripts/mcp-facade/*`, non publiés car exclus du build, et des verdicts `.quality/`. | PASS |
| 6 | **Playwright à HEAD** (local 127.0.0.1, serveur arrêté), iPhone 13 et desktop 1440. Pages : outil GATC, pricing, guide Clay HTTP API, guides GATC EN et FR, comparatif API, accueil, /api/. Résultat : 200, **0 erreur console ou pageerror**, pas de scroll horizontal, JSON-LD valide, 0 texte « MCP tool call », 0 `apify.actor/mcp` dans le DOM. Scripts inline : 25 pages, 103 scripts, 0 erreur. | PASS |
| 7 | **RAPPORT.md** cite le README Store **00cdae92…** (PASS Store @4803fb03, fichier de verdict présent) et marque **4a0cd148… FAIL / obsolète**. | PASS |

## Réserves mineures (non bloquantes)
- CHANGELOG L54 (entrée 1.2.0) dit encore « point to the dedicated MCP server instead of the bundle », sans URL et sans annotation. À annoter « retirée le 01/12/2026 » au prochain passage.
- La carte « Agent Skill » de la page outil annonce « a call-actor example ». Le skill GATC montre désormais un appel de l'outil Actor, avec `call-actor` réservé au serveur par défaut. Libellé à ajuster.

## Hors périmètre, pour mémoire
`pricingInfos` contient toujours `mcp-tool-call` à 0,003 $. La fiche Store publique (GET public de `apify.com/xsi/google-ads-transparency` et `/pricing`) **l'affiche** : widget de prix « MCP tool call » et tableau du README Store « MCP tool call (plus the ads it returns) $0.003 ». L'événement n'est facturable que via le Standby, désactivé. À traiter dans le chantier Store/PPE (décision Dalton). Ce PASS ne couvre pas la Store.


Annotation Quality, 05/12/2026 (Europe/Brussels). Empreinte d'origine du fichier (sha256) : `8738f69af54682d4ab398f4bb0ad4d47fcfd2a3410384e352156b41b7ad7834a`. Motif : décision Opérations 05/12, compte personnel retiré. Jugement inchangé.
