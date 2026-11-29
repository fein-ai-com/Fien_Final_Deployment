# AI Assistant and RAG Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## AI responsibilities

- Explain financial concepts in plain language.
- Summarize approved market/news/user portfolio context with citations.
- Help users understand risk, not pressure them into action.
- Generate financial health explanations and scenario summaries with caveats.

## Forbidden or gated behavior

- No autonomous order placement.
- No hidden personalized advice unless the business has reviewed licensing and controls.
- No hallucinated market/news facts.
- No use of secrets, raw tokens or sensitive documents in prompts.

## RAG architecture

```mermaid
flowchart LR
  UserPrompt --> Classifier
  Classifier --> Policy
  Policy --> Retriever
  Retriever --> Sources
  Sources --> Generator
  Generator --> SafetyCheck
  SafetyCheck --> Response
  Response --> Feedback
  SafetyCheck --> AuditLog
```

## Required logs

- Prompt category and safety classification.
- Retrieved source IDs.
- Model/provider/version.
- Tool calls and data access.
- Final answer policy result.
- User feedback.
