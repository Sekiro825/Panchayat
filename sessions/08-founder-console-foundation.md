# Session 08: Founder Console Foundation

## Goal
Create the internal ops console skeleton and the first set of super-admin views for watching the platform on `ops.panchayat.in`.

## Backend tasks
- Add super_admin role enforcement.
- Add audit logging for sensitive actions.
- Add impersonation token flow for read-only secretary support.
- Add cross-society read policies for founder-only access.
- Implement overview, activity feed, alerts, and society detail endpoints.
- Keep this separate from the secretary admin route group and mobile app.

## API endpoints
- GET /api/admin/super/overview
- GET /api/admin/super/activity-feed
- GET /api/admin/super/alerts
- PATCH /api/admin/super/alerts/{id}
- GET /api/admin/super/societies
- GET /api/admin/super/societies/{id}
- POST /api/admin/super/societies/{id}/impersonate
- GET /api/admin/super/societies/{id}/timeline
- GET /api/admin/super/audit

## Database tables
- platform_alerts
- audit_log
- societies
- users
- analytics_events
- billing_events if needed for the timeline view

## Frontend tasks
### Next.js ops console
- Desktop shell with sidebar and top bar.
- Overview dashboard with KPI cards.
- Live activity ticker.
- Alerts feed.
- Society roster table with filters and search.
- Society detail page with timeline, usage summary, and support context.
- Audit log page.
- Locked state for actions not implemented yet.

## Screen-by-screen work items
### Console pages
- Overview: platform KPIs, sparkline trends, live events.
- Societies: searchable table with status, plan, MAU, queries, last active.
- Society detail: timeline of events, documents, support notes, and basic health data.
- Alerts: list of open incidents with severity and acknowledge button.
- Audit: searchable immutable action log.

## Exit criteria
- The founder can inspect all societies from one desktop app.
- Alerts and audit data are visible and searchable.
- Society detail pages open from the roster and show real timeline data.

## Notes
- Keep this console internal-only, separate from the resident app deployment lane, and locked behind the future super-admin auth flow.
