# Session 05: Complaints and Routing

## Goal
Build the complete complaint lifecycle from submission to resolution, including anonymous reporting and auto-routing across the mobile app and the secretary / committee web admin shell.

## Backend tasks
- Implement complaint creation with category, description, photos, and anonymity.
- Implement complaint routing rules by category.
- Auto-assign complaints based on routing configuration.
- Implement complaint status changes and resolution notes.
- Implement reopen flow within the allowed window.
- Add escalation for unresolved complaints older than 48 hours.
- Add abuse-prevention tracking for repeated anonymous misuse.
- Keep complaint routing and status payloads aligned with the shared API contract.

## API endpoints
- GET /api/complaints
- POST /api/complaints
- GET /api/complaints/{id}
- PATCH /api/complaints/{id}/status
- PATCH /api/complaints/{id}/assign
- POST /api/complaints/{id}/reopen

## Additional admin endpoints
- GET /api/admin/complaint-routing
- POST /api/admin/complaint-routing
- PATCH /api/admin/complaint-routing/{id}
- DELETE /api/admin/complaint-routing/{id}

## Database tables
- complaints
- complaint_routing
- analytics_events for complaint lifecycle events
- storage records or metadata for complaint photos

## Frontend tasks
### Resident app
- Raise complaint screen.
- Complaint category picker.
- Photo attachment flow.
- Anonymous toggle.
- My issues list.
- Complaint detail timeline.

### Secretary / committee app
- Complaints dashboard.
- Complaint detail and assignment drawer.
- Routing rules screen.
- Overdue badge and escalation state.
- Web-first complaint management surfaces for bulk triage and assignment.

## Screen-by-screen work items
### Resident screens
- New complaint form: category cards, text area, photos, anonymous switch, submit button.
- My issues list: active, overdue, resolved, closed tabs.
- Issue detail: status timeline, assignee, notes, reopen action.

### Admin screens
- Complaint board: open, assigned, in progress, resolved filters.
- Routing rules: category to person mapping.
- Complaint detail: assignment, internal notes, escalation history, status update buttons.

## Exit criteria
- A resident can submit a complaint and see it tracked end to end.
- Committee members receive routed complaints automatically.
- Overdue complaints escalate to the secretary.
- Anonymous complaints hide identity in the UI while keeping internal traceability.

## Notes
- Keep complaint states and notifications consistent with the PRD lifecycle and the mobile / web split.
