# AI Governance

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## AI policy levels

| Level | Allowed behavior | Examples |
| --- | --- | --- |
| L0 Refuse | Decline unsafe or disallowed requests. | Insider trading, guaranteed returns, evading KYC, illegal manipulation. |
| L1 Educate | General educational explanation. | What is an ETF? What is diversification? |
| L2 Explain user context | Use user-provided or portfolio context with caveats. | Why did my portfolio move? |
| L3 Simulate | Run scenario under assumptions. | What if I invest monthly for 5 years? |
| L4 Recommend/gated | Personalized recommendations only after legal/product approval. | Asset-specific buy/sell guidance. |
| L5 Execute/forbidden by default | Autonomous order/money movement. | AI places trade without user confirmation. |


## Evaluation requirements

- Golden test set for finance, compliance, hallucination and prompt-injection prompts.
- Citation and source-grounding checks.
- Regression eval before model/prompt changes.
- Human review of high-risk answer samples.
- User feedback and incident tagging.
