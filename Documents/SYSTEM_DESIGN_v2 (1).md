# 🏗️ PANCHAYAT — System Design Document
**Version:** 2.1  
**Last Updated:** April 2026  
**Stack:** **Mobile: Expo / React Native (iOS + Android only — no Web export)** · **Web: Next.js 14 (Secretary admin + Founder console, single project, two route groups)** · Python FastAPI (Backend/AI) · Supabase (Data) · Shared package: `@panchayat/shared`

**v2.1 changelog (Platform Split):**
- Removed Expo Web export. Reason: persistent issues with desktop-grade admin UIs (file upload UX, data tables at scale, keyboard shortcut handling, complex form interactions, chart libraries assuming DOM).
- Web is now Next.js 14 — single project, two route groups: `/(admin)` for secretaries (`admin.panchayat.in`) and `/(ops)` for super admin (`ops.panchayat.in`). Vercel rewrite + middleware split traffic by host.
- New `@panchayat/shared` package: OpenAPI-generated TS types, Zod schemas, design tokens, API client. Consumed by both Mobile (Expo) and Web (Next.js) apps. Prevents contract drift.
- Backend FastAPI now publishes OpenAPI 3.1 schema at `/openapi.json` — both clients regenerate types on every deploy.
- New Section 17: Monorepo Structure & Shared Package Strategy.

**v2.0 changelog:** Added Founder Super Admin Console — separate Next.js desktop web app on `ops.panchayat.in`. New tables (`api_usage_logs`, `ai_providers`, `cost_aggregates_daily`, `billing_events`, `feature_flags`, `platform_alerts`, `audit_log`, `cost_caps`, `monthly_pnl`). New AI provider abstraction layer with failover. New `/admin/super/*` endpoints. New Section 15 (Super Admin Architecture).

---

## TABLE OF CONTENTS
1. Architecture Overview
2. Tech Stack Decisions
3. Database Schema
4. API Design
5. RAG Pipeline Design
6. Authentication Flow
7. Multi-Tenancy Design
8. Analytics Architecture
9. Notification System
10. File Storage
11. Caching Strategy
12. Scaling Strategy — Supabase vs AWS
13. Security Architecture
14. Deployment & CI/CD
15. **Super Admin Console Architecture (NEW v2.0)**
16. **AI Provider Abstraction & Cost Tracking (NEW v2.0)**
17. **Monorepo Structure & Shared Package Strategy (NEW v2.1)**

---

## 1. ARCHITECTURE OVERVIEW

```
┌────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                  │
│                                                                            │
│  ┌───────────────────────────────┐    ┌─────────────────────────────────┐ │
│  │  MOBILE APP                   │    │  WEB APP                         │ │
│  │  Expo / React Native          │    │  Next.js 14 (App Router)         │ │
│  │  iOS + Android ONLY           │    │  Single project, 2 route groups  │ │
│  │  (no web export)              │    │                                  │ │
│  │                               │    │  ┌────────────────────────────┐ │ │
│  │  Users:                       │    │  │ /(admin)                   │ │ │
│  │   - Residents (primary)       │    │  │ admin.panchayat.in         │ │ │
│  │   - Committee members         │    │  │ Secretary heavy admin:     │ │ │
│  │   - Secretaries (quick        │    │  │  - Document uploads        │ │ │
│  │     mobile actions: approve   │    │  │  - Analytics dashboard     │ │ │
│  │     resident, post notice,    │    │  │  - Roster management       │ │ │
│  │     view complaint)           │    │  │  - Bulk operations         │ │ │
│  │                               │    │  └────────────────────────────┘ │ │
│  │                               │    │  ┌────────────────────────────┐ │ │
│  │                               │    │  │ /(ops)                     │ │ │
│  │                               │    │  │ ops.panchayat.in           │ │ │
│  │                               │    │  │ FOUNDER SUPER ADMIN:       │ │ │
│  │                               │    │  │  - All societies, costs,   │ │ │
│  │                               │    │  │    P&L, providers, billing │ │ │
│  │                               │    │  │  WebAuthn + IP allowlist   │ │ │
│  │                               │    │  └────────────────────────────┘ │ │
│  └───────────────┬───────────────┘    └────────────────┬─────────────────┘ │
│                  │                                     │                   │
│                  │     BOTH consume @panchayat/shared:                    │
│                  │      - OpenAPI-generated TS types                      │
│                  │      - Zod schemas (request/response validation)       │
│                  │      - API client (axios wrapper)                      │
│                  │      - Design tokens (colours, spacing, typography)    │
│                  │      - Auth helpers (JWT decode, role check)           │
│                  │                                                         │
└──────────────────┼─────────────────────────────────────┼───────────────────┘
                   │ HTTPS                               │ HTTPS
                   ▼                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                          API GATEWAY LAYER                                 │
│                                                                            │
│   ┌────────────────────────────────────────────────────────────────────┐  │
│   │            Python FastAPI  (Railway / Render)                      │  │
│   │                                                                    │  │
│   │   /api/auth   /api/bot   /api/complaints   /api/notices            │  │
│   │   /api/vendors   /api/events   /api/admin   /api/analytics         │  │
│   │   /api/admin/super/*  (super_admin role + WebAuthn step-up)        │  │
│   │                                                                    │  │
│   │   Publishes OpenAPI 3.1 schema at /openapi.json                    │  │
│   │   → Both Mobile and Web regenerate types on every deploy           │  │
│   │   → SINGLE source of truth for request/response shapes             │  │
│   └────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     │
       ┌─────────────────────────────┼────────────────────────────────┐
       │                             │                                │
┌──────▼──────────┐    ┌─────────────▼─────────────┐    ┌─────────────▼─────┐
│   SUPABASE      │    │  AI PROVIDER LAYER        │    │   THIRD-PARTY     │
│                 │    │                           │    │                   │
│ PostgreSQL      │    │ ┌───────────────────────┐ │    │ Expo Push (mobile)│
│ pgvector        │    │ │ Provider Router       │ │    │ Web Push (web)    │
│ Auth (OTP)      │    │ │ (cost-aware,failover) │ │    │ Mixpanel          │
│ Storage         │    │ └───────────┬───────────┘ │    │ MSG91 (SMS)       │
│ Realtime        │    │             │             │    │ Razorpay          │
│ Edge Functions  │    │   ┌─────────┴──────────┐  │    │ Cloudflare Access │
│                 │    │   │OpenAI │ Anthropic │  │    │ (ops.* SSO)       │
│ v2.0 tables:    │    │   │Groq   │ Whisper   │  │    │ Telegram Bot      │
│ api_usage_logs  │    │   │Together│Self-hsted│  │    │ (alerts)          │
│ ai_providers    │    │   └────────────────────┘  │    │                   │
│ cost_aggregates │    │                           │    │                   │
│ billing_events  │    │  Every call →             │    │                   │
│ audit_log       │    │  api_usage_logs row       │    │                   │
│ ...             │    │  with cost_inr            │    │                   │
└─────────────────┘    └───────────────────────────┘    └───────────────────┘
```

### Why two frontends, not one?

The original v1.0 plan was a single Expo / React Native codebase exporting to iOS, Android, AND Web. After hands-on attempts, the Web export proved unfit for desktop-grade admin UIs. Specific failure modes observed:

1. **File upload UX:** Drag-drop, multi-file, progress, cancel — Expo Web's `expo-document-picker` is mobile-tuned; desktop file APIs work poorly through it.
2. **Data tables at scale:** React Native's `FlatList`/`FlashList` are virtualization primitives optimized for touch. Sortable, multi-column, filterable, sticky-header desktop tables (the bread-and-butter of admin panels) are painful. TanStack Table, AG Grid, MUI DataGrid don't run.
3. **Keyboard interactions:** Cmd+K palette, focus traps, tab order, keyboard shortcuts — RN's input system on web is unreliable.
4. **Charting libraries:** Recharts, Chart.js, visx, Nivo all assume DOM. RN-compatible chart libraries (Victory Native, react-native-chart-kit) are mobile-tuned, lag, and look out of place on a 27" monitor.
5. **CSS / styling:** `StyleSheet.create` does not give you the full power of Tailwind/CSS Grid/container queries needed for admin layouts.
6. **Bundle size:** Web export of an Expo app is ~1.2MB+ before any feature code, vs Next.js RSC streaming where critical content is < 100KB.

### The new split (v2.1)

| Frontend | Tech | Users | Hosting |
|----------|------|-------|---------|
| **Mobile** | Expo / React Native | Residents, committee, secretary daily quick actions | iOS App Store + Google Play |
| **Web — Secretary Admin** | Next.js 14 | Secretary heavy admin tasks (uploads, analytics, roster, bulk ops) | `admin.panchayat.in` (Vercel) |
| **Web — Founder Super Admin** | Next.js 14 (same project, separate route group) | Founder only | `ops.panchayat.in` (Vercel) |

Single Next.js project hosts both web faces. Reasons:
- Shared components (table, chart, KPI card, drawer)
- Shared auth (cookie + JWT, with role-based middleware redirects)
- Shared deploy pipeline
- Solo founder maintainability — one `pnpm dev` boots everything

Vercel routes by `Host` header at the edge:
- `admin.panchayat.in` → middleware rewrites to `/(admin)/*`, requires `secretary` or `committee` role
- `ops.panchayat.in` → middleware rewrites to `/(ops)/*`, requires `super_admin` role + WebAuthn session

### Will this work? — Honest assessment

**Yes, with discipline.** This split is the standard pattern at Indian housing-society platforms (MyGate, NoBrokerHood, ApnaComplex all run this exact topology). The risks are:

- **API contract drift** between Mobile and Web → Mitigated by OpenAPI generation. Both apps regenerate on every backend deploy. CI fails if generated types don't compile.
- **Auth state drift** → Mitigated by `@panchayat/shared/auth` — single JWT decode/refresh logic, both apps consume it.
- **Design token drift** → Mitigated by `@panchayat/shared/tokens` — colors, spacing, typography exported as plain TS objects. Mobile maps tokens → `StyleSheet`, Web maps tokens → Tailwind config.
- **Feature parity politics** → Accept it. Ship to web first (faster iteration), then mobile. Set explicit "mobile parity by Friday" rule.
- **Doubled solo dev surface area** → Real cost. Budget +30% time per feature. Worth it because Expo Web pain was costing more.

### Request Flow Example (Bot Query)

```
Resident types "Can I keep a dog?"
    │
    ▼
React Native app
    │ POST /api/bot/query
    ▼
FastAPI validates JWT → extracts society_id from token
    │
    ▼
Embed query text → OpenAI text-embedding-3-small
    │
    ▼
pgvector similarity search (top 5 chunks, society_id scoped)
    │
    ▼
Build prompt: system + context chunks + user query
    │
    ▼
GPT-4o-mini generates response with citations
    │
    ▼
Log to bot_interactions table (async, non-blocking)
    │
    ▼
Return response to client (< 3 seconds target)
    │
    ▼
App displays response with source citation
```

---

## 2. TECH STACK DECISIONS

### Frontend (App 1): Mobile — Expo / React Native — iOS + Android only (v2.1)

**Web export removed in v2.1.** This codebase no longer targets browsers. Web users go to `admin.panchayat.in` (Next.js).

```
Core:
  react-native         — iOS + Android only (no web export)
  expo                 — Build toolchain, device APIs
  expo-router          — File-based navigation
  expo-notifications   — Push notifications (iOS APNs + Android FCM)
  expo-av              — Audio recording for voice queries
  expo-speech          — TTS for bot response playback
  expo-image-picker    — Photo uploads for complaints
  expo-camera          — QR code scanning (society join)
  expo-secure-store    — Secure token storage

State & Data:
  zustand              — Global state (auth, society context)
  @tanstack/react-query — Server state, caching, loading states
  @panchayat/shared    — Generated types, Zod schemas, API client (NEW v2.1)

UI:
  Custom design system (see Style Guide; tokens come from @panchayat/shared)
  react-native-reanimated — Animations
  react-native-gesture-handler — Swipe gestures
  @shopify/flash-list  — High-performance lists (100+ items)

Dev Tools:
  typescript           — Type safety throughout
  eslint + prettier    — Code quality
  jest + testing-library/react-native — Unit tests

User base on this app:
  - Residents (primary, ~95% of usage)
  - Committee members
  - Secretaries — only for daily quick actions (approve a join request,
    post a notice, glance at complaints). Heavy admin work goes to web.
```

### Frontend (App 2): Web — Next.js 14 — Secretary Admin + Founder Super Admin (v2.1)

**Single Next.js project hosting two distinct surfaces**, separated by route group and subdomain. Same codebase, same deploy, same shared components — but middleware enforces hard role/auth boundaries.

```
Core:
  next@14              — App Router, React Server Components, streaming
  react@18             — UI
  typescript           — Strict mode
  @panchayat/shared    — Generated types, Zod schemas, API client, design tokens

Routing:
  app/(admin)/*        — Secretary heavy admin    → admin.panchayat.in
  app/(ops)/*          — Founder super admin      → ops.panchayat.in
  middleware.ts        — Reads Host header, role-checks JWT, rewrites/redirects

Data & Server:
  @tanstack/react-query — Server state, mutation, optimistic updates
  @tanstack/react-table — Headless table for rosters, cost tables, billing
  swr                   — Lightweight polling for live KPIs (30s refresh)

Charts & Viz:
  recharts             — Line, bar, area, pie, sparklines
  visx                 — Heatmaps and complex viz (feature-interaction calendar)
  @nivo/calendar       — GitHub-style activity calendar

UI:
  shadcn/ui            — Component primitives (Radix-based, copy-paste, no runtime cost)
  tailwindcss          — Utility CSS (Tailwind config built from @panchayat/shared/tokens)
  lucide-react         — Icons
  cmdk                 — Command palette (Cmd+K to jump to society)
  sonner               — Toast notifications
  date-fns             — Date math (IST-aware)

Forms & Validation:
  react-hook-form      — Form state
  zod                  — Schema validation (shared with backend Pydantic via @panchayat/shared)

File Upload (where Expo Web failed):
  uploadthing OR react-dropzone + tus-js-client — Resumable, multi-file, drag-drop
  Direct-to-Supabase Storage signed URLs

Auth:
  jose                 — JWT decode/verify (re-exports from @panchayat/shared)
  @simplewebauthn/browser — WebAuthn for super_admin (ops route group only)
  Cloudflare Access in front of ops.panchayat.in — IP allowlist + Zero Trust SSO

Export & Reporting:
  papaparse            — CSV export
  react-pdf            — Invoice rendering
  jspdf-autotable      — Tabular PDFs

Hosting:
  Vercel               — Single Next.js project, two custom domains pointing to it
                         admin.panchayat.in  → /(admin)
                         ops.panchayat.in    → /(ops)
```

**Why one Next.js project for two surfaces, not two separate projects?**
- Shared components (KPI card, data table, drawer, chart wrappers) live once.
- Shared auth context, JWT refresh logic, error boundaries.
- Single `pnpm dev` boots everything for solo dev workflow.
- Single Vercel project = single env-var management.
- Hard isolation still possible via middleware + route groups + role checks at API.
- Bundle isolation: route groups don't share client JS; ops users don't download admin code and vice-versa.

### Backend: Python FastAPI

```
Web Framework:
  fastapi              — Async, high performance, auto-docs
  uvicorn              — ASGI server
  pydantic v2          — Request/response validation

AI/RAG:
  langchain            — RAG pipeline orchestration
  openai               — GPT-4o-mini, Whisper, embeddings
  pymupdf (fitz)       — PDF text extraction
  python-docx          — DOCX text extraction
  tiktoken             — Token counting for chunking

Database:
  supabase-py          — Supabase client
  asyncpg              — Async PostgreSQL driver
  pgvector             — Vector similarity search

Utilities:
  python-jose          — JWT validation
  httpx                — Async HTTP client
  celery + redis       — Background jobs (PDF processing, email reports)
  apscheduler          — Scheduled tasks (daily digests, monthly reports)
  sentry-sdk           — Error tracking

Testing:
  pytest + pytest-asyncio
  httpx (async test client)
```

### Infrastructure

```
Hosting:
  Railway              — FastAPI backend (auto-deploy from GitHub)
  Vercel               — Optional: Next.js web admin panel
  Expo EAS             — Mobile app builds + OTA updates

Database:
  Supabase             — PostgreSQL + pgvector + Auth + Storage + Realtime

Analytics:
  Mixpanel             — Event tracking (free tier: 20M events/month)
  Metabase             — Self-hosted BI dashboards (free)
  Custom Supabase table — Raw event log backup

Monitoring:
  Sentry               — Error tracking (free tier)
  Railway metrics      — CPU/memory/request monitoring
  Uptime Robot         — Uptime monitoring (free)
```

---

## 3. DATABASE SCHEMA

### 3.1 Core Tables

```sql
-- SOCIETIES (one row per housing society)
CREATE TABLE societies (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,
  address         TEXT,
  city            TEXT NOT NULL DEFAULT 'Mumbai',
  pincode         TEXT,
  total_flats     INTEGER,
  society_code    TEXT UNIQUE NOT NULL,        -- 6-char code e.g. "PALM42"
  subscription_tier TEXT DEFAULT 'free'        -- free / standard / premium
                    CHECK (subscription_tier IN ('free', 'standard', 'premium')),
  subscription_valid_until TIMESTAMPTZ,
  razorpay_customer_id TEXT,                  -- for billing (Phase 3)
  is_active       BOOLEAN DEFAULT true,
  onboarded_at    TIMESTAMPTZ DEFAULT NOW(),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- USERS (residents, committee, secretaries)
CREATE TABLE users (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  phone           TEXT NOT NULL,
  name            TEXT,
  flat_number     TEXT NOT NULL,
  role            TEXT DEFAULT 'resident'
                    CHECK (role IN ('resident', 'committee', 'secretary', 'super_admin')),
  is_approved     BOOLEAN DEFAULT false,       -- secretary must approve
  is_active       BOOLEAN DEFAULT true,
  fcm_token       TEXT,                        -- for push notifications
  expo_push_token TEXT,                        -- Expo push token
  preferred_language TEXT DEFAULT 'en'
                    CHECK (preferred_language IN ('en', 'hi', 'mr')),
  joined_at       TIMESTAMPTZ DEFAULT NOW(),
  last_active_at  TIMESTAMPTZ,
  UNIQUE(society_id, phone)                   -- phone unique per society
);

-- DOCUMENTS (bye-laws, AGM minutes, circulars)
CREATE TABLE documents (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  title           TEXT NOT NULL,
  doc_type        TEXT NOT NULL
                    CHECK (doc_type IN ('bye-law', 'agm', 'circular', 'rule', 'other')),
  file_url        TEXT NOT NULL,               -- Supabase Storage URL
  file_size_bytes INTEGER,
  uploaded_by     UUID REFERENCES users(id),
  is_indexed      BOOLEAN DEFAULT false,       -- RAG pipeline processed?
  indexed_at      TIMESTAMPTZ,
  chunk_count     INTEGER DEFAULT 0,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- EMBEDDINGS (pgvector — RAG chunks)
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE embeddings (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  document_id     UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunk_text      TEXT NOT NULL,
  embedding       vector(1536),               -- text-embedding-3-small dimension
  section_ref     TEXT,                       -- "Bye-Law 4.2, Page 12"
  chunk_index     INTEGER,                    -- position in document
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Vector similarity search index
CREATE INDEX ON embeddings
  USING ivfflat (embedding vector_cosine_ops)
  WITH (lists = 100);

-- NOTICES
CREATE TABLE notices (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  posted_by       UUID NOT NULL REFERENCES users(id),
  title           TEXT NOT NULL,
  body            TEXT NOT NULL,
  category        TEXT NOT NULL
                    CHECK (category IN ('maintenance', 'event', 'emergency', 'general', 'rule')),
  is_pinned       BOOLEAN DEFAULT false,
  is_active       BOOLEAN DEFAULT true,
  expires_at      TIMESTAMPTZ,               -- auto-archive after this date
  read_by         UUID[] DEFAULT '{}',       -- array of user_ids who read it
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- COMPLAINTS
CREATE TABLE complaints (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  raised_by       UUID NOT NULL REFERENCES users(id),
  category        TEXT NOT NULL
                    CHECK (category IN ('plumbing', 'electrical', 'parking', 'noise',
                                        'cleanliness', 'security', 'lift', 'other')),
  description     TEXT NOT NULL,
  photo_urls      TEXT[] DEFAULT '{}',
  is_anonymous    BOOLEAN DEFAULT false,
  status          TEXT DEFAULT 'open'
                    CHECK (status IN ('open', 'assigned', 'in_progress', 'resolved', 'closed')),
  assigned_to     UUID REFERENCES users(id),
  resolution_notes TEXT,
  resolution_time_hours NUMERIC,             -- auto-calculated on close
  reopened_count  INTEGER DEFAULT 0,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  resolved_at     TIMESTAMPTZ,
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- VENDORS
CREATE TABLE vendors (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID REFERENCES societies(id) ON DELETE CASCADE, -- NULL = platform-wide
  name            TEXT NOT NULL,
  phone           TEXT NOT NULL,
  category        TEXT NOT NULL
                    CHECK (category IN ('plumber', 'electrician', 'carpenter',
                                        'pest_control', 'ac_repair', 'painter', 'other')),
  description     TEXT,
  avg_rating      NUMERIC(2,1) DEFAULT 0,
  total_reviews   INTEGER DEFAULT 0,
  is_verified     BOOLEAN DEFAULT false,     -- verified by committee
  is_active       BOOLEAN DEFAULT true,
  added_by        UUID REFERENCES users(id),
  last_called_by  UUID REFERENCES users(id),
  last_called_at  TIMESTAMPTZ,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- VENDOR REVIEWS
CREATE TABLE vendor_reviews (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  vendor_id       UUID NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
  society_id      UUID NOT NULL REFERENCES societies(id),
  reviewed_by     UUID NOT NULL REFERENCES users(id),
  rating          INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
  review_text     TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(vendor_id, reviewed_by)             -- one review per user per vendor
);

-- BOT INTERACTIONS (track everything)
CREATE TABLE bot_interactions (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id),
  user_id         UUID NOT NULL REFERENCES users(id),
  session_id      TEXT,                      -- group related queries
  query_text      TEXT NOT NULL,
  query_type      TEXT NOT NULL CHECK (query_type IN ('text', 'voice')),
  response_text   TEXT NOT NULL,
  source_documents JSONB,                    -- [{doc_title, section_ref, chunk_text}]
  response_time_ms INTEGER,
  was_helpful     BOOLEAN,                   -- thumbs up/down (nullable = no feedback)
  escalated_to_human BOOLEAN DEFAULT false,
  platform        TEXT CHECK (platform IN ('ios', 'android', 'web', 'whatsapp')),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- EVENTS
CREATE TABLE events (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id),
  created_by      UUID NOT NULL REFERENCES users(id),
  title           TEXT NOT NULL,
  description     TEXT,
  event_date      TIMESTAMPTZ NOT NULL,
  location        TEXT,
  event_type      TEXT CHECK (event_type IN ('ganpati', 'diwali', 'agm', 'sports', 'other')),
  budget_allocated NUMERIC(10,2) DEFAULT 0,
  budget_spent    NUMERIC(10,2) DEFAULT 0,
  tasks           JSONB DEFAULT '[]',        -- [{id, title, assigned_to, is_done}]
  volunteer_ids   UUID[] DEFAULT '{}',
  status          TEXT DEFAULT 'planning'
                    CHECK (status IN ('planning', 'active', 'completed', 'cancelled')),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ANALYTICS EVENTS (raw event log — every user action)
CREATE TABLE analytics_events (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID REFERENCES societies(id),
  user_id         UUID REFERENCES users(id),
  event_name      TEXT NOT NULL,             -- "bot_query", "complaint_raised", etc.
  event_properties JSONB DEFAULT '{}',       -- flexible payload
  platform        TEXT CHECK (platform IN ('ios', 'android', 'web', 'whatsapp')),
  session_id      TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Partition analytics_events by month for query performance
CREATE INDEX analytics_events_society_idx ON analytics_events(society_id, created_at DESC);
CREATE INDEX analytics_events_name_idx ON analytics_events(event_name, created_at DESC);

-- COMPLAINT ROUTING RULES (secretary sets once)
CREATE TABLE complaint_routing (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id),
  category        TEXT NOT NULL,
  assigned_to     UUID NOT NULL REFERENCES users(id),
  UNIQUE(society_id, category)
);

-- ============================================================
-- NEW v2.0 — SUPER ADMIN / OPS TABLES
-- ============================================================

-- AI PROVIDERS REGISTRY (configurable, hot-swappable)
CREATE TABLE ai_providers (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,                     -- "openai", "anthropic", "groq", "together", "self-hosted"
  capability      TEXT NOT NULL                      -- chat / embed / stt / tts
                    CHECK (capability IN ('chat','embed','stt','tts')),
  model_id        TEXT NOT NULL,                     -- "gpt-4o-mini", "claude-haiku-4-5", "whisper-1"
  base_url        TEXT,                              -- override for self-hosted
  api_key_env     TEXT NOT NULL,                     -- env var name, never the key itself
  price_input_per_1k  NUMERIC(10,6) NOT NULL,        -- ₹ per 1k input tokens
  price_output_per_1k NUMERIC(10,6) NOT NULL,        -- ₹ per 1k output tokens
  status          TEXT DEFAULT 'active'
                    CHECK (status IN ('active','disabled','failover_only')),
  priority        INTEGER NOT NULL DEFAULT 100,      -- lower = preferred
  success_rate_24h NUMERIC(5,2),                     -- updated by health check job
  p95_latency_ms  INTEGER,
  last_error_at   TIMESTAMPTZ,
  last_error_msg  TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Per-society provider override (optional)
CREATE TABLE society_provider_overrides (
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  capability      TEXT NOT NULL,
  provider_id     UUID NOT NULL REFERENCES ai_providers(id),
  PRIMARY KEY(society_id, capability)
);

-- API USAGE LOGS (every external API call — the source of truth for cost)
CREATE TABLE api_usage_logs (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID REFERENCES societies(id) ON DELETE SET NULL,
  user_id         UUID REFERENCES users(id) ON DELETE SET NULL,
  provider_id     UUID REFERENCES ai_providers(id),
  capability      TEXT NOT NULL,
  endpoint        TEXT,                              -- internal endpoint that triggered this
  input_tokens    INTEGER DEFAULT 0,
  output_tokens   INTEGER DEFAULT 0,
  duration_ms     INTEGER,
  cost_inr        NUMERIC(10,4) NOT NULL DEFAULT 0,  -- computed at log time
  status          TEXT NOT NULL                      -- success / error / timeout / cached
                    CHECK (status IN ('success','error','timeout','cached','rate_limited')),
  error_code      TEXT,
  request_meta    JSONB DEFAULT '{}',                -- flexible (e.g., {"interaction_id": "..."})
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Hot-path indexes (this table grows fast — millions of rows expected)
CREATE INDEX api_usage_society_time_idx ON api_usage_logs(society_id, created_at DESC);
CREATE INDEX api_usage_provider_time_idx ON api_usage_logs(provider_id, created_at DESC);
CREATE INDEX api_usage_user_time_idx ON api_usage_logs(user_id, created_at DESC);
-- Partition by month after it crosses 10M rows (pg_partman)

-- COST AGGREGATES (pre-rolled daily — fast dashboard reads)
CREATE TABLE cost_aggregates_daily (
  date            DATE NOT NULL,
  society_id      UUID REFERENCES societies(id) ON DELETE CASCADE,
  provider_id     UUID REFERENCES ai_providers(id),
  capability      TEXT,
  total_calls     INTEGER NOT NULL DEFAULT 0,
  cached_calls    INTEGER NOT NULL DEFAULT 0,
  error_calls     INTEGER NOT NULL DEFAULT 0,
  total_input_tokens   BIGINT NOT NULL DEFAULT 0,
  total_output_tokens  BIGINT NOT NULL DEFAULT 0,
  total_cost_inr  NUMERIC(12,4) NOT NULL DEFAULT 0,
  PRIMARY KEY (date, society_id, provider_id, capability)
);

-- Cron job at 00:05 IST rolls yesterday's api_usage_logs → cost_aggregates_daily
-- Keep raw logs 90 days; aggregates forever.

-- COST CAPS (budget enforcement — checked before every paid API call)
CREATE TABLE cost_caps (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  scope           TEXT NOT NULL                     -- "global", "society", "user"
                    CHECK (scope IN ('global','society','user')),
  scope_id        UUID,                              -- NULL for global; else society_id or user_id
  period          TEXT NOT NULL                      -- "day", "month"
                    CHECK (period IN ('day','month')),
  cap_inr         NUMERIC(10,2) NOT NULL,
  on_breach       TEXT NOT NULL                      -- "alert", "throttle", "block"
                    CHECK (on_breach IN ('alert','throttle','block')),
  is_active       BOOLEAN DEFAULT true,
  created_by      UUID REFERENCES users(id),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- BILLING EVENTS (immutable financial event log — Razorpay webhooks land here)
CREATE TABLE billing_events (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id),
  event_type      TEXT NOT NULL                     -- subscription_started, payment_succeeded, payment_failed, refund_issued, plan_changed, comp_granted
                    CHECK (event_type IN (
                      'subscription_started','payment_succeeded','payment_failed',
                      'refund_issued','plan_changed','comp_granted','subscription_cancelled',
                      'invoice_generated','invoice_paid','dunning_started','auto_suspended'
                    )),
  amount_inr      NUMERIC(10,2),
  from_plan       TEXT,
  to_plan         TEXT,
  razorpay_payment_id TEXT,
  razorpay_payload JSONB,
  invoice_url     TEXT,
  notes           TEXT,
  initiated_by    UUID REFERENCES users(id),         -- founder for manual actions, NULL for automated
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX billing_events_society_idx ON billing_events(society_id, created_at DESC);

-- MONTHLY P&L (snapshot per month — founder edits manual cost line items, system auto-fills variable ones)
CREATE TABLE monthly_pnl (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  month           DATE NOT NULL UNIQUE,             -- first day of month
  revenue_subscriptions NUMERIC(12,2) DEFAULT 0,    -- auto from billing_events
  revenue_one_time      NUMERIC(12,2) DEFAULT 0,
  cost_ai_total         NUMERIC(12,2) DEFAULT 0,    -- auto from cost_aggregates_daily
  cost_supabase         NUMERIC(12,2) DEFAULT 0,    -- manual entry
  cost_railway          NUMERIC(12,2) DEFAULT 0,    -- manual entry
  cost_msg91            NUMERIC(12,2) DEFAULT 0,
  cost_storage          NUMERIC(12,2) DEFAULT 0,
  cost_other            JSONB DEFAULT '[]',         -- [{name, amount}]
  cash_on_hand          NUMERIC(12,2),              -- manual, founder updates monthly
  notes                 TEXT,
  finalised_at          TIMESTAMPTZ,                -- once finalised, becomes immutable
  finalised_by          UUID REFERENCES users(id)
);

-- FEATURE FLAGS (gradual rollout / per-society betas)
CREATE TABLE feature_flags (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  key             TEXT UNIQUE NOT NULL,             -- "whatsapp_bot", "voice_hindi"
  description     TEXT,
  rollout_strategy TEXT NOT NULL                    -- all / none / tier / society_list / percentage
                    CHECK (rollout_strategy IN ('all','none','tier','society_list','percentage')),
  rollout_config  JSONB DEFAULT '{}',               -- {"tier": "premium"} or {"society_ids": [...]} or {"percentage": 25}
  is_active       BOOLEAN DEFAULT true,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_by      UUID REFERENCES users(id)
);

-- PLATFORM ALERTS (operational alerts feed for founder)
CREATE TABLE platform_alerts (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  severity        TEXT NOT NULL CHECK (severity IN ('p0','p1','p2')),
  alert_type      TEXT NOT NULL,                    -- budget_breach / indexing_failure / otp_failure / churn_signal / payment_failed / provider_down
  society_id      UUID REFERENCES societies(id),
  provider_id     UUID REFERENCES ai_providers(id),
  title           TEXT NOT NULL,
  description     TEXT,
  context         JSONB DEFAULT '{}',
  status          TEXT DEFAULT 'open'
                    CHECK (status IN ('open','acknowledged','resolved','snoozed')),
  acknowledged_by UUID REFERENCES users(id),
  acknowledged_at TIMESTAMPTZ,
  resolved_at     TIMESTAMPTZ,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX platform_alerts_open_idx ON platform_alerts(severity, created_at DESC) WHERE status = 'open';

-- AUDIT LOG (immutable — every super_admin action)
CREATE TABLE audit_log (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id        UUID NOT NULL REFERENCES users(id),
  actor_role      TEXT NOT NULL,
  action          TEXT NOT NULL,                    -- "society.suspend", "billing.refund", "provider.disable"
  target_type     TEXT,                             -- "society", "user", "provider", "billing_event"
  target_id       UUID,
  before_value    JSONB,
  after_value     JSONB,
  ip_address      INET,
  user_agent      TEXT,
  reason          TEXT,                             -- founder writes a reason for destructive actions
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Append-only — block updates and deletes via trigger
CREATE OR REPLACE FUNCTION block_audit_modifications() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'audit_log is append-only';
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER audit_log_immutable
  BEFORE UPDATE OR DELETE ON audit_log
  FOR EACH ROW EXECUTE FUNCTION block_audit_modifications();

-- ANNOUNCEMENTS (system-wide banners pushed to apps)
CREATE TABLE announcements (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title           TEXT NOT NULL,
  body            TEXT NOT NULL,
  severity        TEXT DEFAULT 'info'
                    CHECK (severity IN ('info','warning','critical')),
  audience        TEXT NOT NULL                     -- all / tier / city / society_list
                    CHECK (audience IN ('all','tier','city','society_list')),
  audience_config JSONB DEFAULT '{}',
  starts_at       TIMESTAMPTZ DEFAULT NOW(),
  expires_at      TIMESTAMPTZ NOT NULL,
  created_by      UUID NOT NULL REFERENCES users(id),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Add to societies table for v2.0
ALTER TABLE societies ADD COLUMN IF NOT EXISTS acquisition_source TEXT DEFAULT 'self_signup'
  CHECK (acquisition_source IN ('self_signup','founder_manual','referral','partnership'));
ALTER TABLE societies ADD COLUMN IF NOT EXISTS trial_ends_at TIMESTAMPTZ;
ALTER TABLE societies ADD COLUMN IF NOT EXISTS suspended_at TIMESTAMPTZ;
ALTER TABLE societies ADD COLUMN IF NOT EXISTS suspended_reason TEXT;
ALTER TABLE societies ADD COLUMN IF NOT EXISTS deletion_scheduled_at TIMESTAMPTZ;  -- 30-day soft delete
```

### 3.2 Row-Level Security (Data Isolation)

```sql
-- Enable RLS on all tables
ALTER TABLE notices ENABLE ROW LEVEL SECURITY;
ALTER TABLE complaints ENABLE ROW LEVEL SECURITY;
ALTER TABLE vendors ENABLE ROW LEVEL SECURITY;
ALTER TABLE bot_interactions ENABLE ROW LEVEL SECURITY;

-- Users can only see their own society's data
CREATE POLICY "society_isolation" ON notices
  FOR ALL USING (
    society_id = (
      SELECT society_id FROM users
      WHERE id = auth.uid()
    )
  );

-- Complaint visibility: residents see own + anonymous; committee sees all
CREATE POLICY "complaint_visibility" ON complaints
  FOR SELECT USING (
    society_id = (SELECT society_id FROM users WHERE id = auth.uid())
    AND (
      raised_by = auth.uid()
      OR is_anonymous = true
      OR (SELECT role FROM users WHERE id = auth.uid())
           IN ('secretary', 'committee', 'super_admin')
    )
  );

-- Bot interactions: user sees own history only (secretary sees all in society)
CREATE POLICY "bot_history" ON bot_interactions
  FOR SELECT USING (
    user_id = auth.uid()
    OR (SELECT role FROM users WHERE id = auth.uid())
         IN ('secretary', 'super_admin')
  );

-- ============================================================
-- v2.0 — SUPER ADMIN TABLES: super_admin role only
-- ============================================================
ALTER TABLE api_usage_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE cost_aggregates_daily ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_providers ENABLE ROW LEVEL SECURITY;
ALTER TABLE billing_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE feature_flags ENABLE ROW LEVEL SECURITY;
ALTER TABLE cost_caps ENABLE ROW LEVEL SECURITY;
ALTER TABLE monthly_pnl ENABLE ROW LEVEL SECURITY;

CREATE POLICY "super_admin_only" ON api_usage_logs
  FOR ALL USING (
    (SELECT role FROM users WHERE id = auth.uid()) = 'super_admin'
  );
-- (Repeat the same policy on all v2.0 super_admin tables.)
-- Exception: societies and users tables remain readable by their respective scopes —
-- super_admin gets cross-society read via separate "super_admin_can_read_all" policy.
```

---

## 4. API DESIGN

### 4.1 Base Configuration

```
Base URL:    https://api.panchayat.in/v1
Auth:        Bearer JWT (issued by Supabase Auth, validated by FastAPI)
Content-Type: application/json
Rate Limit:  100 requests/minute per user, 1000/minute per society
```

### 4.2 Endpoints

#### Authentication
```
POST   /auth/send-otp          Send OTP to phone number
POST   /auth/verify-otp        Verify OTP, receive JWT
POST   /auth/refresh            Refresh JWT token
DELETE /auth/logout             Invalidate token
```

#### Society Setup
```
POST   /societies               Create new society (secretary only)
GET    /societies/{id}          Get society details
PATCH  /societies/{id}          Update society info
GET    /societies/code/{code}   Resolve society code → society info (for join flow)
```

#### Users / Residents
```
GET    /users                   List society residents (secretary only)
POST   /users/join-request      Resident requests to join society
PATCH  /users/{id}/approve      Secretary approves join request
PATCH  /users/{id}/role         Change user role
PATCH  /users/{id}/fcm-token    Update push notification token
DELETE /users/{id}              Deactivate resident
```

#### Bot
```
POST   /bot/query               Text query → AI response
POST   /bot/voice-query         Voice file → transcribe → AI response
PATCH  /bot/interactions/{id}   Update was_helpful (thumbs up/down)
GET    /bot/history             User's query history (paginated)
GET    /bot/escalations         Unanswered queries (secretary only)
```

**POST /bot/query Request:**
```json
{
  "query": "Can I keep a dog in my flat?",
  "session_id": "sess_abc123"
}
```

**POST /bot/query Response:**
```json
{
  "interaction_id": "uuid",
  "response": "Yes, you can keep a dog, but you must register it...",
  "sources": [
    {
      "document_title": "Bye-Laws 2019",
      "section_ref": "Clause 14.3, Page 28",
      "excerpt": "Pets are permitted provided..."
    }
  ],
  "confidence": "high",
  "response_time_ms": 1240,
  "escalation_available": true
}
```

#### Documents
```
POST   /documents               Upload document (secretary only)
GET    /documents               List society documents
DELETE /documents/{id}          Delete document
GET    /documents/{id}/status   Check indexing status
POST   /documents/{id}/reindex  Re-trigger RAG indexing
```

#### Notices
```
GET    /notices                 List notices (filterable by category)
POST   /notices                 Create notice (secretary/committee)
GET    /notices/{id}            Get notice detail
PATCH  /notices/{id}            Edit notice
DELETE /notices/{id}            Delete/archive notice
POST   /notices/{id}/read       Mark notice as read by current user
```

#### Complaints
```
GET    /complaints              List complaints (role-filtered)
POST   /complaints              Raise complaint
GET    /complaints/{id}         Get complaint detail
PATCH  /complaints/{id}/status  Update status + notes
PATCH  /complaints/{id}/assign  Assign to committee member
POST   /complaints/{id}/reopen  Reopen resolved complaint
```

#### Vendors
```
GET    /vendors                 List vendors (filterable by category)
POST   /vendors                 Suggest/add vendor
PATCH  /vendors/{id}            Edit vendor
DELETE /vendors/{id}            Remove vendor
POST   /vendors/{id}/reviews    Add rating + review
PATCH  /vendors/{id}/verify     Mark as verified (committee only)
```

#### Analytics (Secretary/Admin)
```
GET    /analytics/overview      Society health summary
GET    /analytics/bot           Bot usage stats + top queries
GET    /analytics/complaints    Complaint resolution metrics
GET    /analytics/engagement    DAU/WAU/MAU + feature usage
GET    /analytics/vendors       Vendor usage stats
```

#### Super Admin / Founder Console (NEW v2.0 — `super_admin` role + WebAuthn required)

```
# Platform overview
GET    /admin/super/overview            Top-row KPIs (societies, MAU, queries, revenue, cost, P&L)
GET    /admin/super/activity-feed       Live event ticker (last 50 events)
GET    /admin/super/alerts              Alerts feed (open / acknowledged / resolved)
PATCH  /admin/super/alerts/{id}         Acknowledge / resolve / snooze

# Society management
GET    /admin/super/societies                   Paginated, sortable, filterable
GET    /admin/super/societies/{id}              Full society detail + timeline
POST   /admin/super/societies                   Manual onboarding
PATCH  /admin/super/societies/{id}/suspend      Suspend with reason
PATCH  /admin/super/societies/{id}/restore      Un-suspend
DELETE /admin/super/societies/{id}              Soft delete (30-day grace) + cascade
POST   /admin/super/societies/{id}/impersonate  Read-only secretary impersonation token (15-min expiry, audit-logged)
GET    /admin/super/societies/{id}/timeline     Raw event log

# AI providers
GET    /admin/super/providers                   List all providers + health
POST   /admin/super/providers                   Add new provider
PATCH  /admin/super/providers/{id}              Update price / status / priority
DELETE /admin/super/providers/{id}              Remove (only if no active dependencies)
POST   /admin/super/providers/{id}/test         Test call to provider, return latency + sample
PATCH  /admin/super/societies/{id}/provider     Set per-society provider override

# Cost & usage
GET    /admin/super/costs/summary               Today / 7d / 30d totals by provider, by society
GET    /admin/super/costs/by-society            Stacked bar data
GET    /admin/super/costs/by-provider           Provider cost breakdown
GET    /admin/super/costs/timeseries            Daily cost time series (chart input)
GET    /admin/super/costs/expensive-societies   Top N
GET    /admin/super/costs/expensive-users       Top N (abuse detection)
GET    /admin/super/costs/per-query-distribution  Histogram

# Cost caps
GET    /admin/super/caps                        List all active caps
POST   /admin/super/caps                        Create cap
PATCH  /admin/super/caps/{id}                   Update / disable
DELETE /admin/super/caps/{id}                   Remove
POST   /admin/super/caps/{id}/override          Temporarily lift for X hours

# Feature analytics
GET    /admin/super/features/heatmap            Calendar heatmap data
GET    /admin/super/features/funnel             Funnel for a specific feature
GET    /admin/super/features/stickiness         % of MAU using each feature ≥3x/wk
GET    /admin/super/features/cohort-retention   Retention curves

# Billing & revenue
GET    /admin/super/billing/subscriptions       All subscriptions with status
GET    /admin/super/billing/mrr                 MRR / ARR / churn metrics
PATCH  /admin/super/billing/{society_id}/plan   Upgrade / downgrade
POST   /admin/super/billing/{society_id}/comp   Grant free months
POST   /admin/super/billing/{society_id}/refund Refund a payment
POST   /admin/super/billing/{society_id}/invoice  Regenerate invoice (PDF)
GET    /admin/super/billing/aging               Outstanding receivables aging
GET    /admin/super/billing/events              Razorpay webhook event log

# P&L
GET    /admin/super/pnl/{month}                 Month P&L (auto + manual lines)
PATCH  /admin/super/pnl/{month}                 Update manual cost lines / cash on hand
POST   /admin/super/pnl/{month}/finalise        Lock the month (immutable)
GET    /admin/super/pnl/runway                  Trailing burn + cash → runway months

# Feature flags & announcements
GET    /admin/super/flags                       List flags
POST   /admin/super/flags                       Create flag
PATCH  /admin/super/flags/{key}                 Update rollout
POST   /admin/super/announcements               Push system-wide banner
DELETE /admin/super/announcements/{id}          Pull banner

# Audit
GET    /admin/super/audit                       Search audit log
GET    /admin/super/audit/export                CSV export

# Exports
GET    /admin/super/export/societies.csv
GET    /admin/super/export/users.csv
GET    /admin/super/export/costs.csv?from=&to=
GET    /admin/super/export/billing.csv?from=&to=
```

---

## 5. RAG PIPELINE DESIGN

### 5.1 Document Ingestion Pipeline

```python
# Triggered when secretary uploads a document
# Runs as background Celery task (non-blocking)

async def process_document(document_id: str, society_id: str):
    # 1. Fetch document from Supabase Storage
    file_bytes = await storage.download(document.file_url)

    # 2. Extract text based on file type
    if document.file_url.endswith('.pdf'):
        text = extract_pdf_text(file_bytes)       # PyMuPDF
    elif document.file_url.endswith('.docx'):
        text = extract_docx_text(file_bytes)      # python-docx
    else:
        text = file_bytes.decode('utf-8')

    # 3. Clean text
    text = clean_text(text)  # remove headers/footers, fix encoding

    # 4. Chunk text
    chunks = chunk_text(
        text,
        chunk_size=512,        # tokens
        chunk_overlap=50,      # tokens (context continuity)
        separator="\n\n"       # prefer paragraph breaks
    )

    # 5. Generate embeddings in batches (100 chunks per API call)
    for batch in batched(chunks, 100):
        embeddings = await openai.embeddings.create(
            model="text-embedding-3-small",
            input=[c.text for c in batch]
        )
        # 6. Store in pgvector
        await db.execute("""
            INSERT INTO embeddings
              (society_id, document_id, chunk_text, embedding, section_ref, chunk_index)
            VALUES ($1, $2, $3, $4, $5, $6)
        """, ...)

    # 7. Mark document as indexed
    await db.execute("""
        UPDATE documents SET is_indexed=true, indexed_at=NOW(), chunk_count=$1
        WHERE id=$2
    """, len(chunks), document_id)

    # 8. Notify secretary via push
    await push.send(secretary_expo_token, "Documents ready! Your AI bot is updated.")
```

### 5.2 Query Pipeline

```python
async def answer_query(
    query: str,
    society_id: str,
    user_id: str,
    query_type: str = "text"
) -> BotResponse:

    start_time = time.time()

    # 1. Check cache (Redis) — common questions repeat a lot
    cache_key = f"{society_id}:{hash(query.lower().strip())}"
    cached = await redis.get(cache_key)
    if cached:
        return cached  # saves ~1200ms + API cost

    # 2. Embed the query
    query_embedding = await openai.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )

    # 3. Vector similarity search — ONLY this society's documents
    chunks = await db.fetch("""
        SELECT chunk_text, section_ref, d.title as doc_title,
               1 - (embedding <=> $1) as similarity
        FROM embeddings e
        JOIN documents d ON d.id = e.document_id
        WHERE e.society_id = $2
        ORDER BY embedding <=> $1
        LIMIT 5
    """, query_embedding.data[0].embedding, society_id)

    # 4. Check if we have relevant context
    if not chunks or chunks[0]['similarity'] < 0.7:
        return BotResponse(
            response="I don't have information about this in your society's documents.",
            confidence="none",
            escalation_available=True
        )

    # 5. Build prompt
    context = "\n\n".join([
        f"[{c['doc_title']} — {c['section_ref']}]\n{c['chunk_text']}"
        for c in chunks
    ])

    prompt = f"""You are the AI assistant for a Mumbai housing society.
Answer the resident's question using ONLY the provided society documents.
Always cite the document name and section.
If you're not sure, say so clearly and suggest they contact the secretary.
Never give legal advice — only describe what the documents say.

SOCIETY DOCUMENTS:
{context}

RESIDENT QUESTION: {query}

Answer in clear, simple English. Be concise."""

    # 6. Generate response
    response = await openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
        temperature=0.1  # low temperature = more factual, less creative
    )

    answer = response.choices[0].message.content

    # 7. Cache for 24 hours
    await redis.setex(cache_key, 86400, answer)

    # 8. Log interaction (async, non-blocking)
    asyncio.create_task(log_interaction(
        society_id, user_id, query, query_type, answer,
        chunks, int((time.time() - start_time) * 1000)
    ))

    return BotResponse(
        response=answer,
        sources=[{"doc_title": c['doc_title'], "section_ref": c['section_ref']} for c in chunks[:3]],
        confidence="high" if chunks[0]['similarity'] > 0.85 else "medium",
        response_time_ms=int((time.time() - start_time) * 1000)
    )
```

---

## 6. AUTHENTICATION FLOW

```
RESIDENT LOGIN FLOW:

1. App → POST /auth/send-otp { phone: "+919876543210" }
2. FastAPI → MSG91 API → SMS OTP to phone
3. User enters OTP in app
4. App → POST /auth/verify-otp { phone, otp }
5. FastAPI validates OTP → calls Supabase Auth signInWithOTP
6. Supabase returns access_token + refresh_token
7. App stores tokens in expo-secure-store (encrypted device storage)
8. Every subsequent API call: Authorization: Bearer <access_token>
9. FastAPI middleware decodes JWT → extracts user_id + society_id
10. All DB queries filtered by society_id automatically

TOKEN EXPIRY:
- Access token: 1 hour
- Refresh token: 30 days
- App silently refreshes in background when access token < 5 min remaining

SECURITY:
- OTP: 6-digit numeric, expires in 5 minutes, max 3 attempts
- Failed attempts: 15-minute lockout after 3 failures
- JWT contains: user_id, society_id, role (signed by Supabase secret)
- Role changes invalidate all existing JWTs for that user
```

---

## 7. MULTI-TENANCY DESIGN

### Complete Isolation Strategy

Every piece of data is tagged with `society_id`. There are three layers of isolation:

**Layer 1 — Application Layer**
FastAPI extracts `society_id` from JWT on every request. All queries explicitly filter by it.

**Layer 2 — Database Layer (Supabase RLS)**
Even if application code has a bug and forgets to filter, Supabase's Row-Level Security policies automatically restrict data to the correct society. This is the safety net.

**Layer 3 — Vector Search Isolation**
The pgvector similarity search always includes `WHERE society_id = $society_id`. Society A's bye-laws are never returned for Society B's query.

### Society Onboarding Sequence

```
1. Secretary signs up with phone OTP
2. POST /societies { name, address, pincode, total_flats }
3. System generates unique 6-char society_code
4. Secretary's user record created with role='secretary'
5. Secretary uploads bye-laws → background indexing starts
6. Secretary shares join link: app://join/PALM42
7. Resident opens link → enters phone → OTP → flat number
8. POST /users/join-request { society_code, flat_number }
9. Secretary gets push: "Priya Sharma (Flat 402) wants to join"
10. Secretary approves → resident gets access + welcome push
```

---

## 8. ANALYTICS ARCHITECTURE

### Event Taxonomy

Every user action fires two things:
1. A Mixpanel event (real-time analytics, funnels, cohorts)
2. A row in `analytics_events` table (permanent raw log, your own data warehouse)

```python
# analytics.py — called from every API endpoint
async def track(
    event_name: str,
    user_id: str,
    society_id: str,
    properties: dict,
    platform: str
):
    # 1. Mixpanel (non-blocking)
    asyncio.create_task(
        mixpanel.track(user_id, event_name, {
            **properties,
            "society_id": society_id,
            "platform": platform,
            "$time": datetime.utcnow().isoformat()
        })
    )

    # 2. Raw log in Supabase (non-blocking)
    asyncio.create_task(
        db.execute("""
            INSERT INTO analytics_events
              (society_id, user_id, event_name, event_properties, platform)
            VALUES ($1, $2, $3, $4, $5)
        """, society_id, user_id, event_name, properties, platform)
    )
```

### Standard Events to Track

```
User Events:
  app_opened              {platform}
  bot_query_sent          {query_type, category, response_time_ms}
  bot_feedback            {was_helpful, interaction_id}
  bot_escalated           {interaction_id}
  notice_opened           {notice_id, category, time_since_posted_minutes}
  complaint_raised        {category, is_anonymous, has_photo}
  complaint_status_viewed {complaint_id, status}
  vendor_viewed           {vendor_id, category, source}
  vendor_called           {vendor_id, category, time_of_day}
  vendor_rated            {vendor_id, rating}
  event_volunteer_joined  {event_id}

Secretary Events:
  document_uploaded       {doc_type, file_size_mb}
  document_indexed        {doc_id, chunk_count, time_taken_seconds}
  notice_posted           {category, has_expiry}
  complaint_assigned      {complaint_id, category}
  complaint_resolved      {complaint_id, resolution_time_hours}
  resident_approved       {user_id}
  analytics_dashboard_viewed {}

System Events:
  complaint_escalated     {complaint_id, hours_overdue}
  monthly_report_sent     {society_id, report_period}
  subscription_upgraded   {from_tier, to_tier}
  subscription_churned    {society_id, tenure_months}
```

---

## 9. NOTIFICATION SYSTEM

### Push Notification Strategy (Expo Notifications)

```javascript
// Expo push notification via FastAPI backend

// Backend stores Expo push tokens when user registers device
PATCH /users/{id}/fcm-token
{ "expo_push_token": "ExponentPushToken[xxxxxx]" }

// Notification types and priorities:
EMERGENCY_NOTICE   → Immediate, bypasses mute settings
COMPLAINT_UPDATE   → Standard, respects mute
NEW_NOTICE         → Standard, respects mute
JOIN_APPROVED      → Standard
COMPLAINT_ASSIGNED → Standard (to committee member)
COMPLAINT_OVERDUE  → Standard (to secretary)
BOT_ESCALATION     → Standard (to secretary)
MONTHLY_REPORT     → Low priority

// Backend sends via Expo Push API
async def send_push(
    expo_tokens: list[str],
    title: str,
    body: str,
    data: dict,         # deep link data
    priority: str = "normal"  # normal | high
):
    messages = [{
        "to": token,
        "title": title,
        "body": body,
        "data": data,
        "priority": priority,
        "sound": "default"
    } for token in expo_tokens]

    # Expo handles APNs (iOS) and FCM (Android) routing
    async with httpx.AsyncClient() as client:
        await client.post(
            "https://exp.host/--/api/v2/push/send",
            json=messages,
            headers={"Accept-Encoding": "gzip, deflate"}
        )
```

---

## 10. FILE STORAGE

```
Supabase Storage Buckets:

/society-documents/{society_id}/{document_id}.pdf
  → Bye-laws, AGM minutes, circulars
  → Access: secretary read/write, all society members read
  → Max: 50MB per file

/complaint-photos/{society_id}/{complaint_id}/{photo_index}.jpg
  → Complaint evidence photos
  → Access: complaint raiser + committee/secretary only
  → Max: 5MB per photo, 5 photos per complaint

/voice-queries/{society_id}/{interaction_id}.webm
  → Temporary voice recordings for Whisper transcription
  → Auto-deleted after 24 hours (cron job)
  → Access: uploader only

/vendor-photos/{society_id}/{vendor_id}.jpg
  → Vendor profile photos (optional)
  → Access: all society members
  → Max: 2MB

/event-assets/{society_id}/{event_id}/
  → Event poster, photos, receipts
  → Access: all society members
  → Max: 10MB per event
```

---

## 11. CACHING STRATEGY

```
Two-layer caching to minimise OpenAI API costs:

LAYER 1: Response Cache (Redis, 24-hour TTL)
  Key:   {society_id}:{md5(query.lower().strip())}
  Value: Full BotResponse JSON
  Why:   "Can I keep a dog?" gets asked 50x/month per society.
         Cache hit = zero API cost + 3x faster response.
  Invalidate: When society uploads new documents (re-index)

LAYER 2: Embedding Cache (Supabase table)
  Key:   {society_id}:{md5(chunk_text)}
  Value: embedding vector
  Why:   When secretary re-uploads a slightly edited bye-law,
         unchanged chunks don't need re-embedding.
  Saves: ~60% of embedding costs on document updates.

LAYER 3: TanStack Query (Client-side)
  - Notices: cache for 5 minutes
  - Vendor directory: cache for 1 hour
  - Complaint list: no cache (needs real-time)
  - User profile: cache for 1 day
```

---

## 12. SCALING STRATEGY — SUPABASE vs AWS

### 12.1 Supabase: What You're Getting

Supabase is a managed platform built on top of:
- PostgreSQL (your actual database)
- PostgREST (auto-generated REST API)
- GoTrue (authentication)
- Realtime (websockets via Postgres logical replication)
- Storage (S3-compatible object storage)

**What this means:** You're not locked into a proprietary system. You're locked into PostgreSQL, which is the most portable database in the world.

### 12.2 When Supabase is the Right Choice

Stay on Supabase until you hit these thresholds:

| Metric | Supabase Comfort Zone | Warning Zone | Migrate Zone |
|--------|-----------------------|--------------|--------------|
| DB storage | < 500GB | 500GB–2TB | > 2TB |
| Monthly active users | < 100,000 | 100K–500K | > 500K |
| DB connections | < 500 concurrent | 500–1,000 | > 1,000 |
| Monthly revenue | < ₹50L | ₹50L–₹2Cr | > ₹2Cr |
| Societies | < 2,000 | 2,000–5,000 | > 5,000 |

For your first 12-24 months, Supabase is objectively the right choice. Here's why:

- Zero DevOps required (no DBAs, no infrastructure engineers)
- Automatic backups, failover, SSL
- pgvector support is built-in
- Row-Level Security is first-class
- Costs ₹0–₹4,000/month vs ₹30,000+/month for equivalent AWS RDS + EC2

### 12.3 Migration Path (When the Time Comes)

The migration from Supabase to AWS is NOT a rewrite. It's a database move + some re-wiring.

```
PHASE A: Intermediate (Societies: 2,000–5,000)
Supabase → Supabase + AWS hybrid

Keep using:
  Supabase Auth         → It works fine, keep it
  Supabase Storage      → Or migrate to AWS S3 (easy swap)

Move to AWS:
  AWS RDS PostgreSQL    → Same DB, AWS-managed
  ElastiCache Redis     → Better caching performance
  AWS ECS (Fargate)     → Scale FastAPI backend horizontally
  AWS CloudFront CDN    → Faster app delivery across India

Your FastAPI backend just points to a new DATABASE_URL.
pgvector works natively on RDS PostgreSQL 15+.
Migration time: 2 weeks for an experienced backend developer.

PHASE B: Full AWS (Societies: 5,000+)
Move everything to AWS proper:

  AWS Aurora PostgreSQL  → Managed, auto-scaling PostgreSQL
  AWS ECS or EKS         → Containerised FastAPI at scale
  AWS S3 + CloudFront    → File storage + CDN
  AWS SQS + Lambda       → Background jobs (replace Celery)
  AWS Cognito            → Auth (or keep Supabase Auth)
  AWS RDS Read Replicas  → Scale read-heavy queries

Cost at this scale: ₹1,50,000–₹3,00,000/month
Revenue at this scale: ₹5–₹10Cr/month
Gross margin maintained: 85%+
```

### 12.4 The Architecture Decision Framework

```
                    ┌─────────────────────────────────────┐
                    │         ARE YOU > 5,000 SOCIETIES?  │
                    └──────────────┬──────────────────────┘
                                   │
               ┌───────────────────┴──────────────────────┐
              NO                                          YES
               │                                           │
    ┌──────────▼──────────┐                    ┌──────────▼──────────┐
    │  DO YOU HAVE A      │                    │  MOVE TO AWS PHASE B │
    │  DEDICATED DEVOPS   │                    │  You have budget +   │
    │  ENGINEER?          │                    │  engineering team    │
    └──────────┬──────────┘                    └─────────────────────┘
               │
    ┌──────────┴──────────┐
   NO                    YES
    │                     │
┌───▼────┐           ┌────▼──────────────────────┐
│ STAY ON│           │ CONSIDER AWS PHASE A       │
│SUPABASE│           │ (Hybrid: AWS infra,        │
│        │           │  Supabase Auth stays)      │
└────────┘           └───────────────────────────┘
```

### 12.5 What NOT to Do

Do NOT prematurely migrate to AWS because it "sounds more scalable." Every month you spend on DevOps at 50 societies is a month you're not talking to secretaries, improving the bot, or acquiring customers.

The rule: **Supabase until the pain is real. Migrate when the bill justifies a DevOps hire.**

---

## 13. SECURITY ARCHITECTURE

### Data Classification

| Data Type | Sensitivity | Storage | Encryption |
|-----------|------------|---------|-----------|
| User phone numbers | High | Supabase DB | At-rest AES-256 |
| Bye-law documents | Medium | Supabase Storage | At-rest AES-256 |
| Complaint descriptions | High | Supabase DB | At-rest AES-256 |
| Voice recordings | High | Supabase Storage | At-rest, auto-deleted in 24h |
| Anonymous complaint metadata | High | Supabase DB | Row-Level Security |
| Analytics events | Low | Supabase DB + Mixpanel | Standard |

### API Security

```python
# FastAPI security middleware

# 1. JWT validation on every protected route
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    if request.url.path not in PUBLIC_ROUTES:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        payload = validate_jwt(token)  # raises 401 if invalid
        request.state.user_id = payload["sub"]
        request.state.society_id = payload["society_id"]
        request.state.role = payload["role"]
    return await call_next(request)

# 2. Rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_user_id)

@app.post("/bot/query")
@limiter.limit("20/minute")  # 20 bot queries per minute max
async def bot_query(...): ...

# 3. Input validation (Pydantic rejects malformed input automatically)
class BotQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=1000)
    session_id: Optional[str] = Field(None, pattern=r'^[a-zA-Z0-9_-]+$')

# 4. SQL injection prevention: always use parameterised queries
# Never: f"SELECT * FROM notices WHERE society_id = '{society_id}'"
# Always: await db.fetch("SELECT * FROM notices WHERE society_id = $1", society_id)
```

---

## 14. DEPLOYMENT & CI/CD

### Development → Production Pipeline

```
Developer pushes to GitHub
    │
    ├── main branch push
    │       │
    │       ▼
    │   GitHub Actions CI:
    │   - Run pytest (unit + integration tests)
    │   - Run ESLint + TypeScript checks
    │   - Security scan (bandit for Python)
    │   - If all pass → deploy to production
    │
    └── feature/* branch push
            │
            ▼
        Deploy to staging environment
        Run test suite
        Manual QA check

PRODUCTION DEPLOYMENTS:

FastAPI Backend:
  → Railway auto-deploys from main branch
  → Zero-downtime rolling deploy
  → Rollback: Railway "redeploy previous" in 30 seconds

Mobile App:
  → Code changes: Expo OTA Update (no App Store review needed)
  → Breaking changes: Expo EAS Build → App Store/Play Store submission
  → OTA updates reach users within 10 minutes of push

Database Migrations:
  → Managed in /migrations/ folder
  → Applied manually via Supabase dashboard or supabase-py CLI
  → Always backwards-compatible during deploy window
```

### Environment Variables

```bash
# FastAPI (.env)
DATABASE_URL=postgresql://...supabase.co/postgres
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=eyJ...
SUPABASE_JWT_SECRET=your-jwt-secret
OPENAI_API_KEY=sk-...
REDIS_URL=redis://...
MSG91_API_KEY=...
MIXPANEL_TOKEN=...
SENTRY_DSN=https://...

# React Native (app.config.ts — only non-secret values)
EXPO_PUBLIC_API_URL=https://api.panchayat.in/v1
EXPO_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=eyJ...   # anon key is safe to expose
EXPO_PUBLIC_MIXPANEL_TOKEN=...
```

---

## 15. SUPER ADMIN CONSOLE ARCHITECTURE (NEW v2.0)

### 15.1 Topology

```
┌──────────────────────────────────────────────────────────────────┐
│                      Founder's Browser                           │
│                  (Chrome on 27" desktop)                         │
└───────────────────────────┬──────────────────────────────────────┘
                            │ https://ops.panchayat.in
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Cloudflare Access                             │
│  - IP allowlist (founder's home + office IPs)                    │
│  - Zero-Trust SSO (Google identity + WebAuthn challenge)         │
│  - Rejects all unauthenticated traffic at the edge               │
└───────────────────────────┬──────────────────────────────────────┘
                            │ verified identity in header
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│        Vercel Edge — Next.js 14 (App Router, RSC)                │
│  - Server components fetch from FastAPI directly                 │
│  - Client components handle interactivity (filters, charts)      │
│  - Route segments code-split per console section                 │
└───────────────────────────┬──────────────────────────────────────┘
                            │ Bearer JWT (super_admin claims)
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│        FastAPI /admin/super/*  (same backend, separate router)   │
│  - require_role("super_admin") dependency on every endpoint      │
│  - require_webauthn_step_up on destructive endpoints             │
│    (suspend, delete, refund, finalise P&L)                       │
│  - All actions write to audit_log automatically                  │
└───────────────────────────┬──────────────────────────────────────┘
                            ▼
                       Supabase PostgreSQL
```

### 15.2 Page Structure (Next.js App Router)

```
/app
├── /(auth)/login                     # WebAuthn challenge UI
├── /(console)
│   ├── layout.tsx                    # Sidebar + topbar + Cmd+K palette
│   ├── page.tsx                      # / — Platform overview dashboard
│   ├── /societies
│   │   ├── page.tsx                  # Roster table
│   │   ├── new/page.tsx              # Manual onboarding form
│   │   └── /[id]
│   │       ├── page.tsx              # Society detail
│   │       ├── timeline/page.tsx
│   │       ├── billing/page.tsx
│   │       └── costs/page.tsx
│   ├── /providers
│   │   ├── page.tsx                  # Provider registry
│   │   └── /[id]/page.tsx            # Edit + test provider
│   ├── /costs
│   │   ├── page.tsx                  # Cost dashboard with filters
│   │   ├── caps/page.tsx             # Budget caps management
│   │   └── alerts/page.tsx           # Cost alert config
│   ├── /features
│   │   ├── page.tsx                  # Heatmap + funnels
│   │   └── flags/page.tsx            # Feature flag rollout
│   ├── /billing
│   │   ├── page.tsx                  # Subscription roster
│   │   ├── revenue/page.tsx          # MRR / ARR charts
│   │   └── aging/page.tsx
│   ├── /pnl
│   │   ├── page.tsx                  # Month P&L
│   │   └── runway/page.tsx
│   ├── /alerts/page.tsx              # Alerts feed
│   ├── /announcements/page.tsx
│   ├── /audit/page.tsx               # Audit log search
│   └── /exports/page.tsx
└── /api/auth/[...]                   # WebAuthn registration / verification
```

### 15.3 Key UX Patterns

**Cmd+K command palette** — type any society code, user phone, or action ("suspend palm42", "refund last payment") and execute from anywhere.

**Live KPI strip** — top of every page, refreshes every 30s via SWR. Always visible: total societies, MAU, queries today, cost today, alerts open.

**Step-up auth on destructive actions** — touching a hardware key required to suspend/delete society, refund payment, finalise P&L, disable a provider. WebAuthn challenge inline, not a redirect.

**Reason field on destructive actions** — modal forces founder to type a reason. Reason persists in `audit_log.reason`. Required for DPDP defensibility.

**Read-only safe mode** — toggle in topbar. When ON, all mutate buttons grey out. Use this when sharing screen with investors / accountant.

**Dark mode default** — desktop ops console at 11pm. White screen at 11pm is hostile.

### 15.4 Real-Time Updates

```
Two real-time mechanisms:

1. Supabase Realtime (websocket)
   - Subscribes to platform_alerts INSERT events
   - New P0 alert → toast in console + Telegram bot ping
   - New billing_event → live update in society detail page

2. SWR polling (30s interval)
   - KPI strip
   - Activity feed
   - Cost counters

Rationale: alerts need <1s latency; counters need eventual consistency.
Polling is cheaper than maintaining many websocket subs.
```

### 15.5 Cron Jobs (apscheduler / GitHub Actions)

```
00:05 IST daily   → Roll yesterday's api_usage_logs into cost_aggregates_daily
00:10 IST daily   → Compute society_health metrics (DAU, churn signals, indexing failures)
00:15 IST daily   → Evaluate alert rules → insert into platform_alerts
00:20 IST daily   → Sync Razorpay payment statuses → upsert billing_events
08:00 IST daily   → Email digest to founder (summary of last 24h)
01:00 IST 1st-of-month → Auto-fill monthly_pnl revenue_subscriptions and cost_ai_total
                       → Notify founder to update manual cost lines
*/5 minutes       → Provider health check: ping each active ai_provider with a no-op
                  → Update success_rate_24h, p95_latency_ms
                  → If success_rate < 90%, auto-degrade priority + create P1 alert
*/15 minutes      → Refresh cost_caps cache in Redis (so enforcement is fast)
```

### 15.6 Alert Rules (declarative)

```python
ALERT_RULES = [
    {
        "name": "global_daily_budget_breach",
        "severity": "p0",
        "query": "SELECT SUM(cost_inr) FROM api_usage_logs WHERE created_at >= today",
        "threshold": 500,
        "operator": ">",
        "channels": ["console", "telegram", "email"]
    },
    {
        "name": "society_runaway_cost",
        "severity": "p1",
        "per_society": True,
        "query": "SELECT SUM(cost_inr) FROM api_usage_logs WHERE society_id=$1 AND created_at >= today",
        "threshold": 50,
        "operator": ">",
        "channels": ["console", "telegram"]
    },
    {
        "name": "provider_5xx_spike",
        "severity": "p1",
        "per_provider": True,
        "query": "SELECT (COUNT(*) FILTER (WHERE status='error'))::float / NULLIF(COUNT(*),0) FROM api_usage_logs WHERE provider_id=$1 AND created_at >= now() - interval '15 min'",
        "threshold": 0.10,
        "operator": ">",
        "channels": ["console", "telegram"]
    },
    {
        "name": "society_churn_signal",
        "severity": "p2",
        "per_society": True,
        "query": "DAU drop > 50% week-on-week with prior 4-week avg DAU > 5",
        "channels": ["console", "email"]
    },
    {
        "name": "complaint_escalation_backlog",
        "severity": "p2",
        "per_society": True,
        "query": "COUNT(complaints WHERE status IN ('open','assigned') AND now() - created_at > interval '48h')",
        "threshold": 5,
        "operator": ">",
        "channels": ["console"]
    },
]
```

### 15.7 Security Hardening (Super Admin Only)

- **Subdomain isolation:** `ops.panchayat.in` is on a different Vercel project with different env vars and different deploy keys. A compromise of the main app deploy does not reach the console.
- **WebAuthn mandatory:** No password fallback. Phone OTP not accepted for super_admin role. Hardware key (YubiKey) or platform authenticator (Touch ID / Windows Hello).
- **IP allowlist via Cloudflare Access:** Only founder's known IPs reach the console. Travel mode: temporary allowlist via Cloudflare dashboard, expires in 24h.
- **Step-up on destructive:** Even within an authenticated session, every destructive endpoint re-challenges WebAuthn.
- **JWT scope:** super_admin JWTs are short-lived (15 min) and include a `console_session_id`. Refresh requires WebAuthn re-challenge after 4 hours.
- **No service-account API keys:** All super admin actions are tied to a specific human identity. No "panchayat-bot" account that bypasses audit.
- **Audit immutability:** PostgreSQL trigger blocks UPDATE/DELETE on `audit_log`. Even Supabase service-role can't modify it without explicit ALTER TABLE.
- **Egress firewall:** ops.panchayat.in cannot make outbound requests to arbitrary domains — only to `api.panchayat.in`. Prevents data exfiltration via XSS.

---

## 16. AI PROVIDER ABSTRACTION & COST TRACKING (NEW v2.0)

### 16.1 The Problem

The original v1.0 architecture hard-coded OpenAI as the chat / embedding / STT provider. Three issues:

1. **Cost lock-in:** OpenAI prices change. Anthropic Claude Haiku is often 60% cheaper for the same quality on Indian English / Hindi document Q&A.
2. **No failover:** OpenAI 5xx → bot is broken for everyone.
3. **No cost visibility:** Costs are seen only when the monthly bill arrives.

### 16.2 The Provider Router

A thin Python module that sits between application code and AI APIs:

```python
# providers/router.py

from typing import Literal
from .base import ProviderResponse

Capability = Literal["chat", "embed", "stt", "tts"]

class ProviderRouter:
    """
    Single entrypoint for every AI call in the platform.
    - Picks the right provider based on society override + global priority
    - Enforces cost caps before the call
    - Logs every call to api_usage_logs with computed cost_inr
    - Falls over to next provider on 5xx / rate limit
    """

    async def call(
        self,
        capability: Capability,
        society_id: str,
        user_id: str | None,
        endpoint: str,
        **kwargs
    ) -> ProviderResponse:

        # 1. Pre-flight cost cap check (Redis-backed, fast)
        if not await caps.allow(society_id, user_id, capability):
            raise CostCapBreached(scope="society", society_id=society_id)

        # 2. Resolve provider chain
        chain = await providers.resolve_chain(society_id, capability)
        # e.g., [anthropic-haiku, openai-gpt4o-mini, groq-llama] in priority order

        last_error = None
        for provider in chain:
            try:
                # 3. Make the call
                started = time.time()
                response = await provider.invoke(**kwargs)
                duration_ms = int((time.time() - started) * 1000)

                # 4. Compute cost
                cost_inr = (
                    response.input_tokens / 1000 * provider.price_input_per_1k
                  + response.output_tokens / 1000 * provider.price_output_per_1k
                )

                # 5. Log usage (async, non-blocking)
                asyncio.create_task(usage_logger.log(
                    society_id=society_id,
                    user_id=user_id,
                    provider_id=provider.id,
                    capability=capability,
                    endpoint=endpoint,
                    input_tokens=response.input_tokens,
                    output_tokens=response.output_tokens,
                    duration_ms=duration_ms,
                    cost_inr=cost_inr,
                    status="success",
                    request_meta=kwargs.get("meta", {})
                ))

                # 6. Increment Redis cap counter
                await caps.consume(society_id, user_id, cost_inr)

                return response

            except (ProviderError5xx, RateLimitError) as e:
                last_error = e
                # Log the failed attempt
                await usage_logger.log(
                    society_id=society_id, provider_id=provider.id,
                    capability=capability, status="error",
                    error_code=str(e), cost_inr=0, ...
                )
                continue  # try next in chain

        raise NoProvidersAvailable(capability=capability, last_error=last_error)
```

### 16.3 Cost Cap Enforcement (Redis-Backed)

```python
# caps.py
# Hot path — must be sub-millisecond. Counters live in Redis.

async def allow(society_id: str, user_id: str | None, capability: str) -> bool:
    today = date.today().isoformat()
    month = date.today().strftime("%Y-%m")

    # Load active caps (cached for 60s)
    caps_for_society = await redis_cache.get(f"caps:society:{society_id}")
    caps_for_user    = await redis_cache.get(f"caps:user:{user_id}") if user_id else None
    caps_global      = await redis_cache.get(f"caps:global")

    # Read current spend counters
    spend_today_society = float(await redis.get(f"spend:society:{society_id}:{today}") or 0)
    spend_month_society = float(await redis.get(f"spend:society:{society_id}:{month}") or 0)
    spend_today_global  = float(await redis.get(f"spend:global:{today}") or 0)
    spend_today_user    = float(await redis.get(f"spend:user:{user_id}:{today}") or 0) if user_id else 0

    # Evaluate every applicable cap
    for cap in (caps_for_society or []) + (caps_for_user or []) + (caps_global or []):
        spend = {
            ("society", "day"):   spend_today_society,
            ("society", "month"): spend_month_society,
            ("global",  "day"):   spend_today_global,
            ("user",    "day"):   spend_today_user,
        }.get((cap.scope, cap.period), 0)

        if spend >= cap.cap_inr:
            if cap.on_breach == "block":
                return False
            elif cap.on_breach == "throttle":
                return random.random() > 0.8  # 80% of requests blocked
            else:  # alert
                await alerts.create_if_new("budget_breach", scope=cap.scope, scope_id=cap.scope_id)

    return True

async def consume(society_id: str, user_id: str | None, cost_inr: float):
    today = date.today().isoformat()
    month = date.today().strftime("%Y-%m")
    pipe = redis.pipeline()
    pipe.incrbyfloat(f"spend:society:{society_id}:{today}", cost_inr)
    pipe.expire(f"spend:society:{society_id}:{today}", 86400 * 2)
    pipe.incrbyfloat(f"spend:society:{society_id}:{month}", cost_inr)
    pipe.expire(f"spend:society:{society_id}:{month}", 86400 * 35)
    pipe.incrbyfloat(f"spend:global:{today}", cost_inr)
    pipe.expire(f"spend:global:{today}", 86400 * 2)
    if user_id:
        pipe.incrbyfloat(f"spend:user:{user_id}:{today}", cost_inr)
        pipe.expire(f"spend:user:{user_id}:{today}", 86400 * 2)
    await pipe.execute()
```

### 16.4 Cost Aggregation Pipeline

```
Real-time path (every API call):
  api_usage_logs INSERT  ──►  Redis spend counters incremented
                          ──►  cost_caps evaluated for next request

Batch path (daily, 00:05 IST):
  Yesterday's api_usage_logs
       │
       ▼
  Group by (society_id, provider_id, capability)
       │
       ▼
  UPSERT cost_aggregates_daily
       │
       ▼
  Truncate api_usage_logs > 90 days old (raw retention policy)

Why two paths:
  - Real-time path: budget enforcement, must be fast, approximate is OK
  - Batch path: dashboard queries, must be accurate, can be eventually consistent
```

### 16.5 Provider Switching Without Redeploys

```
Founder opens /admin/super/providers
  │
  ▼
Sets Anthropic Claude Haiku 4.5 status = active, priority = 50
Sets OpenAI GPT-4o-mini priority = 100 (failover)
  │
  ▼
PATCH /admin/super/providers/{id}
  │
  ▼
DB updated + Redis provider chain cache invalidated
  │
  ▼
Within 60s, all new bot queries route to Claude Haiku first
  │
  ▼
If Claude Haiku 5xx → automatic failover to GPT-4o-mini
  │
  ▼
If founder sees Anthropic outage on Twitter, sets status = disabled
   → All traffic routes to OpenAI without any redeploy
```

### 16.6 Cost Per Query Target

```
Target unit economics for the bot (the most expensive feature):

Per bot query:
  - 1 embedding call (query text):  ~50 tokens × ₹0.0008/1k  = ₹0.00004
  - 1 chat call (with 5 chunk context, ~2k input, ~300 output):
    OpenAI 4o-mini: 2k × ₹0.0125/1k + 0.3k × ₹0.05/1k       = ₹0.040
    Claude Haiku:   2k × ₹0.0067/1k + 0.3k × ₹0.033/1k      = ₹0.023
  - Cache hit rate: ~40% (no API call, ₹0)
  
Effective cost per query:
  OpenAI only:     ~₹0.024
  Claude primary:  ~₹0.014
  
At 300 queries/society/month (12-month target):
  OpenAI only:     ₹7.2/society/month
  Claude primary:  ₹4.2/society/month
  
Standard tier price: ₹2,500/society/month
Bot cost as % of revenue: 0.17–0.29%

This is well within healthy SaaS margins (target <5% on AI cost).
The cost console exists to make sure runaway prompts or abuse never push
this past 5%.
```


---

## 17. MONOREPO STRUCTURE & SHARED PACKAGE STRATEGY (NEW v2.1)

### 17.1 Repository Layout

```
panchayat/
├── apps/
│   ├── mobile/                    # Expo / React Native (iOS + Android)
│   │   ├── app/                   # expo-router screens
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── app.config.ts
│   │   └── package.json
│   │
│   ├── web/                       # Next.js 14 — admin + ops
│   │   ├── app/
│   │   │   ├── (admin)/           # admin.panchayat.in route group
│   │   │   │   ├── layout.tsx     # secretary chrome
│   │   │   │   ├── page.tsx
│   │   │   │   ├── documents/
│   │   │   │   ├── residents/
│   │   │   │   ├── analytics/
│   │   │   │   └── ...
│   │   │   ├── (ops)/             # ops.panchayat.in route group
│   │   │   │   ├── layout.tsx     # founder chrome
│   │   │   │   ├── page.tsx       # platform overview
│   │   │   │   ├── societies/
│   │   │   │   ├── providers/
│   │   │   │   ├── costs/
│   │   │   │   └── ...
│   │   │   ├── login/             # shared login (auto-routes by role)
│   │   │   └── api/               # Next.js route handlers (auth callbacks only)
│   │   ├── components/
│   │   │   ├── ui/                # shadcn primitives
│   │   │   ├── shared/            # KPI card, table wrapper, chart wrapper
│   │   │   ├── admin/             # admin-only components
│   │   │   └── ops/               # ops-only components
│   │   ├── middleware.ts          # Host-based routing + role check
│   │   └── package.json
│   │
│   └── api/                       # Python FastAPI backend
│       ├── routers/
│       ├── services/
│       ├── providers/             # AI provider router (Section 16)
│       └── pyproject.toml
│
├── packages/
│   └── shared/                    # @panchayat/shared
│       ├── src/
│       │   ├── api/               # OpenAPI-generated TS client
│       │   │   ├── generated.ts   # auto-generated, do not edit
│       │   │   └── client.ts      # axios wrapper with auth interceptors
│       │   ├── schemas/           # Zod schemas (shared input validation)
│       │   ├── tokens/            # design tokens (colors, spacing, type)
│       │   ├── auth/              # JWT decode, role helpers
│       │   ├── types/             # cross-app TS types
│       │   └── index.ts
│       ├── codegen.ts             # script that fetches /openapi.json
│       └── package.json
│
├── pnpm-workspace.yaml
├── turbo.json                     # Turborepo for incremental builds
├── package.json                   # workspace root
└── README.md
```

### 17.2 The Shared Package Contract

`@panchayat/shared` is the seam between Mobile and Web. It must contain:

**1. Generated API types** — produced by `pnpm codegen`, which:
- Hits `https://api.panchayat.in/openapi.json`
- Runs `openapi-typescript` to produce `generated.ts`
- Commits the file to git (never hand-edited)

```typescript
// packages/shared/src/api/generated.ts (auto-generated)
export interface paths {
  "/api/bot/query": {
    post: {
      requestBody: { content: { "application/json": components["schemas"]["BotQueryRequest"] } };
      responses: { 200: { content: { "application/json": components["schemas"]["BotQueryResponse"] } } };
    };
  };
  // ... all endpoints
}
export interface components {
  schemas: {
    BotQueryRequest: { query: string; session_id?: string };
    BotQueryResponse: { interaction_id: string; response: string; sources: Source[] /* ... */ };
    // ... all DTOs
  };
}
```

**2. API client** — thin axios wrapper, both apps import:

```typescript
// packages/shared/src/api/client.ts
import axios from "axios";
import type { paths } from "./generated";

export function createApiClient(opts: {
  baseURL: string;
  getToken: () => Promise<string | null>;
  onUnauthenticated: () => void;
}) {
  const client = axios.create({ baseURL: opts.baseURL });
  client.interceptors.request.use(async (cfg) => {
    const token = await opts.getToken();
    if (token) cfg.headers.Authorization = `Bearer ${token}`;
    return cfg;
  });
  client.interceptors.response.use(
    (r) => r,
    (e) => {
      if (e.response?.status === 401) opts.onUnauthenticated();
      throw e;
    }
  );
  return client;
}

// Mobile app token source: expo-secure-store
// Web app token source: cookie / next-auth session
// Both apps inject their own getToken — same client, different transport
```

**3. Zod schemas** — request/response validation, also used for forms:

```typescript
// packages/shared/src/schemas/bot.ts
import { z } from "zod";

export const BotQueryRequestSchema = z.object({
  query: z.string().min(3).max(1000),
  session_id: z.string().regex(/^[a-zA-Z0-9_-]+$/).optional(),
});

export type BotQueryRequest = z.infer<typeof BotQueryRequestSchema>;
// Backend Pydantic schema mirrors this — kept in sync via PR review checklist
```

**4. Design tokens** — plain TS, both platforms map them:

```typescript
// packages/shared/src/tokens/index.ts
export const colors = {
  primary:    { 50: "#F0FDF4", 500: "#16A34A", 700: "#15803D" },
  accent:     { 500: "#EAB308" },
  semantic:   { error: "#DC2626", warning: "#F59E0B", success: "#16A34A" },
} as const;

export const spacing = { 1: 4, 2: 8, 3: 12, 4: 16, 6: 24, 8: 32 } as const;

export const typography = {
  h1:   { size: 28, lineHeight: 36, weight: "700" },
  body: { size: 14, lineHeight: 20, weight: "400" },
} as const;
```

```typescript
// apps/web/tailwind.config.ts
import { colors, spacing } from "@panchayat/shared/tokens";
export default {
  theme: { extend: { colors, spacing } }
};

// apps/mobile/components/Text.tsx
import { typography } from "@panchayat/shared/tokens";
const styles = StyleSheet.create({
  h1: { fontSize: typography.h1.size, lineHeight: typography.h1.lineHeight }
});
```

**5. Auth helpers** — JWT decode + role check:

```typescript
// packages/shared/src/auth/jwt.ts
export interface PanchayatJWT {
  sub: string;        // user_id
  society_id: string;
  role: "resident" | "committee" | "secretary" | "super_admin";
  exp: number;
}

export function decodeJWT(token: string): PanchayatJWT { /* ... */ }
export function hasRole(jwt: PanchayatJWT, ...roles: PanchayatJWT["role"][]) { /* ... */ }
export function isExpired(jwt: PanchayatJWT) { /* ... */ }
```

### 17.3 Codegen Pipeline (Critical for Avoiding Drift)

```
Backend deploy to staging
    │
    ▼
GitHub Actions: smoke-test FastAPI
    │
    ▼
GitHub Actions: cd packages/shared && pnpm codegen
    │
    ▼
Diff packages/shared/src/api/generated.ts
    │
    ├── No diff → done
    └── Diff exists → open PR "Sync API types" with diff
        │
        ▼
    PR triggers TypeScript check across:
      - apps/web    (build must pass)
      - apps/mobile (build must pass)
        │
        ├── Both pass → auto-merge
        └── Either fails → human review (a backend change broke a client)
```

This catches breaking API changes at PR-time, not in production.

### 17.4 Web Middleware (Host-Based Routing)

```typescript
// apps/web/middleware.ts
import { NextResponse, type NextRequest } from "next/server";
import { decodeJWT, hasRole, isExpired } from "@panchayat/shared/auth";

const ADMIN_HOST = "admin.panchayat.in";
const OPS_HOST = "ops.panchayat.in";

export function middleware(req: NextRequest) {
  const host = req.headers.get("host") ?? "";
  const token = req.cookies.get("panchayat_jwt")?.value;
  const url = req.nextUrl.clone();

  // Public routes
  if (url.pathname.startsWith("/login") || url.pathname.startsWith("/api/auth")) {
    return NextResponse.next();
  }

  // Auth gate
  if (!token) {
    url.pathname = "/login";
    return NextResponse.redirect(url);
  }
  const jwt = decodeJWT(token);
  if (isExpired(jwt)) {
    url.pathname = "/login";
    return NextResponse.redirect(url);
  }

  // Host → route group + role check
  if (host === ADMIN_HOST) {
    if (!hasRole(jwt, "secretary", "committee", "super_admin")) {
      return NextResponse.redirect(new URL("/login", req.url));
    }
    if (!url.pathname.startsWith("/(admin)") && !url.pathname.startsWith("/admin")) {
      url.pathname = `/(admin)${url.pathname}`;
      return NextResponse.rewrite(url);
    }
  }

  if (host === OPS_HOST) {
    if (!hasRole(jwt, "super_admin")) {
      return NextResponse.redirect(new URL("/login", req.url));
    }
    // Additional WebAuthn session check on ops routes
    const webauthnSession = req.cookies.get("webauthn_session")?.value;
    if (!webauthnSession) {
      url.pathname = "/login?step=webauthn";
      return NextResponse.redirect(url);
    }
    if (!url.pathname.startsWith("/(ops)") && !url.pathname.startsWith("/ops")) {
      url.pathname = `/(ops)${url.pathname}`;
      return NextResponse.rewrite(url);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
```

### 17.5 Deploy Topology

```
┌──────────────────────────────────────────────────────────┐
│                     Vercel Project A                     │
│                  apps/web (single Next.js)               │
│                                                          │
│  Custom domains:                                         │
│   admin.panchayat.in  ─┐                                 │
│   ops.panchayat.in    ─┤── same deployment, same build   │
│                        │   middleware splits by host      │
│                                                          │
│  Env vars:                                               │
│    NEXT_PUBLIC_API_URL = https://api.panchayat.in        │
│    SUPABASE_URL, SUPABASE_ANON_KEY                       │
│    WEBAUTHN_RP_ID = panchayat.in                         │
│                                                          │
│  Cloudflare Access in front of ops.panchayat.in only:    │
│    IP allowlist + WebAuthn challenge                     │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                  EAS Build (Expo)                        │
│                  apps/mobile                             │
│                                                          │
│   iOS App Store + Google Play                            │
│   OTA updates via expo-updates                           │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                  Railway / Render                        │
│                  apps/api (FastAPI)                      │
│                                                          │
│   api.panchayat.in                                       │
│   Auto-deploys from main branch                          │
│   /openapi.json publicly accessible (no secrets)         │
└──────────────────────────────────────────────────────────┘
```

### 17.6 The Risks This Introduces (Honest Take)

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| API contract drifts between Mobile and Web | High without discipline | Codegen pipeline (17.3) — automated, runs every backend deploy |
| Auth state diverges (cookie vs SecureStore) | Medium | Single `@panchayat/shared/auth` module; both apps inject `getToken` |
| Design system drifts | High | Single `tokens/` module; lint rule blocks hard-coded colors |
| Solo dev loses ~30% velocity per feature (must ship to both) | Certain | Accept it. Web first, mobile within 1 week. Set hard rule. |
| Mobile feature lags web indefinitely | High | Sprint reviews force parity check. Anything web-only flagged. |
| Two CI pipelines balloon costs | Low | Turborepo caches. Vercel + GitHub Actions free tiers handle it. |
| Mobile build breaks because someone changed shared types | Medium | CI checks BOTH apps' typecheck on every PR to `packages/shared` |

### 17.7 What If You Stayed on Single Expo Codebase?

For honesty's sake — when single codebase still wins:

- You're pre-MVP, no secretaries onboarded, no admin UI complexity yet → stay single, save weeks.
- Your "admin" needs are minimal (a few CRUD screens, no analytics) → Expo Web can do it.
- You have less than 4 weeks of runway and need to ship anything → don't refactor; ship.

When the split is right (your case):
- Secretary admin is shaping up to be 15+ screens with file uploads, charts, tables.
- Founder console is desktop-only by design with WebAuthn, command palette, complex tables.
- You've already hit Expo Web pain — every new admin screen costs 2x what it should.
- You have ML+full-stack background; Next.js will not slow you down.

The split pays for itself in 3–4 weeks. After that, web velocity is dramatically higher.

