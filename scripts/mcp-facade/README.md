# xsi MCP façade (VGX-18c) — NOT DEPLOYED

Static, token-free `initialize` / `tools/list` / `ping` for the two xsi MCP Registry entries, so that public checkers (mcptry, Glama) and
clients can list the tools **without waking an Apify Standby container** and without any Apify run. `tools/call` always needs the
caller's own Apify API token and is forwarded unchanged to the existing remotes:

| Path | Registry entry | tools/call forwarded to |
|---|---|---|
| `/gatc/mcp` | `io.github.xsi-hq/google-ads-transparency` | `https://xsi--google-ads-transparency.apify.actor/mcp` |
| `/agent-tools/mcp` | `io.github.xsi-hq/xsi-agent-tools` | GATC tools → Standby `/mcp`; other Actors → `https://mcp.apify.com/?tools=xsi/<actor>` |

- No dependency, Cloudflare Workers module syntax (`src/worker.mjs`), local runner `src/node-server.mjs`.
- Catalog: `src/catalogs.json`, built offline by `tools/build-catalogs.mjs` from source (see header of that file). Rebuild it whenever an Actor's MCP tools or input schema change.
- Security: anonymous requests never leave the façade. Only well-formed `apify_api_…` Bearer tokens are forwarded (no open relay). Tokens are never logged.
- Tests: `npm test` (offline, mock upstreams).

Hosting (0 €), hostname (`mcp.xsi-ai.com` proposed in `server.json`) and DNS are decisions for Bilal/Dalton; until the hostname answers,
**do not publish** the `server.json` that lists it.

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.
