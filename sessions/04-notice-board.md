# Session 04: Notice Board

## Goal
Give secretaries a proper notice publishing flow in the web admin shell and residents a reliable notice feed in the mobile app with read tracking.

## Backend tasks
- Implement notice creation, update, archive, delete, and detail endpoints.
- Implement pinning and expiry logic.
- Send push notifications to active residents on publish.
- Track notice reads per user and per notice.
- Add filters for category, date, and search.
- Support emergency notices with elevated push priority.
- Keep notification payloads compatible with the mobile app and shared API contract.

## API endpoints
- GET /api/notices
- POST /api/notices
- GET /api/notices/{id}
- PATCH /api/notices/{id}
- DELETE /api/notices/{id}
- POST /api/notices/{id}/read

## Database tables
- notices
- analytics_events for notice open/read events
- push token fields already stored on users

## Frontend tasks
### Secretary app / web
- Notice composer screen.
- Draft/save/publish actions.
- Notice preview.
- Read-count display.
- Notice management list in the admin web shell.

### Resident app
- Notice feed screen.
- Notice detail screen.
- Category filter chips.
- Emergency notice styling.
- Unread badge on the nav tab.

## Screen-by-screen work items
### Secretary screens
- Compose notice: title, body, category, pin toggle, expiry date, publish button.
- Notice management list: draft, published, archived states.
- Notice detail: see read count and who has not read it yet.

### Resident screens
- Notices tab: all, emergency, maintenance, event, rule, general.
- Notice card: category tag, author, posted time, unread/read state.
- Notice detail: full body, attachments if any, mark read action.

## Exit criteria
- Publishing a notice sends notifications and creates a visible notice in resident apps.
- Read tracking updates the secretary dashboard data.
- Emergency notices render distinctly and bypass muted general notifications.

## Notes
- This session should also define the notification payload format used by the mobile app and any admin-side preview state.
