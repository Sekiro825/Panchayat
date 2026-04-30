# Session 02: Society Onboarding and Tenant Setup

## Goal
Let a secretary create a society, generate the society code, and approve residents joining the tenant, with the mobile join flow and web roster management both working against the same tenant records.

## Backend tasks
- Implement society creation with code generation.
- Create resident join-request flow.
- Implement approval and rejection flow for secretary.
- Implement role changes for committee membership.
- Add deactivate / remove resident action for moved-out users.
- Ensure society_id is carried through every tenant-scoped endpoint.
- Send notifications when a join request is created and approved.
- Keep role checks aligned with the v2.1 split: mobile for quick tenant actions, web for heavy admin.
- Add any audit logging needed for society creation, approvals, and role changes.

## API endpoints
- POST /api/societies
- GET /api/societies/{id}
- PATCH /api/societies/{id}
- GET /api/societies/code/{code}
- GET /api/users
- POST /api/users/join-request
- PATCH /api/users/{id}/approve
- PATCH /api/users/{id}/role
- DELETE /api/users/{id}
- PATCH /api/users/{id}/fcm-token if push token persistence is part of the join flow

## Database tables
- societies
- users
- society invites or join request tracking table if you choose to separate approvals from users
- audit log for role changes if the implementation records this early
- notifications or approval tracking records if needed for the join workflow

## Frontend tasks
### Secretary app / web
- Society registration form in the web admin shell.
- Society profile/settings screen.
- Resident approval queue.
- Resident roster screen.
- Role edit drawer or modal.
- Join-request detail view with approve / reject actions.

### Resident app
- Join society screen.
- Society code entry.
- QR scan flow.
- Flat number and phone confirmation screen.
- Pending approval screen.
- Approval success screen.

## Screen-by-screen work items
### Secretary screens
- Create society form: name, address, pincode, total flats.
- Join requests screen: list of pending residents with approve / reject actions.
- Roster screen: search residents, view role, deactivate user, change role.
- Society detail screen: code, status, flat count, and onboarding metadata.

### Resident screens
- Join your society screen: code input and QR scan.
- Flat details screen: flat number, name, phone verification.
- Waiting for approval screen.
- Approved welcome screen.
- Society code success state and error states for invalid / expired codes.

## Exit criteria
- A new society can be created from the secretary flow.
- A resident can request to join with society code.
- Secretary can approve or reject and the resident sees the result.
- Committee role changes are visible immediately after refresh.
- The same tenant record is visible consistently in mobile and web after refresh.

## Notes
- This session should leave behind a fully usable tenant setup path for the rest of the product.
- Treat founder / ops onboarding as out of scope here; that work belongs to the later super-admin sessions.
