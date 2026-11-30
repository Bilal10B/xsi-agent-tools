---
name: rss-feed-reader
description: "Reads RSS, Atom and JSON feeds in bulk (or finds the feed from a website URL) and returns only the items not seen in previous runs, with title, link, ISO date, author, summary, content text, image and categories, plus keyword and date filters. Use for news or blog monitoring, content pipelines and agent digests where only new articles matter."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/rss-feed-reader
  store-url: https://apify.com/xsi/rss-feed-reader
  pricing-checked: "2026-11-30 09:45 Europe/Brussels"
---

# RSS Feed Reader: Only New Items (RSS, Atom, JSON)

Apify Actor `xsi/rss-feed-reader` by xsi. Store page: https://apify.com/xsi/rss-feed-reader

RSS feed reader for RSS, Atom and JSON Feed in bulk: give feed URLs or a website and the feed is found. Returns only items not seen since the last run: title, link, date, author, summary, content. Keyword and date filters. $0.30 per 1,000 new items, no start fee, failed and unchanged feeds free.

## When to use it

- Monitoring many blogs or news sites and getting only new articles since the last run (keep the same `stateStore` on every scheduled run).
- An agent needs the latest posts of a site and only has its homepage URL (feed discovery).

## When not to use it

- You need the full text of each article page: content comes from the feed only.
- Paywalled or login-only feeds, or Google News RSS (out of scope per the README).

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/rss-feed-reader` (it then appears as the tool `xsi--rss-feed-reader`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/rss-feed-reader"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/rss-feed-reader",
  "input": {
    "feeds": [
      "https://feeds.bbci.co.uk/news/rss.xml",
      "https://news.ycombinator.com"
    ],
    "keywords": [
      "AI",
      "security"
    ],
    "keywordMode": "any"
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: `feeds`. The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~rss-feed-reader/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~rss-feed-reader`, `pricingInfos`) on 2026-11-30 09:45 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `new-item` | New article returned | FREE $0.0003 / BRONZE $0.00025 / SILVER $0.0002 / GOLD $0.00015 / PLATINUM $0.00015 / DIAMOND $0.00015 | One new unique article or item returned from a feed (title, link, ISO date, author, summary, content text, image, categories). Failed feeds, unchanged feeds (HTTP 304), items already seen in a previous run, items removed by your keyword or date filters, and duplicates are free. |

On the FREE plan, 1,000 `new-item` events cost $0.3. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- **Content comes from the feed**, not from a crawl of each article page. If a site only puts a standfirst in the feed, that is what you get (`contentText` / `contentHtml`). We do not fetch the article (and we do not ignore `robots.txt` to do so).
- We do **not** open login-only or paywalled feeds, and we never bypass a CAPTCHA or bot wall.
- Google News RSS is out of scope (`news.google.com` robots.txt disallows `/rss`).
- “Only new items” needs the same `stateStore` name on every run of the schedule. An empty name disables persistence and every run returns the current items (and charges them).
- On the first run we return up to `maxItemsPerFeed` newest items, and we remember *every* item currently in the feed so older ones are not billed later as “new”.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
