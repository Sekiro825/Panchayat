# 📋 PANCHAYAT — Product Requirements Document (PRD)
**Version:** 2.1  
**Last Updated:** April 2026  
**Status:** Active  
**Authors:** Panchayat Founding Team

**v2.1 changelog (Platform Split):** Abandoned single-Expo-codebase strategy after persistent Expo Web issues with desktop-grade admin UIs. Platform now consists of **two frontend codebases**:
- **Mobile App (Expo / React Native):** Residents, committee, and secretaries doing quick mobile actions (iOS + Android only — no Expo Web export)
- **Web App (Next.js 14):** Secretary heavy admin panel AND Founder Super Admin Console — single Next.js project, two route groups (`/admin` and `/ops`), role-based middleware, two subdomains (`admin.panchayat.in` and `ops.panchayat.in`)
- **Shared Layer:** `@panchayat/shared` package containing OpenAPI-generated types, Zod schemas, design tokens, and API client. Consumed by both apps to prevent contract drift.

**v2.0 changelog:** Added Founder Super Admin Console (Section 5.8) — desktop-first internal control panel for monitoring societies, API costs, AI providers, billing, burn rate, P&L, and feature usage across the platform. New persona (Founder/Operator), new user stories (F-01 to F-14), new functional requirements (FR-SADMIN-01 to FR-SADMIN-12), new tables and endpoints in System Design v2.

---

## TABLE OF CONTENTS
1. Executive Summary
2. Problem Statement
3. Target Users & Personas (incl. Founder/Operator)
4. User Stories (incl. Founder stories F-01 to F-14)
5. Functional Requirements
   - 5.1 Auth & Onboarding
   - 5.2 RAG Bot
   - 5.3 Notice Board
   - 5.4 Complaints
   - 5.5 Vendor Directory
   - 5.6 Events
   - 5.7 Secretary Admin Panel
   - **5.8 Founder Super Admin Console (NEW v2.0)**
6. Non-Functional Requirements
7. MVP Scope & Out of Scope
8. Success Metrics
9. Assumptions & Risks

---

## 1. EXECUTIVE SUMMARY

Panchayat is an AI-powered operating system for residential housing societies in India. It centralises communication, governance, vendor management, and community intelligence into a single cross-platform application (iOS, Android, Web).

The core differentiator is a RAG (Retrieval-Augmented Generation) AI brain that has read every document, rule, and resolution belonging to a specific society — and can answer any resident's question in plain language, in their preferred language, via text or voice.

**Target Market:** 50,000+ housing societies in Mumbai (Maharashtra Co-operative Societies Act). Expanding to Pune, Bengaluru, Delhi NCR in Year 2.

**Business Model:** B2B SaaS. Sold to the Managing Committee/Secretary. Freemium with paid tiers at ₹2,500–₹6,000/society/month.

---

## 2. PROBLEM STATEMENT

### 2.1 Primary Problems

| Problem | Impact | Current Workaround |
|---------|--------|-------------------|
| Rules and bye-laws are unread/unknown | Constant conflicts, secretary fatigue | Resident calls secretary personally |
| Communication buried in WhatsApp | Critical notices missed | Multiple redundant WhatsApp groups |
| No structured complaint system | Disputes escalate, no accountability | Verbal complaints, WhatsApp arguments |
| Vendor management is word-of-mouth | No accountability, no history | Neighbour asks neighbour |
| Event coordination is manual | Tasks fall through cracks | Notebook + phone calls |
| Financial opacity | Resident distrust | Annual AGM paper report |

### 2.2 Core Insight

Every society needs an **intelligent operating system**, not just another notice board. The difference is that Panchayat *reasons* about your society's specific rules — it doesn't just display information.

---

## 3. TARGET USERS & PERSONAS

### Persona 1: The Secretary (Primary Buyer)
- **Name:** Ramesh Mehta, 55 years old
- **Role:** Honorary Secretary, 180-flat society in Andheri
- **Pain:** Spends 2-3 hours/day answering the same questions. Manages 5 WhatsApp groups. Typed AGM minutes by hand last year.
- **Goal:** Run the society efficiently without it consuming his retirement time
- **Tech comfort:** Uses WhatsApp and YouTube. Has a smartphone. Not a power user.
- **Decision power:** Full authority to adopt Panchayat for his society.

### Persona 2: The Resident (Primary End User)
- **Name:** Priya Sharma, 32 years old
- **Role:** Flat owner, working professional, Powai
- **Pain:** Doesn't know parking rules. Got into a dispute with neighbour. Nobody responded to her water leakage complaint.
- **Goal:** Quick answers, accountability, and peace.
- **Tech comfort:** Power smartphone user. Uses Swiggy, GPay, Instagram daily.
- **Decision power:** No purchase authority, but drives engagement/churn through adoption.

### Persona 3: The Senior Resident
- **Name:** Sunita Joshi, 68 years old
- **Role:** Resident, retired, Dadar
- **Pain:** Can't type queries easily. Doesn't know who to call for problems.
- **Goal:** Simple help when she needs it
- **Tech comfort:** Voice calls only. Has a smartphone but uses only WhatsApp.
- **Key requirement:** Voice-first interface is non-negotiable for this persona.

### Persona 4: The Committee Member
- **Name:** Vijay Patil, 48 years old
- **Role:** Treasurer, managing committee
- **Pain:** Manually tracks maintenance payments in Excel. Residents dispute charges.
- **Goal:** Transparent financial management, faster complaint resolution
- **Key requirement:** Analytics dashboard showing society health.

### Persona 4: The Founder / Operator (Internal — You)
- **Name:** You. Mumbai-based. Solo technical founder.
- **Role:** Builder, operator, support engineer, sales — all of it.
- **Pain:** Running 10+ societies on a free Supabase tier with razor-thin OpenAI margins. One runaway loop in a single society can blow the month's budget. No visibility into which feature actually drives retention vs. which is dead weight. Manual society onboarding/offboarding is friction. Cannot tell at a glance if the platform is profitable this month.
- **Goal:** Single desktop console — open it on a 27" monitor, see every society, every rupee, every API call, every feature interaction, every alarm — without SSH-ing into a database.
- **Tech comfort:** Highest. Wants raw data, exportable, with charts. No hand-holding.
- **Decision power:** God-mode. Suspend a society. Disable an AI provider. Throttle a runaway user. Refund a payment. Promote a beta feature. All from the console.
- **Critical constraint:** Console is **internal-only**. Never indexed by search engines. Hosted on a separate subdomain (`ops.panchayat.in`). Hardware key (WebAuthn) + IP allowlist required.

---

## 4. USER STORIES

### 4.1 Secretary Stories

| ID | As a secretary, I want to... | So that... | Priority |
|----|------------------------------|-----------|----------|
| S-01 | Upload bye-laws/AGM minutes as PDF | The AI bot has accurate, specific information about our society | P0 |
| S-02 | Post categorised notices with one tap | All residents are instantly notified and notices don't get buried | P0 |
| S-03 | See who has read each notice | I know who to follow up with | P1 |
| S-04 | View all open complaints in a dashboard | Nothing falls through cracks | P0 |
| S-05 | Assign complaints to specific committee members | Accountability is clear | P0 |
| S-06 | Add/remove residents from the society | Roster stays accurate after move-ins/move-outs | P1 |
| S-07 | See a monthly analytics report automatically emailed to me | I can show the committee progress without manual effort | P1 |
| S-08 | Set up category-to-committee routing rules once | Complaints auto-route forever after | P1 |

### 4.2 Resident Stories

| ID | As a resident, I want to... | So that... | Priority |
|----|------------------------------|-----------|----------|
| R-01 | Ask the bot any question about society rules via text | I get instant answers without calling the secretary | P0 |
| R-02 | Send a voice note and get an answer | I don't have to type on a small screen | P0 |
| R-03 | Raise a complaint with photos and description | The right person sees it and acts on it | P0 |
| R-04 | Raise a complaint anonymously | I don't fear retaliation from neighbours | P0 |
| R-05 | Track my complaint status in real time | I'm not wondering if anyone saw it | P0 |
| R-06 | Browse the verified vendor directory | I can find a plumber at 11pm without asking 10 neighbours | P1 |
| R-07 | Rate a vendor after using them | Other residents benefit from my experience | P1 |
| R-08 | Get push notifications for important notices | I don't miss critical society updates | P0 |
| R-09 | See the full history of notices since I moved in | I can onboard myself without asking the secretary | P1 |
| R-10 | Volunteer for events and see my assigned tasks | I'm organised and don't need follow-up calls | P2 |

### 4.3 Committee Stories

| ID | As a committee member, I want to... | So that... | Priority |
|----|--------------------------------------|-----------|----------|
| C-01 | See complaints assigned to me | I know my responsibilities | P0 |
| C-02 | Update complaint status and add resolution notes | Residents and the secretary can track progress | P0 |
| C-03 | View the society health dashboard | I can identify patterns and problems proactively | P1 |
| C-04 | Manage the vendor directory | We only show verified, quality vendors | P1 |
| C-05 | Record AGM meetings and auto-generate minutes | We don't spend 3 hours writing minutes after every AGM | P2 |

### 4.4 Founder / Operator Stories (NEW v2.0)

| ID | As the founder, I want to... | So that... | Priority |
|----|------------------------------|-----------|----------|
| F-01 | See every onboarded society in one table with subscription tier, MAU, last active timestamp, and 30-day query volume | I can spot dying societies before they churn | P0 |
| F-02 | Drill into any society and see its raw event timeline | I can debug a complaint without asking the secretary | P0 |
| F-03 | Onboard a new society manually (create society + secretary + upload bye-laws) without using the resident app | First 20 societies will be hand-held; I need an admin path | P0 |
| F-04 | Suspend, archive, or fully delete a society + cascade purge all its data | GDPR/DPDP request handling and cleanup of dead pilots | P0 |
| F-05 | See real-time API call count + token usage + ₹ cost per AI provider (OpenAI, Anthropic, Whisper, embeddings) for today / this week / this month | I know my cost basis daily, not when the bill arrives | P0 |
| F-06 | Set hard ₹ budget caps per society and per provider with auto-disable when breached | One bad actor cannot bankrupt the platform overnight | P0 |
| F-07 | Switch the active LLM provider for a society (or globally) with a single toggle — OpenAI ↔ Anthropic ↔ Groq ↔ self-hosted | Cost optimization and provider failover without redeploys | P0 |
| F-08 | See feature-interaction heatmap: bot queries vs notices vs complaints vs vendor calls vs events, broken down by society and aggregated platform-wide | I know what to invest in next and what to kill | P0 |
| F-09 | View burn rate (infra + API + tools cost per month) vs revenue (active subscriptions + invoices) and net P&L for the trailing 90 days | I know if I have runway to keep going | P0 |
| F-10 | See an alerts feed: API budget breaches, RAG indexing failures, OTP failures, complaint escalations >48h, >5% society churn signal | I am the on-call. Surface the problems. | P1 |
| F-11 | Export any table (societies / users / costs / events) as CSV with one click | Investor due diligence, accountant for GST filing, cohort analysis | P1 |
| F-12 | Manage subscription tier and billing for any society (upgrade, downgrade, comp, refund, regenerate invoice) | Sales motion is manual right now; I need the levers | P1 |
| F-13 | Push a system-wide announcement banner to all societies' apps (e.g., "Scheduled maintenance Sunday 2am") | Comms without a deploy | P2 |
| F-14 | Toggle feature flags per society (enable beta features for a subset before global rollout) | De-risk new feature launches | P2 |

---

## 5. FUNCTIONAL REQUIREMENTS

### 5.1 Authentication & Onboarding

#### FR-AUTH-01: Phone OTP Login
- Login via Indian mobile number (10 digits)
- OTP sent via SMS (Twilio/MSG91)
- OTP valid for 5 minutes, max 3 attempts
- JWT token issued after successful OTP, expires in 30 days
- Refresh token mechanism for seamless re-auth

#### FR-AUTH-02: Society Registration (Secretary)
- Secretary enters society name, address, pincode, total flats
- System generates unique 6-character society code (e.g., PALM42)
- Secretary gets admin role automatically
- Secretary can upload society documents immediately after registration

#### FR-AUTH-03: Resident Self-Registration
- Resident downloads app → enters society code OR scans QR code
- Enters flat number + phone OTP verification
- Secretary receives notification: "Flat 402 - Priya Sharma requests to join"
- Secretary approves/rejects with one tap
- On approval, resident gets access and a welcome push notification

#### FR-AUTH-04: Role Management
- Roles: Resident, Committee Member, Secretary, Super Admin (Panchayat team)
- Secretary can promote any resident to Committee Member
- Committee members have elevated complaint management access
- Role changes take effect immediately, old JWT invalidated

---

### 5.2 RAG Bot (AI Brain)

#### FR-BOT-01: Document Upload & Processing
- Supported formats: PDF, DOCX, TXT
- Max file size: 50MB per document
- Secretary uploads document → system immediately begins processing
- Processing pipeline:
  1. Extract text (PyMuPDF for PDFs, python-docx for DOCX)
  2. Clean and chunk text (512 token chunks, 50 token overlap)
  3. Generate embeddings (OpenAI text-embedding-3-small)
  4. Store in pgvector with society_id tag
  5. Mark document as indexed
- Secretary receives push notification when indexing complete
- Multiple documents supported per society (bye-laws + AGM minutes + circulars)

#### FR-BOT-02: Text Query
- Resident types question in chat interface
- System performs vector similarity search across society's documents (top-5 chunks)
- GPT-4o-mini generates answer using retrieved context
- Response MUST include:
  - The answer in plain language
  - Source citation (document name + section/page)
  - "I'm not certain — please verify with your secretary" if confidence is low
- Response time target: < 3 seconds
- If no relevant documents found: "I don't have information about this in your society's documents. Please contact your secretary."

#### FR-BOT-03: Voice Query
- Resident taps microphone button and speaks
- Expo AV records audio → sends to Whisper API
- Transcribed text flows into standard FR-BOT-02 pipeline
- Response displayed as text
- Optional: TTS playback of response (browser/Expo Speech)
- Voice recording max duration: 60 seconds
- Languages supported: English, Hindi, Marathi (Whisper handles all three)

#### FR-BOT-04: Query Logging
- Every query logged to `bot_interactions` table (see System Design)
- Fields: query text, query type, response, sources cited, response_time_ms
- "Was this helpful?" thumbs up/down shown after every response
- User feedback stored against the interaction
- Unanswered/escalated queries flagged for secretary review

#### FR-BOT-05: Bot Accuracy Safeguards
- Never answer questions outside the society's uploaded documents
- Always show source document name and section
- Fallback message when uncertain: "I'm not confident about this. Here's what I found: [partial answer]. Please verify with your secretary."
- Human escalation: "Ask Secretary" button on every response — triggers a notification to the secretary with the original question
- Secretary can answer and the reply goes back to the resident in-app

---

### 5.3 Notice Board

#### FR-NOTICE-01: Post Notice
- Secretary/committee can post notices
- Required fields: Title, Body, Category (Maintenance / Event / Emergency / General / Rule)
- Optional: Expiry date (notice auto-archives), Pin to top
- Emergency notices get a distinct red visual treatment and high-priority push notification
- Rich text body (bold, bullet points, links)

#### FR-NOTICE-02: Push Notifications
- All active residents notified via Expo Notifications on new notice
- Emergency category: sends even if user has muted general notifications
- Notification payload includes notice title and category
- Deep link: tapping notification opens the specific notice

#### FR-NOTICE-03: Read Tracking
- System records which user_ids have opened each notice
- Secretary dashboard shows: "47 of 120 residents read this"
- Unread count badge on notice board tab

#### FR-NOTICE-04: Notice History
- All notices stored permanently (unless explicitly deleted by secretary)
- Searchable by keyword, filterable by category and date
- New residents can see full historical notice archive from before they joined

---

### 5.4 Complaint & Request System

#### FR-COMP-01: Raise Complaint
- Any resident can raise a complaint
- Required: Category (Plumbing / Electrical / Parking / Noise / Cleanliness / Security / Other), Description
- Optional: Photos (up to 5, stored in Supabase Storage), Is Anonymous
- AI auto-categorizes if resident selects "Other" based on description text
- On submission: complaint ID generated, confirmation push sent to resident

#### FR-COMP-02: Auto-Routing
- Secretary pre-configures routing rules once: "Plumbing → Vijay Patil, Parking → Sunita Desai"
- System auto-assigns complaint to mapped committee member on submission
- Assigned member receives push notification: "New parking complaint from Flat 302"
- If no route configured: goes to secretary by default

#### FR-COMP-03: Status Tracking
- Statuses: Open → Assigned → In Progress → Resolved → Closed
- Each status change triggers push to complaint-raiser (unless anonymous)
- Committee member can add resolution notes at each stage
- Resident can reopen a closed complaint within 7 days

#### FR-COMP-04: Anonymous Complaints
- If anonymous, resident identity hidden from committee/secretary
- System still tracks user_id internally (for abuse prevention — 3 false reports = flag)
- Complaint handled identically otherwise
- Resolution notification sent to original user without revealing their identity

#### FR-COMP-05: Escalation
- If complaint stays in "Open" or "Assigned" for > 48 hours: auto-escalate to secretary
- Secretary receives: "3 complaints unresolved for >48hrs" daily digest
- Escalation visible on complaint card as a red "Overdue" badge

---

### 5.5 Vendor Directory

#### FR-VENDOR-01: Vendor Listing
- Each vendor entry: Name, Phone, Category (Plumber/Electrician/Carpenter/Pest Control/AC Repair/Other), Society-verified badge, Avg rating, Review count, Last called date/flat
- Two tiers: Society-specific vendors (added by that society) and Platform-verified vendors (Panchayat-verified, city-wide)
- Bot can query the vendor directory when asked

#### FR-VENDOR-02: Add/Edit Vendor
- Any resident can suggest a vendor (goes to committee for approval)
- Committee/secretary can directly add and mark as verified
- Phone number de-duplication within society

#### FR-VENDOR-03: Ratings & Reviews
- After calling a vendor (tracked or self-reported), resident can rate 1-5 stars + text review
- Ratings are society-scoped (Ramesh Plumbing might be 4.5★ in Palm Springs but unrated in Sunrise Towers)
- Secretary can remove abusive reviews

#### FR-VENDOR-04: Bot Integration
- Bot searches vendor table when query contains relevant keywords
- Bot response format: "Ramesh Plumbing (4.5★, 23 society reviews) — 98XXXXXX. Last called by Flat 302 on March 15."

---

### 5.6 Event Management

#### FR-EVENT-01: Create Event
- Title, description, date/time, location, type (Ganpati/Diwali/AGM/Sports/Other)
- Budget allocation field
- Organiser assigned automatically to creator

#### FR-EVENT-02: Task Management
- Create subtasks within an event (e.g., "Buy decorations", "Book caterer", "Print invites")
- Assign subtask to a resident (they get notified)
- Mark task complete
- Progress bar on event card showing % tasks done

#### FR-EVENT-03: Volunteer Sign-Up
- Residents can volunteer for an event
- Volunteer list visible to organiser
- Organiser can assign specific volunteers to specific tasks

#### FR-EVENT-04: Budget Tracking
- Track expenses against allocated budget
- Committee can log expenses with amount, description, receipt photo
- Over-budget warning when expenses exceed 90% of allocation

---

### 5.7 Admin Panel (Secretary Web Dashboard)

#### FR-ADMIN-01: Society Overview
- Total residents, flats occupied, pending approvals
- Monthly bot query count, top 5 questions
- Open complaints count + avg resolution time
- Notices posted this month + avg read rate

#### FR-ADMIN-02: Resident Management
- View/search resident roster
- Approve/reject join requests
- Edit resident details, change roles
- Deactivate accounts for moved-out residents

#### FR-ADMIN-03: Document Management
- Upload/delete/replace society documents
- See indexing status (Processing / Indexed / Failed)
- Re-trigger indexing if document updated

#### FR-ADMIN-04: Analytics Dashboard
- DAU/WAU/MAU charts per month
- Bot: query volume, helpful vs not-helpful ratio, top unanswered questions
- Complaints: open/resolved ratio, avg resolution time, category breakdown
- Vendor: most-called vendors, categories requested
- Notices: read rates by category

---

### 5.8 Founder Super Admin Console (NEW v2.0)

**Purpose:** Single desktop-first internal console for the founder/operator to monitor, control, and manage the entire Panchayat platform across all tenant societies.

**Audience:** `super_admin` role only. Strictly internal. Not part of the resident-facing React Native app.

**Form factor:** Desktop web app, optimized for 1440px+ screens (founder uses a large monitor for ops). Mobile view exists but is read-only emergency access.

**Hosting:** Separate subdomain `ops.panchayat.in`. Behind WebAuthn (hardware key) + IP allowlist. Cloudflare Access in front. Never linked from public marketing or product.

#### FR-SADMIN-01: Platform Overview Dashboard
- Top-row KPI cards: Total societies (active / suspended / churned), Total MAU, Total bot queries (today / 7d / 30d), Net revenue MTD, AI cost MTD, Net P&L MTD
- Trend sparklines (last 30 days) on every KPI
- Burn rate gauge: green if revenue > 1.2× cost, amber if 0.8–1.2×, red if < 0.8×
- Live activity ticker: last 20 platform events (society joined, complaint raised, bot query, billing event)
- Auto-refresh every 30 seconds; manual refresh button

#### FR-SADMIN-02: Society Roster & Management
- Sortable, searchable, filterable table: Society name, Code, City, Plan, MAU, 30-day queries, Last active, Subscription valid until, MRR, AI cost MTD, Net contribution
- Filters: tier (free/standard/premium), city, status (active/suspended/churned), tenure bucket
- Row actions: View detail, Suspend, Archive, Delete with cascade, Impersonate secretary (for support — read-only mode, audit-logged)
- Bulk actions: Email all secretaries, Export selected as CSV
- Society detail page: full timeline (events, billing, support tickets, document uploads), per-feature usage, cost breakdown, raw event log search

#### FR-SADMIN-03: Manual Society Onboarding
- Form: society name, address, pincode, total flats, plan tier, secretary phone + name + email
- On submit: creates society row, creates secretary user (pre-approved), generates society code, sends WhatsApp + SMS to secretary with login link
- Optional: upload initial bye-laws/AGM PDFs in same flow → triggers indexing
- Trial period selector (default 60 days, override allowed)
- All manually-onboarded societies tagged `acquisition_source = 'founder_manual'` for cohort analysis

#### FR-SADMIN-04: AI Provider Management
- Provider registry: name (OpenAI / Anthropic / Groq / Together / self-hosted), model id, capability (chat / embed / stt / tts), price per 1k input tokens, price per 1k output tokens, status (active / disabled / failover-only), priority order
- Per-provider toggles: enable/disable without redeploy
- Per-society override: assign Society X to Anthropic Claude Haiku, Society Y to OpenAI GPT-4o-mini
- Default provider per capability: configured once, applies to new societies
- Failover chain: if primary returns 5xx or rate-limit, auto-fall to next in priority list
- Real-time cost tracker per provider: today, 7d, 30d in ₹
- Provider health: success rate %, P95 latency, last error timestamp

#### FR-SADMIN-05: API Usage & Cost Monitoring
- Live counters: total API calls today (broken down by endpoint), total tokens consumed (by provider, by capability), ₹ cost (by provider, by society)
- Drill-down filters: by society, by user, by endpoint, by date range, by provider
- Cost per society chart: stacked bar (chat / embed / stt / storage / SMS) — quickly see which society is the cost outlier
- Cost per query metric: ₹ per bot query (target < ₹0.30, alert if society exceeds ₹2)
- Token-per-query distribution: histogram to spot prompt bloat
- API error rate panel: 4xx and 5xx counts by endpoint
- Top 10 most expensive societies (this month)
- Top 10 most expensive users across platform (abuse detection)

#### FR-SADMIN-06: Budget Caps & Auto-Disable
- Global daily budget cap: e.g., ₹500/day platform-wide. On breach: send founder alert, auto-disable bot for free-tier societies for 1 hour (paid tiers continue).
- Per-society monthly cap: e.g., ₹150/month for a free-tier society. On breach: bot returns "monthly limit reached, upgrade to continue" message.
- Per-user daily cap: e.g., 50 queries/day per resident. On breach: rate-limit message.
- All caps editable from console, take effect within 60 seconds (Redis-backed).
- Override button: temporarily lift cap for a specific society for X hours.

#### FR-SADMIN-07: Feature Interaction Analytics
- Feature usage heatmap (calendar style): rows = features (bot, notices, complaints, vendors, events), columns = days; cell intensity = interaction count
- Per-feature funnel: viewed → engaged → completed (e.g., for complaints: viewed list → clicked raise → submitted → marked resolved)
- Feature stickiness: % of MAU using feature ≥ 3× per week
- Cohort retention by feature: societies that used feature X in week 1, % still using in week 4
- Feature-level NPS / helpful rate (where applicable)
- "Dead features" alert: feature used by < 5% of MAU for 30 consecutive days

#### FR-SADMIN-08: Billing & Revenue Console
- Subscriptions table: society, plan, MRR, billing cycle, next renewal, payment status (paid / pending / failed / dunning)
- Manual actions: upgrade, downgrade, comp (free for X months), refund, regenerate invoice (PDF), mark as paid
- Razorpay webhook event log
- Revenue charts: MRR trend, ARR projection, churn (logo and revenue), expansion revenue, new vs returning
- GST-compliant invoice generation with CIN, GSTIN, HSN codes
- Outstanding receivables aging: 0–30, 31–60, 61–90, 90+ days
- Failed payment retry config: 3 retries over 7 days then auto-suspend

#### FR-SADMIN-09: P&L and Burn Rate
- Monthly P&L view: revenue line items (subscriptions, one-time fees) − cost line items (Supabase, Railway, OpenAI, Anthropic, MSG91, Mixpanel, Sentry, domain, miscellaneous)
- Cost line items: auto-pulled from API providers where possible (OpenAI usage API, Supabase billing API), manual entry for fixed monthly costs
- Burn rate: trailing 30-day cost ÷ 30
- Runway: cash on hand ÷ burn rate (manual cash field, founder updates monthly)
- Per-society contribution margin: revenue − marginal AI cost − allocated infra
- Profit/loss flag per society — quickly identify negative-margin societies
- Trailing 12-month export for CA / investor decks

#### FR-SADMIN-10: Alerts & Incidents Feed
- Alert types: budget breach, RAG indexing failure, OTP delivery failure rate >5%, complaint escalations >48h count > N, society churn signal (DAU drop > 50% week-on-week), payment failure, provider 5xx spike, Sentry error burst
- Channels: in-console feed (primary), email (digest 8am IST), Telegram bot (instant for P0)
- Each alert: severity (P0/P1/P2), affected society/provider, suggested action, "acknowledge" and "resolve" buttons
- Audit log: who acknowledged what and when

#### FR-SADMIN-11: Feature Flags & Announcements
- Feature flag service: create flag, assign to all / tier / specific societies / percentage rollout
- Used for beta features (e.g., enable WhatsApp bot for 5 pilot societies)
- System-wide announcement banner: title, body, severity, target audience (all / by tier / by city), start time, expiry
- Rendered in resident app at top of home screen

#### FR-SADMIN-12: Audit Log & Compliance
- Every super_admin action logged immutably: who, what, when, before/after values, IP, user-agent
- Searchable, filterable, exportable
- 7-year retention (DPDP and tax requirement)
- Read-only — even founder cannot delete entries
- Surfaces in console as "Audit" tab; required reading before suspending or deleting any society

---

## 6. NON-FUNCTIONAL REQUIREMENTS

### 6.1 Performance
| Requirement | Target |
|-------------|--------|
| Bot response time (P95) | < 3 seconds |
| App cold start time | < 2 seconds |
| API response time (non-AI endpoints) | < 500ms |
| Push notification delivery | < 5 seconds |
| PDF indexing time | < 60 seconds for 100-page document |
| App crash rate | < 0.1% of sessions |

### 6.2 Scalability
| Requirement | Target |
|-------------|--------|
| Societies supported (Year 1) | Up to 500 |
| Concurrent users per society | Up to 50 |
| Total concurrent platform users | Up to 10,000 |
| Document storage per society | Up to 500MB |
| Bot queries per society/day | Up to 500 |

### 6.3 Security
- All data encrypted at rest (Supabase AES-256)
- All data encrypted in transit (TLS 1.3)
- Row-Level Security enforced at database level — no society can access another's data
- Phone OTP authentication only (no passwords)
- API keys stored as environment variables, never in code
- Rate limiting on all API endpoints (100 req/min per user)
- OWASP Top 10 compliance
- Anonymous complaint data: internal user_id stored but never exposed via API

### 6.4 Availability
- Target uptime: 99.5% (allows ~44 hours downtime/year)
- Graceful degradation: if AI is down, core features (notices, complaints) still work
- Maintenance windows: Sunday 2-4am IST
- Database backups: daily automated backups retained for 30 days

### 6.5 Accessibility
- Minimum tap target size: 44x44px (WCAG 2.1)
- Colour contrast ratio: minimum 4.5:1
- Voice interface as primary alternative to text
- Font size: minimum 14px body text, scalable with device settings
- Error messages in plain language (no technical jargon)

### 6.6 Localisation
- MVP: English
- Phase 2: Hindi, Marathi
- Date/time: IST (UTC+5:30) across all displays
- Currency: INR ₹ formatting
- Phone numbers: +91 prefix handling

---

## 7. MVP SCOPE & OUT OF SCOPE

### In Scope (MVP — Month 1-3)

| Feature | Description | Platform |
|---------|-------------|----------|
| RAG Bot | Text + voice queries against society documents | Mobile + Web |
| Notice Board | Post, notify, track reads | Mobile + Web |
| Complaint System | Raise, route, track, resolve | Mobile + Web |
| Vendor Directory | Manual directory + ratings + bot integration | Mobile + Web |
| **Mobile App (Expo / React Native)** | **iOS + Android. Residents, committee, secretary daily quick actions.** | iOS + Android only |
| **Secretary Heavy Admin (Next.js)** | **Desktop-first web panel: doc uploads, analytics, roster mgmt, bulk ops.** | `admin.panchayat.in` |
| **Founder Super Admin Console (Next.js)** | **Same Next.js project, separate route group + subdomain. WebAuthn protected.** | `ops.panchayat.in` |
| Auth | Phone OTP via Supabase + WebAuthn for super_admin | Mobile + Web |
| Analytics | Event tracking via Mixpanel + raw event log | Both |
| **Shared Package** | **`@panchayat/shared` — types, Zod schemas, API client, design tokens** | Both apps consume |

### Out of Scope (MVP)

| Feature | Reason | When |
|---------|--------|------|
| Payment collection | PCI compliance complexity | Month 7+ |
| Visitor management | MyGate's territory | Year 2 |
| Real-time resident chat | Becomes WhatsApp | Never (by design) |
| Native Swift/Kotlin apps | Unnecessary at this scale | Year 2 if needed |
| Multi-language (Hindi/Marathi) | Post-pilot | Month 4-6 |
| Full accounting/ERP | Too complex | Month 10+ |
| AGM voting system | Regulatory complexity | Month 7+ |
| WhatsApp bot integration | API costs + complexity | Month 4-6 |

---

## 8. SUCCESS METRICS

### 8.1 Product-Market Fit Signal
- **Primary:** Secretary NPS score ≥ 8 at 3 months
- **Secondary:** 30%+ weekly active residents within a society at 6 months
- **Tertiary:** Societies that joined stay active (churn < 5%/month)

### 8.2 Engagement Metrics

| Metric | 3M Target | 6M Target | 12M Target |
|--------|-----------|-----------|------------|
| Societies onboarded | 5 | 20 | 100 |
| App downloads | 500 | 3,000 | 15,000 |
| DAU per society | 10% | 20% | 30%+ |
| Bot queries/society/month | 50 | 150 | 300+ |
| Bot helpful rate | >60% | >75% | >85% |
| Complaint resolution time | — | <48h | <24h |

### 8.3 Business Metrics

| Metric | 6M Target | 12M Target |
|--------|-----------|------------|
| Paying societies | 5 | 50 |
| Monthly revenue | ₹12,500 | ₹1,25,000 |
| Gross margin | 70% | 80% |
| CAC (cost to acquire 1 society) | ₹5,000 | ₹3,000 |
| LTV per society | ₹60,000 | ₹90,000 |

---

## 9. ASSUMPTIONS & RISKS

### 9.1 Assumptions
- Secretaries have smartphones capable of running React Native apps (Android 9+, iOS 14+)
- Societies have existing PDFs of their bye-laws (most do — required by law)
- Indian phone numbers are reliable enough for OTP authentication
- Residents will download a dedicated app if the secretary asks them to (trust in secretary is high in Mumbai societies)

### 9.2 Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Secretary doesn't adopt | High | Fatal | Do the first 5 onboardings manually. You personally digitize their docs. |
| RAG bot gives wrong legal answer | Medium | High | Always cite source. Prominent "verify with secretary" disclaimer. No legal advice framing. |
| App Store review rejection | Low | Medium | Keep content-appropriate. No sensitive permissions requested at install. |
| WhatsApp inertia | High | Medium | Build WhatsApp bot in Phase 2 so residents don't have to leave WhatsApp. |
| Data breach | Low | Fatal | Supabase RLS, encryption at rest, no sensitive PII beyond name/phone/flat. |
| Budget overrun | Medium | High | Cache AI responses aggressively. GPT-4o-mini is 10x cheaper than GPT-4o. |
| Competitor copies feature | Medium | Low | Data moat. After 6 months of usage, your vector embeddings + interaction history make it very hard to replicate. |
