# Data Model and ERD

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Core entities

| Entity | Purpose |
| --- | --- |
| User | Core account identity, roles, verification status, preferences. |
| Consent | Purpose-specific privacy, AI, KYC, broker, marketing and notification consents. |
| KYCApplication | Onboarding/KYC status, provider references, verification artifacts metadata. |
| BrokerConnection | Broker account link, token metadata, permissions, health status. |
| Instrument | Stocks, ETFs, funds, indices, symbol mapping, exchange metadata. |
| MarketSnapshot | Quotes, OHLCV, index values, movers and chart data. |
| Order | Order request, validation, status, rejection reason, broker reference. |
| Trade | Execution, fill price, quantity, fees and taxes. |
| Payment | Payment order, attempt, verification, webhook state. |
| LedgerEntry | Immutable money movement journal for cash, fees, refunds and adjustments. |
| PortfolioPosition | Holdings, average price, quantity, valuation and P/L. |
| FinancialHealthReport | Input snapshot, scores, recommendations and report version. |
| AiConversation | Messages, tool calls, citations, safety labels, feedback. |
| FinancialMemory | Behavioral event, confidence, category, tags, outcome relation. |
| Notification | Template, channel, recipient, state, delivery provider reference. |
| AuditEvent | Immutable security, financial, compliance and admin activity record. |


## ERD sketch

```mermaid
erDiagram
  USER ||--o{ CONSENT : gives
  USER ||--o{ KYC_APPLICATION : submits
  USER ||--o{ BROKER_CONNECTION : links
  USER ||--o{ WATCHLIST : owns
  USER ||--o{ ORDER : places
  USER ||--o{ PAYMENT : initiates
  USER ||--o{ LEDGER_ENTRY : has
  USER ||--o{ AI_CONVERSATION : starts
  USER ||--o{ FINANCIAL_HEALTH_REPORT : generates
  USER ||--o{ FINANCIAL_MEMORY : records
  ORDER ||--o{ TRADE : fills
  PAYMENT ||--o{ LEDGER_ENTRY : posts
  TRADE ||--o{ LEDGER_ENTRY : posts
  INSTRUMENT ||--o{ ORDER : targets
  INSTRUMENT ||--o{ PORTFOLIO_POSITION : values
  AI_CONVERSATION ||--o{ AI_MESSAGE : contains
  AUDIT_EVENT }o--|| USER : actor
```

## Data modeling principles

- Use immutable records for financial events; corrections are new entries, not edits.
- Store provider payloads separately from normalized domain fields when needed.
- Version scoring algorithms, policies, prompts and disclaimers.
- Classify each field as public, internal, personal, sensitive personal, financial or secret.
