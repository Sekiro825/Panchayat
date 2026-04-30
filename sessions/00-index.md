# Panchayat Build Backlog

This folder breaks the PRD into practical build sessions. Each session should end with a working increment across backend and frontend.

## How to use this backlog
- Start with Session 01 and do not move forward until the exit criteria are met.
- Treat each session as a vertical slice: backend API, database changes, frontend screens, and verification.
- Keep founder / super-admin work separate until the core tenant product is stable.
- Use the PRD and system design as the source of truth for scope, roles, and terminology.
- The current baseline is the v2.1 platform split: Expo / React Native mobile app, single Next.js web app with `admin` and `ops` route groups, and a shared package for types, tokens, and API client.

## Session map
| Session | Focus | Main output |
|---|---|---|
| 01 | Foundation, auth, app shells | Working login, role routing, mobile shell, web shells, shared package scaffold |
| 02 | Society onboarding and tenant setup | Create society, join request, approval flow, roster management |
| 03 | Documents and RAG bot | Upload docs, index them, answer with citations, voice flow |
| 04 | Notice board | Post notices, notify residents, track reads |
| 05 | Complaints | Raise, route, assign, escalate, resolve |
| 06 | Vendors and events | Directory, reviews, event tasks, budgets |
| 07 | Secretary dashboard and analytics | Admin overview, residents, documents, reporting |
| 08 | Founder console foundation | Society roster, timelines, alerts, audit, impersonation |
| 09 | Founder ops controls | Providers, costs, caps, billing, flags, P&L |
| 10 | Hardening and pilot readiness | Testing, monitoring, security, release checklist |

## Build rule
For every session, write down:
- Backend endpoints implemented
- Tables or schema changes made
- Frontend screens completed
- What was verified locally
- What is intentionally deferred

## Session ordering note
- Session 01 establishes the platform split and auth base.
- Session 02 completes tenant creation and resident approval flows.
- Session 03 builds the first high-value product loop: document ingestion into a cited society-specific bot.
