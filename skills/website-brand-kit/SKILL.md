---
name: website-brand-kit
description: "Extracts a company's brand kit from its public homepage: logo, favicon, apple-touch and manifest icons, og:image, primary and secondary colours, fonts, company name, tagline and company social profiles. Use when an agent needs a company logo or brand colours from a domain (CRM enrichment, generated slides or documents, UI theming), as a Clearbit Logo-style lookup."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/website-brand-kit
  store-url: https://apify.com/xsi/website-brand-kit
  pricing-checked: "2026-11-30 09:35 Europe/Brussels"
---

# Website Brand Kit: Logo, Colors, Fonts & Socials

Apify Actor `xsi/website-brand-kit` by xsi. Store page: https://apify.com/xsi/website-brand-kit

Get a company's brand kit from its website: logo (SVG/PNG), favicon and app icons, og:image, primary and secondary colors, fonts, company name, tagline and social profile links. Bulk, one row per site. $1 per 1,000 websites, no start fee, failures free.

## When to use it

- Getting a logo, icon or brand colours for one or many domains.
- Enriching a company list with name, tagline and official social profiles.

## When not to use it

- Logos or colours that exist only after JavaScript runs, or only on inner pages.
- Using a brand's assets to impersonate it: the README limits use to analysis, enrichment and internal tools.

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/website-brand-kit` (it then appears as the tool `xsi--website-brand-kit`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/website-brand-kit"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/website-brand-kit",
  "input": {
    "urls": [
      "stripe.com",
      "github.com",
      "apify.com"
    ],
    "verifyAssets": true
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: `urls`. The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~website-brand-kit/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~website-brand-kit`, `pricingInfos`) on 2026-11-30 09:35 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `brand-extracted` | Brand kit extracted | FREE $0.001 / BRONZE $0.0009 / SILVER $0.0008 / GOLD $0.0007 / PLATINUM $0.0007 / DIAMOND $0.0007 | One website whose public homepage loaded and returned at least one brand signal (logo, icon, colour, font, company name or company social profile), as one row. Invalid or duplicate inputs, unreachable sites, bot walls (never bypassed), HTTP errors, robots.txt refusals and pages with nothing usable are free. |

On the FREE plan, 1,000 `brand-extracted` events cost $1. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- **No JavaScript.** The Actor reads HTML, linked CSS and the manifest. It does not run the page. Logos or CSS-in-JS tokens that exist only after scripts run can be missed. That is what keeps it fast and cheap.
- **Homepage only** (or the exact URL you give). Assets that appear only on inner pages are not seen.
- Sites behind a bot challenge return `blocked` (free). We never solve CAPTCHAs or bypass protections.
- Raster logo palettes are sampled from PNG (and colours in SVG). JPEG / WebP photos used as `og:image` are not converted into a palette.
- Files stored with `downloadAssets` are kept in the **original** format (SVG, PNG, ICO…). We do not convert ICO/WebP to PNG.
- Font names are the CSS family names the site uses, which can differ from the marketing name.
- Logos, fonts and colours are trademarks of their owners. Use the output for analysis, enrichment and internal tools, not to impersonate a brand.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
