# xsi MCP façade (VGX-18c) — NOT DEPLOYED

Static, token-free `initialize` / `tools/list` / `ping` for the two xsi MCP Registry entries, so that public checkers (mcptry, Glama) and
clients can list the tools **without waking an Apify Standby container** and without any Apify run. `tools/call` always needs the
caller's own Apify API token and is forwarded unchanged to the existing remotes:

| Path | Registry entry | tools/call forwarded to |
|---|---|---|
| `/gatc/mcp` | `io.github.xsi-hq/google-ads-transparency` | `https://xsi--google-ads-transparency.apify.actor/mcp` |
| `/agent-tools/mcp` | `io.github.xsi-hq/xsi-agent-tools` (1.2.0) | the 3 bundled Actors → `https://mcp.apify.com/?tools=xsi/<actor>` (GATC is no longer in this bundle since 1.2.0) |

- Cloudflare Worker, Free plan, `export default { fetch }` (`src/worker.mjs`), no runtime dependency, no Node/Express API. Worker name `xsi-mcp`, URL `https://xsi-mcp.xsi-ai.workers.dev` (workers.dev subdomain `xsi-ai`; no route, no custom domain).
- Catalog: `src/catalogs.json`, built offline by `tools/build-catalogs.mjs` from source (see header of that file). Rebuild it whenever an Actor's MCP tools or input schema change.
- Security: anonymous requests never leave the façade. Only well-formed `apify_api_…` Bearer tokens are forwarded (no open relay). Tokens are never logged.
- Tests: `npm test` (handler with global Request/Response) and `npm run test:workerd` (same 13 tests over `wrangler dev --local`, workerd, no login). CPU: `npm run bench:cpu`.
- Deployment: see `review/VGX-18c-MCP/DEPLOY.md` (token from a file, never printed).

Hosting: Cloudflare Workers Free (Dalton, 30/11). `server.json` lists `https://xsi-mcp.xsi-ai.workers.dev/...` first. **Publish the server.json only after the Worker is deployed and the checks of DEPLOY.md pass** (`node tools/check-server-json.mjs` guards the URL form).

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.
