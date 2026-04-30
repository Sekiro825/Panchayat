# Session 07: Secretary Dashboard and Analytics

## Goal
Turn the secretary admin web surface into a real operating dashboard for secretaries and committee members.

## Backend tasks
- Implement society overview metrics.
- Implement bot analytics summary and top questions.
- Implement complaint analytics summary.
- Implement engagement analytics summary.
- Implement vendor analytics summary.
- Implement resident list and document list helpers for dashboard pages.
- Ensure analytics endpoints are fast and mostly aggregate from precomputed or indexed data.
- Keep dashboard payloads aligned with the shared API contract used by the mobile and web apps.

## API endpoints
- GET /api/analytics/overview
- GET /api/analytics/bot
- GET /api/analytics/complaints
- GET /api/analytics/engagement
- GET /api/analytics/vendors
- GET /api/users
- GET /api/documents

## Database tables
- analytics_events
- bot_interactions
- complaints
- notices
- vendors
- documents
- any pre-aggregated reporting tables if you add them later

## Frontend tasks
### Secretary web dashboard
- Overview home with KPI cards.
- Active residents and pending approvals card.
- Open complaints and average resolution card.
- Bot query volume and helpful rate card.
- Notice read rate card.
- Top questions widget.
- Complaint breakdown charts.
- Resident roster page.
- Document management page.

## Screen-by-screen work items
### Dashboard screens
- Home dashboard: greeting, summary cards, charts, active complaints, pending approvals.
- Residents page: search, filter, approve/reject, role change, deactivate.
- Documents page: upload status, index health, reindex button.
- Analytics page: complaint trends, bot helpfulness, notice read rates, feature usage.

## Exit criteria
- The secretary can see the society at a glance without opening raw tables.
- Each major product area has a summary metric and a drill-down view.
- Admin pages load with real tenant data and not just mock placeholders.

## Notes
- This is the first session where the product starts to feel like a management system instead of isolated features, and it should stay in the admin web shell.
