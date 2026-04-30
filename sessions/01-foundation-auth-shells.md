# Session 01: Foundation, Auth, and App Shells

## Goal
Create the technical base for the platform: FastAPI backend, Supabase connection, migrations, auth, the mobile shell, the Next.js admin and ops shells, and the shared package contract.

## Backend tasks
- Set up FastAPI project structure with config, logging, settings, and dependency injection.
- Configure Supabase connection, storage helpers, and database migration workflow.
- Implement phone OTP authentication:
  - send OTP
  - verify OTP
  - refresh JWT
  - logout / revoke session
- Add role-aware auth helpers for resident, committee, secretary, and super_admin.
- Enforce row-level security patterns from day one.
- Add health endpoints for backend and database checks.
- Add request validation, error format, and basic rate limiting hooks.
- Add shared auth payloads and role checks that match the v2.1 mobile / web split.

## API endpoints
- POST /api/auth/send-otp
- POST /api/auth/verify-otp
- POST /api/auth/refresh
- DELETE /api/auth/logout
- GET /api/health
- GET /api/health/db

## Database tables
- societies
- users
- refresh_tokens or session tracking table if needed by implementation
- any minimal OTP/session audit table if you decide to persist auth events
- audit_log if role or auth events need immutable tracking early

## Frontend tasks
### Resident / Secretary app
- Create Expo app shell with navigation, theme tokens, and auth state.
- Build login screen.
- Build OTP entry screen.
- Build loading, success, and error states.
- Add role-based landing after login.
- Keep resident, committee, and secretary flows in the mobile app; defer heavy admin screens to web.

### Secretary admin web
- Create Next.js shell with desktop layout, left nav, header, and protected route wrapper.
- Add placeholder dashboard route for `admin.panchayat.in`.
- Add login gate and locked-state UI.

### Founder console
- Create the `ops` route group shell with desktop layout, left nav, header, and protected route wrapper.
- Add placeholder dashboard route for `ops.panchayat.in`.
- Keep the console locked behind future super-admin auth until later sessions.

## Screen-by-screen work items
### Resident app
- Login screen: phone number entry, country code fixed to India, OTP send button.
- OTP screen: 6-digit input, resend timer, verify action.
- Post-login routing: resident home, secretary home, or committee home based on role.

### Secretary web shell
- Admin login screen: access denied by default until tenant auth exists.
- Shell layout: sidebar, top bar, empty-state cards.

### Founder console
- Ops login screen: access denied by default until super-admin auth exists.
- Shell layout: sidebar, top bar, empty-state cards.

### Shared package
- Scaffold `@panchayat/shared` for tokens, auth helpers, API client, and Zod schemas used by both apps.

## Exit criteria
- OTP login works end to end in a dev environment.
- JWT/session persists across refresh.
- Resident, secretary, committee, and founder land in the right shell for their role.
- The mobile app, secretary web shell, and founder console all compile against the shared contract.
- Founder console is present but locked behind the future ops auth flow.

## Notes
- Keep this session small and stable. Do not start onboarding, documents, or analytics until auth is working.
- Treat the split between mobile and web as fixed now; do not re-open the single Expo-web strategy.
