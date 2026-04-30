# 🏗️ PANCHAYAT — System Design Document
**Version:** 1.0  
**Last Updated:** April 2026  
**Stack:** React Native + Expo (Frontend) · Python FastAPI (Backend/AI) · Supabase (Data)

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

---

## 1. ARCHITECTURE OVERVIEW

```
┌──────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│                                                                  │
│  ┌─────────────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │  iOS App        │  │ Android App  │  │   Web App         │  │
│  │  (Expo Go →     │  │ (Expo Go →   │  │  (Secretary       │  │
│  │  EAS Build)     │  │  EAS Build)  │  │   Admin Panel)    │  │
│  └────────┬────────┘  └──────┬───────┘  └────────┬──────────┘  │
│           └─────────────────┼──────────────────────┘            │
│                             │  React Native + Expo              │
└─────────────────────────────┼────────────────────────────────────┘
                              │ HTTPS / WebSocket
┌─────────────────────────────▼────────────────────────────────────┐
│                       API GATEWAY LAYER                          │
│                                                                  │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │          Python FastAPI  (Railway / Render)              │  │
│   │  /api/auth   /api/bot   /api/complaints   /api/notices   │  │
│   │  /api/vendors   /api/events   /api/admin   /api/analytics│  │
│   └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
┌─────────▼──────┐   ┌────────▼────────┐  ┌──────▼──────────┐
│   SUPABASE     │   │  AI SERVICES    │  │   THIRD-PARTY   │
│                │   │                 │  │                 │
│ PostgreSQL     │   │ OpenAI GPT-4o   │  │ Expo Push       │
│ pgvector       │   │   -mini (RAG)   │  │ Notifications   │
│ Auth (OTP)     │   │ OpenAI Whisper  │  │                 │
│ Storage        │   │   (Voice STT)   │  │ Mixpanel        │
│ Realtime       │   │ OpenAI Embed    │  │ (Analytics)     │
│ Edge Functions │   │   (Vectors)     │  │                 │
└────────────────┘   └─────────────────┘  │ MSG91 (SMS OTP) │
                                          └─────────────────┘
```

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

### Frontend: React Native + Expo

```
Core:
  react-native         — Cross-platform mobile
  expo                 — Build toolchain, device APIs
  expo-router          — File-based navigation (like Next.js)
  expo-notifications   — Push notifications (iOS APNs + Android FCM)
  expo-av              — Audio recording for voice queries
  expo-speech          — TTS for bot response playback
  expo-image-picker    — Photo uploads for complaints
  expo-camera          — QR code scanning (society join)
  expo-secure-store    — Secure token storage

State & Data:
  zustand              — Global state (auth, society context)
  @tanstack/react-query — Server state, caching, loading states
  axios                — HTTP client

UI:
  Custom design system (see Style Guide)
  react-native-reanimated — Animations
  react-native-gesture-handler — Swipe gestures
  @shopify/flash-list  — High-performance lists (100+ items)

Dev Tools:
  typescript           — Type safety throughout
  eslint + prettier    — Code quality
  jest + testing-library/react-native — Unit tests
```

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
