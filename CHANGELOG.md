# Changelog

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
