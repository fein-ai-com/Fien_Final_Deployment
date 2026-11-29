# QA Checklists

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Pre-release QA checklist

- [ ] All acceptance criteria tested.
- [ ] Core E2E tests passed.
- [ ] Provider sandbox tests passed.
- [ ] Payment and order idempotency tested.
- [ ] AI eval suite passed.
- [ ] Accessibility smoke tested.
- [ ] Security scans reviewed.
- [ ] Runbooks and release notes updated.
- [ ] Known issues documented with severity and owner.


## Production smoke checklist

- [ ] Login works.
- [ ] Dashboard loads.
- [ ] Market search works.
- [ ] Demo order works.
- [ ] Payment sandbox/prod callback monitor healthy.
- [ ] AI health check passes.
- [ ] Audit events flowing.
- [ ] Alerts not firing unexpectedly.
- [ ] Rollback path ready.
