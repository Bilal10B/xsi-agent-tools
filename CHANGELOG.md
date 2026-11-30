# Changelog

## 1.2.1 — rollback (prepared, not published)

Rollback of 1.2.0. `server.json` returns to the 1.1.2 content: the `mcp.apify.com` remote lists Google Ads Transparency again (`?tools=xsi/google-ads-transparency,xsi/ad-signals-clay,xsi/ai-visibility-tracker,xsi/agent-readiness-audit`), with the 1.1.x title and description; the façade remote `https://xsi-mcp.xsi-ai.workers.dev/agent-tools/mcp` stays first. Publish together with the Worker rollback to version `79e8371e` (façade catalog with 7 tools), so the listing and the façade match. Registry only: no Apify build or run.

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

## 1.2.0 — unreleased (VGX-18c remote, pending Quality gate; publish after the façade Worker is live)

### Removed

- **Google Ads Transparency (`xsi/google-ads-transparency`) is no longer part of this bundle.** It is removed from the `mcp.apify.com` remote (`?tools=` now lists `xsi/ad-signals-clay,xsi/ai-visibility-tracker,xsi/agent-readiness-audit`) and from the façade catalog (`/agent-tools/mcp`, 3 tools instead of 7). Nothing changes on the Actor itself.
- Use its own MCP server instead: registry entry [`io.github.xsi-hq/google-ads-transparency`](https://github.com/xsi-hq/google-ads-transparency-mcp), remote `https://xsi--google-ads-transparency.apify.actor/mcp` (and, once deployed, the token-free listing façade `https://xsi-mcp.xsi-ai.workers.dev/gatc/mcp`). Same Apify token, same prices.

### Changed

- `server.json` 1.2.0: title and description no longer mention Google Ads Transparency; README, `index.html`, `llms.txt`, `llms-full.txt`, the Google Ads Transparency tool page and its skill point to the dedicated MCP server instead of the bundle. The skill no longer routes MCP tool calls through the Apify MCP server's `fetch-actor-mcp-tool-list` / `call-actor-mcp-tool` (which wake the Actor's Standby container); the batch `call-actor` path is kept.

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

## 1.1.2 — unreleased (VGX-18c-SRV, pending Quality gate and Worker deployment)

Registry listing only; the hosted Actors, their tools and pricing are unchanged.

- `server.json` lists a second remote first: the token-free façade `https://xsi-mcp.xsi-ai.workers.dev/agent-tools/mcp` (Cloudflare Worker). `initialize`, `tools/list` and `ping` are answered from a static catalog without an Apify token and without starting any Actor; `tools/call` still requires your Apify token and is forwarded to the existing remotes (you pay the run, as before).
- The existing `mcp.apify.com` remote is kept unchanged as the second entry.
- Publish only after the Worker answers the public checks of `DEPLOY.md`.

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

## 1.1.1 — 2026-11-30

Documentation / registry listing (VGX-18c). The hosted tools and pricing are unchanged.

- Add a public icon to `server.json` (`https://tools.xsi-ai.com/assets/brand/icon.svg`, already served as HTTP 200) so the official MCP Registry entry — and mcptry's Complete listing score — can include the 4 icon points that 1.1.0 was missing (11/15).
- Harden `.github/workflows/publish-mcp.yml`: the Quality gate is a separate job; `publish` has `needs: [quality_gate]`; both jobs run only when `github.ref == 'refs/heads/main'` (including `workflow_dispatch`).

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

## 1.1.0 — 2026-11-30

First listing under the `xsi-hq` GitHub organization (`io.github.xsi-hq/xsi-agent-tools`).

- Official MCP Registry manifest: Streamable HTTP remote limited to the four active Apify Actors (`xsi/google-ads-transparency`, `xsi/ad-signals-clay`, `xsi/ai-visibility-tracker`, `xsi/agent-readiness-audit`), website `https://tools.xsi-ai.com/`, pricing formula on the Authorization header description.
- Publish workflow (OIDC, no stored registry token), originally as a single job; split in 1.1.1 as described above.
