# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Panchayat is a village/society governance platform. This repo is a **design-handoff bundle** being built out in phases — HTML prototypes are the visual source of truth; PRD and system design docs are the source of truth for scope, roles, APIs, and data model.

**Before making implementation changes, read:**
- [Documents/PRD_v2.md](Documents/PRD_v2.md) — product scope, roles, features
- [Documents/SYSTEM_DESIGN_v2.md](Documents/SYSTEM_DESIGN_v2.md) — architecture, data models, API design
- [sessions/00-index.md](sessions/00-index.md) — build backlog and session map
- The relevant session file in [sessions/](sessions/)
- The active prototype HTML file(s) for any UI work

## Architecture

Three components share a monorepo:

| Component | Path | Stack |
|-----------|------|-------|
| Mobile app | `resident-app/` | Expo 54, React Native 0.81, TypeScript, Zustand |
| Ops console | `founder-console/` | Next.js 16.2, React 19.2, Tailwind CSS 4, TypeScript |
| Backend | `backend/` | FastAPI 0.115, Python 3.x, Uvicorn |

**Database:** Supabase (PostgreSQL + pgvector for RAG embeddings)  
**Auth:** JWT via python-jose; OTP support with dev bypass via `.env`  
**LLM/RAG:** LangChain + configurable provider (OpenAI / Gemini / OpenRouter / local) set in `backend/core/config.py`

**Product split (must be maintained):**
- Resident and Secretary features → `resident-app/` (mobile)
- Founder/operator features → `founder-console/` (web)

## Commands

**Backend** (`backend/`):
```bash
python main.py          # Start FastAPI on port 8000
pytest                  # Run tests
pytest -k test_name     # Run a single test
```

**Resident App** (`resident-app/`):
```bash
npm start               # Expo dev server
npm run android         # Android
npm run ios             # iOS
npm run web             # Web
```

**Founder Console** (`founder-console/`):
```bash
npm run dev             # Next.js dev server on port 3000
npm run build           # Production build
npm run lint            # ESLint
```

## Backend Structure

```
backend/
├── main.py             # FastAPI app, router mounts
├── api/                # Route modules (auth, users, societies, documents, bot, health)
├── core/
│   ├── config.py       # Pydantic settings (reads from .env)
│   ├── db.py           # Supabase client init
│   ├── rag.py          # RAG/embedding logic
│   └── notifications.py
├── schemas/            # Pydantic request/response models
└── db/                 # SQL migrations
```

## Session Workflow

Each session is a vertical slice: backend endpoints + DB changes + frontend screens + verification. The session map:

| Session | Focus |
|---------|-------|
| 01 | Foundation, auth, app shells |
| 02 | Society onboarding, tenant setup |
| 03 | Documents and RAG bot |
| 04 | Notice board |
| 05 | Complaints |
| 06 | Vendors and events |
| 07 | Secretary dashboard and analytics |
| 08 | Founder console foundation |
| 09 | Founder ops controls |
| 10 | Hardening and pilot readiness |

For each session, capture before touching code: endpoints to implement, schema changes, screens to complete, exit criteria.

## Working Rules

- Start from the active session doc → matching PRD section → nearest prototype HTML artifact
- Keep changes scoped to the current session; do not drift into later sessions
- Match prototype layout, spacing, hierarchy, and interaction intent when translating HTML to code
- If a requirement is ambiguous, confirm before implementing
- Update the relevant session file when scope changes
- Update PRD_v2 or SYSTEM_DESIGN_v2 only when product scope or architecture actually changes

<!-- code-review-graph MCP tools -->
## MCP Tools: code-review-graph

**IMPORTANT: This project has a knowledge graph. ALWAYS use the
code-review-graph MCP tools BEFORE using Grep/Glob/Read to explore
the codebase.** The graph is faster, cheaper (fewer tokens), and gives
you structural context (callers, dependents, test coverage) that file
scanning cannot.

### When to use graph tools FIRST

- **Exploring code**: `semantic_search_nodes` or `query_graph` instead of Grep
- **Understanding impact**: `get_impact_radius` instead of manually tracing imports
- **Code review**: `detect_changes` + `get_review_context` instead of reading entire files
- **Finding relationships**: `query_graph` with callers_of/callees_of/imports_of/tests_for
- **Architecture questions**: `get_architecture_overview` + `list_communities`

Fall back to Grep/Glob/Read **only** when the graph doesn't cover what you need.

### Key Tools

| Tool | Use when |
|------|----------|
| `detect_changes` | Reviewing code changes — gives risk-scored analysis |
| `get_review_context` | Need source snippets for review — token-efficient |
| `get_impact_radius` | Understanding blast radius of a change |
| `get_affected_flows` | Finding which execution paths are impacted |
| `query_graph` | Tracing callers, callees, imports, tests, dependencies |
| `semantic_search_nodes` | Finding functions/classes by name or keyword |
| `get_architecture_overview` | Understanding high-level codebase structure |
| `refactor_tool` | Planning renames, finding dead code |

### Workflow

1. The graph auto-updates on file changes (via hooks).
2. Use `detect_changes` for code review.
3. Use `get_affected_flows` to understand impact.
4. Use `query_graph` pattern="tests_for" to check coverage.
