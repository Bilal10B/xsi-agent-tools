---
name: domain-rdap-checker
description: "Checks domains against the official registry RDAP service (IANA bootstrap) with a DNS fallback: available or registered, registrar, creation and expiry dates, days to expiry, status codes and nameservers. Also generates keyword x TLD combinations. Use when checking domain availability in bulk, finding when domains expire, or naming a brand across TLDs. No WHOIS scraping, no personal contacts."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/domain-rdap-checker
  store-url: https://apify.com/xsi/domain-rdap-checker
  pricing-checked: "2026-11-30 11:17 Europe/Brussels"
---

# Domain Availability Checker: RDAP Lookup & Expiry

Apify Actor `xsi/domain-rdap-checker` by xsi. Store page: https://apify.com/xsi/domain-rdap-checker

Domain availability and expiry check from official registry RDAP (WHOIS successor, 1,200+ TLDs): available or registered, registrar, created/expiry dates, days to expiry, status codes, nameservers. Keyword × TLD generator, DNS fallback. $0.40/1K, no start fee, failures free. No personal contacts.

## When to use it

- Bulk domain availability checks, or a brand name tried across several TLDs (`keywords` + `tlds`).
- Finding a domain's registrar, creation and expiry date, status codes or nameservers from the official registry.

## When not to use it

- You need registrant or contact details: the Actor never returns them.
- TLDs without an official RDAP service (for example .de, .io, .co): a quiet DNS answer stays `unknown` instead of `available`.
- You want to buy the domain: 'available' is a point-in-time registry answer, not a registration cart.

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/domain-rdap-checker` (it then appears as the tool `xsi--domain-rdap-checker`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/domain-rdap-checker"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/domain-rdap-checker",
  "input": {
    "keywords": [
      "acme",
      "acmehq"
    ],
    "tlds": [
      "com",
      "ai",
      "dev",
      "org"
    ]
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: none (see the input schema). The example uses only fields from the Actor's input schema (default build, read 2026-11-30).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~domain-rdap-checker/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~domain-rdap-checker`, `pricingInfos`) on 2026-11-30 11:17 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.01.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `domain-checked` | Domain checked | FREE $0.0004 / BRONZE $0.00035 / SILVER $0.0003 / GOLD $0.00025 / PLATINUM $0.00025 / DIAMOND $0.00025 | One domain with a definite answer: available (registry RDAP not found) or registered (RDAP record or DNS records). Invalid names, duplicates, TLDs with no official RDAP when DNS also has no records, timeouts and errors are free. No start fee. |

On the FREE plan, 1,000 `domain-checked` events cost $0.4. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- **It will not mark a name `available` without a registry RDAP not-found answer.** On `.be`, `.de`, `.io`, `.co`, `.eu` and other TLDs that are not in the IANA RDAP bootstrap, a quiet DNS answer stays `unknown` and is free. This is deliberate: NXDOMAIN is not a registry allocation.
- **It will not query WHOIS** (port 43 or web). Several competitors do; many WHOIS terms forbid bulk harvesting, and WHOIS often contains personal contacts.
- **It will not return registrant, admin, technical or abuse contacts**, even if the registry still publishes them. Registrar name and IANA ID only.
- **It will not bypass rate limits or CAPTCHAs.** If a registry keeps answering 429 after retries, that name is `unknown` and free (unless DNS already proved it is registered).
- **It is not a live registration cart.** "Available" means the registry RDAP said not found at that moment; a name can be taken a second later.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-30). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/xsi-hq/xsi-agent-tools/issues
