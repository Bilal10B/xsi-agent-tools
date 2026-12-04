---
name: ad-signals-clay
description: "Checks whether a company (by domain) is running Google Ads and returns one flat row per domain: running or not, ad count range, formats, first/last seen, new launches, advertiser name and Transparency Center link. Use when enriching a lead or account list (Clay, n8n, Make, CRM) with a yes/no Google Ads signal per domain."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/ad-signals-clay
  store-url: https://apify.com/xsi/ad-signals-clay
  pricing-checked: "2026-11-30 11:17 Europe/Brussels"
---

# Google Ads Checker: Is This Company Running Ads?

Apify Actor `xsi/ad-signals-clay` by xsi. Store page: https://apify.com/xsi/ad-signals-clay

Check if a company runs Google Ads: one domain in, one flat row out from Google's Ads Transparency Center: running or not, ad count range, formats, active and new ads, first/last seen, advertiser name and link. For Clay, n8n, Make and AI agents. $3 per 1,000 domains, errors free.

## When to use it

- You have a list of company domains and need one row per domain saying whether it runs Google Ads, with counts, formats and recency.
- Lead scoring or account enrichment in Clay, n8n, Make or a CRM, where a flat row per domain is easier than a list of ads.

## When not to use it

- You need the ads themselves (headlines, copy, YouTube URLs, EU impressions): use the `google-ads-transparency` skill instead.
- You need spend figures: Google publishes ad counts as ranges only, not spend.

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/ad-signals-clay` (it then appears as the tool `xsi--ad-signals-clay`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/ad-signals-clay"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/ad-signals-clay",
  "input": {
    "domains": [
      "hubspot.com",
      "notion.so",
      "linear.app"
    ],
    "region": "anywhere"
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: none (see the input schema). The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~ad-signals-clay/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~ad-signals-clay`, `pricingInfos`) on 2026-11-30 11:17 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `domain-checked` | Domain checked | FREE $0.003 / BRONZE $0.0027 / SILVER $0.0023 / GOLD $0.002 / PLATINUM $0.002 / DIAMOND $0.002 | One valid domain checked in the Google Ads Transparency Center, returned as one flat row, whether the company runs ads (is_running_ads: true) or not (false). Rows with a technical error (timeout, Google refusal, invalid or non-existent domain) are free. |

On the FREE plan, 1,000 `domain-checked` events cost $3. Pay per result: Apify tools remain billed per result by Apify; volume discount tiers require a paid Apify plan. An xsi monitoring and audit offer is in preparation via Polar; there is no payment link until the Polar checkout is live. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- Data comes from Google's public Ads Transparency Center. Google publishes ad counts as ranges; we never invent numbers.
- Formats, active/winning/new counts and dates are computed on the most recent `maxAdsScanned` ads (default 50), not on every ad of very large advertisers. `ads_reported_min/max` is Google's total.
- Google matches ads to a domain by the website shown in the ad. Resellers, agencies or marketplaces' sellers can appear on a big platform's domain (example: on craigslist.org the ads found were from a towing company advertising its listing). Check `advertisers_count` and `advertiser_name` before concluding.
- `is_running_ads: false` means no ad is listed for that domain (and country) in the Transparency Center at check time.
- Requests go through Apify Residential proxy by default. Google sometimes refuses requests; those rows are free and can be retried.
- Personal data: the Transparency Center lists advertisers (mostly companies). Use the results in line with GDPR and your local law.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
