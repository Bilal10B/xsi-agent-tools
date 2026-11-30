---
name: google-ads-transparency
description: "Returns the Google ads a company runs, from the public Google Ads Transparency Center, as flat rows: headline, description, CTA, landing and YouTube URLs, first/last shown dates, days active, winning ads, new launches, optional EU DSA impressions per country, and a monitor mode for new or stopped ads. Use for competitor ad research, ad-copy analysis or alerts when a competitor launches Google ads."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/google-ads-transparency
  store-url: https://apify.com/xsi/google-ads-transparency
  pricing-checked: "2026-11-30 09:45 Europe/Brussels"
---

# Google Ads Transparency Center Scraper & API + MCP

Apify Actor `xsi/google-ads-transparency` by xsi. Store page: https://apify.com/xsi/google-ads-transparency

[$1 per 1,000 ads, ad copy included, errors free] Google Ads Transparency Center scraper & API: give a website, get its Google ads as flat rows: headline, CTA, YouTube URL, days active, winning ads, new launches, promo codes, stopped-ad alerts, EU impressions. MCP, Clay, n8n ready.

## When to use it

- Competitor research: 'show me the Google ads nike.com is running in the US', winning (long-running) ads, new launches.
- Monitoring a competitor's new or stopped ads on a schedule (`mode: "monitor"`).
- EU ad reach: impressions per country and targeting criteria (`includeDetails: true`, billed as `ad-detail`).

## When not to use it

- You only need a yes/no 'is this company advertising' per domain for a lead list: `ad-signals-clay` returns one cheaper row per domain.
- You need ad spend, clicks or your own account data: the Transparency Center doesn't publish them (Google Ads API covers only your own accounts).

## How to call it over MCP

Preferred: connect the Actor's own remote MCP server, `https://xsi--google-ads-transparency.apify.actor/mcp` (tools `find_advertiser`, `list_ads`, `get_ad_details`, `new_ads_since`; header `Authorization: Bearer <your Apify token>`). It is not part of the xsi-agent-tools bundle. Otherwise, use the Apify MCP server's default tools and run the Actor with `call-actor`:

1. Optional: `fetch-actor-details` with `{"actor": "xsi/google-ads-transparency"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/google-ads-transparency",
  "input": {
    "domain": "nike.com",
    "regions": [
      "US"
    ],
    "maxAdsPerQuery": 20,
    "includeAdText": true
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: none (see the input schema). The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~google-ads-transparency/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

This Actor also runs its own MCP server (tools `find_advertiser`, `list_ads`, `get_ad_details`, `new_ads_since`). Connect it directly, not through the Apify MCP server's `fetch-actor-mcp-tool-list` / `call-actor-mcp-tool`: list its tools without a token at `https://xsi-mcp.xsi-ai.workers.dev/gatc/mcp`, and call them there or at `https://xsi--google-ads-transparency.apify.actor/mcp` with `Authorization: Bearer <your Apify token>`. Each successful MCP tool call is billed as `mcp-tool-call` on top of the ads returned.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~google-ads-transparency`, `pricingInfos`) on 2026-11-30 09:45 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `ad` | Ad | FREE $0.001 / BRONZE $0.0009 / SILVER $0.0008 / GOLD $0.0007 / PLATINUM $0.0007 / DIAMOND $0.0007 | One ad returned as a flat row, ad copy included: headline, description, CTA, visible/landing URL, YouTube URL, first/last shown dates, daysActive, isWinningAd. Volume discounts on Apify BRONZE/SILVER/GOLD plans. |
| `ad-detail` | Ad with EU DSA details | FREE $0.0015 / BRONZE $0.0013 / SILVER $0.0012 / GOLD $0.001 / PLATINUM $0.001 / DIAMOND $0.001 | One ad with EU DSA details (replaces 'ad'): all variants, topic, countries, EU impressions per country/platform, audience-selection criteria, ad copy included. |
| `ad-text` | OCR ad copy (image-only text ads) | $0.001 on every plan | Headline/description read with OCR from a text ad that Google keeps only as an image (textFromImage: true). Only charged when OCR finds readable text; copy read from Google's preview is included in the ad price. |
| `media-file` | Media file saved | $0.002 on every plan | One ad image, Shopping product image or YouTube thumbnail saved to the run's storage with a public link. Only charged for files actually saved; the same file is never billed twice in a run. |
| `advertiser` | Advertiser | $0.002 on every plan | One advertiser record (ID, legal name, country, ad count ranges). |
| `new-ad-alert` | New ad alert | $0.005 on every plan | One newly detected ad in monitor mode, with EU DSA details and ad copy. The first (baseline) run sends no alerts. |
| `monitor-check` | Monitored target checked | $0.001 on every plan | One advertiser/website checked for new ads in one country (monitor mode), including the baseline run. A check that fails is not billed. |
| `mcp-tool-call` | MCP tool call | $0.003 on every plan | One successful MCP tool call (ads returned are billed as 'ad', details as 'ad-detail'); empty answers are free. |

On the FREE plan, 1,000 `ad` events cost $1. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- Google publishes no official API for the Transparency Center; data comes from its public pages. Ad copy is fetched within a time budget, so headline coverage varies (the README's measured runs of 26 Nov 2026 show 1 to 15 headlines per 25 ads).
- Run time depends on how fast Google serves ad previews: the README measured 23-61 s for nike.com and 114-213 s for 5 websites on 26 Nov 2026. With `call-actor` and the default `waitSecs` (30), check the run with `get-actor-run` if it is not finished.
- Video and image ads have no text headline in Google's preview.
- Empty results, duplicates and failed runs are free.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 1 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
