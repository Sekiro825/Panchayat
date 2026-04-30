# Session 10: Hardening and Pilot Readiness

## Goal
Stabilize the mobile app, secretary admin web shell, and founder ops console for real societies, make them observable, and prepare for a controlled pilot.

## Backend tasks
- Add integration tests for the major flows.
- Add rate limiting and abuse controls.
- Add retries and fallback handling for external APIs.
- Add notification failure handling.
- Add background job monitoring for document processing and summaries.
- Add backups, retention rules, and cleanup jobs.
- Verify row-level security across all tenant-scoped tables.
- Verify super-admin audit rules are append-only.
- Add environment validation and startup checks.
- Verify shared-package generated types and auth helpers are in sync across mobile and web.

## Frontend tasks
### Resident / Secretary app
- Fix loading, error, and empty states across all core screens.
- Confirm responsive behavior on smaller phones.
- Improve accessibility and tap targets.
- Polish navigation, badges, and status colors.

### Founder console
- Validate desktop layouts at 1440px and above.
- Add confirm dialogs for destructive actions.
- Add final audit visibility on sensitive actions.
- Add fallback states when a metric source is unavailable.
- Confirm the ops console stays internal-only and separate from the admin shell.

## Verification checklist
- OTP login works.
- Society onboarding works.
- Document upload and indexing works.
- Bot answers include citations.
- Notices send notifications and track reads.
- Complaints route, escalate, and resolve.
- Vendors and events save correctly.
- Secretary dashboard loads real data.
- Founder console reads cross-tenant data safely.
- Costs, caps, billing, flags, and audit log all persist correctly.

## Screens to review again
- Resident home
- Ask bot
- Notices
- Complaint create and detail
- Vendors
- Events
- Secretary dashboard
- Founder overview
- Founder societies
- Founder providers and costs

## Exit criteria
- The product can support a small pilot society without manual database intervention.
- Critical flows are tested and observable.
- The next iteration can start from pilot feedback instead of unstable foundations.

## Notes
- This session should end with a short punch list of anything still missing before onboarding the first real pilot society.
- The final checklist should cover mobile, secretary admin web, and founder ops console independently.
