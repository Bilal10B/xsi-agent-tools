# xsi MCP façade (VGX-18c) — NOT DEPLOYED from this change

Static, token-free `initialize` / `tools/list` / `ping` for the two xsi MCP Registry paths, without waking an Apify Standby container and without any Apify run.

FX-45 (2026-12-01): Actor Standby for Google Ads Transparency is disabled. The least-risk option is **not to expose** the four GATC tools and **not to forward** `tools/call` on `/gatc/mcp` (even with an Apify token). Advertising them as callable-if-you-send-a-token would still send secrets to a dead `apify.actor` endpoint. Clients should run the Actor on Apify's MCP server: `https://mcp.apify.com?tools=xsi/google-ads-transparency`. This source change is **not deployed** until a Quality PASS at the exact CONTENT_SHA; do not run `wrangler deploy`.

| Path | Registry entry | tools/list | tools/call |
|---|---|---|---|
| `/gatc/mcp` | `io.github.xsi-hq/google-ads-transparency` | empty (no prices) | not forwarded; JSON-RPC error pointing at `mcp.apify.com?tools=xsi/google-ads-transparency` |
| `/agent-tools/mcp` | `io.github.xsi-hq/xsi-agent-tools` (1.2.0) | the 3 bundled Actors (no GATC) | needs the caller's Apify API token; forwarded to `https://mcp.apify.com/?tools=xsi/<actor>` |

- Cloudflare Worker, Free plan, `export default { fetch }` (`src/worker.mjs`), no runtime dependency, no Node/Express API. Worker name `xsi-mcp`, URL `https://xsi-mcp.xsi-ai.workers.dev` (workers.dev subdomain `xsi-ai`; no route, no custom domain).
- Catalog: `src/catalogs.json`, built offline by `tools/build-catalogs.mjs` from source (see header of that file). Rebuild it whenever an Actor's MCP tools or input schema change.
- Security: anonymous requests never leave the façade. Only well-formed `apify_api_…` Bearer tokens are forwarded (no open relay). Tokens are never logged.
- Tests: `npm test` (handler with global Request/Response) and `npm run test:workerd` (same 13 tests over `wrangler dev --local`, workerd, no login). CPU: `npm run bench:cpu`.
- Deployment: see `review/VGX-18c-MCP/DEPLOY.md` (token from a file, never printed).

Hosting: Cloudflare Workers Free (Dalton, 30/11). **Do not deploy this Worker from a PR without a Quality PASS at the exact CONTENT_SHA.** The live Worker stays as last deployed until then. Registry `server.json` is handled in a separate PR.

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.
