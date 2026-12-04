# xsi Agent Skills

One [Agent Skill](https://agentskills.io/specification) per public xsi Actor on the Apify Store (4 skills, updated 2026-12-01). Each `SKILL.md` says when to use the tool and when not to, shows a `call-actor` example for the [Apify MCP server](https://docs.apify.com/platform/integrations/mcp), lists the exact pay-per-event prices read from the public Apify API, and the tool's limits.

## Install

- With the open-source `skills` CLI (github.com/vercel-labs/skills, which discovers `skills/<name>/SKILL.md`): `npx skills add xsi-hq/xsi-agent-tools --skill <name>`.
- Any Agent Skills client: use the folder as is (`SKILL.md` with `name` and `description` frontmatter).
- The tools themselves run on Apify: connect `https://mcp.apify.com` (OAuth) or pin tools with `?tools=xsi/<actor>`.

## Skills

| Skill | Actor | What it does | Base price |
|---|---|---|---|
| [ad-signals-clay](ad-signals-clay/SKILL.md) | [Google Ads Checker: Is This Company Running Ads?](https://apify.com/xsi/ad-signals-clay) | Checks whether a company (by domain) is running Google Ads and returns one flat row per domain: running or not, ad count range, formats, first/last seen, new launches, advertiser name and Transparency Center link | $0.003 per `domain-checked` (FREE plan) |
| [agent-readiness-audit](agent-readiness-audit/SKILL.md) | [AI Agent Readiness Audit: GPTBot, llms.txt, Schema](https://apify.com/xsi/agent-readiness-audit) | Audits whether AI assistants, AI search crawlers and AI shopping agents can read a website: 20 checks on AI crawler rules in robots.txt, bot walls, content without JavaScript, schema.org Product/Offer, llms.txt, sitemap, noindex/nosnippet, speed and MCP/OpenAPI discovery, with a 0-100 score and fixes | $0.004 per `domain-audited` (FREE plan) |
| [ai-visibility-tracker](ai-visibility-tracker/SKILL.md) | [AI Visibility Tracker: ChatGPT](https://apify.com/xsi/ai-visibility-tracker) | Measures brand mentions in AI answers: whether a brand is mentioned, ranked and cited when buyers' prompts are sent to ChatGPT, with share of voice against named competitors, citations, sentiment and run-to-run changes, through model APIs (the user's own keys, or the Apify OpenRouter gateway) | $0.008 per `prompt-check` (FREE plan) |
| [google-ads-transparency](google-ads-transparency/SKILL.md) | [Google Ads Transparency Center Scraper & API + MCP](https://apify.com/xsi/google-ads-transparency) | Returns the Google ads a company runs, from the public Google Ads Transparency Center, as flat rows: headline, description, CTA, landing and YouTube URLs, first/last shown dates, days active, winning ads, new launches, optional EU DSA impressions per country, and a monitor mode for new or stopped ads | $0.001 per `ad` (FREE plan) |

Pay per result: Apify tools remain billed per result by Apify; volume discount tiers require a paid Apify plan. An xsi monitoring and audit offer is in preparation via Polar; there is no payment link until the Polar checkout is live.


Prices change: each skill states the date it was read. Website: https://tools.xsi-ai.com/skills/
