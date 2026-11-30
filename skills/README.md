# xsi Agent Skills

One [Agent Skill](https://agentskills.io/specification) per public xsi Actor on the Apify Store (11 skills, generated 2026-11-30 10:08 Europe/Brussels). Each `SKILL.md` says when to use the tool and when not to, shows a `call-actor` example for the [Apify MCP server](https://docs.apify.com/platform/integrations/mcp), lists the exact pay-per-event prices read from the public Apify API, and the tool's limits.

## Install

- With the open-source `skills` CLI (github.com/vercel-labs/skills, which discovers `skills/<name>/SKILL.md`): `npx skills add xsi-hq/xsi-agent-tools --skill <name>`.
- Any Agent Skills client: use the folder as is (`SKILL.md` with `name` and `description` frontmatter).
- The tools themselves run on Apify: connect `https://mcp.apify.com` (OAuth) or pin tools with `?tools=xsi/<actor>`.

## Skills

| Skill | Actor | What it does | Base price |
|---|---|---|---|
| [ad-signals-clay](ad-signals-clay/SKILL.md) | [Google Ads Checker: Is This Company Running Ads?](https://apify.com/xsi/ad-signals-clay) | Checks whether a company (by domain) is running Google Ads and returns one flat row per domain: running or not, ad count range, formats, first/last seen, new launches, advertiser name and Transparency Center link | $0.003 per `domain-checked` (FREE plan) |
| [agent-readiness-audit](agent-readiness-audit/SKILL.md) | [AI Agent Readiness Audit: GPTBot, llms.txt, Schema](https://apify.com/xsi/agent-readiness-audit) | Audits whether AI assistants, AI search crawlers and AI shopping agents can read a website: 20 checks on AI crawler rules in robots.txt, bot walls, content without JavaScript, schema.org Product/Offer, llms.txt, sitemap, noindex/nosnippet, speed and MCP/OpenAPI discovery, with a 0-100 score and fixes | $0.004 per `domain-audited` (FREE plan) |
| [ai-visibility-tracker](ai-visibility-tracker/SKILL.md) | [AI Visibility Tracker: ChatGPT](https://apify.com/xsi/ai-visibility-tracker) | Measures brand mentions in AI answers: whether a brand is mentioned, ranked and cited when buyers' prompts are sent to AI models, with share of voice against named competitors, citations, sentiment and run-to-run changes, through model APIs (the user's own keys, or the Apify OpenRouter gateway) | $0.008 per `prompt-check` (FREE plan) |
| [domain-rdap-checker](domain-rdap-checker/SKILL.md) | [Domain Availability Checker: RDAP Lookup & Expiry](https://apify.com/xsi/domain-rdap-checker) | Checks domains against the official registry RDAP service (IANA bootstrap) with a DNS fallback: available or registered, registrar, creation and expiry dates, days to expiry, status codes and nameservers. Also generates keyword x TLD combinations | $0.0004 per `domain-checked` (FREE plan) |
| [google-ads-transparency](google-ads-transparency/SKILL.md) | [Google Ads Transparency Center Scraper & API + MCP](https://apify.com/xsi/google-ads-transparency) | Returns the Google ads a company runs, from the public Google Ads Transparency Center, as flat rows: headline, description, CTA, landing and YouTube URLs, first/last shown dates, days active, winning ads, new launches, optional EU DSA impressions per country, and a monitor mode for new or stopped ads | $0.001 per `ad` (FREE plan) |
| [tech-stack-detector](tech-stack-detector/SKILL.md) | [Tech Stack Detector: BuiltWith & Wappalyzer Alternative](https://apify.com/xsi/tech-stack-detector) | Detects what technologies a website runs (7,700+ fingerprints: CMS, e-commerce, analytics, ads, CRM, chat, payments, CDN, hosting) with versions and evidence, plus email provider, SPF-listed tools and DNS host. A BuiltWith/Wappalyzer-style lookup in bulk | $0.0012 per `site-analyzed` (FREE plan) |
| [website-brand-kit](website-brand-kit/SKILL.md) | [Website Brand Kit: Logo, Colors, Fonts & Socials](https://apify.com/xsi/website-brand-kit) | Extracts a company's brand kit from its public homepage: logo, favicon, apple-touch and manifest icons, og:image, primary and secondary colours, fonts, company name, tagline and company social profiles | $0.001 per `brand-extracted` (FREE plan) |

Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.

Archive (not featured, still on the Apify Store): [pdf-to-markdown](pdf-to-markdown/SKILL.md), [rss-feed-reader](rss-feed-reader/SKILL.md), [sitemap-url-extractor](sitemap-url-extractor/SKILL.md), [website-screenshot-api](website-screenshot-api/SKILL.md).

Prices change: each skill states the date it was read. Website: https://tools.xsi-ai.com/skills/
