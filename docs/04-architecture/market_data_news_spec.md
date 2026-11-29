# Market Data and News Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Market data requirements

- Provider adapter for instruments, quotes, charts, indices, movers and fundamentals.
- Cache public read-heavy data within licensing/rate-limit constraints.
- Include data timestamp, provider/source and delay notice where needed.
- Handle missing/stale data with visible UI states.

## News requirements

- Attribute source and publish time.
- Deduplicate similar stories.
- Flag if news is portfolio-related or market-wide.
- Do not allow AI to invent news; AI summaries must cite retrieved items.
