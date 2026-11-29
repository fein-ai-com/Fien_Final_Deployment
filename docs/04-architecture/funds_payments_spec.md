# Funds and Payments Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Funds principles

- The ledger is the source of truth for internal balances.
- Payment provider status alone must not directly mutate balance without verified webhook/receipt path.
- Duplicate webhooks must not double-credit balances.
- Failed, pending and reconciled states must be visible to users/support.

## Ledger entry types

| Type | Meaning |
| --- | --- |
| cash_deposit_pending | Payment initiated but not verified. |
| cash_deposit_confirmed | Verified add-funds event. |
| cash_withdrawal_pending | Withdrawal requested. |
| cash_withdrawal_completed | Withdrawal completed. |
| trade_debit | Cash impact for buy trade. |
| trade_credit | Cash impact for sell trade. |
| fee_tax | Charges, taxes, platform/broker fees. |
| adjustment | Manual correction with approval and audit. |
| refund | Payment reversal/refund. |


## Reconciliation

Run scheduled reconciliation against payment gateway and broker cash/funds reports. Differences create support tasks and block risky actions when material.
