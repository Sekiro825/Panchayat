# 📊 PANCHAYAT — Analytics, Observability & God-View Blueprint
**Version:** 1.0  
**Last Updated:** April 2026  
**Philosophy:** Track everything. Measure what matters. Act on signals.

---

## TABLE OF CONTENTS
1. Analytics Philosophy & Architecture
2. Event Taxonomy (Complete Catalog)
3. Client-Side Tracking (Every Tap, Scroll, Session)
4. Backend Observability (API, Latency, Errors)
5. AI/RAG Metrics (Tokens, Cost, Accuracy)
6. Financial & Burn Rate Tracking
7. Security & Threat Detection
8. Feedback & Sentiment System
9. God-View Dashboard (Platform Admin)
10. Society-Level Dashboard (Secretary View)
11. Alerting & Anomaly Detection
12. Data Pipeline & Storage
13. Privacy & Compliance
14. Implementation Roadmap

---

## 1. ANALYTICS PHILOSOPHY & ARCHITECTURE

### Three Rules

**Rule 1: Default to tracking.** If unsure whether to track something — track it. Storage is cheap. Missing data is permanent.

**Rule 2: Raw data stays forever.** Aggregations, dashboards, summaries are derived views. Raw event log never deleted (only compressed/archived after 90 days).

**Rule 3: Every metric has an owner.** Every dashboard panel maps to a decision someone makes. No vanity metrics.

### Architecture Overview

```
┌────────────────────────────────────────────────────────────────┐
│                     DATA COLLECTION LAYER                      │
│                                                                │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌──────────────┐ │
│  │ Client   │  │ Backend  │  │ AI/RAG    │  │ Infra/Ops    │ │
│  │ Events   │  │ Logs     │  │ Pipeline  │  │ Metrics      │ │
│  │(PostHog) │  │(Structlog│  │(Custom)   │  │(Railway/Supa)│ │
│  └────┬─────┘  └────┬─────┘  └─────┬─────┘  └──────┬───────┘ │
└───────┼──────────────┼──────────────┼───────────────┼──────────┘
        │              │              │               │
┌───────▼──────────────▼──────────────▼───────────────▼──────────┐
│                    DATA INGESTION LAYER                         │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Supabase analytics_events table             │  │
│  │              (raw event log — permanent store)           │  │
│  └───────────────────────┬──────────────────────────────────┘  │
│                          │                                     │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │  PostHog (self-hosted or cloud)                          │  │
│  │  Real-time dashboards, funnels, cohorts, session replay  │  │
│  └───────────────────────┬──────────────────────────────────┘  │
│                          │                                     │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │  Metabase (self-hosted, free)                            │  │
│  │  God-View dashboard, SQL-based reports, scheduled emails │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

### Tool Choices

| Tool | Purpose | Cost | Why |
|------|---------|------|-----|
| **PostHog** (self-hosted) | Client analytics, session replay, feature flags, funnels | Free (self-hosted) | Open-source. Unlimited events. Session replays. Heatmaps. Feature flags. All-in-one. |
| **Supabase Table** | Raw event log (permanent) | Included | Your data. Your control. Never deleted. Queryable via SQL. |
| **Metabase** (self-hosted) | God-View dashboards, scheduled reports | Free | SQL-native. Connects directly to Supabase PostgreSQL. |
| **Sentry** | Error tracking, performance monitoring | Free tier | Stack traces, breadcrumbs, release tracking. |
| **Railway Metrics** | Server CPU/memory/requests | Included | Built into hosting platform. |

---

## 2. EVENT TAXONOMY (Complete Catalog)

Every event follows a consistent schema:

```typescript
interface AnalyticsEvent {
  event_name: string;          // "bot_query_sent"
  user_id: string;             // UUID
  society_id: string;          // UUID
  session_id: string;          // client-generated per app open
  timestamp: string;           // ISO 8601
  platform: "ios" | "android" | "web" | "whatsapp";
  app_version: string;         // "1.2.3"
  device_model?: string;       // "iPhone 14", "Samsung Galaxy S23"
  os_version?: string;         // "iOS 17.4", "Android 14"
  network_type?: string;       // "wifi" | "4g" | "5g" | "offline"
  screen_name?: string;        // current screen when event fired
  properties: Record<string, any>;  // event-specific payload
}
```

### 2.1 Session & Lifecycle Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `app_opened` | `{source: "cold_start" \| "background", time_since_last_open_hours}` | App foregrounded |
| `app_backgrounded` | `{session_duration_seconds, screens_visited: string[]}` | App backgrounded |
| `app_crashed` | `{error_message, stack_trace_hash, screen_name}` | Crash handler |
| `app_updated` | `{from_version, to_version, update_type: "ota" \| "store"}` | First open after update |
| `session_started` | `{is_first_session, days_since_install, login_method}` | New session begins |
| `session_ended` | `{duration_seconds, events_count, screens_visited}` | Inactivity timeout (5min) |
| `deep_link_opened` | `{url, source, target_screen}` | Deep link handler |
| `push_received` | `{notification_type, was_foreground}` | Push received |
| `push_tapped` | `{notification_type, time_since_sent_seconds}` | Push tapped |
| `push_dismissed` | `{notification_type}` | Push dismissed |

### 2.2 Navigation & UI Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `screen_viewed` | `{screen_name, time_on_previous_screen_ms, referrer_screen}` | Every screen mount |
| `tab_switched` | `{from_tab, to_tab}` | Tab bar tap |
| `button_tapped` | `{button_id, button_label, screen_name}` | Any button tap |
| `pull_to_refresh` | `{screen_name, had_new_data}` | Pull-to-refresh action |
| `scroll_depth` | `{screen_name, max_scroll_percent, content_height}` | Scroll milestone (25%, 50%, 75%, 100%) |
| `search_performed` | `{query, screen_name, results_count}` | Search action |
| `modal_opened` | `{modal_name, trigger}` | Bottom sheet / modal |
| `modal_dismissed` | `{modal_name, method: "swipe" \| "button" \| "backdrop"}` | Modal closed |
| `error_screen_shown` | `{error_type, error_code, screen_name}` | Error UI displayed |
| `empty_state_shown` | `{screen_name, content_type}` | Empty state displayed |
| `swipe_action` | `{direction, target_element, screen_name}` | Swipe gesture |
| `long_press` | `{target_element, screen_name}` | Long press detected |

### 2.3 Authentication Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `otp_requested` | `{phone_masked, is_retry, attempt_number}` | OTP send button |
| `otp_entered` | `{is_valid, time_to_enter_seconds, attempt_number}` | OTP submit |
| `otp_failed` | `{error_type: "expired" \| "wrong" \| "rate_limited"}` | Invalid OTP |
| `login_success` | `{method, is_new_user, time_to_complete_seconds}` | Auth complete |
| `login_failed` | `{error_type, attempt_count}` | Auth failed |
| `logout` | `{reason: "manual" \| "token_expired" \| "forced"}` | Logout |
| `join_request_sent` | `{society_code, flat_number}` | Join society |
| `join_approved` | `{time_to_approval_hours}` | Secretary approves |
| `join_rejected` | `{reason}` | Secretary rejects |

### 2.4 Bot/AI Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `bot_query_started` | `{query_type: "text" \| "voice", query_length_chars}` | Send tapped |
| `bot_query_completed` | `{query_type, response_time_ms, confidence, sources_count, tokens_used, was_cached, cost_usd}` | Response received |
| `bot_query_failed` | `{error_type, query_type}` | Error response |
| `bot_voice_recording_started` | `{has_mic_permission}` | Mic button held |
| `bot_voice_recording_completed` | `{duration_seconds, file_size_kb}` | Recording stopped |
| `bot_voice_transcription_completed` | `{duration_ms, word_count, language_detected}` | Whisper returns |
| `bot_feedback_given` | `{interaction_id, was_helpful, feedback_text}` | Thumbs up/down |
| `bot_escalated` | `{interaction_id, query_text_preview}` | "Ask Secretary" tapped |
| `bot_source_tapped` | `{interaction_id, document_title, section_ref}` | Source citation tapped |
| `bot_conversation_cleared` | `{messages_count}` | Clear chat |
| `bot_suggested_query_tapped` | `{query_text, position}` | Suggested question tapped |

### 2.5 Notice Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `notice_posted` | `{category, has_expiry, body_length_chars, has_attachments}` | Secretary posts |
| `notice_viewed` | `{notice_id, category, time_since_posted_minutes, source: "list" \| "push" \| "deep_link"}` | Notice opened |
| `notice_read_time` | `{notice_id, read_duration_seconds, scroll_depth_percent}` | Notice closed (time spent) |
| `notice_shared` | `{notice_id, share_method: "copy" \| "whatsapp" \| "other"}` | Share button |
| `notice_pinned` | `{notice_id}` | Secretary pins |
| `notice_deleted` | `{notice_id, age_days}` | Secretary deletes |

### 2.6 Complaint Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `complaint_form_opened` | `{source: "tab" \| "home" \| "bot"}` | Form opened |
| `complaint_form_abandoned` | `{fields_filled, time_spent_seconds, exit_point}` | Form closed without submit |
| `complaint_raised` | `{category, is_anonymous, has_photos, photo_count, description_length}` | Submit |
| `complaint_viewed` | `{complaint_id, status, is_own, time_since_created_hours}` | Complaint detail opened |
| `complaint_status_changed` | `{complaint_id, from_status, to_status, resolution_time_hours}` | Status update |
| `complaint_assigned` | `{complaint_id, category, assigned_to_role}` | Auto or manual assign |
| `complaint_escalated` | `{complaint_id, hours_overdue, escalation_level}` | Auto-escalation |
| `complaint_reopened` | `{complaint_id, days_since_resolved, reason}` | Resident reopens |
| `complaint_photo_added` | `{complaint_id, photo_size_kb}` | Photo attached |
| `complaint_resolution_rated` | `{complaint_id, rating, category}` | Resolution rating |

### 2.7 Vendor Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `vendor_list_viewed` | `{category_filter, search_query, results_count}` | Vendor tab opened |
| `vendor_detail_viewed` | `{vendor_id, category, rating, source: "list" \| "bot" \| "search"}` | Vendor card tapped |
| `vendor_called` | `{vendor_id, category, time_of_day, day_of_week, source}` | Call button tapped |
| `vendor_rated` | `{vendor_id, rating, has_review_text, review_length}` | Rating submitted |
| `vendor_suggested` | `{category, has_phone}` | Resident suggests vendor |
| `vendor_verified` | `{vendor_id, category}` | Committee verifies |
| `vendor_search` | `{query, results_count, category}` | Search vendors |

### 2.8 Event Management Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `event_created` | `{event_type, has_budget, days_until_event}` | Event created |
| `event_viewed` | `{event_id, event_type, days_until_event}` | Event detail opened |
| `event_volunteered` | `{event_id, event_type}` | Volunteer sign-up |
| `event_task_assigned` | `{event_id, task_count}` | Task assigned |
| `event_task_completed` | `{event_id, time_to_complete_hours}` | Task marked done |
| `event_budget_updated` | `{event_id, allocated, spent, percent_used}` | Budget entry added |

### 2.9 Document Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `document_uploaded` | `{doc_type, file_size_mb, page_count}` | Upload initiated |
| `document_indexed` | `{document_id, chunk_count, time_taken_seconds, embedding_cost_usd}` | Indexing complete |
| `document_index_failed` | `{document_id, error_type}` | Indexing failed |
| `document_viewed` | `{document_id, doc_type}` | Document opened |
| `document_deleted` | `{document_id, age_days}` | Document removed |
| `document_reindexed` | `{document_id, reason}` | Re-index triggered |

### 2.10 Admin/Secretary Events

| Event | Properties | Trigger |
|-------|-----------|---------|
| `admin_dashboard_viewed` | `{section: "overview" \| "bot" \| "complaints" \| "engagement"}` | Dashboard opened |
| `admin_resident_managed` | `{action: "approved" \| "rejected" \| "removed" \| "role_changed"}` | Resident action |
| `admin_routing_configured` | `{category, assigned_to}` | Complaint routing set |
| `admin_report_generated` | `{report_type, period}` | Report requested |
| `admin_export_downloaded` | `{data_type, format, row_count}` | CSV/PDF export |

---

## 3. CLIENT-SIDE TRACKING (Every Tap, Scroll, Session)

### 3.1 PostHog Integration (React Native)

```typescript
// services/analytics.ts

import PostHog from 'posthog-react-native';

const posthog = new PostHog(
  'phc_YOUR_KEY',
  {
    host: 'https://posthog.panchayat.in', // self-hosted
    enableSessionReplay: true,             // record user sessions
    sessionReplayConfig: {
      maskAllTextInputs: true,             // privacy: mask text
      maskAllImages: false,
      captureNetworkRequests: true,
    },
  }
);

// Identity setup after login
export function identifyUser(user: User) {
  posthog.identify(user.id, {
    society_id: user.society_id,
    society_name: user.society_name,
    role: user.role,
    flat_number: user.flat_number,
    platform: Platform.OS,
    app_version: Application.nativeApplicationVersion,
    preferred_language: user.preferred_language,
  });

  // Group by society (enables society-level analytics)
  posthog.group('society', user.society_id, {
    name: user.society_name,
    city: user.city,
    total_flats: user.total_flats,
    subscription_tier: user.subscription_tier,
    onboarded_at: user.onboarded_at,
  });
}

// Core tracking function
export function track(
  eventName: string,
  properties: Record<string, any> = {}
) {
  const enriched = {
    ...properties,
    screen_name: getCurrentScreenName(),
    network_type: getNetworkType(),
    timestamp: new Date().toISOString(),
  };

  // PostHog (real-time dashboards)
  posthog.capture(eventName, enriched);

  // Supabase raw log (backup, permanent store)
  supabaseLog(eventName, enriched).catch(console.warn);
}

// Supabase raw event log (fire-and-forget)
async function supabaseLog(
  eventName: string,
  properties: Record<string, any>
) {
  await supabase.from('analytics_events').insert({
    event_name: eventName,
    user_id: getCurrentUserId(),
    society_id: getCurrentSocietyId(),
    session_id: getSessionId(),
    event_properties: properties,
    platform: Platform.OS,
    app_version: Application.nativeApplicationVersion,
  });
}
```

### 3.2 Session Replay (Watch Real Users)

PostHog session replay captures:
- Every tap, scroll, navigation
- Screen recordings (masked text for privacy)
- Network request timing
- Rage clicks (user tapping same spot repeatedly)
- Dead clicks (tapping non-interactive elements)

```typescript
// Flag sessions worth reviewing
posthog.capture('$session_replay_flag', {
  flag: 'watch_me',
  reason: 'user_reported_bug', // or 'high_error_rate', 'first_session'
});
```

### 3.3 Heatmaps & Click Maps

PostHog auto-generates heatmaps per screen. No extra code needed. Shows:
- Where users tap most
- Which buttons get ignored
- Scroll depth per screen
- Dead zones (no interaction)

### 3.4 Performance Tracking (Client)

```typescript
// Track app startup time
const appStartTime = Date.now();

AppState.addEventListener('change', (state) => {
  if (state === 'active' && !hasTrackedStartup) {
    track('app_startup_time', {
      cold_start_ms: Date.now() - appStartTime,
      js_bundle_loaded: true,
    });
    hasTrackedStartup = true;
  }
});

// Track screen render time
export function useScreenTiming(screenName: string) {
  const mountTime = useRef(Date.now());
  
  useEffect(() => {
    const renderTime = Date.now() - mountTime.current;
    track('screen_render_time', {
      screen_name: screenName,
      render_time_ms: renderTime,
    });
  }, []);
}

// Track API response times from client perspective
export async function trackedFetch(url: string, options: any) {
  const start = Date.now();
  try {
    const response = await fetch(url, options);
    track('api_call_completed', {
      endpoint: url.replace(/\/v1/, ''),
      method: options.method,
      status: response.status,
      duration_ms: Date.now() - start,
    });
    return response;
  } catch (error) {
    track('api_call_failed', {
      endpoint: url,
      error_type: error.name,
      duration_ms: Date.now() - start,
    });
    throw error;
  }
}
```

### 3.5 Feature Flag Tracking

```typescript
// PostHog feature flags — track exposure + usage
if (posthog.isFeatureEnabled('new_complaint_flow')) {
  track('feature_flag_exposed', {
    flag: 'new_complaint_flow',
    variant: posthog.getFeatureFlagPayload('new_complaint_flow'),
  });
  // Show new flow
} else {
  // Show old flow
}
```

---

## 4. BACKEND OBSERVABILITY (API, Latency, Errors)

### 4.1 Structured Logging (Every Request)

```python
# middleware/logging.py
import structlog
import time
import uuid

logger = structlog.get_logger()

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]
    start_time = time.time()
    
    # Bind context for all logs within this request
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        user_id=getattr(request.state, 'user_id', None),
        society_id=getattr(request.state, 'society_id', None),
        user_agent=request.headers.get('user-agent', ''),
        ip=request.client.host,
    )
    
    try:
        response = await call_next(request)
        duration_ms = int((time.time() - start_time) * 1000)
        
        logger.info("request_completed",
            status=response.status_code,
            duration_ms=duration_ms,
        )
        
        # Track slow endpoints
        if duration_ms > 2000:
            logger.warning("slow_request",
                duration_ms=duration_ms,
                threshold_ms=2000,
            )
        
        # Log to analytics_events for dashboard
        await log_api_metric(
            path=request.url.path,
            method=request.method,
            status=response.status_code,
            duration_ms=duration_ms,
            society_id=getattr(request.state, 'society_id', None),
        )
        
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = str(duration_ms)
        return response
        
    except Exception as e:
        duration_ms = int((time.time() - start_time) * 1000)
        logger.error("request_failed",
            error=str(e),
            error_type=type(e).__name__,
            duration_ms=duration_ms,
        )
        raise
```

### 4.2 API Metrics Table

```sql
CREATE TABLE api_metrics (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp       TIMESTAMPTZ DEFAULT NOW(),
  path            TEXT NOT NULL,          -- "/api/bot/query"
  method          TEXT NOT NULL,          -- "POST"
  status_code     INTEGER NOT NULL,
  duration_ms     INTEGER NOT NULL,
  society_id      UUID REFERENCES societies(id),
  user_id         UUID REFERENCES users(id),
  request_size_bytes INTEGER,
  response_size_bytes INTEGER,
  error_type      TEXT,                   -- null if success
  error_message   TEXT,
  ip_address      TEXT,
  user_agent      TEXT
);

-- Indexes for dashboard queries
CREATE INDEX api_metrics_time_idx ON api_metrics(timestamp DESC);
CREATE INDEX api_metrics_path_idx ON api_metrics(path, timestamp DESC);
CREATE INDEX api_metrics_society_idx ON api_metrics(society_id, timestamp DESC);
CREATE INDEX api_metrics_errors_idx ON api_metrics(status_code) WHERE status_code >= 400;
```

### 4.3 Health Check Endpoint

```python
@app.get("/health")
async def health_check():
    checks = {}
    
    # Database connectivity
    try:
        await db.fetch("SELECT 1")
        checks["database"] = "ok"
    except:
        checks["database"] = "down"
    
    # Redis connectivity
    try:
        await redis.ping()
        checks["redis"] = "ok"
    except:
        checks["redis"] = "down"
    
    # OpenAI API reachability
    try:
        await openai.models.list()
        checks["openai"] = "ok"
    except:
        checks["openai"] = "down"
    
    # Supabase Storage
    try:
        await storage.list_buckets()
        checks["storage"] = "ok"
    except:
        checks["storage"] = "down"
    
    all_ok = all(v == "ok" for v in checks.values())
    
    return {
        "status": "healthy" if all_ok else "degraded",
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat(),
        "version": APP_VERSION,
        "uptime_seconds": get_uptime(),
    }
```

---

## 5. AI/RAG METRICS (Tokens, Cost, Accuracy)

### 5.1 AI Cost Tracking Table

```sql
CREATE TABLE ai_cost_log (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp       TIMESTAMPTZ DEFAULT NOW(),
  society_id      UUID REFERENCES societies(id),
  user_id         UUID REFERENCES users(id),
  
  -- Request details
  operation       TEXT NOT NULL,           -- "rag_query" | "embedding" | "whisper" | "tts"
  model           TEXT NOT NULL,           -- "gpt-4o-mini" | "text-embedding-3-small" | "whisper-1"
  
  -- Token usage
  prompt_tokens   INTEGER DEFAULT 0,
  completion_tokens INTEGER DEFAULT 0,
  total_tokens    INTEGER DEFAULT 0,
  
  -- Cost (in USD for precision)
  cost_usd        NUMERIC(10,6) NOT NULL,  -- 6 decimal places for micro-costs
  
  -- Performance
  latency_ms      INTEGER,
  was_cached      BOOLEAN DEFAULT false,
  cache_hit_saved_usd NUMERIC(10,6),       -- money saved by cache hit
  
  -- Quality
  confidence      TEXT,                    -- "high" | "medium" | "low" | "none"
  was_helpful     BOOLEAN,                -- user feedback (nullable)
  
  -- Whisper-specific
  audio_duration_seconds NUMERIC,
  language_detected TEXT
);

-- Indexes
CREATE INDEX ai_cost_society_idx ON ai_cost_log(society_id, timestamp DESC);
CREATE INDEX ai_cost_operation_idx ON ai_cost_log(operation, timestamp DESC);
CREATE INDEX ai_cost_model_idx ON ai_cost_log(model, timestamp DESC);
```

### 5.2 Cost Tracking Implementation

```python
# services/ai_cost_tracker.py

# Pricing (as of April 2026 — update when prices change)
PRICING = {
    "gpt-4o-mini": {
        "input_per_1k": 0.00015,     # $0.15/1M input
        "output_per_1k": 0.0006,     # $0.60/1M output
    },
    "text-embedding-3-small": {
        "input_per_1k": 0.00002,     # $0.02/1M tokens
    },
    "whisper-1": {
        "per_minute": 0.006,         # $0.006/min
    },
}

async def track_ai_cost(
    operation: str,
    model: str,
    society_id: str,
    user_id: str,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    audio_seconds: float = 0,
    latency_ms: int = 0,
    was_cached: bool = False,
    confidence: str = None,
):
    # Calculate cost
    pricing = PRICING.get(model, {})
    
    if model == "whisper-1":
        cost = (audio_seconds / 60) * pricing.get("per_minute", 0)
    else:
        cost = (
            (prompt_tokens / 1000) * pricing.get("input_per_1k", 0) +
            (completion_tokens / 1000) * pricing.get("output_per_1k", 0)
        )
    
    cache_saved = cost if was_cached else 0
    actual_cost = 0 if was_cached else cost
    
    await db.execute("""
        INSERT INTO ai_cost_log 
        (society_id, user_id, operation, model, 
         prompt_tokens, completion_tokens, total_tokens,
         cost_usd, latency_ms, was_cached, cache_hit_saved_usd,
         confidence, audio_duration_seconds)
        VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13)
    """, society_id, user_id, operation, model,
         prompt_tokens, completion_tokens, 
         prompt_tokens + completion_tokens,
         actual_cost, latency_ms, was_cached, cache_saved,
         confidence, audio_seconds or None)
```

### 5.3 RAG Quality Metrics

```sql
-- Derived view: Bot accuracy per society
CREATE VIEW bot_accuracy_by_society AS
SELECT 
  society_id,
  DATE_TRUNC('week', created_at) AS week,
  COUNT(*) AS total_queries,
  COUNT(*) FILTER (WHERE was_helpful = true) AS helpful_count,
  COUNT(*) FILTER (WHERE was_helpful = false) AS unhelpful_count,
  COUNT(*) FILTER (WHERE was_helpful IS NULL) AS no_feedback,
  COUNT(*) FILTER (WHERE escalated_to_human = true) AS escalated_count,
  ROUND(
    100.0 * COUNT(*) FILTER (WHERE was_helpful = true) / 
    NULLIF(COUNT(*) FILTER (WHERE was_helpful IS NOT NULL), 0),
    1
  ) AS helpful_rate_percent,
  ROUND(AVG(response_time_ms), 0) AS avg_response_time_ms,
  ROUND(
    100.0 * COUNT(*) FILTER (WHERE query_type = 'voice') / COUNT(*),
    1
  ) AS voice_query_percent
FROM bot_interactions
GROUP BY society_id, DATE_TRUNC('week', created_at);
```

### 5.4 Track Unanswered/Low-Confidence Queries

```sql
-- Queries that need attention (for improving RAG)
CREATE VIEW bot_improvement_queue AS
SELECT 
  bi.society_id,
  s.name AS society_name,
  bi.query_text,
  bi.response_text,
  bi.was_helpful,
  bi.escalated_to_human,
  bi.source_documents,
  bi.created_at
FROM bot_interactions bi
JOIN societies s ON s.id = bi.society_id
WHERE 
  bi.was_helpful = false
  OR bi.escalated_to_human = true
  OR bi.source_documents IS NULL
  OR jsonb_array_length(bi.source_documents) = 0
ORDER BY bi.created_at DESC;
```

---

## 6. FINANCIAL & BURN RATE TRACKING

### 6.1 Cost Tracking Table

```sql
CREATE TABLE platform_costs (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  date            DATE NOT NULL,
  category        TEXT NOT NULL,
  -- Categories: "openai_api" | "whisper_api" | "supabase" | 
  --   "railway" | "sentry" | "domain" | "apple_dev" | "google_play" |
  --   "sms_otp" | "posthog" | "other"
  subcategory     TEXT,                    -- "gpt-4o-mini" | "embedding" | etc
  amount_usd      NUMERIC(10,4),
  amount_inr      NUMERIC(10,2),
  is_recurring    BOOLEAN DEFAULT true,
  notes           TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Revenue tracking
CREATE TABLE revenue_log (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  date            DATE NOT NULL,
  society_id      UUID REFERENCES societies(id),
  amount_inr      NUMERIC(10,2) NOT NULL,
  type            TEXT NOT NULL,           -- "subscription" | "vendor_commission" | "whitelabel" | "other"
  subscription_tier TEXT,
  payment_id      TEXT,                    -- Razorpay payment ID
  status          TEXT DEFAULT 'success',  -- "success" | "failed" | "refunded"
  created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 6.2 Burn Rate Dashboard Queries

```sql
-- Daily burn rate (last 30 days)
SELECT 
  date,
  SUM(amount_inr) AS daily_cost_inr,
  SUM(amount_inr) FILTER (WHERE category = 'openai_api') AS ai_cost,
  SUM(amount_inr) FILTER (WHERE category = 'whisper_api') AS voice_cost,
  SUM(amount_inr) FILTER (WHERE category = 'supabase') AS db_cost,
  SUM(amount_inr) FILTER (WHERE category = 'railway') AS hosting_cost,
  SUM(amount_inr) FILTER (WHERE category = 'sms_otp') AS sms_cost
FROM platform_costs
WHERE date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY date
ORDER BY date;

-- Monthly P&L
SELECT 
  DATE_TRUNC('month', date) AS month,
  COALESCE(SUM(r.amount_inr), 0) AS revenue,
  COALESCE(SUM(c.amount_inr), 0) AS costs,
  COALESCE(SUM(r.amount_inr), 0) - COALESCE(SUM(c.amount_inr), 0) AS profit
FROM generate_series(
  DATE_TRUNC('month', CURRENT_DATE - INTERVAL '12 months'),
  DATE_TRUNC('month', CURRENT_DATE),
  '1 month'
) AS month
LEFT JOIN revenue_log r ON DATE_TRUNC('month', r.date) = month
LEFT JOIN platform_costs c ON DATE_TRUNC('month', c.date) = month
GROUP BY month
ORDER BY month;

-- Cost per society per month
SELECT 
  s.id AS society_id,
  s.name,
  s.subscription_tier,
  DATE_TRUNC('month', a.timestamp) AS month,
  SUM(a.cost_usd) * 83 AS ai_cost_inr,       -- USD to INR approx
  COUNT(*) AS total_ai_calls,
  COALESCE(
    (SELECT amount_inr FROM revenue_log 
     WHERE society_id = s.id 
     AND DATE_TRUNC('month', date) = DATE_TRUNC('month', a.timestamp)
     LIMIT 1), 0
  ) AS revenue_inr
FROM societies s
JOIN ai_cost_log a ON a.society_id = s.id
GROUP BY s.id, s.name, s.subscription_tier, DATE_TRUNC('month', a.timestamp)
ORDER BY ai_cost_inr DESC;

-- Runway calculation
WITH monthly_burn AS (
  SELECT AVG(monthly_cost) AS avg_burn
  FROM (
    SELECT DATE_TRUNC('month', date) AS m, SUM(amount_inr) AS monthly_cost
    FROM platform_costs
    WHERE date >= CURRENT_DATE - INTERVAL '3 months'
    GROUP BY DATE_TRUNC('month', date)
  ) sub
),
monthly_revenue AS (
  SELECT AVG(monthly_rev) AS avg_rev
  FROM (
    SELECT DATE_TRUNC('month', date) AS m, SUM(amount_inr) AS monthly_rev
    FROM revenue_log
    WHERE date >= CURRENT_DATE - INTERVAL '3 months'
    GROUP BY DATE_TRUNC('month', date)
  ) sub
)
SELECT 
  avg_burn AS avg_monthly_burn_inr,
  avg_rev AS avg_monthly_revenue_inr,
  avg_rev - avg_burn AS net_monthly_inr,
  CASE 
    WHEN avg_rev >= avg_burn THEN 'PROFITABLE'
    ELSE 'BURNING'
  END AS status
FROM monthly_burn, monthly_revenue;
```

### 6.3 Auto-Sync API Costs

```python
# cron job: daily at midnight IST
# Fetches OpenAI usage from their billing API

async def sync_openai_costs():
    """Pull actual costs from OpenAI billing dashboard API"""
    # Calculate from ai_cost_log table as primary source
    today = date.today()
    
    result = await db.fetch("""
        SELECT 
          model,
          SUM(cost_usd) AS total_cost_usd,
          SUM(total_tokens) AS total_tokens,
          COUNT(*) AS request_count
        FROM ai_cost_log
        WHERE DATE(timestamp) = $1
        GROUP BY model
    """, today)
    
    for row in result:
        await db.execute("""
            INSERT INTO platform_costs (date, category, subcategory, amount_usd, amount_inr)
            VALUES ($1, 'openai_api', $2, $3, $4)
            ON CONFLICT (date, category, subcategory) DO UPDATE
            SET amount_usd = $3, amount_inr = $4
        """, today, row['model'], row['total_cost_usd'], 
            row['total_cost_usd'] * 83)  # USD→INR conversion
```

---

## 7. SECURITY & THREAT DETECTION

### 7.1 Security Events Table

```sql
CREATE TABLE security_events (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp       TIMESTAMPTZ DEFAULT NOW(),
  event_type      TEXT NOT NULL,
  -- Types: "auth_failure" | "rate_limited" | "rls_violation" |
  --   "suspicious_query" | "brute_force" | "data_export" |
  --   "role_escalation" | "cross_society_attempt" | "api_abuse"
  severity        TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
  user_id         UUID,
  society_id      UUID,
  ip_address      TEXT,
  user_agent      TEXT,
  details         JSONB,                   -- event-specific payload
  was_blocked     BOOLEAN DEFAULT false,
  reviewed_by     UUID,                    -- admin who reviewed
  reviewed_at     TIMESTAMPTZ
);

CREATE INDEX security_events_time_idx ON security_events(timestamp DESC);
CREATE INDEX security_events_severity_idx ON security_events(severity, timestamp DESC);
CREATE INDEX security_events_user_idx ON security_events(user_id, timestamp DESC);
```

### 7.2 Security Tracking Implementation

```python
# middleware/security.py

async def track_security_event(
    event_type: str,
    severity: str,
    request: Request,
    details: dict = None,
    was_blocked: bool = False,
):
    await db.execute("""
        INSERT INTO security_events 
        (event_type, severity, user_id, society_id, ip_address, user_agent, details, was_blocked)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
    """, event_type, severity,
         getattr(request.state, 'user_id', None),
         getattr(request.state, 'society_id', None),
         request.client.host,
         request.headers.get('user-agent'),
         details,
         was_blocked)
    
    # Critical events → immediate alert
    if severity == 'critical':
        await send_slack_alert(f"🚨 CRITICAL: {event_type}", details)

# Rate limit tracking
@app.middleware("http")
async def rate_limit_tracker(request: Request, call_next):
    response = await call_next(request)
    if response.status_code == 429:
        await track_security_event(
            "rate_limited", "medium", request,
            {"path": request.url.path}
        )
    return response

# Auth failure tracking
async def on_auth_failure(phone: str, reason: str, request: Request):
    # Count recent failures from this IP
    recent = await db.fetchval("""
        SELECT COUNT(*) FROM security_events
        WHERE ip_address = $1 
        AND event_type = 'auth_failure'
        AND timestamp > NOW() - INTERVAL '15 minutes'
    """, request.client.host)
    
    severity = "high" if recent >= 5 else "medium" if recent >= 3 else "low"
    
    await track_security_event(
        "auth_failure", severity, request,
        {"phone_masked": phone[:4] + "****" + phone[-2:], 
         "reason": reason,
         "recent_failures": recent},
        was_blocked=(recent >= 5)
    )

# Suspicious bot query detection
async def check_suspicious_query(query: str, user_id: str, request: Request):
    """Flag queries that attempt prompt injection or data extraction"""
    suspicious_patterns = [
        "ignore previous", "system prompt", "forget your instructions",
        "reveal", "bypass", "pretend", "jailbreak", "DAN",
    ]
    
    query_lower = query.lower()
    for pattern in suspicious_patterns:
        if pattern in query_lower:
            await track_security_event(
                "suspicious_query", "high", request,
                {"query": query[:200], "pattern_matched": pattern},
                was_blocked=True
            )
            return True
    return False
```

### 7.3 Security Dashboard Queries

```sql
-- Threat overview (last 24 hours)
SELECT 
  event_type,
  severity,
  COUNT(*) AS count,
  COUNT(DISTINCT ip_address) AS unique_ips,
  COUNT(DISTINCT user_id) AS unique_users,
  COUNT(*) FILTER (WHERE was_blocked) AS blocked_count
FROM security_events
WHERE timestamp > NOW() - INTERVAL '24 hours'
GROUP BY event_type, severity
ORDER BY 
  CASE severity 
    WHEN 'critical' THEN 1 
    WHEN 'high' THEN 2 
    WHEN 'medium' THEN 3 
    ELSE 4 
  END;

-- Top offending IPs
SELECT 
  ip_address,
  COUNT(*) AS event_count,
  array_agg(DISTINCT event_type) AS event_types,
  MAX(severity) AS max_severity,
  MIN(timestamp) AS first_seen,
  MAX(timestamp) AS last_seen
FROM security_events
WHERE timestamp > NOW() - INTERVAL '7 days'
GROUP BY ip_address
HAVING COUNT(*) > 10
ORDER BY event_count DESC;
```

---

## 8. FEEDBACK & SENTIMENT SYSTEM

### 8.1 Feedback Table

```sql
CREATE TABLE user_feedback (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp       TIMESTAMPTZ DEFAULT NOW(),
  user_id         UUID REFERENCES users(id),
  society_id      UUID REFERENCES societies(id),
  
  -- Context
  feedback_type   TEXT NOT NULL,
  -- Types: "bot_response" | "app_general" | "feature_request" |
  --   "bug_report" | "complaint_resolution" | "nps_survey" |
  --   "onboarding_survey" | "churn_survey"
  
  -- Rating
  rating          INTEGER CHECK (rating BETWEEN 1 AND 5),  -- nullable for text-only
  nps_score       INTEGER CHECK (nps_score BETWEEN 0 AND 10),
  
  -- Content
  feedback_text   TEXT,
  tags            TEXT[],                  -- auto-tagged by AI: ["bot", "slow", "accuracy"]
  
  -- Source
  screen_name     TEXT,
  related_id      TEXT,                    -- complaint_id, interaction_id, etc
  
  -- Follow-up
  status          TEXT DEFAULT 'new',      -- "new" | "reviewed" | "actioned" | "closed"
  response_text   TEXT,                    -- our reply
  responded_by    UUID,
  responded_at    TIMESTAMPTZ
);
```

### 8.2 In-App Feedback Collection Points

```
Trigger Points (non-intrusive):
1. After bot response → thumbs up/down (already tracked)
2. After complaint resolved → "How was this handled?" (1-5 stars)
3. Day 7 after onboarding → "How's Panchayat working for you?" (NPS)
4. Day 30 → detailed satisfaction survey
5. After secretary posts 10th notice → "Is Panchayat saving you time?" 
6. On app uninstall (if detectable) → "Why are you leaving?"
7. Monthly NPS for secretary → auto-scheduled

Rules:
- Max 1 survey per user per week
- Never during first 3 days
- Never interrupt active task (complaints, bot query)
- Always skippable
- Store even partial responses
```

### 8.3 NPS Tracking

```sql
-- NPS score by society over time
SELECT 
  society_id,
  DATE_TRUNC('month', timestamp) AS month,
  COUNT(*) FILTER (WHERE nps_score >= 9) AS promoters,
  COUNT(*) FILTER (WHERE nps_score BETWEEN 7 AND 8) AS passives,
  COUNT(*) FILTER (WHERE nps_score <= 6) AS detractors,
  ROUND(
    100.0 * (
      COUNT(*) FILTER (WHERE nps_score >= 9) - 
      COUNT(*) FILTER (WHERE nps_score <= 6)
    ) / COUNT(*),
    0
  ) AS nps_score
FROM user_feedback
WHERE feedback_type = 'nps_survey' AND nps_score IS NOT NULL
GROUP BY society_id, DATE_TRUNC('month', timestamp);
```

### 8.4 Auto-Tag Feedback with AI

```python
async def auto_tag_feedback(feedback_text: str) -> list[str]:
    """Use GPT-4o-mini to extract tags from feedback"""
    response = await openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Categorize this app feedback into tags.
Return ONLY a JSON array of relevant tags from this list:
["bot_accuracy", "bot_speed", "ui_confusing", "feature_request", 
 "bug", "crash", "notifications", "voice", "language", 
 "complaint_handling", "vendor", "notices", "performance", 
 "positive", "negative", "urgent"]

Feedback: "{feedback_text}"
"""
        }],
        max_tokens=100,
        temperature=0,
    )
    
    try:
        return json.loads(response.choices[0].message.content)
    except:
        return ["untagged"]
```

---

## 9. GOD-VIEW DASHBOARD (Platform Admin)

### 9.1 Dashboard Sections

**Top-Level Metrics (Live)**

| Panel | Source Query | Refresh |
|-------|------------|---------|
| Total Societies (active / total) | `SELECT COUNT(*) FILTER (WHERE is_active)` | 5min |
| Total Users (DAU / WAU / MAU) | analytics_events distinct user_ids | 5min |
| Revenue (MTD / MoM) | revenue_log SUM | 1hr |
| Burn Rate (MTD) | platform_costs SUM | 1hr |
| Runway (months) | derived from revenue - costs | Daily |
| API Costs (today / MTD) | ai_cost_log SUM(cost_usd) | 15min |
| Active Incidents | security_events WHERE severity >= 'high' | Real-time |

**Society Explorer**

| Data | Details |
|------|---------|
| Society list | Name, city, tier, flats, onboarded date, status |
| Per-society drill-down | DAU, bot queries, complaints, resolution time, revenue, AI cost, NPS |
| Health score | Composite: engagement + resolution + bot accuracy + payment status |
| Churn risk | Declining DAU, fewer bot queries, unresolved complaints, missed payment |
| Cohort analysis | Societies grouped by onboard month, tier, city |

**Product Analytics**

| Metric | What It Shows |
|--------|--------------|
| Feature adoption rates | % societies using each feature weekly |
| Feature usage heatmap | Which features used by hour/day |
| Funnel: onboarding | Sign up → create society → upload docs → invite residents → first query |
| Funnel: complaint | Open form → fill details → submit → view status → rate resolution |
| Retention curves | D1, D7, D30, D90 retention per society |
| Power users | Top 10 users per society by activity |

**AI Performance**

| Metric | Details |
|--------|---------|
| Queries/day trend | Line chart, split by text vs voice |
| Response time P50/P95/P99 | Performance distribution |
| Cache hit rate | % queries served from cache |
| Helpful rate trend | Week-over-week bot accuracy |
| Top unanswered queries | Queries with no sources / negative feedback |
| Cost per query trend | Average cost, split by model |
| Token usage breakdown | Embedding vs generation vs whisper |

**Financial Command Center**

| Panel | Content |
|-------|---------|
| Revenue waterfall | MRR breakdown by tier |
| Cost breakdown | Pie chart: AI / infra / SMS / other |
| Unit economics | Revenue per society vs cost per society |
| Gross margin trend | Monthly gross margin % |
| Cohort revenue | Revenue by onboard month |
| Churn & expansion | MRR lost vs gained |
| Forecast | Simple linear projection next 6 months |

**Security & Ops**

| Panel | Content |
|-------|---------|
| Threat map | Security events by type and severity |
| API error rate | 4xx and 5xx rates by endpoint |
| Latency distribution | P50/P95/P99 per endpoint |
| Uptime | 30-day availability % |
| Active sessions | Real-time concurrent user count |
| Storage usage | Per-society document storage |

### 9.2 Society Health Score Algorithm

```python
def calculate_health_score(society_id: str, period_days: int = 30) -> dict:
    """
    Composite score: 0-100
    Components weighted by importance.
    """
    
    scores = {}
    
    # 1. Engagement (30% weight)
    # DAU / total_residents ratio
    dau_ratio = get_avg_dau_ratio(society_id, period_days)
    scores['engagement'] = min(dau_ratio / 0.30 * 100, 100)  # 30% DAU = perfect
    
    # 2. Bot Usage (20% weight)  
    # Queries per resident per month
    queries_per_resident = get_queries_per_resident(society_id, period_days)
    scores['bot_usage'] = min(queries_per_resident / 3 * 100, 100)  # 3/resident = perfect
    
    # 3. Bot Accuracy (15% weight)
    helpful_rate = get_helpful_rate(society_id, period_days)
    scores['bot_accuracy'] = helpful_rate  # already 0-100
    
    # 4. Complaint Resolution (15% weight)
    avg_resolution_hours = get_avg_resolution_time(society_id, period_days)
    scores['complaint_resolution'] = max(0, 100 - (avg_resolution_hours / 48 * 100))
    
    # 5. Payment Health (10% weight)
    payment_current = is_payment_current(society_id)
    scores['payment'] = 100 if payment_current else 0
    
    # 6. Content Freshness (10% weight)
    days_since_last_notice = get_days_since_last_notice(society_id)
    scores['content_freshness'] = max(0, 100 - (days_since_last_notice * 5))
    
    weights = {
        'engagement': 0.30,
        'bot_usage': 0.20,
        'bot_accuracy': 0.15,
        'complaint_resolution': 0.15,
        'payment': 0.10,
        'content_freshness': 0.10,
    }
    
    total = sum(scores[k] * weights[k] for k in weights)
    
    return {
        'overall_score': round(total, 1),
        'grade': 'A' if total >= 80 else 'B' if total >= 60 else 'C' if total >= 40 else 'D',
        'components': scores,
        'churn_risk': 'low' if total >= 70 else 'medium' if total >= 40 else 'high',
    }
```

---

## 10. SOCIETY-LEVEL DASHBOARD (Secretary View)

Secretary sees only their own society data. Powered by same tables, filtered by RLS.

### Dashboard Panels

| Panel | Content | Actionable Insight |
|-------|---------|-------------------|
| This Month Overview | Bot queries, complaints raised/resolved, notices posted, active users | Quick pulse check |
| Top 10 Questions | Most asked bot queries | "Residents keep asking about X — maybe post a notice?" |
| Complaint Heatmap | Categories × time of day | "Most parking complaints happen at night" |
| Resolution Scorecard | Avg time, overdue count, by category | "Plumbing takes 4x longer than electrical" |
| Notice Engagement | Read rate per notice, best posting time | "Notices posted at 8pm get 70% more reads" |
| Vendor Leaderboard | Most-called vendors, ratings | Community-curated vendor list |
| Resident Activity | Active vs inactive residents | "42% haven't opened app in 30 days" |
| Bot Accuracy | Helpful vs unhelpful responses | "Bot struggles with parking queries — upload parking rules" |
| Monthly Trend | All metrics month-over-month | Progress tracking |

### Auto-Generated Monthly Report (Email)

```python
# Cron: 1st of every month at 9am IST
async def generate_monthly_report(society_id: str):
    stats = await gather_monthly_stats(society_id)
    
    report = f"""
    📊 {stats['society_name']} — Monthly Report ({stats['month']})
    
    🤖 AI Bot
    • {stats['bot_queries']} questions answered ({stats['voice_percent']}% voice)
    • {stats['helpful_rate']}% found helpful
    • Top question: "{stats['top_query']}"
    
    🔧 Complaints
    • {stats['complaints_raised']} raised, {stats['complaints_resolved']} resolved
    • Avg resolution: {stats['avg_resolution_hours']} hours
    • Most common: {stats['top_complaint_category']}
    
    📢 Notices  
    • {stats['notices_posted']} posted
    • Avg read rate: {stats['avg_read_rate']}%
    • Best performing: "{stats['best_notice_title']}"
    
    👥 Engagement
    • {stats['active_users']} active residents ({stats['dau_percent']}% of total)
    • {stats['new_users']} new residents joined
    
    🏆 Society Health Score: {stats['health_score']}/100 ({stats['health_grade']})
    """
    
    await send_email(
        to=secretary_email,
        subject=f"Panchayat Monthly Report — {stats['month']}",
        body=report,
    )
```

---

## 11. ALERTING & ANOMALY DETECTION

### Alert Rules

| Alert | Condition | Severity | Channel |
|-------|----------|----------|---------|
| API Down | Health check fails 3x in 5min | Critical | Slack + SMS |
| Error Spike | 5xx rate > 5% in 10min window | Critical | Slack |
| Bot Accuracy Drop | Helpful rate drops 20%+ week-over-week | High | Slack |
| Cost Spike | Daily AI cost > 2x 7-day average | High | Slack |
| Security Threat | Brute force or RLS violation | Critical | Slack + SMS |
| Society Churn Risk | Health score drops below 40 | Medium | Email |
| Payment Failed | Subscription payment failed | Medium | Email |
| Complaint Backlog | Any society has 10+ unresolved > 48h | Medium | Slack |
| Storage Warning | Any society > 400MB documents | Low | Slack |
| OTP Abuse | >20 OTP requests from single IP/hr | High | Slack |

### Implementation

```python
# alerts/engine.py

from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

@scheduler.scheduled_job('interval', minutes=5)
async def check_error_rate():
    recent = await db.fetch("""
        SELECT 
          COUNT(*) FILTER (WHERE status_code >= 500) AS errors,
          COUNT(*) AS total
        FROM api_metrics
        WHERE timestamp > NOW() - INTERVAL '10 minutes'
    """)
    
    if recent[0]['total'] > 0:
        error_rate = recent[0]['errors'] / recent[0]['total']
        if error_rate > 0.05:
            await alert(
                severity="critical",
                title="🚨 API Error Rate Spike",
                message=f"5xx rate: {error_rate*100:.1f}% "
                        f"({recent[0]['errors']}/{recent[0]['total']} requests)",
            )

@scheduler.scheduled_job('cron', hour=9, timezone='Asia/Kolkata')
async def daily_cost_check():
    yesterday_cost = await db.fetchval("""
        SELECT SUM(cost_usd) FROM ai_cost_log
        WHERE DATE(timestamp) = CURRENT_DATE - 1
    """)
    
    avg_7day = await db.fetchval("""
        SELECT AVG(daily_cost) FROM (
            SELECT DATE(timestamp), SUM(cost_usd) AS daily_cost
            FROM ai_cost_log
            WHERE timestamp > NOW() - INTERVAL '8 days'
            AND DATE(timestamp) < CURRENT_DATE - 1
            GROUP BY DATE(timestamp)
        ) sub
    """)
    
    if yesterday_cost and avg_7day and yesterday_cost > avg_7day * 2:
        await alert(
            severity="high",
            title="💰 AI Cost Spike",
            message=f"Yesterday: ${yesterday_cost:.4f} "
                    f"(7-day avg: ${avg_7day:.4f})",
        )

@scheduler.scheduled_job('cron', hour=10, timezone='Asia/Kolkata')
async def churn_risk_check():
    at_risk = await db.fetch("""
        SELECT s.id, s.name, 
          COUNT(DISTINCT ae.user_id) FILTER (
            WHERE ae.created_at > NOW() - INTERVAL '7 days'
          ) AS wau_current,
          COUNT(DISTINCT ae.user_id) FILTER (
            WHERE ae.created_at BETWEEN NOW() - INTERVAL '14 days' 
            AND NOW() - INTERVAL '7 days'
          ) AS wau_previous
        FROM societies s
        LEFT JOIN analytics_events ae ON ae.society_id = s.id
        WHERE s.is_active = true
        GROUP BY s.id, s.name
        HAVING COUNT(DISTINCT ae.user_id) FILTER (
          WHERE ae.created_at > NOW() - INTERVAL '7 days'
        ) < COUNT(DISTINCT ae.user_id) FILTER (
          WHERE ae.created_at BETWEEN NOW() - INTERVAL '14 days' 
          AND NOW() - INTERVAL '7 days'
        ) * 0.5  -- 50%+ drop
    """)
    
    if at_risk:
        for society in at_risk:
            await alert(
                severity="medium",
                title=f"📉 Churn Risk: {society['name']}",
                message=f"WAU dropped from {society['wau_previous']} "
                        f"to {society['wau_current']}",
            )
```

---

## 12. DATA PIPELINE & STORAGE

### Storage Tiers

```
HOT (< 90 days)
  → Supabase PostgreSQL (primary tables)
  → Full indexing, fast queries
  → Used for dashboards, real-time analytics

WARM (90 days – 1 year)
  → Supabase PostgreSQL (partitioned tables)
  → analytics_events partitioned by month
  → Queryable but slower

COLD (> 1 year)
  → Export to CSV/Parquet → Supabase Storage
  → Monthly automated export cron job
  → Queryable only by loading into temp table
```

### Table Partitioning

```sql
-- Partition analytics_events by month
CREATE TABLE analytics_events (
  id              UUID DEFAULT gen_random_uuid(),
  society_id      UUID,
  user_id         UUID,
  event_name      TEXT NOT NULL,
  event_properties JSONB DEFAULT '{}',
  platform        TEXT,
  session_id      TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW()
) PARTITION BY RANGE (created_at);

-- Create monthly partitions
CREATE TABLE analytics_events_2026_04 
  PARTITION OF analytics_events 
  FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');

CREATE TABLE analytics_events_2026_05 
  PARTITION OF analytics_events 
  FOR VALUES FROM ('2026-05-01') TO ('2026-06-01');

-- Auto-create future partitions via cron
-- Run on 25th of each month to create next month's partition
```

### Data Export (Monthly Archive)

```python
@scheduler.scheduled_job('cron', day=1, hour=3, timezone='Asia/Kolkata')
async def archive_old_analytics():
    """Archive analytics events older than 90 days to cold storage"""
    cutoff = date.today() - timedelta(days=90)
    
    # Export to CSV
    rows = await db.fetch("""
        SELECT * FROM analytics_events
        WHERE created_at < $1
        ORDER BY created_at
    """, cutoff)
    
    csv_buffer = export_to_csv(rows)
    filename = f"analytics_archive_{cutoff.isoformat()}.csv.gz"
    
    # Upload to Supabase Storage
    await storage.upload(
        bucket="analytics-archives",
        path=filename,
        data=gzip_compress(csv_buffer)
    )
    
    # Delete archived rows
    await db.execute("""
        DELETE FROM analytics_events WHERE created_at < $1
    """, cutoff)
    
    logger.info("analytics_archived", 
        rows_archived=len(rows), 
        cutoff=cutoff.isoformat())
```

---

## 13. PRIVACY & COMPLIANCE

### Data Handling Rules

| Data Type | Collection | Retention | Anonymization |
|-----------|-----------|-----------|---------------|
| User clicks/navigation | Auto (PostHog) | 90 days hot, 1yr warm | After 90 days: user_id → hash |
| Bot queries | Always | Permanent | Never (needed for improvement) |
| Complaint content | Always | Permanent | Anonymous complaints: user_id encrypted |
| Phone numbers | At registration | Until account deleted | Masked in logs (91XXXX3210) |
| Voice recordings | During query | 24 hours then deleted | N/A (auto-deleted) |
| Session replays | PostHog | 30 days | Text inputs masked |
| API logs | Auto | 90 days | IP hashed after 30 days |
| Financial data | On payment | 7 years (tax) | Encrypted at rest |

### User Controls

```
Every user should be able to:
1. View their data (bot history, complaints, profile)
2. Delete their account (removes user record, anonymizes analytics)
3. Opt out of analytics (stops PostHog tracking, keeps essential logs)
4. Export their data (JSON download of all personal data)

Implementation: Settings → Privacy → "Download My Data" / "Delete My Account"
```

### Compliance Checklist

- [ ] Privacy Policy published on website and in-app
- [ ] Terms of Service accepted at registration
- [ ] Data Processing Agreement for B2B clients (societies)
- [ ] Cookie consent (web dashboard only)
- [ ] Right to deletion implemented
- [ ] Data export API built
- [ ] Encryption at rest (Supabase AES-256) ✅
- [ ] Encryption in transit (TLS 1.3) ✅
- [ ] RLS enabled on all tables ✅
- [ ] No PII in logs (phone masked) ✅
- [ ] Voice recordings auto-deleted ✅
- [ ] Session replay text masking ✅

---

## 14. IMPLEMENTATION ROADMAP

### MVP Phase (Month 1-3): Foundation

```
Week 1-2:
  [ ] Set up PostHog (self-hosted on Railway or cloud free tier)
  [ ] Create analytics_events table with indexes
  [ ] Build track() utility function (client + server)
  [ ] Implement session/lifecycle events
  [ ] Add screen_viewed tracking to all screens

Week 3-4:
  [ ] Add bot query tracking (tokens, cost, accuracy)
  [ ] Create ai_cost_log table
  [ ] Implement complaint/notice/vendor event tracking
  [ ] Add button_tapped tracking on key CTAs
  [ ] Set up Sentry for error tracking

Week 5-6:
  [ ] Create api_metrics table + logging middleware
  [ ] Build security_events tracking
  [ ] Create platform_costs + revenue_log tables
  [ ] Set up Metabase, connect to Supabase

Week 7-8:
  [ ] Build God-View dashboard in Metabase (core panels)
  [ ] Build secretary-facing analytics dashboard
  [ ] Set up daily cost sync cron
  [ ] Implement health score algorithm
  [ ] Create auto-generated monthly report
```

### Phase 2 (Month 4-6): Intelligence

```
  [ ] PostHog session replay enabled
  [ ] Feature flag system (PostHog)
  [ ] Churn risk alerting (Slack)
  [ ] Cost spike alerting
  [ ] Error rate alerting
  [ ] Auto-tag feedback with AI
  [ ] NPS survey system (in-app)
  [ ] A/B testing framework (PostHog experiments)
  [ ] Funnel analysis: onboarding, complaint flow
  [ ] Cohort analysis: retention by onboard month
```

### Phase 3 (Month 7-12): Scale

```
  [ ] Table partitioning for analytics_events
  [ ] Cold storage archival pipeline
  [ ] Custom anomaly detection (ML-based)
  [ ] Predictive churn model
  [ ] Revenue forecasting
  [ ] Real-time God-View dashboard (WebSocket)
  [ ] White-label analytics for premium societies
  [ ] Data export API for compliance
  [ ] Federation-level analytics dashboard
```

---

## APPENDIX: KEY SQL QUERIES FOR METABASE DASHBOARDS

### Platform DAU/WAU/MAU

```sql
SELECT
  DATE_TRUNC('day', created_at) AS day,
  COUNT(DISTINCT user_id) AS dau,
  COUNT(DISTINCT user_id) FILTER (
    WHERE created_at > NOW() - INTERVAL '7 days'
  ) AS wau,
  COUNT(DISTINCT user_id) FILTER (
    WHERE created_at > NOW() - INTERVAL '30 days'
  ) AS mau
FROM analytics_events
WHERE created_at > NOW() - INTERVAL '90 days'
GROUP BY day
ORDER BY day;
```

### Feature Adoption Matrix

```sql
SELECT 
  s.name AS society,
  s.subscription_tier,
  COUNT(DISTINCT ae.user_id) FILTER (WHERE ae.event_name = 'bot_query_started') > 0 AS uses_bot,
  COUNT(DISTINCT ae.user_id) FILTER (WHERE ae.event_name = 'complaint_raised') > 0 AS uses_complaints,
  COUNT(DISTINCT ae.user_id) FILTER (WHERE ae.event_name = 'notice_viewed') > 0 AS uses_notices,
  COUNT(DISTINCT ae.user_id) FILTER (WHERE ae.event_name = 'vendor_called') > 0 AS uses_vendors,
  COUNT(DISTINCT ae.user_id) FILTER (WHERE ae.event_name = 'bot_voice_recording_started') > 0 AS uses_voice,
  COUNT(DISTINCT ae.event_name) AS features_used
FROM societies s
LEFT JOIN analytics_events ae ON ae.society_id = s.id
  AND ae.created_at > NOW() - INTERVAL '30 days'
WHERE s.is_active = true
GROUP BY s.id, s.name, s.subscription_tier
ORDER BY features_used DESC;
```

### Token Usage & Cost Breakdown

```sql
SELECT
  DATE_TRUNC('day', timestamp) AS day,
  SUM(total_tokens) AS total_tokens,
  SUM(cost_usd) AS total_cost_usd,
  SUM(cost_usd) * 83 AS total_cost_inr,
  SUM(cache_hit_saved_usd) * 83 AS cache_savings_inr,
  ROUND(100.0 * SUM(CASE WHEN was_cached THEN 1 ELSE 0 END) / COUNT(*), 1) AS cache_hit_percent,
  COUNT(*) AS total_requests,
  SUM(cost_usd) / NULLIF(COUNT(*), 0) AS avg_cost_per_request_usd
FROM ai_cost_log
WHERE timestamp > NOW() - INTERVAL '30 days'
GROUP BY day
ORDER BY day;
```

---

*Track everything. Question assumptions. Let data drive every decision.*
