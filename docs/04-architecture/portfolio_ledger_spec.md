# Portfolio and Ledger Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Portfolio model

Portfolio should be calculated from trades, holdings snapshots, prices and ledger events. Never rely only on UI state or provider display output.

## Calculations

| Metric | Inputs | Notes |
| --- | --- | --- |
| Position quantity | Trades/fills and corporate actions. | Corporate actions need later extension. |
| Average price | Trade fills, fees policy. | Document fee inclusion policy. |
| Current value | Quantity and latest quote. | Show timestamp and source. |
| Unrealized P/L | Current value minus cost basis. | Explain positive/negative clearly. |
| Realized P/L | Closed trade lots. | Tax handling requires separate review. |
| Allocation | Position value by asset/sector. | Use normalized categories. |


## Audit

Portfolio changes from trades, imports, provider sync or manual adjustments must be traceable.
