# Session 06: Vendors and Events

## Goal
Add the community utility layers: vendor discovery and event planning across the mobile app and the secretary web shell.

## Backend tasks
- Implement vendor listing, add, edit, verify, and remove actions.
- Support society-specific and platform-wide vendors.
- Implement vendor review and rating aggregation.
- Track last-called vendor metadata.
- Implement event creation, tasks, volunteers, budget tracking, and status.
- Keep vendor and event payloads aligned with the shared contract and mobile-first UX.

## API endpoints
- GET /api/vendors
- POST /api/vendors
- PATCH /api/vendors/{id}
- DELETE /api/vendors/{id}
- POST /api/vendors/{id}/reviews
- PATCH /api/vendors/{id}/verify
- GET /api/events
- POST /api/events
- GET /api/events/{id}
- PATCH /api/events/{id}
- DELETE /api/events/{id}

## Database tables
- vendors
- vendor_reviews
- events
- analytics_events for vendor calls, ratings, event participation, and task completion

## Frontend tasks
### Resident app
- Vendor list screen.
- Vendor detail screen.
- Add vendor suggestion flow.
- Review and rating sheet.
- Events list screen.
- Event detail screen.
- Volunteer sign-up flow.

### Secretary / committee app
- Vendor verification queue.
- Event creation form.
- Task assignment panel.
- Budget and progress visualization.
- Web admin density for vendor verification and event management.

## Screen-by-screen work items
### Vendors
- List with category tabs, search, verified badge, rating stars, call button.
- Detail page with reviews, last-called info, and verification status.
- Suggest vendor form for residents.
- Approve / verify vendor view for committee.

### Events
- Event list with upcoming and active events.
- Event detail with tasks, volunteer list, and budget meter.
- New event form with type, date, location, and allocation.
- Task editor with assignee and completion toggle.

## Exit criteria
- Residents can find and rate vendors.
- Committee can approve verified vendors.
- Events can be created with tasks and progress tracking.
- Vendor and event usage starts flowing into analytics.

## Notes
- This session is a good place to validate list performance, the mobile UI density, and the admin web table experience.
