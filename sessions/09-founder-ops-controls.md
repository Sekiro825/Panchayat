# Session 09: Founder Ops Controls

## Goal
Add the controls that let the founder manage platform cost, billing, feature rollout, and revenue from the ops console.

## Backend tasks
- Implement AI provider registry and overrides.
- Implement usage logging and cost aggregation.
- Implement budget caps with breach behavior.
- Implement billing event log and subscription operations.
- Implement monthly P and L snapshots.
- Implement feature flags and announcements.
- Implement export endpoints for common data sets.
- Keep all controls scoped to the super-admin console and shared API contract.

## API endpoints
### Providers and cost
- GET /api/admin/super/providers
- POST /api/admin/super/providers
- PATCH /api/admin/super/providers/{id}
- DELETE /api/admin/super/providers/{id}
- POST /api/admin/super/providers/{id}/test
- PATCH /api/admin/super/societies/{id}/provider
- GET /api/admin/super/costs/summary
- GET /api/admin/super/costs/by-society
- GET /api/admin/super/costs/by-provider
- GET /api/admin/super/costs/timeseries
- GET /api/admin/super/costs/expensive-societies
- GET /api/admin/super/costs/expensive-users
- GET /api/admin/super/costs/per-query-distribution

### Caps and billing
- GET /api/admin/super/caps
- POST /api/admin/super/caps
- PATCH /api/admin/super/caps/{id}
- DELETE /api/admin/super/caps/{id}
- POST /api/admin/super/caps/{id}/override
- GET /api/admin/super/billing/subscriptions
- GET /api/admin/super/billing/mrr
- PATCH /api/admin/super/billing/{society_id}/plan
- POST /api/admin/super/billing/{society_id}/comp
- POST /api/admin/super/billing/{society_id}/refund
- POST /api/admin/super/billing/{society_id}/invoice
- GET /api/admin/super/billing/aging
- GET /api/admin/super/billing/events

### P and L, flags, announcements, exports
- GET /api/admin/super/pnl/{month}
- PATCH /api/admin/super/pnl/{month}
- POST /api/admin/super/pnl/{month}/finalise
- GET /api/admin/super/pnl/runway
- GET /api/admin/super/flags
- POST /api/admin/super/flags
- PATCH /api/admin/super/flags/{key}
- POST /api/admin/super/announcements
- DELETE /api/admin/super/announcements/{id}
- GET /api/admin/super/export/societies.csv
- GET /api/admin/super/export/users.csv
- GET /api/admin/super/export/costs.csv
- GET /api/admin/super/export/billing.csv

## Database tables
- ai_providers
- society_provider_overrides
- api_usage_logs
- cost_aggregates_daily
- cost_caps
- billing_events
- monthly_pnl
- feature_flags
- announcements

## Frontend tasks
### Ops console pages
- AI providers page.
- Cost dashboard page.
- Budget caps page.
- Billing page.
- P and L page.
- Feature flags page.
- Announcements page.
- Export buttons and confirmation modals.

## Screen-by-screen work items
### Providers
- Provider cards with status, latency, spend, and toggle.
- Provider test action.
- Society override drawer.

### Costs
- Summary cards for today, 7d, 30d.
- Cost by provider chart.
- Cost by society table.
- Per-query distribution histogram.

### Billing and finance
- Subscriptions table with MRR, plan, status, and next renewal.
- Invoice and refund actions.
- P and L snapshot with editable manual line items.
- Runway and burn rate summary.

### Flags and announcements
- Feature flag list and edit flow.
- Announcement composer and expiry handling.

## Exit criteria
- The founder can see spend, limit spend, change providers, and manage revenue from one console.
- Changes are audit logged.
- New flags and announcements can be created without a deploy.

## Notes
- This session closes the operational loop for the whole platform inside the founder ops console.
