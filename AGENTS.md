# Panchayat Prototype Agent Instructions

## Project Shape
- This repository is a product-design handoff bundle plus planning docs, not a finished application.
- Treat the HTML prototype files as the visual source of truth for UI work.
- Treat the PRD and system design docs as the source of truth for scope, roles, APIs, and data model.

## Read First
Before making implementation changes, review:
- [README.md](README.md)
- [Documents/PRD_v2.md](Documents/PRD_v2.md)
- [Documents/SYSTEM_DESIGN_v2.md](Documents/SYSTEM_DESIGN_v2.md)
- [sessions/00-index.md](sessions/00-index.md)
- The relevant session file in [sessions/](sessions)
- The active prototype HTML file and any files it imports

## Working Rules
- Start from the smallest local anchor: the active session doc, the matching PRD section, and the nearest prototype artifact.
- If a requirement is ambiguous, confirm it before implementing rather than guessing.
- Keep changes scoped to the current session; do not drift into later sessions unless explicitly needed.
- Preserve the product split: resident/secretary work belongs to the app surface, and founder/operator work belongs to the internal ops console.
- Link to existing docs instead of duplicating them in instructions.

## Session Workflow
- Use the session docs in [sessions/](sessions) as the build backlog.
- Each session should end with a working increment that includes backend, frontend, and verification.
- When working on a session, capture the endpoints, tables, screens, and exit criteria before touching code.

## UI / Prototype Guidance
- Follow the established visual language in the prototype files instead of inventing a new system.
- Read HTML, CSS, and JS directly; do not depend on screenshots unless a user explicitly asks for visual review.
- Match layout, spacing, hierarchy, and interaction intent closely when translating prototypes into code.

## Docs To Keep in Sync
- Update the relevant session file when scope changes.
- Update [Documents/PRD_v2.md](Documents/PRD_v2.md) or [Documents/SYSTEM_DESIGN_v2.md](Documents/SYSTEM_DESIGN_v2.md) only when product scope or architecture changes.
- If a change affects both frontend and backend, reflect the dependency in the session doc before implementation.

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
