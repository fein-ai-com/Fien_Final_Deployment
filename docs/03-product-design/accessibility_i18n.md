# Accessibility and Internationalization

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Accessibility requirements

- Keyboard navigation for all forms, nav, modals and order flows.
- Proper labels for financial inputs and charts.
- Text alternative or data table for charts.
- Sufficient contrast and no color-only meaning.
- Error messages tied to fields and written in plain language.
- Screen-reader-friendly confirmation screens for high-risk actions.

## Internationalization readiness

- Keep copy in message catalog, not hardcoded.
- Separate currency, number, date and timezone formatting.
- Support Indian English first; plan Hindi/regional language expansion only with reviewed financial terminology.
- Ensure disclaimers and legal copy can be versioned per locale.
