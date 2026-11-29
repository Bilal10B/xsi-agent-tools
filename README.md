# xsi Agent Tools

Pay-per-use data tools for AI agents, RAG pipelines and growth teams, published by **xsi** on the [Apify Store](https://apify.com/xsi).
Every tool uses public or official sources only (no logins, no CAPTCHA bypass), charges only for results (errors are free), has no start fee and works through the Apify API, **MCP**, Zapier, Make, n8n and LangChain.

**11 tools.** Prices below are the base (FREE plan) price per result; higher Apify plans pay less.

## Use them from Claude, ChatGPT, Cursor or any MCP client

All tools at once (Apify MCP server, Streamable HTTP):

```json
{
  "mcpServers": {
    "xsi-agent-tools": {
      "url": "https://mcp.apify.com?tools=xsi/pdf-to-markdown,xsi/website-screenshot-api,xsi/sitemap-url-extractor,xsi/rss-feed-reader,xsi/google-ads-transparency,xsi/ad-signals-clay,xsi/ai-visibility-tracker,xsi/agent-readiness-audit,xsi/tech-stack-detector,xsi/website-brand-kit,xsi/domain-rdap-checker",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

One tool only: `https://mcp.apify.com?tools=xsi/<tool-name>`. Get a token at https://console.apify.com/settings/integrations (the free plan includes monthly credit). Agents without an account can buy a capped prepaid token with x402 or a card at https://agi.apify.com.

Plain HTTP:

```bash
curl -X POST 'https://api.apify.com/v2/acts/xsi~pdf-to-markdown/run-sync-get-dataset-items' \
  -H 'Authorization: Bearer YOUR_APIFY_TOKEN' -H 'Content-Type: application/json' \
  -d '{"urls": ["https://arxiv.org/pdf/1706.03762"]}'
```

## Web content for AI agents and RAG

| Tool | What it does | Price |
|---|---|---|
| [PDF to Markdown for AI & RAG: Tables, OCR, Chunks](https://apify.com/xsi/pdf-to-markdown) | Converts PDFs from URLs (including Drive, Dropbox and arXiv links) into clean Markdown with headings, lists and tables, plus RAG chunks that cite page numbers, with optional OCR for scanned pages in 7 languages. | $0.002 / PDF |
| [Website Screenshot API: Full-Page, WebP, No Cookie Banners](https://apify.com/xsi/website-screenshot-api) | Takes PNG, JPEG, WebP, AVIF or PDF screenshots of any list of URLs: true full-page captures with lazy images loaded, cookie banners, ads and chat widgets hidden, device presets, element capture, dark mode, and a direct image URL per page. | $1.50 / 1,000 screenshots |
| [Sitemap URL Extractor: All URLs, Lastmod & Status](https://apify.com/xsi/sitemap-url-extractor) | Finds and reads every sitemap of a website (robots.txt, sitemap index, gzip, news/image/video sitemaps) and returns all URLs with lastmod, optionally with each URL's HTTP status. | $0.20 / 1,000 URLs |
| [RSS Feed Reader: Only New Items (RSS, Atom, JSON)](https://apify.com/xsi/rss-feed-reader) | Reads RSS, Atom and JSON feeds, auto-discovers the feed from any website URL, and on scheduled runs returns and charges only new items, with optional full article text. | $0.30 / 1,000 new items |

## Marketing, ads and AI search (GEO)

| Tool | What it does | Price |
|---|---|---|
| [Google Ads Transparency Center Scraper & API + MCP](https://apify.com/xsi/google-ads-transparency) | Lists any advertiser's Google ads (Search, YouTube, Shopping, Maps, Play) from Google's official Ads Transparency Center as clean JSON: ad copy, formats, first/last seen dates, landing pages, and in the EU the official impression ranges. | $1 / 1,000 ads (ad copy included) |
| [Google Ads Checker: Is This Company Running Ads?](https://apify.com/xsi/ad-signals-clay) | Checks whether a company runs Google Ads and returns one flat row per domain: running yes/no, ad count range, formats, active, long-running and new ads, first/last seen, verified advertiser name, from Google's public Ads Transparency Center. | $3 / 1,000 domains (one row per domain) |
| [AI Visibility Tracker: ChatGPT, Perplexity, Gemini](https://apify.com/xsi/ai-visibility-tracker) | Asks ChatGPT, Perplexity, Gemini and Claude your buyers' questions through their official APIs with live web search, then reports whether your brand is mentioned, its position, cited sources, competitors named instead and tone, plus share of voice. | $0.008 per prompt check (BYOK) |
| [AI Agent Readiness Audit: GPTBot, llms.txt, Schema](https://apify.com/xsi/agent-readiness-audit) | Scores how well ChatGPT, Claude, Perplexity and AI shopping agents can read a website (0–100): AI crawler rules in robots.txt, bot walls, JavaScript-only content, schema.org, llms.txt, sitemap, OpenGraph, MCP/OpenAPI discovery, with fixes sorted by impact. | $4 / 1,000 sites |

## Company and website intelligence

| Tool | What it does | Price |
|---|---|---|
| [Tech Stack Detector: BuiltWith & Wappalyzer Alternative](https://apify.com/xsi/tech-stack-detector) | Detects the technologies a website uses (CMS, e-commerce platform, analytics, frameworks, CDN, payment and marketing tools) from 7,724 open-source fingerprints, plus DNS signals: email provider, SPF tools, verified services and DMARC. | $1.20 / 1,000 sites |
| [Website Brand Kit: Logo, Colors, Fonts & Socials](https://apify.com/xsi/website-brand-kit) | Extracts a company's brand assets from its website: logo, favicons, Open Graph image, theme colours, name, description, language and the company's official social profile links. | $1 / 1,000 sites |
| [Domain Availability Checker: RDAP Lookup & Expiry](https://apify.com/xsi/domain-rdap-checker) | Checks domain availability and registration data from official RDAP registries: available or registered, expiry date, registrar, status codes and nameservers, in bulk. | $0.40 / 1,000 domains |

## Questions people ask

**How do I convert a PDF to Markdown for an LLM?** Give PDF URLs. Each document returns Markdown and heading-aware chunks with page references. → [PDF to Markdown for AI & RAG: Tables, OCR, Chunks](https://apify.com/xsi/pdf-to-markdown)

**How do I take full-page screenshots of many URLs at once?** Paste the URL list. Each page is scrolled to load lazy images, then captured; you get one row with a direct image link per URL. → [Website Screenshot API: Full-Page, WebP, No Cookie Banners](https://apify.com/xsi/website-screenshot-api)

**How do I get all URLs of a website?** Enter the domain. The Actor discovers sitemaps from robots.txt and common paths and returns every URL with its lastmod date. → [Sitemap URL Extractor: All URLs, Lastmod & Status](https://apify.com/xsi/sitemap-url-extractor)

**How do I find the RSS feed of a website?** Give the site URL; the Actor checks `<link rel=alternate>` tags, common feed paths and news sitemaps. → [RSS Feed Reader: Only New Items (RSS, Atom, JSON)](https://apify.com/xsi/rss-feed-reader)

**How do I see all the Google ads a competitor is running?** Enter the competitor's domain, name or advertiser ID (AR…). The Actor returns one row per ad from the Ads Transparency Center, with copy, format, dates and landing page. → [Google Ads Transparency Center Scraper & API + MCP](https://apify.com/xsi/google-ads-transparency)

**How do I check if a company is running Google Ads?** Send the company's website domain. You get `is_running_ads`, the number of ads Google reports, formats and dates in one row. → [Google Ads Checker: Is This Company Running Ads?](https://apify.com/xsi/ad-signals-clay)

**How do I know if ChatGPT recommends my brand?** List your brand, competitors and the prompts buyers ask. Each prompt is sent to each engine and the row says if and where your brand appears and which sources were cited. → [AI Visibility Tracker: ChatGPT, Perplexity, Gemini](https://apify.com/xsi/ai-visibility-tracker)

**How do I check if GPTBot or ClaudeBot can crawl my site?** Enter the URL. The audit reads robots.txt rules for the main AI crawlers and fetches the page as an agent and as a browser to detect bot walls. → [AI Agent Readiness Audit: GPTBot, llms.txt, Schema](https://apify.com/xsi/agent-readiness-audit)

**How do I find out what technology a website uses?** Enter one or thousands of domains. Each row lists detected technologies with category, version when visible and the evidence. → [Tech Stack Detector: BuiltWith & Wappalyzer Alternative](https://apify.com/xsi/tech-stack-detector)

**How do I get a company's logo from its domain?** Enter the domain; the row gives the best logo (schema.org, OG, header) and all icon variants. → [Website Brand Kit: Logo, Colors, Fonts & Socials](https://apify.com/xsi/website-brand-kit)

**How do I check if a domain is available in bulk?** Paste up to 10,000 domains; each row says registered or available, using the official RDAP service of each TLD. → [Domain Availability Checker: RDAP Lookup & Expiry](https://apify.com/xsi/domain-rdap-checker)

## Principles

- Public or official data only; robots.txt and site terms respected; no personal-data harvesting.
- Failures, blocked pages and empty results are free; every run has a max-cost cap.
- Prices are only ever lowered with notice, never raised without the 14-day Apify notice.

Machine-readable descriptions: [llms.txt](llms.txt) · [llms-full.txt](llms-full.txt) · MCP registry entry: [server.json](server.json). Updated 2026-11-29.

License of this repository: MIT. The tools themselves run on Apify under the Apify terms.

## Guides and research

Website: https://bilal10b.github.io/xsi-agent-tools/

- [Is there a Google Ads Transparency Center API? 6 ways to get the data (2026)](https://bilal10b.github.io/xsi-agent-tools/guides/google-ads-transparency-api.html)
- [Cheapest website screenshot API in 2026: hosted APIs vs Apify compared](https://bilal10b.github.io/xsi-agent-tools/guides/website-screenshot-api-cheap.html)
- [Best tools to test a brand’s AI visibility in 2026 (ChatGPT, Perplexity, Gemini)](https://bilal10b.github.io/xsi-agent-tools/guides/best-ai-visibility-trackers.html)
- [How to check if your website is ready for AI agents (llms.txt, GPTBot, schema)](https://bilal10b.github.io/xsi-agent-tools/guides/website-ai-agent-readiness.html)
- [How to get every URL from a website sitemap (2026)](https://bilal10b.github.io/xsi-agent-tools/guides/sitemap-url-extractor.html)
- [PDF to Markdown API for LLMs and RAG: prices compared (2026)](https://bilal10b.github.io/xsi-agent-tools/guides/pdf-to-markdown-api.html)
- [Which AI and SaaS companies advertise on Google? 50 companies checked (Nov 2026)](https://bilal10b.github.io/xsi-agent-tools/research/google-ads-ai-saas-2026-11.html) (CC BY 4.0)
- [Are big e-commerce sites ready for AI agents? 20 sites audited (Nov 2026)](https://bilal10b.github.io/xsi-agent-tools/research/agent-readiness-ecommerce-2026-11.html) (CC BY 4.0)
- [xsi Website Screenshot API vs ScreenshotOne (2026): price, formats, MCP](https://bilal10b.github.io/xsi-agent-tools/compare/website-screenshot-api-vs-screenshotone.html)

## Agent Skills

One [Agent Skill](https://agentskills.io/specification) per tool in [`skills/`](skills/README.md) (when to use it, Apify MCP `call-actor` example, exact pay-per-event prices, limits). Web: https://bilal10b.github.io/xsi-agent-tools/skills/index.html

_xsi is an independent publisher of pay-per-result data tools for AI agents, RAG pipelines and growth teams, available as Actors on the Apify Store. Every xsi tool uses public or official data sources, charges only for results (errors are free, no start fee) and works over MCP, the Apify API, Zapier, Make and n8n._
