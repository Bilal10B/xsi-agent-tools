---
name: website-screenshot-api
description: "Takes screenshots of web pages in bulk: true full-page captures with lazy images loaded, cookie banners, ads and chat widgets hidden by default, desktop/laptop/tablet/mobile, element capture, PNG/JPEG/WebP/AVIF or PDF, dark mode, your own cookies and headers, returned as direct image URLs. Use when an agent or vision model needs to see a page, archive it, or compare pages visually."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/website-screenshot-api
  store-url: https://apify.com/xsi/website-screenshot-api
  pricing-checked: "2026-11-30 09:45 Europe/Brussels"
---

# Website Screenshot API: Full-Page, WebP, No Cookie Banners

Apify Actor `xsi/website-screenshot-api` by xsi. Store page: https://apify.com/xsi/website-screenshot-api

Bulk full-page screenshots of any URL as PNG, JPEG, WebP, AVIF or PDF. Cookie banners, ads and chat bubbles hidden (EasyList filter lists), lazy images loaded, devices, cookies, headers, custom JS. Failed pages free. One-call image API, MCP-ready. $1.50 per 1,000 screenshots.

## When to use it

- An agent needs a picture of one or many public pages to pass to a vision model, or a PDF of a page (`format: "pdf"`, same price).
- Visual monitoring or archiving of landing pages without cookie banners.

## When not to use it

- CAPTCHAs or bot walls: they are reported as `blocked` (free) and never bypassed. For a login page of a site you may access, pass your own `cookies`/`headers`.
- Capturing from a chosen country or through proxies: not offered.
- Consent gates on a separate page (`consent_gate`): the Actor won't accept cookies on the user's behalf.

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/website-screenshot-api` (it then appears as the tool `xsi--website-screenshot-api`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/website-screenshot-api"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/website-screenshot-api",
  "input": {
    "urls": [
      "https://apify.com",
      "https://en.wikipedia.org/wiki/Web_scraping"
    ],
    "fullPage": true,
    "device": "desktop"
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: `urls`. The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~website-screenshot-api/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Independent listings

- [ScreenshotAPIs.com: independent listing of xsi/website-screenshot-api (reviewed 29 Nov 2026 from the Store listing and Apify API; not run or benchmarked by the reviewer)](https://screenshotapis.com/apis/xsi-website-screenshot-api/)

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~website-screenshot-api`, `pricingInfos`) on 2026-11-30 09:45 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `screenshot` | Screenshot saved | FREE $0.0015 / BRONZE $0.0013 / SILVER $0.0011 / GOLD $0.0009 / PLATINUM $0.0009 / DIAMOND $0.0009 | One screenshot image saved and returned with a direct URL. Invalid URLs, duplicates, DNS/connection errors, timeouts, HTTP 4xx/5xx pages, bot walls/CAPTCHAs (reported, never bypassed) and missing selectors are free. |

On the FREE plan, 1,000 `screenshot` events cost $1.5. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- Blocked pages (bot protection, CAPTCHA) are reported and not charged; nothing is bypassed.
- Images are kept in the run's key-value store for your Apify plan's retention period; download them if you need them longer.
- Element capture (`selector`) works with images only, not PDF.
- Hard per-page time limit (`pageTimeoutSecs`, default 45 s).

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
