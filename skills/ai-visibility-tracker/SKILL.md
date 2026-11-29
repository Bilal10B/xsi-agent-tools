---
name: ai-visibility-tracker
description: "Measures whether a brand is mentioned, ranked and cited when buyers ask AI assistants (OpenAI models, Perplexity, Gemini, Claude) a set of prompts, with share of voice against named competitors, citations, sentiment and run-to-run changes, through the official APIs and the user's own LLM API keys. Use for GEO/AEO tracking: 'does ChatGPT recommend my brand?', AI share of voice, or monitoring changes over time."
license: MIT
compatibility: Needs the Apify MCP server (https://mcp.apify.com) or the Apify API, and an Apify account (runs are paid per event).
metadata:
  publisher: xsi
  actor: xsi/ai-visibility-tracker
  store-url: https://apify.com/xsi/ai-visibility-tracker
  pricing-checked: "2026-11-29 16:58 Europe/Brussels"
---

# AI Visibility Tracker: ChatGPT, Perplexity, Gemini

Apify Actor `xsi/ai-visibility-tracker` by xsi. Store page: https://apify.com/xsi/ai-visibility-tracker

Track if ChatGPT, Perplexity, Gemini or Claude mention, rank and cite your brand: share of voice, citations, sentiment, changes. BYOK or Apify OpenRouter gateway, no provider keys. OpenRouter billed extra by Apify (~$0.075/check on Free, less on paid). $8/1,000 checks + model usage, errors free.

## When to use it

- A user asks whether ChatGPT, Perplexity, Gemini or Claude recommend their brand for buyer questions, and how they compare with competitors.
- Recurring AI-search (GEO/AEO) monitoring with the same prompts, using monitor mode.

## When not to use it

- The user has no API key for any of the engines: the Actor calls the providers with the user's own keys and the LLM usage is billed by them.
- You need what one person sees in the consumer ChatGPT/Gemini apps: API answers differ from the apps (no personalisation or memory).
- You only need to know if crawlers can technically read a site: use `agent-readiness-audit`.

## How to call it through the Apify MCP server

Connect the Apify MCP server with this Actor pinned as its own tool: `https://mcp.apify.com?tools=xsi/ai-visibility-tracker` (it then appears as the tool `xsi--ai-visibility-tracker`), or use the default tools and run it with `call-actor`.

1. Optional: `fetch-actor-details` with `{"actor": "xsi/ai-visibility-tracker"}` to read the current input schema, README and pricing.
2. Run it with `call-actor`. Run limits go in `callOptions`, not in the Actor input; `maxTotalChargeUsd` caps what the run can charge.

```json
{
  "actor": "xsi/ai-visibility-tracker",
  "input": {
    "brand": "Notion",
    "brandDomain": "notion.so",
    "competitors": [
      "Coda | coda.io",
      "Confluence | atlassian.com"
    ],
    "prompts": [
      "What is the best wiki tool for a startup?"
    ],
    "engines": [
      "perplexity"
    ],
    "perplexityApiKey": "<the user's Perplexity API key>"
  },
  "waitSecs": 30,
  "callOptions": {
    "maxTotalChargeUsd": 0.5
  }
}
```

3. `call-actor` returns the run status and storage IDs, not the results. Read them with `get-dataset-items` and the run's `datasetId` (supports `limit`, `offset`, `fields`). If the run is not finished within `waitSecs` (0-45 s), poll it with `get-actor-run`; for long jobs start with `waitSecs: 0`.

Required input fields: `brand`, `prompts`. The example uses only fields from the Actor's input schema (default build, read 2026-11-29).

Plain HTTP alternative: `POST https://api.apify.com/v2/acts/xsi~ai-visibility-tracker/run-sync-get-dataset-items` with the same input as JSON and `Authorization: Bearer <APIFY_TOKEN>`.

API keys are secret inputs. Don't paste a key into chat logs you keep; when the run is recurring, save the input as an Apify task (`create-actor-task`) so the key is stored encrypted by Apify.

## Price (pay per event)

Read from the public Apify API (`https://api.apify.com/v2/acts/xsi~ai-visibility-tracker`, `pricingInfos`) on 2026-11-29 16:58 Europe/Brussels. Pricing model `PAY_PER_EVENT`, in effect since 2026-11-26. Prices are per event, in USD, by Apify plan (FREE, BRONZE, SILVER, GOLD, PLATINUM, DIAMOND). There is no start event. Minimum value for `maxTotalChargeUsd`: $0.05.

| Event | Title | Price per event | What is charged / free |
|---|---|---|---|
| `prompt-check` | Prompt check | FREE $0.008 / BRONZE $0.0072 / SILVER $0.0064 / GOLD $0.006 / PLATINUM $0.006 / DIAMOND $0.006 | One prompt answered by one AI engine (one sample) and analysed: brand and competitor mentions, rank, list position, citations, sentiment. LLM usage is billed separately by the provider to your own API key. Failed calls (rejected key, quota, timeout, provider error, empty answer) are free. |

On the FREE plan, 1,000 `prompt-check` events cost $8. Prices can change with Apify's notice period: check the Store page or `fetch-actor-details` before a large run.

## Limits

- **API answers are not identical to the consumer apps.** ChatGPT, Gemini, Claude or Perplexity apps add personalisation, memory, location and their own system prompts; the APIs don't. This Actor measures what the official API with web search answers to a neutral request, including when that API is reached through Apify's OpenRouter gateway. It is a consistent, repeatable sample, not a screenshot of one user's app. Tools that read the consumer interface do it by automating those apps; we deliberately don't (terms of service).
- **Answers vary between asks.** Use `samplesPerPrompt` (2–5) and enough prompts before drawing conclusions. A rank in one answer means little; a mention rate over 50+ answers means more.
- **Your prompts drive the result.** Nobody knows exactly what users type into AI assistants. Use questions real buyers ask (sales calls, support tickets, Search Console queries) in their language. `search_queries` shows how the engines rephrase them.
- Brand matching is lexical (whole words + aliases + domain), not entity resolution. Add aliases for nicknames and product names; avoid aliases that are common words.
- Perplexity calls go to Perplexity's supported **Agent API** (`/v1/agent`) with its `web_search` tool. Old model names still work: `sonar` → `perplexity/sonar`, `sonar-pro` → effort `fast`, `sonar-reasoning-pro` → `low`, `sonar-deep-research` → `high`. You can also use an effort level or any Agent API model id (e.g. `openai/gpt-6.2-sol`). Answers are capped at 2,000 output tokens. Set `perplexityApi: "sonar"` to keep the legacy Sonar endpoint exactly as before.
- Perplexity always searches; `webSearch: false` affects the other engines. Claude web search must be enabled in your Anthropic organization.
- Default models in **BYOK** mode: `gpt-6-luna`, `sonar`, `gemini-3.8-flash`, `claude-haiku-5-5`, the low-cost models with web search, checked against each provider's public model list on 26 Nov 2026. Default models in **OpenRouter** mode: `openai/gpt-4.1-nano`, `perplexity/sonar`, `google/gemini-3.1-flash-lite`, `anthropic/claude-haiku-5.5` — the cheapest official-family models with documented native web search on OpenRouter as of 29 Nov 2026. We request native search (`engine: native`). Override them in *Models (advanced)*.
- **Model fallback (on by default):** if a model name is unknown, renamed or retired, the check is retried once with the default model. The row shows `model_requested` and `model_fallback: true`, and the log warns you. A dead model is tried only once per run, not for every prompt. Set `modelFallback: false` to get a free `model_not_found` row instead.

## Facts about this tool

- Public on the Apify Store; users in the last 30 days: 0 (API, 2026-11-29). It is a new tool without reviews yet.
- Source of every fact in this file: the Actor's Store page and README, and the public Apify API. Report errors at https://github.com/Bilal10B/xsi-agent-tools/issues
