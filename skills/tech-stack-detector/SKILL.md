---
name: tech-stack-detector
description: "Detects what technologies a website runs (7,700+ fingerprints: CMS, e-commerce, analytics, ads, CRM, chat, payments, CDN, hosting) with versions and evidence, plus email provider, SPF-listed tools and DNS host. A BuiltWith/Wappalyzer-style lookup in bulk. Use when asked what a site is built with, or to segment a list of companies by technology."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/tech-stack-detector
  store-url: https://apify.com/xsi/tech-stack-detector
  pricing-checked: "2026-11-30 11:17 Europe/Brussels"
---

# Tech Stack Detector: BuiltWith & Wappalyzer Alternative

Apify Actor `xsi/tech-stack-detector` by xsi. Store page: https://apify.com/xsi/tech-stack-detector

Detect the tech stack of any website in bulk: 7,700+ technologies (CMS, ecommerce, analytics, ads, CRM, chat, payments, CDN, hosting) with versions and evidence, plus email provider, SPF tools and DNS host. A Wappalyzer/BuiltWith alternative. $1.20 per 1,000 sites, no start fee, failures free.

## When to use it

- 'What CMS / analytics / payment provider does this site use?' for one or many domains.
- Sales or market research: segmenting a domain list by technology (`onlyCategories` to keep rows small).

## When not to use it

- Technologies that only load via JavaScript or a tag manager, or appear only on deeper pages: the Actor reads the HTML and headers of the URL given, without a browser.
- Sites behind strong bot protection: they return `blocked` (free).

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/tech-stack-detector` (it then appears as the tool `xsi--tech-stack-detector`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/tech-stack-detector"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/tech-stack-detector",
  "input": {
    "urls": [
      "wordpress.org",
      "allbirds.com",
      "apify.com"
    ],
    "checkDns": true
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: `urls`. The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~tech-stack-detector/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~tech-stack-detector`, `pricingInfos`) on 2026-11-30 11:17 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `site-analyzed` | Website analysed | FREE $0.0012 / BRONZE $0.0011 / SILVER $0.001 / GOLD $0.0008 / PLATINUM $0.0008 / DIAMOND $0.0008 | One website that loaded and where at least one technology (or email/DNS provider) was found, returned as one row. Invalid or duplicate inputs, unreachable sites, bot walls (never bypassed), HTTP errors, robots.txt refusals and sites with nothing detected are free. |

On the FREE plan, 1,000 `site-analyzed` events cost $1.2. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- **No browser:** the Actor reads the HTML and headers, it doesn't run the page's JavaScript. Technologies that only appear after scripts load (some single-page apps, tags injected by a tag manager) can be missed. That's what keeps it fast and cheap.
- **Homepage only** (or the exact URL you give). Technologies used only on deeper pages need those URLs as input.
- Sites behind strong bot protection return `blocked` (free) rather than a full stack.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
